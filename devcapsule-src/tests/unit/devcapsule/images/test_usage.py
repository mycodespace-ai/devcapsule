"""Unit tests of ``devcapsule/images/usage.py``: the record of when a home last used each capsule image.

Every host input is a value: a file under ``tmp_path``, a time, and a
function that returns the images of a pretended Docker store.
"""

from __future__ import annotations

import fcntl
from pathlib import Path
import tomllib
from typing import Any, Callable, Iterable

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
SAVED = f'''version = 1
adopted = true
[images."{OLD.image_id}"]
name = "{OLD.name}"
component = "{OLD.component}"
first-recorded = {NOW}
last-used = {NOW}
checkouts = ["/work/shop"]
'''


def entry(image: PresentImage, **changes: Any) -> ImageUse:
    fields: dict[str, Any] = {"first_recorded": NOW, "last_used": NOW, "checkouts": ("/work/shop",)}
    return ImageUse(image.image_id, image.name, image.component, **{**fields, **changes})


def no_images() -> tuple[PresentImage, ...]:
    return ()


def must_not_list() -> tuple[PresentImage, ...]:
    raise AssertionError("the Docker store was listed")


def record(path: Path, image: PresentImage = OLD, *, checkout: str = "/work/shop", now: int = NOW,
           present: Callable[[], Iterable[PresentImage]] = no_images,
           report: Callable[[str], None] = pytest.fail) -> UsageRecord:
    return record_image_use(path, image_id=image.image_id, name=image.name, component=image.component,
                            checkout=checkout, now=now, present=present,
                            report=report)


def test_adoption_records_each_present_image_with_its_creation_time() -> None:
    """The first adoption gives every image of the store an entry whose last use is the image's creation."""
    result = adopted(NEW_RECORD, (OLD, PresentImage("b" * 64, NEWER.name, "eclipse", 2_000, "other")), NOW)

    assert result == UsageRecord(True, (
        ImageUse(OLD.image_id, OLD.name, "pycharm", first_recorded=NOW, last_used=1_000),
        ImageUse(NEWER.image_id, NEWER.name, "eclipse", first_recorded=NOW, last_used=2_000, runtime_digest="other"),
    ))


def test_adoption_happens_once() -> None:
    """An adopted record ignores images that appear later, so they stay unrecorded and protected."""
    first = UsageRecord(True, (entry(OLD),))

    assert adopted(first, (OLD, NEWER), NOW + 1) == first


def test_adoption_keeps_an_entry_that_the_record_already_has() -> None:
    """An image with an entry keeps its recorded use when the adoption meets it."""
    known = UsageRecord(False, (entry(OLD),))

    assert adopted(known, (OLD,), NOW + 9) == UsageRecord(True, known.images)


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

    assert result.images == (entry(OLD, last_used=NOW + 10, checkouts=("/work/batch", "/work/shop")),)


def test_a_use_with_an_earlier_clock_does_not_move_the_time_back() -> None:
    """A clock that was set back leaves the recorded time of last use as it is."""
    first = UsageRecord(True, (entry(OLD),))

    assert used(first, OLD.image_id, OLD.name, "pycharm", "/work/shop", NOW - 100) == first


def test_a_use_leaves_other_entries_alone() -> None:
    """Recording one image changes no other entry."""
    first = UsageRecord(True, (entry(OLD), entry(NEWER)))

    result = used(first, OLD.image_id, OLD.name, "pycharm", "/work/shop", NOW + 5)

    assert entry(NEWER) in result.images


def test_repair_drops_the_entries_of_images_that_are_gone() -> None:
    """Only the entries of images that the store still holds remain; the adoption mark stays."""
    first = UsageRecord(True, (entry(OLD), entry(NEWER)))

    assert repaired(first, ["b" * 64, "sha256:other"]) == UsageRecord(True, (entry(NEWER),))


def document() -> dict[str, Any]:
    return {"version": 1, "adopted": True, "images": {OLD.image_id: {
        "name": OLD.name, "component": OLD.component, "first-recorded": NOW,
        "last-used": NOW, "checkouts": ["/work/shop"], "runtime-digest": "runtime",
    }}}


def test_the_document_includes_the_runtime() -> None:
    """The document carries the image identity, runtime, checkout and both times."""
    first = UsageRecord(True, (entry(OLD, runtime_digest="runtime"),))

    assert usage_document(first) == document()


def test_parse_keeps_runtime_and_normalizes_bare_ids() -> None:
    """A full digest without its algorithm identifies the same image on disk."""
    source = document()
    source["images"]["a" * 64] = source["images"].pop(OLD.image_id)

    assert parse_usage(source) == UsageRecord(True, (entry(OLD, runtime_digest="runtime"),))


def test_parse_rejects_duplicate_ids() -> None:
    """Two spellings of one ID must never silently discard one history."""
    source = document()
    source["images"]["a" * 64] = source["images"][OLD.image_id]

    with pytest.raises(CliError, match="duplicate"):
        parse_usage(source)


@pytest.mark.parametrize("change", [
    {"version": 2},
    {"version": True},
    {"version": 1.0},
    {"version": None},
    {"adopted": "yes"},
    {"images": []},
    {"images": {"i": {**document()["images"][OLD.image_id], "last-used": 253_402_300_800}}},
    {"images": {"i": {**document()["images"][OLD.image_id], "runtime-digest": 1}}},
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
    document = {"version": 1, "adopted": False, "images": {}, **change}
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


def test_the_written_file_escapes_control_characters(tmp_path: Path) -> None:
    """TOML preserves checkout paths with control characters, including DEL."""
    path = tmp_path / "usage.toml"
    checkout = "/work/\x7f"

    record(path, checkout=checkout)

    assert tomllib.loads(path.read_text(encoding="utf-8"))["images"][OLD.image_id]["checkouts"] == [checkout]


def test_the_written_file_is_private(tmp_path: Path) -> None:
    """The record names the user's checkouts, so only the user can read it."""
    path = tmp_path / "usage.toml"

    record(path)

    assert path.stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize("reserved", [False, True])
def test_a_later_use_does_not_list_the_store(tmp_path: Path, reserved: bool) -> None:
    """Once a record is adopted, a use adds its entry without a question to Docker."""
    path = tmp_path / "usage.toml"
    path.write_text(SAVED, encoding="utf-8")

    reservation = tmp_path / "usage.toml.adoption"
    if reserved:
        reservation.touch()

    result = record(path, NEWER, now=NOW + 7, present=must_not_list)

    assert reservation.is_file()

    assert result.images == (entry(OLD), entry(NEWER, first_recorded=NOW + 7, last_used=NOW + 7))


def test_an_unreadable_file_is_set_aside_and_a_new_record_starts(tmp_path: Path) -> None:
    """A damaged file is backed up. Only the explicit use is known and adoption remains unconfirmed."""
    path = tmp_path / "usage.toml"
    path.write_text("adopted = maybe\n", encoding="utf-8")
    lines: list[str] = []

    result = record(path, present=must_not_list, report=lines.append)

    assert result == UsageRecord(False, (entry(OLD),))
    assert (tmp_path / "usage.toml.unreadable").read_text(encoding="utf-8") == "adopted = maybe\n"
    assert len(lines) == 1 and "usage.toml.unreadable" in lines[0]


@pytest.mark.parametrize("text", ["version = 2\nadopted = true", "version = 1\nadopted = true\nextra = 1"])
def test_unfamiliar_schemas_stay_in_place(tmp_path: Path, text: str) -> None:
    """A launcher that does not understand a record cannot move or replace it."""
    path = tmp_path / "usage.toml"
    path.write_text(text, encoding="utf-8")

    with pytest.raises(CliError):
        record(path, present=must_not_list)

    assert path.read_text(encoding="utf-8") == text


def test_a_failure_to_list_the_store_writes_nothing(tmp_path: Path) -> None:
    """When the adoption cannot list the images, the error leaves and no file marks the home as adopted."""
    path = tmp_path / "usage.toml"

    def broken() -> tuple[PresentImage, ...]:
        raise CliError("cannot list local Docker images")

    with pytest.raises(CliError):
        record(path, present=broken)

    assert not path.exists() and not (tmp_path / "usage.toml.adoption").exists()


def test_reading_a_home_without_a_record_gives_the_new_record(tmp_path: Path) -> None:
    """A report on a home that never recorded a use sees no entries and no adoption."""
    assert read_usage(tmp_path / "usage.toml", pytest.fail) == NEW_RECORD


def test_reading_accepts_a_record_without_runtime(tmp_path: Path) -> None:
    """An older entry without a runtime digest remains readable."""
    path = tmp_path / "usage.toml"
    path.write_text(SAVED, encoding="utf-8")

    assert read_usage(path, pytest.fail) == UsageRecord(True, (entry(OLD),))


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


def test_last_use_dates_keep_colliding_prefixes_separate() -> None:
    """Full IDs select UTC dates even when the displayed prefixes match."""
    other = PresentImage("a" * 63 + "b", "other", "other", 0)
    known = UsageRecord(True, (entry(OLD, last_used=86_400), entry(other, last_used=86_399)))

    assert last_use_dates(known) == {"a" * 64: "1970-01-02", other.image_id: "1970-01-01"}


def test_moved_name_starts_a_new_history() -> None:
    """Reusing a tag on another ID does not transfer checkouts or dates."""
    known = UsageRecord(True, (entry(OLD),))

    result = used(known, NEWER.image_id, OLD.name, OLD.component, "/new", NOW + 1, runtime_digest="new")

    assert result.images == (entry(OLD), ImageUse(NEWER.image_id, OLD.name, OLD.component,
                                                NOW + 1, NOW + 1, ("/new",), "new"))


def test_bare_id_updates_existing_history() -> None:
    """A missing algorithm prefix preserves first use, earlier checkouts and the runtime."""
    known = UsageRecord(True, (entry(OLD, runtime_digest="known"),))

    result = used(known, "a" * 64, OLD.name, OLD.component, "/new", NOW + 1)

    assert result.images == (entry(OLD, runtime_digest="known", last_used=NOW + 1, checkouts=("/new", "/work/shop")),)


def test_entry_accepts_a_bare_id() -> None:
    """A lookup accepts Docker's full digest with no algorithm prefix."""
    known = UsageRecord(True, (entry(OLD),))

    assert known.entry("a" * 64) == entry(OLD)


def test_a_second_damaged_record_keeps_both_backups(tmp_path: Path) -> None:
    """Recovery never overwrites an earlier backup."""
    path = tmp_path / "usage.toml"
    path.write_bytes(b"\xff")
    previous = tmp_path / "usage.toml.unreadable"
    previous.write_bytes(b"older")
    lines: list[str] = []

    record(path, report=lines.append, present=must_not_list)

    assert previous.read_bytes() == b"older"
    assert (tmp_path / "usage.toml.unreadable.1").read_bytes() == b"\xff"
    assert "usage.toml.unreadable.1" in lines[0]


def test_interrupted_recovery_leaves_the_original_in_place(tmp_path: Path) -> None:
    """Before the replacement commits, the live path still identifies the damaged record."""
    path = tmp_path / "usage.toml"
    path.write_bytes(b"\xff")

    def interrupt(line: str) -> None:
        raise RuntimeError("interrupted")

    with pytest.raises(RuntimeError, match="interrupted"):
        record(path, report=interrupt)

    assert path.read_bytes() == b"\xff"


def test_inventory_holds_the_writer_lock(tmp_path: Path) -> None:
    """A competing writer cannot take the lock while adoption lists images."""
    path = tmp_path / "usage.toml"

    def inventory() -> tuple[PresentImage, ...]:
        with (tmp_path / "usage.toml.lock").open("r+b") as competitor:
            with pytest.raises(BlockingIOError):
                fcntl.flock(competitor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return (NEWER,)

    record(path, present=inventory)

    assert NEWER.image_id in tomllib.loads(path.read_text(encoding="utf-8"))["images"]


def test_failed_write_preserves_the_adoption_reservation(tmp_path: Path) -> None:
    """If encoding fails after the listing, no later launch can adopt a new inventory."""
    path = tmp_path / "usage.toml"

    with pytest.raises(UnicodeEncodeError):
        record(path, present=lambda: (NEWER,), checkout="/bad/\udcff")

    assert (tmp_path / "usage.toml.adoption").is_file() and not path.exists()


def test_interrupted_adoption_records_only_the_explicit_use(tmp_path: Path) -> None:
    """A reservation with no snapshot blocks a later inventory without claiming success."""
    path = tmp_path / "usage.toml"
    (tmp_path / "usage.toml.adoption").touch()
    lines: list[str] = []

    result = record(path, present=must_not_list, report=lines.append)

    assert result == UsageRecord(False, (entry(OLD),))
    assert len(lines) == 1 and "adoption" in lines[0]


@pytest.mark.parametrize("name", ["usage.toml", "usage.toml.lock"])
def test_a_dangling_link_cannot_create_a_new_record(tmp_path: Path, name: str) -> None:
    """Neither a broken record link nor a lock link authorizes adoption."""
    link = tmp_path / name
    link.symlink_to(tmp_path / "missing")

    with pytest.raises((CliError, OSError)):
        record(tmp_path / "usage.toml", present=must_not_list)

    assert link.is_symlink() and not (tmp_path / "missing").exists()


@pytest.mark.parametrize("text", ["x=" + "[" * 2000 + "]" * 2000, "x=" + "9" * 5000,
                                  SAVED.replace("last-used = 5000", "last-used = 99999999999999999999")],
                         ids=["nesting", "integer", "date"])
def test_unprintable_record_warns(tmp_path: Path, text: str) -> None:
    """Parser limits and out-of-range dates leave a report without dates and issue one warning."""
    path = tmp_path / "usage.toml"
    path.write_text(text, encoding="utf-8")
    lines: list[str] = []

    result = read_usage(path, lines.append)

    assert not result.images and len(lines) == 1
    assert path.read_text(encoding="utf-8") == text


def test_non_directory_parent_warns(tmp_path: Path) -> None:
    """A file blocking the state directory must not prevent a report."""
    parent = tmp_path / "images"
    parent.touch()
    lines: list[str] = []

    result = read_usage(parent / "usage.toml", lines.append)

    assert not result.images and len(lines) == 1


def test_a_backup_alone_prevents_adoption(tmp_path: Path) -> None:
    """A crash after an older launcher moved the file must not admit another home's images."""
    (tmp_path / "usage.toml.unreadable").write_bytes(b"damaged")
    lines: list[str] = []

    result = record(tmp_path / "usage.toml", report=lines.append, present=must_not_list)

    assert result == UsageRecord(False, (entry(OLD),))
    assert len(lines) == 1 and "backup" in lines[0]


def test_empty_id_cannot_start_adoption(tmp_path: Path) -> None:
    """An empty image identity cannot yield a valid record or consume first use."""
    path = tmp_path / "usage.toml"

    with pytest.raises(CliError, match="empty image ID"):
        record(path, PresentImage("", "name", "component", 1), present=must_not_list)

    assert not path.exists()
