"""GitHub CLI (``gh``) selection, auth/persistence contract, and Docker materialization smoke."""
from __future__ import annotations

import io
import json
import os
from pathlib import Path
import shlex
import stat
import subprocess
import sys
import tarfile
import tomllib
import uuid

import pytest

from devcapsule.components.gh import DEFINITION as GH, GH_CONFIG_DIR, GH_PREFIX
from devcapsule.components.gh_pin import PINS as GH_PINS
from devcapsule.configuration.storage import checkout_record_paths
from devcapsule.images.build import (
    BuildxImageBuilder,
    ContributionComponent,
    EnvComponent,
    ExecComponent,
    FileComponent,
    FileGroupComponent,
    ImageBuildSpec,
    render_build_context,
)
from devcapsule.materialization import ArtifactSpec, acquire_artifact
from devcapsule.platforms import Platform
from devcapsule.resolution_matrix import MATRICES, ResolutionError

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
        "GH_TOKEN": "fixture-only-token",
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

    record, resolved = checkout_record_paths(manifest, project, environment)
    original = tomllib.loads(record.read_text())
    bindings = original.get("configuration", {}).get("bindings", {})
    assert "gh/config" not in bindings.get("host-directory", {})
    assert "gh/token" not in bindings.get("host-environment", {})

    bind = subprocess.run(
        [
            sys.executable, "-m", "devcapsule", "project", "--path", str(project),
            "config", "bind", "gh/token", "host-environment:GH_TOKEN",
        ],
        env=environment, cwd=project, text=True, capture_output=True, timeout=30,
    )
    assert bind.returncode == 0, bind.stdout + bind.stderr

    bindings = tomllib.loads(record.read_text())["configuration"]["bindings"]
    assert bindings["host-environment"]["gh/token"] == "GH_TOKEN"
    for path in (record, resolved, project / ".devcapsule/devcapsule.toml"):
        assert environment["GH_TOKEN"] not in path.read_text()

    listing = subprocess.run(
        [sys.executable, "-m", "devcapsule", "project", "--path", str(project), "config", "show", "--json"],
        env=environment, cwd=project, text=True, capture_output=True, timeout=30, check=True,
    )
    rows = {row["name"]: row for row in json.loads(listing.stdout)["rows"]}
    assert rows["gh/config"]["source"] == "managed default"
    assert rows["gh/token"]["effective"] == "from GH_TOKEN"


def test_gh_resolves_with_arm64_pin_when_unverified_is_requested() -> None:
    """The linux-arm64 matrix carries the reviewed arm64 pin and marks it unverified until native arm64 smoke runs."""
    arm64 = MATRICES[Platform.LINUX_ARM64]
    formation = arm64.resolve(["frontend-ide", "github-cli"], allow_unverified=True)
    lock = tomllib.loads(formation.render_lock())
    assert lock["components"]["gh"] == dict(GH_PINS["linux-arm64"])
    assert any("gh" in item for item in formation.unverified)
    with pytest.raises(ResolutionError, match="gh"):
        arm64.resolve(["frontend-ide", "github-cli"])


@pytest.mark.parametrize("platform", ["linux-amd64", "linux-arm64"])
def test_shipped_platform_pins_satisfy_the_component_contract(platform: str) -> None:
    """The release lock for each architecture supplies a usable archive declaration."""
    pin = GH_PINS[platform]
    (artifact,) = GH.locked_artifacts(pin, platform)
    assert (artifact.version, artifact.url, artifact.sha256) == (pin["version"], pin["url"], pin["sha256"])
    assert artifact.url.endswith(f"/gh_{artifact.version}_{platform.replace('-', '_')}.tar.gz")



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
        assert offline_probe.stdout.startswith(f"gh version {pin['version']} ")
        assert GH_CONFIG_DIR == "/home/devcapsule/.gh"

        if os.environ.get("GH_TOKEN"):
            api_probe = subprocess.run(
                [
                    "docker", "run", "--rm", "--network", "host", "--user", "1000:1000",
                    "-e", "HOME=/tmp/smoke-home",
                    "-e", "GH_CONFIG_DIR=/tmp/smoke-home/.gh",
                    "-e", "GH_TOKEN",
                    image_tag,
                    "sh", "-ec",
                    (
                        "mkdir -p /tmp/smoke-home/.gh && chmod 0700 /tmp/smoke-home/.gh && "
                        "gh auth status >/dev/null 2>&1 && gh api repos/cli/cli --jq .full_name"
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


def run_fixture_recipe(
    directory: Path, banner: str, *, exit_code: int = 0, license_text: bytes | None = b"MIT fixture",
    extra: tarfile.TarInfo | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run the rendered build instruction with its image prefix mapped to a temporary directory."""
    prefix = directory / "opt/gh"
    staging = prefix / ".build"
    staging.mkdir(parents=True)
    version = "3.4.5"
    archive_root = f"gh_{version}_linux_amd64"
    binary = f"#!/bin/sh\nprintf '%s\\n' {shlex.quote(banner)}\nexit {exit_code}\n".encode()
    files = {"bin/gh": binary, "share/man/man1/gh.1": b"manual"}
    if license_text is not None:
        files["LICENSE"] = license_text
    with tarfile.open(staging / "gh.tar.gz", "w:gz") as archive:
        for name, content in files.items():
            member = tarfile.TarInfo(f"{archive_root}/{name}")
            member.mode = 0o6777
            member.size = len(content)
            archive.addfile(member, io.BytesIO(content))
        if extra is not None:
            archive.addfile(extra)

    recipe = GH.build_recipe(version, "linux-amd64")
    assert recipe is not None
    spec = ImageBuildSpec("image:fixture", "base:fixture", tuple(ExecComponent(step) for step in recipe.commands))
    dockerfile = render_build_context(spec.build_plan(), directory / "context").dockerfile.read_text()
    header, *instructions = dockerfile.splitlines()
    assert header == "FROM base:fixture"
    assert instructions and all(line.startswith("RUN ") for line in instructions)
    script = "\n".join(line.removeprefix("RUN ").replace("/opt/gh", str(prefix)) for line in instructions)
    return subprocess.run(["sh", "-ec", script], capture_output=True, text=True, timeout=15)


def test_offline_recipe_installs_normal_files_and_removes_staging(tmp_path: Path) -> None:
    """The build keeps the executable, license and manual with safe modes and removes its staging tree."""
    result = run_fixture_recipe(tmp_path, "gh version 3.4.5 (fixture)\nrelease notes")
    assert result.returncode == 0, result.stderr
    prefix = tmp_path / "opt/gh"
    assert (prefix / "LICENSE").read_bytes() == b"MIT fixture"
    assert (prefix / "share/man/man1/gh.1").read_bytes() == b"manual"
    assert not (prefix / ".build").exists()
    for path in (prefix, *prefix.rglob("*")):
        expected = 0o755 if path.is_dir() or path == prefix / "bin/gh" else 0o644
        assert stat.S_IMODE(path.stat().st_mode) == expected


@pytest.mark.parametrize("banner,exit_code,license_text", [
    ("warning: gh version 3.4.5 (fixture)", 0, b"MIT"),
    ("gh version 3.4.50 (fixture)", 0, b"MIT"),
    ("gh version 3.4.5 (fixture)", 1, b"MIT"),
    ("gh version 3.4.5 (fixture)", 0, None),
])
def test_recipe_requires_a_license_and_a_successful_exact_version_banner(
    tmp_path: Path, banner: str, exit_code: int, license_text: bytes | None,
) -> None:
    """The build fails on a missing license, failed executable or incorrect first-line version banner."""
    result = run_fixture_recipe(tmp_path, banner, exit_code=exit_code, license_text=license_text)
    assert result.returncode != 0


@pytest.mark.parametrize("name,kind", [
    ("../outside", tarfile.REGTYPE), (".build/extra", tarfile.REGTYPE), ("link", tarfile.SYMTYPE),
])
def test_recipe_refuses_outside_reserved_and_link_members(tmp_path: Path, name: str, kind: bytes) -> None:
    """The build rejects entries outside the prefix, inside staging, or represented by links."""
    entry = tarfile.TarInfo(f"gh_3.4.5_linux_amd64/{name}")
    entry.type = kind
    if kind == tarfile.SYMTYPE:
        entry.linkname = "LICENSE"
    assert run_fixture_recipe(tmp_path, "gh version 3.4.5 (fixture)", extra=entry).returncode != 0
    assert not (tmp_path / "opt/outside").exists()
