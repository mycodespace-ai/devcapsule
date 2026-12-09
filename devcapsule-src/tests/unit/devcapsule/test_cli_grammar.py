"""Unit tests of ``devcapsule/cli_grammar.py``: a command line's grammar as data, its parser and its texts.

Every test reads the grammar declared below: a tool with three commands.
``paint`` has a use for one checkout and a use that edits shared files,
selected by ``--team`` or ``--all``; its shared use takes a word, ``wall``
or ``door``, or a ``SURFACE``, a kind closed over ``floor`` and ``roof``.
``mix`` takes one or more colors. ``list`` takes an optional name.
"""
from __future__ import annotations

import pytest

from devcapsule.cli_grammar import (
    Alt, Arg, CommandSyntax, Flag, Grammar, Many1, Mismatch, Opt, Option, Refusal, Scoped, Section, Seq, Track,
    brief, command_lines, destinations, domain, is_kind, options_of, parse, project_rows, render_help,
    scope_options, scoped_commands, selectors, synopsis, tokens, usage,
)

QUIET = Flag("--quiet", "quiet", "Say less.")
COLOR = Option("--color", "WHEN", "color", "When to color.")
WHY = Option("--why", "REASON", "why", "The reason the team reads.")
SHARED = Scoped(Alt((Flag("--team", "team", "For the team."), Flag("--all", "everyone", "For everyone."))),
                Seq((Opt(WHY),)), ("The team's paint.", "Everyone's paint."))
PAINT = CommandSyntax("paint", (
    Track(Seq((Arg("target", ("NAME",), help="What to paint."), Opt(QUIET), Opt(COLOR))), "Paint one thing."),
    Track(Seq((Arg("target", ("wall", "door", "SURFACE"), "NAME"), SHARED))),
), refusals=(
    Refusal("Give --team or --all, not both.", given=frozenset({"--team", "--all"})),
    Refusal("'paint {words}' names too much; paint one thing.", words=2),
))
MIX = CommandSyntax("mix", (Track(Seq((Many1(Arg("colors", ("COLOR",))), Opt(QUIET))), "Mix colors."),))
LIST = CommandSyntax("list", (Track(Seq((Opt(Arg("pattern", ("NAME",))),)), "List the paints."),))
TOOL = Grammar("tool", (Section("Work", (PAINT, MIX)), Section("See", (LIST,))),
               kinds={"SURFACE": ("floor", "roof")}, project_title="Shared")


@pytest.mark.parametrize("argv", [
    ["fence", "--quiet", "--color", "always"],
    ["--quiet", "fence", "--color", "always"],
    ["--color", "always", "--quiet", "fence"],
    ["--color=always", "fence", "--quiet"],
])
def test_parse_binds_the_words_in_order_and_the_options_wherever_they_stand(argv: list[str]) -> None:
    """An option may stand before, between or after the words, and may carry its value after ``=``."""
    match = parse(TOOL, PAINT, argv)

    assert match.values == {"target": "fence", "quiet": True, "color": "always", "team": False,
                            "everyone": False, "why": None}
    assert not match.project and not match.outside


def test_parse_gives_every_absent_part_its_empty_value() -> None:
    """An absent flag is False, an absent option or word is None, and absent repeated words are an empty tuple."""
    assert parse(TOOL, LIST, []).values == {"pattern": None}
    assert destinations(MIX) == {"colors": (), "quiet": False}


def test_parse_marks_a_use_selected_by_a_scope_option_as_the_projects() -> None:
    """The option that selects the shared scope chooses the scoped track, and the match says so."""
    match = parse(TOOL, PAINT, ["wall", "--team", "--why", "the lease"])

    assert match.project and match.track is PAINT.tracks[1]
    assert match.values["team"] is True and match.values["why"] == "the lease"


def test_parse_takes_a_word_of_a_closed_kind() -> None:
    """A position that names a closed kind takes each word of the kind."""
    assert parse(TOOL, PAINT, ["roof", "--all"]).outside == ()


def test_parse_reads_a_word_outside_its_domain_and_names_the_position() -> None:
    """A word that only the domain of its position excludes is read, and ``outside`` names its destination."""
    match = parse(TOOL, PAINT, ["window", "--team"])

    assert match.outside == ("target",) and match.values["target"] == "window"
    assert domain(TOOL, match.track, "target") == ("wall", "door", "floor", "roof")


def test_domain_of_an_open_position_is_empty() -> None:
    """A position with an open kind takes any word, so it has no list of words."""
    assert domain(TOOL, PAINT.tracks[0], "target") == ()


def test_parse_gives_a_repeated_position_every_word() -> None:
    """One or more words go to the repeated position, in order."""
    assert parse(TOOL, MIX, ["red", "--quiet", "blue"]).values["colors"] == ("red", "blue")


def test_parse_takes_every_token_after_the_terminator_as_a_word() -> None:
    """After ``--`` a token that looks like an option is a word."""
    assert parse(TOOL, PAINT, ["--", "--quiet"]).values == {
        "target": "--quiet", "quiet": False, "color": None, "team": False, "everyone": False, "why": None}


@pytest.mark.parametrize(("command", "argv", "sentence"), [
    (PAINT, ["fence", "--bogus"], "unrecognized arguments: --bogus"),
    (PAINT, ["fence", "--color"], "argument --color: expected one argument"),
    (PAINT, ["fence", "--quiet=yes"], "argument --quiet: ignored explicit argument 'yes'"),
    (PAINT, ["wall", "--team", "--all"], "Give --team or --all, not both."),
    (PAINT, ["wall", "door"], "'paint wall door' names too much; paint one thing."),
    (PAINT, ["fence", "--why", "the lease"],
     "--why describes a change to the project; give --team or --all as well, or leave it out."),
    (MIX, [], "The arguments fit no form of 'tool mix'. Its forms:\n  tool mix COLOR... [--quiet]"),
])
def test_parse_refuses_a_line_without_a_derivation_with_its_sentence(
        command: CommandSyntax, argv: list[str], sentence: str) -> None:
    """An unknown option, a missing value, a declared refusal, a scoped option without its scope and a line
    that fits no form each raise ``Mismatch`` with the sentence for that cause."""
    with pytest.raises(Mismatch) as refused:
        parse(TOOL, command, argv)

    assert str(refused.value) == sentence


def test_parse_does_not_take_an_abbreviated_option() -> None:
    """Only the full name of an option is the option."""
    with pytest.raises(Mismatch, match="unrecognized arguments: --qui"):
        parse(TOOL, PAINT, ["fence", "--qui"])


@pytest.mark.parametrize("command", [PAINT, MIX, LIST])
def test_every_example_line_of_a_track_is_derived_by_that_track(command: CommandSyntax) -> None:
    """``command_lines`` and ``parse`` read one grammar: each example of a track parses to the same track,
    in the project's scope exactly when the track has a scoped part."""
    for track in command.tracks:
        for line in command_lines(command, track):
            words = [TOOL.kinds[word][0] if word in TOOL.kinds else word for word in line[1:]]
            match = parse(TOOL, command, words)
            assert match.track is track and not match.outside, line
            assert match.project == any(word in scope_options(TOOL) for word in line), line


def test_command_lines_expand_every_choice_and_repeat_a_repeated_position_twice() -> None:
    """One line per combination of forms, options and alternatives; ``COLOR...`` stands twice."""
    assert command_lines(MIX, MIX.tracks[0]) == (("mix", "COLOR", "COLOR"), ("mix", "COLOR", "COLOR", "--quiet"))
    assert len(command_lines(PAINT, PAINT.tracks[1])) == 3 * 2 * 2


def test_tokens_are_the_boxes_of_the_diagram() -> None:
    """A position is its forms, an option with a value is one token, an optional part is bracketed, and the
    alternatives of a scope are one token."""
    assert tokens(PAINT.tracks[0].expr) == ("NAME", "[--quiet]", "[--color WHEN]")
    assert tokens(PAINT.tracks[1].expr) == ("wall|door|SURFACE", "--team|--all", "[--why REASON]")
    assert tokens(MIX.tracks[0].expr) == ("COLOR...", "[--quiet]")


def test_synopsis_is_the_command_and_its_tokens_and_brief_drops_the_optional_options() -> None:
    """The synopsis is the whole use; the brief form keeps the positions, under their usage names."""
    assert synopsis(PAINT, PAINT.tracks[1]) == "paint wall|door|SURFACE --team|--all [--why REASON]"
    assert brief(PAINT, PAINT.tracks[0]) == "paint NAME"
    assert brief(MIX, MIX.tracks[0]) == "mix COLOR..."
    assert brief(LIST, LIST.tracks[0]) == "list [NAME]"


def test_usage_lists_every_option_once_and_each_position_under_its_usage_name() -> None:
    """The usage line has the options of all uses and one name per position; a position some use lacks,
    or may omit, is bracketed."""
    assert usage("tool paint", PAINT) == (
        "usage: tool paint [-h] [--quiet] [--color WHEN] [--team] [--all] [--why REASON] NAME")
    assert usage("tool list", LIST) == "usage: tool list [-h] [NAME]"
    assert usage("tool mix", MIX) == "usage: tool mix [-h] [--quiet] COLOR..."


def test_help_gives_the_usage_the_description_the_forms_and_the_documented_parts() -> None:
    """The help begins with the usage paragraph, lists each use as a form, and documents each position and
    option that has a help text, and each closed kind with its words."""
    text = render_help("tool paint", PAINT, "Paint things.", TOOL.kinds)

    assert text.split("\n\n")[:2] == [usage("tool paint", PAINT), "Paint things."]
    assert "forms:\n  paint NAME [--quiet] [--color WHEN]\n  paint wall|door|SURFACE --team|--all [--why REASON]\n" in text
    assert "arguments:\n  NAME     What to paint.\n  SURFACE  One of floor, roof.\n" in text
    assert "  --color WHEN  When to color.\n" in text and "  -h, --help" in text


def test_help_wraps_long_text_under_its_own_column() -> None:
    """A description and a help text longer than the page continue on the next line, the help text under
    its column."""
    wordy = CommandSyntax("wax", (Track(Seq((Opt(Flag("--thin", "thin", "coat " * 30)),))),))

    text = render_help("tool wax", wordy, "polish " * 30, {})

    assert max(len(line) for line in text.splitlines()) <= 79
    assert "\n  --thin      coat coat" in text and "\n              coat coat" in text


def test_the_scope_options_and_the_commands_that_take_them_are_read_from_the_scoped_parts() -> None:
    """Only ``paint`` has a scoped use, selected by ``--team`` or ``--all``."""
    assert scope_options(TOOL) == ("--team", "--all")
    assert scoped_commands(TOOL) == ("paint",)
    assert selectors(PAINT) == ("--team", "--all") and selectors(MIX) == ()


def test_project_rows_name_each_scope_with_its_commands_and_its_summary() -> None:
    """One row per scope option and summary: the commands that take the option, then the option."""
    assert project_rows(TOOL) == (("paint --team", "The team's paint."), ("paint --all", "Everyone's paint."))


def test_options_of_a_command_are_in_the_order_of_their_first_appearance() -> None:
    """Each option is listed once, by name."""
    assert list(options_of(PAINT)) == ["--quiet", "--color", "--team", "--all", "--why"]


@pytest.mark.parametrize(("form", "kind"), [("NAME", True), ("PROVIDER:VALUE", True), ("default", False), ("--x", False)])
def test_a_form_that_begins_in_upper_case_is_a_kind(form: str, kind: bool) -> None:
    """An upper-case form stands for a value; any other form is typed as shown."""
    assert is_kind(form) is kind
