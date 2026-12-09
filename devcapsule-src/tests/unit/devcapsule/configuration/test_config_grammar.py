"""Unit tests of ``devcapsule/configuration/config_grammar.py``: the grammar of ``devcapsule project config``.

The tests read ``CONFIG`` with the functions of ``devcapsule.cli_grammar``
and run no command.
"""
from __future__ import annotations

import pytest

from devcapsule.cli_grammar import CommandSyntax, Mismatch, command_lines, parse, scope_options
from devcapsule.configuration.config_grammar import CONFIG

COMMANDS = [command for section in CONFIG.sections for command in section.commands]


@pytest.mark.parametrize("command", COMMANDS, ids=lambda command: command.name)
def test_every_drawn_line_of_a_command_is_derived_by_the_use_that_draws_it(command: CommandSyntax) -> None:
    """Each example line of each use parses to that use and to no earlier one, and is in the project's
    scope exactly when it carries a scope option. The uses of a command therefore do not shadow one another."""
    for track in command.tracks:
        for line in command_lines(command, track):
            words = [CONFIG.kinds[word][0] if word in CONFIG.kinds else word for word in line[1:]]
            match = parse(CONFIG, command, words)
            assert match.track is track and not match.outside, line
            assert match.project == any(word in scope_options(CONFIG) for word in line), line


@pytest.mark.parametrize(("command", "argv"), [
    ("show", ["--choices", "--json"]),
    ("set", ["memory", "4g", "--because", "the index"]),
    ("forget", ["memory", "--preview"]),
    ("ide", ["python-ide", "--recommended", "--unverified"]),
    ("add", ["node", "--required", "--offered"]),
    ("remove", ["node", "--because", "unused", "--required"]),
    ("use", ["frontend-ide", "vscode", "--preview"]),
    ("authorize", ["network", "host", "--recommended"]),
    ("authorize", ["--all-recommended", "network"]),
    ("authorize", ["network", "host", "the build needs it"]),
    ("deny", []),
    ("bind", ["home"]),
    ("check", ["extra"]),
])
def test_a_line_that_no_use_draws_is_refused(command: str, argv: list[str]) -> None:
    """Options that belong to another scope or purpose, options that exclude one another, and too few or
    too many words have no derivation."""
    with pytest.raises(Mismatch):
        parse(CONFIG, CONFIG.command(command), argv)


@pytest.mark.parametrize(("command", "argv"), [
    ("set", ["network", "host", "--recommended"]),
    ("forget", ["node", "--recommended"]),
    ("authorize", ["host-x11", "true", "--recommended", "--because", "screens"]),
])
def test_a_name_the_project_cannot_recommend_is_read_as_outside_its_position(command: str, argv: list[str]) -> None:
    """In the project's scope ``set`` takes memory or cpus, ``forget`` those, the IDE or a host access, and
    ``authorize`` a host access a project can recommend. Another name is reported, not derived."""
    assert parse(CONFIG, CONFIG.command(command), argv).outside == ("node_name",)
