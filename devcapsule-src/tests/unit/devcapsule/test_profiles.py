"""Unit tests for ``devcapsule.profiles``: profile definitions, slot queries, pure planning, Git identity elicitation, and starter materialization.

Each test passes the values its operation reads: host facts, a matrix, streams, and starter
files with their assets. A test that writes files writes them under ``tmp_path``.
"""

from __future__ import annotations

from importlib.resources import files
import io
from pathlib import Path

import pytest

from devcapsule.configuration.file_formats import ProjectConfigurationError
from devcapsule.configuration.operations import InitializeReport, ProvidedAnswer, ResolveReport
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
    ProfilePlan,
    StarterInstallReport,
    check_starter_destinations,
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

MATRIX = MATRICES[Platform.LINUX_AMD64]
HOST_IDENTITY = GitIdentity("Ada Lovelace", "ada@example.org")

STARTER_FILES = (
    EmbeddedFileSpec("local.md.template", Path("WORKFLOW-LOCAL.md"), template=True),
    EmbeddedFileSpec("page.html", Path("site/index.html"), template=True),
    EmbeddedFileSpec("styles.css", Path("site/css/styles.css")),
    EmbeddedFileSpec("check.py.asset", Path("site/checks/check.py"), executable=True),
)
STARTER_ASSETS = {
    "local.md.template": b"# Local Workflow: {{PROJECT_NAME}}\n",
    "page.html": b'<title>{{PROJECT_NAME}}</title>\n<meta name="description" content="{{PROJECT_NAME}}">\n',
    "styles.css": b"/* {{PROJECT_NAME}} */\n",
    "check.py.asset": b"print('check')\n",
}


def _facts(
    directory: Path,
    *,
    directory_exists: bool = True,
    manifest_exists: bool = False,
    git_available: bool = True,
    git_dir_exists: bool = False,
    enclosing_git_root: Path | None = None,
    local_git_identity: GitIdentity | None = None,
    host_git_identity: GitIdentity | None = HOST_IDENTITY,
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


def _plan(directory: Path, *, creator: str | None = None) -> ProfilePlan:
    return ProfilePlan(
        profile=STATIC_WEB_PROFILE,
        directory=directory,
        fresh_manifest=True,
        needs_git_init=True,
        require=("node",),
        offer=("codex-agent",),
        ide="frontend-ide",
        project_name="Class Site",
        creator=creator,
        interactive=True,
    )


def _initialize_report(project: Path, *, resolve: ResolveReport | None) -> InitializeReport:
    return InitializeReport(
        manifest_path=project / ".devcapsule" / "devcapsule.toml",
        manifest_action="Created",
        project_name="Class Site",
        creator="mailto:ada@example.org",
        slug="class-site",
        project_mount="/workspace/class-site",
        required=("node",),
        offered=(),
        lock_path=project / ".devcapsule" / "devcapsule.linux-amd64.lock",
        lock_action="Created",
        base_display="base",
        recommendations=(),
        ide="frontend-ide" if resolve is not None else None,
        agents=(),
        answered=(),
        carried=(),
        recommended=(),
        checkout_record=project / "checkout.toml",
        resolve=resolve,
    )


def _resolve_report(project: Path) -> ResolveReport:
    return ResolveReport(
        resolution_path=project / "devcapsule.resolved.toml",
        lock_name="devcapsule.linux-amd64.lock",
        registered_checkout=None,
    )


def _bootstrap_report(project: Path) -> BootstrapReport:
    return BootstrapReport(
        target=project,
        workflow_type="multiple-streams",
        created=(Path("AGENTS.md"),),
        updated=(),
        refreshed=(),
        preserved=(Path("WORKFLOW-LOCAL.md"),),
    )


def test_capability_descriptions_and_identifiers_respect_reserved_names() -> None:
    """Every matrix capability has a one-line description and no profile, capability or provider collides with reserved tokens."""
    capabilities = set(MATRIX.capabilities())
    providers = {provider for name in capabilities for provider in MATRIX.providers(name)}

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


def test_init_slot_queries_reports_no_query_for_ordinary_values() -> None:
    """A query token is a query only as the value of a slot: not after another option, and not when the slot has another value or none."""
    tokens = ["--name", "help", "--require", "node", "--offer", "--ide=codium", "--profile"]

    queried = init_slot_queries(tokens)

    assert queried == ()


def test_render_slot_query_formats_all_supported_slots() -> None:
    """Rendering every init query slot lists its choices, descriptions, host disclosures and runnable platforms."""
    rendered = render_slot_query(
        INIT_QUERY_SLOTS,
        matrix=MATRIX,
        runnable_platforms=(Platform.LINUX_ARM64, Platform.LINUX_AMD64),
    )

    assert "static-web" in rendered
    assert "network=host, host-browser=true" in rendered
    assert "Note: On native linux-arm64 capsules" in rendered
    assert "Note: On macOS Docker Desktop" in rendered
    assert "frontend-ide" in rendered
    assert "browser-automation" in rendered
    assert "Clear a profile's default offered capabilities" in rendered
    assert "linux-arm64  Run this project as linux-arm64 (native default)." in rendered
    assert "linux-amd64  Run this project as linux-amd64 (emulated)." in rendered


def test_render_slot_query_names_an_empty_platform_list() -> None:
    """The platform slot of a host that runs no capsule platform lists none."""
    rendered = render_slot_query(("platform",), matrix=MATRIX, runnable_platforms=())

    assert rendered.splitlines()[1:] == ["  (none)"]


def test_render_slot_query_rejects_unknown_slot() -> None:
    """A slot that project init does not query is a programming error, not an empty listing."""
    with pytest.raises(ValueError, match="Unsupported init query slot"):
        render_slot_query(("unknown",), matrix=MATRIX, runnable_platforms=(Platform.LINUX_AMD64,))


def test_plan_profile_initialization_applies_static_web_defaults(tmp_path: Path) -> None:
    """Planning static-web on a fresh folder derives capabilities, agents, the codium IDE surface, adopted host answers and the manifest preset."""
    project = tmp_path / "Adult Web Course"

    plan = plan_profile_initialization(InitOptions(profile="static-web"), _facts(project), MATRIX)

    assert plan.fresh_manifest is True
    assert plan.needs_git_init is True
    assert plan.require == ("browser-automation", "node")
    assert plan.offer == ("antigravity-agent", "claude-code-agent", "codex-agent")
    assert plan.ide == "frontend-ide"
    assert plan.agents == ()
    assert plan.project_name == "Adult Web Course"
    assert plan.creator is None
    assert plan.answers == (
        ProvidedAnswer("authorize", "network", "host"),
        ProvidedAnswer("authorize", "host-browser", "true"),
    )
    assert plan.preset is not None
    assert plan.preset.capability_resolution == {"frontend-ide": "codium"}
    assert plan.preset.recommendations.ide == "frontend-ide"
    assert plan.preset.host_recommendations == STATIC_WEB_PROFILE.host_recommendations
    assert plan.preset.workflow_mode == "multiple-streams"


def test_plan_profile_initialization_merges_requirements_and_replaces_offers(tmp_path: Path) -> None:
    """Explicit --require refines canonical capabilities without duplicates and --offer replaces the default agent list."""
    plan = plan_profile_initialization(
        InitOptions(
            profile="static-web",
            require=("node>=22", "python"),
            offer=("codex-agent", "node"),
        ),
        _facts(tmp_path),
        MATRIX,
    )

    assert plan.require == ("browser-automation", "node>=22", "python")
    assert plan.offer == ("codex-agent",)


def test_plan_profile_initialization_clears_offers_and_deduplicates_personal_capabilities(tmp_path: Path) -> None:
    """Passing --offer none clears offered agents while --with adds personal capabilities not already in policy."""
    plan = plan_profile_initialization(
        InitOptions(
            profile="static-web",
            offer=("none",),
            capabilities=("codex-agent", "node"),
        ),
        _facts(tmp_path),
        MATRIX,
    )

    assert plan.offer == ()
    assert plan.agents == ("codex-agent",)


def test_plan_profile_initialization_takes_an_ide_by_its_component_name(tmp_path: Path) -> None:
    """An explicit --ide replaces the profile's IDE, and a component name selects the surface it provides."""
    plan = plan_profile_initialization(InitOptions(profile="static-web", ide_raw="vscode"), _facts(tmp_path), MATRIX)

    assert plan.ide == "vscode-ide"


def test_plan_profile_initialization_keeps_ide_none(tmp_path: Path) -> None:
    """An explicit --ide none stays none, so the checkout selects no IDE."""
    plan = plan_profile_initialization(InitOptions(profile="static-web", ide_raw="none"), _facts(tmp_path), MATRIX)

    assert plan.ide == "none"


def test_plan_profile_initialization_adopts_only_the_host_access_the_command_line_left_open(tmp_path: Path) -> None:
    """An explicit --authorize keeps its value, and the profile adopts only the host accesses it does not name."""
    plan = plan_profile_initialization(
        InitOptions(profile="static-web", answers=(ProvidedAnswer("authorize", "network", "bridge"),)),
        _facts(tmp_path),
        MATRIX,
    )

    assert plan.answers == (
        ProvidedAnswer("authorize", "network", "bridge"),
        ProvidedAnswer("authorize", "host-browser", "true"),
    )


def test_plan_profile_initialization_allows_standing_project_repair_without_overrides(tmp_path: Path) -> None:
    """When .devcapsule/devcapsule.toml already exists, bare --profile plans repair without rewriting the manifest."""
    plan = plan_profile_initialization(
        InitOptions(profile="static-web"),
        _facts(tmp_path, manifest_exists=True, git_dir_exists=True),
        MATRIX,
    )

    assert plan.fresh_manifest is False
    assert plan.needs_git_init is False
    assert plan.preset is None
    assert plan.answers == ()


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
    facts = _facts(tmp_path, **fact_overrides)  # type: ignore[arg-type]

    with pytest.raises(ProjectConfigurationError, match=expected_message):
        plan_profile_initialization(options, facts, MATRIX)


@pytest.mark.parametrize(
    "override",
    [
        {"require": ("python",)},
        {"offer": ("codex-agent",)},
        {"ide_raw": "vscode"},
        {"capabilities": ("codex-agent",)},
        {"project_name": "Other Name"},
        {"slug": "other-slug"},
        {"creator": "mailto:other@example.org"},
        {"project_mount": "/workspace/other"},
        {"answers": (ProvidedAnswer("authorize", "network", "bridge"),)},
        {"allow_unverified": True},
        {"platform": Platform.LINUX_AMD64},
    ],
    ids=lambda override: next(iter(override)),
)
def test_plan_profile_initialization_refuses_each_override_on_a_standing_project(
    tmp_path: Path, override: dict[str, object],
) -> None:
    """On a project that already has a manifest, every flag that would change its configuration is refused with a pointer to project config."""
    options = InitOptions(profile="static-web", **override)  # type: ignore[arg-type]

    with pytest.raises(ProjectConfigurationError, match="Change configuration with 'devcapsule project config'"):
        plan_profile_initialization(options, _facts(tmp_path, manifest_exists=True, git_dir_exists=True), MATRIX)


def test_profile_plan_initialize_request_defaults_the_creator_to_the_git_email(tmp_path: Path) -> None:
    """Without --creator, the request carries the plan's selection and the creator mailto: of the settled Git identity."""
    request = _plan(tmp_path).initialize_request(HOST_IDENTITY)

    assert request.creator == "mailto:ada@example.org"
    assert request.directory == tmp_path
    assert (request.require, request.offer, request.ide) == (("node",), ("codex-agent",), "frontend-ide")
    assert request.project_name == "Class Site"
    assert request.interactive is True
    assert request.regenerate is False


def test_profile_plan_initialize_request_keeps_an_explicit_creator(tmp_path: Path) -> None:
    """An explicit --creator is the request's creator, whatever the Git identity."""
    request = _plan(tmp_path, creator="https://example.org/instructor").initialize_request(HOST_IDENTITY)

    assert request.creator == "https://example.org/instructor"


def test_parse_git_identity_strips_a_valid_name_and_email() -> None:
    """A well-formed name and email become a GitIdentity without surrounding whitespace."""
    assert parse_git_identity("  Ada Lovelace ", " ada@example.org ") == HOST_IDENTITY


@pytest.mark.parametrize(
    ("name", "email"),
    [
        (None, "ada@example.org"),
        ("Ada Lovelace", None),
        ("   ", "ada@example.org"),
        ("Ada\nLovelace", "ada@example.org"),
        ("Ada Lovelace", "not-an-email"),
        ("Ada Lovelace", "@example.org"),
        ("Ada Lovelace", "ada@"),
        ("Ada Lovelace", "ada lovelace@example.org"),
    ],
)
def test_parse_git_identity_returns_none_for_a_missing_or_malformed_value(name: str | None, email: str | None) -> None:
    """A missing, blank or multi-line name, and a missing or malformed email, give no identity."""
    assert parse_git_identity(name, email) is None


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


def test_elicit_git_identity_confirms_host_identity_on_enter(tmp_path: Path) -> None:
    """Interactively the host Git identity is asked once and Enter confirms it."""
    prompted = io.StringIO()

    identity, message = elicit_git_identity(
        Elicitor(interactive=True, input_stream=io.StringIO("\n"), output_stream=prompted),
        _facts(tmp_path, interactive=True),
    )

    assert identity == HOST_IDENTITY
    assert "Confirmed host Git identity" in message
    assert prompted.getvalue().count('Use host Git identity "Ada Lovelace <ada@example.org>"') == 1


def test_elicit_git_identity_takes_host_identity_without_a_terminal(tmp_path: Path) -> None:
    """Without a terminal the host Git identity is taken and nothing is asked."""
    prompted = io.StringIO()

    identity, message = elicit_git_identity(
        Elicitor(interactive=False, input_stream=io.StringIO(""), output_stream=prompted),
        _facts(tmp_path, interactive=False),
    )

    assert identity == HOST_IDENTITY
    assert "Confirmed host Git identity" in message
    assert prompted.getvalue() == ""


def test_elicit_git_identity_prompts_custom_values_when_host_identity_is_declined(tmp_path: Path) -> None:
    """Declining the host Git identity prompts for both author name and email rather than silently keeping the host default."""
    prompted = io.StringIO()
    answers = io.StringIO("no\nGrace Hopper\ngrace@example.org\n")

    identity, message = elicit_git_identity(
        Elicitor(interactive=True, input_stream=answers, output_stream=prompted),
        _facts(tmp_path, interactive=True),
    )

    assert identity == GitIdentity("Grace Hopper", "grace@example.org")
    assert "Recorded Git identity: Grace Hopper <grace@example.org>" in message
    assert "Git author name for commits in this project" in prompted.getvalue()
    assert "Git author email address for commits in this project" in prompted.getvalue()


def test_elicit_git_identity_asks_again_after_each_invalid_answer(tmp_path: Path) -> None:
    """An answer that is not yes or no, a blank name and a malformed email are each refused with the reason and asked again."""
    prompted = io.StringIO()
    answers = io.StringIO("maybe\nn\n   \nAlan Turing\nbad-email\nalan@example.org\n")

    identity, _ = elicit_git_identity(
        Elicitor(interactive=True, input_stream=answers, output_stream=prompted),
        _facts(tmp_path, interactive=True),
    )

    assert identity == GitIdentity("Alan Turing", "alan@example.org")
    assert "accepts yes or no" in prompted.getvalue()
    assert "A value is required." in prompted.getvalue()
    assert "valid address" in prompted.getvalue()


def test_elicit_git_identity_fails_with_the_git_remedy_when_nothing_can_answer(tmp_path: Path) -> None:
    """Without a terminal and without a host Git identity, elicitation fails once, naming both git config commands."""
    with pytest.raises(ElicitationIncomplete) as failure:
        elicit_git_identity(
            Elicitor(interactive=False, input_stream=io.StringIO(""), output_stream=io.StringIO()),
            _facts(tmp_path, host_git_identity=None, interactive=False),
        )

    assert 'git-user-name: git config --global user.name "Your Name"' in str(failure.value)
    assert 'git-user-email: git config --global user.email "you@example.org"' in str(failure.value)


def test_elicit_git_identity_fails_when_input_ends_at_the_confirmation(tmp_path: Path) -> None:
    """Input that ends at the host identity question leaves it unanswered: elicitation fails and takes no identity."""
    with pytest.raises(ElicitationIncomplete, match="git-host-identity"):
        elicit_git_identity(
            Elicitor(interactive=True, input_stream=io.StringIO(""), output_stream=io.StringIO()),
            _facts(tmp_path, interactive=True),
        )


def test_install_starter_files_writes_each_file_with_its_name_and_mode(tmp_path: Path) -> None:
    """A fresh project gets every starter file: templates carry the project name, a plain file is copied as it is, and only the executable is executable."""
    report = install_starter_files(tmp_path, STARTER_FILES, STARTER_ASSETS, project_name="Neighborhood Bakery")

    assert report == StarterInstallReport(created=tuple(spec.destination for spec in STARTER_FILES), preserved=())
    assert (tmp_path / "WORKFLOW-LOCAL.md").read_text(encoding="utf-8") == "# Local Workflow: Neighborhood Bakery\n"
    assert "<title>Neighborhood Bakery</title>" in (tmp_path / "site" / "index.html").read_text(encoding="utf-8")
    assert (tmp_path / "site" / "css" / "styles.css").read_bytes() == STARTER_ASSETS["styles.css"]
    assert (tmp_path / "site" / "checks" / "check.py").stat().st_mode & 0o777 == 0o755
    assert (tmp_path / "site" / "index.html").stat().st_mode & 0o777 == 0o644


def test_install_starter_files_writes_the_name_as_text_in_html(tmp_path: Path) -> None:
    """A project name with HTML syntax is escaped in an .html template, in text and in an attribute, and is literal elsewhere."""
    install_starter_files(tmp_path, STARTER_FILES, STARTER_ASSETS, project_name='R&D "<b>Site')

    page = (tmp_path / "site" / "index.html").read_text(encoding="utf-8")
    assert "<title>R&amp;D &quot;&lt;b&gt;Site</title>" in page
    assert 'content="R&amp;D &quot;&lt;b&gt;Site"' in page
    assert (tmp_path / "WORKFLOW-LOCAL.md").read_text(encoding="utf-8") == '# Local Workflow: R&D "<b>Site\n'


def test_install_starter_files_keeps_a_name_with_control_characters_on_one_line(tmp_path: Path) -> None:
    """Each control character of a project name is written as U+FFFD, so the name cannot start a new line of a template."""
    install_starter_files(tmp_path, STARTER_FILES, STARTER_ASSETS, project_name="Site\n# Injected\x7f\tEnd")

    assert (tmp_path / "WORKFLOW-LOCAL.md").read_text(encoding="utf-8") == (
        "# Local Workflow: Site�# Injected��End\n"
    )


def test_install_starter_files_preserves_a_destination_that_exists(tmp_path: Path) -> None:
    """An existing destination keeps its content and is reported preserved; the missing files beside it are created."""
    custom = tmp_path / "site" / "index.html"
    custom.parent.mkdir()
    custom.write_text("<!doctype html><title>Custom</title>\n", encoding="utf-8")

    report = install_starter_files(tmp_path, STARTER_FILES, STARTER_ASSETS, project_name="Ignored For Existing")

    assert custom.read_text(encoding="utf-8") == "<!doctype html><title>Custom</title>\n"
    assert report.preserved == (Path("site/index.html"),)
    assert report.created == (Path("WORKFLOW-LOCAL.md"), Path("site/css/styles.css"), Path("site/checks/check.py"))


def test_install_starter_files_writes_nothing_when_a_destination_is_refused(tmp_path: Path) -> None:
    """A symbolic link on the way to a later starter file refuses the whole installation: no earlier file is written, and nothing lands behind the link."""
    project = tmp_path / "project"
    outside = tmp_path / "outside"
    project.mkdir()
    outside.mkdir()
    (project / "site").symlink_to(outside)

    with pytest.raises(ProjectConfigurationError, match="symbolic link"):
        install_starter_files(project, STARTER_FILES, STARTER_ASSETS, project_name="Unsafe")

    assert sorted(path.name for path in project.iterdir()) == ["site"]
    assert list(outside.iterdir()) == []


def test_check_starter_destinations_refuses_a_linked_directory(tmp_path: Path) -> None:
    """A starter directory that is a symbolic link is refused: a write through it would leave the project."""
    outside = tmp_path / "outside"
    project = tmp_path / "project"
    outside.mkdir()
    project.mkdir()
    (project / "site").symlink_to(outside)

    with pytest.raises(ProjectConfigurationError, match=r"site is a symbolic link"):
        check_starter_destinations(project, STARTER_FILES)


def test_check_starter_destinations_refuses_a_linked_file_even_when_it_dangles(tmp_path: Path) -> None:
    """A starter file that is a symbolic link is refused even when its target does not exist, so it is never written through."""
    (tmp_path / "WORKFLOW-LOCAL.md").symlink_to(tmp_path / "absent.md")

    with pytest.raises(ProjectConfigurationError, match=r"WORKFLOW-LOCAL\.md is a symbolic link"):
        check_starter_destinations(tmp_path, STARTER_FILES)


def test_check_starter_destinations_refuses_a_file_where_a_directory_is_needed(tmp_path: Path) -> None:
    """A regular file where a starter directory must be is refused with the path to move aside."""
    (tmp_path / "site").write_text("not a directory\n", encoding="utf-8")

    with pytest.raises(ProjectConfigurationError, match=r"site is not a directory, so .*site/index\.html cannot be created"):
        check_starter_destinations(tmp_path, STARTER_FILES)


def test_check_starter_destinations_accepts_existing_starter_files_and_directories(tmp_path: Path) -> None:
    """A project that already holds ordinary starter files and directories is accepted, and the check writes nothing into it."""
    (tmp_path / "site" / "css").mkdir(parents=True)
    (tmp_path / "site" / "index.html").write_text("<title>Mine</title>\n", encoding="utf-8")

    check_starter_destinations(tmp_path, STARTER_FILES)

    assert sorted(str(path.relative_to(tmp_path)) for path in tmp_path.rglob("*")) == [
        "site", "site/css", "site/index.html",
    ]


def test_materialize_embedded_files_raises_when_packaged_asset_missing() -> None:
    """Pure materialization fails immediately if a declared starter asset is absent from the supplied mapping."""
    with pytest.raises(ValueError, match="Missing packaged profile assets"):
        materialize_embedded_files(
            (EmbeddedFileSpec("missing.txt", Path("missing.txt")),),
            {},
            substitutions={},
            existing_paths=frozenset(),
        )


def test_materialize_embedded_files_renders_every_packaged_static_web_file() -> None:
    """Every file the static-web profile declares is packaged, and its templates leave no placeholder unsubstituted."""
    package = files(STATIC_WEB_PROFILE.materializer.package)
    declared = STATIC_WEB_PROFILE.materializer.files
    packaged = {spec.asset_name: package.joinpath(spec.asset_name).read_bytes() for spec in declared}

    writes, preserved = materialize_embedded_files(
        declared, packaged, substitutions={"{{PROJECT_NAME}}": "Class Site"}, existing_paths=frozenset(),
    )

    assert preserved == ()
    assert [destination for destination, _, _ in writes] == [spec.destination for spec in declared]
    assert all("{{" not in text for _, text, _ in writes)
    assert {destination: mode for destination, _, mode in writes}[Path("site/checks/check.py")] == 0o755


@pytest.mark.parametrize(
    ("host_os", "platform", "expected"),
    [
        ("linux", Platform.LINUX_AMD64, ()),
        ("linux", Platform.LINUX_ARM64, ("linux-arm64",)),
        ("darwin", Platform.LINUX_AMD64, ("macOS",)),
        ("darwin", Platform.LINUX_ARM64, ("linux-arm64", "macOS")),
    ],
)
def test_profile_runtime_notes_selects_the_notes_of_the_host_and_platform(
    host_os: str, platform: Platform, expected: tuple[str, ...],
) -> None:
    """A checkout gets the arm64 note only when it runs as linux-arm64 and the macOS note only on a macOS host."""
    notes = profile_runtime_notes(STATIC_WEB_PROFILE, host_os=host_os, platform=platform)

    assert len(notes) == len(expected)
    assert all(marker in note for marker, note in zip(expected, notes))


def test_profile_initialize_report_ends_a_new_project_with_its_one_final_resolution(tmp_path: Path) -> None:
    """A new project's report states what initialization wrote, then the starter files and workflow, then one resolution and the run command last."""
    report = ProfileInitializeReport(
        profile_name="static-web",
        git_repository_action="Initialized Git repository on branch main",
        git_identity_action="Confirmed host Git identity: Ada <ada@example.org>",
        initialized=_initialize_report(tmp_path, resolve=_resolve_report(tmp_path)),
        starter=StarterInstallReport(created=(Path("site/index.html"),), preserved=()),
        bootstrapped=_bootstrap_report(tmp_path),
        resolved=_resolve_report(tmp_path),
        notes=("a caveat",),
    )

    lines = report.render().splitlines()

    assert lines[:3] == [
        "Profile: static-web",
        "Initialized Git repository on branch main",
        "Confirmed host Git identity: Ada <ada@example.org>",
    ]
    assert f"Created {tmp_path / '.devcapsule' / 'devcapsule.toml'}" in lines
    assert lines.index("Created starter files:") < lines.index("Note: a caveat")
    assert [line for line in lines if line.startswith("Resolved ")] == [lines[-2]]
    assert lines[-1] == "Profile initialization complete; 'devcapsule project run' starts the capsule."
    assert not any(line.startswith("Project initialized") for line in lines)


def test_profile_initialize_report_names_the_ide_step_once_when_none_is_selected(tmp_path: Path) -> None:
    """Without an IDE the report gives one next step, to choose an IDE, and reports no resolution."""
    report = ProfileInitializeReport(
        profile_name="static-web",
        git_repository_action="Initialized Git repository on branch main",
        git_identity_action="Confirmed host Git identity: Ada <ada@example.org>",
        initialized=_initialize_report(tmp_path, resolve=None),
        starter=StarterInstallReport(created=(Path("site/index.html"),), preserved=()),
        bootstrapped=_bootstrap_report(tmp_path),
        resolved=None,
    )

    rendered = report.render()

    assert rendered.count("devcapsule project config ide IDE") == 1
    assert rendered.splitlines()[-1].startswith("Profile files initialized without an IDE selection.")
    assert "Resolved " not in rendered
    assert "Project initialized" not in rendered


def test_profile_initialize_report_says_a_standing_project_kept_its_configuration(tmp_path: Path) -> None:
    """On a standing project the report says the configuration was kept and lists the starter files it preserved."""
    report = ProfileInitializeReport(
        profile_name="static-web",
        git_repository_action="Kept existing Git repository",
        git_identity_action="Kept repository Git identity: Ada <ada@example.org>",
        initialized=None,
        starter=StarterInstallReport(created=(), preserved=(Path("site/index.html"),)),
        bootstrapped=_bootstrap_report(tmp_path),
        resolved=_resolve_report(tmp_path),
    )

    lines = report.render().splitlines()

    assert "Kept existing .devcapsule/ configuration and checkout choices." in lines
    assert lines[lines.index("Preserved existing starter files:") + 1] == "  site/index.html"
    assert "Created starter files:" not in lines
