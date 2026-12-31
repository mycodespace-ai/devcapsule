"""Unit tests of ``devcapsule/images/usage.py``: the record of when a home last used each capsule image.

Every host input is a value: a file under ``tmp_path``, a time, and a
function that returns the images of a pretended Docker store.
"""

from __future__ import annotations

from pathlib import Path
import tomllib
from typing import Any

import pytest

from devcapsule.compat import CliError
from devcapsule.images.usage import (
    NEW_RECORD,
    ImageUse,
    PresentImage,
    UsageRecord,
    adopted,
    last_use_dates,
    parse_usage,
    read_usage,
    record_image_use,
    repaired,
    usage_document,
    used,
)

OLD = PresentImage("sha256:" + "a" * 64, "devcapsule-local-pycharm:aaaa", "pycharm", created=1_000)
NEWER = PresentImage("sha256:" + "b" * 64, "devcapsule-local-eclipse:bbbb", "eclipse", created=2_000)
NOW = 5_000


def entry(image: PresentImage, **changes: Any) -> ImageUse:
    fields: dict[str, Any] = {"first_recorded": NOW, "last_used": NOW, "checkouts": ("/work/shop",)}
    return ImageUse(image.image_id, image.name, image.component, **{**fields, **changes})


def no_images() -> tuple[PresentImage, ...]:
    return ()


def must_not_list() -> tuple[PresentImage, ...]:
    raise AssertionError("the Docker store was listed")


def record(path: Path, image: PresentImage = OLD, *, checkout: str = "/work/shop", now: int = NOW,
           present: Any = no_images, report: Any = None) -> UsageRecord:
    return record_image_use(path, image_id=image.image_id, name=image.name, component=image.component,
                            checkout=checkout, now=now, present=present,
                            report=report if report is not None else pytest.fail)


def test_adoption_records_each_present_image_with_its_creation_time() -> None:
    """The first adoption gives every image of the store an entry whose last use is the image's creation."""
    result = adopted(NEW_RECORD, (OLD, NEWER), NOW)

    assert result == UsageRecord(True, (
        ImageUse(OLD.image_id, OLD.name, "pycharm", first_recorded=NOW, last_used=1_000),
        ImageUse(NEWER.image_id, NEWER.name, "eclipse", first_recorded=NOW, last_used=2_000),
    ))


def test_adoption_happens_once() -> None:
    """An adopted record ignores images that appear later, so they stay unrecorded and protected."""
    first = adopted(NEW_RECORD, (OLD,), NOW)

    assert adopted(first, (OLD, NEWER), NOW + 1) == first


def test_adoption_keeps_an_entry_that_the_record_already_has() -> None:
    """An image with an entry keeps its recorded use when the adoption meets it."""
    known = UsageRecord(False, (entry(OLD),))

    assert adopted(known, (OLD,), NOW + 9).entry(OLD.image_id) == entry(OLD)


def test_adoption_never_records_a_use_in_the_future() -> None:
    """An image whose creation time is after now is recorded as used now."""
    result = adopted(NEW_RECORD, (PresentImage("sha256:c", "n", "c", created=NOW + 60),), NOW)

    assert result.images[0].last_used == NOW


def test_a_first_use_creates_the_entry() -> None:
    """The first use of an image records its name, component, both times and the checkout."""
    result = used(NEW_RECORD, OLD.image_id, OLD.name, "pycharm", "/work/shop", NOW)

    assert result == UsageRecord(False, (entry(OLD),))


def test_a_later_use_moves_the_time_and_adds_the_checkout() -> None:
    """A second checkout that uses the image is added, and the time of last use advances; the first record time stays."""
    first = UsageRecord(True, (entry(OLD),))

    result = used(first, OLD.image_id, OLD.name, "pycharm", "/work/batch", NOW + 10)

    assert result.entry(OLD.image_id) == entry(OLD, last_used=NOW + 10, checkouts=("/work/batch", "/work/shop"))


def test_a_use_with_an_earlier_clock_does_not_move_the_time_back() -> None:
    """A clock that was set back leaves the recorded time of last use as it is."""
    first = UsageRecord(True, (entry(OLD),))

    assert used(first, OLD.image_id, OLD.name, "pycharm", "/work/shop", NOW - 100).entry(OLD.image_id) == entry(OLD)


def test_a_use_leaves_other_entries_alone() -> None:
    """Recording one image changes no other entry."""
    first = UsageRecord(True, (entry(OLD), entry(NEWER)))

    assert used(first, OLD.image_id, OLD.name, "pycharm", "/work/shop", NOW + 5).entry(NEWER.image_id) == entry(NEWER)


def test_repair_drops_the_entries_of_images_that_are_gone() -> None:
    """Only the entries of images that the store still holds remain; the adoption mark stays."""
    first = UsageRecord(True, (entry(OLD), entry(NEWER)))

    assert repaired(first, [NEWER.image_id, "sha256:other"]) == UsageRecord(True, (entry(NEWER),))


def test_the_document_reads_back_to_the_same_record() -> None:
    """Rendering a record and parsing the document gives an equal record."""
    first = UsageRecord(True, (entry(OLD), entry(NEWER, checkouts=())))

    assert parse_usage(usage_document(first)) == first


@pytest.mark.parametrize("change", [
    {"version": 2},
    {"version": None},
    {"adopted": "yes"},
    {"images": []},
    {"extra": 1},
    {"images": {OLD.image_id: "text"}},
    {"images": {OLD.image_id: {"name": "n"}}},
    {"images": {"": {"name": "n", "component": "c", "first-recorded": 1, "last-used": 1, "checkouts": []}}},
    {"images": {"i": {"name": 1, "component": "c", "first-recorded": 1, "last-used": 1, "checkouts": []}}},
    {"images": {"i": {"name": "n", "component": 1, "first-recorded": 1, "last-used": 1, "checkouts": []}}},
    {"images": {"i": {"name": "n", "component": "c", "first-recorded": -1, "last-used": 1, "checkouts": []}}},
    {"images": {"i": {"name": "n", "component": "c", "first-recorded": 1, "last-used": True, "checkouts": []}}},
    {"images": {"i": {"name": "n", "component": "c", "first-recorded": 1, "last-used": 1, "checkouts": "/p"}}},
    {"images": {"i": {"name": "n", "component": "c", "first-recorded": 1, "last-used": 1, "checkouts": [1]}}},
    {"images": {"i": {"name": "n", "component": "c", "first-recorded": 1, "last-used": 1, "checkouts": [], "x": 1}}},
])
def test_a_document_that_is_not_a_usage_record_is_refused(change: dict[str, Any]) -> None:
    """Another format version, an unknown key and a field of the wrong type each raise ``CliError``."""
    document = {**usage_document(NEW_RECORD), **change}
    if document["version"] is None:
        del document["version"]

    with pytest.raises(CliError):
        parse_usage(document)


def test_the_first_use_in_a_home_adopts_the_present_images(tmp_path: Path) -> None:
    """With no file, the store's images are adopted and the used image is recorded as used now."""
    path = tmp_path / "images" / "usage.toml"

    result = record(path, NEWER, present=lambda: (OLD, NEWER))

    assert result == UsageRecord(True, (
        ImageUse(OLD.image_id, OLD.name, "pycharm", first_recorded=NOW, last_used=1_000),
        ImageUse(NEWER.image_id, NEWER.name, "eclipse", NOW, NOW, ("/work/shop",)),
    ))


def test_the_written_file_holds_the_returned_record(tmp_path: Path) -> None:
    """The file is TOML that parses to the record that the call returned."""
    path = tmp_path / "usage.toml"

    result = record(path, present=lambda: (NEWER,))

    assert parse_usage(tomllib.loads(path.read_text(encoding="utf-8"))) == result


def test_the_written_file_is_private(tmp_path: Path) -> None:
    """The record names the user's checkouts, so only the user can read it."""
    path = tmp_path / "usage.toml"

    record(path)

    assert path.stat().st_mode & 0o777 == 0o600


def test_a_later_use_does_not_list_the_store(tmp_path: Path) -> None:
    """Once a record is adopted, a use adds its entry without a question to Docker."""
    path = tmp_path / "usage.toml"
    record(path, OLD)

    result = record(path, NEWER, now=NOW + 7, present=must_not_list)

    assert [item.image_id for item in result.images] == [OLD.image_id, NEWER.image_id]


def test_an_unreadable_file_is_set_aside_and_a_new_record_starts(tmp_path: Path) -> None:
    """A file that is not a usage record is kept with ``.unreadable``; the new record is adopted and holds only this use."""
    path = tmp_path / "usage.toml"
    path.write_text("adopted = maybe\n", encoding="utf-8")
    lines: list[str] = []

    result = record(path, present=must_not_list, report=lines.append)

    assert result == UsageRecord(True, (entry(OLD),))
    assert (tmp_path / "usage.toml.unreadable").read_text(encoding="utf-8") == "adopted = maybe\n"
    assert len(lines) == 1 and "usage.toml.unreadable" in lines[0]


def test_a_record_of_another_format_is_set_aside(tmp_path: Path) -> None:
    """A TOML file of a later format version is not rewritten in place."""
    path = tmp_path / "usage.toml"
    path.write_text("version = 2\nadopted = true\n", encoding="utf-8")

    record(path, present=must_not_list, report=lambda line: None)

    assert (tmp_path / "usage.toml.unreadable").read_text(encoding="utf-8") == "version = 2\nadopted = true\n"


def test_a_failure_to_list_the_store_writes_nothing(tmp_path: Path) -> None:
    """When the adoption cannot list the images, the error leaves and no file marks the home as adopted."""
    path = tmp_path / "usage.toml"

    def broken() -> tuple[PresentImage, ...]:
        raise CliError("cannot list local Docker images")

    with pytest.raises(CliError):
        record(path, present=broken)

    assert not path.exists()


def test_reading_a_home_without_a_record_gives_the_new_record(tmp_path: Path) -> None:
    """A report on a home that never recorded a use sees no entries and no adoption."""
    assert read_usage(tmp_path / "usage.toml", pytest.fail) == NEW_RECORD


def test_reading_returns_what_a_use_wrote(tmp_path: Path) -> None:
    """A report reads the record that the last use wrote."""
    path = tmp_path / "usage.toml"
    written = record(path)

    assert read_usage(path, pytest.fail) == written


def test_reading_an_unreadable_file_warns_and_changes_nothing(tmp_path: Path) -> None:
    """A report on a damaged file gets no entries and one warning; the file stays for the next launch to set aside."""
    path = tmp_path / "usage.toml"
    path.write_bytes(b"\xff\xfe not text")
    lines: list[str] = []

    result = read_usage(path, lines.append)

    assert result.images == () and len(lines) == 1 and path.read_bytes() == b"\xff\xfe not text"


def test_reading_a_directory_in_place_of_the_file_warns(tmp_path: Path) -> None:
    """A path that cannot be opened as a file is reported like a damaged record."""
    lines: list[str] = []

    result = read_usage(tmp_path, lines.append)

    assert result.images == () and len(lines) == 1


def test_last_use_dates_are_utc_dates_by_short_id() -> None:
    """Each recorded image maps from the 12-character ID of ``images list`` to the UTC date of its last use."""
    known = UsageRecord(True, (entry(OLD, last_used=1_798_675_200), entry(NEWER, last_used=86_399)))

    assert last_use_dates(known) == {"a" * 12: "2026-12-31", "b" * 12: "1970-01-01"}
