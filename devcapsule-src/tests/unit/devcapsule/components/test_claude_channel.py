"""Unit tests of ``devcapsule/components/claude_channel.py``: release discovery and exact pin selection."""

from __future__ import annotations

from collections.abc import Callable, Mapping
import json

import pytest

from devcapsule.compat import CliError
from devcapsule.components.channels import ChannelVersion
from devcapsule.components.claude_channel import RELEASES, SOURCE, ClaudeChannel

INSTALLER = {"delivery-policy": "local-materialization", "acquisition-authorization": "claude-code-download"}
AMD64_SUM = "a" * 64
ARM64_SUM = "b" * 64


def manifest(version: str, /, **changes: object) -> str:
    """Serialize a release manifest for ``version`` with both Linux platforms; ``changes`` replace top-level keys."""
    document: dict[str, object] = {
        "version": version,
        "platforms": {
            "linux-x64": {"binary": "claude", "checksum": AMD64_SUM, "size": 1},
            "linux-arm64": {"binary": "claude", "checksum": ARM64_SUM, "size": 1},
        },
    }
    document.update(changes)
    return json.dumps(document)


def feed(documents: Mapping[str, str]) -> Callable[[str], str]:
    """Return a reader that serves ``documents`` by path below the release root and fails for any other URL."""

    def read(url: str) -> str:
        path = url.removeprefix(RELEASES + "/")
        if path == url or path not in documents:
            raise OSError(f"HTTP Error 404: {url}")
        return documents[path]

    return read


def channel(documents: Mapping[str, str]) -> ClaudeChannel:
    """Build the channel under test over ``documents``."""
    return ClaudeChannel(feed(documents), INSTALLER)


RELEASED = {
    "latest": "2.1.358\n",
    "stable": "2.1.352\n",
    "2.1.358/manifest.json": manifest("2.1.358"),
    "2.1.352/manifest.json": manifest("2.1.352"),
}


def test_check_offers_the_latest_release_when_it_is_newer() -> None:
    """A newer ``latest`` pointer with a platform checksum is the one candidate."""
    report = channel(RELEASED).check("2.1.353", "linux-amd64")

    assert (report.source, report.current.status, report.candidates) == (
        SOURCE, "unknown", (ChannelVersion("2.1.358", "available", "Vendor latest channel"),),
    )


def test_check_offers_nothing_when_the_current_version_is_the_latest() -> None:
    """The current version is reported as available and no candidate follows."""
    report = channel(RELEASED).check("2.1.358", "linux-amd64")

    assert (report.current.status, report.candidates) == ("available", ())


def test_check_does_not_offer_a_downgrade() -> None:
    """A ``latest`` pointer older than the current version yields no candidate."""
    report = channel(RELEASED).check("2.2.0", "linux-amd64")

    assert report.candidates == ()


def test_check_refuses_a_latest_release_without_the_platform_checksum() -> None:
    """A manifest that lacks the platform makes discovery unavailable instead of offering the version."""
    documents = {**RELEASED, "2.1.358/manifest.json": manifest("2.1.358", platforms={})}

    with pytest.raises(CliError, match="Vendor discovery unavailable"):
        channel(documents).check("2.1.353", "linux-amd64")


@pytest.mark.parametrize(("label", "version"), [("latest", "2.1.358"), ("stable", "2.1.352")])
def test_select_resolves_a_moving_pointer_to_its_exact_release(label: str, version: str) -> None:
    """``latest`` and ``stable`` become the exact version their pointer names, with that label in the detail."""
    selection = channel(RELEASED).select(label, "linux-amd64")

    assert (selection.metadata["version"], selection.detail) == (version, f"Vendor {label} channel")


def test_select_builds_the_pin_from_the_installer_fields_and_the_manifest() -> None:
    """The pin keeps the installer fields and takes only version, URL and SHA-256 from the release."""
    selection = channel(RELEASED).select("2.1.358", "linux-arm64")

    assert (selection.metadata, selection.platforms, selection.status) == (
        {
            **INSTALLER,
            "version": "2.1.358",
            "artifacts": {"linux-arm64": {"url": f"{RELEASES}/2.1.358/linux-arm64/claude", "sha256": ARM64_SUM}},
        },
        ("linux-arm64",),
        "available",
    )


def test_select_lowercases_the_published_checksum() -> None:
    """An upper-case digest in the manifest becomes the lower-case digest the lock expects."""
    platforms = {"linux-x64": {"binary": "claude", "checksum": "AB" * 32}}
    documents = {"2.1.358/manifest.json": manifest("2.1.358", platforms=platforms)}

    selection = channel(documents).select("2.1.358", "linux-amd64")

    assert selection.metadata["artifacts"]["linux-amd64"]["sha256"] == "ab" * 32


def test_select_refuses_a_platform_without_a_distribution() -> None:
    """A platform outside the two Linux capsules is refused before any read."""
    with pytest.raises(CliError, match="no distribution for darwin-arm64"):
        channel({}).select("latest", "darwin-arm64")


@pytest.mark.parametrize("version", ["2.1", "v2.1.358", "2.1.358-beta", "../2.1.358", "beta"])
def test_select_refuses_a_version_that_is_not_exact(version: str) -> None:
    """Only ``X.Y.Z`` or a known pointer name reaches the feed; anything else is refused with the accepted forms."""
    with pytest.raises(CliError, match="Use an exact X.Y.Z version, 'latest' or 'stable'"):
        channel(RELEASED).select(version, "linux-amd64")


def test_select_refuses_a_pointer_with_more_than_one_line() -> None:
    """A pointer document must name exactly one version."""
    documents = {**RELEASED, "latest": "2.1.358\n2.1.357\n"}

    with pytest.raises(CliError, match="must contain one version line"):
        channel(documents).select("latest", "linux-amd64")


def test_select_refuses_a_release_that_was_not_published() -> None:
    """A missing manifest leaves the selection unchanged and names the version."""
    with pytest.raises(CliError, match="Cannot read the Claude Code 9.9.9 release manifest"):
        channel(RELEASED).select("9.9.9", "linux-amd64")


@pytest.mark.parametrize(("changes", "reason"), [
    ({"version": "2.1.357"}, "does not describe the requested version"),
    ({"platforms": {"linux-arm64": {"binary": "claude", "checksum": ARM64_SUM}}}, "no linux-x64 artifact"),
    ({"platforms": {"linux-x64": {"binary": "claude.tar.gz", "checksum": AMD64_SUM}}}, "not the single 'claude' binary"),
    ({"platforms": {"linux-x64": {"binary": "claude", "checksum": "abc"}}}, "no SHA-256 checksum"),
    ({"platforms": {"linux-x64": {"binary": "claude"}}}, "no SHA-256 checksum"),
    ({"platforms": ["linux-x64"]}, "no linux-x64 artifact"),
])
def test_select_refuses_a_manifest_that_departs_from_the_installer_contract(
    changes: Mapping[str, object], reason: str,
) -> None:
    """Another version, a missing platform, another artifact form or a bad checksum each refuse the selection."""
    documents = {"2.1.358/manifest.json": manifest("2.1.358", **changes)}

    with pytest.raises(CliError, match=reason):
        channel(documents).select("2.1.358", "linux-amd64")


def test_select_refuses_a_manifest_that_is_not_a_json_object() -> None:
    """A manifest that parses to something other than an object is refused."""
    with pytest.raises(CliError, match="does not describe the requested version"):
        channel({"2.1.358/manifest.json": "[]"}).select("2.1.358", "linux-amd64")
