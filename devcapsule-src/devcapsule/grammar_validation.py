"""Find overlapping derivations in a CLI grammar before shipping it.

Options are split out before parsing, so only readings with identical
option sets and the same use of '--' can overlap. Expand the finite
choices, keeping repetitions as loops. Walk two positional readings
in lockstep to find a shortest common input. Revisiting the same two
suffixes adds no information, even for arbitrarily long lists.
"""

from __future__ import annotations

from collections import defaultdict, deque
from itertools import product
from typing import Iterator

from .cli_grammar import (
    Alt, Arg, CommandSyntax, Expr, Flag, Grammar, Many1, Opt, Option, Rest, Scoped, Seq,
    is_kind, options_of, parse,
)

__all__ = ["validate"]

_Part = Arg | Many1 | Flag | Option | Rest
_Words = tuple[Arg | Many1, ...]


def _shapes(expr: Expr) -> Iterator[tuple[_Part, ...]]:
    match expr:
        case Arg() | Many1() | Flag() | Option() | Rest():
            yield (expr,)
        case Opt():
            yield ()
            yield from _shapes(expr.inner)
        case Alt():
            for branch in expr.branches:
                yield from _shapes(branch)
        case Scoped():
            yield from _shapes(Seq((expr.by, expr.then)))
        case Seq():
            for parts in product(*map(_shapes, expr.items)):
                yield tuple(token for part in parts for token in part)


def _steps(words: _Words) -> Iterator[tuple[Arg, frozenset[str], _Words]]:
    if words:
        head, *tail = words
        if isinstance(head, Many1):
            yield head.inner, frozenset(), tuple(tail)
            # Continuing makes this a multiword list. Only its first
            # word is subject to the reserved prefix rule.
            yield head.inner, head.reserved_prefixes, (Many1(head.inner), *tail)
        else:
            yield head, frozenset(), tuple(tail)


def _domain(grammar: Grammar, arg: Arg) -> set[str] | None:
    if any(is_kind(form) and form not in grammar.kinds for form in arg.forms):
        return None
    return {word for form in arg.forms for word in grammar.kinds.get(form, (form,))}


def _common_word(grammar: Grammar, a: Arg, b: Arg, excluded: frozenset[str]) -> str | None:
    left, right = _domain(grammar, a), _domain(grammar, b)
    if left is None and right is None:
        word = "FOO"
        while word in excluded:
            word += "_"
        return word
    if left is None:
        return min((right or set()) - excluded, default=None)
    return min((left if right is None else left & right) - excluded, default=None)


def _witness(grammar: Grammar, left: _Words, right: _Words, distinct: bool) -> tuple[str, ...] | None:
    """Two splits of one shape are distinct once they take different steps."""
    pending: deque[tuple[_Words, _Words, bool, tuple[str, ...]]] = deque([(left, right, distinct, ())])
    visited: set[tuple[_Words, _Words, bool]] = set()
    while pending:
        left, right, distinct, prefix = pending.popleft()
        if not left and not right and distinct:
            return prefix
        if (left, right, distinct) in visited:
            continue
        visited.add((left, right, distinct))
        for (a, skip_a, rest_a), (b, skip_b, rest_b) in product(_steps(left), _steps(right)):
            word = _common_word(grammar, a, b, skip_a | skip_b)
            if word is not None:
                pending.append((rest_a, rest_b, distinct or rest_a != rest_b, (*prefix, word)))
    return None


def _check(grammar: Grammar, command: CommandSyntax) -> None:
    options_of(command)  # Verify that splitting options is itself unambiguous.
    seen: dict[tuple[frozenset[str], bool], list[_Words]] = defaultdict(list)
    for track in command.tracks:
        for shape in _shapes(track.expr):
            options = [part for part in shape if isinstance(part, (Flag, Option))]
            names = frozenset(option.name for option in options)
            rests = sum(isinstance(part, Rest) for part in shape)
            if len(names) != len(options) or rests > 1:
                continue  # The parser consumes each option and the verbatim tail only once.
            args = tuple(part for part in shape if isinstance(part, (Arg, Many1)))
            peers = seen[names, bool(rests)]
            # With zero or one list, the length uniquely determines its split.
            candidates = [(previous, True) for previous in peers]
            if sum(isinstance(arg, Many1) for arg in args) > 1:
                candidates.append((args, False))
            for previous, distinct in candidates:
                words = _witness(grammar, previous, args, distinct)
                if words is not None:
                    argv = [value for opt in options for value in (
                        (opt.name,) if isinstance(opt, Flag) else (opt.name, opt.metavar, *opt.additional))]
                    argv.extend(words)
                    if rests:
                        argv.extend(("--", "ARG"))
                    # Use the actual parser to report both complete readings.
                    parse(grammar, command, argv)
            peers.append(args)


def validate(grammar: Grammar) -> None:
    """Raise Ambiguous with a concrete command and both complete readings on overlap."""
    for section in grammar.sections:
        for command in section.commands:
            _check(grammar, command)
