"""Optional GitHub CLI (``gh``) component installed offline under ``/opt/gh``.

Public operations: ``GhComponent`` implements the component contract;
``DEFINITION`` is the catalog entry. The component installs the official MIT-
licensed GitHub CLI tarball (preserving ``/opt/gh/LICENSE`` beside
``/opt/gh/bin/gh``). Host ``~/.config/gh`` is never mounted by default:
configuration and file-backed login state stay in a checkout-scoped mode-``0700``
state slot exposed through ``GH_CONFIG_DIR``, and an optional personal access
token may be explicitly bound through ``GH_TOKEN``.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
import re
from typing import Any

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
from devcapsule.components.gh_release import PLATFORMS, is_download_url, is_release_version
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
        template = ComponentRuntimeTemplate.from_mapping(_runtime_template_mapping())
        environment = dict(_RUNTIME_ENVIRONMENT)
        environment.update(resolved_state_environment(template, self.state_environment()))
        return replace(template, component=replace(template.component, environment=environment))

    def locked_artifacts(
        self, metadata: Mapping[str, object], platform: str
    ) -> tuple[LockedArtifactDeclaration, ...]:
        version = metadata.get("version")
        if (
            platform not in PLATFORMS
            or metadata.get("platform") != platform
            or not is_release_version(version)
            or metadata.get("delivery-policy") != "local-materialization"
            or metadata.get("build-recipe") != GH_RECIPE
        ):
            raise CliError(
                "GitHub CLI requires its reviewed archive pin for the selected platform."
            )
        url = metadata.get("url")
        sha256 = metadata.get("sha256")
        if (
            not is_download_url(url)
            or not url.endswith(".tar.gz")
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
        if not is_release_version(version) or platform not in PLATFORMS:
            raise CliError("Unsupported GitHub CLI archive recipe.")
        archive_root = f"gh_{version}_{platform.replace('-', '_')}"
        # Each Dockerfile RUN must occupy one physical line.
        command = ("python3", "-c", f"exec({_INSTALL_ARCHIVE!r})", GH_PREFIX, archive_root, version)
        return ComponentBuildRecipe((command,), (GH_PREFIX,))


# This program runs inside the offline contribution stage on the Python 3.12 base.
_INSTALL_ARCHIVE = """\
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile

prefix, archive_root, version = sys.argv[1:]
root = Path(prefix)
staging = root / ".build"
os.umask(0o022)
root.chmod(0o755)
with tarfile.open(staging / "gh.tar.gz", "r:gz") as archive:
    for member in archive:
        path = Path(member.name).relative_to(archive_root)
        if ".." in path.parts or path.parts[:1] == (".build",):
            raise ValueError(f"Unsafe GitHub CLI archive path: {member.name}")
        target = root / path
        if member.isdir():
            target.mkdir(parents=True, exist_ok=True)
        elif member.isreg():
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.extractfile(member) as source, target.open("xb") as output:
                shutil.copyfileobj(source, output)
            target.chmod(0o755 if path == Path("bin/gh") else 0o644)
        else:
            raise ValueError(f"Unsupported GitHub CLI archive entry: {member.name}")

if not (root / "LICENSE").is_file() or not (root / "LICENSE").stat().st_size:
    raise ValueError("Missing or empty GitHub CLI license")
output = subprocess.check_output(
    [root / "bin/gh", "--version"],
    env={"GH_NO_UPDATE_NOTIFIER": "1", "GH_CONFIG_DIR": str(staging)},
)
if not output.startswith(f"gh version {version} ".encode()):
    raise ValueError("Installed GitHub CLI version does not match the lock")
shutil.rmtree(staging)
"""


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
