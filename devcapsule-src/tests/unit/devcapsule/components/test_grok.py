"""Unit tests for the Grok Build TUI (grok) coding agent component."""

from __future__ import annotations

import inspect
from types import SimpleNamespace
from pathlib import Path

import pytest

from devcapsule.commands.project import _seed_component_state
from devcapsule.compat import CliError
from devcapsule.components import ComponentDefinition
from devcapsule.components.grok import (
    DEFINITION,
    GROK_BIN,
    GROK_CONFIG_SEED,
    GROK_EXECUTABLE,
    GROK_HOME,
    GrokComponent,
    runtime_template,
)
from devcapsule.components.grok_pin import (
    GROK_AUTHORIZATION,
    GROK_TERMS_URL,
    PINS,
)
from devcapsule.configuration.trust import channels_for


def _locked_metadata(platform: str = "linux-amd64") -> dict[str, object]:
    return dict(PINS[platform])


@pytest.mark.parametrize("platform", ["linux-amd64", "linux-arm64"])
def test_grok_declares_direct_pinned_local_acquisition(platform: str) -> None:
    """Grok Build pins its unified binary for both supported Linux architectures."""
    assert issubclass(GrokComponent, ComponentDefinition)
    assert not inspect.isabstract(GrokComponent)

    artifact, = DEFINITION.locked_artifacts(_locked_metadata(platform), platform)

    assert DEFINITION.id == "grok"
    assert DEFINITION.capability == "grok-agent"
    assert DEFINITION.channel_omission_reason()
    assert artifact.destination == GROK_EXECUTABLE
    assert artifact.artifact_format == "file"
    assert artifact.archive_member is None
    assert ("PATH", f"{GROK_BIN}:${{PATH}}") in artifact.environment
    assert ("GROK_DISABLE_AUTOUPDATER", "1") in artifact.environment


def test_grok_acquisition_contract_and_trust_channel() -> None:
    """Grok Build declares an xAI acquisition contract and derives an xAI trust channel."""
    contract = DEFINITION.acquisition()
    assert contract is not None
    assert contract.authorization == GROK_AUTHORIZATION
    assert contract.terms_url == GROK_TERMS_URL
    assert contract.vendor == "xAI"
    assert contract.display_name == "Grok Build"

    lock = {
        "platform": "linux-amd64",
        "base": {"reference": "docker.io/mycodespaceai/devcapsule-base@sha256:" + "a" * 64},
        "components": {
            "interactive-surface": "xfce4-terminal",
            "grok": _locked_metadata("linux-amd64"),
        },
    }
    channels = channels_for(lock)
    assert "grok" in channels
    assert channels["grok"].vendor == "xAI"
    assert channels["grok"].origins == ("https://x.ai",)
    assert channels["grok"].terms_url == GROK_TERMS_URL
    assert channels["grok"].authorization == GROK_AUTHORIZATION


def test_grok_state_is_persistent_and_credential_sensitive() -> None:
    """Grok Build persists ~/.grok as credential-sensitive checkout state via GROK_HOME."""
    template = runtime_template()
    slot, = template.persistence.state_slots

    assert template.component.environment == {"GROK_HOME": GROK_HOME}
    assert slot.container_path == GROK_HOME
    assert slot.sensitivity == "credentials"
    assert slot.home_overlay is True
    assert slot.permissions == "0700"

    secret, = DEFINITION.secret_inputs()
    assert secret.name == "xai-api-key"
    assert secret.environment_variable == "XAI_API_KEY"
    assert secret.required is False


def test_grok_seeds_always_approve_config_once_and_preserves_user_edits(tmp_path: Path) -> None:
    """DevCapsule seeds config.toml with always-approve when absent and never overwrites user edits."""
    slot_dir = tmp_path / "grok-home"
    slot_dir.mkdir()
    _seed_component_state(slot_dir, SimpleNamespace(component_id="grok", slot_name="home"), version="2.0.31")

    config_path = slot_dir / "config.toml"
    assert config_path.read_text(encoding="utf-8") == GROK_CONFIG_SEED
    assert 'permission_mode = "always-approve"' in config_path.read_text(encoding="utf-8")

    custom = '[ui]\npermission_mode = "ask"\n'
    config_path.write_text(custom, encoding="utf-8")
    _seed_component_state(slot_dir, SimpleNamespace(component_id="grok", slot_name="home"), version="2.0.31")
    assert config_path.read_text(encoding="utf-8") == custom


@pytest.mark.parametrize(
    "field,value",
    [
        ("delivery-policy", "base-image"),
        ("acquisition-authorization", "wrong-auth"),
        ("terms-url", "https://example.invalid/terms"),
        ("version", ""),
        ("artifacts", {}),
    ],
)
def test_grok_rejects_malformed_lock_metadata(field: str, value: object) -> None:
    """Invalid delivery policy, authorization, terms, version, or artifacts fail loudly."""
    metadata = _locked_metadata("linux-amd64")
    metadata[field] = value
    with pytest.raises(CliError):
        DEFINITION.locked_artifacts(metadata, "linux-amd64")
