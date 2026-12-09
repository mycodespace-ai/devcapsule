"""Unit tests of ``devcapsule/configuration/config_grammar.py``: the grammar of ``devcapsule project config``.

The tests read ``CONFIG`` with the functions of ``devcapsule.cli_grammar``
and run no command.
"""
from __future__ import annotations

import pytest

from devcapsule.cli_grammar import (
    CommandSyntax, Mismatch, command_lines, parse, project_rows, scope_options, scoped_commands,
)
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


@pytest.mark.parametrize(("command", "argv", "sentence"), [
    ("show", ["--choices", "--json"], "--choices prints text; --json belongs to the listing."),
    ("set", ["memory", "4g", "--because", "the index"],
     "--because describes a change to the project; give --recommended as well, or leave it out."),
    ("forget", ["memory", "--preview"],
     "--preview describes a change to the project; give --recommended as well, or leave it out."),
    ("ide", ["python-ide", "--recommended", "--unverified"],
     "--unverified applies to a checkout selection. Leave it out with --recommended."),
    ("add", ["node", "--required", "--offered"], "Give --required or --offered, not both."),
    ("remove", ["node", "--because", "unused", "--required"], "unrecognized arguments: --because"),
    ("use", ["frontend-ide", "vscode", "--preview"],
     "--preview describes a change to the project; give --recommended as well, or leave it out."),
    ("use", ["frontend-ide", "vscode", "--recommended", "--unverified"],
     "--unverified applies to a checkout selection. Leave it out with --recommended."),
    ("authorize", ["network", "host", "--recommended"],
     'A host access recommendation needs the reason the developer will read: '
     '\'config authorize network host --recommended --because "..."\'. '
     "Remove a recommendation with 'config forget NAME --recommended'."),
    ("authorize", ["network", "--recommended"], '--recommended takes NAME VALUE and --because "REASON".'),
    ("authorize", ["--all-recommended", "network"],
     "--all-recommended cannot be combined with an authorization NAME or VALUE."),
    ("authorize", ["network", "host", "the build needs it"],
     "A justification is recorded when the project owner authors the recommendation "
     "at 'devcapsule project init'; it does not apply to authorizing this checkout."),
    ("authorize", ["network", "host", "extra", "--because", "why"],
     "--because describes a change to the project; give --recommended as well, or leave it out."),
    ("authorize", [], "Provide NAME VALUE, or use --all-recommended for interactive bulk authorization."),
    ("authorize", ["network"], "Provide NAME VALUE, or use --all-recommended for interactive bulk authorization."),
    ("authorize", ["network", "host", "extra", "fourth"],
     "The arguments fit no form of 'devcapsule project config authorize'. Its forms:\n"
     "  devcapsule project config authorize NAME VALUE\n"
     "  devcapsule project config authorize ACCESS VALUE --recommended --because REASON [--preview]\n"
     "  devcapsule project config authorize --all-recommended"),
    ("deny", [], "The arguments fit no form of 'devcapsule project config deny'. Its forms:\n"
                 "  devcapsule project config deny NAME"),
    ("bind", ["home"], "The arguments fit no form of 'devcapsule project config bind'. Its forms:\n"
                       "  devcapsule project config bind NAME PROVIDER:VALUE"),
    ("check", ["extra"], "The arguments fit no form of 'devcapsule project config check'. Its forms:\n"
                         "  devcapsule project config check [--json] [--manifest MANIFEST] [--lock LOCK]"),
])
def test_a_line_that_no_use_draws_is_refused(command: str, argv: list[str], sentence: str) -> None:
    """Options that belong to another scope or purpose, options that exclude one another, and too few or
    too many words have no derivation and report their refusal sentence."""
    with pytest.raises(Mismatch) as refused:
        parse(CONFIG, CONFIG.command(command), argv)

    assert str(refused.value) == sentence


@pytest.mark.parametrize(("command", "argv"), [
    ("set", ["network", "host", "--recommended"]),
    ("forget", ["node", "--recommended"]),
    ("authorize", ["host-x11", "true", "--recommended", "--because", "screens"]),
])
def test_a_name_the_project_cannot_recommend_is_read_as_outside_its_position(command: str, argv: list[str]) -> None:
    """In the project's scope ``set`` takes memory or cpus, ``forget`` those, the IDE or a host access, and
    ``authorize`` a host access a project can recommend. Another name is reported, not derived."""
    assert parse(CONFIG, CONFIG.command(command), argv).outside == ("node_name",)


def test_every_command_has_a_summarized_use_under_its_purpose_in_order() -> None:
    """The four purposes stand in help order, every command has a summary row under its purpose, and every
    scoped command appears in the project rows."""
    assert [section.title for section in CONFIG.sections] == [
        "See", "Settings", "Software", "Host access, with security implications",
    ]
    for section in CONFIG.sections:
        summarized = list(dict.fromkeys(
            command.name for command in section.commands for track in command.tracks if track.summary
        ))
        assert summarized == [command.name for command in section.commands]
    listed_scoped = {
        name for flags, _summary in project_rows(CONFIG)
        for name in flags.split() if not name.startswith("--") and name != "|"
    }
    assert listed_scoped == set(scoped_commands(CONFIG))
