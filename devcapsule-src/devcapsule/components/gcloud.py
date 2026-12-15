"""Optional Google Cloud CLI (``gcloud``) component installed offline under ``/opt/gcloud``.

Public operations: ``GcloudComponent`` implements the component contract;
``DEFINITION`` is the catalog entry. The component installs the official
Apache-2.0 Google Cloud CLI archive (``gcloud``, ``gsutil``, ``bq``) and keeps
it separate from Gemini CLI. Host ``~/.config/gcloud`` and host ADC files are
never mounted by default: configuration and interactive credentials stay in a
checkout-scoped state slot exposed through ``CLOUDSDK_CONFIG``, and an optional
access token may be explicitly bound through ``CLOUDSDK_AUTH_ACCESS_TOKEN``.
"""
from __future__ import annotations

from collections.abc import Mapping
import re
from typing import Any
from urllib.parse import urlparse

from devcapsule.compat import CliError
from devcapsule.components import (
    ComponentBuildRecipe,
    ComponentDefinition,
    LockedArtifactDeclaration,
    SecretInputDeclaration,
    StateEnvironmentDeclaration,
)
from devcapsule.components.discovery import read_json
from devcapsule.components.gcloud_discovery import GcloudDiscovery, SOURCE
from devcapsule.components.interface import resolved_state_environment
from devcapsule.container_runtime.contract import ComponentRuntimeTemplate

__all__ = [
    "DEFINITION",
    "GCLOUD_BIN",
    "GCLOUD_CONFIG_DIR",
    "GCLOUD_PREFIX",
    "GCLOUD_RECIPE",
    "GcloudComponent",
]

GCLOUD_PREFIX = "/opt/gcloud"
GCLOUD_BIN = f"{GCLOUD_PREFIX}/bin"
# One level beneath home so Docker never creates a root-owned ~/.config parent
# that blocks sibling tools; CLOUDSDK_CONFIG redirects gcloud and ADC lookups.
GCLOUD_CONFIG_DIR = "/home/devcapsule/.gcloud"
GCLOUD_RECIPE = "gcloud-archive-v1"
_SUPPORTED_PLATFORMS = frozenset({"linux-amd64", "linux-arm64"})
_VERSION_PATTERN = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
_SHA256_PATTERN = re.compile(r"[0-9a-f]{64}")
_RUNTIME_ENVIRONMENT: tuple[tuple[str, str], ...] = (
    ("CLOUDSDK_COMPONENT_MANAGER_DISABLE_UPDATE_CHECK", "1"),
)


class GcloudComponent(ComponentDefinition):
    """Add Google Cloud CLI without mounting host cloud credentials by default."""

    @property
    def id(self) -> str:
        return "gcloud"

    @property
    def capability(self) -> str:
        return "gcloud"

    def discovery_channel(self) -> GcloudDiscovery:
        return GcloudDiscovery(lambda: read_json(SOURCE))

    def channel_omission_reason(self) -> str:
        return "New releases require reviewed linux-amd64 and linux-arm64 archive pins."

    def state_environment(self) -> tuple[StateEnvironmentDeclaration, ...]:
        return (StateEnvironmentDeclaration("CLOUDSDK_CONFIG", "config"),)

    def secret_inputs(self) -> tuple[SecretInputDeclaration, ...]:
        return (
            SecretInputDeclaration(
                name="access-token",
                environment_variable="CLOUDSDK_AUTH_ACCESS_TOKEN",
                required=False,
                description=(
                    "Optional Google Cloud OAuth2 access token. It is visible to all "
                    "processes in the capsule when explicitly delivered through the "
                    "container environment."
                ),
            ),
        )

    def runtime_template(self) -> ComponentRuntimeTemplate:
        document = _runtime_template_mapping()
        template = ComponentRuntimeTemplate.from_mapping(document)
        environment = dict(_RUNTIME_ENVIRONMENT)
        environment.update(resolved_state_environment(template, self.state_environment()))
        component = document["component"]
        if not isinstance(component, dict):  # pragma: no cover - local constant is trusted.
            raise AssertionError("Google Cloud CLI component mapping must be a table")
        component["environment"] = environment
        return ComponentRuntimeTemplate.from_mapping(document)

    def locked_artifacts(
        self, metadata: Mapping[str, object], platform: str
    ) -> tuple[LockedArtifactDeclaration, ...]:
        version = metadata.get("version")
        if (
            platform not in _SUPPORTED_PLATFORMS
            or metadata.get("platform") != platform
            or not isinstance(version, str)
            or _VERSION_PATTERN.fullmatch(version) is None
            or metadata.get("delivery-policy") != "local-materialization"
            or metadata.get("build-recipe") != GCLOUD_RECIPE
        ):
            raise CliError(
                "Google Cloud CLI requires its reviewed archive pin for the selected platform."
            )
        url = metadata.get("url")
        sha256 = metadata.get("sha256")
        if (
            not isinstance(url, str)
            or not _valid_archive_url(url)
            or not isinstance(sha256, str)
            or _SHA256_PATTERN.fullmatch(sha256) is None
        ):
            raise CliError("Malformed Google Cloud CLI archive URL or SHA-256 checksum.")
        return (
            LockedArtifactDeclaration(
                component_id=self.id,
                version=version,
                url=url,
                sha256=sha256,
                destination=f"{GCLOUD_PREFIX}/.build/google-cloud-cli.tar.gz",
                artifact_format="file",
                permissions=0o644,
                environment=(
                    ("PATH", f"{GCLOUD_BIN}:${{PATH}}"),
                    *_RUNTIME_ENVIRONMENT,
                ),
            ),
        )

    def build_recipe(self, version: str, platform: str) -> ComponentBuildRecipe:
        if _VERSION_PATTERN.fullmatch(version) is None or platform not in _SUPPORTED_PLATFORMS:
            raise CliError("Unsupported Google Cloud CLI archive recipe.")
        command = " && ".join(
            [
                f"tar --no-same-owner --strip-components=1 -xzf {GCLOUD_PREFIX}/.build/google-cloud-cli.tar.gz -C {GCLOUD_PREFIX}",
                f"rm -rf {GCLOUD_PREFIX}/.build",
                f"chmod -R a+rX,go-w {GCLOUD_PREFIX}",
                f"test \"$(cat {GCLOUD_PREFIX}/VERSION)\" = '{version}'",
                (
                    "CLOUDSDK_CONFIG=/tmp/gcloud-build-check "
                    "CLOUDSDK_COMPONENT_MANAGER_DISABLE_UPDATE_CHECK=1 "
                    f"{GCLOUD_BIN}/gcloud version | grep -F 'Google Cloud SDK {version}'"
                ),
                "rm -rf /tmp/gcloud-build-check",
            ]
        )
        return ComponentBuildRecipe((("sh", "-ec", command),), (GCLOUD_PREFIX,))


def _valid_archive_url(url: str) -> bool:
    if any(character.isspace() for character in url):
        return False
    parsed = urlparse(url)
    return (
        parsed.scheme == "https"
        and bool(parsed.hostname)
        and parsed.port != 0
        and parsed.username is None
        and parsed.password is None
        and parsed.path.endswith(".tar.gz")
        and not parsed.query
        and not parsed.fragment
    )


def _runtime_template_mapping() -> dict[str, Any]:
    return {
        "version": 1,
        "component": {
            "id": "gcloud",
            "adapter": "ancillary",
            "configuration": {},
            "persistence": {
                "home": "required",
                "xdg": "home-relative",
                "state_slots": [
                    {
                        "name": "config",
                        "container_path": GCLOUD_CONFIG_DIR,
                        "kind": "durable",
                        "sensitivity": "credentials",
                        "default_scope": "checkout",
                        "storage": "directory",
                        "concurrent": False,
                        "owner": "runtime-user",
                        "permissions": "0700",
                        "reconstructable": False,
                        "deletion_effect": (
                            "Removes Google Cloud CLI authentication, Application Default "
                            "Credentials, and named configurations for this checkout."
                        ),
                        "home_overlay": True,
                    }
                ],
            },
        },
    }


DEFINITION: ComponentDefinition = GcloudComponent()
