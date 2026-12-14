"""Diagnostic rendering at a prepared launch boundary, not subprocess interception."""
from __future__ import annotations

from contextlib import contextmanager, redirect_stdout
import os
import shlex
import sys
from threading import Condition, Thread
from time import monotonic
from typing import Callable, Iterator, Sequence

from devcapsule import logs
from devcapsule._redaction import redact_text
from devcapsule.launch.session_logs import LAUNCHER_LOG_COMPONENT


@contextmanager
def launch_progress(*, interval: float = 10) -> Iterator[Callable[[str], None]]:
    """Flush launch diagnostics to stderr and repeat the active step during blocking calls."""
    changed = Condition()
    current = "Preparing the capsule environment"
    started = monotonic()
    finished = False

    events = logs.events_logger(LAUNCHER_LOG_COMPONENT)

    def emit(message: str) -> None:
        events.info("%s", redact_text(message))
        print(message, file=sys.stderr, flush=True)

    def report(message: str) -> None:
        nonlocal current, started
        with changed:
            current, started = message, monotonic()
            emit(message)
            changed.notify()

    def watch() -> None:
        with changed:
            while not finished:
                if not changed.wait(interval):
                    elapsed = int(monotonic() - started)
                    emit(f"[{elapsed}s elapsed] {current}")

    worker = Thread(target=watch, name="devcapsule-launch-progress", daemon=True)
    worker.start()
    try:
        yield report
    finally:
        with changed:
            finished = True
            changed.notify()
        worker.join()


@contextmanager
def preparation_diagnostics() -> Iterator[None]:
    """Reserve stdout for the result of this foreground CLI operation.

    redirect_stdout covers Python writers; descriptor redirection also covers
    inherited output from image preparation's child processes. Restore both on
    failure. This is scoped to project-run printing, never applied to normal run.
    """
    sys.stdout.flush()
    sys.stderr.flush()
    saved = os.dup(1)
    try:
        os.dup2(2, 1)
        with redirect_stdout(sys.stderr):
            yield
    finally:
        try:
            sys.stderr.flush()
        finally:
            os.dup2(saved, 1)
            os.close(saved)


def render_command(command: Sequence[str], comments: Sequence[str]) -> str:
    """Comments are separate shell lines, never embedded in a continuation."""
    explanation = "".join("# " + line + "\n" for comment in comments for line in comment.splitlines())
    return explanation + " \\\n  ".join(shlex.quote(arg) for arg in command) + "\n"
