"""Google Cloud CLI artifact, build-recipe, persistence, and secret contracts from explicit values."""
from __future__ import annotations

from typing import Any

import pytest

from devcapsule.compat import CliError
from devcapsule.components.gcloud import (
    GCLOUD_BIN,
    GCLOUD_CONFIG_DIR,
    GCLOUD_PREFIX,
    GCLOUD_RECIPE,
    GcloudComponent,
)
from devcapsule.components.gcloud_pin import PINS


def pin(platform: str = "linux-amd64") -> dict[str, Any]:
    """Construct a small reviewed-recipe lock without reading repository pins."""
    return {
        "version": "1.2.3",
        "platform": platform,
        "delivery-policy": "local-materialization",
        "license": "Apache-2.0",
        "build-recipe": GCLOUD_RECIPE,
        "url": "https://example.test/google-cloud-cli-1.2.3-linux-x86_64.tar.gz",
        "sha256": "a" * 64,
    }


@pytest.mark.parametrize("platform", ["linux-amd64", "linux-arm64"])
def test_artifacts_preserve_pins_and_stage_only_under_opt_gcloud(platform: str) -> None:
    """The pinned archive keeps its URL/hash, stages under /opt/gcloud/.build, and exports PATH and update-check suppression."""
    metadata = pin(platform)
    (declaration,) = GcloudComponent().locked_artifacts(metadata, platform)
    assert declaration.component_id == "gcloud"
    assert declaration.version == "1.2.3"
    assert declaration.url == metadata["url"]
    assert declaration.sha256 == metadata["sha256"]
    assert declaration.destination == f"{GCLOUD_PREFIX}/.build/google-cloud-cli.tar.gz"
    assert declaration.artifact_format == "file"
    assert declaration.permissions == 0o644
    assert declaration.environment == (
        ("PATH", f"{GCLOUD_BIN}:${{PATH}}"),
        ("CLOUDSDK_COMPONENT_MANAGER_DISABLE_UPDATE_CHECK", "1"),
    )


@pytest.mark.parametrize(
    "field,value",
    [
        ("version", "../unreviewed"),
        ("version", "1.2"),
        ("platform", "linux-arm64"),
        ("build-recipe", "unreviewed"),
        ("delivery-policy", "base-image"),
    ],
)
def test_an_unreviewed_recipe_version_or_wrong_platform_is_refused(field: str, value: str) -> None:
    """A lock cannot silently alter the release format, delivery policy, recipe, or target architecture."""
    metadata = pin()
    metadata[field] = value
    with pytest.raises(CliError, match="reviewed archive pin"):
        GcloudComponent().locked_artifacts(metadata, "linux-amd64")


@pytest.mark.parametrize(
    "field,value",
    [
        ("url", ""),
        ("url", "http://example.test/google-cloud-cli.tar.gz"),
        ("url", "https://example.test/google-cloud-cli.zip"),
        ("url", "https://user:pass@example.test/google-cloud-cli.tar.gz"),
        ("url", "https://example.test/google-cloud-cli.tar.gz?token=1"),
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
    with pytest.raises(CliError, match="Malformed Google Cloud CLI archive URL or SHA-256"):
        GcloudComponent().locked_artifacts(metadata, "linux-amd64")


def test_an_unsupported_capsule_platform_is_refused() -> None:
    """A lock naming a platform outside Linux amd64/arm64 is refused even when self-consistent."""
    with pytest.raises(CliError, match="reviewed archive pin"):
        GcloudComponent().locked_artifacts(pin("darwin-arm64"), "darwin-arm64")


@pytest.mark.parametrize(
    "version,platform",
    [
        ("1.2.3'; touch /escaped; '", "linux-amd64"),
        ("1.2", "linux-amd64"),
        ("1.2.3", "darwin-arm64"),
    ],
)
def test_a_build_recipe_is_refused_for_unreviewed_version_or_platform(version: str, platform: str) -> None:
    """Only an exact dotted release on a supported Linux capsule platform receives a build recipe."""
    with pytest.raises(CliError, match="Unsupported Google Cloud CLI archive recipe"):
        GcloudComponent().build_recipe(version, platform)


def test_build_recipe_exports_only_opt_gcloud_and_verifies_version() -> None:
    """The offline unpack recipe removes staging files, exports only /opt/gcloud, and checks the version."""
    recipe = GcloudComponent().build_recipe("1.2.3", "linux-amd64")
    assert recipe.exports == (GCLOUD_PREFIX,)
    command = " ".join(arg for step in recipe.commands for arg in step)
    assert f"rm -rf {GCLOUD_PREFIX}/.build" in command
    assert f"Google Cloud SDK 1.2.3" in command
    assert "rm -rf /tmp/gcloud-build-check" in command


def test_runtime_contract_isolates_credentials_in_checkout_slot_with_optional_token_secret() -> None:
    """Google Cloud CLI keeps config/credentials in a 0700 checkout slot via CLOUDSDK_CONFIG and exposes optional token binding."""
    definition = GcloudComponent()
    assert definition.id == "gcloud"
    assert definition.capability == "gcloud"
    assert definition.acquisition() is None
    assert definition.channel_omission_reason()
    assert definition.discovery_adapter_id() == "gcloud-v1"

    template = definition.runtime_template()
    assert template.component.adapter == "ancillary"
    assert template.component.environment == {
        "CLOUDSDK_COMPONENT_MANAGER_DISABLE_UPDATE_CHECK": "1",
        "CLOUDSDK_CONFIG": GCLOUD_CONFIG_DIR,
    }
    (slot,) = template.persistence.state_slots
    assert slot.name == "config"
    assert slot.container_path == GCLOUD_CONFIG_DIR
    assert slot.container_path.startswith("/home/devcapsule/")
    assert "/" not in slot.container_path.removeprefix("/home/devcapsule/")
    assert slot.sensitivity == "credentials"
    assert slot.default_scope == "checkout"
    assert slot.permissions == "0700"
    assert slot.home_overlay is True

    (secret,) = definition.secret_inputs()
    assert secret.name == "access-token"
    assert secret.environment_variable == "CLOUDSDK_AUTH_ACCESS_TOKEN"
    assert secret.required is False


@pytest.mark.parametrize("platform", ["linux-amd64", "linux-arm64"])
def test_shipped_platform_pins_satisfy_the_component_contract(platform: str) -> None:
    """Both reviewed Linux platform pins validate cleanly through GcloudComponent.locked_artifacts."""
    (declaration,) = GcloudComponent().locked_artifacts(PINS[platform], platform)
    assert declaration.component_id == "gcloud"
    assert declaration.version == PINS[platform]["version"]
