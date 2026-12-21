"""Construct a launcher archive with controlled build metadata."""
from __future__ import annotations

import json
from pathlib import Path
from zipfile import ZipFile


def pex_fixture(
    path: Path,
    *,
    revision: str = "a" * 40,
    public: bool = True,
    build_mnemonic: str = "v026",
) -> Path:
    repository = "https://github.com/example/devcapsule" if public else "unknown"
    source_url = f"{repository}/commit/{revision}" if public else "unknown"
    with ZipFile(path, "w") as archive:
        archive.writestr(
            ".deps/devcapsule-0.1.0-py3-none-any.whl/devcapsule/_build_info.json",
            json.dumps(
                {
                    "schema_version": 2,
                    "version": "0.1.0",
                    "build_mnemonic": build_mnemonic,
                    "source_repository": repository,
                    "source_revision": revision,
                    "source_url": source_url,
                }
            ),
        )
    return path
