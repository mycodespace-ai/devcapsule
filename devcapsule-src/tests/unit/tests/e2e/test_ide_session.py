"""Unit tests for ``tests.e2e.ide_session``: the surface table and the ``project init`` arguments."""

from __future__ import annotations

import pytest

from devcapsule.components.catalog import COMPONENTS
from tests.e2e.ide_session import CREATOR, SURFACES, IdeSurface, init_arguments


def authorizations(arguments: list[str]) -> list[list[str]]:
    """The node and value after each ``--authorize``."""
    return [arguments[index + 1:index + 3] for index, token in enumerate(arguments) if token == "--authorize"]


@pytest.mark.parametrize("surface", SURFACES, ids=lambda surface: surface.name)
def test_a_surface_consents_to_exactly_its_components_vendor_download(surface: IdeSurface) -> None:
    """A surface carries the consent its component's acquisition contract names, and no other."""
    contract = COMPONENTS[surface.name].acquisition()

    assert surface.consents == (() if contract is None else ((contract.authorization, "true"),))


def test_init_selects_the_first_need_as_the_ide_and_requires_the_others() -> None:
    """The first need follows ``--ide``; each later need follows its own ``--require``."""
    surface = IdeSurface("example", ("example-ide", "node", "python"), "example", 1.0)

    arguments = init_arguments(surface, "slug", platform=None, unverified=False)

    assert arguments[:2] == ["project", "init"]
    assert arguments[arguments.index("--ide") + 1] == "example-ide"
    assert [arguments[i + 1] for i, token in enumerate(arguments) if token == "--require"] == ["node", "python"]
    assert arguments[arguments.index("--creator") + 1] == CREATOR
    assert arguments[arguments.index("--slug") + 1] == "slug"


def test_init_authorizes_the_base_host_networking_and_the_surface_consents_in_that_order() -> None:
    """The authorizations are the default base, host networking, then each consent of the surface."""
    surface = IdeSurface("example", ("example-ide",), "example", 1.0, consents=(("example-download", "true"),))

    arguments = init_arguments(surface, "slug", platform=None, unverified=False)

    assert authorizations(arguments) == [["base-image", "default"], ["network", "host"], ["example-download", "true"]]


def test_init_of_a_surface_without_consents_authorizes_only_base_and_network() -> None:
    """A surface with no consent adds no authorization of its own."""
    surface = IdeSurface("example", ("example-ide",), "example", 1.0)

    arguments = init_arguments(surface, "slug", platform=None, unverified=False)

    assert authorizations(arguments) == [["base-image", "default"], ["network", "host"]]


@pytest.mark.parametrize(("platform", "unverified"), [(None, False), ("linux-arm64", False), (None, True)])
def test_init_names_the_platform_and_the_unverified_experiment_only_when_asked(
    platform: str | None, unverified: bool,
) -> None:
    """``--platform`` appears with its value only for a given platform, and ``--unverified`` only when requested."""
    surface = IdeSurface("example", ("example-ide",), "example", 1.0)

    arguments = init_arguments(surface, "slug", platform=platform, unverified=unverified)

    assert ("--platform" in arguments) == (platform is not None)
    assert platform is None or arguments[arguments.index("--platform") + 1] == platform
    assert ("--unverified" in arguments) == unverified
