"""Argparse-based command framework for the DevCapsule CLI.

This module replaces the Click helpers in ``devcapsule.commands.base`` as
commands migrate to the v027 command surface.  The division of labor is
deliberate:

- The framework owns the command *tree*: discovery-independent group dispatch,
  group help, alphabetical or grouped by purpose with an advanced part,
  hidden commands, group-scoped options such as
  ``project --path``, the carrier-option grammar shared by ``init``,
  ``run``, and the ``config`` family, and the ``--platform`` value shared by
  ``project init`` and ``images build``.
- :mod:`argparse` owns only *leaf* option parsing, declared per command in
  ``configure``.
- A :class:`GrammarCommand` has no ``configure``. Its command line is a
  value of :mod:`devcapsule.cli_grammar`, and the framework parses with
  that value and prints the command's help from it.

Keeping the tree in plain code rather than argparse subparsers is what lets
group behavior stay inspectable: argparse subparsers cannot hide commands,
cannot scope options to a group cleanly, and format their own help.  Leaf
parsing stays declarative; a command that genuinely owns its whole argument
surface (the container runtime pass-through) may override :meth:`Command.invoke`
instead of forcing that surface through argparse.

Command modules under this framework contain no business logic: ``configure``
declares parameters, ``run`` translates the parsed namespace into one library
operation call and prints its report.  Policy, filesystem writes, and digest
computation belong to the operation layer, never here.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import Any, ClassVar, Mapping, NoReturn, Sequence

from devcapsule.cli_grammar import (
    STABLE_JSON_HELP, Grammar, Match, Mismatch, brief, domain, parse, project_rows, render_help, usage,
)
from devcapsule.compat import CliError
from devcapsule.platforms import Platform, UnsupportedPlatformError


__all__ = [
    "ADVANCED_FLAG",
    "ADVANCED_HELP_NOTICE",
    "CARRIER_FAMILIES",
    "STABLE_JSON_HELP",
    "CarrierAnswer",
    "Command",
    "GrammarCommand",
    "Group",
    "HelpSection",
    "UsageError",
    "add_carrier_options",
    "asks_advanced",
    "capsule_platform_argument",
    "carrier_answers",
    "grammar_help_sections",
    "render_command_listing",
    "render_help_sections",
]


class UsageError(CliError):
    """A command-line usage failure; the CLI reports it on stderr and exits 2."""


class _LeafParser(argparse.ArgumentParser):
    """ArgumentParser that reports usage failures through :class:`UsageError`.

    argparse's default ``error`` prints and calls ``sys.exit(2)``; the CLI
    entry point owns process exit, so parse failures must surface as an
    exception it can map.  ``--help`` still raises ``SystemExit(0)`` through
    ``exit``, which the entry point translates to a return code.
    """

    def error(self, message: str) -> NoReturn:
        raise UsageError(f"{message}\n{self.format_usage().rstrip()}")


ADVANCED_FLAG = "--advanced"
ADVANCED_HELP_NOTICE = "Additional commands or options are available with --help --advanced."
"""The line a help page prints when it leaves advanced commands out (work order of 2026-11-17)."""


@dataclass(frozen=True)
class HelpSection:
    """One titled block of a group's help: rows of a synopsis and its one-line summary.

    A synopsis begins with the command it documents, so the framework can
    tell which commands the sections cover.
    """

    title: str
    rows: tuple[tuple[str, str], ...]


class Command:
    """One leaf command: declarative argparse options plus a ``run`` body.

    A command that hands part of its invocation to another program verbatim
    (``run [OPTIONS] -- DOCKER-RUN-OPTIONS``) sets ``passthrough_dest``:
    everything after the first standalone ``--`` bypasses argparse entirely
    and arrives untouched as that namespace attribute — the framework never
    interprets, reorders, or validates another program's surface.
    """

    name: ClassVar[str]
    help: ClassVar[str] = ""
    hidden: ClassVar[bool] = False
    passthrough_dest: ClassVar[str | None] = None
    passthrough_metavar: ClassVar[str] = "PASSTHROUGH-OPTIONS"

    @classmethod
    def configure(cls, parser: argparse.ArgumentParser) -> None:
        """Declare this command's options and arguments; default: none."""

    @classmethod
    def run(cls, arguments: argparse.Namespace, context: object | None) -> int:
        raise NotImplementedError

    @classmethod
    def invoke(cls, prog: str, argv: Sequence[str], context: object | None = None) -> int:
        tokens = list(argv)
        passthrough: list[str] = []
        if cls.passthrough_dest is not None and "--" in tokens:
            separator = tokens.index("--")
            tokens, passthrough = tokens[:separator], tokens[separator + 1 :]
        parser = _LeafParser(prog=prog, description=cls.help or None, allow_abbrev=False)
        options = tokens[:tokens.index("--")] if "--" in tokens else tokens
        if ADVANCED_FLAG in options and any(token in ("-h", "--help") for token in options):
            parser.add_argument(ADVANCED_FLAG, action="store_true", help=argparse.SUPPRESS)
        cls.configure(parser)
        if cls.passthrough_dest is not None:
            generated = parser.format_usage().removeprefix("usage: ").rstrip()
            parser.usage = f"{generated} [-- {cls.passthrough_metavar}]"
        arguments = parser.parse_args(tokens)
        if cls.passthrough_dest is not None:
            setattr(arguments, cls.passthrough_dest, passthrough)
        return cls.run(arguments, context)


class GrammarCommand(Command):
    """One leaf command whose command line is written in ``grammar``, under the command's name or ``syntax``.

    ``run`` receives a namespace that holds every destination of the
    command: False for an absent flag, None for an absent option or word,
    an empty list for absent repeated words. ``project_scope`` says
    whether the use edits the project's shared files.
    """

    grammar: ClassVar[Grammar]
    syntax: ClassVar[str] = ""
    """The command's name in ``grammar`` when it differs from ``name``: ``env set`` for ``set`` under ``env``."""

    @classmethod
    def outside(cls, arguments: argparse.Namespace, match: Match, context: object | None) -> NoReturn:
        """Refuse a word that is outside the closed domain of its position; a command may say what the word is."""
        dest = match.outside[0]
        allowed = domain(cls.grammar, match.track, dest)
        raw = getattr(arguments, dest)
        word = next((item for item in raw if item not in allowed), raw) if isinstance(raw, list) else raw
        raise UsageError(f"{word!r} is not one of {', '.join(allowed)}.")

    @classmethod
    def invoke(cls, prog: str, argv: Sequence[str], context: object | None = None) -> int:
        tokens = list(argv)
        syntax = cls.grammar.command(cls.syntax or cls.name)
        options = tokens[:tokens.index("--")] if "--" in tokens else tokens
        if any(token in ("-h", "--help") for token in options):
            print(render_help(prog, syntax, cls.help, cls.grammar.kinds), end="")
            return 0
        try:
            match = parse(cls.grammar, syntax, tokens)
        except Mismatch as mismatch:
            raise UsageError(f"{mismatch}\n{usage(prog, syntax)}") from None
        arguments = argparse.Namespace(
            project_scope=match.project,
            **{dest: list(value) if isinstance(value, tuple) else value for dest, value in match.values.items()},
        )
        if match.outside:
            cls.outside(arguments, match, context)
        return cls.run(arguments, context)


def grammar_help_sections(grammar: Grammar) -> tuple[HelpSection, ...]:
    """A group's help from its grammar: per purpose, the uses that have a summary; then the project's scope.

    A purpose none of whose uses has a summary is left out.
    """
    sections = [
        HelpSection(section.title, tuple(
            (brief(command, track), track.summary)
            for command in section.commands for track in command.tracks if track.summary))
        for section in grammar.sections
    ]
    sections = [section for section in sections if section.rows]
    rows = project_rows(grammar)
    if rows:
        sections.append(HelpSection(grammar.project_title, rows))
    return tuple(sections)


class Group:
    """One command group: group-scoped options, then dispatch to a subcommand.

    The group's own parser sees only the tokens before the first subcommand
    name (``argparse.REMAINDER`` freezes everything from the first positional
    token onward), so a group option can never capture a subcommand's option
    even when both declare the same name.
    """

    name: ClassVar[str]
    help: ClassVar[str] = ""
    hidden: ClassVar[bool] = False

    @classmethod
    def subcommands(cls) -> Mapping[str, type[Command] | type[Group]]:
        raise NotImplementedError

    @classmethod
    def configure(cls, parser: argparse.ArgumentParser) -> None:
        """Declare group-scoped options; default: none."""

    @classmethod
    def help_sections(cls) -> tuple[HelpSection, ...]:
        """The group's help grouped by purpose; default: none, and the commands are listed alphabetically."""

        return ()

    @classmethod
    def advanced_sections(cls) -> tuple[HelpSection, ...]:
        """What ``--help --advanced`` adds below :meth:`help_sections`; default: nothing."""

        return ()

    @classmethod
    def make_context(cls, arguments: argparse.Namespace, parent: object | None) -> object | None:
        """Build the context passed to subcommands; default: inherit the parent's."""

        return parent

    @classmethod
    def handle_empty(
        cls, arguments: argparse.Namespace, context: object | None, parser: argparse.ArgumentParser
    ) -> int:
        """Handle invocation without a subcommand; default: print help.

        A group that acts on its own (``bootstrap``) overrides this to run its
        default action with the group-scoped options already parsed.
        """

        print(parser.format_help(), end="")
        return 0

    @classmethod
    def resolve(cls, argv: Sequence[str]) -> type[Command] | type[Group] | None:
        """The command ``argv`` names, following nested groups; no side effects.

        Returns the leaf, the nested group when ``argv`` stops at one (it
        would print help), or ``None`` when ``argv`` fails the group's own
        option grammar, asks for help, or names an unknown subcommand at any
        level. Nothing is printed and nothing runs, so a group can apply a
        policy to the command it is about to dispatch (``project`` decides
        per command what the capsule may do) and leave the reporting of an
        unknown name to the dispatch itself.
        """
        parser = _GroupParser(
            prog=cls.name, allow_abbrev=False, add_help=False,
            subcommand_table=dict(cls.subcommands()),
            sections=cls.help_sections(), advanced_sections=cls.advanced_sections(),
        )
        cls.configure(parser)
        parser.add_argument("rest", nargs=argparse.REMAINDER, help=argparse.SUPPRESS)
        try:
            rest: list[str] = list(parser.parse_args(list(argv)).rest)
        except UsageError:
            return None
        if not rest:
            return cls
        subcommand = cls.subcommands().get(rest[0])
        if subcommand is None:
            return None
        if issubclass(subcommand, Group):
            return subcommand.resolve(rest[1:])
        return subcommand

    @classmethod
    def invoke(cls, prog: str, argv: Sequence[str], context: object | None = None) -> int:
        parser = _GroupParser(
            prog=prog,
            description=cls.help or None,
            allow_abbrev=False,
            usage=f"{prog} [OPTIONS] COMMAND [ARGS]...",
            subcommand_table=dict(cls.subcommands()),
            sections=cls.help_sections(), advanced_sections=cls.advanced_sections(),
            show_advanced=asks_advanced(argv, cls.subcommands()),
        )
        cls.configure(parser)
        parser.add_argument("rest", nargs=argparse.REMAINDER, help=argparse.SUPPRESS)
        arguments = parser.parse_args(list(argv))
        rest: list[str] = list(arguments.rest)
        if arguments.show_advanced:
            if rest:
                raise UsageError("--advanced belongs to group help. Give it with --help.")
            print(parser.format_help(), end="")
            return 0
        child_context = cls.make_context(arguments, context)
        if not rest:
            return cls.handle_empty(arguments, child_context, parser)
        subcommand_name, *tail = rest
        subcommand = cls.subcommands().get(subcommand_name)
        if subcommand is None:
            visible = ", ".join(
                sorted(name for name, entry in cls.subcommands().items() if not entry.hidden)
            )
            raise UsageError(f"{prog}: unknown command {subcommand_name!r}; commands: {visible}.")
        return subcommand.invoke(f"{prog} {subcommand_name}", tail, child_context)


class _GroupParser(_LeafParser):
    """Group parser whose help ends with the visible subcommands.

    Without sections the commands are listed alphabetically. With sections
    the help is grouped by purpose; the advanced sections follow only when
    ``--advanced`` is among the group's own tokens, and otherwise one line
    says that they exist. A visible command that no section names is listed
    after them, so a command can never drop out of the help.
    """

    def __init__(
        self, *args: Any, subcommand_table: dict[str, type[Command] | type[Group]],
        sections: Sequence[HelpSection] = (), advanced_sections: Sequence[HelpSection] = (),
        show_advanced: bool = False, **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self._subcommand_table = subcommand_table
        self._sections = tuple(sections)
        self._advanced_sections = tuple(advanced_sections)
        self._show_advanced = show_advanced
        self.add_argument(
            ADVANCED_FLAG, action="store_true", dest="show_advanced",
            help="With --help: also list the advanced commands." if self._advanced_sections else argparse.SUPPRESS,
        )

    def format_help(self) -> str:
        if not self._sections:
            return super().format_help() + render_command_listing(self._subcommand_table)
        shown = self._sections + (self._advanced_sections if self._show_advanced else ())
        named = {synopsis.split()[0] for section in self._sections + self._advanced_sections
                 for synopsis, _summary in section.rows if synopsis.split()}
        unnamed = {name: entry for name, entry in self._subcommand_table.items() if name not in named}
        text = super().format_help() + render_help_sections(shown) + render_command_listing(unnamed, title="Other commands")
        if self._advanced_sections and not self._show_advanced:
            text += f"\n{ADVANCED_HELP_NOTICE}\n"
        return text


def asks_advanced(argv: Sequence[str], subcommands: Mapping[str, object]) -> bool:
    """Whether ``--advanced`` is among a group's own tokens: those ahead of the first subcommand name.

    ``--help`` prints while argparse is still parsing, so a group must know
    before it parses whether ``--help --advanced`` was asked, in either order.
    """

    for token in argv:
        if token in subcommands:
            return False
        if token == ADVANCED_FLAG:
            return True
    return False


def render_help_sections(sections: Sequence[HelpSection]) -> str:
    """Render the titled blocks of a grouped help, the summaries of each block in one column."""

    lines: list[str] = []
    for section in sections:
        width = max((len(synopsis) for synopsis, _summary in section.rows), default=0)
        lines.extend(["", f"{section.title}:"])
        lines.extend(f"  {synopsis.ljust(width)}  {summary}".rstrip() for synopsis, summary in section.rows)
    return "\n".join(lines) + "\n" if lines else ""


def render_command_listing(commands: Mapping[str, Any], *, title: str = "Commands") -> str:
    """Render the ``Commands:`` block listing non-hidden entries with one-line help.

    Entries are read through their ``hidden`` and ``help`` attributes so the
    listing serves framework classes and, during the migration, bridged Click
    command classes alike.
    """

    visible = {
        name: entry
        for name, entry in sorted(commands.items())
        if not getattr(entry, "hidden", False)
    }
    if not visible:
        return ""
    width = max(len(name) for name in visible)
    lines = ["", f"{title}:"]
    for name, entry in visible.items():
        help_text = getattr(entry, "help", "") or ""
        summary = help_text.strip().splitlines()[0] if help_text else ""
        lines.append(f"  {name.ljust(width)}  {summary}".rstrip())
    return "\n".join(lines) + "\n"


# The carrier grammar: every configuration mutation everywhere is one of
# ``--set NAME VALUE``, ``--bind NAME PROVIDER:VALUE``, or
# ``--authorize NAME VALUE [JUSTIFICATION]``, spelled with the node's one
# canonical name.  Commands that accept configuration answers declare these
# through ``add_carrier_options`` and read them back as typed
# ``CarrierAnswer`` values; whether a node exists, accepts the family, or
# requires the justification facet is the node registry's decision, not the
# parser's.

CARRIER_FAMILIES = ("set", "bind", "authorize")


@dataclass(frozen=True)
class CarrierAnswer:
    """One pre-answered configuration node from the command line."""

    family: str
    name: str
    value: str
    justification: str | None


def add_carrier_options(
    parser: argparse.ArgumentParser, *, families: Sequence[str] = CARRIER_FAMILIES
) -> None:
    """Declare the shared carrier options on one command's parser.

    argparse cannot declare "two or three tokens" directly, so each carrier is
    declared open-ended (``nargs='+'`` consumes tokens up to the next option)
    and :func:`carrier_answers` enforces the 2-or-3 arity with a precise
    message.  A value or justification never begins with ``-`` in this domain,
    so greedy consumption cannot swallow a following option.
    """

    for family in families:
        parser.add_argument(
            f"--{family}",
            dest=f"carrier_{family}",
            action="append",
            nargs="+",
            default=[],
            metavar=("NAME", "VALUE"),
            help=f"Answer one configuration node: --{family} NAME VALUE [JUSTIFICATION]; repeatable.",
        )


def carrier_answers(
    arguments: argparse.Namespace, *, families: Sequence[str] = CARRIER_FAMILIES
) -> tuple[CarrierAnswer, ...]:
    """Validate carrier arity and return the typed answers in family order."""

    answers: list[CarrierAnswer] = []
    for family in families:
        for tokens in getattr(arguments, f"carrier_{family}", []) or []:
            if len(tokens) < 2:
                raise UsageError(f"--{family} requires NAME VALUE; got only {tokens[0]!r}.")
            if len(tokens) > 3:
                unexpected = " ".join(tokens[3:])
                raise UsageError(
                    f"--{family} {tokens[0]} takes NAME VALUE and one optional JUSTIFICATION; "
                    f"unexpected trailing tokens: {unexpected!r}. "
                    "Quote a justification that contains spaces."
                )
            answers.append(
                CarrierAnswer(
                    family=family,
                    name=tokens[0],
                    value=tokens[1],
                    justification=tokens[2] if len(tokens) == 3 else None,
                )
            )
    return tuple(answers)


def capsule_platform_argument(value: str) -> Platform:
    """A ``--platform`` value: a capsule platform this host runs."""

    try:
        platform = Platform.parse(value)
        runnable = Platform.runnable()
    except UnsupportedPlatformError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc
    if platform not in runnable:
        names = ", ".join(str(member) for member in runnable)
        raise argparse.ArgumentTypeError(f"this host runs {names} capsules, not {platform}")
    return platform
