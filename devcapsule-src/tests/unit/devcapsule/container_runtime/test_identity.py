"""Unit tests of ``devcapsule/container_runtime/identity.py``: what the capsule user is given when root prepares the session."""

from __future__ import annotations

from pathlib import Path

import pytest

from devcapsule.container_runtime.contract import Identity
from devcapsule.container_runtime.identity import (
    CapsuleUser,
    MAXIMUM_KERNEL_ID,
    nested_user_namespace_files,
    runs_as_nested_user,
)

DEVELOPER = Identity(1000, 1001, "developer")
ROOT = Identity(0, 0, "root")
PREPARED_BY_ROOT = CapsuleUser(DEVELOPER, caller_uid=0)
PREPARED_BY_THE_USER = CapsuleUser(DEVELOPER, caller_uid=1000)
ROOTLESS_ROOT = CapsuleUser(ROOT, caller_uid=0)


def test_command_drops_to_the_capsule_user_when_the_caller_is_root() -> None:
    """For a root caller, ``command`` prefixes the command with ``gosu`` and the capsule user's ``uid:gid``."""
    assert PREPARED_BY_ROOT.command(("ide", "--wait")) == ("gosu", "1000:1001", "ide", "--wait")


def test_command_leaves_the_command_alone_when_the_caller_is_not_root() -> None:
    """For any caller but root, ``command`` returns the command unchanged."""
    assert PREPARED_BY_THE_USER.command(("ide", "--wait")) == ("ide", "--wait")


@pytest.mark.parametrize("user", [PREPARED_BY_ROOT, PREPARED_BY_THE_USER, ROOTLESS_ROOT])
def test_command_refuses_an_empty_command(user: CapsuleUser) -> None:
    """An empty command raises ``ValueError``, whoever the caller is."""
    with pytest.raises(ValueError, match="must not be empty"):
        user.command(())


def test_owner_changes_give_each_created_path_to_the_capsule_user_when_the_caller_is_root() -> None:
    """For a root caller, ``owner_changes`` names the capsule user's uid and gid for every path, in the given order."""
    created = (Path("/home/developer/.ssh"), Path("/run/user"), Path("/run/user/1000"))

    assert PREPARED_BY_ROOT.owner_changes(created) == (
        (Path("/home/developer/.ssh"), 1000, 1001),
        (Path("/run/user"), 1000, 1001),
        (Path("/run/user/1000"), 1000, 1001),
    )


def test_owner_changes_are_none_when_the_caller_is_not_root() -> None:
    """For any caller but root, ``owner_changes`` is empty: what that caller creates is its own."""
    assert PREPARED_BY_THE_USER.owner_changes((Path("/home/developer/.ssh"),)) == ()


def test_command_does_not_wrap_root_identity_in_gosu() -> None:
    """When both the caller and the target identity are ``0:0`` (rootless Docker), ``command`` omits ``gosu``."""
    assert ROOTLESS_ROOT.command(("ide", "--wait")) == ("ide", "--wait")


def test_owner_changes_are_none_when_the_target_identity_is_root() -> None:
    """When the caller and target identity are both ``0:0``, ``owner_changes`` avoids redundant ``chown`` calls."""
    assert ROOTLESS_ROOT.owner_changes((Path("/home/devcapsule/.ssh"),)) == ()


@pytest.mark.parametrize("uid,gid", [(0, 1001), (1000, 0)])
def test_root_caller_switches_when_one_target_id_differs(uid: int, gid: int) -> None:
    """A target with only one zero ID still requires gosu; only 0:0 bypasses it."""
    user = CapsuleUser(Identity(uid, gid, "developer"), caller_uid=0)
    assert user.command(("ide",)) == ("gosu", f"{uid}:{gid}", "ide")


def test_non_root_caller_keeps_a_root_target_command() -> None:
    """A non-root caller does not try to elevate itself even for a root target."""
    assert CapsuleUser(ROOT, caller_uid=1000).command(("ide",)) == ("ide",)


@pytest.mark.parametrize("host_uid", [1000, MAXIMUM_KERNEL_ID])
def test_a_rootless_launch_without_sudo_runs_as_a_nested_user(host_uid: int) -> None:
    """On a rootless daemon, a launch for a valid non-root host user without development sudo runs as a nested user."""
    assert runs_as_nested_user(rootless_docker=True, development_sudo=False, host_uid=host_uid) is True


def test_a_rootless_launch_with_sudo_keeps_the_root_session() -> None:
    """Development sudo needs real root, so a rootless launch that has it does not run as a nested user."""
    assert runs_as_nested_user(rootless_docker=True, development_sudo=True, host_uid=1000) is False


@pytest.mark.parametrize("host_uid", [0, -1, MAXIMUM_KERNEL_ID + 1])
def test_a_rootless_launch_whose_host_uid_cannot_become_a_nested_user_keeps_the_root_session(host_uid: int) -> None:
    """A host user whose UID is 0 or outside the kernel's range cannot enter a non-root nested namespace."""
    assert runs_as_nested_user(rootless_docker=True, development_sudo=False, host_uid=host_uid) is False


@pytest.mark.parametrize("development_sudo", [False, True])
def test_a_rootful_launch_never_runs_as_a_nested_user(development_sudo: bool) -> None:
    """On a rootful daemon the container already runs as the host user, with or without development sudo."""
    assert runs_as_nested_user(rootless_docker=False, development_sudo=development_sudo, host_uid=1000) is False


@pytest.mark.parametrize(
    "request_value,expected_uid,expected_gid",
    [
        ("1000:1001", 1000, 1001),
        ("1000:0", 1000, 0),
        (f"{MAXIMUM_KERNEL_ID}:{MAXIMUM_KERNEL_ID}", MAXIMUM_KERNEL_ID, MAXIMUM_KERNEL_ID),
    ],
)
def test_namespace_files_map_container_root_to_the_requested_user(
    request_value: str, expected_uid: int, expected_gid: int,
) -> None:
    """For a root caller, the files deny ``setgroups`` first, then map container root to the requested IDs, zero GID included."""
    assert nested_user_namespace_files(request_value, caller_uid=0) == (
        ("/proc/self/setgroups", "deny"),
        ("/proc/self/uid_map", f"{expected_uid} 0 1"),
        ("/proc/self/gid_map", f"{expected_gid} 0 1"),
    )


@pytest.mark.parametrize("request_value", [None, ""])
def test_namespace_files_are_none_without_a_request(request_value: str | None) -> None:
    """Without a request there is nothing to write: the session keeps the IDs the container started with."""
    assert nested_user_namespace_files(request_value, caller_uid=0) == ()


def test_namespace_files_are_none_when_the_caller_is_not_root() -> None:
    """Any caller but container root already has its IDs, so a request moves nobody."""
    assert nested_user_namespace_files("1000:1001", caller_uid=1000) == ()


def test_namespace_files_are_none_for_a_request_to_stay_root() -> None:
    """A request for ``0:0`` asks for the IDs the caller has, so nothing is written."""
    assert nested_user_namespace_files("0:0", caller_uid=0) == ()


@pytest.mark.parametrize(
    "request_value",
    [
        "1000",
        "1000:",
        ":1000",
        "developer:developer",
        "1000:1001:1002",
        "-1:1000",
        "+1000:1000",
        "1000 1000",
        " 1000:1000",
        "1000:1000 ",
        "\u0661\u0660\u0660\u0660:1000",
    ],
)
def test_namespace_files_refuse_a_request_that_is_not_two_decimal_ids(request_value: str) -> None:
    """A request that is not ``UID:GID`` in ASCII decimal raises ``ValueError`` naming the variable."""
    with pytest.raises(ValueError, match="DEVCAPSULE_NESTED_USER must be UID:GID"):
        nested_user_namespace_files(request_value, caller_uid=0)


@pytest.mark.parametrize(
    "request_value",
    [f"{MAXIMUM_KERNEL_ID + 1}:1000", f"1000:{MAXIMUM_KERNEL_ID + 1}", "4294967296:1000"],
)
def test_namespace_files_refuse_an_id_beyond_the_kernel_range(request_value: str) -> None:
    """An ID beyond the kernel's mapped range raises ``ValueError`` before any partial map write can occur."""
    with pytest.raises(ValueError, match="DEVCAPSULE_NESTED_USER IDs must be at most"):
        nested_user_namespace_files(request_value, caller_uid=0)


def test_namespace_files_refuse_uid_zero_with_a_non_zero_gid() -> None:
    """A request for UID 0 with a non-zero GID raises ``ValueError``: the nested namespace cannot leave UID 0 or run gosu."""
    with pytest.raises(ValueError, match="DEVCAPSULE_NESTED_USER cannot map UID 0"):
        nested_user_namespace_files("0:1000", caller_uid=0)
