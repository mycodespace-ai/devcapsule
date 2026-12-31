"""Tests of devcapsule.images.usage_host with supplied home, time and inventory."""

from datetime import UTC, datetime
from pathlib import Path
import tomllib
from typing import Iterable

import pytest
from python_on_whales.exceptions import DockerException

from devcapsule.configuration.storage import ResolvedProject
from devcapsule.environment_realization import InspectedImage
from devcapsule.images.usage import PresentImage
from devcapsule.images.usage_host import InventoryImage, UsageInputs, note_image_use, present_capsule_images
from devcapsule.materialization import ImageDetails
from devcapsule.platforms import XdgHomes

NAME = "devcapsule-local-editor:formation"
LABELS = {
    "devcapsule.image.managed": "true",
    "devcapsule.image.kind": "materialized",
    "devcapsule.image.canonical-name": NAME,
    "devcapsule.component.id": "editor",
    "devcapsule.pex.sha256": "runtime",
}
IMAGE = InspectedImage(NAME, "prepared", LABELS, "linux", "amd64")


def project(root: Path) -> ResolvedProject:
    return ResolvedProject(root, {}, root / "lock", {}, root / "checkout", {}, root / "resolution", {})


def home(root: Path) -> XdgHomes:
    return XdgHomes(root / "config", root / "data", root / "state", root / "cache")


@pytest.mark.parametrize(("created", "seconds"), [
    ("1970-01-01T01:00:42.123456789+01:00", 42),
    (datetime(1970, 1, 1, 0, 1), 60),
    (datetime(1, 1, 1, tzinfo=UTC), 0),
    ("unknown", 0),
    (None, 0),
])
def test_untagged_image_keeps_its_label_and_creation_time(created: datetime | str | None, seconds: int) -> None:
    """An untagged capsule keeps its canonical name, runtime and UTC seconds, with zero for unknown dates."""
    item = InventoryImage("old", LABELS, (), created)

    assert present_capsule_images([item]) == (PresentImage("old", NAME, "editor", seconds, "runtime"),)


def test_inventory_excludes_bases_and_unmanaged_images() -> None:
    """Neither an inherited managed base nor an unmanaged image is a capsule."""
    images = (
        InventoryImage("base", {**LABELS, "devcapsule.image.kind": "base"}, (), None),
        InventoryImage("other", {**LABELS, "devcapsule.image.managed": "false"}, (NAME,), None),
    )

    assert present_capsule_images(images) == ()


def test_missing_canonical_label_uses_a_stable_display_name() -> None:
    """Without a canonical label the first sorted tag or the untagged marker identifies the image."""
    labels = {"devcapsule.image.managed": "true", "devcapsule.image.kind": "materialized"}
    images = (InventoryImage("one", labels, ("z", "a"), None), InventoryImage("two", labels, (), None))

    assert present_capsule_images(images) == (PresentImage("one", "a", "-", 0), PresentImage("two", "<untagged>", "-", 0))


def test_note_records_the_prepared_image_and_inventory_in_state(tmp_path: Path) -> None:
    """The supplied home gets the prepared ID, runtime, checkout and clock, plus existing capsules."""
    old = InventoryImage("old", LABELS, (), "1970-01-01T00:00:05Z")
    inputs = UsageInputs(lambda: home(tmp_path), lambda: 10.5, lambda: [old])

    note_image_use(inputs, IMAGE, project(tmp_path), pytest.fail)

    saved = tomllib.loads((tmp_path / "state/images/usage.toml").read_text(encoding="utf-8"))
    assert saved["adopted"] is True
    assert saved["images"]["prepared"] == {
        "name": NAME, "component": "editor", "checkouts": [str(tmp_path)], "runtime-digest": "runtime",
        "first-recorded": 10, "last-used": 10,
    }
    assert saved["images"]["old"]["last-used"] == 5


@pytest.mark.parametrize("changes", [{"devcapsule.image.managed": "false"}, {"devcapsule.image.canonical-name": "other"}])
def test_only_canonical_capsules_trigger_recording(tmp_path: Path, changes: dict[str, str]) -> None:
    """An unmanaged image or a name conflict cannot start adoption."""
    image = InspectedImage(NAME, "other", {**LABELS, **changes}, "linux", "amd64")
    inputs = UsageInputs(lambda: home(tmp_path), lambda: 10, tuple)

    note_image_use(inputs, image, project(tmp_path), pytest.fail)

    assert not (tmp_path / "state").exists()


def test_lazy_docker_failure_warns_and_permits_retry(tmp_path: Path) -> None:
    """Failure inspecting the second image leaves no partial adoption and does not escape."""
    def inventory() -> Iterable[InventoryImage]:
        yield InventoryImage("old", LABELS, (), None)
        raise DockerException(["docker", "image", "inspect"], 1)

    inputs = UsageInputs(lambda: home(tmp_path), lambda: 10, inventory)
    lines: list[str] = []

    note_image_use(inputs, IMAGE, project(tmp_path), lines.append)

    assert len(lines) == 1 and "inspect" in lines[0]
    assert not (tmp_path / "state/images/usage.toml").exists()
    assert not (tmp_path / "state/images/usage.toml.adoption").exists()


def test_resolution_error_warns_without_escaping(tmp_path: Path) -> None:
    """An unresolvable home cannot abort a launch."""
    def unresolved() -> XdgHomes:
        raise RuntimeError("unresolvable")

    inputs = UsageInputs(unresolved, lambda: 10, tuple)
    lines: list[str] = []

    note_image_use(inputs, IMAGE, project(tmp_path), lines.append)

    assert len(lines) == 1 and "unresolvable" in lines[0]


@pytest.mark.parametrize("clock", [-1.0, float("inf")])
def test_invalid_clock_does_not_write_an_unreadable_file(tmp_path: Path, clock: float) -> None:
    """A time outside the printable range causes a warning and no write."""
    inputs = UsageInputs(lambda: home(tmp_path), lambda: clock, tuple)
    lines: list[str] = []

    note_image_use(inputs, IMAGE, project(tmp_path), lines.append)

    assert len(lines) == 1 and not (tmp_path / "state/images/usage.toml").exists()


def test_lock_and_diagnostic_failure_cannot_stop_a_launch(tmp_path: Path) -> None:
    """Even a blocked lock and a failing warning sink together cannot veto the preparation."""
    path = tmp_path / "state/images/usage.toml.lock"
    path.mkdir(parents=True)
    inputs = UsageInputs(lambda: home(tmp_path), lambda: 10, tuple)
    lines: list[str] = []

    def report(line: str) -> None:
        lines.append(line)
        raise BrokenPipeError

    note_image_use(inputs, IMAGE, project(tmp_path), report)

    assert len(lines) == 1 and "usage.toml.lock" in lines[0]
    assert not (path.parent / "usage.toml").exists()


def test_no_reporter_still_allows_explicit_use_after_interruption(tmp_path: Path) -> None:
    """A silent caller records its own use when adoption is unavailable."""
    directory = tmp_path / "state/images"
    directory.mkdir(parents=True)
    (directory / "usage.toml.adoption").touch()
    inputs = UsageInputs(lambda: home(tmp_path), lambda: 10, tuple)

    note_image_use(inputs, IMAGE, project(tmp_path), None)

    saved = tomllib.loads((directory / "usage.toml").read_text(encoding="utf-8"))
    assert set(saved["images"]) == {"prepared"} and saved["adopted"] is False


def test_formation_labels_cannot_trigger_a_host_inventory(tmp_path: Path) -> None:
    """A description without a daemon inspection cannot start adoption, even with complete labels."""
    image = ImageDetails(NAME, "synthetic", LABELS, "linux", "amd64")
    inputs = UsageInputs(lambda: home(tmp_path), lambda: 10, tuple)

    note_image_use(inputs, image, project(tmp_path), pytest.fail)

    assert not (tmp_path / "state").exists()
