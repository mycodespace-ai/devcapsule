"""Integration tests: a checkout selects VS Code and a home's trust answers Microsoft's download.

Each test drives the command line as a separate process against a configuration
home and a project of its own, then prepares a launch without starting one.
"""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import tomllib
from types import SimpleNamespace

import pytest

from devcapsule.commands._run_flow import RunFlags, prepare_launch
from devcapsule.compat import DecisionPending
from devcapsule.components.vscode import VSCODE_AUTHORIZATION, VSCODE_TERMS_URL
from devcapsule.configuration.authorization import review_authorizations
from devcapsule.configuration.capabilities import LocalCapabilities
from devcapsule.configuration.file_formats import render_toml
from devcapsule.configuration.home_channels import known_channels
from devcapsule.configuration.storage import (
    checkout_record_paths,
    config_root,
    load_settings,
    load_toml,
    manifest_for,
    settings_path,
)
from devcapsule.configuration.trust import BASE_CHANNEL, HomeTrust, channels_for
from devcapsule.platforms import Platform
from devcapsule.resolution_matrix import MATRICES

pytestmark = pytest.mark.integration

MATRIX = MATRICES[Platform.LINUX_AMD64]


class CliProcess:
    """The devcapsule command line run as a separate process against ``config_home``."""

    def __init__(self, config_home: Path) -> None:
        self._config_home = config_home
        self.out = ""
        self.err = ""

    def main(self, arguments: list[str]) -> int:
        """Run one command and return its exit status."""
        result = subprocess.run(
            [sys.executable, "-m", "devcapsule", *arguments],
            check=False,
            text=True,
            capture_output=True,
            stdin=subprocess.DEVNULL,
            env={**os.environ, "DEVCAPSULE_CONFIG_HOME": str(self._config_home)},
        )
        self.out, self.err = result.stdout, result.stderr
        return result.returncode

    def readouterr(self) -> SimpleNamespace:
        """The output of the last command, then clear it."""
        captured = SimpleNamespace(out=self.out, err=self.err)
        self.out = self.err = ""
        return captured


def snapshot(directory: Path) -> dict[Path, bytes]:
    """Every file under ``directory``, by relative path, with its bytes."""
    return {p.relative_to(directory): p.read_bytes() for p in directory.rglob("*") if p.is_file()}


def test_home_trust_accepts_vscode_channel_and_respects_checkout_denial(tmp_path: Path) -> None:
    """Home trust of the vscode channel lets the launch proceed, and an explicit checkout denial overrides that trust."""
    cli = CliProcess(config_root())
    project = tmp_path / "project"
    project.mkdir()
    assert cli.main([
        "project", "--path", str(project), "init", "--platform", "linux-amd64",
        "--require", "python", "--creator", "mailto:owner@example.test",
    ]) == 0
    assert cli.main(["project", "--path", str(project), "config", "ide", "vscode"]) == 0
    out = cli.readouterr().out
    assert "Your IDE for this checkout: vscode-ide (vscode)." in out

    matrix_lock = tomllib.loads(MATRIX.resolve(["vscode-ide", "python"]).render_lock())
    channel = channels_for(matrix_lock)["vscode"]
    known = known_channels()["vscode"]
    assert known == channel
    assert (
        known.id,
        known.vendor,
        known.product,
        known.origins,
        known.integrity,
        known.terms_url,
        known.authorization,
        known.note,
    ) == (
        "vscode",
        "Microsoft",
        "Visual Studio Code",
        ("https://vscode.download.prss.microsoft.com",),
        "the SHA-256 the launcher pins",
        VSCODE_TERMS_URL,
        VSCODE_AUTHORIZATION,
        "",
    )

    before_untrusted = snapshot(tmp_path)
    with pytest.raises(DecisionPending, match="--trust vscode"):
        prepare_launch(project, RunFlags(), interactive=False)
    assert snapshot(tmp_path) == before_untrusted

    assert cli.main(["home", "trust", "accept", BASE_CHANNEL, "--yes"]) == 0
    assert cli.main(["home", "trust", "accept", "vscode", "--yes"]) == 0
    assert HomeTrust.read(load_settings()).covers(channel)

    prepared = prepare_launch(project, RunFlags(), interactive=False)
    assert prepared.selected.lock["components"]["interactive-surface"] == "vscode"
    assert prepared.selected.resolution["authorization"][VSCODE_AUTHORIZATION] is True

    # Explicit checkout denial overrides home trust and stops before writing.
    assert cli.main(["project", "--path", str(project), "config", "authorize", VSCODE_AUTHORIZATION, "false"]) == 0
    _root, manifest = manifest_for(project)
    record = load_toml(checkout_record_paths(manifest, project)[0])
    reviews = {
        item.name: item
        for item in review_authorizations(manifest, prepared.selected.lock, record, HomeTrust.read(load_settings()))
    }
    assert reviews[VSCODE_AUTHORIZATION].trusted_channel is None
    assert reviews[VSCODE_AUTHORIZATION].recorded == "false"
    before_denied = snapshot(tmp_path)
    with pytest.raises(DecisionPending):
        prepare_launch(project, RunFlags(), interactive=False)
    assert snapshot(tmp_path) == before_denied


def test_both_vscode_ide_and_frontend_ide_provider_selection_paths_work(tmp_path: Path) -> None:
    """Both the standalone vscode-ide and the frontend-ide provider selection paths choose vscode as expected."""
    cli = CliProcess(config_root())
    assert MATRIX.canonical_name("codium") == "frontend-ide"
    assert MATRIX.canonical_name("vscode") == "vscode-ide"
    assert cli.main(["home", "trust", "accept", BASE_CHANNEL, "--yes"]) == 0
    assert cli.main(["home", "trust", "accept", "vscode", "--yes"]) == 0

    project = tmp_path / "web"
    project.mkdir()
    assert cli.main([
        "project", "--path", str(project), "init", "--platform", "linux-amd64",
        "--require", "node", "--creator", "mailto:owner@example.test",
    ]) == 0

    # Path 1: frontend-ide defaults to codium, can switch to vscode via `config use` or `run --use`, and switch back.
    cli.readouterr()
    assert cli.main(["project", "--path", str(project), "config", "ide", "frontend-ide"]) == 0
    assert "Your IDE for this checkout: frontend-ide (codium)." in cli.readouterr().out
    assert prepare_launch(project, RunFlags(), interactive=False).selected.lock["components"]["interactive-surface"] == "codium"

    one_shot = prepare_launch(project, RunFlags(providers=(("frontend-ide", "vscode"),)), interactive=False)
    assert one_shot.selected.lock["components"]["interactive-surface"] == "vscode"

    assert cli.main(["project", "--path", str(project), "config", "use", "frontend-ide", "vscode"]) == 0
    cli.readouterr()
    assert cli.main(["project", "--path", str(project), "config", "ide", "frontend-ide"]) == 0
    assert "Your IDE for this checkout: frontend-ide (vscode)." in cli.readouterr().out
    chosen = prepare_launch(project, RunFlags(), interactive=False)
    assert chosen.selected.lock["components"]["interactive-surface"] == "vscode"
    assert set(chosen.selected.lock["components"]) == {"interactive-surface", "vscode"}

    assert cli.main(["project", "--path", str(project), "config", "use", "frontend-ide", "default"]) == 0
    _root, manifest = manifest_for(project)
    record_path = checkout_record_paths(manifest, project)[0]
    assert LocalCapabilities.read(load_toml(record_path)).providers == {}
    cli.readouterr()
    assert cli.main(["project", "--path", str(project), "config", "ide", "frontend-ide"]) == 0
    assert "Your IDE for this checkout: frontend-ide (codium)." in cli.readouterr().out
    assert prepare_launch(project, RunFlags(), interactive=False).selected.lock["components"]["interactive-surface"] == "codium"

    # Path 2: switching from frontend-ide to standalone vscode-ide works cleanly; single-provider `use` refuses.
    assert cli.main(["project", "--path", str(project), "config", "use", "frontend-ide", "vscode"]) == 0
    assert cli.main(["project", "--path", str(project), "config", "ide", "vscode-ide"]) == 0
    cli.readouterr()
    assert cli.main(["project", "--path", str(project), "config", "use", "vscode-ide", "vscode"]) == 2
    assert "has no provider choice" in cli.readouterr().err
    standalone = prepare_launch(project, RunFlags(), interactive=False)
    assert standalone.selected.lock["components"]["interactive-surface"] == "vscode"
    assert set(standalone.selected.lock["components"]) == {"interactive-surface", "vscode"}
    cli.readouterr()
    assert cli.main(["project", "--path", str(project), "config", "check"]) == 0
    assert "Nothing is pending" in cli.readouterr().out

    # Project-level recommendation for frontend-ide = vscode (canonical or alias key) and version-set pins print accurately.
    assert cli.main(["project", "--path", str(project), "config", "recommend", "ide", "frontend-ide"]) == 0
    assert cli.main(["project", "--path", str(project), "config", "recommend", "frontend-ide", "vscode"]) == 0
    cli.readouterr()
    assert cli.main(["project", "--path", str(project), "config", "ide", "frontend-ide"]) == 0
    assert "Your IDE for this checkout: frontend-ide (vscode)." in cli.readouterr().out

    manifest_path = project / ".devcapsule" / "devcapsule.toml"
    manifest_doc = load_toml(manifest_path)
    manifest_doc["capabilities"]["resolution"] = {"codium": "vscode"}
    manifest_path.write_text(render_toml(manifest_doc), encoding="utf-8")
    cli.readouterr()
    assert cli.main(["project", "--path", str(project), "config", "ide", "frontend-ide"]) == 0
    assert "Your IDE for this checkout: frontend-ide (vscode)." in cli.readouterr().out

    assert cli.main(["project", "--path", str(project), "config", "recommend", "codium", "none"]) == 0
    cli.readouterr()
    assert cli.main(["project", "--path", str(project), "config", "ide", "frontend-ide"]) == 0
    assert "Your IDE for this checkout: frontend-ide (codium)." in cli.readouterr().out
    assert settings_path().is_file()

