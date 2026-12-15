"""Reviewed Google Cloud CLI archive pins for Linux capsule architectures.

Public operations: ``PINS`` maps supported capsule platforms to their lock
tables for the reviewed Google Cloud CLI release.

Checksums were computed from the official Google Cloud CLI archives downloaded
from ``dl.google.com`` on 2026-12-14 for release ``595.0.0`` (rapid channel
snapshot revision ``20261204081843``).
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping

__all__ = ["PINS"]

PINS: Mapping[str, Mapping[str, Any]] = MappingProxyType(
    {
        "linux-amd64": MappingProxyType(
            {
                "version": "595.0.0",
                "platform": "linux-amd64",
                "delivery-policy": "local-materialization",
                "license": "Apache-2.0",
                "build-recipe": "gcloud-archive-v1",
                "url": "https://dl.google.com/dl/cloudsdk/channels/rapid/downloads/google-cloud-cli-595.0.0-linux-x86_64.tar.gz",
                "sha256": "74261a128caf8741c2b6aefff463cc452d2d39c0ece612b8d105a50526853134",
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
