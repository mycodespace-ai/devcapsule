"""Persistence of the Eclipse workspace."""

from devcapsule.components.eclipse import DEFINITION


def test_eclipse_requires_a_home_and_exclusive_workspace() -> None:
    """The shared installation keeps per-user configuration and an exclusive workspace."""
    persistence = DEFINITION.runtime_template().persistence
    assert persistence.home == "required"
    workspace, = persistence.state_slots
    assert workspace.name == "workspace"
    assert not workspace.concurrent
