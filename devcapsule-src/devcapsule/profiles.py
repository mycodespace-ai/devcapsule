"""Curated project initialization profiles and ``project init`` slot-value queries.

This module is pure with respect to host discovery: callers pass host facts,
packaged asset bytes, streams and dates explicitly (*Host Inputs*, rules 1-4 in
``WORKFLOW-LOCAL.md``). Profile initialization composes existing DevCapsule
primitives — manifest/lock/checkout initialization, workflow bootstrap and
checkout resolution — producing ordinary schema-2 project files with no runtime
special cases.
"""

from __future__ import annotations

from dataclasses import dataclass
import html
from pathlib import Path
from types import MappingProxyType
from typing import Mapping, Sequence

from devcapsule.configuration.authorization import current_authorization_name
from devcapsule.configuration.capabilities import requirement
from devcapsule.configuration.file_formats import ProjectConfigurationError
from devcapsule.configuration.manifest_document import Recommendations
from devcapsule.configuration.operations import (
    InitializeReport,
    InitializeRequest,
    ManifestPreset,
    ProvidedAnswer,
    ResolveReport,
)
from devcapsule.configuration.storage import atomic_write
from devcapsule.elicitation import Elicitor
from devcapsule.platforms import Platform
from devcapsule.resolution_matrix import ResolutionMatrix
from devcapsule.workflow_bootstrap import BootstrapReport

__all__ = [
    "CAPABILITY_DESCRIPTIONS",
    "INIT_QUERY_SLOTS",
    "PROFILES",
    "QUERY_TOKENS",
    "RESERVED_CHOICE_NAMES",
    "STATIC_WEB_ASSETS_PACKAGE",
    "STATIC_WEB_PROFILE",
    "EmbeddedFileSpec",
    "EmbeddedFilesMaterializer",
    "GitIdentity",
    "InitOptions",
    "PlatformNote",
    "ProfileDefinition",
    "ProfileHostFacts",
    "ProfileInitializeReport",
    "ProfilePlan",
    "StarterInstallReport",
    "check_starter_destinations",
    "elicit_git_identity",
    "init_slot_queries",
    "install_starter_files",
    "materialize_embedded_files",
    "parse_git_identity",
    "plan_profile_initialization",
    "profile_runtime_notes",
    "render_slot_query",
]

QUERY_TOKENS: frozenset[str] = frozenset({"help", "list", "?"})
RESERVED_CHOICE_NAMES: frozenset[str] = frozenset({*QUERY_TOKENS, "none"})
INIT_QUERY_SLOTS: tuple[str, ...] = ("profile", "ide", "require", "offer", "with", "platform")

STATIC_WEB_ASSETS_PACKAGE = "devcapsule.assets.project_profiles.static_web"

CAPABILITY_DESCRIPTIONS: Mapping[str, str] = MappingProxyType(
    {
        "python-ide": "JetBrains PyCharm IDE surface for Python development.",
        "java-ide": "JetBrains IntelliJ IDEA surface for Java and JVM development.",
        "xfce4-terminal": "Tabbed Xfce desktop terminal surface.",
        "eclipse-ide": "Eclipse IDE for Java Developers surface.",
        "dotnet-ide": "JetBrains Rider IDE surface for .NET development.",
        "frontend-ide": "Web and frontend IDE surface (VSCodium by default, or Visual Studio Code).",
        "vscode-ide": "Microsoft Visual Studio Code IDE surface.",
        "grok-build-ide": "Grok Build desktop app (Agents Window) IDE surface.",
        "codex-agent": "OpenAI Codex CLI coding agent.",
        "claude-code-agent": "Anthropic Claude Code CLI coding agent.",
        "antigravity-agent": "Google Antigravity CLI coding agent.",
        "grok-agent": "xAI Grok Build CLI coding agent.",
        "postgresql-client": "PostgreSQL CLI client (psql) supplied by the base image.",
        "browser-automation": "Playwright and headless Chromium for browser checks and recorded E2E runs.",
        "dotnet": ".NET SDK toolchain.",
        "gcloud": "Google Cloud CLI (gcloud, gsutil, bq) with isolated checkout state.",
        "github-cli": "GitHub CLI (gh) with isolated checkout state and optional token binding.",
        "graphviz": "Graphviz diagram layout tools (dot, neato, sfdp).",
        "python": "Python 3.12 runtime supplied by the base image.",
        "node": "Node.js 22 and npm supplied by the base image.",
        "java": "Eclipse Temurin JDK supplied by the base image.",
        "maven": "Apache Maven build tool supplied by the base image.",
        "docker-cli": "Docker CLI inside the capsule (pairs with docker-daemon authorization).",
    }
)


@dataclass(frozen=True)
class EmbeddedFileSpec:
    """One starter file packaged inside DevCapsule and materialized into a project.

    A ``template`` has its placeholders substituted. In a template whose
    destination ends in ``.html`` each substituted value is HTML-escaped.
    """

    asset_name: str
    destination: Path
    template: bool = False
    executable: bool = False


@dataclass(frozen=True)
class EmbeddedFilesMaterializer:
    """Materializer strategy that copies packaged starter files into a project."""

    package: str
    files: tuple[EmbeddedFileSpec, ...]


@dataclass(frozen=True)
class PlatformNote:
    """A caveat of a profile on one capsule platform or one host operating system.

    ``--profile help`` prints every note. The initialization report prints a
    note when the checkout meets each condition the note names; ``None``
    names no condition. ``host_os`` is a ``sys.platform`` value.
    """

    text: str
    capsule_platform: Platform | None = None
    host_os: str | None = None

    def applies(self, *, host_os: str, platform: Platform) -> bool:
        return self.capsule_platform in (None, platform) and self.host_os in (None, host_os)


@dataclass(frozen=True)
class ProfileDefinition:
    """Declarative specification of one curated project initialization profile."""

    name: str
    summary: str
    required_capabilities: tuple[str, ...]
    capability_reasons: Mapping[str, str]
    offered_capabilities: tuple[str, ...]
    recommended_ide: str
    capability_resolution: Mapping[str, str]
    checkout_ide: str
    host_recommendations: tuple[tuple[str, str], ...]
    adopted_host_authorizations: tuple[tuple[str, str], ...]
    workflow_mode: str
    platform_notes: tuple[PlatformNote, ...]
    materializer: EmbeddedFilesMaterializer


STATIC_WEB_PROFILE = ProfileDefinition(
    name="static-web",
    summary=(
        "Plain semantic HTML5, modern CSS, and vanilla JavaScript under site/ with "
        "VSCodium, Node.js, Playwright browser checks, all three coding agents, and "
        "the multiple-streams workflow."
    ),
    required_capabilities=("browser-automation", "node"),
    capability_reasons=MappingProxyType(
        {
            "browser-automation": "headless Chromium checks in site/checks/check.py verify desktop and mobile rendering",
        }
    ),
    offered_capabilities=("antigravity-agent", "claude-code-agent", "codex-agent"),
    recommended_ide="frontend-ide",
    capability_resolution=MappingProxyType({"frontend-ide": "codium"}),
    checkout_ide="codium",
    host_recommendations=(
        (
            "network",
            "Allows the host browser on Linux and WSL2 to reach the local preview server on localhost:8000.",
        ),
        (
            "host-browser",
            "Opens local preview URLs and links from inside the capsule in the host's default browser.",
        ),
    ),
    adopted_host_authorizations=(
        ("network", "host"),
        ("host-browser", "true"),
    ),
    workflow_mode="multiple-streams",
    platform_notes=(
        PlatformNote(
            "On native linux-arm64 capsules, pass --unverified (or --platform linux-amd64 on Apple Silicon) until arm64 agent/Playwright edges are recorded.",
            capsule_platform=Platform.LINUX_ARM64,
        ),
        PlatformNote(
            "On macOS Docker Desktop, the launcher runs capsules on bridge networking rather than sharing host localhost.",
            host_os="darwin",
        ),
    ),
    materializer=EmbeddedFilesMaterializer(
        package=STATIC_WEB_ASSETS_PACKAGE,
        files=(
            EmbeddedFileSpec("WORKFLOW-LOCAL.md.template", Path("WORKFLOW-LOCAL.md"), template=True),
            EmbeddedFileSpec("site_README.md", Path("site/README.md"), template=True),
            EmbeddedFileSpec("site_index.html", Path("site/index.html"), template=True),
            EmbeddedFileSpec("site_styles.css", Path("site/css/styles.css")),
            EmbeddedFileSpec("site_main.js", Path("site/js/main.js")),
            EmbeddedFileSpec("site_check.py.asset", Path("site/checks/check.py"), executable=True),
        ),
    ),
)

PROFILES: Mapping[str, ProfileDefinition] = MappingProxyType(
    {
        STATIC_WEB_PROFILE.name: STATIC_WEB_PROFILE,
    }
)


@dataclass(frozen=True)
class GitIdentity:
    """Git commit author name and email address."""

    name: str
    email: str


@dataclass(frozen=True)
class InitOptions:
    """Raw CLI inputs supplied to ``devcapsule project init`` when ``--profile`` is set."""

    profile: str
    require: tuple[str, ...] = ()
    offer: tuple[str, ...] = ()
    ide_raw: str | None = None
    capabilities: tuple[str, ...] = ()
    project_name: str | None = None
    slug: str | None = None
    creator: str | None = None
    project_mount: str | None = None
    answers: tuple[ProvidedAnswer, ...] = ()
    regenerate: bool = False
    allow_unverified: bool = False
    platform: Platform | None = None


@dataclass(frozen=True)
class ProfileHostFacts:
    """Host and directory observations gathered by the entry layer before planning."""

    directory: Path
    directory_exists: bool
    manifest_exists: bool
    git_available: bool
    git_dir_exists: bool
    enclosing_git_root: Path | None
    local_git_identity: GitIdentity | None
    host_git_identity: GitIdentity | None
    interactive: bool


@dataclass(frozen=True)
class ProfilePlan:
    """Pure execution plan for one ``project init --profile`` invocation."""

    profile: ProfileDefinition
    directory: Path
    fresh_manifest: bool
    needs_git_init: bool
    require: tuple[str, ...] = ()
    offer: tuple[str, ...] = ()
    ide: str | None = None
    agents: tuple[str, ...] = ()
    project_name: str | None = None
    slug: str | None = None
    creator: str | None = None
    project_mount: str | None = None
    answers: tuple[ProvidedAnswer, ...] = ()
    allow_unverified: bool = False
    platform: Platform | None = None
    interactive: bool = False
    preset: ManifestPreset | None = None

    def initialize_request(self, git_identity: GitIdentity) -> InitializeRequest:
        """Build the ``InitializeRequest`` once the Git identity is settled."""
        creator = self.creator if self.creator is not None else f"mailto:{git_identity.email}"
        return InitializeRequest(
            directory=self.directory,
            require=self.require,
            offer=self.offer,
            ide=self.ide,
            agents=self.agents,
            project_name=self.project_name,
            slug=self.slug,
            creator=creator,
            project_mount=self.project_mount,
            answers=self.answers,
            regenerate=False,
            allow_unverified=self.allow_unverified,
            interactive=self.interactive,
            platform=self.platform,
            preset=self.preset,
        )


@dataclass(frozen=True)
class StarterInstallReport:
    """Starter files created or preserved under a project directory."""

    created: tuple[Path, ...]
    preserved: tuple[Path, ...]


@dataclass(frozen=True)
class ProfileInitializeReport:
    """Complete user-facing outcome of ``devcapsule project init --profile``."""

    profile_name: str
    git_repository_action: str
    git_identity_action: str
    initialized: InitializeReport | None
    starter: StarterInstallReport
    bootstrapped: BootstrapReport
    resolved: ResolveReport | None
    notes: tuple[str, ...] = ()

    def render(self) -> str:
        lines = [
            f"Profile: {self.profile_name}",
            self.git_repository_action,
            self.git_identity_action,
        ]
        if self.initialized is not None:
            # The resolution and the next step are this report's own, below:
            # the workflow bootstrap changes the manifest after that initialization.
            lines.extend(self.initialized.summary_lines())
        else:
            lines.append("Kept existing .devcapsule/ configuration and checkout choices.")
        if self.starter.created:
            lines.append("Created starter files:")
            lines.extend(f"  {path}" for path in self.starter.created)
        if self.starter.preserved:
            lines.append("Preserved existing starter files:")
            lines.extend(f"  {path}" for path in self.starter.preserved)
        lines.append(self.bootstrapped.render())
        for note in self.notes:
            lines.append(f"Note: {note}")
        if self.resolved is not None:
            lines.append(self.resolved.render())
            lines.append("Profile initialization complete; 'devcapsule project run' starts the capsule.")
        else:
            lines.append(
                "Profile files initialized without an IDE selection. Choose an IDE with "
                "'devcapsule project config ide IDE', then run 'devcapsule project run'."
            )
        return "\n".join(lines)


def profile_runtime_notes(
    profile: ProfileDefinition,
    *,
    host_os: str,
    platform: Platform,
) -> tuple[str, ...]:
    """Return the profile's caveats that apply to a checkout on ``host_os`` running as ``platform``."""
    return tuple(note.text for note in profile.platform_notes if note.applies(host_os=host_os, platform=platform))


def init_slot_queries(tokens: Sequence[str]) -> tuple[str, ...]:
    """Return ``project init`` option slots queried with ``help``, ``list`` or ``?``.

    Scans raw CLI tokens prior to ``--`` so slot queries succeed before
    ``argparse`` type converters or launcher-only guards run. A slot takes
    its value from ``--slot=VALUE`` or from the token after ``--slot``.
    """
    scanned = list(tokens[: tokens.index("--")] if "--" in tokens else tokens)
    queried: list[str] = []
    for index, token in enumerate(scanned):
        if not token.startswith("--"):
            continue
        name, equals, value = token[2:].partition("=")
        if name not in INIT_QUERY_SLOTS or name in queried:
            continue
        if not equals:
            value = scanned[index + 1] if index + 1 < len(scanned) else ""
        if value.strip().lower() in QUERY_TOKENS:
            queried.append(name)
    return tuple(queried)


def render_slot_query(
    slots: Sequence[str],
    *,
    matrix: ResolutionMatrix,
    runnable_platforms: Sequence[Platform],
) -> str:
    """Format available values and one-line descriptions for queried ``init`` slots."""
    blocks: list[str] = []
    for slot in slots:
        if slot == "profile":
            blocks.append(_render_profile_choices())
        elif slot == "ide":
            blocks.append(_render_ide_choices(matrix))
        elif slot in {"require", "offer", "with"}:
            blocks.append(_render_capability_choices(slot, matrix))
        elif slot == "platform":
            blocks.append(_render_platform_choices(runnable_platforms))
        else:
            raise ValueError(f"Unsupported init query slot {slot!r}.")
    return "\n\n".join(blocks)


def _render_profile_choices() -> str:
    lines = ["Available profiles for 'devcapsule project init --profile PROFILE':"]
    width = max(len(name) for name in PROFILES)
    for name, profile in PROFILES.items():
        lines.append(f"  {name.ljust(width)}  {profile.summary}")
        lines.append(
            f"  {' ' * width}  Requires: {', '.join(profile.required_capabilities)}; "
            f"offers: {', '.join(profile.offered_capabilities)}; IDE: {profile.checkout_ide}; "
            f"workflow: {profile.workflow_mode}."
        )
        adopted = ", ".join(f"{key}={value}" for key, value in profile.adopted_host_authorizations)
        if adopted:
            lines.append(f"  {' ' * width}  Adopts host settings: {adopted} (override with --authorize NAME VALUE).")
        for note in profile.platform_notes:
            lines.append(f"  {' ' * width}  Note: {note.text}")
    return "\n".join(lines)


def _render_ide_choices(matrix: ResolutionMatrix) -> str:
    surfaces = matrix.ide_capabilities()
    rows: list[tuple[str, str]] = []
    for capability in surfaces:
        providers = matrix.providers(capability)
        alias_note = f" (providers/aliases: {', '.join(providers)})" if providers else ""
        description = CAPABILITY_DESCRIPTIONS.get(capability, "IDE surface.")
        rows.append((capability, f"{description}{alias_note}"))
    rows.append(("none", "Initialize without choosing a checkout IDE yet."))
    width = max(len(name) for name, _ in rows)
    lines = ["Available values for 'devcapsule project init --ide IDE':"]
    lines.extend(f"  {name.ljust(width)}  {desc}" for name, desc in rows)
    return "\n".join(lines)


def _render_capability_choices(slot: str, matrix: ResolutionMatrix) -> str:
    ide_set = set(matrix.ide_capabilities())
    rows: list[tuple[str, str]] = []
    for name in matrix.capabilities():
        if slot in {"offer", "with"} and name in ide_set:
            continue
        description = CAPABILITY_DESCRIPTIONS.get(name, "Project capability.")
        rows.append((name, description))
    if slot == "offer":
        rows.append(("none", "Clear a profile's default offered capabilities (with --profile)."))
    width = max(len(name) for name, _ in rows)
    heading = {
        "require": "Available capabilities for 'devcapsule project init --require CAPABILITY' (supports NAME>=VERSION):",
        "offer": "Available capabilities for 'devcapsule project init --offer CAPABILITY':",
        "with": "Available checkout capabilities for 'devcapsule project init --with CAPABILITY':",
    }[slot]
    lines = [heading]
    lines.extend(f"  {name.ljust(width)}  {desc}" for name, desc in rows)
    return "\n".join(lines)


def _render_platform_choices(runnable_platforms: Sequence[Platform]) -> str:
    lines = ["Available capsule platforms on this host for 'devcapsule project init --platform PLATFORM':"]
    if not runnable_platforms:
        lines.append("  (none)")
        return "\n".join(lines)
    native = runnable_platforms[0]
    width = max(len(str(platform)) for platform in runnable_platforms)
    for platform in runnable_platforms:
        role = "native default" if platform is native else "emulated"
        lines.append(f"  {str(platform).ljust(width)}  Run this project as {platform} ({role}).")
    return "\n".join(lines)


def plan_profile_initialization(
    options: InitOptions,
    facts: ProfileHostFacts,
    matrix: ResolutionMatrix,
) -> ProfilePlan:
    """Validate inputs and produce a ``ProfilePlan`` without touching the host."""
    profile_key = options.profile.strip()
    profile = PROFILES.get(profile_key)
    if profile is None:
        known = ", ".join(sorted(PROFILES))
        raise ProjectConfigurationError(
            f"Unknown profile {options.profile!r}; available profiles: {known}. "
            "Run 'devcapsule project init --profile help' for details."
        )
    if options.regenerate:
        raise ProjectConfigurationError(
            "--profile cannot be combined with --regenerate; run 'devcapsule project init --regenerate' without --profile."
        )
    if not facts.directory_exists:
        raise ProjectConfigurationError(f"Project directory does not exist: {facts.directory}")
    if not facts.git_available:
        raise ProjectConfigurationError(
            "Git was not found on PATH; install Git on the host before running 'devcapsule project init --profile'."
        )
    if not facts.git_dir_exists and facts.enclosing_git_root is not None:
        raise ProjectConfigurationError(
            f"{facts.directory} is inside an existing Git repository at {facts.enclosing_git_root}; "
            "run 'devcapsule project init --profile' at the repository root or in a new directory outside it."
        )
    if facts.manifest_exists:
        _reject_overrides_on_standing_project(options, facts.directory)
        return ProfilePlan(
            profile=profile,
            directory=facts.directory,
            fresh_manifest=False,
            needs_git_init=not facts.git_dir_exists,
            interactive=facts.interactive,
        )

    merged_require, required_canonical = _merge_requirements(profile.required_capabilities, options.require, matrix)
    merged_offer, offered_canonical = _merge_offers(
        profile.offered_capabilities,
        options.offer,
        matrix=matrix,
        excluded_canonical=required_canonical,
    )
    ide = _resolve_profile_ide(options.ide_raw, profile.checkout_ide, matrix)
    policy_canonical = required_canonical | offered_canonical
    personal_agents = _merge_personal_capabilities(options.capabilities, matrix=matrix, policy_canonical=policy_canonical)

    project_name = options.project_name if options.project_name is not None else facts.directory.name
    merged_answers = _merge_profile_answers(options.answers, profile.adopted_host_authorizations)
    preset = ManifestPreset(
        capability_reasons=dict(profile.capability_reasons),
        capability_resolution=dict(profile.capability_resolution),
        recommendations=Recommendations(ide=profile.recommended_ide),
        host_recommendations=profile.host_recommendations,
        workflow_mode=profile.workflow_mode,
    )
    return ProfilePlan(
        profile=profile,
        directory=facts.directory,
        fresh_manifest=True,
        needs_git_init=not facts.git_dir_exists,
        require=merged_require,
        offer=merged_offer,
        ide=ide,
        agents=personal_agents,
        project_name=project_name,
        slug=options.slug,
        creator=options.creator,
        project_mount=options.project_mount,
        answers=merged_answers,
        allow_unverified=options.allow_unverified,
        platform=options.platform,
        interactive=facts.interactive,
        preset=preset,
    )


def _reject_overrides_on_standing_project(options: InitOptions, directory: Path) -> None:
    supplied = any(
        (
            options.require,
            options.offer,
            options.ide_raw is not None,
            options.capabilities,
            options.project_name is not None,
            options.slug is not None,
            options.creator is not None,
            options.project_mount is not None,
            options.answers,
            options.allow_unverified,
            options.platform is not None,
        )
    )
    if supplied:
        raise ProjectConfigurationError(
            f"{directory} already has .devcapsule/devcapsule.toml; '--profile' on an existing project "
            "repairs missing Git, starter and workflow files only. Change configuration with 'devcapsule project config'."
        )


def _expand_tokens(entries: Sequence[str]) -> list[str]:
    tokens: list[str] = []
    for entry in entries:
        tokens.extend(entry.split())
    return tokens


def _merge_requirements(
    defaults: Sequence[str],
    overrides: Sequence[str],
    matrix: ResolutionMatrix,
) -> tuple[tuple[str, ...], frozenset[str]]:
    by_canonical: dict[str, tuple[str, str | None]] = {}
    for item in defaults:
        name, minimum = requirement(item)
        canonical = matrix.canonical_name(name)
        by_canonical[canonical] = (canonical, minimum)
    for item in _expand_tokens(overrides):
        if item.strip().lower() == "none":
            raise ProjectConfigurationError(
                "A profile's required capabilities cannot be cleared with '--require none'; "
                "run 'devcapsule project init' without '--profile' for a blank capability list."
            )
        name, minimum = requirement(item)
        canonical = matrix.canonical_name(name)
        if matrix.is_ide(canonical):
            raise ProjectConfigurationError("Use init --ide for an IDE choice; --require declares shared tools.")
        by_canonical[canonical] = (canonical, minimum)
    rendered = tuple(
        f"{canonical}>={minimum}" if minimum is not None else canonical
        for canonical, minimum in sorted(by_canonical.values())
    )
    return rendered, frozenset(by_canonical)


def _merge_offers(
    defaults: Sequence[str],
    overrides: Sequence[str],
    *,
    matrix: ResolutionMatrix,
    excluded_canonical: frozenset[str],
) -> tuple[tuple[str, ...], frozenset[str]]:
    expanded = _expand_tokens(overrides)
    if expanded:
        if all(token.strip().lower() == "none" for token in expanded):
            return (), frozenset()
        if any(token.strip().lower() == "none" for token in expanded):
            raise ProjectConfigurationError("Cannot combine 'none' with capability names in '--offer'.")
        source: Sequence[str] = expanded
    else:
        source = defaults

    chosen: set[str] = set()
    for item in source:
        name, minimum = requirement(item)
        if minimum is not None:
            raise ProjectConfigurationError("A minimum belongs on a required capability, not an optional one.")
        canonical = matrix.canonical_name(name)
        if matrix.is_ide(canonical):
            raise ProjectConfigurationError("Use init --ide for an IDE choice; --offer declares optional project tools.")
        if canonical not in excluded_canonical:
            chosen.add(canonical)
    ordered = tuple(sorted(chosen))
    return ordered, frozenset(ordered)


def _resolve_profile_ide(ide_raw: str | None, default_ide: str, matrix: ResolutionMatrix) -> str:
    candidate = default_ide if ide_raw is None else ide_raw.strip()
    if candidate.lower() == "none":
        return "none"
    surfaces = list(matrix.ide_capabilities())
    by_component = {matrix.resolve_provider(name): name for name in surfaces}
    resolved = by_component.get(candidate, candidate)
    if resolved not in surfaces:
        raise ProjectConfigurationError(f"Unknown IDE {candidate!r}; choose one of {', '.join(surfaces)}.")
    return resolved


def _merge_personal_capabilities(
    capabilities: Sequence[str],
    *,
    matrix: ResolutionMatrix,
    policy_canonical: frozenset[str],
) -> tuple[str, ...]:
    chosen: set[str] = set()
    for item in _expand_tokens(capabilities):
        canonical = matrix.canonical_name(item)
        if matrix.is_ide(canonical):
            raise ProjectConfigurationError("Use init --ide for an IDE choice; --with adds other capabilities.")
        if canonical not in policy_canonical:
            chosen.add(canonical)
    return tuple(sorted(chosen))


def _merge_profile_answers(
    user_answers: Sequence[ProvidedAnswer],
    adopted_host_authorizations: Sequence[tuple[str, str]],
) -> tuple[ProvidedAnswer, ...]:
    user_authorized = {
        current_authorization_name(answer.name)
        for answer in user_answers
        if answer.family == "authorize"
    }
    adopted = [
        ProvidedAnswer(family="authorize", name=name, value=value)
        for name, value in adopted_host_authorizations
        if current_authorization_name(name) not in user_authorized
    ]
    return (*user_answers, *adopted)


def parse_git_identity(name: str | None, email: str | None) -> GitIdentity | None:
    """Return a validated ``GitIdentity`` when both name and email are well-formed."""
    if name is None or email is None:
        return None
    try:
        clean_name = _non_empty_validator("Git author name")(name)
        clean_email = _email_validator(email)
    except ProjectConfigurationError:
        return None
    return GitIdentity(name=clean_name, email=clean_email)


def elicit_git_identity(elicitor: Elicitor, facts: ProfileHostFacts) -> tuple[GitIdentity, str]:
    """Confirm or elicit the repository's Git author identity without writing to disk."""
    if facts.local_git_identity is not None:
        identity = facts.local_git_identity
        return identity, f"Kept repository Git identity: {identity.name} <{identity.email}>"

    if facts.host_git_identity is not None:
        host = facts.host_git_identity
        confirm = elicitor.seek(
            "git-host-identity",
            description=f'Use host Git identity "{host.name} <{host.email}>" for this project? (yes/no)',
            remedy='git config --global user.name "Your Name" && git config --global user.email "you@example.org"',
            empty_answer="yes",
            omitted_answer="yes",
            validate=_yes_no_validator("git-host-identity"),
        )
        if confirm is None:
            elicitor.finish(require_all_consumed=False)
            raise AssertionError("an unanswered git-host-identity question must fail the elicitation")
        if confirm.value == "yes":
            return host, f"Confirmed host Git identity: {host.name} <{host.email}>"

    name_answer = elicitor.seek(
        "git-user-name",
        description="Git author name for commits in this project",
        remedy='git config --global user.name "Your Name"',
        validate=_non_empty_validator("Git author name"),
    )
    email_answer = elicitor.seek(
        "git-user-email",
        description="Git author email address for commits in this project",
        remedy='git config --global user.email "you@example.org"',
        validate=_email_validator,
    )
    if elicitor.missing():
        elicitor.finish(require_all_consumed=False)
    assert name_answer is not None and email_answer is not None
    chosen = GitIdentity(name=name_answer.value, email=email_answer.value)
    return chosen, f"Recorded Git identity: {chosen.name} <{chosen.email}>"


def _yes_no_validator(label: str):
    def validate(value: str) -> str:
        candidate = value.strip().lower()
        if candidate in {"yes", "y"}:
            return "yes"
        if candidate in {"no", "n"}:
            return "no"
        raise ProjectConfigurationError(f"Question {label!r} accepts yes or no.")

    return validate


def _non_empty_validator(label: str):
    def validate(value: str) -> str:
        cleaned = value.strip()
        if not cleaned or "\x00" in cleaned or "\n" in cleaned or "\r" in cleaned:
            raise ProjectConfigurationError(f"{label} must be a non-empty single-line string.")
        return cleaned

    return validate


def _email_validator(value: str) -> str:
    cleaned = value.strip()
    if (
        not cleaned
        or any(ch.isspace() or ch == "\x00" for ch in cleaned)
        or "@" not in cleaned
        or cleaned.startswith("@")
        or cleaned.endswith("@")
    ):
        raise ProjectConfigurationError("Git author email must be a valid address such as you@example.org.")
    return cleaned


def materialize_embedded_files(
    files: Sequence[EmbeddedFileSpec],
    assets: Mapping[str, bytes],
    *,
    substitutions: Mapping[str, str],
    existing_paths: frozenset[Path],
) -> tuple[tuple[tuple[Path, str, int], ...], tuple[Path, ...]]:
    """Compute starter file writes and preserved paths without touching the filesystem.

    Each write is ``(destination, text, mode)``. A template in an ``.html``
    destination takes its substituted values HTML-escaped: a value is text,
    never markup.
    """
    missing = {spec.asset_name for spec in files} - set(assets)
    if missing:
        raise ValueError(f"Missing packaged profile assets: {', '.join(sorted(missing))}")
    writes: list[tuple[Path, str, int]] = []
    preserved: list[Path] = []
    for spec in files:
        if spec.destination in existing_paths:
            preserved.append(spec.destination)
            continue
        text = assets[spec.asset_name].decode("utf-8")
        if spec.template:
            as_html = spec.destination.suffix == ".html"
            for placeholder, value in substitutions.items():
                text = text.replace(placeholder, html.escape(value) if as_html else value)
        mode = 0o755 if spec.executable else 0o644
        writes.append((spec.destination, text, mode))
    return tuple(writes), tuple(preserved)


def check_starter_destinations(project: Path, files: Sequence[EmbeddedFileSpec]) -> None:
    """Refuse a starter destination that ``install_starter_files`` could not write safely.

    A destination that is a symbolic link, or lies under one, would be
    written outside ``project``. A destination under a path that is not a
    directory cannot be created. Reads ``project`` and writes nothing, so a
    caller runs it before its first write.
    """
    for spec in files:
        for part in (spec.destination, *spec.destination.parents):
            if part == Path("."):
                continue
            path = project / part
            if path.is_symlink():
                raise ProjectConfigurationError(
                    f"Starter path {path} is a symbolic link; refusing to write through it."
                )
            if part != spec.destination and path.exists() and not path.is_dir():
                raise ProjectConfigurationError(
                    f"Starter path {path} is not a directory, so {project / spec.destination} cannot be created; "
                    "move it aside and run the command again."
                )


def install_starter_files(
    project: Path,
    files: Sequence[EmbeddedFileSpec],
    assets: Mapping[str, bytes],
    *,
    project_name: str,
) -> StarterInstallReport:
    """Materialize starter files into ``project``, preserving every destination that already exists.

    Refuses as ``check_starter_destinations`` does, before the first write.
    A control character in ``project_name`` is written as U+FFFD, so a name
    stays on the one line each template gives it.
    """
    check_starter_destinations(project, files)
    clean_name = "".join("\ufffd" if ord(ch) < 0x20 or ch == "\x7f" else ch for ch in project_name)
    existing = {spec.destination for spec in files if (project / spec.destination).exists()}
    writes, preserved = materialize_embedded_files(
        files,
        assets,
        substitutions={"{{PROJECT_NAME}}": clean_name},
        existing_paths=frozenset(existing),
    )
    created: list[Path] = []
    for relative, text, mode in writes:
        atomic_write(project / relative, text, mode=mode)
        created.append(relative)
    return StarterInstallReport(created=tuple(created), preserved=preserved)
