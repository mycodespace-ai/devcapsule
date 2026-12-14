"""Google Cloud CLI selection, auth/persistence contract, and Docker materialization smoke."""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import tomllib
import uuid

import pytest

from devcapsule.components.gcloud import DEFINITION as GCLOUD, GCLOUD_BIN, GCLOUD_CONFIG_DIR
from devcapsule.components.gcloud_pin import PINS as GCLOUD_PINS
from devcapsule.configuration.nodes import build_node_registry
from devcapsule.images.build import (
    BuildxImageBuilder,
    ContributionComponent,
    EnvComponent,
    FileComponent,
    FileGroupComponent,
    ImageBuildSpec,
)
from devcapsule.materialization import ArtifactSpec, acquire_artifact
from devcapsule.platforms import Platform
from devcapsule.resolution_matrix import MATRICES

pytestmark = pytest.mark.integration


@pytest.mark.parametrize("declaration,field", [("--require", "required"), ("--offer", "optional")])
def test_a_project_can_declare_gcloud_on_amd64_with_isolated_state_and_secret_nodes(
    tmp_path: Path, declaration: str, field: str,
) -> None:
    """Project initialization writes a shared gcloud declaration, pinned lock, isolated config slot, and optional access-token binding."""
    project = tmp_path / "project"
    project.mkdir()
    platform = Platform.LINUX_AMD64
    expected = tomllib.loads(MATRICES[platform].resolve(["frontend-ide", "gcloud"]).render_lock())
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
            "--creator", "https://example.test/gcloud", "--ide", "frontend-ide",
            declaration, "gcloud", "--platform", platform.value,
            "--authorize", "base-image", expected["base"]["reference"],
        ],
        env=environment, cwd=project, text=True, capture_output=True, timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    manifest = tomllib.loads((project / ".devcapsule/devcapsule.toml").read_text(encoding="utf-8"))
    lock = tomllib.loads((project / f".devcapsule/devcapsule.{platform.value}.lock").read_text(encoding="utf-8"))
    assert "gcloud" in manifest["capabilities"][field]
    gcloud = lock["components"]["gcloud"]
    assert gcloud == expected["components"]["gcloud"]
    assert gcloud["platform"] == platform.value
    assert gcloud["delivery-policy"] == "local-materialization"
    assert "unverified-combinations" not in lock

    bind = subprocess.run(
        [
            sys.executable, "-m", "devcapsule", "project", "--path", str(project),
            "config", "bind", "gcloud/access-token", "host-environment:CLOUDSDK_AUTH_ACCESS_TOKEN",
        ],
        env=environment, cwd=project, text=True, capture_output=True, timeout=30,
    )
    assert bind.returncode == 0, bind.stdout + bind.stderr

    registry = build_node_registry(manifest, expected)
    config_slot = registry.node("gcloud/config")
    assert config_slot.family == "bind"
    token_secret = registry.node("gcloud/access-token")
    assert token_secret.family == "bind"
    assert token_secret.providers == ("host-environment",)
    assert token_secret.required is False


def test_gcloud_resolves_with_arm64_pin_when_unverified_is_requested() -> None:
    """The linux-arm64 matrix carries the reviewed arm64 pin and marks it unverified until native arm64 smoke runs."""
    arm64 = MATRICES[Platform.LINUX_ARM64]
    formation = arm64.resolve(["frontend-ide", "gcloud"], allow_unverified=True)
    lock = tomllib.loads(formation.render_lock())
    assert lock["components"]["gcloud"] == dict(GCLOUD_PINS["linux-arm64"])
    assert any("gcloud" in item for item in formation.unverified)


@pytest.mark.docker
def test_gcloud_materializes_offline_and_runs_isolated_as_non_root(tmp_path: Path) -> None:
    """The pinned amd64 gcloud archive builds offline on the pinned recipe-11 base, runs as uid 1000, and keeps config in CLOUDSDK_CONFIG."""
    platform = Platform.LINUX_AMD64
    pin = GCLOUD_PINS[platform.value]
    base_image = MATRICES[platform].base_images()[-1].reference
    (declaration,) = GCLOUD.locked_artifacts(pin, platform.value)
    recipe = GCLOUD.build_recipe(declaration.version, platform.value)
    assert recipe is not None

    cache_dir = Path(os.environ.get("DEVCAPSULE_GCLOUD_CACHE", "/opt/devcapsule-gate/gcloud-cache"))
    cache_dir.mkdir(parents=True, exist_ok=True)
    acquired = acquire_artifact(
        ArtifactSpec(declaration.version, declaration.url, declaration.sha256, variant="gcloud"),
        cache_dir,
    )

    from devcapsule.images.build import ExecComponent

    image_tag = f"devcapsule-gcloud-smoke:{uuid.uuid4().hex[:8]}"
    spec = ImageBuildSpec(
        image=image_tag,
        base_image=base_image,
        components=(
            ContributionComponent(
                "gcloud",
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
        probe = subprocess.run(
            [
                "docker", "run", "--rm", "--network", "none", "--user", "1000:1000",
                "-e", "HOME=/tmp/smoke-home",
                "-e", f"CLOUDSDK_CONFIG=/tmp/smoke-home/.gcloud",
                image_tag,
                "sh", "-ec",
                (
                    "mkdir -p /tmp/smoke-home/.gcloud && "
                    "chmod 0700 /tmp/smoke-home/.gcloud && "
                    "gcloud version && "
                    "gcloud config set project smoke-project-123 && "
                    "test \"$(gcloud config get-value project 2>/dev/null)\" = 'smoke-project-123' && "
                    "test ! -e /tmp/smoke-home/.config/gcloud && "
                    "test -f /tmp/smoke-home/.gcloud/configurations/config_default && "
                    f"test ! -e {GCLOUD_BIN}/../.build"
                ),
            ],
            text=True,
            capture_output=True,
            timeout=120,
        )
        assert probe.returncode == 0, f"gcloud container smoke failed:\n{probe.stdout}\n{probe.stderr}"
        assert f"Google Cloud SDK {pin['version']}" in probe.stdout
        assert GCLOUD_CONFIG_DIR == "/home/devcapsule/.gcloud"
    finally:
        subprocess.run(["docker", "rmi", "-f", image_tag], check=False, capture_output=True, timeout=60)
