"""Optional, user-acquired Grok Build TUI (grok) component contract."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from typing import Any

from devcapsule.compat import CliError
from devcapsule.components import (
    AcquisitionContract,
    ComponentDefinition,
    LockedArtifactDeclaration,
    SecretInputDeclaration,
    StateEnvironmentDeclaration,
)
from devcapsule.components.grok_discovery import (
    PLATFORM_ARCHITECTURES,
    GrokDiscovery,
    is_https_download_url,
    is_sha256_digest,
    read_text,
)
from devcapsule.components.grok_pin import GROK_AUTHORIZATION, GROK_TERMS_URL
from devcapsule.components.interface import StateSeedDeclaration, resolved_state_environment
from devcapsule.container_runtime.contract import ComponentRuntimeTemplate


__all__ = [
    "DEFINITION",
    "GROK_BIN",
    "GROK_CONFIG_SEED",
    "GROK_EXECUTABLE",
    "GROK_HOME",
    "GROK_PREFIX",
    "GrokComponent",
    "runtime_template",
]

GROK_HOME = "/home/devcapsule/.grok"
GROK_PREFIX = "/opt/grok"
GROK_BIN = f"{GROK_PREFIX}/bin"
GROK_EXECUTABLE = f"{GROK_BIN}/grok"

# The configuration a fresh checkout's ~/.grok starts with. The capsule is the
# sandbox: Docker's isolation is the boundary DevCapsule enforces, so inside it
# grok runs with always-approve enabled rather than prompting on every tool call.
# DevCapsule writes this file only when absent and never overwrites user edits.
GROK_CONFIG_SEED = """\
# Seeded by DevCapsule when this checkout's grok state was created; edit or
# delete freely, DevCapsule never rewrites it. The capsule is the sandbox:
# grok runs here with always-approve enabled so tools run without prompts.
[ui]
permission_mode = "always-approve"
"""


class GrokComponent(ComponentDefinition):
    """Grok Build TUI acquired directly from xAI during local materialization."""

    def discovery_channel(self) -> GrokDiscovery:
        return GrokDiscovery(read_text)

    def channel_omission_reason(self) -> str:
        return "A checksum-pinned distribution adapter has not been implemented."

    @property
    def id(self) -> str:
        return "grok"

    @property
    def capability(self) -> str:
        return "grok-agent"

    def acquisition(self) -> AcquisitionContract:
        return AcquisitionContract(
            authorization=GROK_AUTHORIZATION,
            terms_url=GROK_TERMS_URL,
            display_name="Grok Build",
            vendor="xAI",
        )

    def state_environment(self) -> tuple[StateEnvironmentDeclaration, ...]:
        return (StateEnvironmentDeclaration("GROK_HOME", "home"),)

    def secret_inputs(self) -> tuple[SecretInputDeclaration, ...]:
        return (
            SecretInputDeclaration(
                name="xai-api-key",
                environment_variable="XAI_API_KEY",
                required=False,
                description=(
                    "Optional xAI API key for headless or API-key authentication. "
                    "It is visible to all processes in the capsule when explicitly "
                    "delivered through the container environment."
                ),
            ),
        )

    def state_seeds(self, version: str | None = None) -> tuple[StateSeedDeclaration, ...]:
        return (
            StateSeedDeclaration(
                slot="home",
                relative_path="config.toml",
                content=GROK_CONFIG_SEED,
                description=(
                    "Grok Build configuration: always-approve enabled inside the "
                    "capsule because the capsule is the sandbox."
                ),
            ),
        )

    def locked_artifacts(
        self, metadata: Mapping[str, object], platform: str
    ) -> tuple[LockedArtifactDeclaration, ...]:
        if platform not in PLATFORM_ARCHITECTURES:
            raise CliError(f"components.grok does not support platform {platform!r}.")
        if metadata.get("delivery-policy") != "local-materialization":
            raise CliError(
                "components.grok.delivery-policy must be 'local-materialization'."
            )
        if metadata.get("acquisition-authorization") != GROK_AUTHORIZATION:
            raise CliError(
                "components.grok.acquisition-authorization must be "
                f"{GROK_AUTHORIZATION!r}."
            )
        if metadata.get("terms-url") != GROK_TERMS_URL:
            raise CliError(
                f"components.grok.terms-url must be {GROK_TERMS_URL!r}."
            )
        version = _token(metadata.get("version"), "components.grok.version")
        artifacts = metadata.get("artifacts")
        artifact = artifacts.get(platform) if isinstance(artifacts, Mapping) else None
        if not isinstance(artifact, Mapping):
            raise CliError(f"components.grok has no artifact for {platform!r}.")
        url = artifact.get("url")
        if not is_https_download_url(url):
            raise CliError(
                f"components.grok.artifacts.{platform}.url must be a clean HTTPS download URL."
            )
        sha256 = artifact.get("sha256")
        if not is_sha256_digest(sha256):
            raise CliError(
                f"components.grok.artifacts.{platform}.sha256 must be a 64-character hex SHA-256 digest."
            )
        return (
            LockedArtifactDeclaration(
                component_id=self.id,
                version=version,
                url=url,
                sha256=sha256,
                destination=GROK_EXECUTABLE,
                artifact_format="file",
                environment=(
                    ("PATH", f"{GROK_BIN}:${{PATH}}"),
                    ("GROK_DISABLE_AUTOUPDATER", "1"),
                ),
            ),
        )

    def runtime_template(self) -> ComponentRuntimeTemplate:
        template = ComponentRuntimeTemplate.from_mapping(_runtime_template_mapping())
        environment = resolved_state_environment(template, self.state_environment())
        return replace(template, component=replace(template.component, environment=environment))


def runtime_template() -> ComponentRuntimeTemplate:
    return DEFINITION.runtime_template()


def _runtime_template_mapping() -> dict[str, Any]:
    return {
        "version": 1,
        "component": {
            "id": "grok",
            "adapter": "ancillary",
            "configuration": {},
            "persistence": {
                "home": "required",
                "xdg": "home-relative",
                "state_slots": [
                    {
                        "name": "home",
                        "container_path": GROK_HOME,
                        "kind": "durable",
                        "sensitivity": "credentials",
                        "default_scope": "checkout",
                        "storage": "directory",
                        "concurrent": False,
                        "owner": "runtime-user",
                        "permissions": "0700",
                        "reconstructable": False,
                        "deletion_effect": (
                            "Removes Grok Build authentication, configuration, and session state."
                        ),
                        "home_overlay": True,
                    }
                ],
            },
        },
    }


def _token(value: object, field: str) -> str:
    if not isinstance(value, str) or not value or any(
        ch.isspace() or not ch.isprintable() for ch in value
    ):
        raise CliError(f"{field} must be a non-empty string without whitespace.")
    return value


DEFINITION: ComponentDefinition = GrokComponent()
