"""Upstream release discovery for Grok Build TUI (grok) unified builds."""

from __future__ import annotations

from collections.abc import Callable
import re
from urllib.request import Request, urlopen

from devcapsule.compat import CliError
from devcapsule.components.channels import ChannelReport, ChannelVersion
from devcapsule.components.grok_pin import GROK_FEED_BASE_URL


__all__ = [
    "GrokDiscovery",
    "PLATFORM_ARCHITECTURES",
    "SOURCE",
    "USER_AGENT",
    "read_text",
]

SOURCE = f"{GROK_FEED_BASE_URL}/latest"
USER_AGENT = "devcapsule-component-check"
PLATFORM_ARCHITECTURES: dict[str, str] = {
    "linux-amd64": "linux-x86_64",
    "linux-arm64": "linux-aarch64",
}
_SEMVER_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
_SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")


def read_text(url: str, *, timeout: float = 15.0) -> str:
    """Read a small UTF-8 text document from the Grok unified release feed."""
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=timeout) as response:  # noqa: S310 - fixed HTTPS feed URL
        return bytes(response.read(4096)).decode("utf-8")


def _parse_version(text: str) -> str:
    first_line = text.strip().splitlines()[0].strip() if text.strip() else ""
    if not _SEMVER_RE.fullmatch(first_line):
        raise ValueError("latest pointer is not a X.Y.Z semantic version")
    return first_line


def _parse_sha256(text: str) -> str:
    fields = text.strip().split()
    digest = fields[0] if fields else ""
    if not _SHA256_RE.fullmatch(digest):
        raise ValueError("checksum document does not start with a 64-hex SHA-256 digest")
    return digest.lower()


class GrokDiscovery:
    """Discover the latest stable Grok Build TUI unified build for a capsule platform."""

    def __init__(self, reader: Callable[[str], str] = read_text) -> None:
        self._reader = reader

    def check(self, current: str, platform: str) -> ChannelReport:
        arch = PLATFORM_ARCHITECTURES.get(platform)
        if arch is None:
            raise CliError(f"Grok Build discovery does not support platform {platform!r}.")
        try:
            latest = _parse_version(self._reader(SOURCE))
            checksum_url = f"{GROK_FEED_BASE_URL}/agent-host-{latest}-{arch}.sha256"
            _parse_sha256(self._reader(checksum_url))
            candidates = (
                (
                    ChannelVersion(
                        latest,
                        "available",
                        f"Unified {arch} release published with SHA-256 checksum.",
                    ),
                )
                if latest != current
                else ()
            )
            return ChannelReport(
                SOURCE,
                ChannelVersion(
                    current,
                    "available" if latest == current else "unknown",
                    "Upstream availability does not establish installed-version support.",
                ),
                candidates,
            )
        except (OSError, ValueError, TypeError) as exc:
            raise CliError(f"Grok Build discovery unavailable at {SOURCE}: {exc}") from exc
