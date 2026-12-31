"""The host inputs of the image usage record: the home, the clock and the Docker store.

Public surface:

- :func:`usage_path`: where a home keeps the record.
- :func:`present_capsule_images`: the capsule images that the daemon holds.
- :func:`note_image_use`: what a launch or a build calls once it knows its image.

Every decision is in :mod:`devcapsule.images.usage`. A failure here never
stops a launch: the record is bookkeeping for the storage budget.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import time
from typing import Callable

from python_on_whales import docker
from python_on_whales.exceptions import DockerException

from devcapsule.compat import CliError
from devcapsule.images.metadata import CANONICAL_NAME_LABEL, IMAGE_KIND_LABEL, MANAGED_LABEL, MATERIALIZED_KIND
from devcapsule.images.usage import PresentImage, record_image_use
from devcapsule.materialization import ImageDetails
from devcapsule.platforms import XdgHomes

__all__ = ["note_image_use", "present_capsule_images", "usage_path"]


def usage_path(homes: XdgHomes) -> Path:
    """Return the path of the usage record in the state directory of ``homes``."""
    return homes.state / "images" / "usage.toml"


def present_capsule_images() -> tuple[PresentImage, ...]:
    """List the managed, materialized images of the local Docker store; raise :class:`CliError` when Docker fails."""
    try:
        images = docker.image.list(all=True)
    except DockerException as exc:
        raise CliError(f"cannot list local Docker images: {exc}") from exc
    present = []
    for image in images:
        labels = dict(image.config.labels or {})
        if labels.get(MANAGED_LABEL) != "true" or labels.get(IMAGE_KIND_LABEL) != MATERIALIZED_KIND:
            continue
        created = image.created
        present.append(PresentImage(
            image_id=str(image.id),
            name=labels.get(CANONICAL_NAME_LABEL) or next(iter(sorted(image.repo_tags or ())), "<untagged>"),
            component=labels.get("devcapsule.component.id", "-"),
            created=int(created.timestamp()) if isinstance(created, datetime) else 0,
        ))
    return tuple(present)


def note_image_use(image: ImageDetails, component: str, checkout: Path, report: Callable[[str], None]) -> None:
    """Record in this home that ``checkout`` uses ``image`` now; report a failure and continue."""
    try:
        record_image_use(
            usage_path(XdgHomes.from_environment()),
            image_id=image.identity, name=image.reference, component=component,
            checkout=str(checkout.resolve()), now=int(time.time()),
            present=present_capsule_images, report=report,
        )
    except (CliError, OSError) as exc:
        report(f"Warning: the use of {image.reference} was not recorded: {exc}")
