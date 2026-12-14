"""Wrap Git checkouts and URLs as submodules without configuring the foreign trees.

Check the full list locally, then let Git register existing directories
or clone URLs. Initialize or extend the project once. Declare all sources
together and render guidance from the resulting manifest. A retry reuses
registered submodules, including ones left by an interrupted first run.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
import shlex
import subprocess
from typing import Any, Callable, Mapping, Sequence, TextIO

from devcapsule.cli_grammar import Option, options_of
from devcapsule.compat import CliError
from devcapsule.git_metadata import git, gitlinks, is_worktree_root, mappings
from devcapsule.configuration.capabilities import meets_minimum, requirement
from devcapsule.configuration.file_formats import ProjectConfigurationError
from devcapsule.configuration.manifest import current_manifest
from devcapsule.configuration.operations import InitializeReport, InitializeRequest, ProvidedAnswer, initialize_project
from devcapsule.configuration.owner_commands import declare_sources, edit_capabilities, require_tools
from devcapsule.configuration.sources import WrappedSource, WrappedSources, source_path
from devcapsule.configuration.storage import load_toml
from devcapsule.configuration.wrap_grammar import WRAP

__all__ = ["repository_name", "shareable_origin", "carries_credential", "WrapRequest", "WrapReport", "wrap_project", "GUIDANCE_MARKER",
           "render_agents", "render_readme", "check_tools", "git_failure", "staging_refusal"]

# The first line of every file wrap writes: the one it may rewrite.
GUIDANCE_MARKER = "<!-- Written by `devcapsule project wrap`; regenerated on every wrap. Keep your own notes in another file. -->"

@dataclass(frozen=True)
class WrapRequest:
    """Everything ``devcapsule project wrap`` collected from its command line."""

    directory: Path
    sources: tuple[str, ...]
    # The catalog's own name for a tool. It raises for a tool the catalog does not know.
    canonical_tool: Callable[[str], str]
    path: str | None = None
    upstream: str | None = None
    require: tuple[str, ...] = ()
    # The owner's own checkout, as for init: never in the manifest.
    ide: str | None = None
    agents: tuple[str, ...] = ()
    project_name: str | None = None
    slug: str | None = None
    creator: str | None = None
    project_mount: str | None = None
    answers: tuple[ProvidedAnswer, ...] = ()
    allow_unverified: bool = False
    interactive: bool | None = None


@dataclass(frozen=True)
class WrapReport:
    """What one wrap did, in the order it did it."""

    submodule_actions: tuple[str, ...]
    initialized: InitializeReport | None
    capability_lines: tuple[str, ...]
    source_lines: tuple[str, ...]
    guidance: tuple[str, ...]
    next_steps: tuple[str, ...]

    def render(self) -> str:
        lines = list(self.submodule_actions)
        if self.initialized is not None:
            lines.append(self.initialized.render())
        lines.extend(self.capability_lines)
        lines.extend(self.source_lines)
        lines.extend(self.guidance)
        lines.append("Next: " + " ".join(self.next_steps))
        return "\n".join(lines)


def wrap_project(request: WrapRequest, *, input_stream: TextIO | None = None, output_stream: TextIO | None = None) -> WrapReport:
    """Add the requested sources and configure one shared wrapper."""
    root = request.directory.expanduser().resolve()
    _require_repository_root(root)
    manifest_path = root / ".devcapsule" / "devcapsule.toml"
    needed = _strongest(request.require)
    check_tools(needed, request.agents, request.canonical_tool, initialized=manifest_path.is_file())
    plan = _plan(root, request)
    paths = tuple(item.path for item in plan)
    actions = tuple(_add_submodule(root, item) for item in plan)
    initialized: InitializeReport | None = None
    capability_lines: list[str] = []
    if not manifest_path.is_file():
        try:
            initialized = initialize_project(
                InitializeRequest(directory=root, require=needed, ide=request.ide, agents=request.agents,
                                  project_name=request.project_name, slug=request.slug, creator=request.creator,
                                  project_mount=request.project_mount, answers=request.answers,
                                  allow_unverified=request.allow_unverified, interactive=request.interactive,
                                  reason_syntax=_reason_syntax()),
                input_stream=input_stream, output_stream=output_stream,
            )
        except (CliError, KeyboardInterrupt) as exc:
            raise ProjectConfigurationError(
                f"Initialization did not finish: {exc or 'interrupted'}. The submodule registration for {', '.join(paths)} remains. "
                "Rerun wrap with the missing answers; if configuration files already exist, complete 'project init' first."
            ) from exc
    else:
        manifest = current_manifest(load_toml(manifest_path), manifest_path).document()
        declared = dict(requirement(value) for value in manifest["capabilities"].get("required", []))
        missing = []
        for value in needed:
            name, minimum = requirement(value)
            if name not in declared or (minimum and not meets_minimum(declared[name], minimum)):
                missing.append(value)
        if missing:
            if any(">=" in value for value in missing):
                change = edit_capabilities(root, "require", missing, allow_unverified=request.allow_unverified)
            else:
                change = require_tools(root, missing, allow_unverified=request.allow_unverified)
            capability_lines.append(change.splitlines()[0])
    source_lines = declare_sources(root, paths, upstream=request.upstream)
    manifest = current_manifest(load_toml(manifest_path), manifest_path).document()
    guidance = _write_guidance(root, manifest)
    next_steps = ("Review and commit the submodules, .gitmodules, .devcapsule/, skills, AGENTS.md and README.md,",
                  "then 'devcapsule project run' opens the capsule.")
    return WrapReport(actions, initialized, tuple(capability_lines), source_lines, guidance, next_steps)


def _require_repository_root(root: Path) -> None:
    completed = _git(root, "rev-parse", "--show-toplevel", check=False)
    if completed.returncode != 0:
        raise ProjectConfigurationError(
            f"{git_failure(completed)}\n\n{root} is not a Git repository; 'git init' there first, then wrap."
        )
    top = Path(completed.stdout.strip()).resolve()
    if top != root:
        raise ProjectConfigurationError(f"Wrap at the repository's top level, {top}, where the manifest lives; {root} is inside it.")


def check_tools(require: Sequence[str], selected: Sequence[str], canonical_tool: Callable[[str], str], *,
                initialized: bool) -> None:
    """Refuse a tool that the catalog does not know, before any Git write.

    ``require`` is the normalized list, one requirement per capability.
    The first initialization reads ``none``, alone and without a minimum,
    as no requirement. Beside another requirement, with a minimum, or on
    an initialized wrapper, ``none`` is an unknown tool.
    """
    alone = len(require) == 1 and require[0].lower() == "none"
    if initialized or not alone:
        for value in require:
            name, _minimum = requirement(value)
            canonical_tool(name)
    for name in selected:
        canonical_tool(name)


def _reason_syntax() -> str:
    """How wrap's own grammar writes the reason of an authorization."""
    option = options_of(WRAP.command("wrap"))["--authorize"]
    assert isinstance(option, Option) and option.qualifier is not None
    marker, label = option.qualifier
    return f'{marker} "{label}"'


def _strongest(values: tuple[str, ...]) -> tuple[str, ...]:
    """One requirement per capability, parsed before any Git write. The highest minimum wins in any order."""
    best: dict[str, str | None] = {}
    for value in values:
        name, minimum = requirement(value)
        if name not in best or (minimum is not None and not meets_minimum(best[name], minimum)):
            best[name] = minimum
    return tuple(name if minimum is None else f"{name}>={minimum}" for name, minimum in best.items())


def repository_name(url: str) -> str:
    """The last path segment of a Git URL without ``.git``: ``RobotCode2025Public`` from its GitHub URL."""
    trimmed = url.rstrip("/")
    name = trimmed.rsplit("/", 1)[-1].rsplit(":", 1)[-1]
    name = name[:-4] if name.endswith(".git") else name
    if not name:
        raise ProjectConfigurationError(f"Cannot name a directory after {url!r}; give --path NAME.")
    return name


@dataclass(frozen=True)
class _Source:
    path: str
    url: str
    registered: bool
    local: bool


def _plan(root: Path, request: WrapRequest) -> tuple[_Source, ...]:
    """Resolve the whole batch and check local conflicts before the first Git write."""
    if not request.sources:
        raise ProjectConfigurationError("Give at least one directory or Git URL.")
    if len(request.sources) != 1 and (request.path is not None or request.upstream is not None):
        raise ProjectConfigurationError("--path and --upstream apply to one source. Wrap that source separately.")
    # Typed addresses reach .gitmodules, the manifest and the guidance, all committed. Never echo a refused one.
    remedy = ("Give the address without it and let a Git credential helper or an SSH key authenticate. "
              "Nothing was registered.")
    if request.upstream is not None and carries_credential(request.upstream):
        raise ProjectConfigurationError(f"The --upstream address carries a credential or a query. {remedy}")
    for position, value in enumerate(request.sources, 1):
        if carries_credential(value):
            raise ProjectConfigurationError(f"Source {position} carries a credential or a query in its address. {remedy}")
    modules = mappings(root)
    links = gitlinks(root)
    occupied = {link.path for link in links} | set(modules)
    names = {module.name: path for path, module in modules.items()}
    planned: dict[str, _Source] = {}
    for value in request.sources:
        path, url = _operand(root, value, request.path)
        WrappedSources.read({"sources": {path: WrappedSource(path, request.upstream).document()}})
        target = root / path
        if path in planned or any(other.startswith(path + "/") or path.startswith(other + "/")
                                  for other in occupied | planned.keys()):
            raise ProjectConfigurationError(f"Duplicate or overlapping submodule path {path}. Give separate paths.")
        if path.split("/")[0] in {".devcapsule", ".agents", ".claude", "AGENTS.md", "README.md", ".gitmodules"}:
            raise ProjectConfigurationError(f"{path} conflicts with wrapper files. Choose another directory.")
        for part in Path(path).parts:
            if part.lower() == ".git":
                raise ProjectConfigurationError(f"{path} enters Git metadata. Choose another directory.")
        for parent in target.parents:
            if parent == root:
                break
            if (parent / ".git").exists() or (parent.exists() and not parent.is_dir()):
                raise ProjectConfigurationError(f"{path} crosses a file or another Git checkout.")
        if target.resolve() != target or target.is_symlink():
            raise ProjectConfigurationError(f"{path} passes through a symlink. Choose a directory inside the wrapper.")
        pins = [link for link in links if link.path == path]
        if any(link.stage for link in pins):
            raise ProjectConfigurationError(f"Resolve the Git index conflict at {path} before wrapping.")
        module = modules.get(path)
        if pins and (not module or not module.url):
            raise ProjectConfigurationError(
                f"{path} is a gitlink without a URL. Review it in interactive 'devcapsule project run' "
                "or restore its .gitmodules mapping before wrapping."
            )
        if module is not None:
            if not pins or not module.url:
                raise ProjectConfigurationError(f"{path} has an incomplete .gitmodules registration. Check the index and URL.")
            if url is not None and module.url != url:
                raise ProjectConfigurationError(f"{path} is registered with a different URL. Give another --path.")
            if (target / ".git").exists() and not is_worktree_root(target):
                raise ProjectConfigurationError(f"Check the registered Git checkout at {path} before wrapping.")
            planned[path] = _Source(path, module.url, True, url is None)
            continue
        if path in names or git(root, "ls-files", "--", path):
            raise ProjectConfigurationError(f"{path} collides with a submodule name or tracked wrapper files.")
        if url is None:
            planned[path] = _Source(path, _checkout_origin(target), False, True)
        elif target.exists():
            raise ProjectConfigurationError(
                f"{target} exists and is not a submodule added from that URL; inspect any partial clone, "
                "then give another --path or name the checkout explicitly."
            )
        else:
            # Git names a new submodule after its path and refuses to clone over a module directory of that name.
            leftover = root / git(root, "rev-parse", "--git-path", f"modules/{path}").removesuffix("\n")
            if leftover.exists():
                raise ProjectConfigurationError(
                    f"Git already keeps a module directory for {path} at {leftover}, left by a removed submodule or "
                    "an interrupted clone. Inspect it, then remove it or choose another --path."
                )
            planned[path] = _Source(path, url, False, False)
        _check_add(root, planned[path])
    return tuple(planned.values())


def _check_add(root: Path, source: _Source) -> None:
    """Ask the wrapper's Git whether it can stage the path, before registering any source."""
    path = source.path
    result = _git(root, "add", "--dry-run", "--ignore-missing", "--no-warn-embedded-repo", "--", path, check=False)
    if not result.returncode:
        return

    # Keep the original error even when an explanatory probe fails.
    formats = None
    if source.local:
        outer = _git(root, "rev-parse", "--show-object-format", check=False)
        inner = _git(root / path, "rev-parse", "--show-object-format", check=False)
        if not (inner.returncode or outer.returncode):
            formats = (inner.stdout.strip(), outer.stdout.strip())
    ignored = _git(root, "check-ignore", "--quiet", "--", path, check=False).returncode == 0
    advice = staging_refusal(path, formats=formats, ignored=ignored)
    raise ProjectConfigurationError(f"{git_failure(result)}\n\n{advice}")


def staging_refusal(path: str, *, formats: tuple[str, str] | None, ignored: bool) -> str:
    """Explain a refused path from facts, independently of Git's diagnostic language.

    When available, formats are the existing checkout's and the wrapper's, respectively.
    """
    if formats is not None and formats[0] != formats[1]:
        inner, outer = formats
        return (f"{path} uses {inner} but the wrapper uses {outer}. Git cannot store that commit as a submodule pin. "
                "Keep sources with different Git object formats in separate wrappers. Nothing was registered.")
    if ignored:
        advice = "Check the wrapper's ignore rules. "
    elif formats is not None:
        advice = f"HEAD resolved inside {path}, but the wrapper could not stage it. "
    else:
        advice = ""
    return f"Git cannot add {path} to the wrapper. {advice}Nothing was registered."


def _operand(root: Path, value: str, override: str | None) -> tuple[str, str | None]:
    """A local working directory is its own destination. Bare repositories remain clone sources."""
    if not value.strip() or value.startswith("-") or not value.isprintable():
        raise ProjectConfigurationError("Invalid directory or repository URL.")
    local = root / value
    if local.is_absolute() and not local.is_relative_to(root) and local.resolve().is_relative_to(root):
        # The same checkout named through another spelling of the wrapper's own path, such as a symlinked parent.
        local = local.resolve()
    if "://" in value or re.match(r"^(?:[^/@:]+@)?[^/:]+:", value):
        url = value
    elif local.is_absolute() and not local.is_relative_to(root) and is_worktree_root(local):
        # Absolute paths outside the wrapper have always been Git clone sources.
        url = value
    elif (local / "HEAD").is_file() and (local / "objects").is_dir() and not (local / ".git").exists() and (
        git(local, "rev-parse", "--is-bare-repository") == "true\n"
    ):
        url = str(local.resolve())
    else:
        if not local.is_relative_to(root) or ".." in local.parts:
            raise ProjectConfigurationError("A checkout must be inside the wrapper. Place it there first or give a clone URL.")
        path = source_path(local.relative_to(root).as_posix(), field_name="directory")
        if override is not None and override != path:
            raise ProjectConfigurationError("--path cannot move a checkout. Name its existing directory.")
        return path, None
    return source_path(override if override is not None else repository_name(url), field_name="--path"), url


def _checkout_origin(target: Path) -> str:
    """Only copy a usable fetch address from a standalone checkout, never a credential."""
    if not is_worktree_root(target):
        raise ProjectConfigurationError(f"{target} must be an existing Git checkout root or give a clone URL.")
    if not (target / ".git").is_dir():
        raise ProjectConfigurationError(f"{target} uses external Git metadata. Register its submodule with Git first.")
    if not git(target, "rev-parse", "--verify", "--quiet", "HEAD^{commit}", missing=True):
        raise ProjectConfigurationError(f"{target} needs a commit before it can be a submodule.")
    origin = git(target, "config", "--local", "--no-includes", "--get-all", "remote.origin.url", missing=True).removesuffix("\n")
    if not shareable_origin(origin):
        raise ProjectConfigurationError(
            f"{target} needs one shareable origin URL without embedded credentials. Check git remote -v before wrapping."
        )
    return origin


_PASSWORD_ONLY = {"ssh", "git+ssh", "ssh+git"}


def carries_credential(address: str) -> bool:
    """Whether an address someone typed, or an old record holds, would publish a secret if copied.

    True for ``scheme://`` with a password, with any user outside the SSH schemes, or with a query, and
    for ``user:password@host:path``. A ``file`` address, a path with or without spaces, ``user@host:path``
    and an SSH user name are not credentials. This recognizes the unsafe forms only; whether Git accepts
    the rest is Git's question.
    """
    scheme, separator, rest = address.partition("://")
    if not separator or "/" in scheme:
        return re.match(r"[^/:@\s]+:[^/:@\s]+@[^/:@\s]+:", address) is not None
    if scheme.lower() == "file":
        return False
    authority = re.split(r"[/?#]", rest, maxsplit=1)[0]
    user, at, _host = authority.rpartition("@")
    if at and (":" in user or scheme.lower() not in _PASSWORD_ONLY):
        return True
    return "?" in rest


_WITHHELD = "(withheld: the recorded address carries a credential)"


def _shown(address: str) -> str:
    """An address for a report or the guidance; one that carries a credential is named, never copied."""
    return _WITHHELD if carries_credential(address) else address


def shareable_origin(origin: str) -> bool:
    """Whether a checkout's origin may be copied into ``.gitmodules`` and the guidance, which are committed.

    Accept one printable fetch address: ``http``, ``https`` or ``git`` with a bare host, ``ssh`` or the
    ``host:path`` form with at most a user name, ``file`` or an absolute path. Refuse a password, a user
    in an HTTP address, a query, a fragment, several values and a relative path. The caller never echoes
    a refused value.
    """
    return origin.isprintable() and re.fullmatch(
        r"(?:(?:https?|git)://[\w.-]+(?::\d+)?/|ssh://(?:[\w.-]+@)?[\w.-]+(?::\d+)?/|"
        r"(?:[\w.-]+@)?[\w.-]+:(?!//)|(?:file://)?/)[^?#\\\s:]+", origin
    ) is not None


def _add_submodule(root: Path, source: _Source) -> str:
    path, url = source.path, source.url
    if source.registered:
        secret = carries_credential(url)
        if not (root / path / ".git").exists():
            update = _git(root, "submodule", "update", "--init", "--", path, check=False)
            if update.returncode:
                raise ProjectConfigurationError(git_failure(update, withhold_output=secret))
        if secret:
            return (f"Kept the submodule {path}. Its address in .gitmodules carries a credential and is not shown. "
                    "Replace it with a shareable address before committing.")
        return f"Kept the submodule {path}, already added from {url}."
    try:
        _git(root, "submodule", "add", "--", url, path)
    except ProjectConfigurationError as exc:
        raise ProjectConfigurationError(
            f"{exc}\n\nGit may have left a partial submodule at {path}. No files were removed. "
            "Earlier submodules remain. Inspect the path, .gitmodules and Git's modules directory, then rerun wrap."
        ) from exc
    action = "Registered the existing checkout" if source.local else "Added the submodule"
    return f"{action} {path} from {url}."


def git_failure(result: subprocess.CompletedProcess[str], *, withhold_output: bool = False) -> str:
    """Show the reproducible Git invocation and its diagnostic, preserving multiline output."""
    command = shlex.join(_shown(arg) for arg in result.args)
    if withhold_output:
        detail = ("Git's output is withheld because the address in .gitmodules carries a credential. "
                  "Replace it with a shareable address, then rerun wrap.")
    else:
        streams = [stream.rstrip("\n") for stream in (result.stderr, result.stdout) if stream]
        detail = "\n".join(streams) or f"Git exited with status {result.returncode} without output."
        # Git can quote an address from a config rewrite even for a clean command line.
        address = r"""(?<![\w+.-])(?:[a-zA-Z][\w+.-]*://|[^\s'"/:@]+:[^\s'"/:@]+@)\S+"""
        detail = re.sub(address, lambda match: _shown(match.group()), detail)
    return f"This command: {command}\nFailed with:\n{detail}"


def _git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    completed = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, errors="replace")
    if check and completed.returncode != 0:
        raise ProjectConfigurationError(git_failure(completed))
    return completed


def _write_guidance(root: Path, manifest: Mapping[str, Any]) -> tuple[str, ...]:
    """Write AGENTS.md and README.md from the manifest; a file without the marker is the owner's and is left alone."""
    sources = WrappedSources.read(manifest)
    modules = mappings(root)
    # A source declared in the manifest can outlive its submodule. Say so in place of an empty origin.
    origins = {source.path: (modules[source.path].url or "(missing URL)") if source.path in modules else "(not in .gitmodules)"
               for source in sources.entries}
    lines: list[str] = []
    for name, text in (("AGENTS.md", render_agents(manifest, sources, origins)), ("README.md", render_readme(manifest, sources, origins))):
        target = root / name
        if target.is_file() and target.read_text(encoding="utf-8").splitlines()[:1] != [GUIDANCE_MARKER]:
            lines.append(f"Kept your {name}; it does not carry the wrap marker. Add the wrapped sources to it yourself.")
            continue
        target.write_text(text, encoding="utf-8")
        lines.append(f"Wrote {name}.")
    return tuple(lines)


def _plain(value: str) -> str:
    """External text on one line: a control character becomes U+FFFD, so it cannot open a heading or a line of its own."""
    return "".join("\ufffd" if ord(character) < 0x20 or character == "\x7f" else character for character in value)


def _code_span(value: str) -> str:
    """External text as a Markdown code span, readable raw by an agent and inert when rendered.

    A code span cannot start a heading, a list or HTML; the file is read raw
    by agents, so the text inside stays exactly the path or URL they must
    use, never an entity.  A run of backticks inside is fenced by a longer run.
    """
    value = _plain(value)
    runs = [len(run) for run in re.findall(r"`+", value)]
    fence = "`" * (max(runs, default=0) + 1)
    padding = " " if value.startswith("`") or value.endswith("`") else ""
    return f"{fence}{padding}{value}{padding}{fence}"


_BUILD_GUIDANCE = (
    "- How this source is built, tested and run is not settled yet. Find out with the user, from its own",
    "  files, before assuming. Keep the answer in the wrapper.",
)


def render_agents(manifest: Mapping[str, Any], sources: WrappedSources, origins: Mapping[str, str]) -> str:
    """The wrapper's AGENTS.md: agent-neutral, regenerated from the manifest."""
    name = _plain(manifest["project"]["name"])
    lines = [GUIDANCE_MARKER, f"# Agent Instructions: {name}", "",
             "This repository is a DevCapsule wrapper. It holds the DevCapsule configuration under",
             "`.devcapsule/` and foreign repositories as Git submodules. The code to work on lives in",
             "the submodules; the wrapper only sets up the environment around them.", "",
             "## Wrapped sources", ""]
    for source in sources.entries:
        lines.extend([f"### {_code_span(source.path)}", "", f"- Origin: {_code_span(_shown(origins.get(source.path, '')))}",
                      f"- Intent: {source.intent}." + (f" Upstream: {_code_span(_shown(source.upstream))}." if source.upstream else "")])
        lines.extend(_BUILD_GUIDANCE)
        lines.append("")
    lines.extend(["## Rules", "",
                  "1. Never push to, or open a pull request against, a source whose intent is to learn.",
                  "   A fork's origin takes the changes; its upstream never does, unless its maintainers ask.",
                  "2. Write nothing inside a wrapped source that is not the change you were asked for: no",
                  "   DevCapsule files, no IDE files, no notes. The wrapper holds the configuration.",
                  "3. Build, test and run each source with its own tool, from its own directory.",
                  "4. Changes to the wrapper itself (the manifest, these files) are ordinary commits here.",
                  "5. Review the dependency URLs before running `git submodule update --init --recursive` on a fresh clone.", "",
                  "## Recorded end-user scenarios", "",
                  "When asked to execute an end-user scenario and capture video or produce a recorded",
                  "presentation, read `.agents/skills/devcapsule-recorded-e2e/SKILL.md` relative to this",
                  "wrapper root and follow it. Recognize equivalent wording; the user need not name the skill.",
                  "Keep the driver and recording evidence in the wrapper, outside the foreign sources.", ""])
    return "\n".join(lines)


def render_readme(manifest: Mapping[str, Any], sources: WrappedSources, origins: Mapping[str, str]) -> str:
    """The wrapper's README.md for a person: what this is and how to start."""
    name = _plain(manifest["project"]["name"])
    lines = [GUIDANCE_MARKER, f"# {name}", "",
             "A DevCapsule wrapper: the development environment for the repositories below, which",
             "are not this repository's own code and carry no DevCapsule configuration of their own.", "",
             "## Start", "", "```bash", "git clone --recurse-submodules <this repository>",
             "devcapsule project run", "```", "",
             "On an existing clone, review the dependency URLs before running `git submodule update --init --recursive`.", "",
             "## Wrapped sources", ""]
    for source in sources.entries:
        lines.extend([f"### {_code_span(source.path)}", "", f"- Origin: {_code_span(_shown(origins.get(source.path, '')))}",
                      f"- Intent: {source.intent}." + (f" Upstream: {_code_span(_shown(source.upstream))}." if source.upstream else "")])
        lines.extend(_BUILD_GUIDANCE)
        lines.append("")
    return "\n".join(lines)
