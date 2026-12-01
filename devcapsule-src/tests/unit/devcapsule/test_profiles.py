"""Unit tests for ``devcapsule.profiles``: profile definitions, slot queries, pure planning, Git identity elicitation, and starter materialization."""

from __future__ import annotations

from importlib.resources import files
import io
from pathlib import Path

import pytest

from devcapsule.configuration.file_formats import ProjectConfigurationError
from devcapsule.configuration.operations import ProvidedAnswer, ResolveReport
from devcapsule.elicitation import ElicitationIncomplete, Elicitor
from devcapsule.platforms import Platform
from devcapsule.profiles import (
    CAPABILITY_DESCRIPTIONS,
    INIT_QUERY_SLOTS,
    PROFILES,
    RESERVED_CHOICE_NAMES,
    STATIC_WEB_PROFILE,
    EmbeddedFileSpec,
    GitIdentity,
    InitOptions,
    ProfileHostFacts,
    ProfileInitializeReport,
    StarterInstallReport,
    elicit_git_identity,
    init_slot_queries,
    install_starter_files,
    materialize_embedded_files,
    parse_git_identity,
    plan_profile_initialization,
    profile_runtime_notes,
    render_slot_query,
)
from devcapsule.resolution_matrix import MATRICES
from devcapsule.workflow_bootstrap import BootstrapReport


def _facts(
    directory: Path,
    *,
    directory_exists: bool = True,
    manifest_exists: bool = False,
    git_available: bool = True,
    git_dir_exists: bool = False,
    enclosing_git_root: Path | None = None,
    local_git_identity: GitIdentity | None = None,
    host_git_identity: GitIdentity | None = GitIdentity("Ada Lovelace", "ada@example.org"),
    interactive: bool = False,
) -> ProfileHostFacts:
    return ProfileHostFacts(
        directory=directory,
        directory_exists=directory_exists,
        manifest_exists=manifest_exists,
        git_available=git_available,
        git_dir_exists=git_dir_exists,
        enclosing_git_root=enclosing_git_root,
        local_git_identity=local_git_identity,
        host_git_identity=host_git_identity,
        interactive=interactive,
    )


def _static_web_asset_bytes() -> dict[str, bytes]:
    root = files(STATIC_WEB_PROFILE.materializer.package)
    return {
        spec.asset_name: root.joinpath(spec.asset_name).read_bytes()
        for spec in STATIC_WEB_PROFILE.materializer.files
    }


def test_capability_descriptions_and_identifiers_respect_reserved_names() -> None:
    """Every matrix capability has a one-line description and no profile, capability or provider collides with reserved tokens."""
    matrix = MATRICES[Platform.LINUX_AMD64]
    capabilities = set(matrix.capabilities())
    providers = {provider for name in capabilities for provider in matrix.providers(name)}

    assert set(CAPABILITY_DESCRIPTIONS) == capabilities
    assert all(text.strip() for text in CAPABILITY_DESCRIPTIONS.values())
    assert set(PROFILES).isdisjoint(RESERVED_CHOICE_NAMES)
    assert capabilities.isdisjoint(RESERVED_CHOICE_NAMES)
    assert providers.isdisjoint(RESERVED_CHOICE_NAMES)


def test_init_slot_queries_extracts_unique_queried_slots_before_separator() -> None:
    """Slot query parsing recognizes help, list and ? in space or = form and ignores tokens after --."""
    tokens = [
        "--profile",
        "help",
        "--ide=list",
        "--profile",
        "?",
        "--platform",
        "HELP",
        "--require",
        "node",
        "--",
        "--offer",
        "help",
    ]

    queried = init_slot_queries(tokens)

    assert queried == ("profile", "ide", "platform")


def test_render_slot_query_formats_all_supported_slots() -> None:
    """Rendering every init query slot lists its choices, descriptions, host disclosures and runnable platforms."""
    rendered = render_slot_query(
        INIT_QUERY_SLOTS,
        matrix=MATRICES[Platform.LINUX_AMD64],
        runnable_platforms=(Platform.LINUX_ARM64, Platform.LINUX_AMD64),
    )

    assert "static-web" in rendered
    assert "network=host, host-browser=true" in rendered
    assert "frontend-ide" in rendered
    assert "browser-automation" in rendered
    assert "Clear a profile's default offered capabilities" in rendered
    assert "linux-arm64  Run this project as linux-arm64 (native default)." in rendered
    assert "linux-amd64  Run this project as linux-amd64 (emulated)." in rendered


def test_render_slot_query_handles_empty_platforms_and_rejects_unknown_slot() -> None:
    """Platform slot rendering handles an empty runnable set and rejects unsupported slot names."""
    empty_platforms = render_slot_query(
        ("platform",),
        matrix=MATRICES[Platform.LINUX_AMD64],
        runnable_platforms=(),
    )

    assert "(none)" in empty_platforms
    with pytest.raises(ValueError, match="Unsupported init query slot"):
        render_slot_query(
            ("unknown",),
            matrix=MATRICES[Platform.LINUX_AMD64],
            runnable_platforms=(Platform.LINUX_AMD64,),
        )


def test_plan_profile_initialization_applies_static_web_defaults(tmp_path: Path) -> None:
    """Planning static-web on a fresh folder derives capabilities, agents, codium IDE, adopted host answers and creator."""
    project = tmp_path / "Adult Web Course"
    project.mkdir()
    git_identity = GitIdentity("Ada Lovelace", "ada@example.org")

    plan = plan_profile_initialization(
        InitOptions(profile="static-web"),
        _facts(project),
        MATRICES[Platform.LINUX_AMD64],
    )
    request = plan.initialize_request(git_identity)

    assert plan.fresh_manifest is True
    assert plan.needs_git_init is True
    assert request.require == ("browser-automation", "node")
    assert request.offer == ("antigravity-agent", "claude-code-agent", "codex-agent")
    assert request.ide == "frontend-ide"
    assert request.agents == ()
    assert request.project_name == "Adult Web Course"
    assert request.creator == "mailto:ada@example.org"
    assert request.answers == (
        ProvidedAnswer("authorize", "network", "host"),
        ProvidedAnswer("authorize", "host-browser", "true"),
    )
    assert request.preset is not None
    assert request.preset.capability_resolution == {"frontend-ide": "codium"}
    assert request.preset.recommendations.ide == "frontend-ide"
    assert request.preset.workflow_mode == "multiple-streams"


def test_plan_profile_initialization_merges_requirements_and_replaces_offers(tmp_path: Path) -> None:
    """Explicit --require refines canonical capabilities without duplicates and --offer replaces the default agent list."""
    project = tmp_path / "site-project"
    project.mkdir()

    plan = plan_profile_initialization(
        InitOptions(
            profile="static-web",
            require=("node>=22", "python"),
            offer=("codex-agent", "node"),
        ),
        _facts(project),
        MATRICES[Platform.LINUX_AMD64],
    )

    assert plan.require == ("browser-automation", "node>=22", "python")
    assert plan.offer == ("codex-agent",)


def test_plan_profile_initialization_clears_offers_and_deduplicates_personal_capabilities(tmp_path: Path) -> None:
    """Passing --offer none clears offered agents while --with adds personal capabilities not already in policy."""
    project = tmp_path / "site-project"
    project.mkdir()

    plan = plan_profile_initialization(
        InitOptions(
            profile="static-web",
            offer=("none",),
            capabilities=("codex-agent", "node"),
        ),
        _facts(project),
        MATRICES[Platform.LINUX_AMD64],
    )

    assert plan.offer == ()
    assert plan.agents == ("codex-agent",)


def test_plan_profile_initialization_honors_ide_and_authorize_overrides(tmp_path: Path) -> None:
    """Explicit --ide and --authorize flags override only the named profile defaults."""
    project = tmp_path / "site-project"
    project.mkdir()

    vscode_plan = plan_profile_initialization(
        InitOptions(
            profile="static-web",
            ide_raw="vscode",
            creator="https://example.org/instructor",
            answers=(ProvidedAnswer("authorize", "network", "bridge"),),
        ),
        _facts(project),
        MATRICES[Platform.LINUX_AMD64],
    )
    no_ide_plan = plan_profile_initialization(
        InitOptions(profile="static-web", ide_raw="none"),
        _facts(project),
        MATRICES[Platform.LINUX_AMD64],
    )

    assert vscode_plan.ide == "vscode-ide"
    assert vscode_plan.initialize_request(GitIdentity("Ada", "ada@example.org")).creator == "https://example.org/instructor"
    assert vscode_plan.answers == (
        ProvidedAnswer("authorize", "network", "bridge"),
        ProvidedAnswer("authorize", "host-browser", "true"),
    )
    assert no_ide_plan.ide == "none"


def test_plan_profile_initialization_allows_standing_project_repair_without_overrides(tmp_path: Path) -> None:
    """When .devcapsule/devcapsule.toml already exists, bare --profile plans repair without rewriting the manifest."""
    project = tmp_path / "standing"
    project.mkdir()

    plan = plan_profile_initialization(
        InitOptions(profile="static-web"),
        _facts(project, manifest_exists=True, git_dir_exists=True),
        MATRICES[Platform.LINUX_AMD64],
    )

    assert plan.fresh_manifest is False
    assert plan.needs_git_init is False


@pytest.mark.parametrize(
    ("options", "fact_overrides", "expected_message"),
    [
        (InitOptions(profile="astro"), {}, "Unknown profile 'astro'"),
        (InitOptions(profile="static-web", regenerate=True), {}, "cannot be combined with --regenerate"),
        (InitOptions(profile="static-web"), {"directory_exists": False}, "Project directory does not exist"),
        (InitOptions(profile="static-web"), {"git_available": False}, "Git was not found on PATH"),
        (
            InitOptions(profile="static-web"),
            {"enclosing_git_root": Path("/tmp/outer-repo")},
            "inside an existing Git repository",
        ),
        (
            InitOptions(profile="static-web", ide_raw="vscode"),
            {"manifest_exists": True},
            "already has .devcapsule/devcapsule.toml",
        ),
        (InitOptions(profile="static-web", require=("none",)), {}, "cannot be cleared with '--require none'"),
        (InitOptions(profile="static-web", require=("frontend-ide",)), {}, "Use init --ide"),
        (InitOptions(profile="static-web", offer=("frontend-ide",)), {}, "Use init --ide"),
        (InitOptions(profile="static-web", offer=("codex-agent>=1",)), {}, "minimum belongs on a required capability"),
        (InitOptions(profile="static-web", offer=("none codex-agent",)), {}, "Cannot combine 'none'"),
        (InitOptions(profile="static-web", capabilities=("vscode-ide",)), {}, "Use init --ide"),
        (InitOptions(profile="static-web", ide_raw="emacs"), {}, "Unknown IDE 'emacs'"),
    ],
)
def test_plan_profile_initialization_rejects_invalid_combinations(
    tmp_path: Path,
    options: InitOptions,
    fact_overrides: dict[str, object],
    expected_message: str,
) -> None:
    """Invalid profile flags or host states fail in pure planning with an actionable ProjectConfigurationError."""
    project = tmp_path / "site-project"
    project.mkdir()
    facts = _facts(project, **fact_overrides)  # type: ignore[arg-type]

    with pytest.raises(ProjectConfigurationError, match=expected_message):
        plan_profile_initialization(options, facts, MATRICES[Platform.LINUX_AMD64])


def test_parse_git_identity_validates_author_name_and_email() -> None:
    """Git identity parsing strips valid inputs and returns None for missing, multiline or malformed values."""
    assert parse_git_identity("  Ada Lovelace ", " ada@example.org ") == GitIdentity("Ada Lovelace", "ada@example.org")
    assert parse_git_identity(None, "ada@example.org") is None
    assert parse_git_identity("Ada\nLovelace", "ada@example.org") is None
    assert parse_git_identity("Ada Lovelace", "not-an-email") is None
    assert parse_git_identity("Ada Lovelace", "@example.org") is None


def test_elicit_git_identity_keeps_local_repository_identity_without_prompting(tmp_path: Path) -> None:
    """When repository-local .git/config already defines name and email, elicitation asks nothing."""
    output = io.StringIO()
    local = GitIdentity("Local Author", "local@example.org")

    identity, message = elicit_git_identity(
        Elicitor(interactive=True, input_stream=io.StringIO(""), output_stream=output),
        _facts(tmp_path, local_git_identity=local, interactive=True),
    )

    assert identity == local
    assert "Kept repository Git identity" in message
    assert output.getvalue() == ""


def test_elicit_git_identity_confirms_host_identity_on_enter_and_noninteractively(tmp_path: Path) -> None:
    """Host Git identity is confirmed when pressing Enter interactively and accepted via omitted_answer noninteractively."""
    prompted = io.StringIO()
    host = GitIdentity("Ada Lovelace", "ada@example.org")

    interactive_identity, interactive_msg = elicit_git_identity(
        Elicitor(interactive=True, input_stream=io.StringIO("\n"), output_stream=prompted),
        _facts(tmp_path, host_git_identity=host, interactive=True),
    )
    batch_identity, batch_msg = elicit_git_identity(
        Elicitor(interactive=False),
        _facts(tmp_path, host_git_identity=host, interactive=False),
    )

    assert interactive_identity == host
    assert batch_identity == host
    assert "Confirmed host Git identity" in interactive_msg
    assert "Confirmed host Git identity" in batch_msg
    assert 'Use host Git identity "Ada Lovelace <ada@example.org>"' in prompted.getvalue()


def test_elicit_git_identity_prompts_custom_values_when_host_identity_is_declined(tmp_path: Path) -> None:
    """Declining the host Git identity prompts for both author name and email rather than silently keeping the host default."""
    prompted = io.StringIO()
    answers = io.StringIO("no\nGrace Hopper\ngrace@example.org\n")

    identity, message = elicit_git_identity(
        Elicitor(interactive=True, input_stream=answers, output_stream=prompted),
        _facts(tmp_path, host_git_identity=GitIdentity("Ada Lovelace", "ada@example.org"), interactive=True),
    )

    assert identity == GitIdentity("Grace Hopper", "grace@example.org")
    assert "Recorded Git identity: Grace Hopper <grace@example.org>" in message
    assert "Git author name for commits in this project" in prompted.getvalue()
    assert "Git author email address for commits in this project" in prompted.getvalue()


def test_elicit_git_identity_reasks_invalid_inputs_and_fails_batch_when_missing(tmp_path: Path) -> None:
    """Interactive elicitation re-prompts on invalid answers while noninteractive runs without host Git config fail with remedies."""
    prompted = io.StringIO()
    answers = io.StringIO("maybe\nn\n   \nAlan Turing\nbad-email\nalan@example.org\n")

    identity, _ = elicit_git_identity(
        Elicitor(interactive=True, input_stream=answers, output_stream=prompted),
        _facts(tmp_path, host_git_identity=GitIdentity("Ada", "ada@example.org"), interactive=True),
    )

    assert identity == GitIdentity("Alan Turing", "alan@example.org")
    assert "accepts yes or no" in prompted.getvalue()
    assert "valid address" in prompted.getvalue()

    with pytest.raises(ElicitationIncomplete, match="git config --global user.name"):
        elicit_git_identity(
            Elicitor(interactive=False),
            _facts(tmp_path, host_git_identity=None, interactive=False),
        )


def test_install_starter_files_writes_assets_preserves_existing_and_refuses_symlinks(tmp_path: Path) -> None:
    """Starter materialization renders templates, sets check.py executable, preserves existing edits and refuses symlinks."""
    project = tmp_path / "class-site"
    project.mkdir()
    assets = _static_web_asset_bytes()

    first = install_starter_files(
        project,
        STATIC_WEB_PROFILE.materializer.files,
        assets,
        project_name="Neighborhood Bakery",
    )
    initial_index = (project / "site" / "index.html").read_text(encoding="utf-8")
    (project / "site" / "index.html").write_text("<!doctype html><title>Custom</title>\n", encoding="utf-8")
    second = install_starter_files(
        project,
        STATIC_WEB_PROFILE.materializer.files,
        assets,
        project_name="Ignored On Rerun",
    )

    assert Path("WORKFLOW-LOCAL.md") in first.created
    assert Path("site/checks/check.py") in first.created
    assert first.preserved == ()
    assert "Neighborhood Bakery" in initial_index
    assert (project / "site" / "index.html").read_text(encoding="utf-8") == "<!doctype html><title>Custom</title>\n"
    assert "Neighborhood Bakery" in (project / "WORKFLOW-LOCAL.md").read_text(encoding="utf-8")
    assert ((project / "site" / "checks" / "check.py").stat().st_mode & 0o111) != 0
    assert second.created == ()
    assert Path("site/index.html") in second.preserved

    symlink_project = tmp_path / "symlink-site"
    symlink_project.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (symlink_project / "site").symlink_to(outside)
    with pytest.raises(ProjectConfigurationError, match="symbolic link"):
        install_starter_files(
            symlink_project,
            STATIC_WEB_PROFILE.materializer.files,
            assets,
            project_name="Unsafe",
        )


def test_materialize_embedded_files_raises_when_packaged_asset_missing() -> None:
    """Pure materialization fails immediately if a declared starter asset is absent from the supplied mapping."""
    with pytest.raises(ValueError, match="Missing packaged profile assets"):
        materialize_embedded_files(
            (EmbeddedFileSpec("missing.txt", Path("missing.txt")),),
            {},
            substitutions={},
            existing_paths=frozenset(),
        )


def test_profile_runtime_notes_and_report_render_cover_resolved_and_unresolved_states(tmp_path: Path) -> None:
    """Runtime notes and ProfileInitializeReport render platform caveats and appropriate next-step guidance."""
    linux_amd64_notes = profile_runtime_notes(STATIC_WEB_PROFILE, host_os="linux", platform=Platform.LINUX_AMD64)
    darwin_arm64_notes = profile_runtime_notes(STATIC_WEB_PROFILE, host_os="darwin", platform=Platform.LINUX_ARM64)
    bootstrapped = BootstrapReport(
        target=tmp_path,
        workflow_type="multiple-streams",
        created=(Path("AGENTS.md"),),
        updated=(),
        refreshed=(),
        preserved=(Path("WORKFLOW-LOCAL.md"),),
    )

    resolved_report = ProfileInitializeReport(
        profile_name="static-web",
        git_repository_action="Initialized Git repository on branch main",
        git_identity_action="Confirmed host Git identity: Ada <ada@example.org>",
        initialized=None,
        starter=StarterInstallReport(created=(Path("site/index.html"),), preserved=()),
        bootstrapped=bootstrapped,
        resolved=ResolveReport(
            resolution_path=tmp_path / "devcapsule.resolved.toml",
            lock_name="devcapsule.linux-amd64.lock",
            registered_checkout=None,
        ),
        notes=darwin_arm64_notes,
    )
    unresolved_report = ProfileInitializeReport(
        profile_name="static-web",
        git_repository_action="Kept existing Git repository",
        git_identity_action="Kept repository Git identity: Ada <ada@example.org>",
        initialized=None,
        starter=StarterInstallReport(created=(), preserved=(Path("site/index.html"),)),
        bootstrapped=bootstrapped,
        resolved=None,
        notes=linux_amd64_notes,
    )

    assert linux_amd64_notes == ()
    assert len(darwin_arm64_notes) == 2
    assert "Profile initialization complete; 'devcapsule project run' starts the capsule." in resolved_report.render()
    assert "bridge networking" in resolved_report.render()
    assert "without an IDE selection" in unresolved_report.render()
