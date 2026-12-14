"""Contracts of scripts/config_syntax_diagram.py with grammars and file contents supplied by the test.

Each test builds a small grammar of ``devcapsule.cli_grammar`` values and
reads the DOT text or the findings the script returns for it. No test
starts Graphviz.
"""
from __future__ import annotations

from html import escape
from importlib import import_module
import re

from devcapsule.cli_grammar import (
    Alt, Arg, CommandSyntax, Flag, Grammar, Many1, Opt, Option, Rest, Scoped, Section, Seq, Track,
)

syntax = import_module("scripts.config_syntax_diagram")

SEE = Grammar("tool", (Section("See", (CommandSyntax("show", (Track(Seq(())),)),)),))
"""One command with one use and no argument."""


def _statements(grammar: Grammar) -> list[str]:
    """The node and edge statements of the drawing, without their indentation."""
    return [line.strip() for line in syntax.diagram(grammar).splitlines() if line.strip().startswith('"')]


def test_diagram_ends_every_use_with_its_own_mark() -> None:
    """Each use of each command ends in one circle, so the number of circles is the number of uses."""
    grammar = Grammar("tool", (Section("Work", (
        CommandSyntax("go", (Track(Seq(())), Track(Seq((Arg("where", ("NAME",)),))))),
        CommandSyntax("stop", (Track(Seq((Opt(Flag("--now", "now")),))),)),
    )),))

    marks = [line for line in _statements(grammar) if "shape=circle" in line]

    assert len(marks) == 3


def test_diagram_gives_each_alternative_a_box_and_joins_them_in_a_point() -> None:
    """A position with two forms is two boxes, and one point where the track continues."""
    grammar = Grammar("tool", (Section("Work", (CommandSyntax("pick", (
        Track(Seq((Arg("side", ("left", "right")), Arg("item", ("NAME",))))),
    )),)),))

    lines = _statements(grammar)

    assert [line.split(" [")[0] for line in lines if "shape=point" in line] == ['"Work: pick left|right (join)"']
    assert '"Work: pick left" -> "Work: pick left|right (join)" [arrowhead=none];' in lines
    assert '"Work: pick right" -> "Work: pick left|right (join)" [arrowhead=none];' in lines
    assert '"Work: pick left|right (join)" -> "Work: pick left|right NAME";' in lines


def test_diagram_colors_a_use_as_the_projects_from_its_scope_option_onward() -> None:
    """The boxes before the scope option keep the ordinary color. The option, what follows it and the end
    of the use take the project's color, on boxes and edges."""
    grammar = Grammar("tool", (Section("Work", (CommandSyntax("paint", (
        Track(Seq((Arg("what", ("NAME",)), Scoped(Alt((Flag("--team", "team"), Flag("--all", "everyone"))),
                                                   Seq((Opt(Option("--why", "REASON", "why")),)))))),
    )),)),))

    lines = _statements(grammar)

    boxes = {line.split('" [')[0].removeprefix('"'): line for line in lines if "->" not in line}
    project = re.search(r' color="(#[0-9a-f]+)"', boxes["Work: paint NAME --team"])
    assert project is not None
    colored = {name for name, line in boxes.items() if f'color="{project.group(1)}"' in line}
    assert colored == {"Work: paint NAME --team", "Work: paint NAME --all", "Work: paint NAME --team|--all (join)",
                       "Work: paint NAME --team|--all [--why REASON]",
                       "Work: paint NAME --team|--all [--why REASON] (end)"}
    assert '"Work: paint NAME" -> "Work: paint NAME --team" [color="%s"];' % project.group(1) in lines
    assert '"Work: paint" -> "Work: paint NAME";' in lines


def test_diagram_colors_only_a_scoped_use_when_another_use_shares_its_flag_name() -> None:
    """Project color comes from ``Scoped`` on the use itself, not from a flag spelling shared with another use."""
    grammar = Grammar("tool", (Section("Work", (
        CommandSyntax("paint", (Track(Seq((Scoped(Flag("--team", "team")),))),)),
        CommandSyntax("sketch", (Track(Seq((Flag("--team", "team"),))),)),
    )),))

    boxes = {line.split('" [')[0].removeprefix('"'): line for line in _statements(grammar) if "->" not in line}

    assert 'color="' in boxes["Work: paint --team"]
    assert 'color="' not in boxes["Work: sketch --team"]


def test_diagram_repeats_every_alternative_of_a_repeated_position() -> None:
    """A repeated position with two forms marks every alternative box with an ellipsis."""
    grammar = Grammar("tool", (Section("Work", (CommandSyntax("coat", (
        Track(Seq((Many1(Arg("layers", ("primer", "top"))),))),
    )),)),))

    boxes = {line.split('" [')[0].removeprefix('"') for line in _statements(grammar) if "->" not in line}

    assert {"Work: coat primer...", "Work: coat top..."} <= boxes


def test_diagram_draws_a_rest_as_one_box_with_its_terminator() -> None:
    """What follows ``--`` for another program is one box after the words, holding ``--`` and the name of
    what follows it."""
    grammar = Grammar("tool", (Section("Work", (CommandSyntax("spray", (
        Track(Seq((Arg("target", ("NAME",)), Rest("nozzle_options", "NOZZLE-OPTIONS")))),
    )),)),))

    boxes = {line.split('" [')[0].removeprefix('"') for line in _statements(grammar) if "->" not in line}

    assert "Work: spray NAME -- NOZZLE-OPTIONS" in boxes


def test_diagram_keeps_one_command_in_two_purposes_and_a_literal_end_word_apart() -> None:
    """The identifier of a box begins with its purpose, and a word that reads like the end mark does not
    take the mark's identifier."""
    grammar = Grammar("tool", (
        Section("One", (CommandSyntax("go", (Track(Seq(())), Track(Seq((Arg("mark", ("(end)",)),))))),)),
        Section("Two", (CommandSyntax("go", (Track(Seq(())),)),)),
    ))

    names = [line.split(" [")[0] for line in _statements(grammar) if "->" not in line]

    assert len(names) == len(set(names))
    assert {'"One: go"', '"Two: go"', '"One: go (end)"', '"One: go (end) (end)"', '"One: go (end) #2"'} <= set(names)


def test_diagram_writes_markup_quotes_and_backslashes_as_literal_text() -> None:
    """A word with HTML markup, a quote and backslashes is escaped in its label and quoted in its
    identifier, and a purpose's title is escaped."""
    grammar = Grammar("tool", (Section("S & T", (CommandSyntax("show", (
        Track(Seq((Arg("word", ('a<&"b\\N\\',)),))),
    )),)),))

    text = syntax.diagram(grammar)

    assert "<B>a&lt;&amp;&quot;b\\\\N\\\\</B>" in text
    assert '"S & T: show a<&\\"b\\\\N\\\\" [label=' in text
    assert "label=<<B>S &amp; T</B>>" in text


def test_stale_names_both_missing_files() -> None:
    """A missing source and a missing image each get a finding."""
    findings = syntax.stale(SEE, None, None)

    assert [finding.split()[0] for finding in findings] == [syntax.DOT_NAME, syntax.SVG_NAME]


def test_stale_rejects_source_text_copied_into_an_image() -> None:
    """An SVG that quotes the current source still needs the checksum of its rendering."""
    source = syntax.diagram(SEE)
    image = f"<svg><desc>{escape(source)}</desc></svg>"

    findings = syntax.stale(SEE, source, image)

    assert [finding.split()[0] for finding in findings] == [syntax.SVG_NAME]


def test_wrap_diagram_lists_each_option_with_its_values_and_marks_only_the_repeatable() -> None:
    """The option table has one row per option of the single use, in order, with the value names of the
    grammar; only a repeatable option is marked, and the repeated position follows the table."""
    grammar = Grammar("tool", (Section("Wrap", (CommandSyntax("wrap", (Track(Seq((
        Opt(Option("--path", "NAME", "path")),
        Opt(Flag("--loose", "loose")),
        Opt(Option("--grant", "NAME", "grants", additional=("VALUE",), qualifier=("--justify", "WHY"), repeatable=True)),
        Many1(Arg("sources", ("SOURCE",))),
    ))),)),)),))

    drawing = syntax.wrap_diagram(grammar)

    rows = [re.sub(r"<[^>]+>", "|", line).split("|") for line in drawing.splitlines()
            if line.strip().startswith('<TR><TD ALIGN')]
    assert [[cell for cell in row if cell.strip()] for row in rows] == [
        ["--path", "NAME", "&#160;"], ["--loose", "&#160;", "&#160;"], ["--grant", "NAME VALUE [--justify WHY]", "repeatable"]]
    assert "<I>SOURCE...</I>" in drawing
