"""The mount geometry is independent of the host filesystem."""
from pathlib import Path

import pytest

from devcapsule.configuration.file_formats import ProjectConfigurationError
from devcapsule.git_mounts import GitMount, check_bind_path, translate

W = Path("/host/tree/vendor/lib/src")
G = Path("/host/tree/.git/modules/other/modules/source")


@pytest.mark.parametrize("configured,anchor,alias", [
    ("/workspace/code", "/project-layout/code", "/workspace/code"),
    ("/workspace/123456789abc-old_name", "/project-layout/123456789abc-old_name", "/workspace/123456789abc-old_name"),
    ("/projects/vendor/lib/src", "/projects", None),
    ("/workspace/vendor/lib/src", "/workspace", None),
])
def test_native_offsets(configured: str, anchor: str, alias: str | None) -> None:
    """Reserve the default or historical name for a link and keep custom mounts exact."""
    plan = translate(W, G, configured, "code")
    assert plan == GitMount(
        anchor + "/vendor/lib/src", G, anchor + "/.git/modules/other/modules/source", alias
    )
    assert plan.project_path == configured


@pytest.mark.parametrize("configured", ["/custom", "/vendor/lib/src", "/home/vendor/lib/src",
                                        "/a,b/vendor/lib/src", '/a"b/vendor/lib/src', "/a\nb/vendor/lib/src"])
def test_custom_conflict(configured: str) -> None:
    """Reject custom paths that lose the reverse reference or a Docker field boundary."""
    with pytest.raises(ProjectConfigurationError):
        translate(W, G, configured, "code")


@pytest.mark.parametrize("root,database", [
    (Path("/host/tree"), Path("/host/tree/.git")),
    (Path("/host/tree/.git/work"), Path("/host/tree/.git")),
])
def test_disjoint_leaves_required_for_second_bind(root: Path, database: Path) -> None:
    """A second bind is refused whenever one path already contains the other."""
    with pytest.raises(ProjectConfigurationError, match="disjoint"):
        translate(root, database, "/workspace/code", "code")


@pytest.mark.parametrize("bad_path", ["/host/a,b", '/host/a"b', "/host/a\nb", "/host/a\x00b"])
def test_bind_path_delimiters_refused(bad_path: str) -> None:
    """Docker mount delimiters and control characters are rejected before formatting."""
    with pytest.raises(ProjectConfigurationError, match="Docker bind"):
        check_bind_path(bad_path)
