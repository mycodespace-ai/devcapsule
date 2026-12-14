"""The host side of session logs: where a checkout keeps them, what a session records.

The launcher creates one directory per session under the checkout's state
namespace, the same configuration home's ``state/projects/by-path/<id>``
that holds the IDE's own log slot, binds it into the capsule at
:data:`SESSION_LOG_DESTINATION`, and writes its own log and the session
manifest there. The capsule side is ``devcapsule.container_runtime``; the
file naming and levels are ``devcapsule.logs``.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
import fcntl
import json
import os
import re
import sys
from pathlib import Path
import time
from typing import Any, Iterator, Mapping, Sequence

from devcapsule import logs
from devcapsule._redaction import redact_text
from devcapsule.build_info import BuildInfoError, current_build_info
from devcapsule.compat import CliError, DecisionPending
from devcapsule.project import project_namespace
from devcapsule.platforms import XdgHomes

SESSION_LOG_DESTINATION = "/var/log/devcapsule"
"""The session's log directory inside the capsule; ``$DEVCAPSULE_LOG_DIR`` names it too."""
LAUNCHER_LOG_COMPONENT = "launcher"
LOGS_DIRECTORY_NAME = "logs"


def session_logs_root(project_path: str | Path, environ: Mapping[str, str] | None = None) -> Path:
    """``<state namespace>/logs`` for the checkout at ``project_path``, not created."""

    state = XdgHomes.from_environment(environ).state.expanduser()
    return state / "projects" / "by-path" / project_namespace(project_path) / LOGS_DIRECTORY_NAME


@dataclass
class LaunchPreparation:
    """Identity carried from the first host operation into the attached session."""

    session_id: str
    started_at: float
    attached: bool = False


@contextmanager
def preparation_log(
    project: Path, mount: str, component: str, env: Mapping[str, str],
) -> Iterator[LaunchPreparation | None]:
    """Record a real launch before Docker has an image or a container to inspect."""
    started = time.time()
    attempt = LaunchPreparation(logs.new_session_id(started), started)
    directory = session_logs_root(project, env) / attempt.session_id
    try:
        budget = logs.budget_from_environment(env)
    except logs.LogBudgetError:
        budget = logs.DEFAULT_BUDGET_BYTES
    try:
        directory.mkdir(mode=0o700, parents=True)
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except OSError as exc:
        print(f"Cannot open launcher log at {directory} ({exc}). Continuing on the console.", file=sys.stderr)
        yield None
        return

    try:
        # A nonblocking probe distinguishes a live preparation from a launcher
        # killed before it could record an end. The kernel releases this on exit.
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            manifest = session_manifest(
                session_id=attempt.session_id, project=project, project_mount=mount,
                image="", container_name="", component=component, budget_bytes=budget, started_at=started,
            )
            write_session_manifest(directory, {**manifest, "phase": "preparing"})
        except OSError as exc:
            print(f"Cannot record launch preparation in {directory} ({exc}).", file=sys.stderr)
        path = logs.configure(LAUNCHER_LOG_COMPONENT, directory, environ=env,
                              segment_bytes=logs.segment_bytes_for(budget))
        if path is not None:
            print(f"Launcher log: {path}", file=sys.stderr, flush=True)
        events = logs.events_logger(LAUNCHER_LOG_COMPONENT)
        events.info("Preparing %s for %s", component, project)
        logs.prune_sessions(directory.parent, budget_bytes=budget, current=directory.name)
        exit_code = 1
        try:
            yield attempt
        except BaseException as exc:
            if not attempt.attached:
                if isinstance(exc, KeyboardInterrupt):
                    exit_code = 130
                elif isinstance(exc, DecisionPending):
                    exit_code = DecisionPending.EXIT_STATUS
                elif isinstance(exc, CliError):
                    exit_code = 2
                # Keep the operation and cause. Drop command transcripts and
                # arbitrary URLs, which may contain credentials or signed paths.
                reason = type(exc).__name__
                if isinstance(exc, CliError):
                    line = str(exc).partition("\n")[0].partition("The command executed was")[0]
                    reason = redact_text(re.sub(r"\b[\w+.-]+://\S+", "<url>", line)).strip()
                events.info("Launch preparation stopped: %s", reason)
            raise
        finally:
            if not attempt.attached:
                try:
                    mark_session_ended(directory, exit_code)
                except OSError as exc:
                    print(f"Cannot record the end of preparation in {directory} ({exc}).", file=sys.stderr)
                logs.reset()
    finally:
        os.close(fd)


def session_manifest(
    *,
    session_id: str,
    project: Path,
    project_mount: str,
    image: str,
    container_name: str,
    component: str,
    budget_bytes: int = logs.DEFAULT_BUDGET_BYTES,
    started_at: float | None = None,
    network_mode: str | None = None,
    display: Mapping[str, Any] | None = None,
    console: Mapping[str, Any] | None = None,
    ide_logs: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """What ties a session's logs to their inputs: identities and versions."""

    try:
        build = current_build_info()
        launcher = {"version": build.version, "source": build.source_revision, "mnemonic": build.build_mnemonic}
    except BuildInfoError as error:
        launcher = {"version": "unknown", "source": "", "mnemonic": "unknown", "error": str(error)}
    manifest: dict[str, Any] = {
        "format": 1,
        "session": session_id,
        "started-at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() if started_at is None else started_at)),
        "launcher": launcher,
        "image": image,
        "container": container_name,
        "project": {"path": str(project), "mount": project_mount},
        "component": component,
        "logs": {
            "directory": SESSION_LOG_DESTINATION,
            "pattern": f"{logs.LOG_FILE_PREFIX}<component>{logs.LOG_FILE_SUFFIX}",
            "budget-bytes": budget_bytes,
            "segment-bytes": logs.segment_bytes_for(budget_bytes),
            "rotations": logs.ROTATIONS,
        },
    }
    if network_mode is not None:
        manifest["network-mode"] = network_mode
    if display is not None:
        manifest["display"] = dict(display)
    if console is not None:
        manifest["console"] = dict(console)
    if ide_logs is not None:
        manifest["ide-logs"] = [dict(entry) for entry in ide_logs]
    return manifest


def write_session_manifest(directory: Path, manifest: Mapping[str, Any]) -> Path:
    path = directory / logs.SESSION_MANIFEST
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def mark_session_ended(directory: Path, exit_code: int | None, *, ended_at: float | None = None) -> Path:
    """Record the session's end in its manifest: when, and the launcher's exit code (130 after an interrupt).

    The end record is what lets a later launch prune the session; see
    ``devcapsule.logs.session_ended``. A manifest that is missing or
    unreadable is replaced by one that carries the end alone.
    """

    path = directory / logs.SESSION_MANIFEST
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(manifest, dict):
            manifest = {"format": 1}
    except (OSError, ValueError):
        manifest = {"format": 1}
    manifest["ended-at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() if ended_at is None else ended_at))
    manifest["exit-code"] = exit_code
    return write_session_manifest(directory, manifest)
