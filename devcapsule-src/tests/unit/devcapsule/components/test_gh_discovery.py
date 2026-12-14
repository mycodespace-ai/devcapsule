"""GitHub CLI (``gh``) discovery consumes release metadata supplied by its caller."""
from __future__ import annotations

from typing import Any

import pytest

from devcapsule.compat import CliError
from devcapsule.components.gh_discovery import GhDiscovery, SOURCE


def release(version: str = "2.110.0") -> dict[str, Any]:
    """Build a minimal stable GitHub release object with amd64, arm64, and checksums assets."""
    base = f"https://github.com/cli/cli/releases/download/v{version}"
    return {
        "tag_name": f"v{version}",
        "draft": False,
        "prerelease": False,
        "assets": [
            {"name": f"gh_{version}_linux_amd64.tar.gz", "browser_download_url": f"{base}/gh_{version}_linux_amd64.tar.gz"},
            {"name": f"gh_{version}_linux_arm64.tar.gz", "browser_download_url": f"{base}/gh_{version}_linux_arm64.tar.gz"},
            {"name": f"gh_{version}_checksums.txt", "browser_download_url": f"{base}/gh_{version}_checksums.txt"},
        ],
    }


@pytest.mark.parametrize("platform", ["linux-amd64", "linux-arm64"])
def test_a_newer_stable_release_is_reported_available_on_both_capsule_platforms(platform: str) -> None:
    """A newer stable release carrying platform archive and checksums assets appears as a candidate."""
    channel = GhDiscovery(lambda: release("2.110.0"))
    report = channel.check("2.107.0", platform)
    assert report.source == SOURCE
    assert [item.version for item in report.candidates] == ["2.110.0"]
    assert report.current.status == "unknown"


@pytest.mark.parametrize("current", ["2.110.0", "2.111.0"])
def test_an_equal_or_older_release_does_not_offer_a_downgrade(current: str) -> None:
    """Discovery reports no candidates when the installed version equals or exceeds upstream."""
    channel = GhDiscovery(lambda: release("2.110.0"))
    report = channel.check(current, "linux-amd64")
    assert report.candidates == ()
    assert report.current.status == ("available" if current == "2.110.0" else "unknown")


@pytest.mark.parametrize(
    "payload",
    [
        "not-a-mapping",
        {},
        {"tag_name": "v2.110.0", "draft": True, "prerelease": False, "assets": []},
        {"tag_name": "v2.110.0", "draft": False, "prerelease": True, "assets": []},
        {"tag_name": "2.110.0", "draft": False, "prerelease": False, "assets": []},
        {"tag_name": "v2.110.0-rc1", "draft": False, "prerelease": False, "assets": []},
        {"tag_name": "v2.110.0", "draft": False, "prerelease": False, "assets": "not-a-list"},
        {
            "tag_name": "v2.110.0",
            "draft": False,
            "prerelease": False,
            "assets": [
                {"name": "gh_2.110.0_linux_amd64.tar.gz", "browser_download_url": "https://example.test/gh.tar.gz"},
            ],
        },
        {
            "tag_name": "v2.110.0",
            "draft": False,
            "prerelease": False,
            "assets": [
                {"name": "gh_2.110.0_linux_amd64.tar.gz", "browser_download_url": "http://insecure.example/gh.tar.gz"},
                {"name": "gh_2.110.0_checksums.txt", "browser_download_url": "https://example.test/checksums.txt"},
            ],
        },
    ],
)
def test_malformed_draft_prerelease_or_incomplete_release_metadata_is_inconclusive(payload: Any) -> None:
    """Drafts, prereleases, bad tags, or missing platform/checksum assets fail visibly as unavailable."""
    channel = GhDiscovery(lambda: payload)
    with pytest.raises(CliError, match="GitHub CLI discovery unavailable"):
        channel.check("2.107.0", "linux-amd64")


def test_a_network_failure_raises_an_unavailable_error() -> None:
    """An I/O failure while reading upstream metadata becomes a visible unavailable check."""
    def unavailable() -> dict[str, Any]:
        raise OSError("offline")

    with pytest.raises(CliError, match="offline"):
        GhDiscovery(unavailable).check("2.107.0", "linux-amd64")


def test_an_unsupported_platform_is_refused_without_reading_metadata() -> None:
    """Platforms outside Linux amd64/arm64 are refused before calling the release reader."""
    def forbidden() -> dict[str, Any]:
        raise AssertionError("release reader was called")

    with pytest.raises(CliError, match="No GitHub CLI discovery adapter"):
        GhDiscovery(forbidden).check("2.107.0", "darwin-arm64")
