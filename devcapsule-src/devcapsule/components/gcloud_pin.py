"""Google Cloud CLI 596.0.1. The versioned gzip differs from the rolling
download. Its uncompressed tar matches the checksum-verified rolling tar.

PINS holds the latest reviewed archive per platform. Preserve the earlier
AMD64 archive for lock replay. ARM64 stays at 595.0.0.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping

__all__ = ["AMD64_595_0_0", "PINS"]

AMD64_595_0_0 = MappingProxyType(
    {
        "version": "595.0.0",
        "platform": "linux-amd64",
        "delivery-policy": "local-materialization",
        "license": "Apache-2.0",
        "build-recipe": "gcloud-archive-v1",
        "url": "https://dl.google.com/dl/cloudsdk/channels/rapid/downloads/google-cloud-cli-595.0.0-linux-x86_64.tar.gz",
        "sha256": "74261a128caf8741c2b6aefff463cc452d2d39c0ece612b8d105a50526853134",
    }
)

PINS: Mapping[str, Mapping[str, Any]] = MappingProxyType(
    {
        "linux-amd64": MappingProxyType(
            {
                "version": "596.0.1",
                "platform": "linux-amd64",
                "delivery-policy": "local-materialization",
                "license": "Apache-2.0",
                "build-recipe": "gcloud-archive-v1",
                "url": "https://dl.google.com/dl/cloudsdk/channels/rapid/downloads/google-cloud-cli-596.0.1-linux-x86_64.tar.gz",
                "sha256": "75a98e5fd27078170a9ad33ff87a630d1248595cacf91b464a9c341b2213de61",
            }
        ),
        "linux-arm64": MappingProxyType(
            {
                "version": "595.0.0",
                "platform": "linux-arm64",
                "delivery-policy": "local-materialization",
                "license": "Apache-2.0",
                "build-recipe": "gcloud-archive-v1",
                "url": "https://dl.google.com/dl/cloudsdk/channels/rapid/downloads/google-cloud-cli-595.0.0-linux-arm.tar.gz",
                "sha256": "3b18e6179c79ec5b29b8adc4b8b4084f80c2d59cdd2d438bcc3cd0f960808895",
            }
        ),
    }
)
