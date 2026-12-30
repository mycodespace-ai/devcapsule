"""Reviewed Grok Build TUI (grok) pins for the embedded resolution matrix."""

from __future__ import annotations

from typing import Any, Mapping


__all__ = [
    "GROK_AUTHORIZATION",
    "GROK_FEED_BASE_URL",
    "GROK_TERMS_URL",
    "PINS",
]

GROK_AUTHORIZATION = "grok-download"
GROK_TERMS_URL = "https://x.ai/legal/terms-of-service"
GROK_FEED_BASE_URL = "https://x.ai/cli/unified"

# Unified feed pins from https://x.ai/cli/unified/latest and the published
# per-platform .sha256 files on https://x.ai/cli/unified/.
PINS: Mapping[str, Mapping[str, Any]] = (
    {
        "linux-amd64": (
            {
                "version": "2.0.31",
                "delivery-policy": "local-materialization",
                "acquisition-authorization": GROK_AUTHORIZATION,
                "terms-url": GROK_TERMS_URL,
                "artifacts": (
                    {
                        "linux-amd64": (
                            {
                                "url": (
                                    f"{GROK_FEED_BASE_URL}/"
                                    "agent-host-2.0.31-linux-x86_64"
                                ),
                                "sha256": (
                                    "096dcc26c625c745dc045761b5ca3025"
                                    "c2c95b954f049af1de4b4af6ec6287fc"
                                ),
                            }
                        ),
                    }
                ),
            }
        ),
        "linux-arm64": (
            {
                "version": "2.0.31",
                "delivery-policy": "local-materialization",
                "acquisition-authorization": GROK_AUTHORIZATION,
                "terms-url": GROK_TERMS_URL,
                "artifacts": (
                    {
                        "linux-arm64": (
                            {
                                "url": (
                                    f"{GROK_FEED_BASE_URL}/"
                                    "agent-host-2.0.31-linux-aarch64"
                                ),
                                "sha256": (
                                    "a862c2ddf80a818b03730a5077725f46"
                                    "fbe5cc1d1869e0194ceececde086ffc1"
                                ),
                            }
                        ),
                    }
                ),
            }
        ),
    }
)
