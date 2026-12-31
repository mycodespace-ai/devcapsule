"""Unit tests of ``devcapsule/components/claude_code.py``: the upgrade channel the component declares."""

from __future__ import annotations

from devcapsule.components.claude_channel import ClaudeChannel, read_release_text
from devcapsule.components.claude_code import CLAUDE_CODE_INSTALLER, ClaudeCodeComponent


def test_the_component_installs_upgrades_through_the_vendor_channel() -> None:
    """The distribution channel reads the vendor feed and carries the component's own installer fields."""
    assert ClaudeCodeComponent().distribution_channel() == ClaudeChannel(read_release_text, CLAUDE_CODE_INSTALLER)


def test_the_component_states_no_reason_for_a_missing_channel() -> None:
    """A component with a distribution channel has no omission to explain."""
    assert ClaudeCodeComponent().channel_omission_reason() is None


def test_the_installer_fields_pass_the_component_s_own_lock_validation() -> None:
    """A pin built from the installer fields is one the component accepts as a locked artifact."""
    pin = {
        **CLAUDE_CODE_INSTALLER,
        "version": "2.1.358",
        "artifacts": {"linux-amd64": {"url": "https://downloads.claude.ai/claude-code-releases/2.1.358/linux-x64/claude",
                                      "sha256": "a" * 64}},
    }

    artifact, = ClaudeCodeComponent().locked_artifacts(pin, "linux-amd64")

    assert (artifact.version, artifact.sha256, artifact.destination) == ("2.1.358", "a" * 64, "/opt/claude/bin/claude")
