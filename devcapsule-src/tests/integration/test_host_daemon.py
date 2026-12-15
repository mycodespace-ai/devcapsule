"""Resolve a container through a private Docker CLI stand-in, without contacting any daemon."""

import json
from pathlib import Path

import pytest

from devcapsule.host_daemon import HostDaemonError, current_container, requires_translation, translate_bind_sources
from devcapsule.launch.pycharm._launcher import translate_for_external_daemon

pytestmark = pytest.mark.integration


@pytest.fixture
def docker_env(tmp_path: Path) -> dict[str, str]:
    """The CLI only understands the expected list and inspect requests."""
    inspection = {
        "Id": "c" * 64, "Name": "/devcapsule-current", "Image": "sha256:" + "ab" * 32,
        "Config": {"Labels": {}}, "HostConfig": {"NetworkMode": "host"},
        "Mounts": [{"Type": "bind", "Source": "/host/project", "Destination": "/workspace/project", "RW": True}],
    }
    docker = tmp_path / "docker"
    docker.write_text(
        '#!/bin/sh\n'
        'case "$*" in\n'
        '  "container list --quiet --filter status=running") exit 0 ;;\n'
        '  "container inspect rejected") echo "permission denied" >&2; exit 1 ;;\n'
        f'  "container inspect devcapsule-current") echo \'{json.dumps([inspection])}\' ;;\n'
        '  *) exit 2 ;;\n'
        'esac\n',
        encoding="utf-8",
    )
    docker.chmod(0o700)
    return {"PATH": str(tmp_path)}


def test_unidentifiable_container_fails_loudly(docker_env: dict[str, str]) -> None:
    """An empty list cannot identify the current container."""
    with pytest.raises(HostDaemonError, match="no running containers"):
        current_container(docker_env)


def test_rejected_inspection_fails_loudly(docker_env: dict[str, str]) -> None:
    """A refused inspection reports the reason from Docker."""
    with pytest.raises(HostDaemonError, match="rejected container inspection.*permission denied"):
        current_container({**docker_env, "DEVCAPSULE_CONTAINER_NAME": "rejected"})


def test_named_container_supplies_the_host_bind_source(docker_env: dict[str, str]) -> None:
    """The named container's inspected mount supplies the source for a nested launch."""
    container = current_container({**docker_env, "DEVCAPSULE_CONTAINER_NAME": "devcapsule-current"})
    args = ["--mount", "type=bind,src=/workspace/project,dst=/workspace/project"]
    assert translate_bind_sources(args, container) == [
        "--mount", "type=bind,src=/host/project,dst=/workspace/project",
    ]


def test_private_endpoint_needs_no_translation(tmp_path: Path) -> None:
    """A private endpoint in a new directory cannot be a socket mounted from the host."""
    env = {"DOCKER_HOST": f"unix://{tmp_path}/docker.sock", "PATH": str(tmp_path)}
    assert not requires_translation(env)


def test_launcher_leaves_local_bind_sources_alone(tmp_path: Path) -> None:
    """A launcher using a local endpoint keeps the bind sources without calling Docker."""
    env = {"DOCKER_HOST": f"unix://{tmp_path}/docker.sock", "PATH": str(tmp_path)}
    args = ["--mount", "type=bind,src=/workspace/project,dst=/workspace/project"]
    assert translate_for_external_daemon(list(args), env) == args
