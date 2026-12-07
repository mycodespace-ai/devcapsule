"""The capsule user as the preparing process sees it; gosu owns the security-sensitive switch.

Under rootless Docker there is no switch for gosu to make: the host user is
container root. ``runs_as_nested_user`` is the launcher's decision to give the
session the host user's own IDs there, and ``nested_user_namespace_files``
is what the entrypoint writes to do it.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .contract import Identity

__all__ = [
    "CapsuleUser",
    "MAXIMUM_KERNEL_ID",
    "NESTED_USER_ENV",
    "nested_user_namespace_files",
    "runs_as_nested_user",
]

NESTED_USER_ENV = "DEVCAPSULE_NESTED_USER"
"""``UID:GID`` the launcher sets when the session is to run in a nested user namespace."""

MAXIMUM_KERNEL_ID = 2**32 - 2
"""Greatest UID or GID Linux maps in a user namespace; ``2**32 - 1`` is ``(uid_t)-1``."""


def runs_as_nested_user(rootless_docker: bool, development_sudo: bool, host_uid: int) -> bool:
    """Whether a launch runs its session under the host user's own IDs in a nested user namespace.

    The launcher decides this before it starts the container. Under rootless
    Docker the host user is container root, so a capsule started as ``0:0``
    owns its bind mounts but every process in it is UID 0. When the host user
    has a valid non-root UID, the entrypoint leaves UID 0 and keeps that
    ownership by entering a nested user namespace; see
    :func:`nested_user_namespace_files`. ``sudo`` cannot work there, since no
    process in the nested namespace can become the root that ``sudo`` requires,
    so a launch with development sudo keeps the ``0:0`` session. A host user
    whose UID is already 0 also keeps ``0:0`` without capabilities. A rootful
    daemon needs none of this: its container runs as the host user directly.
    """

    return rootless_docker and not development_sudo and 0 < host_uid <= MAXIMUM_KERNEL_ID


def nested_user_namespace_files(request: str | None, caller_uid: int) -> tuple[tuple[str, str], ...]:
    """What to write, after ``unshare(CLONE_NEWUSER)``, to become the requested user; nothing when not asked.

    Under rootless Docker the host user is container root, so the bind-mounted
    checkout and state belong to container user 0. The launcher asks, in
    ``request`` as ``UID:GID``, for a session that keeps owning them without
    being UID 0. The answer is the kernel's three files, in the order the
    kernel requires: ``setgroups`` is denied before the group map, and each
    map gives exactly container root to the requested ID. Every other owner
    then shows as the unmapped ID ``65534``.

    Only container root is ever moved, since any other caller already has the
    IDs it should have; and a request for ``0:0`` moves nobody. A request
    that is not two ASCII decimal IDs within the kernel's range, or that asks
    for UID 0 with a non-zero GID, raises ``ValueError``.
    """

    if not request or caller_uid != 0:
        return ()
    uid_text, separator, gid_text = request.partition(":")
    if (
        not separator
        or not uid_text.isascii()
        or not uid_text.isdecimal()
        or not gid_text.isascii()
        or not gid_text.isdecimal()
    ):
        raise ValueError(f"{NESTED_USER_ENV} must be UID:GID, found {request!r}")
    uid = int(uid_text)
    gid = int(gid_text)
    if uid > MAXIMUM_KERNEL_ID or gid > MAXIMUM_KERNEL_ID:
        raise ValueError(
            f"{NESTED_USER_ENV} IDs must be at most {MAXIMUM_KERNEL_ID}, found {request!r}"
        )
    if uid == 0 and gid == 0:
        return ()
    if uid == 0:
        raise ValueError(
            f"{NESTED_USER_ENV} cannot map UID 0 with non-zero GID {gid}, found {request!r}"
        )
    return (
        ("/proc/self/setgroups", "deny"),
        ("/proc/self/uid_map", f"{uid} 0 1"),
        ("/proc/self/gid_map", f"{gid} 0 1"),
    )


@dataclass(frozen=True)
class CapsuleUser:
    """The capsule's user, and the effective uid of the process that prepares the session.

    The entrypoint reads that uid once and builds this value. Everything
    below asks it, and never the operating system, whether the caller is
    root: root must hand each child and each new directory to the capsule
    user, and any other caller already is that user.
    """

    identity: Identity
    caller_uid: int

    @property
    def caller_is_root(self) -> bool:
        return self.caller_uid == 0

    def command(self, command: tuple[str, ...]) -> tuple[str, ...]:
        """``command`` as a supervised child runs it: behind ``gosu`` when the caller is root.

        Every supervised child, infrastructure included, is wrapped the same
        way, so no display or IDE process ever runs as root. When the caller
        is root and the target identity is already ``0:0`` (as under rootless
        Docker, where host UID/GID map to container root), return ``command``
        unchanged rather than invoking ``gosu 0:0``, which ``--cap-drop ALL``
        refuses.
        """

        if not command:
            raise ValueError("foreground command must not be empty")
        if self.caller_is_root and (self.identity.uid != 0 or self.identity.gid != 0):
            return ("gosu", f"{self.identity.uid}:{self.identity.gid}", *command)
        return command

    def owner_changes(self, created: Iterable[Path]) -> tuple[tuple[Path, int, int], ...]:
        """The ``(path, uid, gid)`` changes that give ``created`` to the capsule user.

        One per path, in the given order, when the caller is root and the
        target identity is non-root; none otherwise, since the caller owns them
        already.
        """

        if not self.caller_is_root or (self.identity.uid == 0 and self.identity.gid == 0):
            return ()
        return tuple((path, self.identity.uid, self.identity.gid) for path in created)
