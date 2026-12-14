"""Read the base builder's final Dockerfile labels through the launcher's consumers."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from devcapsule.display_client import has_contained_display
from devcapsule.images.base import BaseImageBuildOptions, build_base_image_spec, current_contract
from devcapsule.images.build import render_build_context
from devcapsule.images.contract import BaseImage, web_console_availability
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
