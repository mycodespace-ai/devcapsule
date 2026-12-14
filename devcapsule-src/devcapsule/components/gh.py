"""Optional GitHub CLI (``gh``) component installed offline under ``/opt/gh``.

Public operations: ``GhComponent`` implements the component contract;
``DEFINITION`` is the catalog entry. The component installs the official MIT-
licensed GitHub CLI tarball (preserving ``/opt/gh/LICENSE`` beside
``/opt/gh/bin/gh``). Host ``~/.config/gh`` is never mounted by default:
configuration and saved login state stay in a checkout-scoped mode-``0700``
state slot exposed through ``GH_CONFIG_DIR``, and an optional personal access
token may be explicitly bound through ``GH_TOKEN``.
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
from devcapsule.components.gh_discovery import GhDiscovery, SOURCE
from devcapsule.components.interface import resolved_state_environment
from devcapsule.container_runtime.contract import ComponentRuntimeTemplate

__all__ = [
    "DEFINITION",
    "GH_BIN",
    "GH_CONFIG_DIR",
    "GH_PREFIX",
    "GH_RECIPE",
    "GhComponent",
]

GH_PREFIX = "/opt/gh"
GH_BIN = f"{GH_PREFIX}/bin"
# One level beneath home so Docker never creates a root-owned ~/.config parent
# that blocks sibling tools; GH_CONFIG_DIR redirects gh config and auth state.
GH_CONFIG_DIR = "/home/devcapsule/.gh"
GH_RECIPE = "gh-archive-v1"
_SUPPORTED_PLATFORMS = frozenset({"linux-amd64", "linux-arm64"})
_VERSION_PATTERN = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
_SHA256_PATTERN = re.compile(r"[0-9a-f]{64}")
_RUNTIME_ENVIRONMENT: tuple[tuple[str, str], ...] = (
    ("GH_NO_UPDATE_NOTIFIER", "1"),
)


class GhComponent(ComponentDefinition):
    """Add GitHub CLI without mounting host ~/.config/gh credentials by default."""

    @property
    def id(self) -> str:
        return "gh"

    @property
    def capability(self) -> str:
        return "github-cli"

    def discovery_channel(self) -> GhDiscovery:
        return GhDiscovery(lambda: read_json(SOURCE))

    def channel_omission_reason(self) -> str:
        return "New releases require reviewed linux-amd64 and linux-arm64 archive pins."

    def state_environment(self) -> tuple[StateEnvironmentDeclaration, ...]:
        return (StateEnvironmentDeclaration("GH_CONFIG_DIR", "config"),)

    def secret_inputs(self) -> tuple[SecretInputDeclaration, ...]:
        return (
            SecretInputDeclaration(
                name="token",
                environment_variable="GH_TOKEN",
                required=False,
                description=(
                    "Optional GitHub personal access token for github.com. It is visible "
                    "to all processes in the capsule when explicitly delivered through "
                    "the container environment."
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
            raise AssertionError("GitHub CLI component mapping must be a table")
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
            or metadata.get("build-recipe") != GH_RECIPE
        ):
            raise CliError(
                "GitHub CLI requires its reviewed archive pin for the selected platform."
            )
        url = metadata.get("url")
        sha256 = metadata.get("sha256")
        if (
            not isinstance(url, str)
            or not _valid_archive_url(url)
            or not isinstance(sha256, str)
            or _SHA256_PATTERN.fullmatch(sha256) is None
        ):
            raise CliError("Malformed GitHub CLI archive URL or SHA-256 checksum.")
        return (
            LockedArtifactDeclaration(
                component_id=self.id,
                version=version,
                url=url,
                sha256=sha256,
                destination=f"{GH_PREFIX}/.build/gh.tar.gz",
                artifact_format="file",
                permissions=0o644,
                environment=(
                    ("PATH", f"{GH_BIN}:${{PATH}}"),
                    *_RUNTIME_ENVIRONMENT,
                ),
            ),
        )

    def build_recipe(self, version: str, platform: str) -> ComponentBuildRecipe:
        if _VERSION_PATTERN.fullmatch(version) is None or platform not in _SUPPORTED_PLATFORMS:
            raise CliError("Unsupported GitHub CLI archive recipe.")
        command = " && ".join(
            [
                f"tar --no-same-owner --strip-components=1 -xzf {GH_PREFIX}/.build/gh.tar.gz -C {GH_PREFIX}",
                f"rm -rf {GH_PREFIX}/.build",
                f"chmod -R a+rX,go-w {GH_PREFIX}",
                f"test -f {GH_PREFIX}/LICENSE",
                f"GH_NO_UPDATE_NOTIFIER=1 {GH_BIN}/gh --version | grep -F 'gh version {version} '",
            ]
        )
        return ComponentBuildRecipe((("sh", "-ec", command),), (GH_PREFIX,))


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
            "id": "gh",
            "adapter": "ancillary",
            "configuration": {},
            "persistence": {
                "home": "required",
                "xdg": "home-relative",
                "state_slots": [
                    {
                        "name": "config",
                        "container_path": GH_CONFIG_DIR,
                        "kind": "durable",
                        "sensitivity": "credentials",
                        "default_scope": "checkout",
                        "storage": "directory",
                        "concurrent": False,
                        "owner": "runtime-user",
                        "permissions": "0700",
                        "reconstructable": False,
                        "deletion_effect": (
                            "Removes GitHub CLI configuration and saved authentication "
                            "state for this checkout."
                        ),
                        "home_overlay": True,
                    }
                ],
            },
        },
    }


DEFINITION: ComponentDefinition = GhComponent()
