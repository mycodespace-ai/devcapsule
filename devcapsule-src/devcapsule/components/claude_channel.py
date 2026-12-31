"""Vendor-direct Claude Code distribution from Anthropic's release feed.

The public operations are ``ClaudeChannel.check`` and ``ClaudeChannel.select``.
Both read metadata only: a release pointer (``latest`` or ``stable``) and the
``manifest.json`` of one exact release. No executable is downloaded here. A
selection keeps the installer contract that the installed launcher already
knows and changes only the version, the artifact URL and its SHA-256.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from http.client import HTTPException
import json
from types import MappingProxyType
from typing import Any

from devcapsule.compat import CliError
from devcapsule.components.channels import ChannelReport, ChannelSelection, ChannelVersion
from devcapsule.components.grok_discovery import (
    is_https_download_url,
    is_sha256_digest,
    parse_release_version,
    read_https_utf8,
)

__all__ = [
    "BINARY_NAME",
    "ClaudeChannel",
    "LABELS",
    "METADATA_LIMIT_BYTES",
    "PLATFORM_DIRECTORIES",
    "RELEASES",
    "SOURCE",
    "USER_AGENT",
    "read_release_text",
]

RELEASES = "https://downloads.claude.ai/claude-code-releases"
"""Fixed origin and path of the vendor feed; a selection never names another host."""

SOURCE = f"{RELEASES}/latest"
LABELS = ("latest", "stable")
"""Moving vendor pointers a developer may name in place of an exact version."""

PLATFORM_DIRECTORIES: Mapping[str, str] = MappingProxyType(
    {"linux-amd64": "linux-x64", "linux-arm64": "linux-arm64"}
)
BINARY_NAME = "claude"
METADATA_LIMIT_BYTES = 64 * 1024
USER_AGENT = "DevCapsule-update-check"
_FEED_ERRORS = (OSError, HTTPException, RecursionError, ValueError, TypeError)


def read_release_text(url: str) -> str:
    """Read one bounded UTF-8 document of the feed over HTTPS, staying on its origin."""
    if not is_https_download_url(url):
        raise ValueError("expected a clean HTTPS download URL")
    return read_https_utf8(url, headers={"User-Agent": USER_AGENT}, limit=METADATA_LIMIT_BYTES)


@dataclass(frozen=True)
class ClaudeChannel:
    """Check and select Claude Code releases through ``reader``.

    ``installer`` holds the lock fields that every Claude Code pin shares:
    delivery policy, acquisition authorization, license, terms and
    distribution. The component definition supplies them, so that a release
    document cannot change how the software is approved or installed.
    """

    reader: Callable[[str], str]
    installer: Mapping[str, str]

    def check(self, current: str, platform: str) -> ChannelReport:
        """Report the vendor's ``latest`` release when it is newer than ``current``."""
        directory = _directory(platform)
        try:
            current_version, current_parts = _exact_version(current)
            latest, latest_parts = self._pointer("latest")
            self._checksum(latest, directory)
        except _FEED_ERRORS as exc:
            raise CliError(f"Vendor discovery unavailable at {SOURCE}: {exc}") from exc
        candidates = (ChannelVersion(latest, "available", "Vendor latest channel"),) if latest_parts > current_parts else ()
        return ChannelReport(
            SOURCE,
            ChannelVersion(
                current_version,
                "available" if latest == current_version else "unknown",
                "This release feed does not assess installed-version support.",
            ),
            candidates,
        )

    def select(self, version: str, platform: str) -> ChannelSelection:
        """Return the exact pin for ``version``: ``latest``, ``stable`` or ``X.Y.Z``."""
        directory = _directory(platform)
        try:
            exact = self._pointer(version)[0] if version in LABELS else _exact_version(version)[0]
        except _FEED_ERRORS as exc:
            raise CliError(
                f"Cannot establish Claude Code {version!r}: {exc}. "
                "Use an exact X.Y.Z version, 'latest' or 'stable'."
            ) from exc
        try:
            checksum = self._checksum(exact, directory)
        except _FEED_ERRORS as exc:
            raise CliError(
                f"Cannot read the Claude Code {exact} release manifest for {platform}: {exc}. "
                "Current selection unchanged."
            ) from exc
        metadata: dict[str, Any] = {
            **self.installer,
            "version": exact,
            "artifacts": {platform: {"url": f"{RELEASES}/{exact}/{directory}/{BINARY_NAME}", "sha256": checksum}},
        }
        detail = f"Vendor {version} channel" if version in LABELS else "Exact vendor release"
        return ChannelSelection(metadata, (platform,), detail=detail)

    def _pointer(self, label: str) -> tuple[str, tuple[int, int, int]]:
        lines = self.reader(f"{RELEASES}/{label}").strip().splitlines()
        if len(lines) != 1:
            raise ValueError(f"the {label} pointer must contain one version line")
        return _exact_version(lines[0].strip())

    def _checksum(self, exact: str, directory: str) -> str:
        manifest = json.loads(self.reader(f"{RELEASES}/{exact}/manifest.json"))
        if not isinstance(manifest, dict) or manifest.get("version") != exact:
            raise ValueError("the manifest does not describe the requested version")
        platforms = manifest.get("platforms")
        entry = platforms.get(directory) if isinstance(platforms, dict) else None
        if not isinstance(entry, dict):
            raise ValueError(f"the manifest has no {directory} artifact")
        if entry.get("binary") != BINARY_NAME:
            raise ValueError("the artifact is not the single 'claude' binary; a reviewed adapter update is needed")
        checksum = entry.get("checksum")
        if not is_sha256_digest(checksum):
            raise ValueError(f"the manifest has no SHA-256 checksum for {directory}")
        return checksum.lower()


def _exact_version(value: str) -> tuple[str, tuple[int, int, int]]:
    exact, parts = parse_release_version(value)
    if f"{parts[0]}.{parts[1]}.{parts[2]}" != exact:
        raise ValueError("expected a canonical X.Y.Z semantic version without leading zeros")
    return exact, parts


def _directory(platform: str) -> str:
    directory = PLATFORM_DIRECTORIES.get(platform)
    if directory is None:
        raise CliError(f"Claude Code has no distribution for {platform}.")
    return directory
