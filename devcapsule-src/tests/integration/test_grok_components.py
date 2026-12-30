"""Integration tests for Grok Build TUI (grok) and desktop IDE (grok-build)."""

from __future__ import annotations

import tomllib

import pytest

from devcapsule.platforms import Platform
from devcapsule.resolution_matrix import MATRICES, ResolutionError

pytestmark = pytest.mark.integration


def test_resolution_matrix_resolves_grok_components_verified_on_linux_amd64() -> None:
    """linux-amd64 resolves grok-build-ide and grok-agent as verified combinations."""
    matrix = MATRICES[Platform.LINUX_AMD64]
    formation = matrix.resolve(["grok-build-ide", "grok-agent"])
    assert formation.unverified == ()
    lock = tomllib.loads(formation.render_lock())
    assert "unverified-combinations" not in lock
    components = lock["components"]

    assert components["interactive-surface"] == "grok-build"
    assert components["grok-build"]["version"] == "3.36.19"
    assert components["grok-build"]["acquisition-authorization"] == "grok-build-download"
    assert components["grok-build"]["url"].startswith("https://downloads.cursor.com/")
    assert len(components["grok-build"]["sha256"]) == 64

    assert components["grok"]["version"] == "2.0.31"
    assert components["grok"]["acquisition-authorization"] == "grok-download"
    artifact = components["grok"]["artifacts"]["linux-amd64"]
    assert artifact["url"].startswith("https://x.ai/cli/unified/agent-host-2.0.31-linux-x86_64")
    assert len(artifact["sha256"]) == 64


def test_resolution_matrix_requires_unverified_for_grok_components_on_linux_arm64() -> None:
    """linux-arm64 pins exist but honestly require --unverified until native arm64 smoke runs."""
    matrix = MATRICES[Platform.LINUX_ARM64]
    with pytest.raises(ResolutionError, match="--unverified"):
        matrix.resolve(["grok-build-ide", "grok-agent"])

    formation = matrix.resolve(["grok-build-ide", "grok-agent"], allow_unverified=True)
    assert any("grok-build 3.36.19" in item for item in formation.unverified)
    assert any("grok 2.0.31" in item for item in formation.unverified)
    lock = tomllib.loads(formation.render_lock())
    assert "unverified-combinations" in lock
    components = lock["components"]
    assert components["grok-build"]["version"] == "3.36.19"
    assert components["grok"]["artifacts"]["linux-arm64"]["url"].endswith("linux-aarch64")
