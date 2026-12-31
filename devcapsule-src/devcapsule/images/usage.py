"""The record of when this home last used each capsule image.

Docker stores when an image was created and not when it was last used. The
storage budget removes the least recently used images first, so the
launcher keeps that fact itself, in one TOML file in the home's state.

Public surface:

- :class:`PresentImage`: a capsule image that the Docker daemon holds.
- :class:`ImageUse`: one entry of the record.
- :class:`UsageRecord`: the record; :data:`NEW_RECORD` is the record of a
  home that never ran this code.
- :func:`adopted`, :func:`used`, :func:`repaired`: the three changes to a
  record, each a function of values that returns a new record.
- :func:`parse_usage`, :func:`usage_document`: the file format.
- :func:`record_image_use`: read, change and write the file under a lock.
- :func:`read_usage`: read the file for a report.
- :func:`last_use_dates`: the dates that ``images list`` shows.

The design, the adoption rule and the owner's rulings are in
``engineering-docs/design-notes/devcapsule/2026-12-31-local-storage-budget-and-image-reaping.md``.
This module removes nothing. It takes every host input as a value: the path
of the file, the time, and the function that lists the daemon's images.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, replace
from datetime import UTC, datetime
import fcntl
import os
from pathlib import Path
import re
import stat
import tomllib
from typing import Any, Callable, Iterable, Iterator, Mapping

from devcapsule.compat import CliError
from devcapsule.configuration.file_formats import render_toml
from devcapsule.configuration.storage import atomic_write

__all__ = [
    "FORMAT_VERSION",
    "ImageUse",
    "NEW_RECORD",
    "PresentImage",
    "UsageRecord",
    "adopted",
    "last_use_dates",
    "parse_usage",
    "read_usage",
    "record_image_use",
    "repaired",
    "usage_document",
    "used",
]

FORMAT_VERSION = 1
_ENTRY_KEYS = frozenset({"name", "component", "first-recorded", "last-used", "checkouts"})
_RECORD_KEYS = frozenset({"version", "adopted", "images"})


@dataclass(frozen=True)
class PresentImage:
    """A capsule image in the Docker store: its ID, canonical name, component and creation time in seconds."""

    image_id: str
    name: str
    component: str
    created: int
    runtime_digest: str = ""


@dataclass(frozen=True)
class ImageUse:
    """What the home knows about one image: times in seconds since the epoch, checkouts as absolute paths."""

    image_id: str
    name: str
    component: str
    first_recorded: int
    last_used: int
    checkouts: tuple[str, ...] = ()
    runtime_digest: str = ""


@dataclass(frozen=True)
class UsageRecord:
    """The entries by image ID, and whether the one adoption of earlier images is done."""

    adopted: bool
    images: tuple[ImageUse, ...]

    def entry(self, image_id: str) -> ImageUse | None:
        """Return the entry of ``image_id``, or ``None`` when the home did not record that image."""
        key = _canonical_id(image_id)
        return next((item for item in self.images if item.image_id == key), None)


NEW_RECORD = UsageRecord(adopted=False, images=())


def _canonical_id(value: str) -> str:
    """Docker can report the same full digest with or without the algorithm."""
    return f"sha256:{value}" if re.fullmatch("[0-9a-f]{64}", value) else value


def _with_entry(record: UsageRecord, entry: ImageUse) -> UsageRecord:
    others = tuple(item for item in record.images if item.image_id != entry.image_id)
    return replace(record, images=tuple(sorted((*others, entry), key=lambda item: item.image_id)))


def adopted(record: UsageRecord, present: Iterable[PresentImage], now: int) -> UsageRecord:
    """Record every present image that has no entry, once for the life of a record.

    The creation time of an image becomes its time of last use, and never a
    time after ``now``. A record that is already adopted comes back
    unchanged: an image that appears later without an entry stays
    unrecorded, and the collector does not touch it.
    """
    if record.adopted:
        return record
    entries = {item.image_id: item for item in record.images}
    for image in present:
        key = _canonical_id(image.image_id)
        entries.setdefault(key, ImageUse(
            key, image.name, image.component, first_recorded=now,
            last_used=max(0, min(image.created, now)), runtime_digest=image.runtime_digest,
        ))
    return UsageRecord(True, tuple(entries[key] for key in sorted(entries)))


def used(record: UsageRecord, image_id: str, name: str, component: str, checkout: str, now: int,
         *, runtime_digest: str = "") -> UsageRecord:
    """Record that ``checkout`` built or launched the image at ``now``.

    The time of last use never moves back, so a clock that was set back
    does not make a fresh image look old.
    """
    image_id = _canonical_id(image_id)
    known = record.entry(image_id)
    if known is None:
        return _with_entry(record, ImageUse(image_id, name, component, now, now, (checkout,), runtime_digest))
    return _with_entry(record, replace(
        known, name=name, component=component, last_used=max(known.last_used, now),
        runtime_digest=runtime_digest or known.runtime_digest,
        checkouts=tuple(sorted({*known.checkouts, checkout}))))


def repaired(record: UsageRecord, present_ids: Iterable[str]) -> UsageRecord:
    """Drop the entries whose image the daemon no longer holds."""
    present = frozenset(_canonical_id(value) for value in present_ids)
    return replace(record, images=tuple(item for item in record.images if item.image_id in present))


def usage_document(record: UsageRecord) -> dict[str, Any]:
    """Return the TOML document of ``record``; :func:`parse_usage` reads it back to an equal record."""
    return {
        "version": FORMAT_VERSION,
        "adopted": record.adopted,
        "images": {
            item.image_id: {
                "name": item.name, "component": item.component,
                "first-recorded": item.first_recorded, "last-used": item.last_used,
                "checkouts": list(item.checkouts),
                **({"runtime-digest": item.runtime_digest} if item.runtime_digest else {}),
            }
            for item in record.images
        },
    }


def _time(value: object) -> bool:
    # Last second of year 9999 UTC. Every accepted timestamp must print.
    return type(value) is int and 0 <= value <= 253_402_300_799


def parse_usage(document: Mapping[str, Any]) -> UsageRecord:
    """Return the record that ``document`` holds; raise :class:`CliError` when it is not a usage record.

    A document of another format version is refused, and so is an unknown
    key: a launcher that does not understand a record must not rewrite it.
    """
    images = document.get("images", {})
    version = document.get("version")
    if (type(version) is not int or version != FORMAT_VERSION or not isinstance(document.get("adopted"), bool)
            or set(document) - _RECORD_KEYS or not isinstance(images, dict)):
        raise CliError(f"not an image usage record of format {FORMAT_VERSION}")
    entries: dict[str, ImageUse] = {}
    for image_id, fields in images.items():
        if not isinstance(fields, dict) or set(fields) - {"runtime-digest"} != _ENTRY_KEYS:
            raise CliError(f"the entry of image {image_id} needs {sorted(_ENTRY_KEYS)} and permits optional runtime-digest")
        checkouts = fields["checkouts"]
        digest = fields.get("runtime-digest", "")
        if (not isinstance(image_id, str) or not image_id or not isinstance(digest, str)
                or not isinstance(fields["name"], str) or not isinstance(fields["component"], str)
                or not _time(fields["first-recorded"]) or not _time(fields["last-used"])
                or not isinstance(checkouts, list) or not all(isinstance(item, str) for item in checkouts)):
            raise CliError(f"the entry of image {image_id} has a field of the wrong type")
        key = _canonical_id(image_id)
        if key in entries:
            raise CliError(f"duplicate image ID {key}")
        entries[key] = ImageUse(key, fields["name"], fields["component"],
                                fields["first-recorded"], fields["last-used"], tuple(checkouts), digest)
    return UsageRecord(document["adopted"], tuple(entries[key] for key in sorted(entries)))


class _DamagedFile(CliError):
    """Invalid UTF-8 or TOML. An unfamiliar schema or an I/O failure is different."""


def _load(path: Path) -> UsageRecord:
    try:
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            return NEW_RECORD
        if not stat.S_ISREG(mode):
            raise CliError(f"{path} is not a regular file")
        document = tomllib.loads(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise _DamagedFile(f"{path} is not UTF-8 TOML: {exc}") from exc
    except (OSError, ValueError, RecursionError, OverflowError) as exc:
        raise CliError(f"cannot read {path}: {exc}") from exc
    try:
        return parse_usage(document)
    except CliError as exc:
        raise CliError(f"{path}: {exc}") from exc


def read_usage(path: Path, report: Callable[[str], None]) -> UsageRecord:
    """Return the record in ``path`` for a report; change nothing.

    A home without the file gives :data:`NEW_RECORD`. A file that cannot be
    read gives a record without entries and one line to ``report``, so a
    listing still prints.
    """
    try:
        return _load(path)
    except CliError as exc:
        report(f"Warning: the image usage record is unreadable; times of last use are not shown ({exc}).")
        return NEW_RECORD


@contextmanager
def _locked(path: Path) -> Iterator[None]:
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = path.with_name(path.name + ".lock")
    fd = os.open(lock, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)  # Closing the descriptor releases the lock.


def _backup(path: Path) -> Path:
    """Keep the original inode at both names until atomic_write replaces the live one."""
    number = 0
    while True:
        suffix = ".unreadable" if not number else f".unreadable.{number}"
        aside = path.with_name(path.name + suffix)
        try:
            aside.hardlink_to(path)
        except FileExistsError:
            number += 1
            continue
        return aside


def _prepare_record(path: Path, now: int, present: Callable[[], Iterable[PresentImage]],
                    report: Callable[[str], None]) -> UsageRecord:
    """Reserve the inventory under the writer lock before the first Docker query."""
    try:
        record = _load(path)
    except _DamagedFile as exc:
        aside = _backup(path)
        report(f"Warning: {exc}. Kept a copy at {aside}. Recording explicit uses only.")
        return NEW_RECORD

    # A previous launcher could move a damaged record away and then crash.
    # Neither a backup nor a reservation proves that adoption completed.
    backup = path.with_name(path.name + ".unreadable")
    reservation = path.with_name(path.name + ".adoption")
    try:
        reservation.touch(mode=0o600, exist_ok=False)
    except FileExistsError:
        if not record.adopted:
            report(f"Warning: missing or incomplete image adoption ({reservation}). Recording explicit uses only.")
        return record
    if record.adopted:
        return record  # An older record now has a reservation too.
    if backup.exists():
        report(f"Warning: found a previous usage backup ({backup}). Recording explicit uses only.")
        return record
    try:
        snapshot = tuple(present())
    except Exception:
        reservation.unlink()
        raise
    return adopted(record, snapshot, now)


def record_image_use(
    path: Path,
    *,
    image_id: str,
    name: str,
    component: str,
    checkout: str,
    now: int,
    present: Callable[[], Iterable[PresentImage]],
    report: Callable[[str], None],
    runtime_digest: str = "",
) -> UsageRecord:
    """Record one use of one image in the file at ``path`` and return the record written.

    The change happens under an exclusive lock on a file beside ``path``, so
    two launches do not lose each other's entry. The first call in a home
    adopts the images that ``present`` returns; later calls do not call
    ``present``.

    A reservation beside the file prevents a second inventory even after
    interruption or loss of the record. A failed Docker listing releases it.

    Leave unsupported schemas and inaccessible files in place. For invalid
    UTF-8 or TOML, keep a backup and record only the explicit use. The live
    path must never disappear during recovery, even if the write fails.
    """
    if not image_id:
        raise CliError("cannot record an empty image ID")
    if not _time(now):
        raise CliError("image use time is outside the UTC date range")
    with _locked(path):
        record = _prepare_record(path, now, present, report)
        record = used(record, image_id, name, component, checkout, now, runtime_digest=runtime_digest)
        # DEL is valid in a Unix path but TOML requires it to be escaped.
        text = render_toml(usage_document(record)).replace("\x7f", r"\u007f")
        atomic_write(path, text)
    return record


def last_use_dates(record: UsageRecord) -> dict[str, str]:
    """Return UTC dates by full digest. The table shortens IDs only for display."""
    return {
        item.image_id.removeprefix("sha256:"): datetime.fromtimestamp(item.last_used, UTC).date().isoformat()
        for item in record.images
    }
