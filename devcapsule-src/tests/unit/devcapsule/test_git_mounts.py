"""The mount geometry is independent of the host filesystem."""
from pathlib import Path

import pytest

from devcapsule.configuration.file_formats import ProjectConfigurationError
from devcapsule.git_mounts import GitMount, translate

W = Path("/host/tree/vendor/lib/src")
G = Path("/host/tree/.git/modules/other/modules/source")


@pytest.mark.parametrize("configured,anchor", [
    ("/workspace/code", "/workspace/code"),
    ("/workspace/123456789abc-old_name", "/workspace/123456789abc-old_name"),
    ("/projects/vendor/lib/src", "/projects"),
])
def test_native_offsets(configured: str, anchor: str) -> None:
    """A default anchors both leaves and an explicit destination remains exact."""
    assert translate(W, G, configured, "code") == GitMount(
        anchor + "/vendor/lib/src", G, anchor + "/.git/modules/other/modules/source"
    )


@pytest.mark.parametrize("configured", ["/custom", "/vendor/lib/src", "/home/vendor/lib/src",
                                        "/a,b/vendor/lib/src", '/a"b/vendor/lib/src', "/a\nb/vendor/lib/src"])
def test_custom_conflict(configured: str) -> None:
    """Reject custom paths that lose the reverse reference or a Docker field boundary."""
    with pytest.raises(ProjectConfigurationError):
        translate(W, G, configured, "code")
