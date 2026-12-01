"""Subprocess integration tests for ``devcapsule project init --profile`` and ``init`` slot queries."""

from __future__ import annotations

import os
from pathlib import Path
import pty
import select
import shutil
import subprocess
import sys
import time
import tomllib

import pytest

from devcapsule.configuration.freshness import stale_resolution_inputs
from devcapsule.configuration.operations import manifest_source_digest
from devcapsule.configuration.storage import (
    checkout_record_paths,
    load_checkout,
    load_resolution,
    lock_for,
    manifest_for,
)

pytestmark = pytest.mark.integration

DEVCAPSULE_SRC = Path(__file__).resolve().parents[2]
REPO_ROOT = DEVCAPSULE_SRC.parent
HOST_PLAYWRIGHT_BROWSERS = Path.home() / ".cache" / "ms-playwright"


def _isolated_env(
    base_dir: Path,
    *,
    git_identity: tuple[str, str] | None = ("Ada Lovelace", "ada@example.org"),
) -> dict[str, str]:
    home = base_dir / "home"
    config_home = base_dir / "devcapsule-config"
    git_global = base_dir / "gitconfig"
    home.mkdir(parents=True, exist_ok=True)
    config_home.mkdir(parents=True, exist_ok=True)
    if git_identity is not None:
        name, email = git_identity
        git_global.write_text(
            f"[user]\n\tname = {name}\n\temail = {email}\n",
            encoding="utf-8",
        )
    else:
        git_global.write_text("", encoding="utf-8")

    env = os.environ.copy()
    for key in list(env):
        if key.startswith("GIT_"):
            env.pop(key, None)
    env["HOME"] = str(home)
    env["DEVCAPSULE_CONFIG_HOME"] = str(config_home)
    env["GIT_CONFIG_GLOBAL"] = str(git_global)
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["PYTHONPATH"] = str(DEVCAPSULE_SRC)
    return env


def _run_cli(
    args: list[str],
    *,
    cwd: Path,
    env: dict[str, str],
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "devcapsule", *args],
        cwd=str(cwd),
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )


def _assert_fresh_resolution(project: Path, config_home: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, object]:
    monkeypatch.setenv("DEVCAPSULE_CONFIG_HOME", str(config_home))
    root, manifest = manifest_for(project)
    _, lock = lock_for(root, manifest)
    checkout_path, resolved_path = checkout_record_paths(manifest, root)
    assert checkout_path.is_file()
    assert resolved_path.is_file()
    checkout = load_checkout(checkout_path, manifest, root)
    resolution = load_resolution(resolved_path)
    stale = stale_resolution_inputs(
        manifest,
        lock,
        checkout,
        resolution,
        source_digest=manifest_source_digest(root),
    )
    assert stale == ()
    return checkout


def test_slot_queries_exit_zero_without_writing_files_outside_or_inside_capsule_project(tmp_path: Path) -> None:
    """Slot value queries print choices on stdout, leave empty directories untouched, and work from the capsule root."""
    workspace = tmp_path / "empty-dir"
    workspace.mkdir()
    env = _isolated_env(tmp_path / "iso")

    for argv, expected in (
        (["project", "init", "--profile", "help"], "static-web"),
        (["project", "init", "--profile=list"], "static-web"),
        (["project", "init", "--profile", "?"], "network=host, host-browser=true"),
        (["project", "init", "--ide", "help"], "frontend-ide"),
        (["project", "init", "--require", "help"], "browser-automation"),
        (["project", "init", "--offer", "help"], "codex-agent"),
        (["project", "init", "--with", "help"], "claude-code-agent"),
        (["project", "init", "--platform", "help"], "linux-"),
    ):
        result = _run_cli(argv, cwd=workspace, env=env)
        assert result.returncode == 0, result.stderr
        assert expected in result.stdout

    assert list(workspace.iterdir()) == []

    in_repo = _run_cli(["project", "init", "--profile", "help"], cwd=REPO_ROOT, env=env)
    assert in_repo.returncode == 0, in_repo.stderr
    assert "static-web" in in_repo.stdout

    bogus = _run_cli(["project", "init", "--unknown-option", "--profile", "help"], cwd=workspace, env=env)
    assert bogus.returncode == 2


def test_static_web_profile_initializes_git_manifest_workflow_starter_and_fresh_resolution(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Initializing --profile static-web sets up Git on main, schema-2 manifest, codium, workflow, skills and site/."""
    iso = tmp_path / "iso"
    env = _isolated_env(iso, git_identity=("Ada Lovelace", "ada@example.org"))
    project = tmp_path / "bakery-site"
    project.mkdir()

    result = _run_cli(
        [
            "project",
            "init",
            "--profile",
            "static-web",
            "--authorize",
            "base-image",
            "default",
            "--authorize",
            "claude-code-download",
            "yes",
            "--authorize",
            "antigravity-download",
            "yes",
        ],
        cwd=project,
        env=env,
    )
    assert result.returncode == 0, result.stderr
    assert "Profile: static-web" in result.stdout
    assert "Profile initialization complete; 'devcapsule project run' starts the capsule." in result.stdout

    head_branch = subprocess.run(
        ["git", "-C", str(project), "symbolic-ref", "--short", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    local_name = subprocess.run(
        ["git", "-C", str(project), "config", "--local", "--get", "user.name"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    local_email = subprocess.run(
        ["git", "-C", str(project), "config", "--local", "--get", "user.email"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    assert head_branch == "main"
    assert (local_name, local_email) == ("Ada Lovelace", "ada@example.org")

    manifest = tomllib.loads((project / ".devcapsule" / "devcapsule.toml").read_text(encoding="utf-8"))
    assert manifest["devcapsule-schema-version"] == 2
    assert manifest["project"]["creator"] == "mailto:ada@example.org"
    assert manifest["capabilities"]["required"] == ["browser-automation", "node"]
    assert manifest["capabilities"]["optional"] == ["antigravity-agent", "claude-code-agent", "codex-agent"]
    assert manifest["capabilities"]["resolution"] == {"frontend-ide": "codium"}
    assert manifest["recommendations"] == {"ide": "frontend-ide"}
    assert manifest["workflow"]["mode"] == "multiple-streams"
    assert manifest["host"]["network"]["mode"]["recommended"]["value"] == "host"
    assert manifest["host"]["browser"]["host-open"]["recommended"]["value"] is True

    checkout = _assert_fresh_resolution(project, iso / "devcapsule-config", monkeypatch)
    authorization = checkout["authorization"]
    assert isinstance(authorization, dict)
    assert authorization["network"]["value"] == "host"
    assert authorization["host-browser"]["value"] is True

    for expected_path in (
        "AGENTS.md",
        "WORKFLOW.md",
        "WORKFLOW-LOCAL.md",
        "CURRENT-STATUS.md",
        "REQUIREMENTS.md",
        "index.md",
        ".agents/skills/devcapsule-recorded-e2e/SKILL.md",
        ".claude/skills/devcapsule-recorded-e2e/SKILL.md",
        "site/index.html",
        "site/css/styles.css",
        "site/js/main.js",
        "site/README.md",
        "site/checks/check.py",
    ):
        assert (project / expected_path).is_file(), f"Missing {expected_path}"

    workflow_local = (project / "WORKFLOW-LOCAL.md").read_text(encoding="utf-8")
    for heading in (
        "## Integration Branch",
        "## Version Scheme",
        "## Release Policy",
        "## Static Website Conventions",
        "## Validation Commands",
        "## Host Capabilities",
        "## Exceptions",
    ):
        assert heading in workflow_local
    assert "site/README.md" in (project / "index.md").read_text(encoding="utf-8")


def test_static_web_profile_declined_consent_leaves_empty_directory_clean(tmp_path: Path) -> None:
    """Declining base-image consent during --profile initialization writes neither .devcapsule nor .git."""
    env = _isolated_env(tmp_path / "iso")
    project = tmp_path / "aborted-site"
    project.mkdir()

    result = _run_cli(
        ["project", "init", "--profile", "static-web", "--authorize", "base-image", "no"],
        cwd=project,
        env=env,
    )

    assert result.returncode == 2
    assert list(project.iterdir()) == []


def test_static_web_profile_interactive_pty_declines_host_git_identity_and_accepts_consents(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """In a real pseudo-terminal, a student can decline the host Git identity, enter custom author details, and press Enter through consents."""
    iso = tmp_path / "iso"
    env = _isolated_env(iso, git_identity=("Host User", "host@example.org"))
    project = tmp_path / "student-site"
    project.mkdir()

    master_fd, slave_fd = pty.openpty()
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "devcapsule",
            "project",
            "init",
            "--profile",
            "static-web",
            "--ide",
            "codium",
            "--offer",
            "claude-code-agent",
            "--authorize",
            "network",
            "bridge",
        ],
        cwd=str(project),
        env=env,
        stdin=slave_fd,
        stdout=slave_fd,
        stderr=slave_fd,
        close_fds=True,
    )
    os.close(slave_fd)

    transcript = ""
    scripted_prompts = [
        ("Use host Git identity", "no\n"),
        ("Git author name for commits in this project", "Grace Hopper\n"),
        ("Git author email address for commits in this project", "grace@example.org\n"),
        ("Authorize this checkout to execute", "\n"),
        ("Authorize? (yes/no)", "\n"),
    ]
    prompt_index = 0
    deadline = time.monotonic() + 30.0
    try:
        while time.monotonic() < deadline:
            ready, _, _ = select.select([master_fd], [], [], 0.2)
            if ready:
                try:
                    chunk = os.read(master_fd, 4096).decode("utf-8", errors="replace")
                except OSError:
                    break
                if not chunk:
                    break
                transcript += chunk
                while prompt_index < len(scripted_prompts) and scripted_prompts[prompt_index][0] in transcript:
                    os.write(master_fd, scripted_prompts[prompt_index][1].encode("utf-8"))
                    prompt_index += 1
            elif proc.poll() is not None:
                break
        return_code = proc.wait(timeout=10)
    finally:
        os.close(master_fd)

    assert return_code == 0, transcript
    assert prompt_index == len(scripted_prompts), transcript

    local_email = subprocess.run(
        ["git", "-C", str(project), "config", "--local", "--get", "user.email"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    assert local_email == "grace@example.org"

    manifest = tomllib.loads((project / ".devcapsule" / "devcapsule.toml").read_text(encoding="utf-8"))
    assert manifest["project"]["creator"] == "mailto:grace@example.org"
    assert manifest["capabilities"]["optional"] == ["claude-code-agent"]

    checkout = _assert_fresh_resolution(project, iso / "devcapsule-config", monkeypatch)
    authorization = checkout["authorization"]
    assert isinstance(authorization, dict)
    assert authorization["network"]["value"] == "bridge"
    assert authorization["host-browser"]["value"] is True


def test_static_web_profile_rerun_repairs_missing_files_preserves_edits_and_rejects_nested_git_subdir(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Re-running --profile static-web repairs deleted starter/workflow files while preserving edits and rejecting nested subdirectories."""
    iso = tmp_path / "iso"
    env = _isolated_env(iso)
    project = tmp_path / "repair-site"
    project.mkdir()

    init_result = _run_cli(
        [
            "project",
            "init",
            "--profile",
            "static-web",
            "--offer",
            "none",
            "--authorize",
            "base-image",
            "default",
        ],
        cwd=project,
        env=env,
    )
    assert init_result.returncode == 0, init_result.stderr

    custom_html = "<!doctype html><html lang='en'><title>Student Portfolio</title></html>\n"
    (project / "site" / "index.html").write_text(custom_html, encoding="utf-8")
    (project / "site" / "js" / "main.js").unlink()
    (project / "AGENTS.md").unlink()

    override_attempt = _run_cli(
        ["project", "init", "--profile", "static-web", "--ide", "vscode"],
        cwd=project,
        env=env,
    )
    assert override_attempt.returncode == 2
    assert "already has .devcapsule/devcapsule.toml" in override_attempt.stderr

    repair_result = _run_cli(["project", "init", "--profile", "static-web"], cwd=project, env=env)
    assert repair_result.returncode == 0, repair_result.stderr
    assert (project / "site" / "index.html").read_text(encoding="utf-8") == custom_html
    assert (project / "site" / "js" / "main.js").is_file()
    assert (project / "AGENTS.md").is_file()
    _assert_fresh_resolution(project, iso / "devcapsule-config", monkeypatch)

    nested = project / "nested"
    nested.mkdir()
    nested_result = _run_cli(["project", "init", "--profile", "static-web"], cwd=nested, env=env)
    assert nested_result.returncode == 2
    assert "inside an existing Git repository" in nested_result.stderr


def _playwright_env() -> dict[str, str]:
    env = os.environ.copy()
    if "PLAYWRIGHT_BROWSERS_PATH" not in env and HOST_PLAYWRIGHT_BROWSERS.is_dir():
        env["PLAYWRIGHT_BROWSERS_PATH"] = str(HOST_PLAYWRIGHT_BROWSERS)
    return env


def _playwright_ready() -> bool:
    probe = subprocess.run(
        [
            sys.executable,
            "-c",
            "from playwright.sync_api import sync_playwright\n"
            "with sync_playwright() as p:\n"
            "    b = p.chromium.launch(headless=True)\n"
            "    b.close()\n",
        ],
        env=_playwright_env(),
        capture_output=True,
        text=True,
        check=False,
    )
    return probe.returncode == 0


def test_static_web_starter_playwright_check_verifies_desktop_and_mobile_and_catches_overflow(
    tmp_path: Path,
) -> None:
    """Generated site/checks/check.py passes against the starter site/ and fails on horizontal overflow."""
    if not _playwright_ready():
        pytest.skip("Playwright headless Chromium is not installed in this Python environment.")

    env = _isolated_env(tmp_path / "iso")
    pw_env = _playwright_env()
    project = tmp_path / "checked-site"
    project.mkdir()
    init_result = _run_cli(
        ["project", "init", "--profile", "static-web", "--ide", "none"],
        cwd=project,
        env=env,
    )
    assert init_result.returncode == 0, init_result.stderr

    check_script = project / "site" / "checks" / "check.py"
    passing = subprocess.run(
        [sys.executable, str(check_script)],
        cwd=str(project),
        env=pw_env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert passing.returncode == 0, passing.stderr
    assert "OK: verified desktop (1440x920), mobile (390x844)" in passing.stdout

    broken = tmp_path / "broken-site"
    shutil.copytree(project / "site", broken / "site")
    html_path = broken / "site" / "index.html"
    html_path.write_text(
        html_path.read_text(encoding="utf-8").replace(
            "</main>",
            '<div style="width: 5000px; height: 20px;">overflow</div></main>',
        ),
        encoding="utf-8",
    )
    failing = subprocess.run(
        [sys.executable, str(broken / "site" / "checks" / "check.py")],
        cwd=str(broken),
        env=pw_env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert failing.returncode == 1
    assert "horizontal overflow" in failing.stderr
