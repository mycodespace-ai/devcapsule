"""Google Cloud CLI discovery consumes release snapshot values supplied by its caller."""
from __future__ import annotations

from typing import Any

import pytest

from devcapsule.compat import CliError
from devcapsule.components.gcloud_discovery import GcloudDiscovery, SOURCE


def snapshot(version: str = "600.0.0") -> dict[str, Any]:
    """Build a minimal rapid-channel components-2.json snapshot."""
    return {
        "version": version,
        "revision": 20261214000000,
        "components": [
            {
                "id": "core",
                "version": {"build_number": 20261214000000, "version_string": "2026.12.14"},
                "data": {"checksum": "a" * 64, "size": 12345},
            }
        ],
    }


@pytest.mark.parametrize("platform", ["linux-amd64", "linux-arm64"])
def test_a_newer_release_is_reported_available_on_both_capsule_platforms(platform: str) -> None:
    """A newer snapshot version appears as an update candidate for either supported Linux platform."""
    channel = GcloudDiscovery(lambda: snapshot("600.0.0"))
    report = channel.check("595.0.0", platform)
    assert report.source == SOURCE
    assert [item.version for item in report.candidates] == ["600.0.0"]
    assert report.current.status == "unknown"


@pytest.mark.parametrize("current", ["600.0.0", "601.0.0"])
def test_an_equal_or_older_snapshot_does_not_offer_a_downgrade(current: str) -> None:
    """Discovery reports no candidates when the installed version equals or exceeds upstream."""
    channel = GcloudDiscovery(lambda: snapshot("600.0.0"))
    report = channel.check(current, "linux-amd64")
    assert report.candidates == ()
    assert report.current.status == ("available" if current == "600.0.0" else "unknown")


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"version": "600.0.0-beta", "components": [{"id": "core", "data": {"checksum": "a" * 64}}]},
        {"version": "600.0.0"},
        {"version": "600.0.0", "components": []},
        {"version": "600.0.0", "components": [{"id": "core", "data": {}}]},
        "not-a-mapping",
    ],
)
def test_malformed_or_incomplete_snapshot_metadata_is_inconclusive(payload: Any) -> None:
    """Malformed, non-dotted, or core-missing snapshot payloads fail visibly instead of claiming up-to-date."""
    channel = GcloudDiscovery(lambda: payload)
    with pytest.raises(CliError, match="Google Cloud CLI discovery unavailable"):
        channel.check("595.0.0", "linux-amd64")


def test_a_network_failure_raises_an_unavailable_error() -> None:
    """An I/O failure while reading upstream metadata becomes a visible unavailable check."""
    def unavailable() -> dict[str, Any]:
        raise OSError("offline")

    with pytest.raises(CliError, match="offline"):
        GcloudDiscovery(unavailable).check("595.0.0", "linux-amd64")


def test_an_unsupported_platform_is_refused_without_reading_metadata() -> None:
    """Platforms outside Linux amd64/arm64 are refused before calling the snapshot reader."""
    def forbidden() -> dict[str, Any]:
        raise AssertionError("snapshot reader was called")

    with pytest.raises(CliError, match="No Google Cloud CLI discovery adapter"):
        GcloudDiscovery(forbidden).check("595.0.0", "darwin-arm64")
