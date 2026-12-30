"""Upstream release discovery and HTTPS coordinates for Grok Build components."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from http.client import HTTPMessage
import re
from typing import IO, Any, TypeGuard
from urllib.error import URLError
from urllib.parse import unquote, urlsplit
from urllib.request import HTTPRedirectHandler, HTTPSHandler, Request, build_opener

from devcapsule.compat import CliError
from devcapsule.components.channels import ChannelReport, ChannelVersion
from devcapsule.components.grok_pin import GROK_FEED_BASE_URL


__all__ = [
    "GrokDiscovery",
    "PLATFORM_ARCHITECTURES",
    "SOURCE",
    "SameOriginHttpsRedirectHandler",
    "TEXT_LIMIT_BYTES",
    "USER_AGENT",
    "https_origin",
    "is_https_download_url",
    "is_sha256_digest",
    "parse_release_version",
    "read_bounded_utf8",
    "read_https_utf8",
    "read_text",
]

SOURCE = f"{GROK_FEED_BASE_URL}/latest"
USER_AGENT = "devcapsule-component-check"
TEXT_LIMIT_BYTES = 4096
PLATFORM_ARCHITECTURES: dict[str, str] = {
    "linux-amd64": "linux-x86_64",
    "linux-arm64": "linux-aarch64",
}
_LABEL = r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
_AUTHORITY_RE = re.compile(rf"(?:{_LABEL}(?:\.{_LABEL})*\.?|\[[0-9a-fA-F:.]+\])(?::[0-9]+)?")
_SEMVER_RE = re.compile(r"^([0-9]+)\.([0-9]+)\.([0-9]+)$")
_SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")


def https_origin(url: object) -> str:
    """Return the normalized HTTPS origin of ``url``, refusing credentials or malformed authorities."""
    if not isinstance(url, str) or not url or "\\" in url:
        raise ValueError("expected a non-empty HTTPS URL")
    decoded = unquote(url)
    if "\\" in decoded or any(ch.isspace() or not ch.isprintable() for ch in url) or any(
        ch.isspace() or not ch.isprintable() for ch in decoded
    ):
        raise ValueError("URL contains whitespace, backslash, or control characters")
    parts = urlsplit(url)
    if (
        parts.scheme != "https"
        or not parts.hostname
        or _AUTHORITY_RE.fullmatch(parts.netloc) is None
        or parts.username is not None
        or parts.password is not None
        or parts.port == 0
    ):
        raise ValueError("expected an HTTPS URL with a valid host and no credentials")
    port_suffix = f":{parts.port}" if parts.port not in (None, 443) else ""
    return f"https://{parts.hostname}{port_suffix}"


def is_https_download_url(value: object) -> TypeGuard[str]:
    """Return whether ``value`` is a clean HTTPS file download URL without credentials or query."""
    if not isinstance(value, str) or "?" in value or "#" in value:
        return False
    try:
        https_origin(value)
    except ValueError:
        return False
    parts = urlsplit(value)
    return (
        bool(parts.path)
        and not parts.path.endswith("/")
        and all(segment not in ("", ".", "..") for segment in unquote(parts.path).lstrip("/").split("/"))
    )


def is_sha256_digest(value: object) -> TypeGuard[str]:
    """Return whether ``value`` is a 64-character hexadecimal SHA-256 digest."""
    return isinstance(value, str) and _SHA256_RE.fullmatch(value) is not None


def parse_release_version(value: object) -> tuple[str, tuple[int, int, int]]:
    """Parse an exact ``X.Y.Z`` semantic version within metadata bounds."""
    if not isinstance(value, str) or len(value) >= 80:
        raise ValueError("expected an X.Y.Z semantic version")
    match = _SEMVER_RE.fullmatch(value)
    if match is None:
        raise ValueError("expected an X.Y.Z semantic version")
    major, minor, patch = match.groups()
    return value, (int(major), int(minor), int(patch))


def read_bounded_utf8(stream: Any, limit: int) -> str:
    """Read at most ``limit`` bytes from ``stream`` as UTF-8, refusing oversized responses."""
    payload = bytes(stream.read(limit + 1))
    if len(payload) > limit:
        raise ValueError(f"response exceeds {limit}-byte metadata limit")
    return payload.decode("utf-8")


class SameOriginHttpsRedirectHandler(HTTPRedirectHandler):
    """Follow HTTP redirects only when the destination stays HTTPS on the initial origin."""

    def __init__(self, origin: str) -> None:
        self.origin = origin

    def redirect_request(
        self,
        req: Request,
        fp: IO[bytes],
        code: int,
        msg: str,
        headers: HTTPMessage,
        newurl: str,
    ) -> Request | None:
        try:
            target_origin = https_origin(newurl)
        except ValueError as exc:
            fp.close()
            raise URLError(f"Refusing non-HTTPS redirect to {newurl!r}") from exc
        if target_origin != self.origin:
            fp.close()
            raise URLError(f"Refusing cross-origin redirect from {self.origin} to {target_origin}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def read_https_utf8(
    url: str,
    *,
    headers: Mapping[str, str],
    limit: int,
    timeout: float = 15.0,
) -> str:
    """Fetch a bounded UTF-8 document over HTTPS without allowing cross-origin redirects."""
    origin = https_origin(url)
    opener = build_opener(HTTPSHandler(), SameOriginHttpsRedirectHandler(origin))
    request = Request(url, headers=dict(headers))
    with opener.open(request, timeout=timeout) as response:
        return read_bounded_utf8(response, limit)


def read_text(url: str, *, timeout: float = 15.0) -> str:
    """Read a bounded UTF-8 text document from the Grok unified HTTPS release feed."""
    return read_https_utf8(
        url,
        headers={"User-Agent": USER_AGENT},
        limit=TEXT_LIMIT_BYTES,
        timeout=timeout,
    )


def _parse_version_document(text: str) -> tuple[str, tuple[int, int, int]]:
    lines = text.strip().splitlines()
    if len(lines) != 1:
        raise ValueError("latest pointer must contain one non-empty version line")
    return parse_release_version(lines[0].strip())


def _parse_sha256_document(text: str) -> str:
    lines = text.strip().splitlines()
    if len(lines) != 1:
        raise ValueError("checksum document must contain one non-empty line")
    fields = lines[0].split()
    if len(fields) not in (1, 2) or not is_sha256_digest(fields[0]):
        raise ValueError("checksum document does not start with a 64-hex SHA-256 digest")
    return fields[0].lower()


@dataclass(frozen=True)
class GrokDiscovery:
    """Discover the latest stable Grok Build TUI unified build via ``reader``."""

    reader: Callable[[str], str]

    def check(self, current: str, platform: str) -> ChannelReport:
        arch = PLATFORM_ARCHITECTURES.get(platform)
        if arch is None:
            raise CliError(f"Grok Build discovery does not support platform {platform!r}.")
        try:
            current_version, current_parts = parse_release_version(current)
            latest, latest_parts = _parse_version_document(self.reader(SOURCE))
            checksum_url = f"{GROK_FEED_BASE_URL}/agent-host-{latest}-{arch}.sha256"
            _parse_sha256_document(self.reader(checksum_url))
            candidates = (
                (
                    ChannelVersion(
                        latest,
                        "available",
                        f"Unified {arch} release published with SHA-256 checksum.",
                    ),
                )
                if latest_parts > current_parts
                else ()
            )
            return ChannelReport(
                SOURCE,
                ChannelVersion(
                    current_version,
                    "available" if latest == current_version else "unknown",
                    "Upstream availability does not establish installed-version support.",
                ),
                candidates,
            )
        except (OSError, ValueError, TypeError) as exc:
            raise CliError(f"Grok Build discovery unavailable at {SOURCE}: {exc}") from exc
