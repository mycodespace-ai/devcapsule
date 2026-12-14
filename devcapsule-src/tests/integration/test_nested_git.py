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
from devcapsule.platforms import Platform
from devcapsule.resolution_matrix import MATRICES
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
    wrap_project(WrapRequest(directory=root, sources=(str(remote),), creator="https://example.test", interactive=False,
                             canonical_tool=MATRICES[Platform.current()].canonical_name))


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
        assert plan.destination == "/project-layout/code/" + str(plan.source.relative_to(tree))
        assert plan.workspace == "/project-layout/code/" + str(level.relative_to(tree))
        assert plan.alias == "/workspace/code"
    git(child, "commit", "-qam", "nested")
    for parent in (child.parent, tree / "L2", tree):
        assert git(parent, "status", "--short")
    assert git(tree, "rev-parse", ":L2") == pin


@pytest.mark.parametrize("fault", [
    "pointer", "reverse", "alternate", "quoted_alternate", "sibling_detour",
    "dangling_parent_git", "empty_parent_git", "shared_database",
    "symlink", "name", "commondir", "child",
])
def test_untrusted_git_data(tree: Path, tmp_path: Path, fault: str) -> None:
    """Reject forged pointers and dependencies that need unverified additional host paths."""
    root = tree / "L2/L3"
    db = Path(git(root, "rev-parse", "--absolute-git-dir"))
    if fault == "pointer":
        (root / ".git").write_text("gitdir: ../../.git\n")
    elif fault == "reverse":
        git(root, "config", "core.worktree", str(root))
    elif fault == "alternate":
        (db / "objects/info/alternates").write_text("/some/other/objects\n")
    elif fault == "quoted_alternate":
        # Git C-unquotes lines starting with '"'; a dummy matching local path must not fool admission.
        (db / 'objects/"/outside/objects"').mkdir(parents=True)
        (db / "objects/info/alternates").write_text('"/outside/objects"\n')
    elif fault == "sibling_detour":
        (tree / "unmounted_sibling").mkdir()
        (root / ".git").write_text(f"gitdir: ../../unmounted_sibling/../{db.relative_to(tree)}\n")
    elif fault == "dangling_parent_git":
        shutil.rmtree(root / "L4")
        pin = git(root, "rev-parse", "HEAD")
        git(tree, "rm", "-rf", "--cached", "-q", "L2")
        git(tree, "update-index", "--add", "--cacheinfo", f"160000,{pin},L2/L3")
        (tree / ".gitmodules").write_text('[submodule "forged"]\n\tpath = L2/L3\n\turl = https://example.test/forged.git\n')
        forged_db = tree / ".git/modules/forged"
        shutil.copytree(db, forged_db)
        (root / ".git").write_text("gitdir: ../../.git/modules/forged\n")
        git(tree, "config", "--file", str(forged_db / "config"), "core.worktree", "../../../L2/L3")
        (tree / "L2/.git").unlink()
        (tree / "L2/.git").symlink_to(tmp_path / "missing-target")
    elif fault == "empty_parent_git":
        shutil.rmtree(root / "L4")
        pin = git(root, "rev-parse", "HEAD")
        git(tree, "rm", "-rf", "--cached", "-q", "L2")
        git(tree, "update-index", "--add", "--cacheinfo", f"160000,{pin},L2/L3")
        (tree / "L2/.gitmodules").write_text('[submodule "forged"]\n\tpath = L3\n\turl = https://example.test/forged.git\n')
        (tree / "L2/.git").unlink()
        forged_db = tree / "L2/.git/modules/forged"
        shutil.copytree(db, forged_db)
        (root / ".git").write_text("gitdir: ../.git/modules/forged\n")
        git(root, "config", "--file", str(forged_db / "config"), "core.worktree", "../../../L3")
    elif fault == "shared_database":
        # A standalone root with core.worktree pointing to a tracked child would share one database across two trees.
        standalone = seed(tmp_path / "standalone")
        sub = standalone / "sub"
        sub.mkdir()
        (sub / ".git").write_text("gitdir: ../.git\n")
        git(standalone, "update-index", "--add", "--cacheinfo", "160000," + git(standalone, "rev-parse", "HEAD") + ",sub")
        git(standalone, "config", "--file", str(standalone / ".git/config"), "core.worktree", "sub")
        root = standalone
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


def test_runtime_and_launch_context_keep_the_original_path(tree: Path) -> None:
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
    runtime = project_runtime_plan(selected, parse_locked_environment(selected.lock), project_mount=plan.project_path)
    captured = LaunchConfiguration.capture(selected, "test", runtime_root=plan.project_path)
    assert runtime.project_path == captured.document["runtime-root"] == saved == plan.alias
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
    link = tmp_path / plan.project_path.lstrip("/")
    link.parent.mkdir()
    link.symlink_to(work, target_is_directory=True)
    assert git(link, "rev-parse", "--absolute-git-dir") == str(database)
    assert git(link / "L4", "status", "--short") == ""
    assert git(work, "status", "--short") == ""
    git(work / "L4", "submodule", "add", str(seed(tmp_path / "L5")), "L5")
    git(work / "L4", "commit", "-qm", "add L5")
    assert git(work / "L4/L5", "status", "--short") == ""
    assert "L4" in git(work, "status", "--short")
    assert git(tree, "status", "--short") == ""


def test_suggestion_isolates_child_origin_from_parent_and_symlinks(raw: Path, tmp_path: Path) -> None:
    """Never inherit a parent origin through an incomplete child .git or follow a symlinked child .git."""
    git(raw, "remote", "add", "origin", "https://github.com/parent-owner/parent-repo.git")
    alias_parent = tmp_path / "symlinked-dir"
    alias_parent.symlink_to(raw.parent, target_is_directory=True)
    # Accessing the owner repository through an outer symlinked directory still suggests the child's own origin.
    alias_out = StringIO()
    assert offer_gitlink_migration(alias_parent / raw.name, tmp_path / "one.checkout.toml", Dialogue(StringIO("4\n"), alias_out, True))
    assert "https://github.com/org/repo.git" in alias_out.getvalue()

    # Replace child/.git with a symlink to another repository: suggestion must be empty.
    decoy = seed(tmp_path / "decoy")
    git(decoy, "remote", "add", "origin", "https://github.com/decoy-owner/decoy-repo.git")
    shutil.rmtree(raw / "site/.git")
    (raw / "site/.git").symlink_to(decoy / ".git", target_is_directory=True)
    _, symlink_out = offer(raw, "1\n")
    assert "decoy-owner" not in symlink_out and "parent-owner" not in symlink_out

    # Replace child/.git with an empty directory: Git must not fall through to the parent repository's origin.
    (raw / "site/.git").unlink()
    (raw / "site/.git").mkdir()
    _, empty_out = offer(raw, "1\n")
    assert "parent-owner" not in empty_out


def test_conflicted_pin_and_malformed_gitmodules_defer_cleanly(raw: Path) -> None:
    """Unmerged index conflicts and pathless .gitmodules subsections defer without writing exceptions."""
    pin = git(raw, "rev-parse", ":site")
    other_pin = git(raw, "rev-parse", "HEAD")
    index_lines = f"160000 {pin} 1\tsite\n160000 {other_pin} 2\tsite\n160000 {pin} 3\tsite\n"
    subprocess.run(["git", "-C", str(raw), "update-index", "--index-info"], input=index_lines, text=True, check=True)
    ok, conflict_out = offer(raw, "2\nlocal\n")
    assert ok and "conflict" in conflict_out
    assert not sidecar(raw.parent / "one.checkout.toml").exists()

    # Restore stage-0 pin and test malformed pathless .gitmodules subsection.
    git(raw, "read-tree", "HEAD")
    mapping = raw / ".gitmodules"
    mapping.write_text('[submodule "site"]\n\tbranch = main\n')
    git(raw, "add", ".gitmodules")
    git(raw, "commit", "-qm", "pathless subsection")
    ok, malformed_out = offer(raw, "1\nhttps://github.com/org/repo.git\ny\n")
    assert ok and "deferred" in malformed_out


def test_registered_missing_url_reprompts_and_cancel_summarizes_kept_edits(raw: Path) -> None:
    """Choosing keep on a URL-less registration re-prompts, and cancel lists already-applied repairs."""
    pin = git(raw, "rev-parse", ":site")
    git(raw, "update-index", "--add", "--cacheinfo", f"160000,{pin},zzz")
    mapping = raw / ".gitmodules"
    mapping.write_text('[submodule "site"]\n\tpath = site\n')
    git(raw, "add", ".gitmodules")
    git(raw, "commit", "-qm", "two links")
    ok, output = offer(raw, "2\n1\n\ny\n5\n")
    assert not ok
    assert "Repair it or defer" in output
    assert f"pin {pin[:12]} stays unchanged" in output
    assert "Confirmed changes kept: site (.gitmodules)." in output
    assert git(raw, "config", "-f", ".gitmodules", "submodule.site.url") == "https://github.com/org/repo.git"


def test_per_item_refusal_continues_to_remaining_gitlinks(raw: Path) -> None:
    """A staged pin on the first gitlink defers only that item and still offers the second."""
    pin = git(raw, "rev-parse", ":site")
    git(raw, "update-index", "--add", "--cacheinfo", f"160000,{pin},aaa")
    git(raw, "commit", "-qm", "add aaa")
    # Stage a pin change on 'aaa' while leaving 'site' clean.
    git(raw, "update-index", "--cacheinfo", "160000," + git(raw, "rev-parse", "HEAD") + ",aaa")
    ok, output = offer(raw, "1\nhttps://github.com/org/aaa.git\ny\n1\n\ny\n")
    assert ok
    assert "deferred for aaa" in output
    assert git(raw, "config", "-f", ".gitmodules", "submodule.site.url") == "https://github.com/org/repo.git"


def test_external_daemon_translates_both_nested_binds_and_refuses_delimiters(tree: Path) -> None:
    """Containerized launches translate both binds and refuse unmounted metadata or host delimiters."""
    from devcapsule.host_daemon import HostDaemonError, translate_bind_sources
    from devcapsule.recursive_dogfood import ContainerInspection, Mount

    root = tree / "L2/L3"
    plan = inspect_project(root, "/workspace/code", "code")
    assert plan is not None
    args = [
        "--mount", f"type=bind,src={root},dst={plan.workspace}",
        "--mount", f"type=bind,src={plan.source},dst={plan.destination},bind-recursive=disabled",
    ]
    outer = ContainerInspection(
        identity="outer-id", name="outer", image="img", source_revision=None, network_mode="bridge",
        mounts=(Mount(source="/host/wrapper", destination=str(tree), kind="bind", writable=True),),
        upper_directory=None,
    )
    translated = translate_bind_sources(args, outer)
    assert translated == [
        "--mount", f"type=bind,src=/host/wrapper/L2/L3,dst={plan.workspace}",
        "--mount", f"type=bind,src=/host/wrapper/{plan.source.relative_to(tree)},dst={plan.destination},bind-recursive=disabled",
    ]

    # If the outer capsule only mounted L2/L3 without the Git database, translation fails closed.
    partial = ContainerInspection(
        identity="outer-id", name="outer", image="img", source_revision=None, network_mode="bridge",
        mounts=(Mount(source="/host/wrapper/L2/L3", destination=str(root), kind="bind", writable=True),),
        upper_directory=None,
    )
    with pytest.raises(HostDaemonError, match="not backed by any mount"):
        translate_bind_sources(args, partial)

    # If the translated host path contains a comma, translation refuses before Docker parses fields.
    comma_host = ContainerInspection(
        identity="outer-id", name="outer", image="img", source_revision=None, network_mode="bridge",
        mounts=(Mount(source="/host/bad,dir", destination=str(tree), kind="bind", writable=True),),
        upper_directory=None,
    )
    with pytest.raises(HostDaemonError, match="delimiter"):
        translate_bind_sources(args, comma_host)
