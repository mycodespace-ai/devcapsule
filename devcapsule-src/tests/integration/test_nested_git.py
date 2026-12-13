"""Real Git fixtures for launch admission, migration and the recursive wrap contract."""
from io import StringIO
from pathlib import Path
import shutil
import subprocess
import tomllib

import pytest

from devcapsule.commands._gitlinks import Dialogue, offer_gitlink_migration
from devcapsule.configuration.file_formats import ProjectConfigurationError
from devcapsule.configuration.rawlinks import sidecar
from devcapsule.git_mounts import inspect_project
from devcapsule.wrap import WrapRequest, wrap_project

pytestmark = pytest.mark.integration


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True, text=True).stdout.strip()


@pytest.fixture(autouse=True)
def isolated(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for key, value in {
        "HOME": str(tmp_path), "XDG_DATA_HOME": str(tmp_path / "data"), "XDG_CONFIG_HOME": str(tmp_path / "config"),
        "GIT_ALLOW_PROTOCOL": "file", "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "test",
        "GIT_COMMITTER_NAME": "test", "GIT_AUTHOR_EMAIL": "test@example.invalid", "GIT_COMMITTER_EMAIL": "test@example.invalid",
    }.items():
        monkeypatch.setenv(key, value)


def seed(root: Path) -> Path:
    root.mkdir()
    git(root, "init", "-q")
    (root / "marker").write_text(root.name)
    git(root, "add", "marker")
    git(root, "commit", "-qm", "seed")
    return root


def wrap(root: Path, remote: Path) -> None:
    wrap_project(WrapRequest(directory=root, url=str(remote), creator="https://example.test", interactive=False))


@pytest.fixture
def tree(tmp_path: Path) -> Path:
    source = seed(tmp_path / "L4")
    for name in ("L3", "L2"):
        parent = seed(tmp_path / name)
        git(parent, "submodule", "add", "--name", "alt-" + source.name, str(source), source.name)
        git(parent, "commit", "-qam", "child")
        source = parent
    wrapper = seed(tmp_path / "wrapper")
    wrap(wrapper, source)
    git(wrapper, "add", "-A")
    git(wrapper, "commit", "-qm", "wrap")
    git(tmp_path, "clone", "-q", "--recurse-submodules", str(wrapper), "L1")
    return tmp_path / "L1"


def test_clone_rerun_and_geometry(tree: Path, tmp_path: Path) -> None:
    """Real clones, registered names and descendants still work after clean and dirty reruns."""
    child = tree / "L2/L3/L4"
    pin = git(tree, "rev-parse", ":L2")
    wrap(tree, tmp_path / "L2")
    assert git(tree, "status", "--short") == ""
    (child / "marker").write_text("dirty")
    wrap(tree, tmp_path / "L2")
    assert git(tree, "rev-parse", ":L2") == pin
    assert git(child, "diff", "--name-only") == "marker"
    assert inspect_project(tree, "/workspace/code", "code") is None
    for level in (tree / "L2", child.parent, child):
        plan = inspect_project(level, "/workspace/code", "code")
        assert plan is not None
        assert plan.source == Path(git(level, "rev-parse", "--absolute-git-dir"))
        assert plan.destination == "/workspace/code/" + str(plan.source.relative_to(tree))
        assert plan.workspace == "/workspace/code/" + str(level.relative_to(tree))
    git(child, "commit", "-qam", "nested")
    for parent in (child.parent, tree / "L2", tree):
        assert git(parent, "status", "--short")
    assert git(tree, "rev-parse", ":L2") == pin


@pytest.mark.parametrize("fault", ["pointer", "reverse", "alternate", "symlink", "name", "commondir", "child"])
def test_untrusted_git_data(tree: Path, fault: str) -> None:
    """Reject forged pointers and dependencies that need unverified additional host paths."""
    root = tree / "L2/L3"
    db = Path(git(root, "rev-parse", "--absolute-git-dir"))
    if fault == "pointer":
        (root / ".git").write_text("gitdir: ../../.git\n")
    elif fault == "reverse":
        git(root, "config", "core.worktree", str(root))
    elif fault == "alternate":
        (db / "objects/info/alternates").write_text("/some/other/objects\n")
    elif fault == "symlink":
        db.rename(tree / "replacement")
        db.symlink_to(tree / "replacement")
    elif fault == "name":
        mapping = root.parent / ".gitmodules"
        mapping.write_text(mapping.read_text().replace("alt-L3", "../alt-L3"))
    elif fault == "commondir":
        (db / "commondir").write_text("../..")
    else:
        (root / "L4/.git").write_text("gitdir: ../../../outside\n")
    with pytest.raises(ProjectConfigurationError):
        inspect_project(root, "/workspace/code", "code")


def test_worktree_refusal(tmp_path: Path) -> None:
    """A linked worktree must never mount its shared parent database."""
    root = seed(tmp_path / "root")
    git(root, "worktree", "add", "--detach", str(tmp_path / "linked"))
    with pytest.raises(ProjectConfigurationError, match="relative|worktree"):
        inspect_project(tmp_path / "linked", "/workspace/code", "code")


@pytest.fixture
def raw(tmp_path: Path) -> Path:
    repo = seed(tmp_path / "owner")
    child = seed(repo / "site")
    git(child, "remote", "add", "origin", "git@github.com:org/repo.git")
    git(repo, "update-index", "--add", "--cacheinfo", "160000," + git(child, "rev-parse", "HEAD") + ",site")
    (repo / ".devcapsule").mkdir()
    (repo / ".devcapsule/devcapsule.toml").write_text('devcapsule-schema-version = 2\n# Keep me\n')
    git(repo, "add", ".devcapsule")
    git(repo, "commit", "-qm", "raw")
    return repo


def offer(root: Path, answers: str, *, tty: bool = True) -> tuple[bool, str]:
    out = StringIO()
    result = offer_gitlink_migration(root, root.parent / "one.checkout.toml", Dialogue(StringIO(answers), out, tty))
    return result, out.getvalue()


def test_repair(raw: Path) -> None:
    """An edited, approved URL updates only the mapping and preserves the exact index."""
    index = git(raw, "ls-files", "-s")
    ok, output = offer(raw, "1\nhttps://github.com/published/site.git\ny\n")
    assert ok and "https://github.com/org/repo.git" in output
    assert git(raw, "config", "-f", ".gitmodules", "submodule.site.url") == "https://github.com/published/site.git"
    assert git(raw, "ls-files", "-s") == index
    assert offer(raw, "") == (True, "")


@pytest.mark.parametrize("choice", ["2", "3"])
def test_exception(raw: Path, choice: str) -> None:
    """Private and shared explanations suppress only the missing mapping question."""
    ok, output = offer(raw, choice + "\nprovisioned separately\ny\n")
    path = sidecar(raw.parent / "one.checkout.toml") if choice == "2" else raw / ".devcapsule/devcapsule.toml"
    assert ok and "Recorded site" in output
    assert tomllib.loads(path.read_text())["rawlinks"]["site"]["reason"] == "provisioned separately"
    assert offer(raw, "") == (True, "")
    assert not (raw / ".gitmodules").exists()


@pytest.mark.parametrize("answer", ["", "\n", "4\n", "5\n", "1\n\nn\n", "1\n\n", "invalid\n4\n"])
def test_defer(raw: Path, answer: str) -> None:
    """Only explicit cancellation blocks launch. Declining a preview never creates a file."""
    assert offer(raw, answer)[0] == (answer != "5\n")
    assert not (raw / ".gitmodules").exists()


def test_batch_and_dirty_mapping(raw: Path) -> None:
    """Batch warns without reading answers, and a dirty mapping is left alone."""
    assert "Warning" in offer(raw, "1\n\ny\n", tty=False)[1]
    mapping = raw / ".gitmodules"
    assert not mapping.exists()
    mapping.write_text("# local edit\n")
    assert "deferred" in offer(raw, "1\n\ny\n")[1]
    assert mapping.read_text() == "# local edit\n"


def test_missing_child_and_private_origin(raw: Path) -> None:
    """Private URLs stay hidden, and the user can supply a URL even without the child."""
    git(raw / "site", "remote", "set-url", "origin", "https://token@private.example.test/secret")
    assert "token" not in offer(raw, "1\n")[1]
    shutil.rmtree(raw / "site")
    assert "Restored" in offer(raw, "1\nhttps://example.test/project.git\ny\n")[1]


def test_runtime_and_launch_context_use_the_same_leaf(tree: Path) -> None:
    """The runtime and in-capsule configuration must agree without changing stored identity."""
    from devcapsule.commands._run_flow import RunFlags, prepare_launch
    from devcapsule.configuration.operations import ProvidedAnswer, InitializeRequest, initialize_project
    from devcapsule.materialization import parse_locked_environment
    from devcapsule.project_runtime_plan import project_runtime_plan
    from devcapsule.runtime_configuration import LaunchConfiguration

    root = tree / "L2/L3"
    initialize_project(InitializeRequest(directory=root, creator="mailto:owner@example.test", require=("node",),
                                         ide="xfce4-terminal", interactive=False,
                                         answers=(ProvidedAnswer("authorize", "base-image", "default"),)))
    selected = prepare_launch(root, RunFlags(), interactive=False, check_display=False).selected
    saved = selected.resolution["runtime"]["project-mount"]
    plan = inspect_project(root, saved, selected.manifest["project"]["slug"])
    assert plan is not None
    runtime = project_runtime_plan(selected, parse_locked_environment(selected.lock), project_mount=plan.workspace)
    captured = LaunchConfiguration.capture(selected, "test", runtime_root=plan.workspace)
    assert runtime.project_path == captured.document["runtime-root"] == saved + "/L2/L3"
    assert selected.resolution["runtime"]["project-mount"] == saved
    assert captured.document["launcher-root"] == str(root)


def test_registered_missing_url_is_completed_in_place(raw: Path) -> None:
    """A missing URL is repaired in the original subsection without a duplicate."""
    mapping = raw / ".gitmodules"
    mapping.write_text('# preserved\n[submodule "different"]\n path = site\n')
    git(raw, "add", ".gitmodules")
    git(raw, "commit", "-qm", "registration without URL")
    assert "Restored" in offer(raw, "1\n\ny\n")[1]
    assert mapping.read_text().startswith("# preserved")
    assert git(raw, "config", "-f", ".gitmodules", "submodule.different.url") == "https://github.com/org/repo.git"


def test_repair_refuses_staged_pin(raw: Path) -> None:
    """A concurrent pin edit cannot be endorsed through the mapping prompt."""
    git(raw, "update-index", "--cacheinfo", "160000," + git(raw, "rev-parse", "HEAD") + ",site")
    assert "deferred" in offer(raw, "1\n\ny\n")[1]
    assert not (raw / ".gitmodules").exists()


def test_shared_exception_preserves_old_manifest(raw: Path) -> None:
    """An old schema can defer or use a private exception without a manifest migration."""
    manifest = raw / ".devcapsule/devcapsule.toml"
    original = "devcapsule-schema-version = 1\n"
    manifest.write_text(original)
    assert "schema 2" in offer(raw, "3\nprivate archive\ny\n")[1]
    assert manifest.read_text() == original


def test_multiple_repairs_and_defer_all(raw: Path) -> None:
    """Subsequent approvals build on the earlier edit, including paths with spaces."""
    git(raw, "update-index", "--add", "--cacheinfo", "160000," + git(raw, "rev-parse", ":site") + ",other site")
    git(raw, "commit", "-qm", "second pin")
    before = git(raw, "ls-files", "-s")
    assert "Defer all 2" in offer(raw, "6\n")[1]
    assert not (raw / ".gitmodules").exists()
    assert offer(raw, "1\nhttps://example.test/other\ny\n1\n\ny\n")[1].count("Restored") == 2
    assert git(raw, "config", "-f", ".gitmodules", "submodule.other site.path") == "other site"
    assert git(raw, "ls-files", "-s") == before
    assert offer(raw, "") == (True, "")


def test_concurrent_staging_during_preview(raw: Path) -> None:
    """Reject a changed index even if the working file is identical to the preview input."""
    class StageOnConfirmation(StringIO):
        def readline(self, *args):
            line = super().readline(*args)
            if line == "y\n":
                mapping = raw / ".gitmodules"
                mapping.write_text("# staged during review\n")
                git(raw, "add", ".gitmodules")
                mapping.unlink()
            return line

    out = StringIO()
    assert offer_gitlink_migration(raw, raw.parent / "one.checkout.toml", Dialogue(StageOnConfirmation("1\n\ny\n"), out, True))
    assert "deferred" in out.getvalue()
    assert not (raw / ".gitmodules").exists()
    assert git(raw, "show", ":.gitmodules") == "# staged during review"


def test_only_two_relocated_leaves_are_needed(tree: Path, tmp_path: Path) -> None:
    """Exercise Git in isolation from parent worktrees and databases with a new nested submodule."""
    root = tree / "L2/L3"
    plan = inspect_project(root, "/workspace/code", "code")
    assert plan is not None
    work = tmp_path / plan.workspace.lstrip("/")
    database = tmp_path / plan.destination.lstrip("/")
    shutil.copytree(root, work)
    shutil.copytree(plan.source, database)
    assert git(work, "status", "--short") == ""
    git(work / "L4", "submodule", "add", str(seed(tmp_path / "L5")), "L5")
    git(work / "L4", "commit", "-qm", "add L5")
    assert git(work / "L4/L5", "status", "--short") == ""
    assert "L4" in git(work, "status", "--short")
    assert git(tree, "status", "--short") == ""
