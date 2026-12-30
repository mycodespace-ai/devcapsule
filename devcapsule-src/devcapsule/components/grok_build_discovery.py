"""Upstream release discovery for Grok Build desktop app (Agents Window)."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
import json
from typing import Any

from devcapsule.compat import CliError
from devcapsule.components.channels import ChannelReport, ChannelVersion
from devcapsule.components.grok_discovery import (
    is_https_download_url,
    parse_release_version,
    read_https_utf8,
)


__all__ = [
    "BASE_URL",
    "GrokBuildDiscovery",
    "JSON_LIMIT_BYTES",
    "PLATFORM_SLUGS",
    "USER_AGENT",
    "read_json",
]

BASE_URL = "https://api2.cursor.sh/updates/api/download/stable"
USER_AGENT = "devcapsule-component-check"
JSON_LIMIT_BYTES = 65536
PLATFORM_SLUGS: dict[str, str] = {
    "linux-amd64": "linux-x64",
    "linux-arm64": "linux-arm64",
}


def read_json(url: str, *, timeout: float = 15.0) -> Any:
    """Read a bounded JSON release document from the official Cursor/Grok Build HTTPS update API."""
    text = read_https_utf8(
        url,
        headers={"Accept": "application/json", "User-Agent": USER_AGENT},
        limit=JSON_LIMIT_BYTES,
        timeout=timeout,
    )
    return json.loads(text)


@dataclass(frozen=True)
class GrokBuildDiscovery:
    """Discover the latest stable Grok Build desktop Linux .deb release via ``reader``."""

    reader: Callable[[str], Any]

    def check(self, current: str, platform: str) -> ChannelReport:
        slug = PLATFORM_SLUGS.get(platform)
        if slug is None:
            raise CliError(f"Grok Build desktop discovery does not support platform {platform!r}.")
        source = f"{BASE_URL}/{slug}/cursor"
        try:
            current_version, current_parts = parse_release_version(current)
            payload = self.reader(source)
            if not isinstance(payload, Mapping):
                raise ValueError("release payload must be a JSON object")
            raw_latest = payload.get("version")
            if not isinstance(raw_latest, str):
                raise ValueError("release payload missing string version")
            latest, latest_parts = parse_release_version(raw_latest.strip())
            deb_url = payload.get("debUrl")
            if not is_https_download_url(deb_url) or not deb_url.endswith(".deb"):
                raise ValueError("release payload missing valid HTTPS .deb debUrl")
            candidates = (
                (
                    ChannelVersion(
                        latest,
                        "available",
                        f"Stable {slug} Linux .deb release published.",
                    ),
                )
                if latest_parts > current_parts
                else ()
            )
            return ChannelReport(
                source,
                ChannelVersion(
                    current_version,
                    "available" if latest == current_version else "unknown",
                    "Upstream availability does not establish installed-version support.",
                ),
                candidates,
            )
        except (OSError, ValueError, TypeError) as exc:
            raise CliError(f"Grok Build desktop discovery unavailable at {source}: {exc}") from exc
