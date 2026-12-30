"""Upstream release discovery for Grok Build desktop app (Agents Window)."""

from __future__ import annotations

from collections.abc import Callable
import json
from typing import Any
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from devcapsule.compat import CliError
from devcapsule.components.channels import ChannelReport, ChannelVersion


__all__ = [
    "BASE_URL",
    "GrokBuildDiscovery",
    "PLATFORM_SLUGS",
    "USER_AGENT",
    "read_json",
]

BASE_URL = "https://api2.cursor.sh/updates/api/download/stable"
USER_AGENT = "devcapsule-component-check"
PLATFORM_SLUGS: dict[str, str] = {
    "linux-amd64": "linux-x64",
    "linux-arm64": "linux-arm64",
}


def read_json(url: str, *, timeout: float = 15.0) -> Any:
    """Read a JSON release document from the official Cursor/Grok Build update API."""
    request = Request(url, headers={"Accept": "application/json", "User-Agent": USER_AGENT})
    with urlopen(request, timeout=timeout) as response:  # noqa: S310 - fixed HTTPS feed URL
        return json.loads(bytes(response.read(65536)).decode("utf-8"))


def _is_https_url(value: object) -> bool:
    if not isinstance(value, str) or not value or any(ch.isspace() for ch in value):
        return False
    parsed = urlparse(value)
    return parsed.scheme == "https" and bool(parsed.hostname) and parsed.username is None and parsed.password is None


class GrokBuildDiscovery:
    """Discover the latest stable Grok Build desktop Linux .deb release."""

    def __init__(self, reader: Callable[[str], Any] = read_json) -> None:
        self._reader = reader

    def check(self, current: str, platform: str) -> ChannelReport:
        slug = PLATFORM_SLUGS.get(platform)
        if slug is None:
            raise CliError(f"Grok Build desktop discovery does not support platform {platform!r}.")
        source = f"{BASE_URL}/{slug}/cursor"
        try:
            payload = self._reader(source)
            if not isinstance(payload, dict):
                raise ValueError("release payload must be a JSON object")
            latest = payload.get("version")
            if not isinstance(latest, str) or not latest.strip():
                raise ValueError("release payload missing non-empty version")
            latest = latest.strip()
            deb_url = payload.get("debUrl")
            if not _is_https_url(deb_url):
                raise ValueError("release payload missing valid HTTPS debUrl")
            candidates = (
                (
                    ChannelVersion(
                        latest,
                        "available",
                        f"Stable {slug} Linux .deb release published.",
                    ),
                )
                if latest != current
                else ()
            )
            return ChannelReport(
                source,
                ChannelVersion(
                    current,
                    "available" if latest == current else "unknown",
                    "Upstream availability does not establish installed-version support.",
                ),
                candidates,
            )
        except (OSError, ValueError, TypeError) as exc:
            raise CliError(f"Grok Build desktop discovery unavailable at {source}: {exc}") from exc
