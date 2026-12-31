"""Unit tests of ``devcapsule/components/claude_code.py``: the upgrade channel the component declares."""

from __future__ import annotations

import pytest

from devcapsule.components.claude_channel import ClaudeChannel, read_release_text
from devcapsule.components.claude_code import (
    CLAUDE_CODE_BIN,
    CLAUDE_CODE_EXECUTABLE,
    CLAUDE_CODE_INSTALLER,
    ClaudeCodeComponent,
)
from devcapsule.components.discovery import ClaudeDiscovery


def test_the_component_installs_upgrades_through_the_vendor_channel() -> None:
    """The distribution channel reads the vendor feed and carries the component's own installer fields."""
    assert ClaudeCodeComponent().distribution_channel() == ClaudeChannel(read_release_text, CLAUDE_CODE_INSTALLER)


def test_the_component_keeps_the_read_only_discovery_adapter_for_status_checks() -> None:
    """Discovery still returns ``ClaudeDiscovery`` until the status adapter tests take injected readers."""
    assert isinstance(ClaudeCodeComponent().discovery_channel(), ClaudeDiscovery)


def test_the_component_states_no_reason_for_a_missing_channel() -> None:
    """A component with a distribution channel has no omission to explain."""
    assert ClaudeCodeComponent().channel_omission_reason() is None


@pytest.mark.parametrize(
    ("platform", "directory"),
    [("linux-amd64", "linux-x64"), ("linux-arm64", "linux-arm64")],
)
def test_the_installer_fields_pass_the_component_s_own_lock_validation(platform: str, directory: str) -> None:
    """A pin built from the installer fields is one the component accepts as a locked executable file."""
    pin = {
        **CLAUDE_CODE_INSTALLER,
        "version": "9.8.7",
        "artifacts": {
            platform: {
                "url": f"https://downloads.claude.ai/claude-code-releases/9.8.7/{directory}/claude",
                "sha256": "a" * 64,
            }
        },
    }

    (artifact,) = ClaudeCodeComponent().locked_artifacts(pin, platform)

    assert (artifact.version, artifact.sha256, artifact.destination, artifact.artifact_format, artifact.environment) == (
        "9.8.7",
        "a" * 64,
        CLAUDE_CODE_EXECUTABLE,
        "file",
        (("PATH", f"{CLAUDE_CODE_BIN}:${{PATH}}"), ("DISABLE_UPDATES", "1")),
    )
