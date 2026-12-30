"""Reviewed Grok Build desktop app (Agents Window) pins for the resolution matrix."""

from __future__ import annotations

from typing import Any, Mapping


__all__ = [
    "GROK_BUILD_AUTHORIZATION",
    "GROK_BUILD_COMMIT",
    "GROK_BUILD_TERMS_URL",
    "GROK_BUILD_VERSION",
    "PINS",
]

GROK_BUILD_AUTHORIZATION = "grok-build-download"
GROK_BUILD_TERMS_URL = "https://cursor.com/terms-of-service"
GROK_BUILD_VERSION = "3.36.19"
GROK_BUILD_COMMIT = "f95ea8356c851019b59cc1c68184dccdb45b10a9"

# Official Linux .deb packages advertised by
# https://api2.cursor.sh/updates/api/download/stable/{linux-x64,linux-arm64}/cursor
# and verified by SHA-256 on 2026-12-30.
PINS: Mapping[str, Mapping[str, Any]] = (
    {
        "linux-amd64": (
            {
                "version": GROK_BUILD_VERSION,
                "delivery-policy": "local-materialization",
                "acquisition-authorization": GROK_BUILD_AUTHORIZATION,
                "license": "Proprietary",
                "terms-url": GROK_BUILD_TERMS_URL,
                "url": (
                    f"https://downloads.cursor.com/production/{GROK_BUILD_COMMIT}/"
                    f"linux/x64/deb/amd64/deb/cursor_{GROK_BUILD_VERSION}_amd64.deb"
                ),
                "sha256": (
                    "06aeab06e8e72cfdede68f68f3694bf1"
                    "8a3b9ab94364b943042350b34523d37c"
                ),
            }
        ),
        "linux-arm64": (
            {
                "version": GROK_BUILD_VERSION,
                "delivery-policy": "local-materialization",
                "acquisition-authorization": GROK_BUILD_AUTHORIZATION,
                "license": "Proprietary",
                "terms-url": GROK_BUILD_TERMS_URL,
                "url": (
                    f"https://downloads.cursor.com/production/{GROK_BUILD_COMMIT}/"
                    f"linux/arm64/deb/arm64/deb/cursor_{GROK_BUILD_VERSION}_arm64.deb"
                ),
                "sha256": (
                    "4a941f28c38048dc6b909727e5b13aea"
                    "2e1b50273db57e9ca9c1b77f73b4a72b"
                ),
            }
        ),
    }
)
