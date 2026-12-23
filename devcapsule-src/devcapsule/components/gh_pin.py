"""GitHub CLI 2.108.0 archive verified against gh_2.108.0_checksums.txt.

PINS holds the latest reviewed archive per platform. Preserve the earlier
AMD64 archive for lock replay. ARM64 stays at 2.107.0.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping

__all__ = ["AMD64_2_107_0", "PINS"]

AMD64_2_107_0 = MappingProxyType(
    {
        "version": "2.107.0",
        "platform": "linux-amd64",
        "delivery-policy": "local-materialization",
        "license": "MIT",
        "build-recipe": "gh-archive-v1",
        "url": "https://github.com/cli/cli/releases/download/v2.107.0/gh_2.107.0_linux_amd64.tar.gz",
        "sha256": "3ff57ee1d323cf8ccb836f8fa4e59b9490aec0ebf596478e90f2ddd796bbb270",
    }
)

PINS: Mapping[str, Mapping[str, Any]] = MappingProxyType(
    {
        "linux-amd64": MappingProxyType(
            {
                "version": "2.108.0",
                "platform": "linux-amd64",
                "delivery-policy": "local-materialization",
                "license": "MIT",
                "build-recipe": "gh-archive-v1",
                "url": "https://github.com/cli/cli/releases/download/v2.108.0/gh_2.108.0_linux_amd64.tar.gz",
                "sha256": "09e70fd99387e52be0194131aafbac111d3404970ccc0a936f77654bba5f691e",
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
