"""Unit tests of ``scripts/config_syntax_diagram.py``: the drawing spells its grammar, and the grammar is the program's.

The grammar of the drawing is written by hand, as synopses. The tests of the
second half hold it to ``devcapsule project config``: every command line a
synopsis stands for is parsed by the parser the command declares, every
option and value that parser declares is drawn, the commands are those of the
ordinary help, and what is drawn as an edit of the project is what the console
channel refuses as one.
"""
from __future__ import annotations

import argparse
import importlib.util
import re
import sys
from html import unescape
from pathlib import Path
from typing import Any, NoReturn

import pytest

from devcapsule.commands.framework import Command
from devcapsule.commands.project import ConfigGroup
from devcapsule.configuration import console_channel

_SCRIPT = Path(__file__).resolve().parents[3] / "scripts" / "config_syntax_diagram.py"


def _load(path: Path) -> Any:
    """The script as a module."""
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # The dataclass of the script looks its module up by name.
    spec.loader.exec_module(module)
    return module


syntax = _load(_SCRIPT)

_GRAMMAR = (
    syntax.Section("Settings", ("set NAME VALUE", "set NAME VALUE --recommended [--because REASON]")),
    syntax.Section("Software", ("add CAPABILITY... --required|--offered",)),
)
"""A grammar small enough to read: a shared beginning, an option with a value, an optional part, alternatives."""

_LINES = [
    line for section in syntax.SYNTAX for synopsis in section.synopses for line in syntax.command_lines(synopsis)
]
"""Every command line the drawn grammar stands for."""

_COMMANDS = list(dict.fromkeys(line[0] for line in _LINES))


class _Parser(argparse.ArgumentParser):
    """A parser that raises where argparse would end the process."""

    def error(self, message: str) -> NoReturn:
        raise ValueError(message)


def _parser(command: str) -> argparse.ArgumentParser:
    """The parser the program declares for one ``config`` command."""
    leaf = ConfigGroup.resolve([command])
    assert leaf is not None and issubclass(leaf, Command), command
    parser = _Parser(prog=command, allow_abbrev=False)
    leaf.configure(parser)
    return parser


def _drawn(dot: str) -> tuple[dict[str, str], dict[str, str], list[tuple[str, str]]]:
    """A DOT text as its labels by node, its fill colors by node, and its edges."""
    labels = {
        node: " ".join(unescape(re.sub(r"<[^>]*>", "", label)).split())
        for node, label in re.findall(r'^\s+"([^"]*)" \[label=<(.*?)>, style=', dot, re.MULTILINE)
    }
    fills = dict(re.findall(r'^\s+"([^"]*)" \[.*fillcolor="([^"]*)"', dot, re.MULTILINE))
    edges = re.findall(r'^\s+"([^"]*)" -> "([^"]*)"', dot, re.MULTILINE)
    return labels, fills, edges


def _paths(dot: str) -> set[tuple[str, ...]]:
    """The labels along every path from the root to a node that nothing follows."""
    labels, _fills, edges = _drawn(dot)
    found: set[tuple[str, ...]] = set()

    def walk(node: str, words: tuple[str, ...]) -> None:
        following = [target for source, target in edges if source == node]
        if not following:
            found.add(words)
        for target in following:
            walk(target, (*words, labels[target]) if target in labels else words)

    walk(syntax.ROOT, ())
    return found


def _comment(dot: str) -> str:
    found = re.search(r'comment="([^"]*)"', dot)
    assert found is not None
    return found.group(1)


def test_command_lines_take_each_alternative_and_each_optional_part_both_ways() -> None:
    """Precondition: a synopsis with a repeated value, two alternatives and an optional option with a value.
    Action: command_lines. Postcondition: the four command lines it stands for, the repeated value given twice."""
    lines = syntax.command_lines("add CAPABILITY... --required|--offered [--because REASON]")

    assert set(lines) == {
        ("add", "CAPABILITY", "CAPABILITY", "--required"),
        ("add", "CAPABILITY", "CAPABILITY", "--required", "--because", "REASON"),
        ("add", "CAPABILITY", "CAPABILITY", "--offered"),
        ("add", "CAPABILITY", "CAPABILITY", "--offered", "--because", "REASON"),
    }
    assert len(lines) == 4


def test_every_path_of_the_drawing_spells_one_synopsis() -> None:
    """Precondition: a grammar of three synopses, two of which begin alike and one of which has alternatives.
    Action: diagram. Postcondition: the paths from the root to an end are the synopses, each alternative its own
    path, an option in one node with its value, and no other path."""
    paths = _paths(syntax.diagram(_GRAMMAR))

    assert paths == {
        ("set", "NAME", "VALUE"),
        ("set", "NAME", "VALUE", "--recommended", "[ --because REASON ]"),
        ("add", "CAPABILITY...", "--required"),
        ("add", "CAPABILITY...", "--offered"),
    }


def test_synopses_that_begin_alike_share_their_first_nodes() -> None:
    """Precondition: two synopses that both begin 'set NAME VALUE'. Action: diagram.
    Postcondition: 'set', 'NAME' and 'VALUE' are drawn once each."""
    labels, _fills, _edges = _drawn(syntax.diagram(_GRAMMAR))

    drawn = list(labels.values())
    assert [drawn.count(word) for word in ("set", "NAME", "VALUE")] == [1, 1, 1]


def test_a_project_option_and_what_follows_it_are_drawn_apart_from_a_checkout_change() -> None:
    """Precondition: a synopsis that reaches '--recommended' after 'set NAME VALUE'. Action: diagram.
    Postcondition: the option and the part after it share one fill, and the nodes before it have another."""
    labels, fills, _edges = _drawn(syntax.diagram(_GRAMMAR))

    fill = {label: fills.get(node, "the default") for node, label in labels.items() if node != syntax.ROOT}
    assert fill["--recommended"] == fill["[ --because REASON ]"] == fill["--required"]
    assert fill["--recommended"] not in {fill["set"], fill["NAME"], fill["VALUE"], fill["CAPABILITY..."]}


def test_stale_finds_nothing_in_files_made_from_the_grammar() -> None:
    """Precondition: the DOT text of a grammar, and an image that holds the comment of that text.
    Action: stale. Postcondition: no finding."""
    dot = syntax.diagram(_GRAMMAR)

    assert syntax.stale(_GRAMMAR, dot, f"<svg><!-- {_comment(dot)} --></svg>") == []


def test_stale_names_a_source_the_grammar_no_longer_gives() -> None:
    """Precondition: the DOT text and the image of a grammar that has since gained a synopsis.
    Action: stale with the present grammar. Postcondition: one finding for the source and one for the image."""
    before = syntax.diagram(_GRAMMAR[:1])

    findings = syntax.stale(_GRAMMAR, before, f"<svg><!-- {_comment(before)} --></svg>")

    assert [finding.split()[0] for finding in findings] == [syntax.DOT_NAME, syntax.SVG_NAME]


def test_stale_names_an_image_that_was_not_rendered_again() -> None:
    """Precondition: the present DOT text, beside an image that holds the comment of an earlier text.
    Action: stale. Postcondition: the one finding names the image."""
    earlier = _comment(syntax.diagram(_GRAMMAR[:1]))

    findings = syntax.stale(_GRAMMAR, syntax.diagram(_GRAMMAR), f"<svg><!-- {earlier} --></svg>")

    assert [finding.split()[0] for finding in findings] == [syntax.SVG_NAME]


def test_stale_names_both_files_when_neither_exists() -> None:
    """Precondition: no source and no image. Action: stale. Postcondition: a finding for each file."""
    findings = syntax.stale(_GRAMMAR, None, None)

    assert [finding.split()[0] for finding in findings] == [syntax.DOT_NAME, syntax.SVG_NAME]


@pytest.mark.parametrize("line", _LINES, ids=" ".join)
def test_the_program_parses_every_command_line_of_the_grammar(line: tuple[str, ...]) -> None:
    """Precondition: one command line the drawn grammar stands for, values standing for themselves.
    Action: parse it with the parser its command declares. Postcondition: the parser accepts it."""
    _parser(line[0]).parse_args(list(line[1:]))


@pytest.mark.parametrize("command", _COMMANDS)
def test_the_grammar_draws_every_option_and_value_a_command_declares(command: str) -> None:
    """Precondition: the usage line of one command's parser. Action: collect the words of the command's drawn
    command lines. Postcondition: the options drawn are the options declared, and so are the values."""
    usage = _parser(command).format_usage()
    words = {word for line in _LINES if line[0] == command for word in line[1:]}

    assert {word for word in words if word.startswith("--")} == set(re.findall(r"--[a-z][a-z-]*", usage))
    assert {word for word in words if word[:1].isupper()} == set(re.findall(r"\b[A-Z][A-Z:]+\b", usage))


def test_the_grammar_draws_the_commands_of_the_ordinary_help_under_its_purposes() -> None:
    """Precondition: the sections of the ordinary help of 'project config'. Action: read the drawn grammar's
    sections. Postcondition: each has the title of a help section and that section's commands in its order, and
    no command of the help is left out."""
    listed = {
        section.title: list(dict.fromkeys(synopsis.split()[0] for synopsis, _summary in section.rows))
        for section in ConfigGroup.help_sections()
    }

    drawn = {
        section.title: list(dict.fromkeys(synopsis.split()[0] for synopsis in section.synopses))
        for section in syntax.SYNTAX
    }

    assert drawn == {title: listed[title] for title in drawn}
    assert {command for commands in listed.values() for command in commands} == set(_COMMANDS)


@pytest.mark.parametrize("line", _LINES, ids=" ".join)
def test_a_command_line_is_drawn_as_a_project_edit_exactly_when_the_console_channel_refuses_it_as_one(
    line: tuple[str, ...],
) -> None:
    """Precondition: one command line the drawn grammar stands for. Action: ask the drawing and the console
    channel whether it edits the project's shared files. Postcondition: they give the same answer."""
    assert syntax.edits_the_project(line) == console_channel.edits_the_project(list(line))
