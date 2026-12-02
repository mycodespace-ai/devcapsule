"""Contracts of scripts/config_syntax_diagram.py with grammars and file contents supplied by the test."""
from __future__ import annotations

from html import escape
from importlib import import_module

import pytest

syntax = import_module("scripts.config_syntax_diagram")


@pytest.mark.parametrize(("synopsis", "expected"), [
    ("show --choices [NAME]", [("show", "--choices"), ("show", "--choices", "NAME")]),
    ("pick --from|--to FIRST|SECOND", [
        ("pick", "--from", "FIRST"), ("pick", "--from", "SECOND"),
        ("pick", "--to", "FIRST"), ("pick", "--to", "SECOND"),
    ]),
    ("add [--input NAME...|default]", [
        ("add",), ("add", "--input", "NAME", "NAME"), ("add", "--input", "default"),
    ]),
    ("use --input NAME... [--preview]", [
        ("use", "--input", "NAME", "NAME"), ("use", "--input", "NAME", "NAME", "--preview"),
    ]),
])
def test_command_lines_expands_groups_without_repeating_the_option(
    synopsis: str, expected: list[tuple[str, ...]],
) -> None:
    """Each expansion keeps the option with its argument and repeats only the marked value."""
    lines = syntax.command_lines(synopsis)

    assert sorted(lines) == sorted(expected)


@pytest.mark.parametrize(("line", "project"), [
    (("set", "memory", "2g"), False),
    (("set", "memory", "2g", "--recommended"), True),
    (("add", "node", "--required"), True),
    (("remove", "node", "--offered"), True),
    (("set", "memory", "2g", "--recommended", "--preview"), True),
])
def test_in_project_scope_includes_previews(line: tuple[str, ...], project: bool) -> None:
    """A scope option selects the project, including when the user requests a preview."""
    assert syntax.in_project_scope(line) is project


def test_stale_names_both_missing_files() -> None:
    """A missing source and a missing image each get a finding."""
    grammar = (syntax.Section("See", ("show",)),)

    findings = syntax.stale(grammar, None, None)

    assert [finding.split()[0] for finding in findings] == [syntax.DOT_NAME, syntax.SVG_NAME]


def test_stale_rejects_source_text_copied_into_an_image() -> None:
    """An SVG that quotes the current source still needs the checksum of its rendering."""
    grammar = (syntax.Section("See", ("show",)),)
    source = syntax.diagram(grammar)
    image = f"<svg><desc>{escape(source)}</desc></svg>"

    findings = syntax.stale(grammar, source, image)

    assert [finding.split()[0] for finding in findings] == [syntax.SVG_NAME]
