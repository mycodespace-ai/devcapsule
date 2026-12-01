"""Subprocess integration tests for ``devcapsule project init --profile`` and ``init`` slot queries."""

from __future__ import annotations

import functools
import http.server
import importlib.util
import os
from pathlib import Path
import pty
import select
import shutil
import socket
import subprocess
import sys
import threading
import time
import tomllib
from typing import Iterator
import urllib.request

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


def test_slot_queries_exit_zero_without_writing_files_outside_or_inside_a_project(tmp_path: Path) -> None:
    """Slot value queries print choices on stdout, write nothing to the directory or the configuration home, answer inside a project, and still report a retired or unknown flag."""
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
    assert list((tmp_path / "iso" / "devcapsule-config").iterdir()) == []

    in_repo = _run_cli(["project", "init", "--profile", "help"], cwd=REPO_ROOT, env=env)
    assert in_repo.returncode == 0, in_repo.stderr
    assert "static-web" in in_repo.stdout

    bogus = _run_cli(["project", "init", "--unknown-option", "--profile", "help"], cwd=workspace, env=env)
    assert bogus.returncode == 2
    assert "unrecognized arguments: --unknown-option" in bogus.stderr

    retired = _run_cli(["project", "init", "--profile", "help", "--agent", "codex"], cwd=workspace, env=env)
    assert retired.returncode == 2
    assert "--agent is retired; use 'devcapsule project init --with CAPABILITY'" in retired.stderr
    assert retired.stdout == ""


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

    check = _run_cli(["project", "config", "check"], cwd=project, env=env)
    assert check.returncode == 0, check.stdout + check.stderr
    assert "Nothing is pending for this checkout." in check.stdout


@pytest.mark.parametrize(
    ("git_identity", "arguments", "reason"),
    [
        (("Ada Lovelace", "ada@example.org"), ["--authorize", "base-image", "no"], "base authorization"),
        (
            ("Ada Lovelace", "ada@example.org"),
            ["--authorize", "base-image", "default", "--authorize", "claude-code-download", "no",
             "--authorize", "antigravity-download", "yes"],
            "Claude Code acquisition",
        ),
        (
            None,
            ["--authorize", "base-image", "default", "--authorize", "claude-code-download", "yes",
             "--authorize", "antigravity-download", "yes"],
            "git config --global user.name",
        ),
        (("Ada Lovelace", "ada@example.org"), ["--authorize", "no-such-node", "true"], "'no-such-node' is not declared"),
    ],
    ids=["base-image-declined", "vendor-download-declined", "no-git-identity", "unknown-answer"],
)
def test_static_web_profile_refusal_leaves_the_directory_and_configuration_home_empty(
    tmp_path: Path,
    git_identity: tuple[str, str] | None,
    arguments: list[str],
    reason: str,
) -> None:
    """A declined consent, a Git identity nobody can supply and an invalid answer each stop --profile before .devcapsule, .git, site/ or a checkout record exists."""
    env = _isolated_env(tmp_path / "iso", git_identity=git_identity)
    project = tmp_path / "aborted-site"
    project.mkdir()

    result = _run_cli(["project", "init", "--profile", "static-web", *arguments], cwd=project, env=env)

    assert result.returncode == 2
    assert reason in result.stderr
    assert list(project.iterdir()) == []
    assert list((tmp_path / "iso" / "devcapsule-config").iterdir()) == []


@pytest.mark.parametrize("obstacle", ["symbolic-link", "regular-file"])
def test_static_web_profile_refuses_an_unusable_starter_path_before_any_write(tmp_path: Path, obstacle: str) -> None:
    """A site path that is a symbolic link or a regular file stops --profile with its reason before .devcapsule or .git exists, and nothing is written behind the link."""
    env = _isolated_env(tmp_path / "iso")
    project = tmp_path / "blocked-site"
    project.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    if obstacle == "symbolic-link":
        (project / "site").symlink_to(outside)
        reason = "is a symbolic link; refusing to write through it"
    else:
        (project / "site").write_text("not a directory\n", encoding="utf-8")
        reason = "is not a directory"

    result = _run_cli(
        [
            "project", "init", "--profile", "static-web",
            "--authorize", "base-image", "default",
            "--authorize", "claude-code-download", "yes",
            "--authorize", "antigravity-download", "yes",
        ],
        cwd=project,
        env=env,
    )

    assert result.returncode == 2, result.stdout + result.stderr
    assert reason in result.stderr
    assert [path.name for path in project.iterdir()] == ["site"]
    assert list(outside.iterdir()) == []
    assert list((tmp_path / "iso" / "devcapsule-config").iterdir()) == []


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
            "--authorize",
            "network",
            "bridge",
        ],
        cwd=project,
        env=env,
    )
    assert init_result.returncode == 0, init_result.stderr

    custom_html = "<!doctype html><html lang='en'><title>Student Portfolio</title></html>\n"
    custom_local = "# Local Workflow: Student Portfolio\n\nOur own rules.\n"
    (project / "site" / "index.html").write_text(custom_html, encoding="utf-8")
    (project / "WORKFLOW-LOCAL.md").write_text(custom_local, encoding="utf-8")
    (project / "site" / "js" / "main.js").unlink()
    (project / "AGENTS.md").unlink()
    configuration_before = _configuration_files(project, iso / "devcapsule-config")

    override_attempt = _run_cli(
        ["project", "init", "--profile", "static-web", "--ide", "vscode"],
        cwd=project,
        env=env,
    )
    assert override_attempt.returncode == 2
    assert "already has .devcapsule/devcapsule.toml" in override_attempt.stderr

    repair_result = _run_cli(["project", "init", "--profile", "static-web"], cwd=project, env=env)
    assert repair_result.returncode == 0, repair_result.stderr
    assert "Kept existing .devcapsule/ configuration and checkout choices." in repair_result.stdout
    assert (project / "site" / "index.html").read_text(encoding="utf-8") == custom_html
    assert (project / "WORKFLOW-LOCAL.md").read_text(encoding="utf-8") == custom_local
    assert (project / "site" / "js" / "main.js").is_file()
    assert (project / "AGENTS.md").is_file()
    assert _configuration_files(project, iso / "devcapsule-config") == configuration_before
    checkout = _assert_fresh_resolution(project, iso / "devcapsule-config", monkeypatch)
    authorization = checkout["authorization"]
    assert isinstance(authorization, dict)
    assert authorization["network"]["value"] == "bridge"

    nested = project / "nested"
    nested.mkdir()
    nested_result = _run_cli(["project", "init", "--profile", "static-web"], cwd=nested, env=env)
    assert nested_result.returncode == 2
    assert "inside an existing Git repository" in nested_result.stderr


def test_static_web_profile_rerun_without_an_ide_repairs_files_and_resolves_nothing(tmp_path: Path) -> None:
    """Re-running --profile static-web on a project whose checkout selects no IDE repairs a deleted starter file, keeps the configuration as it is, and writes no resolution."""
    iso = tmp_path / "iso"
    env = _isolated_env(iso)
    project = tmp_path / "no-ide-site"
    project.mkdir()
    init_result = _run_cli(
        ["project", "init", "--profile", "static-web", "--ide", "none", "--offer", "none"],
        cwd=project,
        env=env,
    )
    assert init_result.returncode == 0, init_result.stderr
    (project / "site" / "css" / "styles.css").unlink()
    configuration_before = _configuration_files(project, iso / "devcapsule-config")

    repair_result = _run_cli(["project", "init", "--profile", "static-web"], cwd=project, env=env)

    assert repair_result.returncode == 0, repair_result.stderr
    assert "Profile files initialized without an IDE selection." in repair_result.stdout
    assert (project / "site" / "css" / "styles.css").is_file()
    assert _configuration_files(project, iso / "devcapsule-config") == configuration_before
    assert list((iso / "devcapsule-config").rglob("devcapsule.resolved.toml")) == []


def _configuration_files(project: Path, config_home: Path) -> dict[Path, bytes]:
    """The shared configuration and the checkout record as written: every file but the generated resolution."""
    return {
        path: path.read_bytes()
        for root in (project / ".devcapsule", config_home)
        for path in sorted(root.rglob("*"))
        if path.is_file() and path.name != "devcapsule.resolved.toml"
    }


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


@pytest.fixture(scope="module")
def starter_project(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A project that --profile static-web initialized, for tests that run its site/checks/check.py."""
    if not _playwright_ready():
        pytest.skip("Playwright headless Chromium is not installed in this Python environment.")
    base = tmp_path_factory.mktemp("starter")
    project = base / "checked-site"
    project.mkdir()
    init_result = _run_cli(
        ["project", "init", "--profile", "static-web", "--ide", "none"],
        cwd=project,
        env=_isolated_env(base / "iso"),
    )
    assert init_result.returncode == 0, init_result.stderr
    return project


def _run_check(project: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(project / "site" / "checks" / "check.py"), *arguments],
        cwd=str(project),
        env=_playwright_env(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=180,
        check=False,
    )


def _copy_with_page(starter_project: Path, destination: Path, old: str, new: str) -> Path:
    """A copy of the starter site whose entry page has ``old`` replaced by ``new``."""
    shutil.copytree(starter_project / "site", destination / "site")
    page = destination / "site" / "index.html"
    html = page.read_text(encoding="utf-8")
    assert old in html
    page.write_text(html.replace(old, new), encoding="utf-8")
    return destination


@pytest.fixture
def served_site(starter_project: Path) -> Iterator[str]:
    """The starter site on a loopback port of this test, as the URL of its root."""
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(starter_project / "site"))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            yield f"http://127.0.0.1:{server.server_address[1]}/"
        finally:
            server.shutdown()


def test_static_web_starter_check_passes_on_the_generated_site(starter_project: Path) -> None:
    """The generated site/checks/check.py serves the starter site itself and passes in both viewports."""
    result = _run_check(starter_project)

    assert result.returncode == 0, result.stderr
    assert "OK: verified desktop (1440x920), mobile (390x844)" in result.stdout


def test_static_web_starter_check_reports_horizontal_overflow(starter_project: Path, tmp_path: Path) -> None:
    """The check fails a page that is wider than the viewport."""
    broken = _copy_with_page(
        starter_project, tmp_path / "wide", "</main>", '<div style="width: 5000px; height: 20px;">overflow</div></main>',
    )

    result = _run_check(broken)

    assert result.returncode == 1
    assert "horizontal overflow" in result.stderr


def test_static_web_starter_check_reports_a_missing_main_landmark(starter_project: Path, tmp_path: Path) -> None:
    """The check fails a page that has no main landmark."""
    broken = _copy_with_page(starter_project, tmp_path / "no-main", '<main id="top">', '<div id="top">')

    result = _run_check(broken)

    assert result.returncode == 1
    assert "missing or empty <main> landmark" in result.stderr


def test_static_web_starter_check_loads_a_supplied_page_url_as_given(starter_project: Path, served_site: str) -> None:
    """A URL on the command line may name one page of a running server: the check loads that URL and passes."""
    result = _run_check(starter_project, served_site + "index.html")

    assert result.returncode == 0, result.stderr
    assert "OK: verified" in result.stdout


def test_static_web_starter_check_reports_an_unreachable_url_as_a_failed_check(starter_project: Path) -> None:
    """A URL nothing answers fails the check with one line per viewport that names the URL, not with a traceback."""
    with socket.socket() as held:
        # Bound and never listening: the port refuses connections and no other process can take it.
        held.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{held.getsockname()[1]}/"

        result = _run_check(starter_project, url)

    assert result.returncode == 1
    assert f"[desktop] navigation to {url} failed" in result.stderr
    assert f"[mobile] navigation to {url} failed" in result.stderr
    assert "Traceback" not in result.stderr


def test_static_web_starter_check_serves_while_another_connection_is_idle(starter_project: Path) -> None:
    """The check's own server answers a request while an earlier connection stays open and silent, as a browser's spare connection does."""
    spec = importlib.util.spec_from_file_location("starter_check", starter_project / "site" / "checks" / "check.py")
    assert spec is not None and spec.loader is not None
    check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)

    with check.serve_site(starter_project / "site") as url:
        port = int(url.rstrip("/").rsplit(":", 1)[1])
        with socket.create_connection(("127.0.0.1", port), timeout=10):
            with urllib.request.urlopen(url, timeout=10) as response:
                status = response.status

    assert status == 200
