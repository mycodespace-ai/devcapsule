"""Unit tests for Grok Build TUI (grok) upstream release discovery and HTTPS helpers."""

from __future__ import annotations

from http.client import HTTPMessage
import io
from urllib.error import URLError
from urllib.request import Request

import pytest

from devcapsule.compat import CliError
from devcapsule.components.grok_discovery import (
    GrokDiscovery,
    SOURCE,
    SameOriginHttpsRedirectHandler,
    https_origin,
    is_https_download_url,
    read_bounded_utf8,
    read_text,
)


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
            return "1.2.4\n"
        return f"{'a' * 64}  agent-host-1.2.4-{arch}\n"

    report = GrokDiscovery(read).check("1.2.3", platform)

    assert report.source == SOURCE
    assert report.current.version == "1.2.3"
    assert report.current.status == "unknown"
    assert len(report.candidates) == 1
    assert report.candidates[0].version == "1.2.4"
    assert seen == [SOURCE, f"https://x.ai/cli/unified/agent-host-1.2.4-{arch}.sha256"]


def test_grok_discovery_reports_no_candidates_when_current_matches_latest() -> None:
    """When the installed version matches latest, no upgrade candidates are emitted."""
    report = GrokDiscovery(_reader("1.2.3\n", f"{'b' * 64}  agent-host-1.2.3-linux-x86_64\n")).check(
        "1.2.3", "linux-amd64"
    )
    assert report.current.status == "available"
    assert report.candidates == ()


def test_grok_discovery_offers_no_downgrade_when_feed_names_an_older_release() -> None:
    """When the upstream pointer is older than the installed version, discovery emits no downgrade candidate."""
    report = GrokDiscovery(_reader("1.2.2\n", f"{'b' * 64}  agent-host-1.2.2-linux-x86_64\n")).check(
        "1.2.3", "linux-amd64"
    )
    assert report.current.status == "unknown"
    assert report.candidates == ()


@pytest.mark.parametrize("current", ["", "not-a-version", "1.2", "1" * 80])
def test_grok_discovery_rejects_malformed_current_version(current: str) -> None:
    """A non-semver installed version fails discovery before trusting any candidate comparison."""
    with pytest.raises(CliError):
        GrokDiscovery(_reader("1.2.4\n", f"{'c' * 64}  file\n")).check(current, "linux-amd64")


@pytest.mark.parametrize("latest", ["", "not-a-version", "1.2", "1.2.3-beta.1", "1.2.3\n1.2.4\n"])
def test_grok_discovery_rejects_non_semver_or_multiline_latest_pointer(latest: str) -> None:
    """A blank, non-semver or multi-line latest pointer raises ``CliError``."""
    with pytest.raises(CliError):
        GrokDiscovery(_reader(latest, f"{'c' * 64}  file\n")).check("1.2.3", "linux-amd64")


@pytest.mark.parametrize(
    "sha_doc",
    ["", "not-a-hex-digest", "a" * 63, f"{'a' * 64}  file  extra\n", f"{'a' * 64}\n{'b' * 64}\n"],
)
def test_grok_discovery_rejects_malformed_sha256_document(sha_doc: str) -> None:
    """A missing, multi-line or invalid .sha256 file makes discovery unavailable."""
    with pytest.raises(CliError):
        GrokDiscovery(_reader("1.2.3\n", sha_doc)).check("1.2.3", "linux-amd64")


def test_grok_discovery_wraps_network_errors() -> None:
    """Network I/O errors become CliError."""
    def offline(url: str) -> str:
        raise OSError(f"offline: {url}")

    with pytest.raises(CliError):
        GrokDiscovery(offline).check("1.2.3", "linux-amd64")


def test_grok_discovery_refuses_unsupported_platform_before_network() -> None:
    """Unsupported platforms fail before any network read."""
    def forbidden(url: str) -> str:
        raise AssertionError(f"should not fetch {url}")

    with pytest.raises(CliError):
        GrokDiscovery(forbidden).check("1.2.3", "darwin-arm64")


@pytest.mark.parametrize(("url", "origin"), [
    ("https://example.test/cli/latest", "https://example.test"),
    ("https://Example.TEST:443/cli/latest", "https://example.test"),
    ("https://example.test:8443/cli/latest", "https://example.test:8443"),
])
def test_https_origin_normalizes_clean_https_urls(url: str, origin: str) -> None:
    """Clean HTTPS URLs yield their lowercase origin with default port 443 omitted."""
    assert https_origin(url) == origin


@pytest.mark.parametrize("bad_url", [
    None,
    "",
    "http://example.test/latest",
    "file:///tmp/latest",
    "https://user@example.test/latest",
    "https://@example.test/latest",
    "https://example.test:0/latest",
    "https://example.test:bad/latest",
    "https://example.test/la test",
    "https://example.test/la%20test",
    "https://example.test/la\\test",
])
def test_https_origin_refuses_non_https_credentials_or_malformed_authority(bad_url: object) -> None:
    """Non-HTTPS schemes, credentials, port 0, invalid ports, whitespace and backslashes raise ``ValueError``."""
    with pytest.raises(ValueError):
        https_origin(bad_url)


@pytest.mark.parametrize(("value", "expected"), [
    ("https://example.test/files/agent-host", True),
    (123, False),
    ("http://example.test/files/agent-host", False),
    ("https://example.test/", False),
    ("https://example.test", False),
    ("https://example.test/files/agent?sig=1", False),
    ("https://example.test/files/agent#frag", False),
    ("https://example.test/files/../agent", False),
])
def test_is_https_download_url_requires_a_clean_https_file_path(value: object, expected: bool) -> None:
    """Download URLs must be clean HTTPS addresses naming a normalized file path without query or fragment."""
    assert is_https_download_url(value) is expected


def test_read_bounded_utf8_returns_text_within_the_byte_limit() -> None:
    """A UTF-8 stream no larger than ``limit`` decodes completely."""
    assert read_bounded_utf8(io.BytesIO(b"1.2.4\n"), limit=16) == "1.2.4\n"


def test_read_bounded_utf8_refuses_a_stream_above_the_byte_limit() -> None:
    """A stream exceeding ``limit`` raises ``ValueError`` instead of truncating silently."""
    with pytest.raises(ValueError, match="16-byte"):
        read_bounded_utf8(io.BytesIO(b"x" * 17), limit=16)


def test_same_origin_redirect_handler_follows_a_redirect_on_the_initial_origin() -> None:
    """An HTTPS redirect on the same origin produces the redirected ``Request``."""
    handler = SameOriginHttpsRedirectHandler("https://example.test")
    redirected = handler.redirect_request(
        Request("https://example.test/a"),
        io.BytesIO(),
        302,
        "Found",
        HTTPMessage(),
        "https://example.test/b",
    )

    assert redirected is not None and redirected.full_url == "https://example.test/b"


@pytest.mark.parametrize("target", ["https://other.example.test/b", "http://example.test/b"])
def test_same_origin_redirect_handler_closes_stream_and_refuses_other_origins_or_http(target: str) -> None:
    """A redirect to another origin or to plain HTTP closes the response stream and raises ``URLError``."""
    handler = SameOriginHttpsRedirectHandler("https://example.test")
    body = io.BytesIO(b"redirect")

    with pytest.raises(URLError):
        handler.redirect_request(Request("https://example.test/a"), body, 302, "Found", HTTPMessage(), target)

    assert body.closed is True


@pytest.mark.parametrize("url", ["http://127.0.0.1/latest", "file:///etc/passwd"])
def test_read_text_refuses_a_non_https_url_before_opening_a_connection(url: str) -> None:
    """``read_text`` rejects non-HTTPS schemes before opening any transport."""
    with pytest.raises(ValueError):
        read_text(url)
