"""Unit tests for Grok Build desktop app (Agents Window) release discovery."""

from __future__ import annotations

from typing import Any

import pytest

from devcapsule.compat import CliError
from devcapsule.components.grok_build_discovery import BASE_URL, GrokBuildDiscovery


def _payload(version: str = "3.37.0", deb_url: str = "https://downloads.cursor.com/example.deb") -> dict[str, Any]:
    return {"version": version, "debUrl": deb_url}


@pytest.mark.parametrize("platform,slug", [("linux-amd64", "linux-x64"), ("linux-arm64", "linux-arm64")])
def test_grok_build_discovery_reports_newer_release(platform: str, slug: str) -> None:
    """Discovery queries the platform endpoint and advertises newer versions."""
    seen: list[str] = []

    def read(url: str) -> Any:
        seen.append(url)
        return _payload("3.37.0")

    report = GrokBuildDiscovery(read).check("3.36.19", platform)
    assert seen == [f"{BASE_URL}/{slug}/cursor"]
    assert report.current.status == "unknown"
    assert len(report.candidates) == 1
    assert report.candidates[0].version == "3.37.0"


def test_grok_build_discovery_reports_current_when_matching() -> None:
    """Matching installed and upstream versions produce no candidates."""
    report = GrokBuildDiscovery(lambda _url: _payload("3.36.19")).check("3.36.19", "linux-amd64")
    assert report.current.status == "available"
    assert report.candidates == ()


@pytest.mark.parametrize(
    "bad_payload",
    [
        [],
        {"debUrl": "https://downloads.cursor.com/a.deb"},
        {"version": "3.37.0", "debUrl": "http://downloads.cursor.com/a.deb"},
        {"version": "3.37.0", "debUrl": "https://user@downloads.cursor.com/a.deb"},
        {"version": "   ", "debUrl": "https://downloads.cursor.com/a.deb"},
    ],
)
def test_grok_build_discovery_rejects_malformed_payloads(bad_payload: Any) -> None:
    """Malformed JSON responses fail discovery cleanly."""
    with pytest.raises(CliError):
        GrokBuildDiscovery(lambda _url: bad_payload).check("3.36.19", "linux-amd64")


def test_grok_build_discovery_wraps_network_errors() -> None:
    """Network I/O errors become CliError."""
    def offline(url: str) -> Any:
        raise OSError(f"offline: {url}")

    with pytest.raises(CliError):
        GrokBuildDiscovery(offline).check("3.36.19", "linux-amd64")


def test_grok_build_discovery_refuses_unsupported_platform_before_network() -> None:
    """Unsupported platforms fail before reading the network."""
    def forbidden(url: str) -> Any:
        raise AssertionError(f"should not fetch {url}")

    with pytest.raises(CliError):
        GrokBuildDiscovery(forbidden).check("3.36.19", "darwin-arm64")
