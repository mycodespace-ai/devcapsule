"""What can be chosen for a checkout or declared for a project: the answer of ``config show --choices``.

``config show`` reports what the next launch uses. This module answers the
question that comes before it: which names exist, which values each one
permits, what a host access exposes, and the command that changes it, for
this checkout and for everyone on the project.

It is pure. It derives the choices from values the caller passes: the
project's manifest, the platform lock and the catalog. It reads no checkout
record, no file and no environment, and it writes nothing. The caller may
pass what the listing reports for a name now; a choice is complete without
it.

Public operations: :func:`collect_choices` builds the choices,
:func:`find_choices` selects those of one name, :func:`render_choices`
prints all of them grouped by kind, :func:`render_choice` prints one in
full with its commands, and :func:`other_commands` says which commands
change a name that was given to a command for another kind.
"""

from __future__ import annotations

from dataclasses import dataclass
import difflib
from typing import Any, Mapping, Sequence

from devcapsule.resolution_matrix import ResolutionMatrix

from .authorization import (
    CURATED_HOST_RECOMMENDATIONS,
    HOME_CAPABILITY_DEFAULTS,
    SSH_PROXY,
    AuthorizationDeclaration,
    authorization_declarations,
    authorization_deny_value,
    render_authorization_value,
)
from .bindings import component_secret_inputs, configuration_binding_declarations
from .capabilities import CapabilityPolicy, resolution_recommendations
from .file_formats import ProjectConfigurationError
from .manifest_document import EnvironmentPolicy, Recommendations, capability_reasons
from .values import LAUNCHER_VALUE_DESCRIPTIONS, configuration_value_declarations, legacy_memory_names

__all__ = [
    "KINDS",
    "Choice",
    "collect_choices",
    "find_choices",
    "other_commands",
    "render_choice",
    "render_choices",
]

SETTING = "setting"
IDE = "ide"
SOFTWARE = "software"
ACCESS = "access"
BINDING = "binding"
ENVIRONMENT = "environment"

KINDS: tuple[str, ...] = (SETTING, IDE, SOFTWARE, ACCESS, BINDING, ENVIRONMENT)
"""The kinds of choice, in the order the help of ``config`` presents them."""

_HEADINGS: Mapping[str, tuple[str, str]] = {
    SETTING: ("Settings", "set NAME VALUE, forget NAME"),
    IDE: ("IDE, one for each checkout", "ide NAME; use NAME COMPONENT where several provide it"),
    SOFTWARE: ("Software", "add NAME, remove NAME; use NAME COMPONENT where several provide it"),
    ACCESS: ("Host access, with security implications", "authorize NAME VALUE, deny NAME, forget NAME"),
    BINDING: ("Host directories and variables", "bind NAME PROVIDER:VALUE, forget NAME"),
    ENVIRONMENT: ("Environment the project asks for", "env set NAME VALUE, env unset NAME"),
}
_KIND_WORDS: Mapping[str, str] = {
    SETTING: "setting",
    IDE: "IDE",
    SOFTWARE: "software",
    ACCESS: "host access, with security implications",
    BINDING: "host directory or variable",
    ENVIRONMENT: "environment variable the project asks for",
}
_KIND_PHRASES: Mapping[str, str] = {
    SETTING: "a setting",
    IDE: "an IDE",
    SOFTWARE: "software",
    ACCESS: "a host access, with security implications",
    BINDING: "a host directory or variable",
    ENVIRONMENT: "an environment variable the project asks for",
}
_VALUE_WORDS: Mapping[str, str] = {
    "string": "text",
    "integer": "a whole number",
    "boolean": "true | false",
    "memory-size": "a size such as 6GiB or 512m",
}
_ABOUT_WIDTH = 58
_PROJECT_WIDTH = 30


@dataclass(frozen=True)
class Choice:
    """One name a developer can choose a value for, or an owner can declare.

    ``values`` says what the name permits, in the words the command takes.
    ``summary`` says what the name is; for a host access it says what
    granting it exposes. ``project`` says what the project declares about
    it, with the owner's reason, and is empty when the project is silent.
    ``commands`` and ``project_commands`` are the arguments of ``config``
    that change it for this checkout and for everyone.
    """

    kind: str
    name: str
    values: str
    summary: str
    commands: tuple[str, ...]
    project_commands: tuple[str, ...] = ()
    project: str = ""


def collect_choices(
    manifest: Mapping[str, Any],
    lock: Mapping[str, Any],
    matrix: ResolutionMatrix,
    descriptions: Mapping[str, str],
) -> tuple[Choice, ...]:
    """Every choice of the project ``manifest`` with its platform ``lock``, in the order of :data:`KINDS`.

    ``matrix`` is the catalog of the checkout's platform: it supplies the
    software a checkout may add whether or not the project declares it.
    ``descriptions`` gives the one-line description of a capability by name;
    a capability without one is listed with an empty summary.
    """

    software = _software(manifest, matrix, descriptions)
    return (
        *_settings(manifest),
        *(choice for choice in software if choice.kind == IDE),
        *(choice for choice in software if choice.kind == SOFTWARE),
        *_access(manifest, lock),
        *_bindings(lock),
        *_environment(manifest),
    )


def find_choices(choices: Sequence[Choice], name: str) -> tuple[Choice, ...]:
    """The choices named ``name``; an unknown name is refused with the nearest names.

    A name may have more than one kind: a project may ask for an environment
    variable that is spelled like a setting. Every match is returned.
    """

    found = tuple(choice for choice in choices if choice.name == name)
    if found:
        return found
    known = sorted({choice.name for choice in choices})
    close = difflib.get_close_matches(name, known, n=3, cutoff=0.6)
    hint = " Did you mean " + " or ".join(repr(item) for item in close) + "?" if close else ""
    raise ProjectConfigurationError(
        f"Nothing named {name!r} can be chosen on this project.{hint} "
        "List every name with 'devcapsule project config show --choices'."
    )


def other_commands(
    choices: Sequence[Choice], name: str, kinds: Sequence[str], verb: str, *, prefix: str = "devcapsule project config",
) -> str | None:
    """What to tell a developer who gave ``name`` to ``config VERB``, a command for the ``kinds`` only.

    The sentence names the kind ``name`` has and the commands that change
    it. None when no choice of another kind is named ``name``: the name is
    unknown, or it has a kind the command takes, and the command's own
    refusal says more.
    """

    if any(choice.name == name and choice.kind in kinds for choice in choices):
        return None
    for choice in choices:
        if choice.name == name:
            commands = " or ".join(f"'{prefix} {command}'" for command in choice.commands)
            return f"{name!r} is {_KIND_PHRASES[choice.kind]}; 'config {verb}' does not change it. Use {commands}."
    return None


def render_choices(choices: Sequence[Choice]) -> str:
    """All ``choices`` as text: one block per kind, a row per name with its values and a short summary."""

    blocks: list[str] = []
    for kind in KINDS:
        rows = [choice for choice in choices if choice.kind == kind]
        if not rows:
            continue
        title, commands = _HEADINGS[kind]
        columns = [("NAME", [row.name for row in rows]), ("VALUES", [row.values for row in rows]),
                   ("THE PROJECT", [_short(row.project, _PROJECT_WIDTH) for row in rows]),
                   ("ABOUT", [_short(row.summary, _ABOUT_WIDTH) for row in rows])]
        columns = [(heading, cells) for heading, cells in columns if any(cells)]
        widths = [max(len(heading), *(len(cell) for cell in cells)) for heading, cells in columns]
        lines = [f"{title}: {commands}"]
        for cells in ([heading for heading, _ in columns], *zip(*(cells for _, cells in columns))):
            lines.append("  " + "  ".join(cell.ljust(width) for cell, width in zip(cells, widths)).rstrip())
        blocks.append("\n".join(lines))
    blocks.append(
        "One name in full, with its commands: devcapsule project config show --choices NAME\n"
        "What the next launch uses now: devcapsule project config show"
    )
    return "\n\n".join(blocks)


def render_choice(choice: Choice, *, now: str = "", prefix: str = "devcapsule project config") -> str:
    """One ``choice`` in full: its values, what it is, what the project says, and each command.

    ``now`` is what the listing reports for the name at present, when the
    caller knows it. ``prefix`` is the command line that precedes each
    command's arguments.
    """

    lines = [f"{choice.name}: {_KIND_WORDS[choice.kind]}"]
    if choice.values:
        lines.append(f"  {'Provided by' if choice.kind in (IDE, SOFTWARE) else 'Values'}: {choice.values}")
    if now:
        lines.append(f"  Now: {now}")
    if choice.summary:
        lines.append(f"  {'Grants' if choice.kind == ACCESS else 'About'}: {choice.summary}")
    if choice.project:
        lines.append(f"  The project: {choice.project}")
    lines.append("  For this checkout:")
    lines.extend(f"    {prefix} {command}" for command in choice.commands)
    if choice.project_commands:
        lines.append("  For everyone on the project:")
        lines.extend(f"    {prefix} {command}" for command in choice.project_commands)
    return "\n".join(lines)


def _short(text: str, width: int) -> str:
    """The first sentence of ``text``, cut to ``width`` characters for a table cell."""

    sentence = text.split(". ")[0].rstrip(".")
    return sentence if len(sentence) <= width else sentence[: width - 1].rstrip() + "…"


def _with_reason(statement: str, reason: str) -> str:
    return f"{statement}: {reason}" if reason else statement


def _settings(manifest: Mapping[str, Any]) -> list[Choice]:
    recommendations = Recommendations.read(manifest)
    recommended: Mapping[str, object] = {"memory": recommendations.memory, "cpus": recommendations.cpus}
    value_words = {"memory": "a size such as 6GiB or 512m", "cpus": "a whole number such as 4"}
    placeholders = {"memory": "SIZE", "cpus": "N"}
    choices = [
        Choice(
            SETTING, name, value_words[name], LAUNCHER_VALUE_DESCRIPTIONS[name],
            (f"set {name} {placeholders[name]}", f"forget {name}"),
            (f'set {name} {placeholders[name]} --recommended [--because "REASON"]', f"forget {name} --recommended"),
            "" if recommended[name] is None
            else _with_reason(f"recommends {recommended[name]}", recommendations.reasons.get(name, "")),
        )
        for name in ("memory", "cpus")
    ]
    aliases = set(legacy_memory_names(manifest))
    for name, declaration in sorted(configuration_value_declarations(manifest).items()):
        if name in aliases:
            continue  # The project's old name for the memory limit; ``memory`` is the name to set.
        required = bool(declaration.get("required", False))
        words = _VALUE_WORDS[str(declaration["type"])]
        project = "requires a value" if required else ""
        if "recommended" in declaration:
            project = (project + "; " if project else "") + f"recommends {declaration['recommended']!r}"
        choices.append(Choice(
            SETTING, name, words if required else f"{words}, or none to leave it out",
            str(declaration.get("description") or ""), (f"set {name} VALUE", f"forget {name}"), (), project,
        ))
    return choices


def _software(manifest: Mapping[str, Any], matrix: ResolutionMatrix, descriptions: Mapping[str, str]) -> list[Choice]:
    policy = CapabilityPolicy.read(manifest)
    reasons = capability_reasons(manifest)
    recommended_ide = Recommendations.read(manifest).ide
    resolutions = resolution_recommendations(manifest)
    minimums = dict(policy.minimums)
    declared: dict[str, tuple[str, str]] = {}
    for scope, names in (("requires it", policy.required), ("offers it", policy.optional)):
        for declared_name in names:
            try:
                canonical = matrix.canonical_name(declared_name)
            except ProjectConfigurationError:
                continue  # An offer this launcher's catalog does not know stays the project's; it cannot be chosen here.
            minimum = minimums.get(declared_name)
            statement = f"{scope}, {minimum} or newer" if minimum else scope
            declared[canonical] = (statement, reasons.get(declared_name, ""))
    choices: list[Choice] = []
    for name in matrix.capabilities():
        providers = matrix.providers(name)
        values = " | ".join(providers) if len(providers) > 1 else ""
        project = _with_reason(*declared[name]) if name in declared else ""
        if name in resolutions:
            project = (project + "; " if project else "") + f"recommends the provider {resolutions[name]}"
        use = (f"use {name} COMPONENT", f"use {name} default") if len(providers) > 1 else ()
        project_use = (f"use {name} COMPONENT --recommended", f"use {name} default --recommended") if use else ()
        if matrix.is_ide(name):
            if name == recommended_ide:
                project = (project + "; " if project else "") + "recommends this IDE"
            choices.append(Choice(
                IDE, name, values, descriptions.get(name, ""), (f"ide {name}", *use),
                (f"ide {name} --recommended", "forget ide --recommended", *project_use), project,
            ))
            continue
        choices.append(Choice(
            SOFTWARE, name, values, descriptions.get(name, ""), (f"add {name}", f"remove {name}", *use),
            (f'add {name} --required [--because "REASON"]', f'add {name} --offered [--because "REASON"]',
             f"remove {name} --required", f"remove {name} --offered", *project_use),
            project,
        ))
    return choices


def _access_values(declaration: AuthorizationDeclaration) -> tuple[str, str]:
    """The permitted values of one access as text, and the value that grants it."""

    grant = render_authorization_value(declaration.recommended_value)
    if declaration.name == SSH_PROXY:
        return "default | KEY | true | false", "default"
    if declaration.name == "base-image":
        return "default | LOCAL-IMAGE", "default"
    deny = authorization_deny_value(declaration)
    return (grant if deny is None else f"{grant} | {render_authorization_value(deny)}"), grant


def _access(manifest: Mapping[str, Any], lock: Mapping[str, Any]) -> list[Choice]:
    choices: list[Choice] = []
    declarations = authorization_declarations(manifest, lock)
    order = [*(name for name in HOME_CAPABILITY_DEFAULTS if name in declarations),
             *sorted(name for name in declarations if name not in HOME_CAPABILITY_DEFAULTS)]
    for name in order:
        declaration = declarations[name]
        values, grant = _access_values(declaration)
        exposure = HOME_CAPABILITY_DEFAULTS[name][1] if name in HOME_CAPABILITY_DEFAULTS else declaration.description
        recommends = name in HOME_CAPABILITY_DEFAULTS and declaration.project_recommended
        project = _with_reason(f"recommends {grant}", declaration.description) if recommends else ""
        commands = [f"authorize {name} {grant}"]
        if authorization_deny_value(declaration) is not None:
            commands.append(f"deny {name}")
        commands.append(f"forget {name}")
        project_commands = (
            (f'authorize {name} {grant} --recommended --because "REASON"', f"forget {name} --recommended")
            if name in CURATED_HOST_RECOMMENDATIONS else ()
        )
        choices.append(Choice(ACCESS, name, values, exposure, tuple(commands), project_commands, project))
    return choices


def _bindings(lock: Mapping[str, Any]) -> list[Choice]:
    try:
        directories = configuration_binding_declarations(lock)
        secrets = component_secret_inputs(lock)
    except ProjectConfigurationError:
        # The state directories and secret inputs belong to the components of the chosen IDE.
        # A lock without one has none to choose yet; ``config show`` reports a lock that is invalid.
        return []
    choices = [
        Choice(
            BINDING, name, "host-directory:PATH",
            f"{binding.description} Mounted read-write at {binding.container_path}; sensitivity: {binding.sensitivity}.",
            (f"bind {name} host-directory:PATH", f"forget {name}"),
        )
        for name, binding in sorted(directories.items())
    ]
    choices.extend(
        Choice(
            BINDING, name, f"host-environment:{secret.environment_variable}",
            f"{secret.description} The value is visible to every process in the capsule while it runs.",
            (f"bind {name} host-environment:{secret.environment_variable}", f"forget {name}"),
            (), "requires it" if secret.required else "",
        )
        for name, secret in sorted(secrets.items())
    )
    return choices


def _environment(manifest: Mapping[str, Any]) -> list[Choice]:
    policy = EnvironmentPolicy.read(manifest)
    return [
        Choice(
            ENVIRONMENT, name, "a value, saved privately | --from-host",
            "An environment variable of the capsule; its value is yours and is never written to the project.",
            (f"env set {name} VALUE", f"env set {name} --from-host", f"env unset {name}"),
            (f'env add {name} --required [--because "REASON"]', f'env add {name} --offered [--because "REASON"]',
             f"env remove {name}"),
            _with_reason(scope, reason),
        )
        for scope, entries in (("requires it", policy.required), ("offers it", policy.optional))
        for name, reason in entries.items()
    ]
