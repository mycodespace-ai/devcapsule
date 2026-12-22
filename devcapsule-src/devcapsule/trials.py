"""One checkout-local trial. Keep its baseline in the same transaction as the active pins."""
from __future__ import annotations

from contextlib import contextmanager
from copy import deepcopy
import fcntl
from pathlib import Path
from typing import Any, Iterator, Mapping
from uuid import uuid4

from devcapsule.compat import CliError
from devcapsule.configuration.capability_selection import compose_lock, effective_lock
from devcapsule.configuration.file_formats import render_toml, selected_version_lock
from devcapsule.configuration.model import Configuration
from devcapsule.configuration.storage import (
    ResolvedProject, activate_configuration, checkout_record_paths, load_checkout, load_settings,
    manifest_for, recommendation_lock_for,
)
from devcapsule.upgrade_catalog import software_changes

__all__ = ["activate", "baseline", "decide", "finish", "warning"]


@contextmanager
def _serialized(path: Path) -> Iterator[None]:
    # Never hold this lock over a download, a prompt or a running session.
    with path.with_suffix(".versions.lock").open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        yield


def baseline(checkout: Mapping[str, Any]) -> dict[str, Any]:
    lock = selected_version_lock({"version-set": checkout["version-set"]["trial"]["committed"]})
    assert lock is not None
    return lock


def warning(checkout: Mapping[str, Any], lock: Mapping[str, Any]) -> str:
    if "trial" not in checkout.get("version-set", {}):
        return ""
    changes = software_changes(baseline(checkout), lock)
    return "\n".join((
        "WARNING: This checkout is using trial versions.",
        *(f"  {change}" for change in changes),
        "As soon as you are happy with these versions, run",
        "  devcapsule project versions commit-trial",
        "A failed session or discard-trial rolls back ALL upgrades in this trial,",
        "even ones you have used for weeks. To undo them all, run",
        "  devcapsule project versions discard-trial",
    ))


def activate(selected: ResolvedProject, previous: dict[str, Any], composition: dict[str, Any],
             *, trial: bool) -> str | None:
    """Compare and publish after preparation. Every extension gets a new session identity."""
    path = selected.checkout_path
    checkout = deepcopy(selected.checkout)
    identity = None
    if trial:
        record = deepcopy(previous.get("version-set", {}).get("trial"))
        if record is None:
            record = {
                "committed": previous.get("version-set") or {
                    "format": 1, "lock": render_toml(composition),
                    "recommendation-digest": checkout["version-set"]["recommendation-digest"],
                },
                "following": "version-set" not in previous,
            }
        identity = uuid4().hex
        record["id"] = identity
        # A digest-specific approval follows only its own base. Never capture host grants.
        before = previous.get("authorization", {}).get("base-image")
        after = checkout.get("authorization", {}).get("base-image")
        if before != after:
            if "trial-base" not in record:
                record["prior-base"] = before or {}
            elif before != record["trial-base"]:
                record["prior-base"] = {}
            record["trial-base"] = after
        checkout["version-set"]["trial"] = record
    with _serialized(path):
        if load_checkout(path, selected.manifest, selected.root) != previous:
            raise CliError("Checkout changed during preparation. Review 'devcapsule project versions' and retry.")
        if "version-set" not in previous and trial:
            current = recommendation_lock_for(selected.root, selected.manifest)[1]
            if compose_lock(selected.manifest, current, previous) != composition:
                raise CliError("Project versions changed during preparation. Retry the upgrade.")
        resolution = Configuration(selected.manifest, selected.lock, checkout, load_settings()).resolve()
        activate_configuration(path, checkout, resolution.document())
    return identity


def decide(start: Path, *, commit: bool, session: ResolvedProject | None = None) -> str:
    """Resolve the current trial offline, without replaying a past checkout configuration."""
    root, manifest = manifest_for(start)
    path, _ = checkout_record_paths(manifest, root)
    if not path.exists():
        raise CliError("No open trial for this checkout.")
    with _serialized(path):
        checkout = load_checkout(path, manifest, root)
        record = checkout.get("version-set", {}).get("trial")
        if session is not None and (session.checkout_path != path or
                checkout.get("version-set") != session.checkout.get("version-set")):
            return "The trial changed during this session. The newer choice is unchanged."
        if record is None:
            raise CliError("No open trial for this checkout.")
        del checkout["version-set"]["trial"]
        lock = selected_version_lock(checkout)
        if not commit:
            checkout["version-set"] = record["committed"]
            lock = selected_version_lock(checkout)
            if record["following"]:
                # Resume following only if doing so restores exactly the original pins.
                try:
                    current = recommendation_lock_for(root, manifest)[1]
                    personal = {k: v for k, v in checkout.items() if k != "version-set"}
                    if compose_lock(manifest, current, personal) == lock:
                        del checkout["version-set"]
                except CliError:
                    pass  # The committed snapshot is still available offline.
            auth = checkout.get("authorization", {})
            if "trial-base" in record and auth.get("base-image") == record["trial-base"]:
                if record["prior-base"]:
                    auth["base-image"] = record["prior-base"]
                else:
                    auth.pop("base-image", None)
        assert lock is not None
        lock = effective_lock(manifest, lock, checkout, warn=False)
        resolution = Configuration(manifest, lock, checkout, load_settings()).resolve()
        activate_configuration(path, checkout, resolution.document())
        return ("Trial committed for this checkout." if commit else
                "Trial discarded. The next launch uses the committed versions.")


def finish(selected: ResolvedProject, exit_code: int, *, save: bool) -> str:
    """Only an exit from the still-current trial can change it."""
    if "trial" not in selected.checkout.get("version-set", {}) or (exit_code == 0 and not save):
        return ""
    if exit_code == 0:
        # Temporary software overrides cannot prove the saved set was the one tested.
        stored = selected_version_lock(selected.checkout)
        if stored is None or effective_lock(selected.manifest, stored, selected.checkout, warn=False) != selected.lock:
            return "The launched versions differed from the trial. The trial remains open."
    return decide(selected.root, commit=exit_code == 0, session=selected)
