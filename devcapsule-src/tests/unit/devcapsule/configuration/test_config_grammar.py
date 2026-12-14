"""Unit tests of ``devcapsule/configuration/config_grammar.py``: the grammar of ``devcapsule project config``.

The tests read ``CONFIG`` and ``ADVANCED`` with the functions of
``devcapsule.cli_grammar`` and run no command.
"""
from __future__ import annotations

from typing import Iterator

import pytest

from devcapsule.cli_grammar import (
    CommandSyntax, Mismatch, command_lines, parse, project_rows, render_help, scope_options, scoped_commands,
    synopsis,
)
from devcapsule.commands.framework import Command, GrammarCommand, Group, grammar_help_sections
from devcapsule.commands.project import ConfigGroup
from devcapsule.configuration.config_grammar import ADVANCED, CONFIG

COMMANDS = [command for section in CONFIG.sections for command in section.commands]


@pytest.mark.parametrize("command", COMMANDS, ids=lambda command: command.name)
def test_every_drawn_line_of_a_command_is_derived_by_the_use_that_draws_it(command: CommandSyntax) -> None:
    """Each example line of each use parses uniquely to that use, and is in the project's
    scope exactly when it carries a scope option."""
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
    ("set", ["memory", "4g", "--because="],
     "--because describes a change to the project; give --recommended as well, or leave it out."),
    ("forget", ["memory", "--preview", "--preview", "--recommended"], "argument --preview: given more than once"),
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


ADVANCED_COMMANDS = [command for section in ADVANCED.sections for command in section.commands]


@pytest.mark.parametrize("command", ADVANCED_COMMANDS, ids=lambda command: command.name)
def test_every_line_of_an_advanced_command_is_derived_by_the_use_that_gives_it(command: CommandSyntax) -> None:
    """Each example line of each use of an advanced command, an earlier spelling or the recovery command parses
    uniquely to that use. Only ``env add`` is in the project's scope, by its scope option."""
    for track in command.tracks:
        for line in command_lines(command, track):
            match = parse(ADVANCED, command, line[1:])
            assert match.track is track and not match.outside, line
            assert match.project == (command.name == "env add"), line


def test_the_two_grammars_share_a_root_and_no_command_name() -> None:
    """``ADVANCED`` continues ``CONFIG``: the same root, and a command is written in one of them only."""
    ordinary = {command.name for command in COMMANDS}
    advanced = [command.name for command in ADVANCED_COMMANDS]

    assert ADVANCED.root == CONFIG.root
    assert len(set(advanced)) == len(advanced) and not ordinary & set(advanced)


@pytest.mark.parametrize(("command", "argv", "sentence"), [
    ("env set", ["TOKEN", "secret", "--from-host"], "Give VALUE or --from-host, not both."),
    ("env add", ["TOKEN"],
     "Give --required or --offered: 'env add' declares what the project asks of every developer. "
     "Your own value is 'devcapsule project config env set NAME VALUE'."),
    ("env add", ["TOKEN", "--required", "--offered"], "Give --required or --offered, not both."),
    ("env remove", ["TOKEN", "--because", "unused"], "unrecognized arguments: --because"),
    ("docker-args set", [], "Give the Docker options after '--'; 'docker-args clear' removes the saved ones."),
    ("docker-args set", ["--"], "Give the Docker options after '--'; 'docker-args clear' removes the saved ones."),
    ("docker-args set", ["--publish", "8080:80"], "unrecognized arguments: --publish"),
    ("approve", ["vendor-ide", "--all"], "--all cannot be combined with NAME."),
    ("drop", ["node", "--because", "unused"], "unrecognized arguments: --because"),
    ("capabilities", ["--local", "python-ide"],
     "devcapsule project config capabilities --local is retired; "
     "use 'devcapsule project config ide IDE or config add CAPABILITY'."),
    ("capabilities", ["--recover", "--sdk-major", "python=3"],
     "devcapsule project config capabilities --sdk-major is retired; "
     "use 'devcapsule project config require 'NAME>=VERSION''."),
    ("capabilities", [],
     "Use 'devcapsule project config capabilities --recover' for recovery; use 'config show' to inspect."),
])
def test_an_advanced_line_without_a_derivation_is_refused_with_its_sentence(
        command: str, argv: list[str], sentence: str) -> None:
    """A line that no use of an advanced command derives raises ``Mismatch`` with the sentence that says what
    to give instead: both a value and its source, no scope, an option of another program before ``--``, an
    option the command does not take, and an option that was retired."""
    with pytest.raises(Mismatch) as refused:
        parse(ADVANCED, ADVANCED.command(command), argv)

    assert str(refused.value) == sentence


def test_docker_args_set_takes_the_docker_options_as_they_are() -> None:
    """``docker-args set`` reads nothing after ``--``: Docker's options, ``--help`` among them, arrive in order."""
    match = parse(ADVANCED, ADVANCED.command("docker-args set"), ["--", "--publish", "8080:80", "--help"])

    assert match.values == {"docker_options": ("--publish", "8080:80", "--help")}


@pytest.mark.parametrize(("argv", "family", "names"), [
    (["env", "TOKEN", "REGION", "--because", "the deploy"], "env", ("TOKEN", "REGION")),
    (["node", "python>=3.14"], None, ("node", "python>=3.14")),
    (["env"], None, ("env",)),
])
def test_require_reads_environment_variables_after_the_word_env_and_capabilities_otherwise(
        argv: list[str], family: str | None, names: tuple[str, ...]) -> None:
    """The earlier spelling ``require`` takes variable names after ``env``; without a name after it, ``env``
    is read as a capability, and the command says that a variable name is missing when it runs."""
    match = parse(ADVANCED, ADVANCED.command("require"), argv)

    assert (match.values["family"], match.values["names"]) == (family, names)


@pytest.mark.parametrize(("verb", "expected"), [
    ("require", "require env NAME... [--because REASON] [--preview]"),
    ("offer", "offer env NAME... [--because REASON] [--preview]"),
    ("drop", "drop env NAME... [--preview]"),
])
def test_owner_environment_tracks_omit_the_matrix_verification_flag(verb: str, expected: str) -> None:
    """Environment variable declarations do not regenerate locks, so the ``env`` form of ``require``, ``offer``
    and ``drop`` omits ``--unverified``."""
    command = ADVANCED.command(verb)

    assert synopsis(command, command.tracks[0]) == expected


def _leaves(group: type[Group], path: tuple[str, ...] = ()) -> Iterator[tuple[tuple[str, ...], type[Command]]]:
    """Every command under ``group`` with the words that reach it."""
    for name, entry in group.subcommands().items():
        if issubclass(entry, Group):
            yield from _leaves(entry, (*path, name))
        else:
            yield (*path, name), entry


def test_the_two_grammars_write_every_config_command_that_takes_a_command_line() -> None:
    """Each command that ``project config`` reaches is a grammar command whose words name its command in
    ``CONFIG`` or ``ADVANCED``, and the grammars hold no command that the group does not reach. The only
    commands outside them are the retired ones, hidden, which answer any command line with their replacement."""
    written = {command.name: grammar for grammar in (CONFIG, ADVANCED)
               for section in grammar.sections for command in section.commands}
    reached: set[str] = set()

    for path, leaf in _leaves(ConfigGroup):
        if not issubclass(leaf, GrammarCommand):
            assert leaf.__name__ == "RetiredCommand" and leaf.hidden, path
            continue
        name = " ".join(path)
        assert (leaf.syntax or leaf.name) == name, path
        assert leaf.grammar is written[name], path
        reached.add(name)

    assert reached == set(written)


def test_the_group_prints_its_help_from_the_two_grammars() -> None:
    """``config --help`` lists the sections of ``CONFIG``, and ``--advanced`` adds the sections of ``ADVANCED``."""
    assert ConfigGroup.help_sections() == grammar_help_sections(CONFIG)
    assert ConfigGroup.advanced_sections() == grammar_help_sections(ADVANCED)


def test_the_help_of_env_add_says_who_supplies_the_value_under_each_scope() -> None:
    """The help page distinguishes a variable each developer must supply from one a developer may supply."""
    page = render_help("devcapsule project config env add", ADVANCED.command("env add"), "", ADVANCED.kinds)

    assert "each developer must supply" in page and "each developer may supply" in page


@pytest.mark.parametrize("verb", ["require", "offer", "drop"])
@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize(("words", "family", "names"), [
    (["env", "FOO"], "env", ("FOO",)),
    (["env"], None, ("env",)),
    (["java", "env"], None, ("java", "env")),
])
def test_owner_readings_are_independent_of_track_order(
        verb: str, reverse: bool, words: list[str], family: str | None, names: tuple[str, ...]) -> None:
    """Only a leading env followed by a name introduces the environment form."""
    original = ADVANCED.command(verb)
    command = CommandSyntax(verb, original.tracks[::-1]) if reverse else original
    result = parse(ADVANCED, command, words)
    assert (result.values["family"], result.values["names"]) == (family, names)
    assert not result.outside


@pytest.mark.parametrize("verb", ["require", "offer", "drop"])
def test_environment_names_cannot_take_unverified(verb: str) -> None:
    """A capability flag never turns an environment declaration into a capability list."""
    with pytest.raises(Mismatch, match="--unverified applies to capabilities"):
        parse(ADVANCED, ADVANCED.command(verb), ["env", "FOO", "--unverified"])
