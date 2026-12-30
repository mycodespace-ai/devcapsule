"""Unit tests for Grok Build desktop app (Agents Window) release discovery."""

from __future__ import annotations

from typing import Any

import pytest

from devcapsule.compat import CliError
from devcapsule.components.grok_build_discovery import BASE_URL, GrokBuildDiscovery, read_json


def _payload(version: str = "1.2.4", deb_url: str = "https://downloads.cursor.com/example.deb") -> dict[str, Any]:
    return {"version": version, "debUrl": deb_url}


@pytest.mark.parametrize("platform,slug", [("linux-amd64", "linux-x64"), ("linux-arm64", "linux-arm64")])
def test_grok_build_discovery_reports_newer_release(platform: str, slug: str) -> None:
    """Discovery queries the platform endpoint and advertises newer versions."""
    seen: list[str] = []

    def read(url: str) -> Any:
        seen.append(url)
        return _payload("1.2.4")

    report = GrokBuildDiscovery(read).check("1.2.3", platform)
    assert seen == [f"{BASE_URL}/{slug}/cursor"]
    assert report.current.status == "unknown"
    assert len(report.candidates) == 1
    assert report.candidates[0].version == "1.2.4"


def test_grok_build_discovery_reports_current_when_matching() -> None:
    """Matching installed and upstream versions produce no candidates."""
    report = GrokBuildDiscovery(lambda _url: _payload("1.2.3")).check("1.2.3", "linux-amd64")
    assert report.current.status == "available"
    assert report.candidates == ()


def test_grok_build_discovery_offers_no_downgrade_when_feed_names_an_older_release() -> None:
    """When the upstream feed returns an older version than installed, discovery emits no downgrade candidate."""
    report = GrokBuildDiscovery(lambda _url: _payload("1.2.2")).check("1.2.3", "linux-amd64")
    assert report.current.status == "unknown"
    assert report.candidates == ()


@pytest.mark.parametrize("current", ["", "insiders", "1.2"])
def test_grok_build_discovery_rejects_malformed_current_version(current: str) -> None:
    """A non-semver installed version fails discovery cleanly."""
    with pytest.raises(CliError):
        GrokBuildDiscovery(lambda _url: _payload("1.2.4")).check(current, "linux-amd64")


@pytest.mark.parametrize(
    "bad_payload",
    [
        [],
        {"debUrl": "https://downloads.cursor.com/a.deb"},
        {"version": "1.2.4"},
        {"version": "insiders", "debUrl": "https://downloads.cursor.com/a.deb"},
        {"version": "1.2.4-beta.1", "debUrl": "https://downloads.cursor.com/a.deb"},
        {"version": "1.2.4", "debUrl": "http://downloads.cursor.com/a.deb"},
        {"version": "1.2.4", "debUrl": "https://user@downloads.cursor.com/a.deb"},
        {"version": "1.2.4", "debUrl": "https://downloads.cursor.com:bad/a.deb"},
        {"version": "1.2.4", "debUrl": "https://downloads.cursor.com/a.deb?sig=1"},
        {"version": "1.2.4", "debUrl": "https://downloads.cursor.com/a.tar.gz"},
        {"version": "   ", "debUrl": "https://downloads.cursor.com/a.deb"},
    ],
)
def test_grok_build_discovery_rejects_malformed_payloads(bad_payload: Any) -> None:
    """Malformed JSON responses fail discovery cleanly."""
    with pytest.raises(CliError):
        GrokBuildDiscovery(lambda _url: bad_payload).check("1.2.3", "linux-amd64")


def test_grok_build_discovery_wraps_network_errors() -> None:
    """Network I/O errors become CliError."""
    def offline(url: str) -> Any:
        raise OSError(f"offline: {url}")

    with pytest.raises(CliError):
        GrokBuildDiscovery(offline).check("1.2.3", "linux-amd64")


def test_grok_build_discovery_refuses_unsupported_platform_before_network() -> None:
    """Unsupported platforms fail before reading the network."""
    def forbidden(url: str) -> Any:
        raise AssertionError(f"should not fetch {url}")

    with pytest.raises(CliError):
        GrokBuildDiscovery(forbidden).check("1.2.3", "darwin-arm64")


@pytest.mark.parametrize("url", ["http://127.0.0.1/cursor", "file:///etc/passwd"])
def test_read_json_refuses_a_non_https_url_before_opening_a_connection(url: str) -> None:
    """``read_json`` rejects non-HTTPS schemes before opening any transport."""
    with pytest.raises(ValueError):
        read_json(url)
