"""GitHub CLI (``gh``) release discovery from a caller-supplied release reader.

Public operations: ``GhDiscovery.check`` reports stable upstream availability
from ``cli/cli`` GitHub release metadata. The caller supplies the metadata read
effect; parsing never acquires software.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from devcapsule.compat import CliError
from devcapsule.components.channels import ChannelReport, ChannelVersion
from devcapsule.components.discovery import exact_version

__all__ = ["GhDiscovery", "SOURCE"]

SOURCE = "https://api.github.com/repos/cli/cli/releases/latest"
_SUPPORTED_PLATFORMS = frozenset({"linux-amd64", "linux-arm64"})


@dataclass(frozen=True)
class GhDiscovery:
    """Read one official GitHub CLI release object via the supplied reader."""

    read_release: Callable[[], Mapping[str, Any]]

    def check(self, current: str, platform: str) -> ChannelReport:
        """Report a newer stable release without treating availability as support."""
        if platform not in _SUPPORTED_PLATFORMS:
            raise CliError(f"No GitHub CLI discovery adapter for {platform}.")
        try:
            release = self.read_release()
            if not isinstance(release, Mapping):
                raise ValueError("expected a release mapping")
            if release.get("draft") is not False or release.get("prerelease") is not False:
                raise ValueError("expected a published stable release")
            tag = release.get("tag_name")
            if not isinstance(tag, str) or not tag.startswith("v"):
                raise ValueError("expected a v-prefixed release tag")
            latest = exact_version(tag.removeprefix("v"))
            installed = exact_version(current)
            arch = "amd64" if platform == "linux-amd64" else "arm64"
            required_assets = {
                f"gh_{latest}_linux_{arch}.tar.gz",
                f"gh_{latest}_checksums.txt",
            }
            assets = release.get("assets")
            if not isinstance(assets, list):
                raise ValueError("release assets list missing")
            present = {
                item.get("name")
                for item in assets
                if isinstance(item, Mapping)
                and isinstance(item.get("name"), str)
                and isinstance(item.get("browser_download_url"), str)
                and item["browser_download_url"].startswith("https://")
            }
            if not required_assets.issubset(present):
                raise ValueError("platform archive or checksums asset missing")
            candidates = (
                (
                    ChannelVersion(
                        latest,
                        "available",
                        "Requires a reviewed GitHub CLI archive pin.",
                    ),
                )
                if tuple(map(int, latest.split("."))) > tuple(map(int, installed.split(".")))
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
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise CliError(f"GitHub CLI discovery unavailable at {SOURCE}: {exc}") from exc
