"""How image labels convey a base contract to readers."""

from __future__ import annotations

import pytest

from devcapsule.images.contract import BaseImage, web_console_availability


@pytest.mark.parametrize(
    "recipe_labels",
    [
        {"devcapsule.base.recipe-version": "12"},
        {"devcapsule.base.recipe": "example"},
        {"devcapsule.base.recipe": "example", "devcapsule.base.recipe-version": "invalid"},
    ],
)
def test_builder_release_cannot_substitute_for_recipe_identity(recipe_labels: dict[str, str]) -> None:
    """Even a known builder cannot supply a missing family or an unreadable recipe number."""
    labels = {"org.opencontainers.image.version": "v1.2.3", **recipe_labels}

    with pytest.raises(ValueError, match="fixture:base.*recipe labels"):
        BaseImage.from_labels("fixture:base", labels)


def test_legacy_base_without_capability_labels_uses_conservative_defaults() -> None:
    """An older base inherits only known services and defaults to embedded runtime and host X11."""
    labels = {"devcapsule.base.recipe": "example", "devcapsule.base.recipe-version": "1"}
    known = frozenset({"python"})

    image = BaseImage.from_labels("fixture:base", labels, services=known)

    assert image.contract.services == known
    assert image.contract.runtime == "embedded"
    assert image.contract.display == "host-x11-only"


def test_declared_services_replace_legacy_fallback() -> None:
    """A fallback cannot add services the base does not advertise."""
    labels = {
        "devcapsule.base.recipe": "example",
        "devcapsule.base.recipe-version": "12",
        "devcapsule.base.services": "python,node",
    }

    image = BaseImage.from_labels("fixture:base", labels, services=frozenset({"java"}))

    assert image.contract.services == {"python", "node"}


@pytest.mark.parametrize("recipe", [None, "", "invalid"])
def test_console_path_alone_cannot_establish_console_availability(recipe: str | None) -> None:
    """Without a readable recipe number, a console path cannot promise a working console."""
    labels = {"devcapsule.base.recipe": "example", "devcapsule.base.webconsole": "/opt/console"}
    if recipe is not None:
        labels["devcapsule.base.recipe-version"] = recipe

    availability = web_console_availability(labels)

    assert not availability.available
