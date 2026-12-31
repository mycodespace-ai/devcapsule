"""Unit tests of ``devcapsule/components/claude_channel.py``: release discovery and exact pin selection."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from http.client import BadStatusLine, IncompleteRead
import json
import socket
from urllib.error import URLError

import pytest

from devcapsule.compat import CliError
from devcapsule.components.channels import ChannelVersion
from devcapsule.components.claude_channel import (
    METADATA_LIMIT_BYTES,
    RELEASES,
    SOURCE,
    ClaudeChannel,
    read_release_text,
)

INSTALLER = {"delivery-policy": "local-materialization", "acquisition-authorization": "claude-code-download"}
AMD64_SUM = "a" * 64
ARM64_SUM = "b" * 64
CURRENT_DETAIL = "This release feed does not assess installed-version support."
NESTED_ARRAY_AT_LIMIT = "[" * (METADATA_LIMIT_BYTES // 2) + "]" * (METADATA_LIMIT_BYTES // 2)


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


def failing_reader(error: Exception, *, on_manifest: bool = False) -> Callable[[str], str]:
    """Return a reader that raises ``error`` immediately or when reading ``manifest.json``."""

    def read(url: str) -> str:
        if on_manifest and not url.endswith("/manifest.json"):
            return "2.1.358\n"
        raise error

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


@pytest.mark.parametrize("platform", ["linux-amd64", "linux-arm64"])
def test_check_offers_the_latest_release_when_it_is_newer(platform: str) -> None:
    """A newer ``latest`` pointer with a platform checksum is the one candidate, and ``current`` keeps its version."""
    report = channel(RELEASED).check("2.1.353", platform)

    assert (report.source, report.current, report.candidates) == (
        SOURCE,
        ChannelVersion("2.1.353", "unknown", CURRENT_DETAIL),
        (ChannelVersion("2.1.358", "available", "Vendor latest channel"),),
    )


def test_check_compares_version_numbers_as_integers_not_text() -> None:
    """A multi-digit minor release such as ``2.10.0`` orders after ``2.2.0``."""
    documents = {"latest": "2.10.0\n", "2.10.0/manifest.json": manifest("2.10.0")}

    report = channel(documents).check("2.2.0", "linux-amd64")

    assert report.candidates == (ChannelVersion("2.10.0", "available", "Vendor latest channel"),)


def test_check_offers_nothing_when_the_current_version_is_the_latest() -> None:
    """The current version is reported as available and no candidate follows."""
    report = channel(RELEASED).check("2.1.358", "linux-amd64")

    assert (report.current, report.candidates) == (
        ChannelVersion("2.1.358", "available", CURRENT_DETAIL),
        (),
    )


def test_check_does_not_offer_a_downgrade() -> None:
    """A ``latest`` pointer older than the current version yields no candidate and marks current support unknown."""
    report = channel(RELEASED).check("2.10.0", "linux-amd64")

    assert (report.current, report.candidates) == (
        ChannelVersion("2.10.0", "unknown", CURRENT_DETAIL),
        (),
    )


def test_check_refuses_a_platform_without_a_distribution_before_reading() -> None:
    """An unsupported platform fails ``check`` before any metadata request runs."""
    with pytest.raises(CliError, match="no distribution for darwin-arm64"):
        ClaudeChannel(failing_reader(AssertionError("unexpected read")), INSTALLER).check("2.1.353", "darwin-arm64")


@pytest.mark.parametrize("current", ["", "2.1", "v2.1.353", "02.1.353", "2.01.353", "2.1.353-beta"])
def test_check_refuses_a_current_version_that_is_not_canonical_semver(current: str) -> None:
    """An invalid or leading-zero ``current`` version fails ``check`` before any metadata request runs."""
    with pytest.raises(CliError, match="Vendor discovery unavailable"):
        ClaudeChannel(failing_reader(AssertionError("unexpected read")), INSTALLER).check(current, "linux-amd64")


def test_check_refuses_a_latest_release_without_the_platform_checksum() -> None:
    """A manifest that lacks the platform makes discovery unavailable instead of offering the version."""
    documents = {**RELEASED, "2.1.358/manifest.json": manifest("2.1.358", platforms={})}

    with pytest.raises(CliError, match="Vendor discovery unavailable"):
        channel(documents).check("2.1.353", "linux-amd64")


@pytest.mark.parametrize(
    "reader",
    [
        failing_reader(IncompleteRead(b"2.1", 4)),
        failing_reader(BadStatusLine("corrupt"), on_manifest=True),
        feed({"latest": "2.1.358\n", "2.1.358/manifest.json": NESTED_ARRAY_AT_LIMIT}),
    ],
)
def test_check_turns_http_protocol_and_deep_json_failures_into_cli_errors(
    reader: Callable[[str], str],
) -> None:
    """Truncated HTTP reads, malformed status lines and deeply nested JSON within 64 KiB become ``CliError``."""
    with pytest.raises(CliError, match="Vendor discovery unavailable"):
        ClaudeChannel(reader, INSTALLER).check("2.1.353", "linux-amd64")


@pytest.mark.parametrize(("label", "version"), [("latest", "2.1.358"), ("stable", "2.1.352")])
def test_select_resolves_a_moving_pointer_to_its_exact_release(label: str, version: str) -> None:
    """``latest`` and ``stable`` become the exact version their pointer names, with that label in the detail."""
    selection = channel(RELEASED).select(label, "linux-amd64")

    assert (selection.metadata["version"], selection.detail) == (version, f"Vendor {label} channel")


@pytest.mark.parametrize(
    ("platform", "directory", "digest"),
    [
        ("linux-amd64", "linux-x64", AMD64_SUM),
        ("linux-arm64", "linux-arm64", ARM64_SUM),
    ],
)
def test_select_builds_the_pin_from_the_installer_fields_and_the_manifest(
    platform: str, directory: str, digest: str,
) -> None:
    """The pin keeps the installer fields and takes only version, platform URL and SHA-256 from the release."""
    selection = channel(RELEASED).select("2.1.358", platform)

    assert (
        selection.metadata,
        selection.platforms,
        selection.requires,
        selection.base_families,
        selection.status,
        selection.detail,
    ) == (
        {
            **INSTALLER,
            "version": "2.1.358",
            "artifacts": {platform: {"url": f"{RELEASES}/2.1.358/{directory}/claude", "sha256": digest}},
        },
        (platform,),
        (),
        (),
        "available",
        "Exact vendor release",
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
        ClaudeChannel(failing_reader(AssertionError("unexpected read")), INSTALLER).select("latest", "darwin-arm64")


@pytest.mark.parametrize(
    "version",
    ["", "2.1", "v2.1.358", "02.1.358", "2.01.358", "2.1.00", "2.1.358-beta", "../2.1.358", "beta"],
)
def test_select_refuses_a_version_that_is_not_exact(version: str) -> None:
    """Only canonical ``X.Y.Z`` or a known pointer name reaches the feed; anything else is refused."""
    with pytest.raises(CliError, match="Use an exact X.Y.Z version, 'latest' or 'stable'"):
        ClaudeChannel(failing_reader(AssertionError("unexpected read")), INSTALLER).select(version, "linux-amd64")


@pytest.mark.parametrize("pointer", ["", "   \n", "2.1.358\n2.1.357\n", "02.1.358\n", "<html>error</html>\n"])
def test_select_refuses_a_blank_multiline_or_malformed_pointer(pointer: str) -> None:
    """A pointer document must contain exactly one canonical ``X.Y.Z`` version line."""
    documents = {**RELEASED, "latest": pointer}

    with pytest.raises(CliError, match="Cannot establish Claude Code 'latest'"):
        channel(documents).select("latest", "linux-amd64")


def test_select_refuses_a_release_that_was_not_published() -> None:
    """A missing manifest leaves the selection unchanged and names the version."""
    with pytest.raises(CliError, match="Cannot read the Claude Code 9.9.9 release manifest"):
        channel(RELEASED).select("9.9.9", "linux-amd64")


@pytest.mark.parametrize(
    ("reader", "requested", "message"),
    [
        (failing_reader(IncompleteRead(b"2.1", 4)), "latest", "Cannot establish Claude Code 'latest'"),
        (failing_reader(BadStatusLine("corrupt")), "stable", "Cannot establish Claude Code 'stable'"),
        (failing_reader(IncompleteRead(b"{", 20), on_manifest=True), "latest", "Cannot read the Claude Code 2.1.358"),
        (feed({"2.1.358/manifest.json": "{not-json"}), "2.1.358", "Cannot read the Claude Code 2.1.358"),
        (feed({"2.1.358/manifest.json": NESTED_ARRAY_AT_LIMIT}), "2.1.358", "Cannot read the Claude Code 2.1.358"),
    ],
)
def test_select_turns_http_protocol_and_deep_json_failures_into_cli_errors(
    reader: Callable[[str], str], requested: str, message: str,
) -> None:
    """Transport exceptions and deeply nested JSON within 64 KiB raise ``CliError`` instead of escaping."""
    with pytest.raises(CliError, match=message):
        ClaudeChannel(reader, INSTALLER).select(requested, "linux-amd64")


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


@pytest.mark.parametrize(
    "bad_url",
    [
        "http://127.0.0.1/claude-code-releases/latest",
        "file:///etc/passwd",
        "https://user@127.0.0.1/claude-code-releases/latest",
        "https://127.0.0.1:0/claude-code-releases/latest",
        "https://127.0.0.1/claude-code-releases/../other",
        "https://127.0.0.1/claude-code-releases/latest?x=1",
        "https://127.0.0.1/claude-code-releases/latest#frag",
        "https://127.0.0.1/claude-code-releases/",
    ],
)
def test_read_release_text_refuses_unsafe_urls_before_connecting(bad_url: str) -> None:
    """Non-HTTPS, credentialed, queried, fragmented or dot-segment URLs raise ``ValueError`` before opening a socket."""
    with pytest.raises(ValueError, match="clean HTTPS download URL"):
        read_release_text(bad_url)


def test_read_release_text_attempts_https_fetch_for_clean_url() -> None:
    """A clean HTTPS URL enters the HTTPS transport and raises ``URLError`` when the loopback port is closed."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]

    with pytest.raises(URLError):
        read_release_text(f"https://127.0.0.1:{port}/claude-code-releases/latest")
