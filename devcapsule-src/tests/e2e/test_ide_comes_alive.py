"""Smoke: each IDE surface the product offers comes alive in a fresh project.

Opt-in (``nox -s ide-smoke``): a run initializes a project per surface with
the executable under test, launches it, and proves the IDE is up from the
outside. A first run on a machine acquires the IDE and builds its environment,
which takes minutes; later runs reuse both. Needs Docker and the base image
the executable recommends; runs inside a capsule as well as on a host.
"""

from __future__ import annotations

import json
import hashlib
import os
import subprocess
import time
import uuid
from pathlib import Path

import pytest

from devcapsule.platforms import HostOs
from devcapsule.runtime_artifact import RUNTIME_PEX_ENV, executable_platform
from tests.e2e.ide_session import SURFACES, IdeSurface, SessionFacts, capture_desktop, command, desktop_page_answers, ide_session, launched_ide, stop_session, wait_for_console_url, wait_for_ide_window

pytestmark = pytest.mark.e2e

EVIDENCE_ROOT = Path(__file__).resolve().parents[2] / "dist" / "e2e-evidence" / "ide-smoke"


@pytest.fixture(scope="session")
def evidence_run() -> Path:
    """One directory per test run under the evidence root, never overwritten.

    Named by the UTC time and a short id; holds a subdirectory per surface and
    ``run.json``, which each test writes with the executable it used.
    """
    run = EVIDENCE_ROOT / f"{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{uuid.uuid4().hex[:6]}"
    run.mkdir(parents=True)
    return run


def session_command(session: SessionFacts, *args: str) -> subprocess.CompletedProcess[str]:
    """Run a probe as the desktop user, including Docker's rootless UID mapping."""
    uid, gid = os.getuid(), os.getgid()
    nested = command("docker", "exec", session.container, "printenv", "DEVCAPSULE_NESTED_USER", check=False)
    assert session.project_path is not None
    options = ["--workdir", session.project_path]
    prefix: list[str] = []
    if nested.stdout.strip():
        # docker exec does not inherit the supervisor's nested user namespace.
        assert nested.stdout.strip() == f"{uid}:{gid}"
        prefix = ["unshare", f"--map-user={uid}", f"--map-group={gid}"]
    else:
        options.extend(["--user", f"{uid}:{gid}"])
    return command("docker", "exec", *options, session.container, *prefix, *args)


@pytest.mark.ide_smoke
@pytest.mark.parametrize("surface", SURFACES, ids=[surface.name for surface in SURFACES])
def test_ide_comes_alive(surface: IdeSurface, built_pex: Path, tmp_path: Path, evidence_run: Path) -> None:
    """Each IDE, launched in a fresh project by the executable under test, opens its window on the
    capsule's desktop, the desktop and the token-gated web console answer, and the capsule runs the
    runtime that executable delivers."""
    evidence = evidence_run / surface.name
    (evidence_run / "run.json").write_text(json.dumps({
        "executable": str(built_pex),
        "sha256": hashlib.sha256(built_pex.read_bytes()).hexdigest(),
        "version": command(str(built_pex), "version", "--json").stdout,
    }, indent=2) + "\n", encoding="utf-8")
    with ide_session(built_pex, surface, tmp_path, evidence) as session:
        # 1. The launcher published a desktop and the page behind it answers.
        assert desktop_page_answers(session.desktop_url) == 200, session.desktop_url
        # 2. The IDE owns a top-level window on the capsule's own display.
        window = wait_for_ide_window(session)
        # 2b. The web console answers beside the desktop, and only with the token.
        assert session.launcher is not None
        console_url = wait_for_console_url(session.launcher, session.launcher_log)
        console_answers = desktop_page_answers(console_url)
        assert console_answers == 200, console_url
        assert desktop_page_answers(console_url.split("?", 1)[0]) == 403, "the console admitted a tokenless request"
        # 3. Optional pixel evidence: the desktop renders more than a bare desktop.
        pixels = capture_desktop(session, evidence)
        if os.environ.get("DEVCAPSULE_SMOKE_DISPLAY") == "1":
            assert pixels is not None, "Required Playwright browser evidence is unavailable"
        if pixels is not None:
            distinct = pixels["distinctColours"]
            assert isinstance(distinct, int) and distinct >= 64, pixels
        facts = {
            "surface": surface.name,
            "needs": list(surface.needs),
            "container": session.container,
            "desktop_url_port": session.desktop_url.split(":")[2].split("/")[0],
            "console_url_port": console_url.split(":")[2].split("/")[0],
            "console_answers": console_answers,
            "ide_window": window,
            "pixels": pixels if pixels is not None else "not captured: Playwright and its browser are optional",
        }
        (evidence / "facts.json").write_text(json.dumps(facts, indent=2) + "\n", encoding="utf-8")
        identity = command("docker", "inspect", "--format", '{{json .Id}} {{json .Image}}', session.container)
        (evidence / "container-identity.txt").write_text(identity.stdout, encoding="utf-8")
        child_digest = command("docker", "exec", session.container, "sha256sum", "/opt/devcapsule/bin/devcapsule.pex").stdout.split()[0]
        assert child_digest == hashlib.sha256(delivered_runtime(built_pex, session.workspace).read_bytes()).hexdigest(), \
            "Child runtime differs from the runtime the selected executable delivers"
        if surface.name == "eclipse":
            package = session_command(session, "python3", "-c",
                              "import json, os; from pathlib import Path; "
                              "root=Path('/opt/eclipse'); "
                              "print(json.dumps({'ini':(root/'eclipse.ini').read_text(), "
                              "'jdt':[p.name for p in (root/'plugins').glob('org.eclipse.jdt.core_*.jar')], "
                              "'installation_writable':os.access(root/'configuration',os.W_OK), "
                              "'user_configurations':[str(p) for p in Path.home().glob('.eclipse/**/configuration')]}))")
            (evidence / "eclipse-package.json").write_text(package.stdout, encoding="utf-8")
            payload = json.loads(package.stdout)
            assert "org.eclipse.epp.package.java.product" in payload["ini"]
            assert payload["jdt"], "Java Development Tools are missing from the package"
            assert not payload["installation_writable"]
            assert payload["user_configurations"], "Eclipse did not create its configuration in persistent home"
        if surface.name == "rider":
            sdk = session_command(session, "dotnet", "--info")
            (evidence / "dotnet-info.txt").write_text(sdk.stdout, encoding="utf-8")
            target = (evidence / "selected-sdk.txt").read_text(encoding="utf-8")
            assert target in sdk.stdout
            build = session_command(session, "dotnet", "build", "Smoke.csproj", "--nologo")
            (evidence / "dotnet-build.txt").write_text(build.stdout + build.stderr, encoding="utf-8")
            run = session_command(session, "dotnet", "run", "--project", "Smoke.csproj", "--no-build")
            (evidence / "dotnet-run.txt").write_text(run.stdout + run.stderr, encoding="utf-8")
            assert run.stdout.strip() == "DevCapsule .NET smoke passed"
        if "browser-automation" in surface.needs:
            browser = command("docker", "exec", "-e", "PLAYWRIGHT_BROWSERS_PATH=/opt/playwright/browsers",
                              session.container, "/opt/playwright/venv/bin/python", "-c",
                              "import json; from playwright.sync_api import sync_playwright; "
                              "p=sync_playwright().start(); b=p.chromium.launch(); page=b.new_page(); "
                              "page.set_content('<h1>component browser alive</h1>'); "
                              "print(json.dumps({'version':b.version,'text':page.locator('h1').inner_text()})); "
                              "b.close(); p.stop()")
            (evidence / "component-browser.json").write_text(browser.stdout, encoding="utf-8")
            assert json.loads(browser.stdout)["text"] == "component browser alive"
        if scenario_name := os.environ.get("DEVCAPSULE_SMOKE_SCENARIO"):
            from tests.e2e.scenario_recorder import EVIDENCE_DIR, load_scenario, run_scenario_replay

            spec = load_scenario(scenario_name)
            assert spec.surface == surface.name, f"Scenario {spec.id} targets {spec.surface}, not {surface.name}"
            run_scenario_replay(session, EVIDENCE_DIR / spec.id, spec)
            if spec.id == "eclipse-hello-time-debug":
                # A recorded sequence can finish while a dialog still has focus.
                assert (session.workspace / "bin" / "HelloTime.class").is_file(), "Eclipse did not build HelloTime"
                command("docker", "exec", session.container, "test", "-s",
                        "/ide-workspace/.metadata/.plugins/org.eclipse.debug.core/.launches/HelloTime.launch")
        if os.environ.get("DEVCAPSULE_SMOKE_AGENT") == "1":
            from tests.e2e.visual_smoke import run_visual_smoke

            result = run_visual_smoke(session, evidence)
            if surface.name == "eclipse":
                log = command("docker", "exec", session.container, "cat", "/ide-workspace/.metadata/.log")
                (evidence / "eclipse-workspace.log").write_text(log.stdout, encoding="utf-8")
                assert "no underlying browser available" not in log.stdout
            if os.environ.get("DEVCAPSULE_SMOKE_RELAUNCH") == "1":
                assert surface.name in {"intellij", "rider"}
                before = editor_font_size(session.container)
                assert before == 17, f"IDE did not persist the UI-selected font size: {before}"
                stop_session(session)
                with launched_ide(built_pex, surface, session.workspace, evidence / "relaunch",
                                  session.container + "-relaunch") as resumed:
                    assert desktop_page_answers(resumed.desktop_url) == 200
                    resumed_window = wait_for_ide_window(resumed)
                    pixels = capture_desktop(resumed, evidence / "relaunch")
                    assert pixels is not None
                    after = editor_font_size(resumed.container)
                    assert after == before
                    assert result["marker"] in (resumed.workspace / "smoke.txt").read_text()
                    # A retained file and a window class do not establish a
                    # usable editor: repeat the interaction after relaunch.
                    run_visual_smoke(resumed, evidence / "relaunch")
                    (evidence / "persistence.json").write_text(json.dumps({
                        "editor_font_before": before, "editor_font_after": after,
                        "saved_marker_retained": True, "window": resumed_window,
                    }, indent=2) + "\n", encoding="utf-8")
        if surface.name == "xfce4-terminal" and os.environ.get("DEVCAPSULE_SMOKE_DISPLAY") == "1":
            check_terminal_tabs(session, evidence)


def check_terminal_tabs(session: SessionFacts, evidence: Path) -> None:
    """Type into two tabs through noVNC and close them as a user would."""
    from playwright.sync_api import sync_playwright  # type: ignore[import-not-found,unused-ignore]
    from tests.e2e.browser_session import smoke_browser

    recording = Path(__file__).resolve().parent / "evidence" / "xfce4-terminal-tabs"
    recording.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright, smoke_browser(playwright, session, evidence) as browser:
        viewport = {"width": 1600, "height": 1000}
        context = browser.new_context(viewport=viewport, record_video_dir=str(evidence), record_video_size=viewport)
        page = context.new_page()
        page.goto(session.desktop_url)
        canvas = page.locator("canvas").first
        canvas.click()

        def identify_shell(marker: str) -> str:
            page.keyboard.type(f"echo $$ $PWD > {marker}", delay=35)
            page.keyboard.press("Enter")
            result = session.workspace / marker
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                if result.is_file() and result.stat().st_size:
                    pid, cwd = result.read_text().strip().split(" ", 1)
                    assert cwd == session.project_path
                    return pid
                time.sleep(0.1)
            canvas.screenshot(path=str(evidence / "tab-failure.png"))
            raise AssertionError(f"The terminal shell did not write {marker} in the checkout")

        first = identify_shell("first.txt")
        page.keyboard.press("Control+Shift+T")
        page.wait_for_timeout(500)
        second = identify_shell("second.txt")
        assert second != first
        page.keyboard.type("vi note.txt")
        page.keyboard.press("Enter")
        page.wait_for_timeout(500)
        page.keyboard.type("iEdited in the second tab", delay=35)
        canvas.screenshot(path=str(recording / "two-tabs.png"))
        page.keyboard.press("Escape")
        page.keyboard.type(":wq")
        page.keyboard.press("Enter")
        assert identify_shell("after-editor.txt") == second
        assert (session.workspace / "note.txt").read_text().strip() == "Edited in the second tab"
        page.keyboard.type("exit")
        page.keyboard.press("Enter")
        page.wait_for_timeout(500)
        assert identify_shell("resumed.txt") == first
        page.keyboard.type("exit")
        page.keyboard.press("Enter")
        assert session.launcher is not None and session.launcher.wait(timeout=60) == 0
        video = page.video
        context.close()
        assert video is not None
        video.save_as(str(recording / "scenario-video.webm"))
        video.delete()


def delivered_runtime(executable: Path, workspace: Path) -> Path:
    """The executable a launch from ``executable`` should deliver into the capsule.

    Derived independently of the launcher's choice: itself when it is a Linux
    executable; for a macOS launcher, the Linux runtime its environment names,
    from a directory the one for the platform of the one lock the smoke's init wrote.
    """
    if executable_platform(executable) is not HostOs.DARWIN:
        return executable
    named = Path(os.environ[RUNTIME_PEX_ENV]).expanduser().resolve()
    if named.is_dir():
        (lock,) = (workspace / ".devcapsule").glob("devcapsule.*.lock")
        return named / f"devcapsule-{lock.name.split('.')[1]}"
    return named


def editor_font_size(container: str) -> float:
    probe = command("docker", "exec", container, "python3", "-c",
                    "import xml.etree.ElementTree as E; "
                    "root=E.parse('/ide-config/options/editor-font.xml'); "
                    "print(next(x.attrib['value'] for x in root.iter('option') if x.attrib.get('name')=='FONT_SIZE'))")
    return float(probe.stdout.strip())
