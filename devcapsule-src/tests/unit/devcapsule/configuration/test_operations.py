"""Unit tests of ``devcapsule/configuration/operations.py``: which platform's lock ``project init``
writes, and what a ``ManifestPreset`` authors.

Each test initializes a project under ``tmp_path`` and names its host with ``on_host`` where it is
not the suite's amd64 Linux. A test that selects an IDE resolves the checkout from the base the
lock recommends, so nothing reaches Docker.
"""
from __future__ import annotations

import io
from pathlib import Path
import re

import pytest

from devcapsule.configuration.file_formats import ProjectConfigurationError
from devcapsule.configuration.manifest_document import Recommendations
from devcapsule.configuration.operations import (
    InitializeReport,
    InitializeRequest,
    ManifestPreset,
    ProvidedAnswer,
    initialize_project,
)
from devcapsule.configuration.storage import checkout_record_paths, load_toml
from devcapsule.platforms import Platform
from devcapsule.resolution_matrix import MATRICES
from tests.unit.devcapsule.test_platforms import on_host

CREATOR = "owner@example.test"


def locks_of(project: Path) -> list[str]:
    return sorted(path.name for path in (project / ".devcapsule").glob("*.lock"))


def init_answering(project: Path, answers: str) -> str:
    """Run an interactive init of ``project``, answering its questions in turn; return what it asked."""
    asked = io.StringIO()
    initialize_project(InitializeRequest(directory=project, creator=CREATOR, interactive=True),
                       input_stream=io.StringIO(answers), output_stream=asked)
    return asked.getvalue()


@pytest.fixture
def amd64_project_on_apple_silicon(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A project initialized for linux-amd64 on an Apple Silicon host."""
    on_host(monkeypatch, "Darwin", "arm64")
    project = tmp_path / "project"
    project.mkdir()
    initialize_project(InitializeRequest(directory=project, creator=CREATOR, platform=Platform.LINUX_AMD64,
                                         interactive=False))
    return project


@pytest.mark.own_host_patches
def test_init_platform_adds_that_lock_beside_the_projects_other(amd64_project_on_apple_silicon: Path) -> None:
    """Init with a platform writes that platform's lock beside the project's existing one, with that platform's base."""
    initialize_project(InitializeRequest(directory=amd64_project_on_apple_silicon, platform=Platform.LINUX_ARM64,
                                         interactive=False))
    assert locks_of(amd64_project_on_apple_silicon) == ["devcapsule.linux-amd64.lock", "devcapsule.linux-arm64.lock"]
    arm64_lock = load_toml(amd64_project_on_apple_silicon / ".devcapsule" / "devcapsule.linux-arm64.lock")
    arm64_base = MATRICES[Platform.LINUX_ARM64].base_images()[-1]
    assert arm64_lock["base"]["reference"] == arm64_base.reference


@pytest.mark.own_host_patches
def test_init_refuses_a_lock_the_project_would_not_run_as(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Init completes the checkout for the lock it writes, so it refuses a lock of a platform the project
    would not run as on this host, and writes nothing."""
    on_host(monkeypatch, "Darwin", "arm64")
    project = tmp_path / "project"
    project.mkdir()
    initialize_project(InitializeRequest(directory=project, creator=CREATOR, platform=Platform.LINUX_ARM64,
                                         interactive=False))
    with pytest.raises(ProjectConfigurationError, match="runs as linux-arm64"):
        initialize_project(InitializeRequest(directory=project, platform=Platform.LINUX_AMD64, interactive=False))
    assert locks_of(project) == ["devcapsule.linux-arm64.lock"]


@pytest.mark.own_host_patches
@pytest.mark.parametrize("answer,expected", [("", "linux-arm64"), ("linux-amd64", "linux-amd64")])
def test_init_asks_a_host_of_two_platforms_the_native_one_by_default(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, answer: str, expected: str,
) -> None:
    """On a host of two platforms, init asks which a new project is for, the native one by default."""
    on_host(monkeypatch, "Darwin", "arm64")
    project = tmp_path / "project"
    project.mkdir()
    asked = init_answering(project, f"{answer}\n" + "\n" * 8)
    assert "Capsule platform for this project: linux-arm64 (native) or linux-amd64 (emulated) [linux-arm64]:" in asked
    assert locks_of(project) == [f"devcapsule.{expected}.lock"]


@pytest.mark.own_host_patches
def test_init_keeps_the_platform_of_a_lock_the_host_runs_without_asking(amd64_project_on_apple_silicon: Path) -> None:
    """Init of a project with a lock this host runs asks no platform and writes no other lock."""
    assert "Capsule platform" not in init_answering(amd64_project_on_apple_silicon, "\n" * 8)
    assert locks_of(amd64_project_on_apple_silicon) == ["devcapsule.linux-amd64.lock"]


def test_a_host_of_one_platform_is_not_asked(tmp_path: Path) -> None:
    """On a host of one platform, init asks no platform and locks the project for it."""
    project = tmp_path / "project"
    project.mkdir()
    assert "Capsule platform" not in init_answering(project, "\n" * 8)
    assert locks_of(project) == ["devcapsule.linux-amd64.lock"]


def _static_web_preset() -> ManifestPreset:
    return ManifestPreset(
        capability_reasons={"browser-automation": "headless Chromium checks in site/checks/check.py"},
        capability_resolution={"frontend-ide": "codium"},
        recommendations=Recommendations(ide="frontend-ide"),
        host_recommendations=(
            ("network", "Allows the host browser to reach localhost:8000."),
            ("host-browser", "Opens local preview URLs on the host."),
        ),
        workflow_mode="multiple-streams",
    )


def test_initialize_project_with_preset_authors_manifest_without_host_prompts(tmp_path: Path) -> None:
    """Initializing with a ManifestPreset writes reasons, resolution, recommendations, host advice and workflow mode with zero host authoring prompts."""
    project = tmp_path / "preset-site"
    project.mkdir()
    asked = io.StringIO()

    report = initialize_project(
        InitializeRequest(
            directory=project,
            require=("browser-automation", "node"),
            offer=("antigravity-agent", "claude-code-agent", "codex-agent"),
            ide="frontend-ide",
            project_name="Preset Site",
            creator=CREATOR,
            answers=(
                ProvidedAnswer("authorize", "base-image", "default"),
                ProvidedAnswer("authorize", "claude-code-download", "yes"),
                ProvidedAnswer("authorize", "antigravity-download", "yes"),
                ProvidedAnswer("authorize", "network", "host"),
                ProvidedAnswer("authorize", "host-browser", "true"),
            ),
            interactive=True,
            preset=_static_web_preset(),
        ),
        input_stream=io.StringIO(""),
        output_stream=asked,
    )

    manifest = load_toml(project / ".devcapsule" / "devcapsule.toml")
    checkout_path, resolved_path = checkout_record_paths(manifest, project)
    checkout = load_toml(checkout_path)

    assert asked.getvalue() == ""
    assert report.resolve is not None
    assert resolved_path.is_file()
    assert manifest["capabilities"]["reasons"] == {
        "browser-automation": "headless Chromium checks in site/checks/check.py",
    }
    assert manifest["capabilities"]["resolution"] == {"frontend-ide": "codium"}
    assert manifest["recommendations"] == {"ide": "frontend-ide"}
    assert manifest["workflow"] == {"mode": "multiple-streams"}
    assert manifest["host"]["network"]["mode"]["recommended"]["value"] == "host"
    assert manifest["host"]["browser"]["host-open"]["recommended"]["value"] is True
    assert checkout["authorization"]["network"]["value"] == "host"
    assert checkout["authorization"]["host-browser"]["value"] is True
    assert "codium" in checkout["capabilities"]["lock"]


def test_initialize_project_with_preset_decouples_checkout_authorize_overrides_from_manifest(tmp_path: Path) -> None:
    """Passing --authorize network bridge with a preset overrides the checkout authorization while keeping the manifest recommendation."""
    project = tmp_path / "bridge-site"
    project.mkdir()

    report = initialize_project(
        InitializeRequest(
            directory=project,
            require=("browser-automation", "node"),
            ide="none",
            project_name="Bridge Site",
            creator=CREATOR,
            answers=(
                ProvidedAnswer("authorize", "network", "bridge"),
                ProvidedAnswer("authorize", "host-browser", "false"),
            ),
            interactive=False,
            preset=_static_web_preset(),
        ),
    )

    manifest = load_toml(project / ".devcapsule" / "devcapsule.toml")
    checkout_path, _ = checkout_record_paths(manifest, project)
    checkout = load_toml(checkout_path)

    assert report.resolve is None
    assert manifest["host"]["network"]["mode"]["recommended"]["value"] == "host"
    assert manifest["host"]["browser"]["host-open"]["recommended"]["value"] is True
    assert checkout["authorization"]["network"]["value"] == "bridge"
    assert checkout["authorization"]["host-browser"]["value"] is False


def test_initialize_project_without_an_ide_reports_the_recommendations_the_checkout_accepted(tmp_path: Path) -> None:
    """Without an IDE nothing resolves, and the report still names each project recommendation that the owner's checkout accepted."""
    project = tmp_path / "no-ide-site"
    project.mkdir()

    report = initialize_project(
        InitializeRequest(
            directory=project,
            require=("node",),
            ide="none",
            project_name="No IDE Site",
            creator=CREATOR,
            answers=(
                ProvidedAnswer("authorize", "network", "host"),
                ProvidedAnswer("authorize", "host-browser", "false"),
            ),
            interactive=False,
            preset=_static_web_preset(),
        ),
    )

    assert report.resolve is None
    assert report.recommended == ("network",)


def test_initialize_project_with_preset_takes_a_recommendation_authored_on_the_command_line(tmp_path: Path) -> None:
    """A justification on the command line authors that recommendation in the preset's place; the preset's other recommendations stand."""
    project = tmp_path / "authored-site"
    project.mkdir()

    initialize_project(
        InitializeRequest(
            directory=project,
            require=("node",),
            ide="none",
            project_name="Authored Site",
            creator=CREATOR,
            answers=(ProvidedAnswer("authorize", "network", "host", "Classroom preview on the lab network."),),
            interactive=False,
            preset=_static_web_preset(),
        ),
    )

    host = load_toml(project / ".devcapsule" / "devcapsule.toml")["host"]
    assert host["network"]["mode"]["recommended"]["justification"] == "Classroom preview on the lab network."
    assert host["browser"]["host-open"]["recommended"]["justification"] == "Opens local preview URLs on the host."


def test_initialize_project_with_preset_never_offers_the_default_agent(tmp_path: Path) -> None:
    """A preset settles the agents, so an interactive init asks no default-agent question even when the preset offers none."""
    project = tmp_path / "preset-no-agents"
    project.mkdir()
    asked = io.StringIO()

    report = initialize_project(
        InitializeRequest(
            directory=project,
            require=("node",),
            offer=(),
            ide="none",
            project_name="Preset No Agents",
            creator=CREATOR,
            interactive=True,
            preset=_static_web_preset(),
        ),
        input_stream=io.StringIO(""),
        output_stream=asked,
    )

    assert asked.getvalue() == ""
    assert report.agents == ()


def test_initialize_project_does_not_offer_the_default_agent_the_project_already_offers(tmp_path: Path) -> None:
    """When the project offers the default agent, an interactive init does not ask to select it for the owner's checkout as well."""
    project = tmp_path / "offered-agent"
    project.mkdir()
    asked = io.StringIO()

    report = initialize_project(
        InitializeRequest(
            directory=project,
            require=("node",),
            offer=("antigravity-agent",),
            ide="none",
            project_name="Offered Agent",
            creator=CREATOR,
            interactive=True,
        ),
        input_stream=io.StringIO("\n" * 4),
        output_stream=asked,
    )

    assert "default agent" not in asked.getvalue()
    assert report.agents == ()


@pytest.mark.parametrize(
    ("selection", "declined", "remedy"),
    [
        (
            {"require": ("node", "claude-code-agent")},
            "claude-code-download",
            "Remove 'claude-code-agent' from the project's required capabilities or authorize",
        ),
        (
            {"offer": ("claude-code-agent",)},
            "claude-code-download",
            "Omit offered capability 'claude-code-agent' (at init, name the capabilities to offer with '--offer', "
            "or '--offer none'; on an initialized checkout, 'devcapsule project config remove claude-code-agent') "
            "or authorize",
        ),
        (
            {"agents": ("claude-code-agent",)},
            "claude-code-download",
            "Omit '--with claude-code-agent' or authorize",
        ),
        (
            {"ide": "vscode-ide"},
            "vscode-download",
            "Choose another IDE than 'vscode-ide' with '--ide IDE' or authorize",
        ),
    ],
    ids=["required", "offered", "with", "ide"],
)
def test_initialize_project_declined_acquisition_names_the_remedy_for_how_it_was_selected(
    tmp_path: Path, selection: dict[str, object], declined: str, remedy: str,
) -> None:
    """Declining a vendor acquisition writes nothing and names the way to initialize without the capability: by whether the project requires it, offers it, or the owner chose it as the IDE or with --with."""
    project = tmp_path / "declined"
    project.mkdir()
    arguments: dict[str, object] = {
        "directory": project,
        "require": ("node",),
        "ide": "frontend-ide",
        "project_name": "Declined",
        "creator": CREATOR,
        "answers": (
            ProvidedAnswer("authorize", "base-image", "default"),
            ProvidedAnswer("authorize", declined, "no"),
        ),
        "interactive": False,
        **selection,
    }

    with pytest.raises(ProjectConfigurationError, match=re.escape(remedy)):
        initialize_project(InitializeRequest(**arguments))  # type: ignore[arg-type]

    assert list(project.iterdir()) == []


def test_initialize_report_summary_lines_end_before_the_resolution(tmp_path: Path) -> None:
    """The summary is the report up to the checkout record: it carries no resolution and no next step, which a continuing caller states itself."""
    report = InitializeReport(
        manifest_path=tmp_path / ".devcapsule" / "devcapsule.toml",
        manifest_action="Created",
        project_name="Class Site",
        creator="mailto:owner@example.test",
        slug="class-site",
        project_mount="/workspace/class-site",
        required=("node",),
        offered=(),
        lock_path=tmp_path / ".devcapsule" / "devcapsule.linux-amd64.lock",
        lock_action="Created",
        base_display="base",
        recommendations=(),
        ide=None,
        agents=(),
        answered=(),
        carried=(),
        recommended=(),
        checkout_record=tmp_path / "checkout.toml",
        resolve=None,
    )

    lines = report.summary_lines()

    assert lines[0] == f"Created {tmp_path / '.devcapsule' / 'devcapsule.toml'}"
    assert lines[-1] == f"Checkout record: {tmp_path / 'checkout.toml'}"
    assert not any(line.startswith("Project initialized") for line in lines)
