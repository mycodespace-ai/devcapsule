"""Reviewed GitHub CLI (``gh``) archive pins for Linux capsule architectures.

Public operations: ``PINS`` maps supported capsule platforms to their lock
tables for the reviewed GitHub CLI release.

Checksums were verified against the official ``gh_2.107.0_checksums.txt``
release asset and the downloaded archive bytes from ``github.com/cli/cli`` on
2026-12-14.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping

__all__ = ["PINS"]

PINS: Mapping[str, Mapping[str, Any]] = MappingProxyType(
    {
        "linux-amd64": MappingProxyType(
            {
                "version": "2.107.0",
                "platform": "linux-amd64",
                "delivery-policy": "local-materialization",
                "license": "MIT",
                "build-recipe": "gh-archive-v1",
                "url": "https://github.com/cli/cli/releases/download/v2.107.0/gh_2.107.0_linux_amd64.tar.gz",
                "sha256": "3ff57ee1d323cf8ccb836f8fa4e59b9490aec0ebf596478e90f2ddd796bbb270",
            }
        ),
        "linux-arm64": MappingProxyType(
            {
                "version": "2.107.0",
                "platform": "linux-arm64",
                "delivery-policy": "local-materialization",
                "license": "MIT",
                "build-recipe": "gh-archive-v1",
                "url": "https://github.com/cli/cli/releases/download/v2.107.0/gh_2.107.0_linux_arm64.tar.gz",
                "sha256": "2aa49071b5cc4665ae6f3af7d513f874fa9a648daf0aa4107f0630444ffbca1f",
            }
        ),
    }
)
