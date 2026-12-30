"""Unit tests of ``devcapsule.components.vscode``: what the Visual Studio Code component declares."""

from __future__ import annotations

import pytest

from devcapsule.compat import CliError
from devcapsule.components.discovery import VscodeDiscovery
from devcapsule.components.vscode import (
    DEFINITION,
    VSCODE_AUTHORIZATION,
    VSCODE_TERMS_URL,
    logical_state_slots,
    runtime_template,
)


def lock_table() -> dict[str, object]:
    """A complete ``components.vscode`` lock table with values this test chose."""
    return {
        "version": "9.8.7",
        "delivery-policy": "local-materialization",
        "acquisition-authorization": VSCODE_AUTHORIZATION,
        "terms-url": VSCODE_TERMS_URL,
        "url": "https://downloads.example.test/code-stable-x64.tar.gz",
        "sha256": "a" * 64,
    }


def test_the_component_provides_the_vscode_ide_capability() -> None:
    """The catalog entry is the component ``vscode`` and provides ``vscode-ide``."""
    assert (DEFINITION.id, DEFINITION.capability) == ("vscode", "vscode-ide")


def test_discovery_channel_uses_the_vscode_release_feed() -> None:
    """Upstream discovery runs through ``VscodeDiscovery``."""
    assert isinstance(DEFINITION.discovery_channel(), VscodeDiscovery)


def test_channel_omission_reason_places_ide_upgrades_outside_component_upgrades() -> None:
    """The omission reason states that IDE upgrades are outside the component-upgrade slice."""
    assert "IDE upgrades" in (DEFINITION.channel_omission_reason() or "")


def test_acquisition_is_a_microsoft_download_under_its_own_consent() -> None:
    """The acquisition contract names Microsoft, the product, its terms and the ``vscode-download`` consent."""
    contract = DEFINITION.acquisition()

    assert contract is not None
    assert (contract.authorization, contract.terms_url, contract.display_name, contract.vendor) == (
        VSCODE_AUTHORIZATION, VSCODE_TERMS_URL, "Visual Studio Code", "Microsoft",
    )


def test_the_component_declares_no_state_environment() -> None:
    """State paths are passed on the editor command line and cache overlay, not through state environment bindings."""
    assert DEFINITION.state_environment() == ()


def test_the_component_declares_no_secret_input() -> None:
    """Visual Studio Code signs in interactively and declares no launcher secret input."""
    assert DEFINITION.secret_inputs() == ()


def test_state_is_three_checkout_slots() -> None:
    """The component keeps user data, extensions and a cache, each under its own name."""
    assert logical_state_slots() == ("vscode/user-data", "vscode/extensions", "vscode/cache")


@pytest.mark.parametrize(("slot_name", "path", "kind", "sensitivity", "reconstructable", "overlay"), [
    ("user-data", "/ide-user-data", "durable", "personal", False, False),
    ("extensions", "/ide-extensions", "durable", "personal", False, False),
    ("cache", "/home/devcapsule/.cache", "cache", "ordinary", True, True),
])
def test_each_state_slot_declares_its_path_kind_sensitivity_and_overlay(
    slot_name: str, path: str, kind: str, sensitivity: str, reconstructable: bool, overlay: bool,
) -> None:
    """Each slot fixes its container path, durability kind, sensitivity, reconstructability, home overlay and 0700 mode."""
    (slot,) = (slot for slot in runtime_template().persistence.state_slots if slot.name == slot_name)

    assert (
        slot.container_path,
        slot.kind,
        slot.sensitivity,
        slot.reconstructable,
        slot.home_overlay,
        slot.permissions,
    ) == (path, kind, sensitivity, reconstructable, overlay, "0700")


def test_runtime_template_needs_a_home_and_suppresses_the_wsl_prompt() -> None:
    """The template requires a home with home-relative XDG paths and sets ``DONT_PROMPT_WSL_INSTALL``."""
    template = DEFINITION.runtime_template()

    assert (template.persistence.home, template.persistence.xdg) == ("required", "home-relative")
    assert template.component.environment == {"DONT_PROMPT_WSL_INSTALL": "1"}


def test_a_complete_lock_table_declares_no_separate_artifact() -> None:
    """The installation is the surface's own archive, so a valid table yields no ancillary artifact."""
    assert DEFINITION.locked_artifacts(lock_table(), "linux-amd64") == ()


@pytest.mark.parametrize(("field", "value"), [
    ("delivery-policy", "base-image"),
    ("acquisition-authorization", "other-download"),
    ("terms-url", "https://example.invalid/terms"),
    ("version", ""),
    ("url", ""),
    ("sha256", ""),
])
def test_a_lock_table_with_a_changed_acquisition_field_is_refused(field: str, value: str) -> None:
    """A table whose delivery, consent, terms, version, URL or digest is not the reviewed one raises ``CliError``."""
    table = lock_table()
    table[field] = value

    with pytest.raises(CliError, match=f"components.vscode.{field}"):
        DEFINITION.locked_artifacts(table, "linux-amd64")
