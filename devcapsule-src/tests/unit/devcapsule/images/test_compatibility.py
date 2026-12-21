"""Unit tests for devcapsule.images.compatibility using only contract values."""

from __future__ import annotations

import pytest

from devcapsule.images.compatibility import (
    IncompatibleBase, LauncherRequirements, absent_optional_services, check_base,
)


def labels(recipe: str = "11") -> dict[str, str]:
    return {
        "devcapsule.base.recipe": "ubuntu-24.04",
        "devcapsule.base.recipe-version": recipe,
        "devcapsule.base.services": "python,node",
        "devcapsule.base.runtime": "launcher-supplied",
    }


def test_formation_needs_only_direct_services_and_installers() -> None:
    """Component providers satisfy their own capabilities while installers still need base tools."""
    providers = {"java": [], "python-ide": ["pycharm"], "codex-agent": ["codex"]}
    formats = frozenset({"npm-package", "python-wheel", "file"})

    needs = LauncherRequirements.for_formation(providers, formats)

    assert needs.services == {"java", "node", "python"}


@pytest.mark.parametrize("family", ["ubuntu-24.04", "nvidia-cuda-devel"])
@pytest.mark.parametrize("recipe", ["5", "6", "7", "8", "9"])
def test_historical_recipes_still_supply_their_baseline(family: str, recipe: str) -> None:
    """Older builds of either family predate service declarations and the first two predate the runtime label."""
    old = labels(recipe)
    old["devcapsule.base.recipe"] = family
    del old["devcapsule.base.services"]
    if recipe in ("5", "6"):
        del old["devcapsule.base.runtime"]

    contract = check_base(old, LauncherRequirements(frozenset({"node", "python"})))

    assert contract.runtime == ("embedded" if recipe == "5" else "launcher-supplied")
    assert {"node", "python"} <= contract.services


@pytest.mark.parametrize(
    ("recipe", "key", "value", "reason"),
    [
        ("4", "recipe", "nvidia-cuda-devel", "requires nvidia-cuda-devel@5.*found nvidia-cuda-devel@4"),
        ("5", "runtime", "launcher-supplied", "requires runtime embedded, found launcher-supplied"),
        ("6", "runtime", "embedded", "requires runtime launcher-supplied, found embedded"),
        ("7", "runtime", None, "requires runtime launcher-supplied, found no runtime label"),
        ("10", "services", None, "services declaration"),
    ],
)
def test_inference_stops_at_the_recipe_that_introduced_each_label(
    recipe: str, key: str, value: str | None, reason: str,
) -> None:
    """Each family has its floor, a stated runtime cannot contradict its recipe, and no label is inferred once its recipe writes it."""
    image = labels(recipe)
    if value is None:
        del image[f"devcapsule.base.{key}"]
    else:
        image[f"devcapsule.base.{key}"] = value

    with pytest.raises(IncompatibleBase, match=reason):
        check_base(image, LauncherRequirements())


@pytest.mark.parametrize("family", ["ubuntu-24.04", "nvidia-cuda-devel"])
def test_additive_recipe_ignores_builder_and_unknown_services(family: str) -> None:
    """A later recipe in a supported family can add services and use a different builder."""
    image = labels("99")
    image["devcapsule.base.recipe"] = family
    image["devcapsule.base.services"] = "python,new-tool"
    image["org.opencontainers.image.version"] = "unrelated"

    contract = check_base(image, LauncherRequirements(frozenset({"python"})))

    assert contract.family == family
    assert contract.services == {"python", "new-tool"}


@pytest.mark.parametrize(
    ("key", "value", "reason"),
    [
        ("recipe", None, "found [?]@11"),
        ("recipe", "other", "found other@11"),
        ("recipe-version", None, "invalid recipe"),
        ("recipe-version", "²", "invalid recipe"),
        ("recipe-version", "4", "requires ubuntu-24.04@5.*found ubuntu-24.04@4"),
        ("runtime", None, "no runtime label"),
        ("runtime", "embedded", "requires runtime launcher-supplied, found embedded"),
        ("runtime", "future", "found future"),
        ("services", None, "services declaration"),
        ("services", "", "services declaration"),
    ],
)
def test_incompatible_interface_is_explained(key: str, value: str | None, reason: str) -> None:
    """A missing or incompatible mandatory declaration fails even for a minimal formation."""
    image = labels()
    if value is None:
        del image[f"devcapsule.base.{key}"]
    else:
        image[f"devcapsule.base.{key}"] = value

    with pytest.raises(IncompatibleBase, match=reason):
        check_base(image, LauncherRequirements())


@pytest.mark.parametrize("recipe", ["9", "10", "11"])
def test_explicit_services_cannot_be_filled_from_another_image(recipe: str) -> None:
    """A local image cannot rely on the project pin or a historical default for missing services."""
    needs = LauncherRequirements(frozenset({"python", "docker-cli", "java"}))

    with pytest.raises(IncompatibleBase, match="docker-cli, java.*found node, python") as error:
        check_base(labels(recipe), needs)

    assert error.value.missing == {"docker-cli", "java"}


CATALOG = {"docker-cli": (), "java": (), "maven": (), "node": (), "postgresql-client": (), "codex-agent": ("codex",)}


@pytest.mark.parametrize(
    ("optional", "omitted", "absent"),
    [
        pytest.param(("docker-cli",), (), ("docker-cli",), id="absent-service"),
        pytest.param(
            ("postgresql-client", "java", "maven", "docker-cli"), (),
            ("docker-cli", "java", "maven", "postgresql-client"), id="sorted",
        ),
        pytest.param(("node",), (), (), id="supplied-service"),
        pytest.param(("codex-agent",), (), (), id="component-provider"),
        pytest.param(("future-tool",), (), (), id="unknown-name"),
        pytest.param(("docker-cli", "java"), ("docker-cli",), ("java",), id="local-omission"),
        pytest.param((), (), (), id="nothing-optional"),
    ],
)
def test_only_an_absent_optional_base_service_is_named(
    optional: tuple[str, ...], omitted: tuple[str, ...], absent: tuple[str, ...],
) -> None:
    """Names a base cannot be blamed for are left out: supplied, component-provided, unknown or declined."""
    contract = check_base(labels(), LauncherRequirements())

    assert absent_optional_services(contract, optional, CATALOG, omitted) == absent


def test_optional_services_are_read_from_the_checked_contract() -> None:
    """A historical base without a services label still supplies its baseline to optional needs."""
    old = labels("9")
    del old["devcapsule.base.services"]
    contract = check_base(old, LauncherRequirements())

    assert absent_optional_services(contract, ("java", "docker-cli"), CATALOG, ()) == ()


@pytest.mark.parametrize("claim", ["ubuntu-24.04@12", "nvidia-cuda-devel@11"])
def test_a_published_image_must_match_the_contract_used_offline(claim: str) -> None:
    """A compatible but different family or recipe cannot satisfy the pinned image declaration."""
    with pytest.raises(IncompatibleBase, match="lock declares.*found"):
        check_base(labels(), LauncherRequirements(), expected_contract=claim)
