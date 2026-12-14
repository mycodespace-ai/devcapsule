"""Read the base builder's final Dockerfile labels through the launcher's consumers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Never

import pytest

from devcapsule.display_client import has_contained_display
from devcapsule.images.base import BaseImageBuildOptions, build_base_image_spec, current_contract
from devcapsule.images.build import render_build_context
from devcapsule.images.contract import BaseImage, web_console_availability
from devcapsule.images.compatibility import LauncherRequirements, check_base
from devcapsule.materialization import ImageDetails, validate_base_image
from tests.test_base_image import pex_fixture

pytestmark = pytest.mark.integration


def rendered_labels(tmp_path: Path, family: str, display: bool, builder: str, revision: str) -> dict[str, str]:
    pex = pex_fixture(tmp_path / f"{builder}.pex", revision=revision, build_mnemonic=builder)
    options = BaseImageBuildOptions(
        pex, "fixture:base", recipe=family, install_display=display, source_revision=revision,
    )
    plan = build_base_image_spec(options).build_plan()
    context = render_build_context(plan, tmp_path / builder)

    # The renderer writes one JSON-quoted value per LABEL. Ignore intermediate stages.
    labels: dict[str, str] = {}
    for line in context.dockerfile.read_text(encoding="utf-8").splitlines():
        if line.startswith("FROM "):
            labels.clear()
        elif line.startswith("LABEL "):
            key, encoded = line.removeprefix("LABEL ").split("=", 1)
            labels[key] = json.loads(encoded)
    return labels


@pytest.mark.parametrize("family", ["ubuntu-24.04", "nvidia-cuda-devel"])
@pytest.mark.parametrize("display", [True, False], ids=["contained", "host-x11"])
def test_base_labels_convey_recipe_and_features(tmp_path: Path, family: str, display: bool) -> None:
    """The final image declares the recipe's services, runtime, display and console to their readers."""
    labels = rendered_labels(tmp_path, family, display, "v1.2.3", "a" * 40)
    details = ImageDetails("fixture:base", "sha256:fixture", labels, "linux", "amd64")
    validate_base_image(details, platform="linux-amd64", expected_identity=None)
    image = BaseImage.from_labels(details.identity, labels)
    console = web_console_availability(labels)

    assert labels["devcapsule.image.canonical-name"] == details.reference
    assert labels["devcapsule.base.recipe"] == family
    assert labels["devcapsule.base.recipe-version"] == str(image.contract.recipe)
    assert image.contract == current_contract(family, install_display=display)
    assert check_base(labels, LauncherRequirements(image.contract.services)) == image.contract
    assert image.contract.runtime == "launcher-supplied"
    assert {"python", "docker-cli", "node", "java", "maven", "postgresql-client"} <= image.contract.services
    assert has_contained_display(labels) is display
    assert labels["devcapsule.base.webconsole"] == "/opt/devcapsule-webconsole"
    assert console.available
    assert console.base == image.contract.identity


def test_rebuilding_with_another_release_preserves_the_contract(tmp_path: Path) -> None:
    """Different builder releases and revisions remain traceable without changing compatibility."""
    first = rendered_labels(tmp_path, "ubuntu-24.04", True, "v1.2.3", "a" * 40)
    second = rendered_labels(tmp_path, "ubuntu-24.04", True, "v2.0.0", "b" * 40)
    older = BaseImage.from_labels("sha256:first", first)
    newer = BaseImage.from_labels("sha256:second", second)

    assert (older.built.builder, older.built.source_revision) == ("v1.2.3", "a" * 40)
    assert (newer.built.builder, newer.built.source_revision) == ("v2.0.0", "b" * 40)
    assert older.contract == newer.contract
    assert newer.contract.accepts(older.contract)


@pytest.mark.parametrize("selection", ["pinned", "local", "override"])
@pytest.mark.parametrize("fetch", [True, False], ids=["launch", "cached-only"])
def test_realization_checks_selected_base_before_reuse_or_build(
    tmp_path: Path, selection: str, fetch: bool,
) -> None:
    """An incompatible actual base stops even a cache-only request before display or materialization."""
    from dataclasses import replace

    from devcapsule.compat import CliError
    from devcapsule.configuration.trust import HomeTrust
    from devcapsule.environment_realization import realize_environment
    from tests.test_environment_realization import base_image, resolved_project

    local = ("local:old", "sha256:" + "c" * 64) if selection == "local" else None
    selected = resolved_project(tmp_path, local_base=local)
    override = "override:old" if selection == "override" else None
    expected = local[0] if local else override or selected.lock["base"]["reference"]
    inspected = []

    def obtain(reference: str) -> ImageDetails:
        inspected.append(reference)
        base = base_image(reference, local[1] if local else "sha256:base")
        return replace(base, labels={**base.labels, "devcapsule.base.recipe": "incompatible"})

    def unexpected(*args: object, **kwargs: object) -> Never:
        pytest.fail("incompatible image reached display, build or cache lookup")

    with pytest.raises(CliError, match="requires ubuntu-24.04@5.*found incompatible@6.*authorize base-image default"):
        realize_environment(
            selected, base_override=override, root=tmp_path, obtain_image=obtain, trust=HomeTrust(),
            prepare_base=unexpected, materialize=unexpected, fetch=fetch,
        )
    assert inspected == [expected]


def test_console_dependency_changes_require_a_contract_review() -> None:
    """The launcher package must still run in the oldest console environment we advertise."""
    import hashlib
    import tomllib

    from devcapsule.images.contract import WEBCONSOLE_RECIPE

    console = Path(__file__).resolve().parents[3] / "devcapsule-webconsole"
    project = tomllib.loads((console / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    # Recipe 11 at source 12a30fa6. Qualify new pins on the oldest
    # supported interpreter or advance the recipe and the console floor together.
    assert WEBCONSOLE_RECIPE == 11
    assert project["requires-python"] == ">=3.12"
    assert set(project["dependencies"]) == {"fastapi==0.143.0", "uvicorn==0.54.0", "psutil==7.2.2"}
    assert hashlib.sha256((console / "requirements.txt").read_bytes()).hexdigest() == (
        "43eb284b02235bd4702416f8ab733b759c67820f9c983863a5bc8fa75a58bd08"
    )


def _unreachable(**kwargs: object) -> Never:
    pytest.fail("an incompatible base reached materialization")


@pytest.mark.parametrize("evidence", ["current", "legacy", "legacy-with-personal-pins"])
def test_local_service_declaration_must_meet_project_requirements(tmp_path: Path, evidence: str) -> None:
    """The actual override must supply required services even if the old lock lacks their provider records."""
    from dataclasses import replace

    from devcapsule.compat import CliError
    from devcapsule.configuration.file_formats import canonical_digest
    from devcapsule.configuration.trust import HomeTrust
    from devcapsule.environment_realization import realize_environment
    from tests.test_environment_realization import base_image, resolved_project

    selected = resolved_project(tmp_path)
    selected.manifest["capabilities"] = {"required": ["docker-cli"]}
    if evidence == "current":
        selected.lock["capability-providers"] = {"docker-cli": []}
    elif evidence == "legacy-with-personal-pins":
        # Composition records a local choice on a lock whose generation predates provider evidence.
        selected.lock["resolution-matrix-version"] = "embedded-22"
        selected.lock["capability-providers"] = {"codex-agent": ["codex"]}
    selected.checkout["authorization"]["base-image"]["lock-digest"] = canonical_digest(selected.lock)
    base = base_image("local:custom")
    actual = replace(base, labels={**base.labels, "devcapsule.base.services": "python"})

    with pytest.raises(CliError, match="local:custom.*ubuntu-24.04@6.*docker-cli.*found python"):
        realize_environment(
            selected, base_override=actual.reference, root=tmp_path, trust=HomeTrust(),
            obtain_image=lambda ref: actual, materialize=_unreachable,
        )


@pytest.mark.parametrize(("services", "names_artifact"), [("python", True), ("node", False)])
def test_missing_installer_names_the_artifact_it_would_install(
    tmp_path: Path, services: str, names_artifact: bool,
) -> None:
    """A base without npm fails on the npm artifact so the caller can decide whether it is optional."""
    import tomllib
    from dataclasses import replace

    from devcapsule.compat import CliError
    from devcapsule.configuration.file_formats import canonical_digest
    from devcapsule.configuration.trust import HomeTrust
    from devcapsule.environment_realization import MissingInstaller, realize_environment
    from devcapsule.materialization import parse_locked_environment
    from devcapsule.platforms import Platform
    from devcapsule.resolution_matrix import MATRICES
    from tests.test_environment_realization import base_image, resolved_project

    matrix = MATRICES[Platform.parse("linux-amd64")]
    lock = tomllib.loads(matrix.resolve(["python-ide", "codex-agent"]).render_lock())
    lock["capability-providers"] = {"python": []}
    npm = [item.url for item in parse_locked_environment(lock).ancillary_artifacts
           if item.artifact_format == "npm-package"]
    assert npm, "the fixture needs a component installed by npm"
    selected = resolved_project(tmp_path)
    selected = replace(selected, lock=lock, resolution={"runtime": {"component": lock["components"]["interactive-surface"]}})
    selected.checkout["authorization"]["base-image"].update(
        reference=lock["base"]["reference"], **{"lock-digest": canonical_digest(lock)})
    base = base_image("local:custom")
    actual = replace(base, labels={**base.labels, "devcapsule.base.services": services})

    with pytest.raises(CliError, match="local:custom.*lacks required services") as error:
        realize_environment(
            selected, base_override=actual.reference, root=tmp_path, trust=HomeTrust(),
            obtain_image=lambda ref: actual, materialize=_unreachable,
        )

    assert (getattr(error.value, "url", None) == npm[0]) is names_artifact
    assert isinstance(error.value, MissingInstaller) is names_artifact


@pytest.mark.parametrize(
    ("services", "without", "warned"),
    [
        pytest.param("python", [], True, id="absent"),
        pytest.param("python,docker-cli", [], False, id="supplied"),
        pytest.param("python", ["docker-cli"], False, id="declined-locally"),
    ],
)
def test_absent_optional_base_service_warns_and_the_launch_continues(
    tmp_path: Path, services: str, without: list[str], warned: bool,
) -> None:
    """A usable base without an optional service is reported once by name and changes no configuration."""
    from copy import deepcopy
    from dataclasses import replace

    from devcapsule.configuration.file_formats import canonical_digest
    from devcapsule.configuration.trust import HomeTrust
    from devcapsule.environment_realization import realize_environment
    from tests.test_environment_realization import CANONICAL_IMAGE, base_image, completed_image, resolved_project

    selected = resolved_project(tmp_path)
    selected.manifest["capabilities"] = {"required": ["python"], "optional": ["docker-cli", "codex-agent", "future-tool"]}
    selected.lock["capability-providers"] = {"python": []}
    selected.checkout["authorization"]["base-image"]["lock-digest"] = canonical_digest(selected.lock)
    if without:
        selected.checkout["capabilities"] = {"without": without}
    before = deepcopy(selected)
    base = base_image("local:custom")
    actual = replace(base, labels={**base.labels, "devcapsule.base.services": services})
    reports: list[str] = []

    realized = realize_environment(
        selected, base_override=actual.reference, root=tmp_path, trust=HomeTrust(),
        obtain_image=lambda ref: actual, materialize=lambda **kwargs: (CANONICAL_IMAGE, False),
        inspect_image=lambda ref: None, require_image=lambda ref: completed_image(), report=reports.append,
    )

    assert realized.base == actual
    assert selected == before
    warnings = [line for line in reports if line.startswith("Warning:")]
    assert len(warnings) == (1 if warned else 0)
    assert all("'docker-cli'" in line and "'local:custom' (ubuntu-24.04@6)" in line for line in warnings)


@pytest.mark.parametrize("progress", [True, False], ids=["with-progress", "no-progress-reporter"])
@pytest.mark.parametrize("attempts", [1, 2], ids=["first-attempt", "after-failed-attempt"])
def test_optional_service_warning_is_delivered_once_for_the_established_environment(
    tmp_path: Path, progress: bool, attempts: int,
) -> None:
    """A failed attempt warns nobody; success warns once, on the warning channel even without progress output."""
    from dataclasses import replace

    from devcapsule.configuration.file_formats import canonical_digest
    from devcapsule.configuration.trust import HomeTrust
    from devcapsule.environment_realization import realize_environment
    from devcapsule.materialization import ArtifactUnavailable
    from tests.test_environment_realization import CANONICAL_IMAGE, base_image, completed_image, resolved_project

    selected = resolved_project(tmp_path)
    selected.manifest["capabilities"] = {"required": ["python"], "optional": ["docker-cli"]}
    selected.lock["capability-providers"] = {"python": []}
    selected.checkout["authorization"]["base-image"]["lock-digest"] = canonical_digest(selected.lock)
    base = base_image("local:custom")
    actual = replace(base, labels={**base.labels, "devcapsule.base.services": "python"})
    outcomes = [ArtifactUnavailable("https://fixture.invalid/optional", "offline")] * (attempts - 1) + [(CANONICAL_IMAGE, False)]
    progress_lines: list[str] = []
    warnings: list[str] = []

    def materialize(**kwargs: object) -> tuple[str, bool]:
        outcome = outcomes.pop(0)
        if isinstance(outcome, ArtifactUnavailable):
            raise outcome
        return outcome

    for attempt in range(attempts):
        try:
            realize_environment(
                selected, base_override=actual.reference, root=tmp_path, trust=HomeTrust(),
                obtain_image=lambda ref: actual, materialize=materialize, inspect_image=lambda ref: None,
                require_image=lambda ref: completed_image(),
                report=progress_lines.append if progress else None, warn=warnings.append,
            )
        except ArtifactUnavailable:
            assert attempt < attempts - 1

    assert len(warnings) == 1 and "'docker-cli'" in warnings[0]
    assert not any(line.startswith("Warning:") for line in progress_lines)
