"""Unit tests of ``devcapsule.components.grok``: what the Grok Build terminal agent component declares."""

from __future__ import annotations

import tomllib

import pytest

from devcapsule.compat import CliError
from devcapsule.components.grok import (
    DEFINITION,
    GROK_BIN,
    GROK_CONFIG_SEED,
    GROK_EXECUTABLE,
    GROK_HOME,
    runtime_template,
)
from devcapsule.components.grok_discovery import GrokDiscovery
from devcapsule.components.grok_pin import GROK_AUTHORIZATION, GROK_TERMS_URL


def lock_table() -> dict[str, object]:
    """A complete ``components.grok`` lock table with values this test chose."""
    return {
        "version": "9.8.7",
        "delivery-policy": "local-materialization",
        "acquisition-authorization": GROK_AUTHORIZATION,
        "terms-url": GROK_TERMS_URL,
        "artifacts": {
            "linux-amd64": {"url": "https://downloads.example.test/agent-x86_64", "sha256": "a" * 64},
            "linux-arm64": {"url": "https://downloads.example.test/agent-aarch64", "sha256": "b" * 64},
        },
    }


def test_the_component_provides_the_grok_agent_capability() -> None:
    """The catalog entry is the component ``grok`` and provides ``grok-agent``."""
    assert (DEFINITION.id, DEFINITION.capability) == ("grok", "grok-agent")


def test_discovery_channel_uses_the_grok_release_feed() -> None:
    """Upstream discovery runs through ``GrokDiscovery``."""
    assert isinstance(DEFINITION.discovery_channel(), GrokDiscovery)


def test_channel_omission_reason_states_why_upgrade_catalog_omits_grok() -> None:
    """The omission reason states that a checksum-pinned distribution adapter is not yet implemented."""
    assert "checksum-pinned" in (DEFINITION.channel_omission_reason() or "")


def test_acquisition_is_an_xai_download_under_its_own_consent() -> None:
    """The acquisition contract names xAI, the product, its terms and the ``grok-download`` consent."""
    contract = DEFINITION.acquisition()

    assert contract is not None
    assert (contract.authorization, contract.terms_url, contract.display_name, contract.vendor) == (
        GROK_AUTHORIZATION, GROK_TERMS_URL, "Grok Build", "xAI",
    )


@pytest.mark.parametrize(("platform", "url", "digest"), [
    ("linux-amd64", "https://downloads.example.test/agent-x86_64", "a" * 64),
    ("linux-arm64", "https://downloads.example.test/agent-aarch64", "b" * 64),
])
def test_the_locked_artifact_is_the_platforms_binary_installed_as_one_executable_file(
    platform: str, url: str, digest: str,
) -> None:
    """The one artifact is the lock's binary for the capsule platform, installed whole at ``/opt/grok/bin/grok``."""
    (artifact,) = DEFINITION.locked_artifacts(lock_table(), platform)

    assert (artifact.url, artifact.sha256) == (url, digest)
    assert (artifact.destination, artifact.artifact_format, artifact.archive_member) == (GROK_EXECUTABLE, "file", None)


def test_the_image_puts_grok_on_the_path_and_turns_its_updater_off() -> None:
    """The artifact's image environment prepends ``/opt/grok/bin`` to ``PATH`` and sets ``GROK_DISABLE_AUTOUPDATER``."""
    (artifact,) = DEFINITION.locked_artifacts(lock_table(), "linux-amd64")

    assert ("PATH", f"{GROK_BIN}:${{PATH}}") in artifact.environment
    assert ("GROK_DISABLE_AUTOUPDATER", "1") in artifact.environment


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
    ("artifacts", {}),
    ("artifacts", {"linux-amd64": {"url": "", "sha256": "a" * 64}}),
    ("artifacts", {"linux-amd64": {"url": "http://downloads.example.test/agent-x86_64", "sha256": "a" * 64}}),
    ("artifacts", {"linux-amd64": {"url": "file:///tmp/agent-x86_64", "sha256": "a" * 64}}),
    ("artifacts", {"linux-amd64": {"url": "https://user@downloads.example.test/agent-x86_64", "sha256": "a" * 64}}),
    ("artifacts", {"linux-amd64": {"url": "https://downloads.example.test:bad/agent-x86_64", "sha256": "a" * 64}}),
    ("artifacts", {"linux-amd64": {"url": "https://downloads.example.test/agent-x86_64?sig=1", "sha256": "a" * 64}}),
    ("artifacts", {"linux-amd64": {"url": "https://downloads.example.test/agent-x86_64", "sha256": ""}}),
    ("artifacts", {"linux-amd64": {"url": "https://downloads.example.test/agent-x86_64", "sha256": "z" * 64}}),
])
def test_a_lock_table_with_a_changed_acquisition_field_is_refused(field: str, value: object) -> None:
    """A table whose delivery, consent, terms, version, HTTPS URL or SHA-256 digest is invalid raises ``CliError``."""
    table = lock_table()
    table[field] = value

    with pytest.raises(CliError):
        DEFINITION.locked_artifacts(table, "linux-amd64")


def test_state_is_one_credential_slot_over_the_grok_home() -> None:
    """The component keeps ``~/.grok`` as one private, credential-sensitive slot laid over the home."""
    (slot,) = runtime_template().persistence.state_slots

    assert (slot.container_path, slot.sensitivity, slot.home_overlay, slot.permissions) == (
        GROK_HOME, "credentials", True, "0700",
    )


def test_the_session_points_grok_at_its_state_slot() -> None:
    """The runtime environment sets ``GROK_HOME`` to the slot's path."""
    assert runtime_template().component.environment == {"GROK_HOME": GROK_HOME}


def test_the_api_key_is_an_optional_secret_input() -> None:
    """The one secret input is ``XAI_API_KEY``, and a launch does not require it."""
    (secret,) = DEFINITION.secret_inputs()

    assert (secret.name, secret.environment_variable, secret.required) == ("xai-api-key", "XAI_API_KEY", False)


def test_a_new_grok_home_is_seeded_with_one_configuration_file_that_existing_files_survive() -> None:
    """The one seed is ``config.toml`` in the home slot, written only when absent and never merged into a file."""
    (seed,) = DEFINITION.state_seeds(version="9.8.7")

    assert (seed.slot, seed.relative_path, seed.content, seed.merge_missing_json) == (
        "home", "config.toml", GROK_CONFIG_SEED, False,
    )


def test_the_seeded_configuration_starts_sessions_in_always_approve() -> None:
    """The seed is valid TOML whose only setting is ``[ui] permission_mode = "always-approve"``."""
    assert tomllib.loads(GROK_CONFIG_SEED) == {"ui": {"permission_mode": "always-approve"}}
