"""GitHub CLI (``gh``) artifact, build-recipe, persistence, and secret contracts from explicit values."""
from __future__ import annotations

from typing import Any

import pytest

from devcapsule.compat import CliError
from devcapsule.components.gh import (
    GH_BIN,
    GH_CONFIG_DIR,
    GH_PREFIX,
    GH_RECIPE,
    GhComponent,
)
from devcapsule.components.gh_pin import PINS


def pin(platform: str = "linux-amd64") -> dict[str, Any]:
    """Construct a small reviewed-recipe lock without reading repository pins."""
    return {
        "version": "2.100.0",
        "platform": platform,
        "delivery-policy": "local-materialization",
        "license": "MIT",
        "build-recipe": GH_RECIPE,
        "url": "https://example.test/gh_2.100.0_linux_amd64.tar.gz",
        "sha256": "a" * 64,
    }


@pytest.mark.parametrize("platform", ["linux-amd64", "linux-arm64"])
def test_artifacts_preserve_pins_and_stage_only_under_opt_gh(platform: str) -> None:
    """The pinned tarball keeps its URL/hash, stages under /opt/gh/.build, and exports PATH and notifier suppression."""
    metadata = pin(platform)
    (declaration,) = GhComponent().locked_artifacts(metadata, platform)
    assert declaration.component_id == "gh"
    assert declaration.version == "2.100.0"
    assert declaration.url == metadata["url"]
    assert declaration.sha256 == metadata["sha256"]
    assert declaration.destination == f"{GH_PREFIX}/.build/gh.tar.gz"
    assert declaration.artifact_format == "file"
    assert declaration.permissions == 0o644
    assert declaration.environment == (
        ("PATH", f"{GH_BIN}:${{PATH}}"),
        ("GH_NO_UPDATE_NOTIFIER", "1"),
    )


@pytest.mark.parametrize(
    "field,value",
    [
        ("version", "../unreviewed"),
        ("version", "2.100"),
        ("platform", "linux-arm64"),
        ("build-recipe", "unreviewed"),
        ("delivery-policy", "base-image"),
    ],
)
def test_an_unreviewed_recipe_version_or_wrong_platform_is_refused(field: str, value: str) -> None:
    """A lock cannot silently alter release format, delivery policy, recipe, or target architecture."""
    metadata = pin()
    metadata[field] = value
    with pytest.raises(CliError, match="reviewed archive pin"):
        GhComponent().locked_artifacts(metadata, "linux-amd64")


@pytest.mark.parametrize(
    "field,value",
    [
        ("url", ""),
        ("url", "http://example.test/gh.tar.gz"),
        ("url", "https://example.test/gh.zip"),
        ("url", "https://user:pass@example.test/gh.tar.gz"),
        ("url", "https://example.test/gh.tar.gz?token=1"),
        ("url", "https://example.test/has space.tar.gz"),
        ("sha256", ""),
        ("sha256", "not-a-digest"),
        ("sha256", "A" * 64),
        ("sha256", 42),
    ],
)
def test_a_malformed_archive_url_or_checksum_is_refused(field: str, value: Any) -> None:
    """Archive pins require an HTTPS .tar.gz URL without credentials/query and a lowercase 64-hex SHA-256."""
    metadata = pin()
    metadata[field] = value
    with pytest.raises(CliError, match="Malformed GitHub CLI archive URL or SHA-256"):
        GhComponent().locked_artifacts(metadata, "linux-amd64")


def test_an_unsupported_capsule_platform_is_refused() -> None:
    """A lock naming a platform outside Linux amd64/arm64 is refused even when self-consistent."""
    with pytest.raises(CliError, match="reviewed archive pin"):
        GhComponent().locked_artifacts(pin("darwin-arm64"), "darwin-arm64")


@pytest.mark.parametrize(
    "version,platform",
    [
        ("2.100.0'; touch /escaped; '", "linux-amd64"),
        ("2.100", "linux-amd64"),
        ("2.100.0", "darwin-arm64"),
    ],
)
def test_a_build_recipe_is_refused_for_unreviewed_version_or_platform(version: str, platform: str) -> None:
    """Only an exact dotted release on a supported Linux capsule platform receives a build recipe."""
    with pytest.raises(CliError, match="Unsupported GitHub CLI archive recipe"):
        GhComponent().build_recipe(version, platform)


def test_build_recipe_exports_only_opt_gh_preserves_license_and_verifies_version() -> None:
    """The offline unpack recipe removes staging files, verifies /opt/gh/LICENSE and version, and exports only /opt/gh."""
    recipe = GhComponent().build_recipe("2.100.0", "linux-amd64")
    assert recipe.exports == (GH_PREFIX,)
    command = " ".join(arg for step in recipe.commands for arg in step)
    assert f"rm -rf {GH_PREFIX}/.build" in command
    assert f"test -f {GH_PREFIX}/LICENSE" in command
    assert "gh version 2.100.0 " in command


def test_runtime_contract_isolates_credentials_in_checkout_slot_with_optional_token_secret() -> None:
    """GitHub CLI keeps auth/config in a 0700 checkout slot via GH_CONFIG_DIR and exposes optional GH_TOKEN binding."""
    definition = GhComponent()
    assert definition.id == "gh"
    assert definition.capability == "github-cli"
    assert definition.acquisition() is None
    assert definition.channel_omission_reason()
    assert definition.discovery_adapter_id() == "gh-v1"

    template = definition.runtime_template()
    assert template.component.adapter == "ancillary"
    assert template.component.environment == {
        "GH_NO_UPDATE_NOTIFIER": "1",
        "GH_CONFIG_DIR": GH_CONFIG_DIR,
    }
    (slot,) = template.persistence.state_slots
    assert slot.name == "config"
    assert slot.container_path == GH_CONFIG_DIR
    assert slot.container_path.startswith("/home/devcapsule/")
    assert "/" not in slot.container_path.removeprefix("/home/devcapsule/")
    assert slot.sensitivity == "credentials"
    assert slot.default_scope == "checkout"
    assert slot.permissions == "0700"
    assert slot.home_overlay is True

    (secret,) = definition.secret_inputs()
    assert secret.name == "token"
    assert secret.environment_variable == "GH_TOKEN"
    assert secret.required is False


@pytest.mark.parametrize("platform", ["linux-amd64", "linux-arm64"])
def test_shipped_platform_pins_satisfy_the_component_contract(platform: str) -> None:
    """Both reviewed Linux platform pins validate cleanly through GhComponent.locked_artifacts."""
    (declaration,) = GhComponent().locked_artifacts(PINS[platform], platform)
    assert declaration.component_id == "gh"
    assert declaration.version == PINS[platform]["version"]
