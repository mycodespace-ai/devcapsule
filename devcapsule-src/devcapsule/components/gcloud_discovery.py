"""Google Cloud CLI release discovery from a caller-supplied snapshot reader.

Public operations: ``GcloudDiscovery.check`` reports stable upstream
availability from Google Cloud CLI's rapid-channel component snapshot. The
caller supplies the metadata read effect; parsing never acquires software.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from devcapsule.compat import CliError
from devcapsule.components.channels import ChannelReport, ChannelVersion
from devcapsule.components.discovery import exact_version

__all__ = ["GcloudDiscovery", "SOURCE"]

SOURCE = "https://dl.google.com/dl/cloudsdk/channels/rapid/components-2.json"
_SUPPORTED_PLATFORMS = frozenset({"linux-amd64", "linux-arm64"})


@dataclass(frozen=True)
class GcloudDiscovery:
    """Read one official Google Cloud CLI release snapshot via the supplied reader."""

    read_snapshot: Callable[[], Mapping[str, Any]]

    def check(self, current: str, platform: str) -> ChannelReport:
        """Report a newer upstream release without treating availability as support."""
        if platform not in _SUPPORTED_PLATFORMS:
            raise CliError(f"No Google Cloud CLI discovery adapter for {platform}.")
        try:
            snapshot = self.read_snapshot()
            if not isinstance(snapshot, Mapping):
                raise ValueError("expected a snapshot mapping")
            latest = exact_version(snapshot["version"])
            installed = exact_version(current)
            components = snapshot.get("components")
            if not isinstance(components, list):
                raise ValueError("snapshot components list missing")
            core = next(
                (
                    item
                    for item in components
                    if isinstance(item, Mapping) and item.get("id") == "core"
                ),
                None,
            )
            data = core.get("data") if isinstance(core, Mapping) else None
            checksum = data.get("checksum") if isinstance(data, Mapping) else None
            if not isinstance(checksum, str) or not checksum:
                raise ValueError("core component metadata missing")
            candidates = (
                (
                    ChannelVersion(
                        latest,
                        "available",
                        "Requires a reviewed Google Cloud CLI archive pin.",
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
            raise CliError(f"Google Cloud CLI discovery unavailable at {SOURCE}: {exc}") from exc
