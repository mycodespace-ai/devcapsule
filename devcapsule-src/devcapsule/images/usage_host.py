"""Bind the command's host inputs and record a successfully prepared capsule image."""

from __future__ import annotations

from contextlib import suppress
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
import time
from typing import Callable, Iterable, Mapping

from python_on_whales import docker

from devcapsule.configuration.storage import ResolvedProject
from devcapsule.environment_realization import InspectedImage
from devcapsule.images.metadata import CANONICAL_NAME_LABEL, IMAGE_KIND_LABEL, MANAGED_LABEL, MATERIALIZED_KIND
from devcapsule.images.usage import PresentImage, record_image_use
from devcapsule.materialization import ImageDetails
from devcapsule.platforms import XdgHomes

__all__ = ["InventoryImage", "UsageInputs", "note_image_use", "present_capsule_images", "usage_inputs", "usage_path"]


@dataclass(frozen=True)
class InventoryImage:
    """The fields read from Docker for adoption."""

    image_id: str
    labels: Mapping[str, str]
    tags: tuple[str, ...]
    created: datetime | str | None


@dataclass(frozen=True)
class UsageInputs:
    """Deferred inputs. Only the first use needs the inventory."""

    homes: Callable[[], XdgHomes]
    clock: Callable[[], float]
    inventory: Callable[[], Iterable[InventoryImage]]


def usage_inputs() -> UsageInputs:
    """Bind the host readers at command entry. Docker inspects each ID lazily."""
    def inventory() -> Iterable[InventoryImage]:
        for image in docker.image.list(all=True):
            yield InventoryImage(image.id, image.config.labels or {}, tuple(image.repo_tags or ()), image.created)

    return UsageInputs(XdgHomes.from_environment, time.time, inventory)


def usage_path(homes: XdgHomes) -> Path:
    """Return the path of the usage record in the state directory of ``homes``."""
    return homes.state / "images" / "usage.toml"


def _created(value: datetime | str | None) -> int:
    """Interpret naive Docker times as UTC. Unknown and pre-epoch dates sort first."""
    if value is None:
        return 0
    try:
        instant = datetime.fromisoformat(value) if isinstance(value, str) else value
        if instant.tzinfo is None:
            instant = instant.replace(tzinfo=UTC)
        return max(0, int(instant.timestamp()))
    except (ValueError, OverflowError, OSError):
        return 0


def _capsule(labels: Mapping[str, str]) -> bool:
    return labels.get(MANAGED_LABEL) == "true" and labels.get(IMAGE_KIND_LABEL) == MATERIALIZED_KIND


def present_capsule_images(images: Iterable[InventoryImage]) -> tuple[PresentImage, ...]:
    """Select managed materializations, including those whose tag has moved."""
    return tuple(
        PresentImage(
            image.image_id,
            image.labels.get(CANONICAL_NAME_LABEL) or min(image.tags, default="<untagged>"),
            image.labels.get("devcapsule.component.id", "-"),
            _created(image.created),
            image.labels.get("devcapsule.pex.sha256", ""),
        )
        for image in images if _capsule(image.labels)
    )


def note_image_use(inputs: UsageInputs, image: ImageDetails, selected: ResolvedProject,
                   report: Callable[[str], None] | None) -> None:
    """Record a verified canonical preparation. Bookkeeping and diagnostics cannot veto it."""
    def warn(line: str) -> None:
        if report is not None:
            with suppress(Exception):
                report(line)

    if not isinstance(image, InspectedImage):
        return
    try:
        if not _capsule(image.labels) or image.labels.get(CANONICAL_NAME_LABEL) != image.reference:
            return
        record_image_use(
            usage_path(inputs.homes()),
            image_id=image.identity, name=image.reference, component=image.labels["devcapsule.component.id"],
            checkout=str(selected.root), now=int(inputs.clock()),
            runtime_digest=image.labels.get("devcapsule.pex.sha256", ""),
            present=lambda: present_capsule_images(inputs.inventory()), report=warn,
        )
    except Exception as exc:
        # Docker can fail on any lazy field access, including while decoding
        # its reply. Keep the boundary around this optional effect only.
        warn(f"Warning: the use of {image.reference} was not recorded: {exc}")
