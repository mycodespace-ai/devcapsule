"""Eclipse's launch command uses the declared workspace and installation."""

import pytest

from devcapsule.components.eclipse import DEFINITION
from devcapsule.container_runtime.components.eclipse import plan
from devcapsule.container_runtime.contract import Identity, RuntimePlan, RuntimePlanError


def runtime() -> RuntimePlan:
    return RuntimePlan.for_component(
        DEFINITION.runtime_template(), project_path="/workspace/project",
        home="/home/developer", identity=Identity(1000, 1000),
    )


def test_launch_uses_the_dedicated_workspace() -> None:
    """Eclipse opens its workspace without importing the project into it."""
    assert plan(runtime()).command == ("/opt/eclipse/eclipse", "-data", "/ide-workspace")


@pytest.mark.parametrize("field,value,message", [
    ("workspace_slot", "absent", "declared state slot"),
    ("workspace_slot", None, "one-line string"),
    ("installation_path", "relative", "must be absolute"),
    ("launcher", "/bin/other", "must be relative"),
    ("launcher", "../other", "must be relative"),
    ("launcher", "eclipse\nother", "one-line string"),
])
def test_malformed_launch_configuration(field: str, value: str | None, message: str) -> None:
    """Reject undeclared workspaces, unsafe launchers and relative installation paths."""
    document = runtime().to_mapping()
    component = document["component"]
    assert isinstance(component, dict)
    component["configuration"][field] = value
    invalid = RuntimePlan.from_mapping(document)
    with pytest.raises(RuntimePlanError, match=message):
        plan(invalid)
