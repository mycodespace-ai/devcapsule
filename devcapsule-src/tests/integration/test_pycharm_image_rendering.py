"""Check the PyCharm recipe against the Dockerfile renderer."""
from __future__ import annotations

from pathlib import Path

import pytest

from devcapsule.launch.pycharm._image_build import (
    PycharmImageBuildOptions,
    build_pycharm_image_spec,
)
from devcapsule.images.build import render_build_context

pytestmark = pytest.mark.integration


def test_render_build_context_includes_network_host_compatible_dockerfile_content(tmp_path: Path) -> None:
    """The rendered image reads the IDE in place and preserves its entrypoint."""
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
            network="host",
            extra_apt_packages=("rsync",),
        ),
        pycharm_root=source,
        assets_root=assets,
    )

    rendered = render_build_context(spec.build_plan(), tmp_path / "context")
    dockerfile = rendered.dockerfile.read_text(encoding="utf-8")

    assert dockerfile.startswith("# syntax=docker/dockerfile:1\n")
    assert "FROM ubuntu:24.04" in dockerfile
    # The IDE tree is a named context read in place, never copied into the context root.
    assert "COPY --from=copy-dir-0 / /opt/pycharm/" in dockerfile
    assert rendered.named_contexts["copy-dir-0"] == source
    assert rendered.build_context_arguments() == [f"--build-context=copy-dir-0={source}"]
    assert not any(child.name.startswith("copy-dir") for child in (tmp_path / "context").iterdir())
    assert 'LABEL devcapsule.builder="python-on-whales"' in dockerfile
    assert 'ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/entrypoint.sh"]' in dockerfile
