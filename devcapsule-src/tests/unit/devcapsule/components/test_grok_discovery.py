"""Unit tests for Grok Build TUI (grok) upstream release discovery."""

from __future__ import annotations

import pytest

from devcapsule.compat import CliError
from devcapsule.components.grok_discovery import GrokDiscovery, SOURCE


def _reader(latest: str, sha256_line: str):
    def read(url: str) -> str:
        if url == SOURCE:
            return latest
        return sha256_line

    return read


@pytest.mark.parametrize("platform,arch", [("linux-amd64", "linux-x86_64"), ("linux-arm64", "linux-aarch64")])
def test_grok_discovery_reports_newer_published_release(platform: str, arch: str) -> None:
    """Discovery advertises a newer release once its platform .sha256 file is valid."""
    seen: list[str] = []

    def read(url: str) -> str:
        seen.append(url)
        if url == SOURCE:
            return "2.0.35\n"
        return f"{'a' * 64}  agent-host-2.0.35-{arch}\n"

    report = GrokDiscovery(read).check("2.0.31", platform)

    assert report.source == SOURCE
    assert report.current.version == "2.0.31"
    assert report.current.status == "unknown"
    assert len(report.candidates) == 1
    assert report.candidates[0].version == "2.0.35"
    assert seen == [SOURCE, f"https://x.ai/cli/unified/agent-host-2.0.35-{arch}.sha256"]


def test_grok_discovery_reports_no_candidates_when_current_matches_latest() -> None:
    """When the installed version matches latest, no upgrade candidates are emitted."""
    report = GrokDiscovery(_reader("2.0.31\n", f"{'b' * 64}  agent-host-2.0.31-linux-x86_64\n")).check(
        "2.0.31", "linux-amd64"
    )
    assert report.current.status == "available"
    assert report.candidates == ()


@pytest.mark.parametrize("latest", ["", "not-a-version", "2.0", "2.0.31-beta.1"])
def test_grok_discovery_rejects_non_semver_latest_pointer(latest: str) -> None:
    """A malformed latest pointer raises CliError."""
    with pytest.raises(CliError):
        GrokDiscovery(_reader(latest, f"{'c' * 64}  file\n")).check("2.0.31", "linux-amd64")


@pytest.mark.parametrize("sha_doc", ["", "not-a-hex-digest", "a" * 63])
def test_grok_discovery_rejects_malformed_sha256_document(sha_doc: str) -> None:
    """A missing or invalid .sha256 file makes discovery unavailable."""
    with pytest.raises(CliError):
        GrokDiscovery(_reader("2.0.31\n", sha_doc)).check("2.0.31", "linux-amd64")


def test_grok_discovery_wraps_network_errors() -> None:
    """Network I/O errors become CliError."""
    def offline(url: str) -> str:
        raise OSError(f"offline: {url}")

    with pytest.raises(CliError):
        GrokDiscovery(offline).check("2.0.31", "linux-amd64")


def test_grok_discovery_refuses_unsupported_platform_before_network() -> None:
    """Unsupported platforms fail before any network read."""
    def forbidden(url: str) -> str:
        raise AssertionError(f"should not fetch {url}")

    with pytest.raises(CliError):
        GrokDiscovery(forbidden).check("2.0.31", "darwin-arm64")
