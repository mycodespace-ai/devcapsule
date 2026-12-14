"""GitHub CLI discovery consumes release metadata supplied by its caller."""
from __future__ import annotations

from typing import Any

import pytest

from devcapsule.compat import CliError
from devcapsule.components.gh_discovery import GhDiscovery


def release(version: str = "1.10.0") -> dict[str, Any]:
    """Build both platform assets and their checksum list for one synthetic release."""
    names = [f"gh_{version}_linux_{arch}.tar.gz" for arch in ("amd64", "arm64")]
    names.append(f"gh_{version}_checksums.txt")
    return {
        "tag_name": f"v{version}", "draft": False, "prerelease": False,
        "assets": [{"name": name, "browser_download_url": f"https://example.test/{name}"} for name in names],
    }


@pytest.mark.parametrize("platform", ["linux-amd64", "linux-arm64"])
def test_a_newer_stable_release_is_reported_available_on_both_capsule_platforms(platform: str) -> None:
    """A stable release with both required assets offers a numerically newer version."""
    latest = "1.10.0"
    report = GhDiscovery(lambda: release(latest)).check("1.9.9", platform)
    assert report.source == "https://api.github.com/repos/cli/cli/releases/latest"
    assert [(item.version, item.status) for item in report.candidates] == [(latest, "available")]
    assert report.current.status == "unknown"


@pytest.mark.parametrize("current,status", [("1.10.0", "available"), ("1.11.0", "unknown")])
def test_an_equal_or_older_release_does_not_offer_a_downgrade(current: str, status: str) -> None:
    """A current or newer installation receives no candidate."""
    report = GhDiscovery(lambda: release()).check(current, "linux-amd64")
    assert report.candidates == ()
    assert report.current.status == status


@pytest.mark.parametrize("field", ["draft", "prerelease"])
@pytest.mark.parametrize("invalid", [True, 0, "missing"])
def test_both_release_flags_must_be_present_and_false(field: str, invalid: object) -> None:
    """Only explicit false booleans identify a published stable release."""
    payload = release()
    if invalid == "missing":
        del payload[field]
    else:
        payload[field] = invalid
    with pytest.raises(CliError):
        GhDiscovery(lambda: payload).check("1.9.9", "linux-amd64")


@pytest.mark.parametrize("tag", ["1.10.0", "v1.10.0-rc1", "v1.10", "v1.10.0.1", None])
def test_tags_require_a_v_and_three_numeric_parts(tag: str | None) -> None:
    """Even a release with matching assets needs an exact stable version tag."""
    payload = release(tag.removeprefix("v") if tag else "1.10.0")
    payload["tag_name"] = tag
    with pytest.raises(CliError):
        GhDiscovery(lambda: payload).check("1.9.9", "linux-amd64")


def test_a_non_object_release_is_unavailable() -> None:
    """Discovery reports a malformed release document as a command error."""
    with pytest.raises(CliError):
        GhDiscovery(lambda: []).check("1.9.9", "linux-amd64")


def test_a_malformed_installed_version_is_unavailable() -> None:
    """A two-part installation version cannot be compared to a GitHub CLI release."""
    with pytest.raises(CliError):
        GhDiscovery(release).check("1.9", "linux-amd64")


def test_assets_must_be_a_list() -> None:
    """An iterable of valid assets must use the JSON array shape."""
    payload = release()
    payload["assets"] = tuple(payload["assets"])
    with pytest.raises(CliError):
        GhDiscovery(lambda: payload).check("1.9.9", "linux-amd64")


@pytest.mark.parametrize("platform,index", [("linux-amd64", 0), ("linux-arm64", 1), ("linux-amd64", 2)])
def test_both_the_selected_archive_and_checksum_list_are_required(platform: str, index: int) -> None:
    """The other architecture's archive cannot replace a missing archive or checksum list."""
    payload = release()
    del payload["assets"][index]
    with pytest.raises(CliError):
        GhDiscovery(lambda: payload).check("1.9.9", platform)


@pytest.mark.parametrize("index,url", [
    (0, "http://example.test/asset"), (2, "https:///asset"), (0, "https://name@example.test/asset"),
    (2, "https://example.test/with space"), (0, None),
])
def test_required_assets_need_valid_download_urls(index: int, url: str | None) -> None:
    """A malformed download URL on either required asset makes discovery unavailable."""
    payload = release()
    payload["assets"][index]["browser_download_url"] = url
    with pytest.raises(CliError):
        GhDiscovery(lambda: payload).check("1.9.9", "linux-amd64")


def test_a_network_failure_raises_an_unavailable_error() -> None:
    """A reader failure becomes an unavailable discovery check."""

    def unavailable() -> dict[str, Any]:
        raise OSError("offline")

    with pytest.raises(CliError):
        GhDiscovery(unavailable).check("1.9.9", "linux-amd64")


def test_an_unsupported_platform_is_refused_without_reading_metadata() -> None:
    """An unsupported platform fails before discovery reads the network."""
    def forbidden() -> dict[str, Any]:
        raise AssertionError("release reader was called")

    with pytest.raises(CliError):
        GhDiscovery(forbidden).check("1.9.9", "darwin-arm64")
