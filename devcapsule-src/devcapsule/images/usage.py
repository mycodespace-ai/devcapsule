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
from datetime import datetime, timezone
import fcntl
from pathlib import Path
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


@dataclass(frozen=True)
class ImageUse:
    """What the home knows about one image: times in seconds since the epoch, checkouts as absolute paths."""

    image_id: str
    name: str
    component: str
    first_recorded: int
    last_used: int
    checkouts: tuple[str, ...] = ()


@dataclass(frozen=True)
class UsageRecord:
    """The entries by image ID, and whether the one adoption of earlier images is done."""

    adopted: bool
    images: tuple[ImageUse, ...]

    def entry(self, image_id: str) -> ImageUse | None:
        """Return the entry of ``image_id``, or ``None`` when the home did not record that image."""
        return next((item for item in self.images if item.image_id == image_id), None)


NEW_RECORD = UsageRecord(adopted=False, images=())
_STARTED_AGAIN = UsageRecord(adopted=True, images=())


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
    result = replace(record, adopted=True)
    for image in present:
        if result.entry(image.image_id) is None:
            result = _with_entry(result, ImageUse(
                image.image_id, image.name, image.component,
                first_recorded=now, last_used=min(image.created, now)))
    return result


def used(record: UsageRecord, image_id: str, name: str, component: str, checkout: str, now: int) -> UsageRecord:
    """Record that ``checkout`` built or launched the image at ``now``.

    The time of last use never moves back, so a clock that was set back
    does not make a fresh image look old.
    """
    known = record.entry(image_id)
    if known is None:
        return _with_entry(record, ImageUse(image_id, name, component, now, now, (checkout,)))
    return _with_entry(record, replace(
        known, name=name, component=component, last_used=max(known.last_used, now),
        checkouts=tuple(sorted({*known.checkouts, checkout}))))


def repaired(record: UsageRecord, present_ids: Iterable[str]) -> UsageRecord:
    """Drop the entries whose image the daemon no longer holds."""
    present = frozenset(present_ids)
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
            }
            for item in record.images
        },
    }


def _time(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def parse_usage(document: Mapping[str, Any]) -> UsageRecord:
    """Return the record that ``document`` holds; raise :class:`CliError` when it is not a usage record.

    A document of another format version is refused, and so is an unknown
    key: a launcher that does not understand a record must not rewrite it.
    """
    images = document.get("images", {})
    if (document.get("version") != FORMAT_VERSION or not isinstance(document.get("adopted"), bool)
            or set(document) - _RECORD_KEYS or not isinstance(images, dict)):
        raise CliError(f"not an image usage record of format {FORMAT_VERSION}")
    entries = []
    for image_id, fields in images.items():
        if not isinstance(fields, dict) or set(fields) != _ENTRY_KEYS:
            raise CliError(f"the entry of image {image_id} does not have exactly the fields {sorted(_ENTRY_KEYS)}")
        checkouts = fields["checkouts"]
        if (not image_id or not isinstance(fields["name"], str) or not isinstance(fields["component"], str)
                or not _time(fields["first-recorded"]) or not _time(fields["last-used"])
                or not isinstance(checkouts, list) or not all(isinstance(item, str) for item in checkouts)):
            raise CliError(f"the entry of image {image_id} has a field of the wrong type")
        entries.append(ImageUse(image_id, fields["name"], fields["component"],
                                fields["first-recorded"], fields["last-used"], tuple(checkouts)))
    return UsageRecord(document["adopted"], tuple(sorted(entries, key=lambda item: item.image_id)))


def _load(path: Path) -> UsageRecord:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return NEW_RECORD
    except (OSError, UnicodeDecodeError) as exc:
        raise CliError(f"cannot read {path}: {exc}") from exc
    try:
        return parse_usage(tomllib.loads(text))
    except tomllib.TOMLDecodeError as exc:
        raise CliError(f"{path} is not TOML: {exc}") from exc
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
        return _STARTED_AGAIN


@contextmanager
def _locked(path: Path) -> Iterator[None]:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_name(path.name + ".lock").open("a+b") as stream:
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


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
) -> UsageRecord:
    """Record one use of one image in the file at ``path`` and return the record written.

    The change happens under an exclusive lock on a file beside ``path``, so
    two launches do not lose each other's entry. The first call in a home
    adopts the images that ``present`` returns; later calls do not call
    ``present``.

    A file that cannot be understood is kept beside ``path`` with the suffix
    ``.unreadable``, and a new record starts as already adopted. The images
    of the old record are then unrecorded, which protects them: nothing is
    adopted a second time. ``report`` gets one line about it.
    """
    with _locked(path):
        try:
            record = _load(path)
        except CliError as exc:
            aside = path.with_name(path.name + ".unreadable")
            path.replace(aside)
            report(f"Warning: the image usage record was unreadable ({exc}). It is kept as {aside}; a new record starts.")
            record = _STARTED_AGAIN
        if not record.adopted:
            record = adopted(record, present(), now)
        record = used(record, image_id, name, component, checkout, now)
        atomic_write(path, render_toml(usage_document(record)))
    return record


def last_use_dates(record: UsageRecord) -> dict[str, str]:
    """Return the UTC date of last use of each recorded image, by the 12-character ID that ``images list`` prints."""
    return {
        item.image_id.removeprefix("sha256:")[:12]: datetime.fromtimestamp(item.last_used, timezone.utc).date().isoformat()
        for item in record.images
    }
