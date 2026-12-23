"""Unit tests for PyCharm image planning."""
from __future__ import annotations

from pathlib import Path

import pytest

from devcapsule.compat import CliError
from devcapsule.launch.pycharm._image_build import (
    PycharmImageBuildOptions,
    build_pycharm_image_spec,
    parse_pycharm_build_options,
)


def test_parse_pycharm_build_options_rejects_missing_source(tmp_path: Path) -> None:
    """A missing IDE source stops option parsing."""
    with pytest.raises(CliError, match="does not exist"):
        parse_pycharm_build_options(
            pycharm=tmp_path / "missing.tar.gz",
            image="pycharm-isolated:latest",
            base_image="ubuntu:24.04",
            network="default",
            extra_apt_packages=(),
        )


def test_parse_pycharm_build_options_accepts_host_network(tmp_path: Path) -> None:
    """The selected host network reaches the build options."""
    source = tmp_path / "pycharm"
    source.mkdir()

    options = parse_pycharm_build_options(
        pycharm=source,
        image="pycharm-isolated:latest",
        base_image="ubuntu:24.04",
        network="host",
        extra_apt_packages=(),
    )

    assert options.network == "host"


def test_build_pycharm_image_spec_includes_runtime_assets_and_node_tooling(tmp_path: Path) -> None:
    """The image installs the IDE and runtime with checksum-verified Node tooling."""
    source = tmp_path / "pycharm"
    source.mkdir()
    assets = tmp_path / "assets"
    (assets / "image-assets").mkdir(parents=True)
    for filename in ("entrypoint.sh", "bootstrap-project.sh", "check-runtime-deps.sh"):
        (assets / filename).write_text("#!/usr/bin/env bash\n", encoding="utf-8")
    (assets / "image-assets" / "vibe-coding-process.md").write_text("vibe\n", encoding="utf-8")

    spec = build_pycharm_image_spec(
        PycharmImageBuildOptions(
            pycharm=source,
            image="example:latest",
            base_image="ubuntu:24.04",
            network="default",
            extra_apt_packages=("rsync",),
        ),
        pycharm_root=source,
        assets_root=assets,
    )
    plan = spec.build_plan()

    assert plan.base_image == "ubuntu:24.04"
    assert plan.image == "example:latest"
    assert "rsync" in plan.apt_packages
    assert any(copy.destination == "/opt/pycharm" and copy.source == source for copy in plan.directories)
    assert any(copy.destination == "/usr/local/bin/entrypoint.sh" for copy in plan.files)
    assert plan.entrypoint == ("/usr/bin/tini", "--", "/usr/local/bin/entrypoint.sh")
    assert ("devcapsule.builder", "python-on-whales") in plan.labels
    install_script = "\n".join(" ".join(step.args) for step in plan.exec_steps)
    assert "nodejs.org/dist/${node_version}" in install_script
    assert 'export PATH="/opt/node/current/bin:$PATH"' in install_script
    assert "@google/gemini-cli" not in install_script
    assert '"$node_sha256" "$node_archive" | sha256sum -c -' in install_script
    assert "gemini --version" not in install_script
    assert ("PATH", "/opt/node/current/bin:${PATH}") in plan.env
