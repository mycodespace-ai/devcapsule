"""Unit tests of ``devcapsule.components.grok_build``: what the Grok Build desktop IDE component declares."""

from __future__ import annotations

import pytest

from devcapsule.compat import CliError
from devcapsule.components.grok_build import (
    DEFINITION,
    GROK_BUILD_CURSOR_HOME,
    GROK_BUILD_INSTALLATION_PATH,
    logical_state_slots,
    runtime_template,
)
from devcapsule.components.grok_build_discovery import GrokBuildDiscovery
from devcapsule.components.grok_build_pin import GROK_BUILD_AUTHORIZATION, GROK_BUILD_TERMS_URL


def lock_table() -> dict[str, object]:
    """A complete ``components.grok-build`` lock table with values this test chose."""
    return {
        "version": "9.8.7",
        "delivery-policy": "local-materialization",
        "acquisition-authorization": GROK_BUILD_AUTHORIZATION,
        "terms-url": GROK_BUILD_TERMS_URL,
        "url": "https://downloads.example.test/cursor_9.8.7_amd64.deb",
        "sha256": "a" * 64,
    }


def test_the_component_provides_the_grok_build_ide_capability() -> None:
    """The catalog entry is the component ``grok-build`` and provides ``grok-build-ide``."""
    assert (DEFINITION.id, DEFINITION.capability) == ("grok-build", "grok-build-ide")


def test_discovery_channel_uses_the_grok_build_release_feed() -> None:
    """Upstream discovery runs through ``GrokBuildDiscovery``."""
    assert isinstance(DEFINITION.discovery_channel(), GrokBuildDiscovery)


def test_channel_omission_reason_places_ide_upgrades_outside_component_upgrades() -> None:
    """The omission reason states that IDE upgrades are outside the component-upgrade slice."""
    assert "IDE upgrades" in (DEFINITION.channel_omission_reason() or "")


def test_acquisition_is_a_cursor_download_under_its_own_consent() -> None:
    """The acquisition contract names Cursor as vendor, its terms and the ``grok-build-download`` consent."""
    contract = DEFINITION.acquisition()

    assert contract is not None
    assert (contract.authorization, contract.terms_url, contract.vendor) == (
        GROK_BUILD_AUTHORIZATION, GROK_BUILD_TERMS_URL, "Cursor",
    )


def test_the_component_declares_no_state_environment() -> None:
    """State paths are passed on the editor command line and overlays, not through state environment bindings."""
    assert DEFINITION.state_environment() == ()


def test_the_component_declares_no_secret_input() -> None:
    """The desktop surface signs in interactively and declares no launcher secret input."""
    assert DEFINITION.secret_inputs() == ()


@pytest.mark.parametrize("platform", ["linux-amd64", "linux-arm64"])
def test_a_complete_lock_table_declares_no_separate_artifact(platform: str) -> None:
    """The installation is the surface's own package, so a valid table yields no ancillary artifact."""
    assert DEFINITION.locked_artifacts(lock_table(), platform) == ()


def test_a_lock_table_for_an_unsupported_platform_is_refused() -> None:
    """A capsule platform outside ``linux-amd64`` and ``linux-arm64`` raises ``CliError``."""
    with pytest.raises(CliError, match="darwin-arm64"):
        DEFINITION.locked_artifacts(lock_table(), "darwin-arm64")


@pytest.mark.parametrize(("field", "value"), [
    ("delivery-policy", "base-image"),
    ("acquisition-authorization", "other-download"),
    ("terms-url", "https://example.invalid/terms"),
    ("version", ""),
    ("version", "9.8.7 rc1"),
    ("url", ""),
    ("url", "http://downloads.example.test/cursor_9.8.7_amd64.deb"),
    ("url", "file:///tmp/cursor_9.8.7_amd64.deb"),
    ("url", "https://user@downloads.example.test/cursor_9.8.7_amd64.deb"),
    ("url", "https://downloads.example.test:bad/cursor_9.8.7_amd64.deb"),
    ("url", "https://downloads.example.test/cursor_9.8.7_amd64.deb?sig=1"),
    ("sha256", ""),
    ("sha256", "z" * 64),
])
def test_a_lock_table_with_a_changed_acquisition_field_is_refused(field: str, value: str) -> None:
    """A table whose delivery, consent, terms, version, HTTPS URL or SHA-256 digest is invalid raises ``CliError``."""
    table = lock_table()
    table[field] = value

    with pytest.raises(CliError):
        DEFINITION.locked_artifacts(table, "linux-amd64")


def test_the_surface_runs_through_the_vscode_adapter_from_its_own_installation() -> None:
    """The template names the ``vscode`` adapter, ``/opt/grok-build``, the ``cursor`` binary and its two fixed arguments."""
    template = runtime_template()
    configuration = template.component.configuration

    assert template.component.adapter == "vscode"
    assert (configuration["installation_path"], configuration["launcher"], configuration["additional_arguments"]) == (
        GROK_BUILD_INSTALLATION_PATH, "cursor", ["--no-sandbox", "--password-store=basic"],
    )


def test_state_is_four_checkout_slots() -> None:
    """The component keeps user data, extensions, the agent state under ``~/.cursor`` and a cache."""
    assert logical_state_slots() == (
        "grok-build/user-data", "grok-build/extensions", "grok-build/cursor-state", "grok-build/cache",
    )


@pytest.mark.parametrize(("slot_name", "path", "kind", "sensitivity", "reconstructable", "overlay"), [
    ("user-data", "/ide-user-data", "durable", "credentials", False, False),
    ("extensions", "/ide-extensions", "durable", "personal", False, False),
    ("cursor-state", GROK_BUILD_CURSOR_HOME, "durable", "credentials", False, True),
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
