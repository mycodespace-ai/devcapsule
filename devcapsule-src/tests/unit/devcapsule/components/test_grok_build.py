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


def test_acquisition_is_a_cursor_download_under_its_own_consent() -> None:
    """The acquisition contract names Cursor as vendor, its terms and the ``grok-build-download`` consent."""
    contract = DEFINITION.acquisition()

    assert contract is not None
    assert (contract.authorization, contract.terms_url, contract.vendor) == (
        GROK_BUILD_AUTHORIZATION, GROK_BUILD_TERMS_URL, "Cursor",
    )


def test_a_complete_lock_table_declares_no_separate_artifact() -> None:
    """The installation is the surface's own package, so a valid table yields no ancillary artifact."""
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

    with pytest.raises(CliError):
        DEFINITION.locked_artifacts(table, "linux-amd64")


def test_the_surface_runs_through_the_vscode_adapter_from_its_own_installation() -> None:
    """The template names the ``vscode`` adapter, ``/opt/grok-build``, the ``cursor`` binary and ``--no-sandbox``."""
    configuration = runtime_template().component.configuration

    assert runtime_template().component.adapter == "vscode"
    assert (configuration["installation_path"], configuration["launcher"], configuration["additional_arguments"]) == (
        GROK_BUILD_INSTALLATION_PATH, "cursor", ["--no-sandbox"],
    )


def test_state_is_four_checkout_slots() -> None:
    """The component keeps user data, extensions, the agent state under ``~/.cursor`` and a cache."""
    assert logical_state_slots() == (
        "grok-build/user-data", "grok-build/extensions", "grok-build/cursor-state", "grok-build/cache",
    )


@pytest.mark.parametrize(("slot_name", "path"), [("user-data", "/ide-user-data"), ("cursor-state", GROK_BUILD_CURSOR_HOME)])
def test_the_slots_that_hold_the_sign_in_and_agent_state_are_credential_sensitive(slot_name: str, path: str) -> None:
    """The user-data slot holds the editor's sign-in and ``~/.cursor`` the agent state: both are ``credentials``."""
    (slot,) = (slot for slot in runtime_template().persistence.state_slots if slot.name == slot_name)

    assert (slot.container_path, slot.sensitivity, slot.permissions) == (path, "credentials", "0700")
