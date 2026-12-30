"""Unit tests of ``devcapsule.container_runtime.components.vscode``: the VS Code-family launch command."""

from __future__ import annotations

import pytest

from devcapsule.components import ComponentDefinition
from devcapsule.components.grok_build import DEFINITION as GROK_BUILD
from devcapsule.components.vscode import DEFINITION as VSCODE
from devcapsule.container_runtime.components.vscode import plan
from devcapsule.container_runtime.contract import Identity, RuntimePlan


@pytest.mark.parametrize(("definition", "binary"), [
    (VSCODE, "/opt/vscode/code"),
    (GROK_BUILD, "/opt/grok-build/cursor"),
])
def test_launch_opens_the_project_on_the_state_slots_without_the_renderer_sandbox(
    definition: ComponentDefinition, binary: str,
) -> None:
    """The command is the installation's foreground binary, the two slot directories, ``--no-sandbox`` and the project."""
    runtime = RuntimePlan.for_component(
        definition.runtime_template(), project_path="/workspace/project",
        home="/home/devcapsule", identity=Identity(1000, 1000),
    )

    assert plan(runtime).command == (
        binary,
        "--user-data-dir=/ide-user-data",
        "--extensions-dir=/ide-extensions",
        "--no-sandbox",
        "/workspace/project",
    )
