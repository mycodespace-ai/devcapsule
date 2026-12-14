"""GitHub CLI (``gh``) release discovery from a caller-supplied release reader.

Public operations: ``GhDiscovery.check`` reports stable upstream availability
from ``cli/cli`` GitHub release metadata. The caller supplies the metadata read
effect; parsing never acquires software.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from devcapsule.compat import CliError
from devcapsule.components.channels import ChannelReport, ChannelVersion
from devcapsule.components.gh_release import PLATFORMS, is_download_url, is_release_version

__all__ = ["GhDiscovery", "SOURCE"]

SOURCE = "https://api.github.com/repos/cli/cli/releases/latest"


@dataclass(frozen=True)
class GhDiscovery:
    """Read one official GitHub CLI release object via the supplied reader."""

    read_release: Callable[[], object]

    def check(self, current: str, platform: str) -> ChannelReport:
        """Report a newer stable release without treating availability as support."""
        if platform not in PLATFORMS:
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
            latest = tag[1:]
            if not is_release_version(latest) or not is_release_version(current):
                raise ValueError("expected a three-part release version")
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
                and is_download_url(item.get("browser_download_url"))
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
                if tuple(map(int, latest.split("."))) > tuple(map(int, current.split(".")))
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
