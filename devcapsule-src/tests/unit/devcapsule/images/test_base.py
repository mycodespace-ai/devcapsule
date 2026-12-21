"""Unit tests of ``devcapsule/images/base.py``: the base build's checks before it hands the plan to the builder.

The builder and the public-source verifier are fakes; the PEX is a fixture under ``tmp_path``.
"""
from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, Mock
from email.message import Message
import urllib.error

import pytest

from devcapsule.compat import CliError
from devcapsule.build_info import BuildInfo
from devcapsule.images.base import (
    NVIDIA_CUDA_ROOT_IMAGE,
    BaseImageBuildOptions,
    build_base_image,
    build_base_image_spec,
    verify_public_github_revision,
)
from devcapsule.platforms import Platform
from tests.pex_fixture import pex_fixture


def test_base_image_build_forwards_host_network_to_buildx(tmp_path: Path) -> None:
    """A base build verifies its source and hands the builder the named network and the capsule platform."""
    pex = pex_fixture(tmp_path / "devcapsule.pex")
    options = BaseImageBuildOptions(pex, "test-base:latest", source_revision="a" * 40)
    builder = Mock()
    source_verifier = Mock()

    build_base_image(options, builder=builder, platform=Platform.LINUX_AMD64, network="host",
                     source_verifier=source_verifier)

    source_verifier.assert_called_once()
    builder.build.assert_called_once()
    assert builder.build.call_args.args[0].image == "test-base:latest"
    assert builder.build.call_args.kwargs == {"network": "host", "platform": Platform.LINUX_AMD64}


def test_base_image_rejects_unreachable_revision_before_buildx(tmp_path: Path) -> None:
    """A source revision the verifier cannot reach stops the build before the builder starts."""
    pex = pex_fixture(tmp_path / "devcapsule.pex")
    options = BaseImageBuildOptions(pex, "test-base:latest", source_revision="a" * 40)
    builder = Mock()
    source_verifier = Mock(side_effect=CliError("source revision is not publicly reachable"))

    with pytest.raises(CliError, match="not publicly reachable"):
        build_base_image(options, builder=builder, platform=Platform.LINUX_AMD64, source_verifier=source_verifier)

    builder.build.assert_not_called()


def test_console_base_rejects_missing_source_before_starting_the_builder(tmp_path: Path) -> None:
    """A web-console base without public source stops before the builder starts, even with local source allowed."""
    pex = pex_fixture(tmp_path / "devcapsule.pex", revision="unknown", public=False)
    builder = Mock()
    with pytest.raises(CliError, match="--allow-local-source cannot supply the console source"):
        build_base_image(BaseImageBuildOptions(pex, allow_local_source=True), builder=builder,
                         platform=Platform.LINUX_AMD64)
    builder.build.assert_not_called()


def test_base_image_local_source_escape_hatch_skips_public_verification(tmp_path: Path) -> None:
    """Allowing local source skips the public-source verification and still builds."""
    pex = pex_fixture(tmp_path / "devcapsule.pex")
    builder = Mock()
    source_verifier = Mock()

    build_base_image(
        BaseImageBuildOptions(pex, allow_local_source=True),
        builder=builder,
        platform=Platform.LINUX_AMD64,
        source_verifier=source_verifier,
    )

    source_verifier.assert_not_called()
    builder.build.assert_called_once()


def test_nvidia_cuda_recipe_keeps_developer_baseline_and_is_marked_wip(tmp_path: Path) -> None:
    """The experimental GPU image keeps the developer tools and declares its CUDA root."""
    pex = pex_fixture(tmp_path / "devcapsule.pex")
    options = BaseImageBuildOptions(
        pex, "test-cuda-base:latest", source_revision="a" * 40, recipe="nvidia-cuda-devel"
    )

    plan = build_base_image_spec(options).build_plan()

    assert plan.base_image == NVIDIA_CUDA_ROOT_IMAGE
    assert "python3" in plan.apt_packages
    assert "gdb" in plan.apt_packages
    assert "tini" in plan.apt_packages
    install_script = "\n".join(" ".join(step.args) for step in plan.exec_steps)
    assert "@google/gemini-cli" not in install_script
    assert ("devcapsule.base.recipe", "nvidia-cuda-devel") in plan.labels
    assert ("devcapsule.base.recipe-status", "wip") in plan.labels
    assert ("devcapsule.base.gpu.vendor", "nvidia") in plan.labels
    assert dict(plan.labels)["devcapsule.base.cuda.version"] in plan.base_image


def test_recipe_root_image_can_be_overridden(tmp_path: Path) -> None:
    """An explicit root overrides the default without switching recipes."""
    pex = pex_fixture(tmp_path / "devcapsule.pex")
    options = BaseImageBuildOptions(
        pex,
        "test-cuda-base:latest",
        root_image="local/cuda:test",
        source_revision="a" * 40,
        recipe="nvidia-cuda-devel",
    )

    plan = build_base_image_spec(options).build_plan()

    assert plan.base_image == "local/cuda:test"
    assert ("devcapsule.base.recipe", "nvidia-cuda-devel") in plan.labels


def test_base_image_rejects_revision_that_disagrees_with_pex(tmp_path: Path) -> None:
    """The requested revision must match the launcher metadata."""
    pex = pex_fixture(tmp_path / "devcapsule.pex")
    options = BaseImageBuildOptions(pex, source_revision="b" * 40)

    with pytest.raises(CliError, match="devcapsule-local.pex"):
        build_base_image_spec(options)


def test_base_image_requires_explicit_source_revision_by_default(tmp_path: Path) -> None:
    """A public build requires an explicit revision."""
    pex = pex_fixture(tmp_path / "devcapsule.pex")

    with pytest.raises(CliError, match="--source-revision is required"):
        build_base_image_spec(BaseImageBuildOptions(pex))


def test_base_image_requires_public_pex_revision_by_default(tmp_path: Path) -> None:
    """A public build refuses a launcher with unknown source."""
    pex = pex_fixture(tmp_path / "devcapsule.pex", revision="unknown", public=False)
    options = BaseImageBuildOptions(pex, source_revision="unknown")

    with pytest.raises(CliError, match="does not embed a full public GitHub revision"):
        build_base_image_spec(options)


def test_base_without_baseline_allows_explicit_local_source_escape_hatch(tmp_path: Path) -> None:
    """A local build without the baseline omits the console and retains local provenance."""
    pex = pex_fixture(
        tmp_path / "devcapsule.pex",
        revision="unknown",
        public=False,
        build_mnemonic="local-v026",
    )
    plan = build_base_image_spec(BaseImageBuildOptions(pex, allow_local_source=True, install_baseline=False)).build_plan()

    assert ("devcapsule.source.revision", "unknown") in plan.labels
    assert ("org.opencontainers.image.version", "local-v026") in plan.labels
    assert not any(stage.name == "webconsole" for stage in plan.stages)
    assert not any(key == "devcapsule.base.webconsole" for key, _ in plan.labels)


def test_public_revision_verification_checks_exact_commit_url(monkeypatch: pytest.MonkeyPatch) -> None:
    """The verifier sends a HEAD request to the exact embedded commit URL."""
    info = BuildInfo(
        schema_version=1,
        version="0.1.0",
        source_repository="https://github.com/example/devcapsule",
        source_revision="a" * 40,
        source_url=f"https://github.com/example/devcapsule/commit/{'a' * 40}",
    )
    response = MagicMock()
    response.status = 200
    response.__enter__.return_value = response
    urlopen = Mock(return_value=response)
    monkeypatch.setattr("devcapsule.images.base.urllib.request.urlopen", urlopen)

    verify_public_github_revision(info)

    request = urlopen.call_args.args[0]
    assert request.full_url == info.source_url
    assert request.get_method() == "HEAD"


def test_public_revision_verification_rejects_missing_commit(monkeypatch: pytest.MonkeyPatch) -> None:
    """An unavailable source commit prevents a public build."""
    info = BuildInfo(
        schema_version=1,
        version="0.1.0",
        source_repository="https://github.com/example/devcapsule",
        source_revision="b" * 40,
        source_url=f"https://github.com/example/devcapsule/commit/{'b' * 40}",
    )
    urlopen = Mock(
        side_effect=urllib.error.HTTPError(
            info.source_url, 404, "Not Found", hdrs=Message(), fp=None
        )
    )
    monkeypatch.setattr("devcapsule.images.base.urllib.request.urlopen", urlopen)

    with pytest.raises(CliError, match=r"not publicly reachable.*HTTP 404"):
        verify_public_github_revision(info)
