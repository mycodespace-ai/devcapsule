"""Mount detection and bind translation from explicit files and inspections."""

from pathlib import Path

import pytest

from devcapsule.host_daemon import (
    HostDaemonError, docker_socket, host_path, in_container, socket_is_external, translate_bind_sources,
)
from devcapsule.recursive_dogfood import ContainerInspection, Mount


HOST_PROJECT = "/home/developer/work/project"
HOST_HOME = "/home/developer/.local/share/devcapsule/home"


def container(*extra: Mount) -> ContainerInspection:
    return ContainerInspection(
        identity="c" * 64,
        name="devcapsule-current",
        image="sha256:" + "ab" * 32,
        source_revision=None,
        network_mode="host",
        mounts=(
            Mount(source=HOST_PROJECT, destination="/workspace/project", kind="bind", writable=True),
            Mount(source=HOST_HOME, destination="/home/devcapsule", kind="bind", writable=True),
            *extra,
        ),
        upper_directory="/var/lib/docker/overlay2/abc/diff",
    )


def mountinfo(tmp_path: Path, *targets: str) -> Path:
    path = tmp_path / "mountinfo"
    lines = [
        f"36 35 0:32 / {target} rw,relatime shared:15 - tmpfs tmpfs rw"
        for target in targets
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


@pytest.mark.parametrize("present", [True, False])
def test_container_marker_detection(tmp_path: Path, present: bool) -> None:
    """Only a host with a container marker needs a socket mount check."""
    marker = tmp_path / ".dockerenv"
    if present:
        marker.touch()
    assert in_container(marker) is present


@pytest.mark.parametrize("env,expected", [
    ({"DOCKER_HOST": "unix:///run/host-docker.sock"}, "/run/host-docker.sock"),
    ({}, "/var/run/docker.sock"),
    ({"DOCKER_HOST": "tcp://10.0.0.1:2376"}, "/var/run/docker.sock"),
])
def test_socket_from_docker_host_is_used(env: dict[str, str], expected: str) -> None:
    """Only a Unix endpoint overrides the default Docker socket."""
    assert docker_socket(env) == Path(expected)


def test_bind_mounted_socket_is_external(tmp_path: Path) -> None:
    """An explicit socket mount puts the daemon outside the container."""
    info = mountinfo(tmp_path, "/run/host-docker.sock", "/tmp")

    assert socket_is_external(Path("/run/host-docker.sock"), info) is True


def test_inner_daemon_socket_is_not_external(tmp_path: Path) -> None:
    """Mounting a parent directory does not establish a socket bind."""
    # docker-in-docker creates its socket as an ordinary file, not a mount.
    info = mountinfo(tmp_path, "/tmp", "/run")

    assert socket_is_external(Path("/var/run/docker.sock"), info) is False


def test_absent_mountinfo_is_treated_as_not_external(tmp_path: Path) -> None:
    """A missing mount table provides no evidence of an external socket."""
    assert socket_is_external(Path("/var/run/docker.sock"), tmp_path / "absent") is False


@pytest.mark.parametrize("source,expected", [
    ("/workspace/project", HOST_PROJECT),
    ("/workspace/project/backend/app", f"{HOST_PROJECT}/backend/app"),
    ("/home/devcapsule/data", f"{HOST_HOME}/data"),
    ("/home/devcapsule/.cache/x", "/host/cache/x"),
])
def test_deepest_mount_maps_a_source_and_its_children(source: str, expected: str) -> None:
    """A more specific bind overrides the enclosing directory's mapping."""
    inspection = container(Mount(source="/host/cache", destination="/home/devcapsule/.cache",
                                 kind="bind", writable=True))
    assert str(host_path(Path(source), inspection)) == expected


def test_unbacked_path_fails_loudly_instead_of_creating_an_empty_directory() -> None:
    """An unmounted source is refused before Docker could create an empty host directory."""
    with pytest.raises(HostDaemonError) as error:
        host_path(Path("/opt/not-mounted/thing"), container())

    message = str(error.value)
    assert "not backed by any mount" in message
    assert "empty directory" in message


def test_translation_rewrites_only_bind_sources() -> None:
    """Translation retains destinations, mount options and all unrelated arguments."""
    args = [
        "--name",
        "child",
        "--mount",
        "type=bind,src=/workspace/project,dst=/workspace/project",
        "--mount",
        "type=bind,src=/home/devcapsule/.cache,dst=/home/devcapsule/.cache,ro",
        "--tmpfs",
        "/tmp:rw",
        "--env",
        "SRC=/workspace/project",
    ]

    translated = translate_bind_sources(args, container())

    assert translated[3] == f"type=bind,src={HOST_PROJECT},dst=/workspace/project"
    assert translated[5] == f"type=bind,src={HOST_HOME}/.cache,dst=/home/devcapsule/.cache,ro"
    # Non-mount arguments are untouched, including values that look like paths.
    assert translated[6:] == ["--tmpfs", "/tmp:rw", "--env", "SRC=/workspace/project"]


def test_volume_mounts_are_left_alone() -> None:
    """Named volumes belong to the daemon and have no source path to translate."""
    args = ["--mount", "type=volume,dst=/var/lib/docker"]

    assert translate_bind_sources(args, container()) == args
