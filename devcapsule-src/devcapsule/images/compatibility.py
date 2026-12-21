"""Launcher requirements for an inspected base, independent of Docker and the CLI.

``LauncherRequirements`` describes the minimum interface for one formation.
``check_base`` returns the established contract or raises ``IncompatibleBase``.
``absent_optional_services`` names the optional enhancements that contract lacks.
The caller separately checks platform, image kind, schema and identity.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Collection, Iterable, Mapping, Sequence

from .contract import (
    EMBEDDED_RUNTIME, FAMILY_LABEL, LAUNCHER_SUPPLIED_RUNTIME, RECIPE_VERSION_LABEL,
    RUNTIME_LABEL, SERVICES_LABEL, BaseContract, BaseImage,
)

__all__ = [
    "INSTALLER_SERVICES", "MINIMUM_RECIPES", "IncompatibleBase", "LauncherRequirements",
    "absent_optional_services", "check_base",
]

# Both recipes existed at the oldest retained pin, with the same boot interface.
MINIMUM_RECIPES = {"ubuntu-24.04": 5, "nvidia-cuda-devel": 5}
# Before the services label, these tools shipped in the Ubuntu recipe.
# Freeze the historical set here. New build defaults must never expand it.
_LEGACY_SERVICES = frozenset({"python", "docker-cli", "node", "java", "maven", "postgresql-client"})
INSTALLER_SERVICES = {"npm-package": "node", "python-wheel": "python"}


@dataclass(frozen=True)
class LauncherRequirements:
    """Services supplied directly by the base and tools needed to install components."""

    services: frozenset[str] = frozenset()

    @classmethod
    def for_formation(
        cls, providers: Mapping[str, Sequence[str]], artifact_formats: frozenset[str],
    ) -> LauncherRequirements:
        """Use the resolved mandatory and locally selected closure, after optional omissions."""
        direct = {name for name, components in providers.items() if not components}
        installers = {INSTALLER_SERVICES[kind] for kind in artifact_formats if kind in INSTALLER_SERVICES}
        return cls(frozenset(direct | installers))


class IncompatibleBase(ValueError):
    """The selected base cannot establish a mandatory launch requirement."""

    def __init__(self, reason: str, missing: frozenset[str] = frozenset()) -> None:
        super().__init__(reason)
        self.missing = missing


def check_base(labels: Mapping[str, str], needs: LauncherRequirements, *,
               expected_contract: str | None = None) -> BaseContract:
    """Check the selected image itself, without trusting a tag, a builder or a previous formation."""
    family = labels.get(FAMILY_LABEL) or "?"
    version = labels.get(RECIPE_VERSION_LABEL) or "?"
    found = f"{family}@{version}"
    minimum = MINIMUM_RECIPES.get(family)
    if minimum is None:
        supported = " or ".join(f"{name}@{number}+" for name, number in MINIMUM_RECIPES.items())
        raise IncompatibleBase(f"requires {supported}, found {found}")
    required = f"{family}@{minimum}+"
    try:
        contract = BaseImage.from_labels(found, labels).contract
    except ValueError as exc:
        raise IncompatibleBase(f"requires {required}, found invalid recipe {found}") from exc
    if expected_contract is not None and contract.identity != expected_contract:
        raise IncompatibleBase(f"lock declares {expected_contract}, found {contract.identity}")
    if contract.recipe < minimum:
        raise IncompatibleBase(f"requires {required}, found {found}")

    # Recipe 5 embedded its executable. Materialization replaces it and the
    # boot command. Recipe 6 expected our executable before it named that ABI.
    expected = EMBEDDED_RUNTIME if contract.recipe == 5 else LAUNCHER_SUPPLIED_RUNTIME
    runtime = labels.get(RUNTIME_LABEL, expected if contract.recipe <= 6 else "")
    if runtime != expected:
        raise IncompatibleBase(f"{found} requires runtime {expected}, found {runtime or 'no runtime label'}")

    services = contract.services
    if SERVICES_LABEL not in labels and contract.recipe < 10:
        services = _LEGACY_SERVICES
    elif not services:
        raise IncompatibleBase(f"{found} requires a services declaration, found none")
    missing = needs.services - services
    if missing:
        raise IncompatibleBase(
            f"{found} lacks required services {', '.join(sorted(missing))} "
            f"(found {', '.join(sorted(services))})", missing,
        )
    return BaseContract(family, contract.recipe, services, contract.display, runtime)


def absent_optional_services(
    contract: BaseContract,
    optional: Iterable[str],
    alternatives: Mapping[str, Sequence[str]],
    omitted: Collection[str],
) -> tuple[str, ...]:
    """Name the optional enhancements that only a base supplies and this base lacks.

    ``contract`` is the result of ``check_base`` for the selected image.
    ``alternatives`` gives the components that can provide each optional name
    the launcher knows. An empty sequence marks a service of the base itself.
    A name with components is not a base matter. A name absent from
    ``alternatives`` is unknown and stays opaque. A name in ``omitted`` was
    declined for this checkout. The result is sorted. It is a reason to warn,
    never to refuse.
    """
    return tuple(sorted(
        name for name in set(optional) - set(omitted)
        if name in alternatives and not alternatives[name] and name not in contract.services
    ))
