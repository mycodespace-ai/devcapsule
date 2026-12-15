"""``project wrap``: a foreign repository as a submodule, declared, explained, repeatable (work order of 2026-11-02)."""

from __future__ import annotations

from pathlib import Path
from io import StringIO
import shlex
import shutil
import subprocess

import pytest

import sys
from devcapsule.configuration.file_formats import ProjectConfigurationError
from devcapsule.configuration.storage import load_toml
from devcapsule.platforms import Platform
from devcapsule.resolution_matrix import MATRICES
from devcapsule.wrap import GUIDANCE_MARKER, WrapRequest, wrap_project

pytestmark = pytest.mark.integration


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True).stdout.strip()


@pytest.fixture(autouse=True)
def local_git(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Isolated homes, and Git allowed to clone from a local path, which it refuses by default since 2.38.1."""
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "protocol.file.allow")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "always")


def upstream(tmp_path: Path, name: str) -> str:
    """A bare repository holding one commit of a foreign project, as a URL ``wrap`` can clone."""
    work = tmp_path / "work" / name
    work.mkdir(parents=True)
    (work / "README.md").write_text(f"# {name}\n")
    (work / "gradlew").write_text("#!/bin/sh\n")
    git(work, "init", "--quiet")
    git(work, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "add", "-A")
    git(work, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "--quiet", "-m", "seed")
    bare = tmp_path / "remote" / f"{name}.git"
    git(tmp_path, "clone", "--quiet", "--bare", str(work), str(bare))
    return str(bare)


def wrapper(tmp_path: Path) -> Path:
    root = tmp_path / "frc-learning"
    root.mkdir()
    git(root, "init", "--quiet")
    return root


def request(root: Path, *sources: str, **fields) -> WrapRequest:
    fields.setdefault("require", ("java",))
    fields.setdefault("canonical_tool", MATRICES[Platform.current()].canonical_name)
    return WrapRequest(directory=root, sources=sources, creator="https://github.com/example", interactive=False, **fields)


def test_a_first_wrap_builds_the_whole_wrapper(tmp_path: Path) -> None:
    """A first wrap builds the whole wrapper."""
    url = upstream(tmp_path, "RobotCode2025Public")
    root = wrapper(tmp_path)
    report = wrap_project(request(root, url))
    text = report.render()
    assert text.startswith(f"Added the submodule RobotCode2025Public from {url}.")
    assert "Detected" not in text  # the launcher infers nothing from a foreign tree
    assert report.initialized is not None and report.initialized.required == ("java",)
    assert "Declared source RobotCode2025Public; the manifest is updated." in text
    assert "Wrote AGENTS.md." in text and "Wrote README.md." in text
    manifest = load_toml(root / ".devcapsule" / "devcapsule.toml")
    assert manifest["capabilities"] == {"required": ["java"]}
    assert manifest["sources"] == {"RobotCode2025Public": {}}
    assert "recommendations" not in manifest  # the IDE is recommended by the owner, 'config recommend ide'
    assert (root / ".devcapsule" / "devcapsule.linux-amd64.lock").is_file()
    # The submodule is registered, staged, and its Git directory stays where Git created it.
    assert git(root, "config", "-f", ".gitmodules", "submodule.RobotCode2025Public.url") == url
    assert (root / "RobotCode2025Public" / ".git").is_file()
    assert (root / ".git" / "modules" / "RobotCode2025Public" / "config").is_file()
    assert git(root / "RobotCode2025Public", "status", "--porcelain") == ""
    assert git(root, "status", "--porcelain") == "A  .gitmodules\nA  RobotCode2025Public\n?? .devcapsule/\n?? AGENTS.md\n?? README.md"
    agents = (root / "AGENTS.md").read_text()
    assert agents.startswith(GUIDANCE_MARKER + "\n")
    assert "### `RobotCode2025Public`" in agents and f"- Origin: `{url}`" in agents
    assert "- Intent: learn from it; it is read-only, nothing is pushed." in agents
    assert "JAVA_HOME" not in agents
    readme = (root / "README.md").read_text()
    assert readme.startswith(GUIDANCE_MARKER + "\n# frc-learning\n") and "git submodule update --init" in readme


def test_a_second_wrap_extends_the_manifest_and_regenerates_the_guidance(tmp_path: Path) -> None:
    """A second wrap extends the manifest and regenerates the guidance."""
    url = upstream(tmp_path, "RobotCode2025Public")
    other = upstream(tmp_path, "AdvantageKit")
    root = wrapper(tmp_path)
    wrap_project(request(root, url))
    text = wrap_project(request(root, other, upstream="https://github.com/Mechanical-Advantage/AdvantageKit")).render()
    assert "Declared source AdvantageKit; the manifest is updated." in text
    assert "Requires:" not in text  # nothing re-initialized; java was already required
    manifest = load_toml(root / ".devcapsule" / "devcapsule.toml")
    assert manifest["sources"] == {"AdvantageKit": {"upstream": "https://github.com/Mechanical-Advantage/AdvantageKit"},
                                   "RobotCode2025Public": {}}
    agents = (root / "AGENTS.md").read_text()
    assert agents.index("### `AdvantageKit`") < agents.index("### `RobotCode2025Public`")
    assert ("- Intent: change it in your fork; pull requests go to the fork's origin, never to the upstream. "
            "Upstream: `https://github.com/Mechanical-Advantage/AdvantageKit`.") in agents


def test_a_rerun_keeps_the_submodule_and_redeclares(tmp_path: Path) -> None:
    """A rerun keeps the submodule and redeclares."""
    url = upstream(tmp_path, "RobotCode2025Public")
    root = wrapper(tmp_path)
    wrap_project(request(root, url))
    text = wrap_project(request(root, url)).render()
    assert text.startswith(f"Kept the submodule RobotCode2025Public, already added from {url}.")
    assert "Redeclared source RobotCode2025Public" in text
    assert git(root, "status", "--porcelain").count("RobotCode2025Public") == 1


def test_a_source_with_nothing_named_is_declared_and_its_build_left_unsettled(tmp_path: Path) -> None:
    """A source with nothing named is declared and its build left unsettled."""
    url = upstream(tmp_path, "notes")
    root = wrapper(tmp_path)
    wrap_project(request(root, url, require=())).render()
    manifest = load_toml(root / ".devcapsule" / "devcapsule.toml")
    assert manifest["capabilities"] == {"required": []}
    assert manifest["sources"] == {"notes": {}}
    agents = (root / "AGENTS.md").read_text()
    assert "- Builds with Java" not in agents
    assert "- How this source is built, tested and run is not settled yet. Find out with the user" in agents


def test_the_owners_own_guidance_is_kept_and_named(tmp_path: Path) -> None:
    """The owners own guidance is kept and named."""
    url = upstream(tmp_path, "RobotCode2025Public")
    root = wrapper(tmp_path)
    (root / "AGENTS.md").write_text("# Mine\n")
    text = wrap_project(request(root, url)).render()
    assert "Kept your AGENTS.md; it does not carry the wrap marker. Add the wrapped sources to it yourself." in text
    assert (root / "AGENTS.md").read_text() == "# Mine\n"
    assert (root / "README.md").read_text().startswith(GUIDANCE_MARKER)


def test_refusals_name_the_remedy_before_anything_changes(tmp_path: Path) -> None:
    """Refusals name the remedy before anything changes."""
    url = upstream(tmp_path, "RobotCode2025Public")
    plain = tmp_path / "plain"
    plain.mkdir()
    with pytest.raises(ProjectConfigurationError, match="not a Git repository; 'git init' there first"):
        wrap_project(request(plain, url))
    root = wrapper(tmp_path)
    nested = root / "inside"
    nested.mkdir()
    with pytest.raises(ProjectConfigurationError, match="Wrap at the repository's top level"):
        wrap_project(request(nested, url))
    (root / "RobotCode2025Public").mkdir()
    with pytest.raises(ProjectConfigurationError, match="exists and is not a submodule added from"):
        wrap_project(request(root, url))
    with pytest.raises(ProjectConfigurationError, match="--path"):
        wrap_project(request(root, url, path="../escape"))
    assert not (root / ".devcapsule").exists() and not (root / ".gitmodules").exists()


def test_the_command_line_reaches_the_operation(tmp_path: Path) -> None:
    """The command line reaches the operation."""
    url = upstream(tmp_path, "RobotCode2025Public")
    root = wrapper(tmp_path)
    out = subprocess.run([sys.executable, "-m", "devcapsule", "project", "--path", str(root), "wrap", url, "--creator", "https://github.com/example", "--ide", "none",
                     "--upstream", "https://github.com/Mechanical-Advantage/RobotCode2025Public", "--require", "java"], capture_output=True, text=True, check=True).stdout
    for folder in (".claude", ".agents"):
        assert (root / folder / "skills/devcapsule-recorded-e2e/SKILL.md").is_file()
    assert "Declared source RobotCode2025Public; the manifest is updated." in out
    assert out.rstrip().endswith("then 'devcapsule project run' opens the capsule.")
    assert load_toml(root / ".devcapsule" / "devcapsule.toml")["sources"]["RobotCode2025Public"]["upstream"] == "https://github.com/Mechanical-Advantage/RobotCode2025Public"
    out = subprocess.run([sys.executable, "-m", "devcapsule", "project", "--path", str(root), "config", "show"], capture_output=True, text=True, check=True).stdout
    assert "source      RobotCode2025Public  no toolchain declared" in out


@pytest.mark.parametrize("missing", [False, True])
def test_registered_path_with_another_url_is_refused_without_changes(tmp_path: Path, missing: bool) -> None:
    """Registered path with another url is refused without changes."""
    url = upstream(tmp_path, "robot")
    root = wrapper(tmp_path)
    git(root, "submodule", "add", "--name", "custom-name", url, "vendor/robot")
    if missing:
        shutil.rmtree(root / "vendor/robot")
    before = (root / ".gitmodules").read_bytes()
    with pytest.raises(ProjectConfigurationError, match="registered.*different URL"):
        wrap_project(request(root, "https://example.test/other", path="vendor/robot"))
    assert (root / ".gitmodules").read_bytes() == before
    assert (root / "vendor/robot").exists() is not missing


@pytest.mark.parametrize("missing", [False, True])
def test_registered_submodule_uses_its_path_not_its_name(tmp_path: Path, missing: bool) -> None:
    """Registered submodule uses its path not its name."""
    url = upstream(tmp_path, "robot")
    root = wrapper(tmp_path)
    git(root, "submodule", "add", "--name", "custom-name", url, "vendor/robot")
    if missing:
        shutil.rmtree(root / "vendor/robot")
    wrap_project(request(root, url, path="vendor/robot"))
    assert (root / "vendor/robot/.git").is_file()
    assert git(root / "vendor/robot", "status", "--porcelain") == ""
    assert "vendor/robot" in git(root, "submodule", "status")
    assert f"- Origin: `{url}`" in (root / "AGENTS.md").read_text()


def test_wrap_at_a_symlink_to_a_linked_worktree(tmp_path: Path) -> None:
    """Wrap at a symlink to a linked worktree."""
    url = upstream(tmp_path, "robot")
    root = wrapper(tmp_path)
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "--allow-empty", "-m", "seed")
    worktree = tmp_path / "linked"
    git(root, "worktree", "add", "-b", "linked", str(worktree))
    alias = tmp_path / "alias"
    alias.symlink_to(worktree, target_is_directory=True)
    wrap_project(request(alias, url, path="vendor/robot"))
    assert git(worktree / "vendor/robot", "status", "--porcelain") == ""
    assert "vendor/robot" in git(worktree, "submodule", "status")


def test_wrap_refuses_a_path_through_a_symlink_before_git_changes(tmp_path: Path) -> None:
    """Wrap refuses a path through a symlink before git changes."""
    url = upstream(tmp_path, "robot")
    root = wrapper(tmp_path)
    outside = tmp_path / "outside"
    outside.mkdir()
    (root / "vendor").symlink_to(outside, target_is_directory=True)
    with pytest.raises(ProjectConfigurationError, match="symlink"):
        wrap_project(request(root, url, path="vendor/robot"))
    assert list(outside.iterdir()) == []
    assert not (root / ".gitmodules").exists()


def test_guidance_marker_must_be_the_whole_first_line(tmp_path: Path) -> None:
    """Guidance marker must be the whole first line."""
    url = upstream(tmp_path, "robot")
    root = wrapper(tmp_path)
    own_text = GUIDANCE_MARKER + " My own file\nKeep this.\n"
    (root / "AGENTS.md").write_text(own_text)
    report = wrap_project(request(root, url))
    assert "Kept your AGENTS.md" in report.render()
    assert (root / "AGENTS.md").read_text() == own_text


def test_interactive_eof_reports_the_submodule_left_for_a_rerun(tmp_path: Path) -> None:
    """Interactive eof reports the submodule left for a rerun."""
    from devcapsule.compat import CliError
    url = upstream(tmp_path, "robot")
    root = wrapper(tmp_path)
    with pytest.raises(CliError, match="submodule.*remains.*[Rr]erun"):
        wrap_project(WrapRequest(root, (url,), MATRICES[Platform.current()].canonical_name, interactive=True), input_stream=StringIO(""), output_stream=StringIO())
    assert (root / "robot/.git").is_file()
    assert not (root / "AGENTS.md").exists()
    report = wrap_project(request(root, url))
    assert "Kept the submodule" in report.render()


def test_partial_git_add_failure_keeps_evidence_and_reports_recovery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Partial git add failure keeps evidence and reports recovery."""
    import devcapsule.wrap as wrap
    url = upstream(tmp_path, "robot")
    root = wrapper(tmp_path)
    original = wrap._git

    def interrupted(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
        result = original(cwd, *args, check=check)
        if args[:2] == ("submodule", "add"):
            raise ProjectConfigurationError("injected failure after git added the submodule")
        return result

    monkeypatch.setattr(wrap, "_git", interrupted)
    with pytest.raises(ProjectConfigurationError, match="partial.*[Rr]erun"):
        wrap_project(request(root, url))
    assert (root / "robot/.git").is_file()
    monkeypatch.setattr(wrap, "_git", original)
    wrap_project(request(root, url))
    assert git(root / "robot", "status", "--porcelain") == ""
    assert "robot" in git(root, "submodule", "status")


@pytest.mark.parametrize("fields", [{"path": ""}, {"upstream": " "}])
def test_bad_wrap_metadata_is_refused_before_git_writes(tmp_path: Path, fields: dict[str, str]) -> None:
    """Bad wrap metadata is refused before git writes."""
    url = upstream(tmp_path, "robot")
    root = wrapper(tmp_path)
    with pytest.raises(ProjectConfigurationError):
        wrap_project(request(root, url, **fields))
    assert git(root, "status", "--porcelain") == ""
    assert not (root / "robot").exists()


def test_unregistered_partial_clone_is_left_for_inspection(tmp_path: Path) -> None:
    """Unregistered partial clone is left for inspection."""
    url = upstream(tmp_path, "robot")
    root = wrapper(tmp_path)
    git(root, "clone", url, "robot")
    (root / "robot/keep.txt").write_text("local work\n")
    with pytest.raises(ProjectConfigurationError, match="inspect any partial clone"):
        wrap_project(request(root, url))
    assert (root / "robot/keep.txt").read_text() == "local work\n"
    assert not (root / ".gitmodules").exists()


def test_wrap_adds_missing_capability_and_keeps_the_owners_ide_recommendation(tmp_path: Path) -> None:
    """Wrap adds missing capability and keeps the owners ide recommendation."""
    from devcapsule.configuration.owner_commands import recommend
    url = upstream(tmp_path, "robot")
    root = wrapper(tmp_path)
    out = subprocess.run([sys.executable, "-m", "devcapsule", "project", "--path", str(root), "init", "--require", "python", "--creator", "mailto:owner@example.test"]) == 0
    recommend(root, "ide", "python-ide")
    report = wrap_project(request(root, url, require=("java", "java")))
    manifest = load_toml(root / ".devcapsule/devcapsule.toml")
    assert manifest["capabilities"]["required"] == ["java", "python"]
    assert manifest["recommendations"]["ide"] == "python-ide"
    assert report.initialized is None and report.capability_lines == ("Required java; the manifest and the lock are updated.",)


@pytest.mark.parametrize("fields", [
    {"path": "a\nb"}, {"upstream": "https://x\ny"},
    {"url": "-oProxyCommand=bad", "path": "robot"}, {"url": "https://x\ny", "path": "robot"},
])
def test_control_characters_and_bad_lines_are_refused_before_git_writes(tmp_path: Path, fields: dict[str, str]) -> None:
    """Control characters, leading-dash URLs and bad lines are refused before git writes."""
    extra = dict(fields)
    url = extra.pop("url", None)
    actual_url = url if url is not None else upstream(tmp_path, "robot")
    root = wrapper(tmp_path)
    with pytest.raises(ProjectConfigurationError):
        wrap_project(request(root, actual_url, **extra))
    assert git(root, "status", "--porcelain") == ""


def test_unmapped_index_entry_survives_missing_directory(tmp_path: Path) -> None:
    """An absent directory must never cause wrap to replace an orphaned pin."""
    url = upstream(tmp_path, "robot")
    root = wrapper(tmp_path)
    pin = git(tmp_path / "work/robot", "rev-parse", "HEAD")
    git(root, "update-index", "--add", "--cacheinfo", f"160000,{pin},robot")
    with pytest.raises(ProjectConfigurationError, match="gitlink without a URL"):
        wrap_project(request(root, url))
    assert git(root, "rev-parse", ":robot") == pin
    assert not (root / "robot").exists()


def test_mixed_cli_wrap_keeps_existing_checkout_and_clones_one_url(tmp_path: Path) -> None:
    """A directory and a URL share one wrapper without resetting HEAD, the index or untracked work."""
    root = wrapper(tmp_path)
    local = root / "vendor/learning"
    git(root, "clone", upstream(tmp_path, "one"), str(local))
    git(local, "remote", "set-url", "origin", "git@example.invalid:team/learning.git")
    git(local, "switch", "-c", "experiment")
    (local / "README.md").write_text("staged")
    git(local, "add", "README.md")
    (local / "README.md").write_text("unstaged")
    (local / "notes").write_text("untracked")
    before = (git(local, "rev-parse", "HEAD"), git(local, "diff", "--cached"), git(local, "diff"))
    url = Path(upstream(tmp_path, "two")).as_uri()
    command = [sys.executable, "-m", "devcapsule", "project", "--path", str(root), "wrap",
               "--creator", "https://example.test", "--ide", "none", "--require", "java", "./vendor/learning/", url]
    output = subprocess.run(command, capture_output=True, text=True, check=True).stdout
    assert "Registered the existing checkout vendor/learning" in output
    assert output.count("Wrote README.md") == 1
    assert git(root, "rev-parse", ":vendor/learning") == before[0]
    assert git(root, "config", "-f", ".gitmodules", "submodule.vendor/learning.url") == "git@example.invalid:team/learning.git"
    assert (local / ".git").is_dir() and (root / "two/.git").is_file()
    assert load_toml(root / ".devcapsule/devcapsule.toml")["sources"] == {"vendor/learning": {}, "two": {}}
    assert (root / "AGENTS.md").read_text().count("### `") == 2
    assert subprocess.run(command, capture_output=True, text=True, check=True).stdout.count("Kept the submodule") == 2
    assert git(local, "branch", "--show-current") == "experiment"
    assert before == (git(local, "rev-parse", "HEAD"), git(local, "diff", "--cached"), git(local, "diff"))
    assert (local / "notes").read_text() == "untracked"


def test_directory_registration_needs_no_transport(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Even without working transports a checkout can be registered in place."""
    root = wrapper(tmp_path)
    git(root, "clone", upstream(tmp_path, "one"), "custom")
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "")
    wrap_project(request(root, str(root / "custom")))
    assert git(root, "rev-parse", ":custom") == git(root / "custom", "rev-parse", "HEAD")


@pytest.mark.parametrize("second, reason", [
    ("one", "Duplicate or overlapping"), ("one/child", "Duplicate or overlapping"), ("../outside", "inside the wrapper"),
    ("missing", "existing Git checkout root"), ("plain", "existing Git checkout root"), ("alias", "symlink"),
    ("unborn", "needs a commit"), ("no-origin", "shareable origin"), ("private", "shareable origin"),
])
def test_invalid_later_operand_is_caught_before_any_registration(tmp_path: Path, second: str, reason: str) -> None:
    """A bad, conflicting or unsafe checkout at the end is refused for its own reason and leaves the first source out."""
    root = wrapper(tmp_path)
    first = upstream(tmp_path, "one")
    (root / "plain").mkdir()
    (root / "alias").symlink_to(tmp_path / "work/one")
    git(root, "init", "unborn")
    git(root, "clone", first, "no-origin")
    git(root / "no-origin", "remote", "remove", "origin")
    git(root, "clone", first, "private")
    git(root / "private", "remote", "set-url", "origin", "https://secret@example.test/private")
    with pytest.raises(ProjectConfigurationError, match=reason) as error:
        wrap_project(request(root, first, second))
    assert "secret" not in str(error.value)
    assert not (root / ".gitmodules").exists() and not (root / "one").exists()
    assert not (root / ".devcapsule").exists() and not git(root, "ls-files")


@pytest.mark.parametrize("kwargs", [{"path": "target"}, {"upstream": "https://example.test/team/source"}])
def test_single_source_options_refuse_a_batch(tmp_path: Path, kwargs: dict[str, str]) -> None:
    """A path or fork annotation must unambiguously refer to one repository."""
    root = wrapper(tmp_path)
    with pytest.raises(ProjectConfigurationError, match="one source"):
        wrap_project(request(root, upstream(tmp_path, "one"), upstream(tmp_path, "two"), **kwargs))
    assert not (root / ".gitmodules").exists()


def test_rewrap_preserves_fork_and_legacy_metadata_without_exporting_it(tmp_path: Path) -> None:
    """An existing fork's intent and unknown keys survive a batch update of an older manifest."""
    root = wrapper(tmp_path)
    wrap_project(request(root, upstream(tmp_path, "old"), upstream="https://example.test/up"))
    manifest = root / ".devcapsule/devcapsule.toml"
    manifest.write_text(manifest.read_text().replace('upstream = ', 'java = "17"\nfuture = true\nupstream = '))
    old = load_toml(manifest)["sources"]["old"]
    assert old["java"] == "17" and old["future"] is True
    wrap_project(request(root, "old", upstream(tmp_path, "new")))
    assert load_toml(manifest)["sources"] == {"old": old, "new": {}}
    for path in ("README.md", "AGENTS.md"):
        assert "JAVA_HOME" not in (root / path).read_text()
        assert "change it in your fork" in (root / path).read_text()


def test_removed_java_option_is_rejected_before_wrapping(tmp_path: Path) -> None:
    """The obsolete option cannot create an incorrectly configured wrapper."""
    root = wrapper(tmp_path)
    result = subprocess.run([sys.executable, "-m", "devcapsule", "project", "--path", str(root),
                             "wrap", upstream(tmp_path, "one"), "--java", "17"], capture_output=True, text=True)
    assert result.returncode != 0 and "--java" in result.stderr
    assert git(root, "status", "--porcelain") == ""


def test_wrap_extends_an_existing_project_without_weakening_java(tmp_path: Path) -> None:
    """A minimum works on an existing wrapper and a later batch cannot lower it."""
    root = wrapper(tmp_path)
    wrap_project(request(root, upstream(tmp_path, "one"), require=()))
    wrap_project(request(root, upstream(tmp_path, "two"), require=("java>=21",)))
    wrap_project(request(root, "one", "two", require=("java>=17",)))
    assert load_toml(root / ".devcapsule/devcapsule.toml")["capabilities"]["required"] == ["java>=21"]


def test_absolute_directory_through_a_symlinked_wrapper_is_registered_in_place(tmp_path: Path) -> None:
    """An absolute path that reaches the wrapper through a symlink names the checkout there, not a clone source."""
    root = wrapper(tmp_path)
    git(root, "clone", upstream(tmp_path, "one"), "custom")
    (root / "custom/notes").write_text("untracked")
    alias = tmp_path / "alias"
    alias.symlink_to(root, target_is_directory=True)
    text = wrap_project(request(alias, str(alias / "custom"))).render()
    assert text.startswith("Registered the existing checkout custom from ")
    assert (root / "custom/.git").is_dir() and (root / "custom/notes").read_text() == "untracked"
    assert git(root, "rev-parse", ":custom") == git(root / "custom", "rev-parse", "HEAD")


@pytest.mark.parametrize(("outer", "inner"), [("sha1", "sha256"), ("sha256", "sha1")])
def test_incompatible_checkout_formats_explain_the_unstageable_pin_before_any_registration(
        tmp_path: Path, outer: str, inner: str) -> None:
    """Replay the reported command with a final checkout whose valid HEAD the wrapper cannot store as a gitlink."""
    root = tmp_path / "wrapper"
    git(tmp_path, "init", "--object-format=" + outer, str(root))
    names = ("AOC2024", "AOC2025", "AlgoMavenAggregatorProject")
    for name in names:
        git(root, "init", "--object-format=" + (inner if name == names[-1] else outer), name)
        git(root / name, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "--allow-empty", "-m", "seed")
        git(root / name, "remote", "add", "origin", f"https://example.test/{name}.git")
    pins = [git(root / name, "rev-parse", "--verify", "HEAD^{commit}") for name in names]

    result = _cli(root, "wrap", "--require", "java", "--ide", "eclipse", "--authorize", "host-x11", "true",
                  "--authorize", "host-browser", "true", *names)

    assert result.returncode != 0
    assert f"{names[-1]} uses {inner}" in result.stderr and f"wrapper uses {outer}" in result.stderr
    assert "ignore rules" not in result.stderr and "Nothing was registered" in result.stderr
    assert not git(root, "ls-files") and not (root / ".gitmodules").exists()
    assert not (root / ".devcapsule").exists()
    assert [git(root / name, "rev-parse", "HEAD") for name in names] == pins


@pytest.mark.parametrize("existing", [True, False])
def test_wrapper_index_lock_is_not_an_ignore_rule(tmp_path: Path, existing: bool) -> None:
    """An unrelated Git failure keeps Git's reason and the index lock, for a checkout and for a URL, and clones nothing."""
    root = wrapper(tmp_path)
    url = upstream(tmp_path, "one")
    if existing:
        git(root, "clone", url, "one")
    lock = root / ".git/index.lock"
    lock.write_text("busy")
    with pytest.raises(ProjectConfigurationError, match="index.lock") as error:
        wrap_project(request(root, "one" if existing else url))
    diagnostic = str(error.value)
    command, output = diagnostic.split("\nFailed with:\n", 1)
    assert shlex.split(command.removeprefix("This command: ")) == [
        "git", "-C", str(root), "add", "--dry-run", "--ignore-missing", "--no-warn-embedded-repo", "--", "one",
    ]
    assert "index.lock" in output
    assert "ignore rules" not in str(error.value) and str(error.value).endswith("Nothing was registered.")
    assert ("HEAD resolved inside one" in str(error.value)) == existing
    assert lock.read_text() == "busy"
    assert (root / "one").exists() == existing
    lock.unlink()
    assert not (root / ".gitmodules").exists() and not git(root, "ls-files")


def test_ignored_clone_destination_is_caught_before_any_registration(tmp_path: Path) -> None:
    """A URL whose destination the wrapper ignores keeps the ignore advice, although nothing exists there yet."""
    root = wrapper(tmp_path)
    first, second = upstream(tmp_path, "one"), upstream(tmp_path, "two")
    (root / ".git/info/exclude").write_text("two\n")
    with pytest.raises(ProjectConfigurationError, match="Git cannot add two.*ignore rules"):
        wrap_project(request(root, first, second))
    assert not (root / ".gitmodules").exists() and not (root / "one").exists() and not (root / "two").exists()
    assert not (root / ".devcapsule").exists() and not git(root, "ls-files")


def test_ignored_later_checkout_is_caught_before_any_registration(tmp_path: Path) -> None:
    """A checkout the wrapper ignores stops the batch before the first source is registered."""
    root = wrapper(tmp_path)
    first = upstream(tmp_path, "one")
    git(root, "clone", first, "custom")
    (root / ".git/info/exclude").write_text("custom/\n")
    with pytest.raises(ProjectConfigurationError, match="Git cannot add custom.*ignore rules"):
        wrap_project(request(root, first, "custom"))
    assert not (root / ".gitmodules").exists() and not (root / "one").exists()
    assert not (root / ".devcapsule").exists() and not git(root, "ls-files")


def test_leftover_module_directory_is_caught_before_any_registration(tmp_path: Path) -> None:
    """A module directory left by an earlier clone of a later URL stops the batch and is not removed."""
    root = wrapper(tmp_path)
    first, second = upstream(tmp_path, "one"), upstream(tmp_path, "two")
    leftover = root / ".git/modules/two"
    git(tmp_path, "clone", "--quiet", "--bare", second, str(leftover))
    with pytest.raises(ProjectConfigurationError, match="module directory for two.*[Ii]nspect"):
        wrap_project(request(root, first, second))
    assert (leftover / "HEAD").is_file()
    assert not (root / ".gitmodules").exists() and not (root / "one").exists() and not (root / "two").exists()


@pytest.mark.parametrize("existing", [False, True])
def test_malformed_requirement_is_refused_before_any_registration(tmp_path: Path, existing: bool) -> None:
    """A requirement that cannot be parsed registers nothing, on a new wrapper and on an existing one."""
    root = wrapper(tmp_path)
    if existing:
        wrap_project(request(root, upstream(tmp_path, "one")))
    before = git(root, "status", "--porcelain")
    with pytest.raises(ProjectConfigurationError, match="NAME>=VERSION"):
        wrap_project(request(root, upstream(tmp_path, "two"), require=("java>17",)))
    assert git(root, "status", "--porcelain") == before and not (root / "two").exists()


@pytest.mark.parametrize("existing", [False, True])
def test_the_highest_minimum_of_one_invocation_wins_in_any_order(tmp_path: Path, existing: bool) -> None:
    """Two minimums for one capability in one command declare the higher, on a new wrapper and on an existing one."""
    root = wrapper(tmp_path)
    if existing:
        wrap_project(request(root, upstream(tmp_path, "one"), require=()))
    wrap_project(request(root, upstream(tmp_path, "two"), require=("java>=21", "java", "java>=17")))
    assert load_toml(root / ".devcapsule/devcapsule.toml")["capabilities"]["required"] == ["java>=21"]


def test_guidance_names_a_declared_source_that_has_no_submodule(tmp_path: Path) -> None:
    """A source declared in the manifest without a .gitmodules entry is described as such, not with an empty origin."""
    from devcapsule.configuration.owner_commands import declare_source
    url = upstream(tmp_path, "one")
    root = wrapper(tmp_path)
    wrap_project(request(root, url))
    declare_source(root, "ghost")
    wrap_project(request(root, "one"))
    for name in ("AGENTS.md", "README.md"):
        text = (root / name).read_text()
        assert "### `ghost`\n\n- Origin: `(not in .gitmodules)`" in text
        assert f"### `one`\n\n- Origin: `{url}`" in text


@pytest.mark.parametrize("fields", [
    {"second": "https://owner:s3cret@example.invalid/two.git"},
    {"second": "https://example.invalid/two.git?private_token=s3cret"},
    {"upstream": "https://s3cret@example.invalid/up.git"},
])
def test_typed_address_with_a_credential_is_refused_before_any_registration(tmp_path: Path, fields: dict[str, str]) -> None:
    """A later source or an upstream that carries a secret registers nothing and is not echoed."""
    root = wrapper(tmp_path)
    sources = [upstream(tmp_path, "one")] + ([fields["second"]] if "second" in fields else [])
    with pytest.raises(ProjectConfigurationError, match="carries a credential.*credential helper") as error:
        wrap_project(request(root, *sources, upstream=fields.get("upstream")))
    assert "s3cret" not in str(error.value)
    assert not (root / ".gitmodules").exists() and not (root / "one").exists()
    assert not (root / ".devcapsule").exists() and not git(root, "ls-files")


def test_rewrap_does_not_repeat_credentials_already_recorded(tmp_path: Path) -> None:
    """An existing wrapper keeps its records byte for byte while the report and guidance withhold their secrets."""
    root = wrapper(tmp_path)
    wrap_project(request(root, upstream(tmp_path, "one"), upstream="https://example.test/up"))
    git(root, "config", "-f", ".gitmodules", "submodule.one.url", "https://owner:s3cret@example.invalid/one.git")
    manifest = root / ".devcapsule/devcapsule.toml"
    manifest.write_text(manifest.read_text().replace("https://example.test/up", "https://example.test/up?token=s3cret"))
    modules, declared = (root / ".gitmodules").read_bytes(), load_toml(manifest)["sources"]
    assert b"s3cret" in modules and "s3cret" in declared["one"]["upstream"]
    text = wrap_project(request(root, "one")).render()
    assert "s3cret" not in text and "Kept the submodule one. Its address in .gitmodules carries a credential" in text
    for name in ("AGENTS.md", "README.md"):
        guidance = (root / name).read_text()
        assert "s3cret" not in guidance and guidance.count("(withheld: the recorded address carries a credential)") == 2
    assert (root / ".gitmodules").read_bytes() == modules and load_toml(manifest)["sources"] == declared


def test_failed_update_of_a_credentialed_registration_withholds_git_output(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """When Git cannot restore a missing checkout whose address holds a secret, the error does not repeat it."""
    root = wrapper(tmp_path)
    wrap_project(request(root, upstream(tmp_path, "one")))
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "--quiet", "-am", "wrap")
    git(root, "submodule", "deinit", "--force", "one")
    shutil.rmtree(root / ".git/modules/one")
    git(root, "config", "-f", ".gitmodules", "submodule.one.url", "https://owner:s3cret@example.invalid/one.git")
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "")  # Git refuses the address before any transport starts.
    with pytest.raises(ProjectConfigurationError, match="output is withheld.*shareable address") as error:
        wrap_project(request(root, "one"))
    assert "s3cret" not in str(error.value)


def test_unknown_capability_after_two_grants_leaves_the_three_checkouts_unregistered(tmp_path: Path) -> None:
    """The reported invocation reaches capability validation without staging its sources."""
    root = wrapper(tmp_path)
    url = upstream(tmp_path, "one")
    names = ["AOC2024", "AOC2025", "AlgoMavenAggregatorProject"]
    for name in names:
        git(root, "clone", url, name)
    result = subprocess.run([sys.executable, "-m", "devcapsule", "project", "--path", str(root), "wrap",
                             "--require", "jdk", "--ide", "eclipse", "--authorize", "host-x11", "true",
                             "--authorize", "host-browser", "true", *names], text=True, capture_output=True)
    assert result.returncode != 0 and "jdk" in result.stderr and "java" in result.stderr
    assert "required: DIR_OR_URL" not in result.stderr
    assert not (root / ".gitmodules").exists() and not git(root, "ls-files")


@pytest.mark.parametrize("justify", [False, True])
def test_two_authorizations_and_three_sources_reach_the_checkout(tmp_path: Path, justify: bool) -> None:
    """Valid grants and all three pins survive parsing, with or without a recommendation reason."""
    root = wrapper(tmp_path)
    url = upstream(tmp_path, "one")
    names = ["AOC2024", "AOC2025", "AlgoMavenAggregatorProject"]
    for name in names:
        git(root, "clone", url, name)
    last = ["host-browser", "true", "--justify", "Read documentation"] if justify else ["host-x11", "true"]
    command = [sys.executable, "-m", "devcapsule", "project", "--path", str(root), "wrap",
               "--creator", "https://example.test", "--require", "java", "--ide", "eclipse",
               "--authorize", "base-image", "default"]
    if justify:
        command.extend(["--authorize", "host-x11", "true"])
    # No terminal on standard input: initialization takes its defaults instead of asking.
    subprocess.run([*command, "--authorize", *last, *names], text=True, capture_output=True, check=True,
                   stdin=subprocess.DEVNULL)
    assert set(load_toml(root / ".devcapsule/devcapsule.toml")["sources"]) == set(names)
    record, = (tmp_path / "config").rglob("devcapsule.checkout.toml")
    grants = load_toml(record)["authorization"]
    assert grants["host-x11"]["value"] is True
    if justify:
        assert grants["host-browser"]["value"] is True


def test_grant_between_sources_keeps_all_three_checkouts(tmp_path: Path) -> None:
    """A bare word after an authorization's value is a source, also after an earlier source."""
    root = wrapper(tmp_path)
    url = upstream(tmp_path, "one")
    names = ["AOC2024", "AOC2025", "AlgoMavenAggregatorProject"]
    for name in names:
        git(root, "clone", url, name)
    subprocess.run([sys.executable, "-m", "devcapsule", "project", "--path", str(root), "wrap",
                    "--creator", "https://example.test", "--require", "java", "--ide", "eclipse",
                    "--authorize", "base-image", "default", names[0], "--authorize", "host-x11", "true", *names[1:]],
                   text=True, capture_output=True, check=True, stdin=subprocess.DEVNULL)
    assert set(load_toml(root / ".devcapsule/devcapsule.toml")["sources"]) == set(names)
    assert git(root, "config", "-f", ".gitmodules", "--get-regexp", r"\.path$").split()[1::2] == names
    record, = (tmp_path / "config").rglob("devcapsule.checkout.toml")
    assert load_toml(record)["authorization"]["host-x11"]["value"] is True


@pytest.mark.parametrize("tool", ["none", "jdk"])
def test_unknown_requirement_on_an_initialized_wrapper_registers_nothing(tmp_path: Path, tool: str) -> None:
    """An initialized wrapper has no reading of none, so it is refused like any unknown tool, before Git changes."""
    root = wrapper(tmp_path)
    url = upstream(tmp_path, "one")
    wrap_project(request(root, url))
    before = git(root, "status", "--porcelain")
    git(root, "clone", url, "second")
    result = subprocess.run([sys.executable, "-m", "devcapsule", "project", "--path", str(root), "wrap",
                             "--require", tool, "second"], text=True, capture_output=True, stdin=subprocess.DEVNULL)
    assert result.returncode != 0 and repr(tool) in result.stderr
    assert git(root, "config", "-f", ".gitmodules", "--get-regexp", r"\.path$").split()[1::2] == ["one"]
    assert git(root, "status", "--porcelain") == before + "\n?? second/"


def _cli(root: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    """The real command line at ``root`` without a terminal, so initialization reports what it cannot ask."""
    return subprocess.run([sys.executable, "-m", "devcapsule", "project", "--path", str(root), *arguments],
                          text=True, capture_output=True, stdin=subprocess.DEVNULL)


def test_wrap_reports_a_missing_reason_in_its_own_spelling(tmp_path: Path) -> None:
    """The remedy for a recommendation without a reason is the --justify form that wrap's grammar reads."""
    root = wrapper(tmp_path)
    git(root, "clone", upstream(tmp_path, "one"), "one")
    result = _cli(root, "wrap", "--creator", "https://example.test", "--require", "java", "--ide", "eclipse",
                  "--authorize", "base-image", "default", "--authorize", "host-browser", "true", "one")
    assert result.returncode != 0
    assert 'host-browser (justification): --authorize host-browser true --justify "JUSTIFICATION"' in result.stderr
    assert result.stderr.count("--justify") == 1


def test_wrap_gives_no_reason_advice_for_another_missing_answer(tmp_path: Path) -> None:
    """A failure that is not a missing reason names its own remedy and never the reason syntax."""
    root = wrapper(tmp_path)
    git(root, "clone", upstream(tmp_path, "one"), "one")
    result = _cli(root, "wrap", "--creator", "https://example.test", "--require", "java", "--ide", "eclipse", "one")
    assert result.returncode != 0 and "base-image: --authorize base-image" in result.stderr
    assert "--justify" not in result.stderr and "JUSTIFICATION" not in result.stderr


def test_direct_init_keeps_its_positional_reason_spelling(tmp_path: Path) -> None:
    """Init reads the reason as the third word of --authorize and reports a missing one that way."""
    root = wrapper(tmp_path)
    result = _cli(root, "init", "--creator", "https://example.test", "--require", "java", "--ide", "eclipse",
                  "--authorize", "base-image", "default", "--authorize", "host-browser", "true")
    assert result.returncode != 0
    assert 'host-browser (justification): --authorize host-browser true "JUSTIFICATION"' in result.stderr
    assert "--justify" not in result.stderr


@pytest.mark.parametrize("require", [["--require", "none", "--require", "java"], ["--require", "none>=17"]])
def test_none_beside_a_tool_or_with_a_minimum_registers_nothing_on_a_first_wrap(tmp_path: Path, require: list[str]) -> None:
    """Only a sole none without a minimum means no requirement; any other use is refused before Git changes."""
    root = wrapper(tmp_path)
    git(root, "clone", upstream(tmp_path, "one"), "one")
    result = _cli(root, "wrap", "--creator", "https://example.test", "--ide", "eclipse",
                  "--authorize", "base-image", "default", *require, "one")
    assert result.returncode != 0 and "'none'" in result.stderr
    assert not (root / ".gitmodules").exists() and not git(root, "ls-files")
    assert not (root / ".devcapsule").exists()


def test_first_wrap_with_a_sole_none_initializes_without_tools(tmp_path: Path) -> None:
    """A first wrap that requires none registers its source and declares no required tool."""
    root = wrapper(tmp_path)
    git(root, "clone", upstream(tmp_path, "one"), "one")
    result = _cli(root, "wrap", "--creator", "https://example.test", "--ide", "eclipse",
                  "--authorize", "base-image", "default", "--require", "none", "one")
    assert result.returncode == 0, result.stderr
    manifest = load_toml(root / ".devcapsule/devcapsule.toml")
    assert manifest["capabilities"]["required"] == [] and set(manifest["sources"]) == {"one"}
