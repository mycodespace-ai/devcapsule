"""Unit tests of ``devcapsule/configuration/capability_selection.py``: personal pins across capsule platforms.

The pins are built from the matrices' own tables; no file is read.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

import pytest

from devcapsule.configuration.capabilities import CapabilityPolicy
from devcapsule.configuration.capability_selection import generate_lock, pins_for_platform, selected_lock, usable_lock
from devcapsule.configuration.file_formats import ProjectConfigurationError
from devcapsule.platforms import Platform
from devcapsule.resolution_matrix import MATRICES, ResolutionMatrix

AMD64 = MATRICES[Platform.LINUX_AMD64]
ARM64 = MATRICES[Platform.LINUX_ARM64]


def personal_pins(label: str, matrix: ResolutionMatrix) -> dict[str, Any]:
    """A checkout's pins of VSCodium as ``matrix`` embeds it, labelled ``label``."""
    return {"platform": label, "components": {"codium": dict(matrix.component_pins()["codium"]),
                                              "interactive-surface": "codium"}}


def test_pins_written_for_another_platform_take_this_platforms_artifacts() -> None:
    """A checkout's amd64 pins, on a project that runs as arm64, deliver arm64's table for the same
    version, relabelled; the input is unchanged."""
    amd64 = personal_pins("linux-amd64", AMD64)
    on_arm64 = pins_for_platform(amd64, ARM64)
    assert on_arm64 == personal_pins("linux-arm64", ARM64)
    assert amd64 == personal_pins("linux-amd64", AMD64)


def test_another_platforms_table_takes_this_platforms_artifacts_whatever_its_label() -> None:
    """A table that is another platform's embedded pin is that platform's, even under this platform's label."""
    mislabelled = personal_pins("linux-arm64", AMD64)
    assert pins_for_platform(mislabelled, ARM64)["components"]["codium"] == dict(ARM64.component_pins()["codium"])


def test_a_table_no_matrix_embeds_is_kept_as_written() -> None:
    """Pins written for the platform they run on, matching no embedded table, are a record, returned as they stand."""
    recorded = personal_pins("linux-amd64", AMD64)
    recorded["components"]["codium"]["note"] = "kept"
    assert pins_for_platform(recorded, AMD64) == recorded


def test_a_personal_version_the_other_platform_lacks_asks_for_a_new_choice() -> None:
    """A component version pinned for another platform, which this platform does not pin, is refused
    with the command that chooses again."""
    channel = {"platform": "linux-amd64", "components": {"codex": {"version": "9.9.9", "url": "https://example.test/x64.tgz"}}}
    with pytest.raises(ProjectConfigurationError, match="codex 9.9.9 is pinned for linux-amd64.*linux-arm64 has no pin.*config use"):
        pins_for_platform(channel, ARM64)


def test_a_saved_ide_that_conflicts_with_the_required_one_is_refused_naming_the_override() -> None:
    """A checkout whose saved IDE is VSCodium, in a project that now requires PyCharm, has no effective lock:
    the refusal names both IDEs and the ``--force`` launch that sets the requirement aside once."""
    manifest: dict[str, Any] = {
        "devcapsule-schema-version": 2,
        "project": {"name": "order", "slug": "order", "creator": "mailto:owner@example.test", "mount": "/workspace/order"},
        "capabilities": {"required": ["codex-agent", "python", "python-ide"]},
    }
    shared = generate_lock(CapabilityPolicy.read(manifest), AMD64)
    checkout = {"capabilities": {"selected": ["frontend-ide"], "lock": AMD64.resolve(["frontend-ide"]).render_lock()}}

    with pytest.raises(
        ProjectConfigurationError,
        match="Local IDE 'frontend-ide' conflicts with the project's required IDE 'python-ide'.*--ide frontend-ide --force",
    ):
        selected_lock(manifest, shared, checkout)


@pytest.mark.parametrize("matrix", [AMD64, ARM64])
@pytest.mark.parametrize("advance", [0, 1])
def test_unlisted_published_rebuild_defers_required_services_to_inspection(matrix: ResolutionMatrix, advance: int) -> None:
    """Keep the original pin and reconstruct direct service needs even when the writer names no providers."""
    from devcapsule.configuration.capability_selection import usable_lock
    from devcapsule.configuration.trust import BASE_REPOSITORY
    policy = CapabilityPolicy(("python", "docker-cli"))
    lock = generate_lock(policy, matrix)
    prior = matrix.base_images()[-1].contract
    lock["base"].update(reference=BASE_REPOSITORY + "@sha256:" + "c" * 64,
                        contract=f"{prior.family}@{prior.recipe + advance}")
    lock["capability-providers"] = {}
    effective, warnings = usable_lock(policy, lock)
    assert effective["base"] == lock["base"]
    assert effective["capability-providers"] == {"python": [], "docker-cli": []}
    assert not warnings and not lock["capability-providers"]


@pytest.mark.parametrize("identity", ["other-family@10", "ubuntu-24.04@2", "ubuntu-24.04@1234567890", "bogus", None])
def test_unrecognized_digest_requires_a_readable_supported_contract(identity: str | None) -> None:
    """A missing, invalid or incompatible contract cannot satisfy a mandatory service."""
    from devcapsule.configuration.capability_selection import usable_lock
    from devcapsule.configuration.trust import BASE_REPOSITORY
    policy = CapabilityPolicy(("python",))
    lock = generate_lock(policy, AMD64)
    lock["base"].update(reference=BASE_REPOSITORY + "@sha256:" + "c" * 64, contract=identity)
    with pytest.raises(ProjectConfigurationError, match="contract|establish"):
        usable_lock(policy, lock)


@pytest.mark.parametrize("reference", ["example.org/base@sha256:" + "f" * 64,
                                       "docker.io/mycodespaceai/devcapsule-base:latest",
                                       ARM64.base_images()[-1].reference])
def test_other_sources_tags_and_known_wrong_architectures_have_no_fallback(reference: str) -> None:
    """Only new digest pins on the official channel qualify for deferred inspection."""
    from devcapsule.configuration.capability_selection import usable_lock
    policy = CapabilityPolicy(("docker-cli",))
    lock = generate_lock(policy, AMD64)
    lock["base"]["reference"] = reference
    with pytest.raises(ProjectConfigurationError, match="cannot establish"):
        usable_lock(policy, lock)


def test_claimed_recipe_never_proves_a_minimum_version() -> None:
    """Installer compatibility cannot establish a specific SDK version for a different digest."""
    from devcapsule.configuration.capability_selection import usable_lock
    from devcapsule.configuration.trust import BASE_REPOSITORY
    policy = CapabilityPolicy(("python",), minimums=(("python", "3"),))
    lock = generate_lock(policy, AMD64)
    lock["base"]["reference"] = BASE_REPOSITORY + "@sha256:" + "e" * 64
    with pytest.raises(ProjectConfigurationError, match="unknown version"):
        usable_lock(policy, lock)


def test_usable_lock_keeps_only_the_pinned_surface_of_a_lock_that_holds_two_ides() -> None:
    """A lock that pins VS Code and also carries VSCodium's table is used with VS Code's table and recipe only."""
    vscode = generate_lock(CapabilityPolicy(("vscode-ide", "node")), AMD64)
    both = deepcopy(vscode)
    both["components"]["codium"] = generate_lock(CapabilityPolicy(("frontend-ide", "node")), AMD64)["components"]["codium"]

    usable, notices = usable_lock(CapabilityPolicy(("node",)), both)

    assert notices == ()
    assert set(usable["components"]) == {"interactive-surface", "vscode"}
    assert usable["materialization"] == vscode["materialization"]


def test_usable_lock_keeps_the_components_the_pinned_surface_requires() -> None:
    """A pinned Rider keeps the .NET SDK it requires and drops the optional browser the policy no longer asks for."""
    rider = generate_lock(CapabilityPolicy(("dotnet-ide", "browser-automation")), AMD64)

    usable, _notices = usable_lock(CapabilityPolicy(("python",)), rider)

    assert set(usable["components"]) == {"interactive-surface", "rider", "dotnet-sdk"}


def test_usable_lock_refuses_a_pinned_surface_whose_required_component_is_absent() -> None:
    """A lock that pins Rider without the .NET SDK table is refused and names the missing provider."""
    rider = generate_lock(CapabilityPolicy(("dotnet-ide", "browser-automation")), AMD64)
    del rider["components"]["dotnet-sdk"]

    with pytest.raises(ProjectConfigurationError, match="missing supported providers: dotnet-sdk"):
        usable_lock(CapabilityPolicy(("python",)), rider)


def test_usable_lock_of_a_lock_without_components_has_no_surface_and_no_recipe() -> None:
    """A lock with no IDE and only base-supplied capabilities yields empty component and materialization tables."""
    unpinned = generate_lock(CapabilityPolicy(("node",)), AMD64)

    usable, _notices = usable_lock(CapabilityPolicy(("node",)), unpinned)

    assert (usable["components"], usable["materialization"]) == ({}, {})
