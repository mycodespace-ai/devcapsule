"""GitHub CLI (``gh``) artifact, build-recipe, persistence, and secret contracts from explicit values."""
from __future__ import annotations

from typing import Any

import pytest

from devcapsule.compat import CliError
from devcapsule.components.gh import GhComponent


def pin(platform: str = "linux-amd64") -> dict[str, Any]:
    """Construct a small reviewed-recipe lock without reading repository pins."""
    return {
        "version": "3.4.5",
        "platform": platform,
        "delivery-policy": "local-materialization",
        "license": "MIT",
        "build-recipe": "gh-archive-v1",
        "url": "https://downloads.example.test:8443/tool.tar.gz",
        "sha256": "a" * 64,
    }


@pytest.mark.parametrize("platform", ["linux-amd64", "linux-arm64"])
def test_artifacts_preserve_pins_and_stage_only_under_opt_gh(platform: str) -> None:
    """The pinned tarball keeps its URL/hash, stages under /opt/gh/.build, and exports PATH and notifier suppression."""
    metadata = pin(platform)
    (declaration,) = GhComponent().locked_artifacts(metadata, platform)
    assert declaration.component_id == "gh"
    assert declaration.version == metadata["version"]
    assert declaration.url == metadata["url"]
    assert declaration.sha256 == metadata["sha256"]
    assert declaration.destination == "/opt/gh/.build/gh.tar.gz"
    assert declaration.artifact_format == "file"
    assert declaration.permissions == 0o644
    assert declaration.environment == (
        ("PATH", "/opt/gh/bin:${PATH}"),
        ("GH_NO_UPDATE_NOTIFIER", "1"),
    )


@pytest.mark.parametrize(
    "field,value",
    [
        ("version", "../unreviewed"),
        ("version", "2.100"),
        ("version", True),
        ("version", "3.4.5\n"),
        ("platform", "linux-arm64"),
        ("build-recipe", "unreviewed"),
        ("delivery-policy", "base-image"),
    ],
)
def test_an_unreviewed_recipe_version_or_wrong_platform_is_refused(field: str, value: object) -> None:
    """A lock cannot silently alter release format, delivery policy, recipe, or target architecture."""
    metadata = pin()
    metadata[field] = value
    with pytest.raises(CliError):
        GhComponent().locked_artifacts(metadata, "linux-amd64")


@pytest.mark.parametrize(
    "field,value",
    [
        ("url", False),
        ("url", ""),
        ("url", "https:///gh.tar.gz"),
        ("url", "https://[broken/gh.tar.gz"),
        ("url", "https://example.test:bad/gh.tar.gz"),
        ("url", "https://example.test:0/gh.tar.gz"),
        ("url", "https://example.test:65536/gh.tar.gz"),
        ("url", "https://example.test/a/../gh.tar.gz"),
        ("url", "https://example.test/%2e%2e/gh.tar.gz"),
        ("url", "https://example.test/x\x00/gh.tar.gz"),
        ("url", "https://example.test/gh.tar.gz#"),
        ("url", "https://example.test/gh.tar.gz?"),
        ("url", "https://example.test/%zz/gh.tar.gz"),
        ("url", "https://example.test/<asset>/gh.tar.gz"),
        ("url", "https://example.test/a%5cb/gh.tar.gz"),
        ("url", "http://example.test/gh.tar.gz"),
        ("url", "https://example.test/gh.zip"),
        ("url", "https://user:pass@example.test/gh.tar.gz"),
        ("url", "https://example.test/gh.tar.gz?token=1"),
        ("url", "https://example.test/has space.tar.gz"),
        ("sha256", ""),
        ("sha256", "not-a-digest"),
        ("sha256", "A" * 64),
        ("sha256", True),
        ("sha256", "a" * 63),
        ("sha256", "a" * 65),
    ],
)
def test_a_malformed_archive_url_or_checksum_is_refused(field: str, value: Any) -> None:
    """Archive pins require an HTTPS .tar.gz URL without credentials/query and a lowercase 64-hex SHA-256."""
    metadata = pin()
    metadata[field] = value
    with pytest.raises(CliError):
        GhComponent().locked_artifacts(metadata, "linux-amd64")


def test_an_unsupported_capsule_platform_is_refused() -> None:
    """A lock naming a platform outside Linux amd64/arm64 is refused even when self-consistent."""
    with pytest.raises(CliError):
        GhComponent().locked_artifacts(pin("darwin-arm64"), "darwin-arm64")


@pytest.mark.parametrize(
    "version,platform",
    [
        ("3.4.5'invalid", "linux-amd64"),
        (True, "linux-amd64"),
        ("3.4.5", []),
        ("2.100", "linux-amd64"),
        ("3.4.5", "darwin-arm64"),
    ],
)
def test_a_build_recipe_is_refused_for_unreviewed_version_or_platform(version: Any, platform: Any) -> None:
    """Only an exact dotted release on a supported Linux capsule platform receives a build recipe."""
    with pytest.raises(CliError):
        GhComponent().build_recipe(version, platform)


def test_runtime_contract_isolates_credentials_in_checkout_slot() -> None:
    """The runtime stores credentials in one private checkout directory and disables update notices."""
    template = GhComponent().runtime_template()
    assert template.component.adapter == "ancillary"
    assert template.component.environment == {
        "GH_NO_UPDATE_NOTIFIER": "1",
        "GH_CONFIG_DIR": "/home/devcapsule/.gh",
    }
    (slot,) = template.persistence.state_slots
    assert slot.name == "config"
    assert slot.container_path == "/home/devcapsule/.gh"
    assert slot.storage == "directory"
    assert slot.kind == "durable"
    assert slot.owner == "runtime-user"
    assert slot.sensitivity == "credentials"
    assert slot.default_scope == "checkout"
    assert slot.permissions == "0700"
    assert slot.home_overlay is True


def test_state_environment_selects_the_config_slot() -> None:
    """The runtime maps the config slot to the GitHub CLI configuration variable."""
    (state,) = GhComponent().state_environment()
    assert (state.name, state.state_slot) == ("GH_CONFIG_DIR", "config")


def test_token_secret_is_optional() -> None:
    """An explicit token binding delivers GH_TOKEN and is optional."""
    (secret,) = GhComponent().secret_inputs()
    assert (secret.name, secret.environment_variable) == ("token", "GH_TOKEN")
    assert secret.required is False
