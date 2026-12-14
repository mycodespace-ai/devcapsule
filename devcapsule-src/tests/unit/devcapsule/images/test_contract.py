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
    labels = {"devcapsule.base.recipe": "example", "devcapsule.base.webconsole": "/opt/devcapsule-webconsole"}
    if recipe is not None:
        labels["devcapsule.base.recipe-version"] = recipe

    availability = web_console_availability(labels)

    assert not availability.available


@pytest.mark.parametrize(
    ("family", "recipe", "path"),
    [
        ("", "11", "/opt/devcapsule-webconsole"),
        ("ubuntu-24.04", "²", "/opt/devcapsule-webconsole"),
        ("ubuntu-24.04", "11", "/unexpected"),
        ("ubuntu-24.04", "10", "/opt/devcapsule-webconsole"),
        ("ubuntu-24.04", "1" + "0" * 9, "/opt/devcapsule-webconsole"),
        pytest.param("ubuntu-24.04", "9" * 5000, "/opt/devcapsule-webconsole", id="oversized"),
    ],
)
def test_console_requires_a_recognizable_installation(family: str, recipe: str, path: str) -> None:
    """A label must identify the console installation the runtime can actually start."""
    labels = {
        "devcapsule.base.recipe": family,
        "devcapsule.base.recipe-version": recipe,
        "devcapsule.base.webconsole": path,
    }

    availability = web_console_availability(labels)

    assert not availability.available


@pytest.mark.parametrize("recipe", ["11", "12", "9" * 9])
def test_console_is_offered_from_its_first_qualified_recipe(recipe: str) -> None:
    """A base of a named family that labels the console root at recipe 11 or later offers the console."""
    labels = {
        "devcapsule.base.recipe": "ubuntu-24.04",
        "devcapsule.base.recipe-version": recipe,
        "devcapsule.base.webconsole": "/opt/devcapsule-webconsole",
    }

    availability = web_console_availability(labels)

    assert availability.available
    assert availability.base == f"ubuntu-24.04@{recipe}"


def test_recipe_number_reads_up_to_nine_digits() -> None:
    """The longest recipe number the reader accepts has nine ASCII decimal digits."""
    labels = {"devcapsule.base.recipe": "example", "devcapsule.base.recipe-version": "9" * 9}

    image = BaseImage.from_labels("fixture:base", labels)

    assert image.contract.recipe == 999_999_999


@pytest.mark.parametrize("recipe", [pytest.param("1" + "0" * 9, id="ten-digits"), pytest.param("9" * 5000, id="oversized")])
def test_recipe_number_longer_than_nine_digits_is_not_a_recipe(recipe: str) -> None:
    """A longer number is unreadable whatever conversion limit the interpreter runs with."""
    labels = {"devcapsule.base.recipe": "example", "devcapsule.base.recipe-version": recipe}

    with pytest.raises(ValueError, match="fixture:base.*recipe labels"):
        BaseImage.from_labels("fixture:base", labels)
