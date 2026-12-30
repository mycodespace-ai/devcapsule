"""Grok Build desktop app (Agents Window) component interface.

Grok Build Desktop is proprietary software acquired directly on the user's
machine during local materialization and never redistributed in published
DevCapsule images. Runtime planning reuses the generic ``vscode`` adapter and
state-slot contract shared with VSCodium and Visual Studio Code.
"""

from __future__ import annotations

from collections.abc import Mapping

from devcapsule.compat import CliError
from devcapsule.components import (
    AcquisitionContract,
    ComponentDefinition,
    LockedArtifactDeclaration,
    SecretInputDeclaration,
    StateEnvironmentDeclaration,
)
from devcapsule.components.grok_build_discovery import (
    PLATFORM_SLUGS,
    GrokBuildDiscovery,
    read_json,
)
from devcapsule.components.grok_build_pin import (
    GROK_BUILD_AUTHORIZATION,
    GROK_BUILD_TERMS_URL,
)
from devcapsule.components.grok_discovery import is_https_download_url, is_sha256_digest
from devcapsule.container_runtime.contract import ComponentRuntimeTemplate


__all__ = [
    "DEFINITION",
    "GROK_BUILD_CURSOR_HOME",
    "GROK_BUILD_INSTALLATION_PATH",
    "GrokBuildComponent",
    "logical_state_slots",
    "runtime_template",
]

GROK_BUILD_INSTALLATION_PATH = "/opt/grok-build"
GROK_BUILD_CURSOR_HOME = "/home/devcapsule/.cursor"


class GrokBuildComponent(ComponentDefinition):
    """User-acquired Grok Build desktop app (Agents Window) interactive surface."""

    def discovery_channel(self) -> GrokBuildDiscovery:
        return GrokBuildDiscovery(read_json)

    def channel_omission_reason(self) -> str:
        return "IDE upgrades are outside the component-upgrade slice."

    @property
    def id(self) -> str:
        return "grok-build"

    @property
    def capability(self) -> str:
        return "grok-build-ide"

    def acquisition(self) -> AcquisitionContract:
        return AcquisitionContract(
            authorization=GROK_BUILD_AUTHORIZATION,
            terms_url=GROK_BUILD_TERMS_URL,
            display_name="Grok Build (Agents Window)",
            vendor="Cursor",
        )

    def runtime_template(self) -> ComponentRuntimeTemplate:
        return _runtime_template()

    def state_environment(self) -> tuple[StateEnvironmentDeclaration, ...]:
        return ()

    def secret_inputs(self) -> tuple[SecretInputDeclaration, ...]:
        return ()

    def locked_artifacts(
        self, metadata: Mapping[str, object], platform: str
    ) -> tuple[LockedArtifactDeclaration, ...]:
        if platform not in PLATFORM_SLUGS:
            raise CliError(f"components.grok-build does not support platform {platform!r}.")
        if metadata.get("delivery-policy") != "local-materialization":
            raise CliError(
                "components.grok-build.delivery-policy must be 'local-materialization'."
            )
        if metadata.get("acquisition-authorization") != GROK_BUILD_AUTHORIZATION:
            raise CliError(
                "components.grok-build.acquisition-authorization must be "
                f"{GROK_BUILD_AUTHORIZATION!r}."
            )
        if metadata.get("terms-url") != GROK_BUILD_TERMS_URL:
            raise CliError(
                f"components.grok-build.terms-url must be {GROK_BUILD_TERMS_URL!r}."
            )
        _token(metadata.get("version"), "components.grok-build.version")
        if not is_https_download_url(metadata.get("url")):
            raise CliError("components.grok-build.url must be a clean HTTPS download URL.")
        if not is_sha256_digest(metadata.get("sha256")):
            raise CliError(
                "components.grok-build.sha256 must be a 64-character hex SHA-256 digest."
            )
        # Interactive surfaces materialize as a whole installation directory
        # under /opt/grok-build via SURFACE_MATERIALIZATIONS.
        return ()


def runtime_template() -> ComponentRuntimeTemplate:
    return DEFINITION.runtime_template()


def _runtime_template() -> ComponentRuntimeTemplate:
    return ComponentRuntimeTemplate.from_mapping(
        {
            "version": 1,
            "component": {
                "id": "grok-build",
                "adapter": "vscode",
                "configuration": {
                    "installation_path": GROK_BUILD_INSTALLATION_PATH,
                    # The Electron binary at /opt/grok-build/cursor stays in the
                    # session's foreground; bin/grok-build invokes the CLI wrapper
                    # with ELECTRON_RUN_AS_NODE=1 and exits immediately.
                    "launcher": "cursor",
                    # A capsule has no Secret Service, so Chromium cannot find a
                    # keyring and the editor stops at a dialog. ``basic`` selects
                    # Chromium's built-in store: the sign-in survives a restart, but
                    # its encryption is obfuscation with a key fixed in Chromium.
                    "additional_arguments": ["--no-sandbox", "--password-store=basic"],
                    "shared-memory-size": "640m",
                    "state_slot_mapping": {
                        "user-data": "user-data",
                        "extensions": "extensions",
                    },
                },
                "environment": {
                    # Suppress the interactive WSL prompt if bin/grok-build is
                    # invoked from an integrated or headless shell on WSL2.
                    "DONT_PROMPT_WSL_INSTALL": "1",
                },
                "persistence": {
                    "home": "required",
                    "xdg": "home-relative",
                    "state_slots": [
                        _slot(
                            "user-data",
                            "/ide-user-data",
                            kind="durable",
                            # The application needs a sign-in. The basic password
                            # store only obfuscates it, so the session kept here is
                            # readable by anything that can read the slot.
                            sensitivity="credentials",
                            reconstructable=False,
                            deletion_effect=(
                                "Removes the sign-in, editor settings, keybindings, "
                                "snippets, and per-workspace state."
                            ),
                        ),
                        _slot(
                            "extensions",
                            "/ide-extensions",
                            kind="durable",
                            sensitivity="personal",
                            reconstructable=False,
                            deletion_effect="Removes installed editor extensions.",
                        ),
                        _slot(
                            "cursor-state",
                            GROK_BUILD_CURSOR_HOME,
                            kind="durable",
                            sensitivity="credentials",
                            reconstructable=False,
                            deletion_effect=(
                                "Removes Grok Build Agents Window rules, worktrees, "
                                "and local agent state."
                            ),
                            home_overlay=True,
                        ),
                        _slot(
                            "cache",
                            "/home/devcapsule/.cache",
                            kind="cache",
                            sensitivity="ordinary",
                            reconstructable=True,
                            deletion_effect="Removes rebuildable user-tool caches.",
                            home_overlay=True,
                        ),
                    ],
                },
            },
        }
    )


def logical_state_slots() -> tuple[str, ...]:
    template = runtime_template()
    return tuple(template.logical_slot_name(slot.name) for slot in template.persistence.state_slots)


def _slot(
    name: str,
    container_path: str,
    *,
    kind: str,
    sensitivity: str,
    reconstructable: bool,
    deletion_effect: str,
    home_overlay: bool = False,
) -> dict[str, object]:
    value: dict[str, object] = {
        "name": name,
        "container_path": container_path,
        "kind": kind,
        "sensitivity": sensitivity,
        "default_scope": "checkout",
        "storage": "directory",
        "concurrent": False,
        "owner": "runtime-user",
        "permissions": "0700",
        "reconstructable": reconstructable,
        "deletion_effect": deletion_effect,
    }
    if home_overlay:
        value["home_overlay"] = True
    return value


def _token(value: object, field: str) -> str:
    if not isinstance(value, str) or not value or any(
        ch.isspace() or not ch.isprintable() for ch in value
    ):
        raise CliError(f"{field} must be a non-empty string without whitespace.")
    return value


DEFINITION: ComponentDefinition = GrokBuildComponent()
