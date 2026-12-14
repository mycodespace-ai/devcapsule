"""A command line's grammar as data, and the functions that read it.

The grammar of a family of commands is written once, as values of the
types below. Everything else that must agree with it is a function of
those values: the parser of a command line, the help, the synopses and
the drawing tokens of the syntax diagram, and the set of options that
select the project's scope. Two things that are computed from one value
cannot disagree.

The notation is EBNF, with one convention of command lines made explicit:

- ``Arg`` is one word the user supplies, in a position. Each of its
  ``forms`` is a word typed as shown, when it begins in lower case, or the
  name of a kind of value, when it begins in upper case. A kind is open,
  and takes any word, unless the grammar's ``kinds`` close it over a
  finite set of words.
- ``Flag`` is an option without a value. ``Option`` takes a declared
  number of values and may be repeatable.
- ``Seq`` is a sequence, ``Alt`` a choice, ``Opt`` an optional part and
  ``Many1`` one or more words of an ``Arg``.
- ``Scoped`` marks the part of a use that edits the project's shared
  files: the option or options that select the scope, ``by``, and what
  may follow them, ``then``.
- ``Rest`` is a standalone ``--`` and one or more tokens after it, which
  belong to another program and are taken as they are.

An option may stand anywhere among the positional words. A qualifier
is a named part of its parent option, immediately after its values.
Alternatives are unordered. Exactly one complete derivation is valid.

A ``Refusal`` is a diagnosis, not a production. It adds nothing to the
language. When a command line has no derivation, the first refusal whose
conditions hold supplies the sentence the user reads. A refusal may name
an option that no use takes, one the command had earlier: the option is
then read as a flag, so that its sentence can be given.

This module is pure. It reads no file and no environment.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from itertools import product
import re
import shlex
import textwrap
from typing import Any, Iterator, Mapping, Sequence

__all__ = [
    "Alt", "Ambiguous", "Arg", "CommandSyntax", "Expr", "Flag", "Grammar", "Many1", "Match", "Mismatch", "Opt", "Option",
    "Refusal", "Rest", "STABLE_JSON_HELP", "Scoped", "Section", "Seq", "Track", "brief", "command_lines", "destinations", "domain", "former_options", "is_kind",
    "options_of", "parse", "project_rows", "render_help", "scope_options", "scoped_commands", "selectors",
    "synopsis", "tokens", "usage",
]


_HELP_WIDTH = 79

STABLE_JSON_HELP = (
    "Emit stable machine-readable JSON instead of text: schema-version 1, "
    "the contract the capsule web console reads."
)
"""Help text shared by the ``--json`` flags whose document shape is a contract."""


@dataclass(frozen=True)
class Arg:
    """One word in a position: a word typed as shown, or a value of a kind."""

    dest: str
    forms: tuple[str, ...]
    metavar: str = ""
    help: str = ""

    @property
    def name(self) -> str:
        """The name of the position in the usage line: ``metavar``, or the forms as the diagram draws them."""
        return self.metavar or "|".join(self.forms)


@dataclass(frozen=True)
class Flag:
    """An option without a value."""

    name: str
    dest: str
    help: str = ""


@dataclass(frozen=True)
class Option:
    """An option with one or more named values and an optional final qualifier.

    A single value is a string. Compound values are tuples. A repeatable
    option collects its occurrences in order, even when given only once.
    """

    name: str
    metavar: str
    dest: str
    help: str = ""
    additional: tuple[str, ...] = ()
    qualifier: tuple[str, str] | None = None
    repeatable: bool = False

    @property
    def spelling(self) -> str:
        fields = (self.name, self.metavar, *self.additional)
        return " ".join(fields) + (f" [{self.qualifier[0]} {self.qualifier[1]}]" if self.qualifier else "")


@dataclass(frozen=True)
class Seq:
    items: tuple["Expr", ...]


@dataclass(frozen=True)
class Alt:
    branches: tuple["Expr", ...]


@dataclass(frozen=True)
class Opt:
    inner: "Expr"


@dataclass(frozen=True)
class Many1:
    """One or more words of ``inner``; the destination receives them in order."""

    inner: Arg
    # Reserve introducers only at the start of a multiword list.
    reserved_prefixes: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Scoped:
    """The part of a use that edits the project's shared files.

    ``by`` is the flag that selects the scope, or the choice of flags.
    ``rows`` gives, per flag of ``by`` in order, the summary of that scope
    in the group's help.
    """

    by: Flag | Alt
    then: "Expr" = Seq(())
    rows: tuple[str, ...] = ()


@dataclass(frozen=True)
class Rest:
    """A standalone ``--`` and the tokens after it, one or more, verbatim: the options of another program."""

    dest: str
    metavar: str


Expr = Arg | Flag | Option | Seq | Alt | Opt | Many1 | Scoped | Rest


@dataclass(frozen=True)
class Track:
    """One use of a command: what follows its name. ``summary`` is its row in the group's help; empty for none."""

    expr: Expr
    summary: str = ""


@dataclass(frozen=True)
class Refusal:
    """The sentence for a command line without a derivation.

    It applies when every option of ``given`` is on the command line, none
    of ``absent`` is, and, when ``words`` is not None, the command line has
    that many words. ``first_word`` can require a literal prefix.
    ``{words}`` in the message stands for the words given.
    """

    message: str
    given: frozenset[str] = frozenset()
    absent: frozenset[str] = frozenset()
    words: int | None = None
    first_word: str | None = None


@dataclass(frozen=True)
class CommandSyntax:
    """One command: its name and its uses, in the order the help and the diagram show them."""

    name: str
    tracks: tuple[Track, ...]
    refusals: tuple[Refusal, ...] = ()


@dataclass(frozen=True)
class Section:
    """One purpose and the commands under it; ``caution`` marks the one with security implications."""

    title: str
    commands: tuple[CommandSyntax, ...]
    caution: bool = False


@dataclass(frozen=True)
class Grammar:
    """A family of commands under ``root``, by purpose. ``kinds`` closes a kind of value over its words."""

    root: str
    sections: tuple[Section, ...]
    kinds: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    project_title: str = ""

    def command(self, name: str) -> CommandSyntax:
        for section in self.sections:
            for command in section.commands:
                if command.name == name:
                    return command
        raise KeyError(name)


class Mismatch(Exception):
    """The command line has no unique reading."""


class Ambiguous(Mismatch):
    """Two complete readings of the same words. Neither is preferred."""


@dataclass(frozen=True)
class Match:
    """A derivation of a command line.

    ``values`` holds every destination of the command: False for a flag
    that is absent, None for an option or a word that is absent, an empty
    tuple for absent repeated words. ``outside`` names each destination
    whose word is not in the closed domain of its position; a command line
    with such a word has no derivation, and :func:`parse` returns this
    reading of it so that the caller can say what the word is instead.
    """

    track: Track
    values: Mapping[str, object]
    project: bool
    outside: tuple[str, ...] = ()


def is_kind(form: str) -> bool:
    """Whether a form names a kind of value; otherwise it is a word typed as shown."""
    return form[:1].isupper()


# The grammar as text: drawing tokens, synopses, help.


def tokens(expr: Expr) -> tuple[str, ...]:
    """The parts of a use as the syntax diagram draws them, one token per box or bracketed group."""
    match expr:
        case Arg():
            return ("|".join(expr.forms),)
        case Flag():
            return (expr.name,)
        case Option():
            return (expr.spelling,)
        case Many1():
            return (f"{'|'.join(expr.inner.forms)}...",)
        case Rest():
            return (f"-- {expr.metavar}",)
        case Opt():
            suffix = "..." if isinstance(expr.inner, Option) and expr.inner.repeatable else ""
            return (f"[{' '.join(tokens(expr.inner))}]{suffix}",)
        case Alt():
            return ("|".join(token for branch in expr.branches for token in tokens(branch)),)
        case Scoped():
            return (*tokens(expr.by), *tokens(expr.then))
        case Seq():
            return tuple(token for item in expr.items for token in tokens(item))


def synopsis(command: CommandSyntax, track: Track) -> str:
    """One use on one line: ``set NAME VALUE``."""
    return " ".join((command.name, *tokens(track.expr)))


def brief(command: CommandSyntax, track: Track) -> str:
    """The use without its optional options, each position under its usage name: the row of the group's help."""

    def parts(expr: Expr) -> tuple[str, ...]:
        match expr:
            case Arg():
                return (expr.name,)
            case Many1():
                return (f"{expr.inner.name}...",)
            case Opt(inner=Arg() as inner):
                return (f"[{inner.name}]",)
            case Opt():
                return ()
            case Seq():
                return tuple(part for item in expr.items for part in parts(item))
            case Scoped():
                return (*tokens(expr.by), *parts(expr.then))
            case _:
                return tokens(expr)

    return " ".join((command.name, *parts(track.expr)))


def _nodes(expr: Expr) -> Iterator[Expr]:
    """Every node of an expression, parents first, in the order of the text."""
    yield expr
    match expr:
        case Seq():
            for item in expr.items:
                yield from _nodes(item)
        case Alt():
            for branch in expr.branches:
                yield from _nodes(branch)
        case Opt() | Many1():
            yield from _nodes(expr.inner)
        case Scoped():
            yield from _nodes(expr.by)
            yield from _nodes(expr.then)
        case _:
            pass


def options_of(command: CommandSyntax) -> dict[str, Flag | Option]:
    """The options of a command by name, in the order of their first appearance."""
    found: dict[str, Flag | Option] = {}
    for track in command.tracks:
        for node in _nodes(track.expr):
            if isinstance(node, (Flag, Option)):
                previous = found.setdefault(node.name, node)
                if type(previous) is not type(node) or (
                    isinstance(previous, Option) and isinstance(node, Option) and
                    (len(previous.additional), previous.qualifier, previous.repeatable) !=
                    (len(node.additional), node.qualifier, node.repeatable)
                ):
                    raise Mismatch(f"Inconsistent syntax for {node.name} in {command.name}.")
    parents: dict[str, str] = {}
    for option in found.values():
        if isinstance(option, Option) and option.qualifier:
            marker = option.qualifier[0]
            if marker in found or marker in parents:
                raise Mismatch(f"Conflicting qualifier {marker} in {command.name}.")
            parents[marker] = option.name
    return found


def former_options(command: CommandSyntax) -> tuple[str, ...]:
    """The options that a refusal of the command names and no use takes: those the command had earlier."""
    known = options_of(command)
    return tuple(dict.fromkeys(name for refusal in command.refusals for name in sorted(refusal.given)
                               if name not in known))


def selectors(command: CommandSyntax) -> tuple[str, ...]:
    """The options that select the project's scope on this command, in order."""
    found: dict[str, None] = {}
    for track in command.tracks:
        for node in _nodes(track.expr):
            if isinstance(node, Scoped):
                for flag in _nodes(node.by):
                    if isinstance(flag, Flag):
                        found.setdefault(flag.name)
    return tuple(found)


def scope_options(grammar: Grammar) -> tuple[str, ...]:
    """Every option that selects the project's scope on some command of the grammar, in order."""
    found: dict[str, None] = {}
    for section in grammar.sections:
        for command in section.commands:
            for name in selectors(command):
                found.setdefault(name)
    return tuple(found)


def scoped_commands(grammar: Grammar) -> tuple[str, ...]:
    """The commands that have a use in the project's scope, in order."""
    return tuple(command.name for section in grammar.sections for command in section.commands if selectors(command))


def destinations(command: CommandSyntax) -> dict[str, object]:
    """Every destination of a command with the value it has when its part is absent."""
    found: dict[str, object] = {}
    for track in command.tracks:
        for node in _nodes(track.expr):
            match node:
                case Many1():
                    found[node.inner.dest] = ()
                case Rest():
                    found[node.dest] = ()
                case Flag():
                    found.setdefault(node.dest, False)
                case Option(repeatable=True):
                    found[node.dest] = ()
                case Option() | Arg():
                    found.setdefault(node.dest, None)
                case _:
                    pass
    return found


def _positions(expr: Expr) -> tuple[tuple[Arg, bool, bool], ...]:
    """The positions of one use: the argument, whether it may be absent, whether it repeats."""
    match expr:
        case Arg():
            return ((expr, False, False),)
        case Many1():
            return ((expr.inner, False, True),)
        case Opt():
            return tuple((arg, True, repeats) for arg, _optional, repeats in _positions(expr.inner))
        case Seq():
            return tuple(position for item in expr.items for position in _positions(item))
        case Scoped():
            return _positions(expr.then)
        case _:
            return ()


def _requires_rest(expr: Expr, target: Rest) -> bool:
    """Whether ``expr`` cannot be derived without ``target``."""
    match expr:
        case Rest():
            return expr == target
        case Seq():
            return any(_requires_rest(item, target) for item in expr.items)
        case Alt():
            return bool(expr.branches) and all(_requires_rest(branch, target) for branch in expr.branches)
        case Scoped():
            return _requires_rest(expr.then, target)
        case _:
            return False


def usage(prog: str, command: CommandSyntax) -> str:
    """The usage line: every option of the command, its positions under their usage names, then what follows ``--``.

    A position that some use lacks is in brackets. The uses themselves, with
    the words and options that go together, are the ``forms`` of the help.
    """
    parts = ["[-h]"]
    for option in options_of(command).values():
        parts.extend(tokens(Opt(option)))
    shapes = [_positions(track.expr) for track in command.tracks]
    for index in range(max(len(shape) for shape in shapes)):
        present = [shape[index] for shape in shapes if len(shape) > index]
        arg, _optional, repeats = present[0]
        text = f"{arg.name}..." if repeats else arg.name
        optional = len(present) < len(shapes) or any(optional for _arg, optional, _repeats in present)
        parts.append(f"[{text}]" if optional else text)
    rests = [node for track in command.tracks for node in _nodes(track.expr) if isinstance(node, Rest)]
    for rest in dict.fromkeys(rests):
        text = f"-- {rest.metavar}"
        parts.append(text if all(_requires_rest(track.expr, rest) for track in command.tracks) else f"[{text}]")
    prefix = f"usage: {prog}"
    single_line = " ".join((prefix, *parts))
    # Two help widths keep the usage of every project config command on one line, as before.
    if len(single_line) <= 2 * _HELP_WIDTH:
        return single_line
    lines = [prefix]
    for part in parts:
        if len(lines[-1]) + 1 + len(part) > _HELP_WIDTH:
            lines.append("    " + part)
        else:
            lines[-1] += " " + part
    return "\n".join(lines)


def render_help(prog: str, command: CommandSyntax, description: str, kinds: Mapping[str, tuple[str, ...]]) -> str:
    """The help of one command: the usage line, what it does, its forms, its positions and its options.

    A closed kind that a form names is listed with its words, from ``kinds``.
    Text is wrapped at 79 columns.
    """
    lines = [usage(prog, command), ""]
    if description:
        lines += [*textwrap.wrap(description, _HELP_WIDTH), ""]
    if len(command.tracks) > 1 or "\n" not in lines[0]:
        lines.append("forms:")
        lines += [f"  {synopsis(command, track)}" for track in command.tracks]
    else:
        lines.pop()  # The first argument table supplies the blank line.
    arguments: dict[str, str] = {}
    for track in command.tracks:
        for arg, _optional, _repeats in _positions(track.expr):
            if arg.help:
                arguments.setdefault(arg.name, arg.help)
            for form in arg.forms:
                if form in kinds:
                    arguments.setdefault(form, f"One of {', '.join(kinds[form])}.")
    rows = [("-h, --help", "show this help message and exit")]
    rows += [(option.spelling if isinstance(option, Option) else option.name, option.help)
             for option in options_of(command).values()]
    for title, table in (("arguments", list(arguments.items())), ("options", rows)):
        if table:
            width = max(len(name) for name, _text in table)
            lines += ["", f"{title}:"]
            for name, text in table:
                first, *rest = textwrap.wrap(text, _HELP_WIDTH - width - 4) or [""]
                lines.append(f"  {name.ljust(width)}  {first}".rstrip())
                lines += [f"  {' ' * width}  {line}" for line in rest]
    return "\n".join(lines) + "\n"


def project_rows(grammar: Grammar) -> tuple[tuple[str, str], ...]:
    """The rows of the help's project section: per scope option and summary, the commands that take it."""
    rows: dict[tuple[str, str], list[str]] = {}
    for section in grammar.sections:
        for command in section.commands:
            for track in command.tracks:
                for node in _nodes(track.expr):
                    if not isinstance(node, Scoped):
                        continue
                    flags = [flag.name for flag in _nodes(node.by) if isinstance(flag, Flag)]
                    for flag, summary in zip(flags, node.rows):
                        names = rows.setdefault((flag, summary), [])
                        if command.name not in names:
                            names.append(command.name)
    return tuple((f"{' | '.join(names)} {flag}", summary) for (flag, summary), names in rows.items())


def command_lines(command: CommandSyntax, track: Track) -> tuple[tuple[str, ...], ...]:
    """One example per combination of the use's choices, the name of each kind standing for its value.

    A repeated position is given twice. The lines are in the canonical
    order of the grammar, options after the words that precede them.
    """

    def expand(expr: Expr) -> list[tuple[str, ...]]:
        match expr:
            case Arg():
                return [(form,) for form in expr.forms]
            case Flag():
                return [(expr.name,)]
            case Option():
                occurrence = (expr.name, expr.metavar, *expr.additional)
                example = occurrence * (2 if expr.repeatable else 1)
                return [example, (*example, *expr.qualifier)] if expr.qualifier else [example]
            case Many1():
                return [(form, form) for form in expr.inner.forms]
            case Rest():
                return [("--", expr.metavar)]
            case Opt():
                return [(), *expand(expr.inner)]
            case Alt():
                return [line for branch in expr.branches for line in expand(branch)]
            case Scoped():
                return expand(Seq((expr.by, expr.then)))
            case Seq():
                return [tuple(word for part in parts for word in part)
                        for parts in product(*(expand(item) for item in expr.items))]

    return tuple((command.name, *line) for line in expand(track.expr))


def domain(grammar: Grammar, track: Track, dest: str) -> tuple[str, ...]:
    """The words the position ``dest`` of a use takes; empty when one of its kinds is open."""
    for node in _nodes(track.expr):
        if isinstance(node, Arg) and node.dest == dest:
            if any(is_kind(form) and form not in grammar.kinds for form in node.forms):
                return ()
            return tuple(word for form in node.forms for word in grammar.kinds.get(form, (form,)))
    raise KeyError(dest)


# The parser.

_NEGATIVE_NUMBER = re.compile(r"-(?:[0-9]+|[0-9]*\.[0-9]+)")


def _is_word(token: str) -> bool:
    """Whether ``token`` before ``--`` is a word or an option's value rather than an option."""
    return not token.startswith("-") or token == "-" or _NEGATIVE_NUMBER.fullmatch(token) is not None


def _split(command: CommandSyntax,
           argv: Sequence[str]) -> tuple[list[str], dict[str, object], tuple[str, ...] | None]:
    """Separate the options of a command line from its words; the words keep their order.

    The tokens after a standalone ``--`` are words. On a command with a
    :class:`Rest` they are returned apart instead, as they are; None says
    that the command line has no such part.
    """
    known = options_of(command)
    former = former_options(command)
    qualifiers = {option.qualifier[0]: option.name for option in known.values()
                  if isinstance(option, Option) and option.qualifier}
    verbatim = any(isinstance(node, Rest) for track in command.tracks for node in _nodes(track.expr))
    words: list[str] = []
    given: dict[str, object] = {}
    rest: tuple[str, ...] | None = None
    arguments = list(argv)
    while arguments:
        token = arguments.pop(0)
        if token == "--":
            if verbatim:
                rest = tuple(arguments)
            else:
                words.extend(arguments)
            break
        if _is_word(token):
            words.append(token)
            continue
        name, equals, value = token.partition("=")
        if name in former:
            given[name] = True
            continue
        option = known.get(name)
        if name in qualifiers:
            raise Mismatch(f"argument {name}: give it once immediately after {qualifiers[name]} and its values")
        if option is None:
            raise Mismatch(f"unrecognized arguments: {token}")
        if name in given and not (isinstance(option, Option) and option.repeatable):
            raise Mismatch(f"argument {name}: given more than once")
        if isinstance(option, Flag):
            if equals:
                raise Mismatch(f"argument {name}: ignored explicit argument {value!r}")
            given[name] = True
            continue
        fields = [value] if equals else []
        while len(fields) < 1 + len(option.additional):
            if not arguments or not _is_word(arguments[0]):
                expected = " ".join((option.metavar, *option.additional)) if option.additional else "one argument"
                raise Mismatch(f"argument {name}: expected {expected}")
            fields.append(arguments.pop(0))
        if option.qualifier and arguments:
            marker, label = option.qualifier
            next_name, inline, supplied = arguments[0].partition("=")
            if next_name == marker:
                arguments.pop(0)
                if inline:
                    fields.append(supplied)
                elif arguments and _is_word(arguments[0]):
                    fields.append(arguments.pop(0))
                else:
                    raise Mismatch(f"argument {marker}: expected {label} after {name}")
        parsed: object = tuple(fields) if option.additional or option.qualifier else fields[0]
        if option.repeatable:
            earlier = given.get(name, ())
            assert isinstance(earlier, tuple)
            parsed = (*earlier, parsed)
        given[name] = parsed
    return words, given, rest


@dataclass(frozen=True)
class _Line:
    """A command line as :func:`_split` reads it, and the kinds that close a position."""

    words: Sequence[str]
    given: Mapping[str, object]
    rest: tuple[str, ...] | None
    kinds: Mapping[str, tuple[str, ...]]


@dataclass(frozen=True)
class _State:
    position: int
    options: frozenset[str]
    values: tuple[tuple[str, object], ...] = ()
    project: bool = False
    outside: tuple[str, ...] = ()
    rest_taken: bool = False
    choices: tuple[str, ...] = ()

    def take(self, dest: str, value: object, **changes: Any) -> "_State":
        """The state after ``dest`` received ``value``, with ``changes`` to its other fields."""
        return replace(self, values=(*self.values, (dest, value)), **changes)


def _takes(arg: Arg, word: str, kinds: Mapping[str, tuple[str, ...]]) -> bool:
    """Whether ``word`` is in the domain of the position: one of its words, or a value of one of its kinds."""
    return any(word in kinds[form] if form in kinds else True if is_kind(form) else word == form for form in arg.forms)


def _derive(expr: Expr, state: _State, line: _Line, relaxed: bool) -> Iterator[_State]:
    """Every way ``expr`` derives a prefix of what ``state`` has left."""
    words = line.words
    match expr:
        case Arg():
            if state.position < len(words):
                word = words[state.position]
                inside = _takes(expr, word, line.kinds)
                if inside or relaxed:
                    yield state.take(expr.dest, word, position=state.position + 1,
                                     outside=state.outside if inside else (*state.outside, expr.dest))
        case Many1():
            arg = expr.inner
            # Try every possible length. Only complete derivations count.
            for end in range(len(words), state.position, -1):
                chosen = tuple(words[state.position:end])
                if len(chosen) > 1 and chosen[0] in expr.reserved_prefixes:
                    continue
                inside = all(_takes(arg, word, line.kinds) for word in chosen)
                if inside or relaxed:
                    yield state.take(arg.dest, chosen, position=end,
                                     outside=state.outside if inside else (*state.outside, arg.dest))
        case Rest():
            if line.rest and not state.rest_taken:
                yield state.take(expr.dest, line.rest, rest_taken=True)
        case Flag() | Option():
            if expr.name in state.options:
                yield state.take(expr.dest, line.given[expr.name], options=state.options - {expr.name})
        case Opt():
            yield from _derive(expr.inner, replace(state, choices=(*state.choices, "take")), line, relaxed)
            yield replace(state, choices=(*state.choices, "omit"))
        case Alt():
            for index, branch in enumerate(expr.branches, 1):
                yield from _derive(branch, replace(state, choices=(*state.choices, f"alt {index}")), line, relaxed)
        case Scoped():
            for selected in _derive(expr.by, state, line, relaxed):
                yield from _derive(expr.then, replace(selected, project=True), line, relaxed)
        case Seq():
            if not expr.items:
                yield state
                return
            for first in _derive(expr.items[0], state, line, relaxed):
                yield from _derive(Seq(expr.items[1:]), first, line, relaxed)


def _scoped_only(command: CommandSyntax) -> tuple[str, ...]:
    """The options that this command takes in the project's scope and nowhere else, selectors apart."""
    inside: dict[str, None] = {}
    outside: set[str] = set()
    for track in command.tracks:
        scoped = {id(node) for part in _nodes(track.expr) if isinstance(part, Scoped) for node in _nodes(part.then)}
        for node in _nodes(track.expr):
            if isinstance(node, (Flag, Option)):
                if id(node) in scoped:
                    inside.setdefault(node.name)
                else:
                    outside.add(node.name)
    return tuple(name for name in inside if name not in outside)


def _diagnose(grammar: Grammar, command: CommandSyntax, words: Sequence[str], given: Mapping[str, object]) -> str:
    for refusal in command.refusals:
        if (refusal.given <= given.keys() and not refusal.absent & given.keys()
                and (refusal.first_word is None or words[:1] == [refusal.first_word])
                and (refusal.words is None or refusal.words == len(words))):
            return refusal.message.replace("{words}", " ".join(words))
    select = selectors(command)
    stray = [name for name in _scoped_only(command) if name in given]
    if stray and not any(name in given for name in select):
        several = len(stray) > 1
        return (f"{' and '.join(stray)} {'describe' if several else 'describes'} a change to the project; give "
                f"{' or '.join(select)} as well, or leave {'them' if several else 'it'} out.")
    forms = "\n".join(f"  {grammar.root} {synopsis(command, track)}" for track in command.tracks)
    return f"The arguments fit no form of '{grammar.root} {command.name}'. Its forms:\n{forms}"


def parse(grammar: Grammar, command: CommandSyntax, argv: Sequence[str]) -> Match:
    """Return the sole complete reading. A second derivation is a grammar error.

    Relaxed readings are diagnostics for invalid words only. No command
    runs on a relaxed reading, and no tie is broken by declaration order.
    """
    words, given, rest = _split(command, argv)
    line = _Line(words, given, rest, grammar.kinds)
    start = _State(0, frozenset(given))
    defaults = destinations(command)

    def complete(relaxed: bool) -> Iterator[tuple[Match, tuple[str, ...]]]:
        for index, track in enumerate(command.tracks, 1):
            for end in _derive(track.expr, start, line, relaxed):
                if end.position == len(words) and not end.options and (end.rest_taken or rest is None):
                    match = Match(track, {**defaults, **dict(end.values)}, end.project, end.outside)
                    yield match, (f"track {index}", *end.choices)

    readings = complete(False)
    first = next(readings, None)
    if first is not None:
        second = next(readings, None)
        if second is not None:
            def describe(match: Match, choices: tuple[str, ...]) -> str:
                return (f"{synopsis(command, match.track)} ({', '.join(choices)})"
                        f" => {match.values!r}, project={match.project}")
            raise Ambiguous(f"Ambiguous command: {grammar.root} {command.name} {shlex.join(argv)}\n"
                            f"  1. {describe(*first)}\n  2. {describe(*second)}")
        return first[0]
    diagnostics = complete(True)
    diagnostic = next(diagnostics, None)
    if diagnostic is not None and next(diagnostics, None) is None:
        return diagnostic[0]
    raise Mismatch(_diagnose(grammar, command, words, given))
