"""GitHub CLI (``gh``) selection, auth/persistence contract, and Docker materialization smoke."""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import tomllib
import uuid

import pytest

from devcapsule.components.gh import DEFINITION as GH, GH_CONFIG_DIR, GH_PREFIX
from devcapsule.components.gh_pin import PINS as GH_PINS
from devcapsule.configuration.nodes import build_node_registry
from devcapsule.images.build import (
    BuildxImageBuilder,
    ContributionComponent,
    EnvComponent,
    ExecComponent,
    FileComponent,
    FileGroupComponent,
    ImageBuildSpec,
)
from devcapsule.materialization import ArtifactSpec, acquire_artifact
from devcapsule.platforms import Platform
from devcapsule.resolution_matrix import MATRICES

pytestmark = pytest.mark.integration


@pytest.mark.parametrize(
    "declaration,requested,field",
    [
        ("--require", "github-cli", "required"),
        ("--offer", "github-cli", "optional"),
        ("--require", "gh", "required"),
    ],
)
def test_a_project_can_declare_github_cli_on_amd64_with_isolated_state_and_token_binding(
    tmp_path: Path, declaration: str, requested: str, field: str,
) -> None:
    """Project initialization writes a github-cli declaration, pinned gh lock, isolated config slot, and optional GH_TOKEN binding."""
    project = tmp_path / "project"
    project.mkdir()
    platform = Platform.LINUX_AMD64
    expected = tomllib.loads(MATRICES[platform].resolve(["frontend-ide", "github-cli"]).render_lock())
    environment = {
        "PATH": os.defpath,
        "HOME": str(tmp_path / "home"),
        "DEVCAPSULE_CONFIG_HOME": str(tmp_path / "configuration"),
    }
    trusted = subprocess.run(
        [sys.executable, "-m", "devcapsule", "home", "trust", "accept", "devcapsule-base"],
        env=environment, cwd=project, text=True, capture_output=True, timeout=30,
    )
    assert trusted.returncode == 0, trusted.stdout + trusted.stderr
    result = subprocess.run(
        [
            sys.executable, "-m", "devcapsule", "project", "--path", str(project), "init",
            "--creator", "https://example.test/gh", "--ide", "frontend-ide",
            declaration, requested, "--platform", platform.value,
            "--authorize", "base-image", expected["base"]["reference"],
        ],
        env=environment, cwd=project, text=True, capture_output=True, timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    manifest = tomllib.loads((project / ".devcapsule/devcapsule.toml").read_text(encoding="utf-8"))
    lock = tomllib.loads((project / f".devcapsule/devcapsule.{platform.value}.lock").read_text(encoding="utf-8"))
    assert requested in manifest["capabilities"][field]
    gh = lock["components"]["gh"]
    assert gh == expected["components"]["gh"]
    assert gh["platform"] == platform.value
    assert gh["delivery-policy"] == "local-materialization"
    assert gh["license"] == "MIT"
    assert "unverified-combinations" not in lock

    bind = subprocess.run(
        [
            sys.executable, "-m", "devcapsule", "project", "--path", str(project),
            "config", "bind", "gh/token", "host-environment:GH_TOKEN",
        ],
        env=environment, cwd=project, text=True, capture_output=True, timeout=30,
    )
    assert bind.returncode == 0, bind.stdout + bind.stderr

    registry = build_node_registry(manifest, expected)
    config_slot = registry.node("gh/config")
    assert config_slot.family == "bind"
    token_secret = registry.node("gh/token")
    assert token_secret.family == "bind"
    assert token_secret.providers == ("host-environment",)
    assert token_secret.required is False


def test_gh_resolves_with_arm64_pin_when_unverified_is_requested() -> None:
    """The linux-arm64 matrix carries the reviewed arm64 pin and marks it unverified until native arm64 smoke runs."""
    arm64 = MATRICES[Platform.LINUX_ARM64]
    formation = arm64.resolve(["frontend-ide", "github-cli"], allow_unverified=True)
    lock = tomllib.loads(formation.render_lock())
    assert lock["components"]["gh"] == dict(GH_PINS["linux-arm64"])
    assert any("gh" in item for item in formation.unverified)


@pytest.mark.docker
def test_gh_materializes_offline_and_runs_isolated_as_non_root() -> None:
    """The pinned amd64 gh archive builds offline on recipe-11, runs as uid 1000 with isolated GH_CONFIG_DIR, and honors GH_TOKEN."""
    platform = Platform.LINUX_AMD64
    pin = GH_PINS[platform.value]
    base_image = MATRICES[platform].base_images()[-1].reference
    (declaration,) = GH.locked_artifacts(pin, platform.value)
    recipe = GH.build_recipe(declaration.version, platform.value)
    assert recipe is not None

    cache_dir = Path(os.environ.get("DEVCAPSULE_GH_CACHE", "/opt/devcapsule-gate/gh-cache"))
    cache_dir.mkdir(parents=True, exist_ok=True)
    acquired = acquire_artifact(
        ArtifactSpec(declaration.version, declaration.url, declaration.sha256, variant="gh"),
        cache_dir,
    )

    image_tag = f"devcapsule-gh-smoke:{uuid.uuid4().hex[:8]}"
    spec = ImageBuildSpec(
        image=image_tag,
        base_image=base_image,
        components=(
            ContributionComponent(
                "gh",
                (
                    FileGroupComponent(
                        (FileComponent(acquired.path, declaration.destination, permissions=declaration.permissions),)
                    ),
                    *(ExecComponent(step) for step in recipe.commands),
                ),
                recipe.exports,
            ),
            EnvComponent(declaration.environment),
        ),
    )
    builder = BuildxImageBuilder()
    try:
        builder.build(spec, platform=platform, network="none")
        offline_probe = subprocess.run(
            [
                "docker", "run", "--rm", "--network", "none", "--user", "1000:1000",
                "-e", "HOME=/tmp/smoke-home",
                "-e", "GH_CONFIG_DIR=/tmp/smoke-home/.gh",
                image_tag,
                "sh", "-ec",
                (
                    "mkdir -p /tmp/smoke-home/.gh && "
                    "chmod 0700 /tmp/smoke-home/.gh && "
                    "gh --version && "
                    f"grep -F 'MIT License' {GH_PREFIX}/LICENSE >/dev/null && "
                    f"test ! -e {GH_PREFIX}/.build && "
                    "gh config set editor vim && "
                    "test \"$(gh config get editor)\" = 'vim' && "
                    "test -f /tmp/smoke-home/.gh/config.yml && "
                    "test ! -e /tmp/smoke-home/.config/gh && "
                    "if gh auth status >/dev/null 2>&1; then exit 1; fi && "
                    "test \"$(GH_TOKEN=ghp_smoke_test_token gh auth token)\" = 'ghp_smoke_test_token' && "
                    "test ! -e /tmp/smoke-home/.config/gh"
                ),
            ],
            text=True,
            capture_output=True,
            timeout=60,
        )
        assert offline_probe.returncode == 0, f"gh offline smoke failed:\n{offline_probe.stdout}\n{offline_probe.stderr}"
        assert f"gh version {pin['version']} " in offline_probe.stdout
        assert GH_CONFIG_DIR == "/home/devcapsule/.gh"

        if os.environ.get("GH_TOKEN"):
            api_probe = subprocess.run(
                [
                    "docker", "run", "--rm", "--network", "host", "--user", "1000:1000",
                    "-e", "HOME=/tmp/smoke-home",
                    "-e", "GH_CONFIG_DIR=/tmp/smoke-home/.gh",
                    "-e", f"GH_TOKEN={os.environ['GH_TOKEN']}",
                    image_tag,
                    "sh", "-ec",
                    (
                        "mkdir -p /tmp/smoke-home/.gh && chmod 0700 /tmp/smoke-home/.gh && "
                        "gh auth status && gh api repos/cli/cli --jq .full_name"
                    ),
                ],
                text=True,
                capture_output=True,
                timeout=60,
            )
            assert api_probe.returncode == 0, f"gh authenticated API smoke failed:\n{api_probe.stdout}\n{api_probe.stderr}"
            assert "cli/cli" in api_probe.stdout
    finally:
        subprocess.run(["docker", "rmi", "-f", image_tag], check=False, capture_output=True, timeout=60)
