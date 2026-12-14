"""Unit tests of ``devcapsule/cli_grammar.py``: a command line's grammar as data, its parser and its texts.

Every test reads the grammar declared below: a tool with four commands.
``paint`` has a use for one checkout and a use that edits shared files,
selected by ``--team`` or ``--all``; its shared use takes a word, ``wall``
or ``door``, or a ``SURFACE``, a kind closed over ``floor`` and ``roof``.
``mix`` takes one or more colors, or ``--all-colors``. ``list`` takes an
optional name, or ``--choices`` with an optional name. ``coat`` applies one
or more closed layers followed by an optional finish, or two scoped uses
under ``--team``. ``spray`` hands what follows ``--`` to the nozzle, and
once had an option ``--thick``.
"""
from __future__ import annotations

import pytest

from devcapsule.cli_grammar import (
    Alt, Ambiguous, Arg, CommandSyntax, Expr, Flag, Grammar, Many1, Mismatch, Opt, Option, Refusal, Rest, Scoped, Section, Seq,
    Track,
    brief, command_lines, destinations, domain, former_options, is_kind, options_of, parse, project_rows, render_help,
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
MIX = CommandSyntax("mix", (
    Track(Seq((Many1(Arg("colors", ("COLOR",))), Opt(QUIET), Opt(COLOR))), "Mix colors."),
    Track(Seq((Flag("--all-colors", "all_colors", "Mix every stock color."),))),
))
LIST = CommandSyntax("list", (
    Track(Seq((Opt(Arg("pattern", ("NAME",))),)), "List the paints."),
    Track(Seq((Flag("--choices", "choices", "List every choice."), Opt(Arg("pattern", ("NAME",))))), "List choices."),
))
COAT = CommandSyntax("coat", (
    Track(Seq((Many1(Arg("layers", ("primer", "top"), "LAYER")), Opt(Arg("finish", ("matte",)))))),
    Track(Seq((Arg("target", ("wall",)), Scoped(Flag("--team", "team"), rows=("The team's paint.",))))),
    Track(Seq((Arg("target", ("door",)), Opt(WHY), Scoped(Flag("--team", "team"), rows=("The team's paint.",))))),
))
NOZZLE = Rest("nozzle_options", "NOZZLE-OPTIONS")
SPRAY = CommandSyntax("spray", (
    Track(Seq((Arg("target", ("NAME",)), Opt(QUIET), NOZZLE)), "Spray with the nozzle's own options."),
), refusals=(
    Refusal("--thick is gone; thin the paint instead.", given=frozenset({"--thick"})),
    Refusal("Give the nozzle's options after '--'.", words=1),
))
TOOL = Grammar("tool", (Section("Work", (PAINT, MIX, COAT, SPRAY)), Section("See", (LIST,))),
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


@pytest.mark.parametrize(("argv", "target", "color"), [
    (["-1", "--color", "-1"], "-1", "-1"),
    (["-.5", "--color", "-.5"], "-.5", "-.5"),
    (["-", "--color", "-"], "-", "-"),
    (["", "--color", ""], "", ""),
    (["fence", "--color=--raw"], "fence", "--raw"),
])
def test_parse_accepts_negative_numbers_single_dash_empty_words_and_inline_dash_values(
        argv: list[str], target: str, color: str) -> None:
    """``-``, ``""``, negative numbers and ``--name=-value`` are words or option values, not option names."""
    match = parse(TOOL, PAINT, argv)

    assert match.values["target"] == target and match.values["color"] == color


def test_parse_gives_every_absent_part_its_empty_value() -> None:
    """An absent flag is False, an absent option or word is None, and absent repeated words are an empty tuple."""
    assert parse(TOOL, MIX, ["--all-colors"]).values == {
        "colors": (), "quiet": False, "color": None, "all_colors": True}


@pytest.mark.parametrize(("command", "expected"), [
    (MIX, {"colors": (), "quiet": False, "color": None, "all_colors": False}),
    (SPRAY, {"target": None, "quiet": False, "nozzle_options": ()}),
])
def test_destinations_give_every_part_its_absent_value(
        command: CommandSyntax, expected: dict[str, object]) -> None:
    """``destinations`` maps a flag to False, an option or single word to None, and repeated or rest tokens to ``()``."""
    assert destinations(command) == expected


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


def test_domain_of_a_closed_position_lists_its_words_in_order() -> None:
    """A closed position expands each literal form and each closed kind in declaration order."""
    assert domain(TOOL, PAINT.tracks[1], "target") == ("wall", "door", "floor", "roof")


def test_domain_of_an_open_position_is_empty() -> None:
    """A position with an open kind takes any word, so it has no list of words."""
    assert domain(TOOL, PAINT.tracks[0], "target") == ()


def test_domain_raises_key_error_for_an_unknown_position() -> None:
    """Asking for the domain of a destination the track lacks raises ``KeyError``."""
    with pytest.raises(KeyError):
        domain(TOOL, PAINT.tracks[0], "missing")


def test_grammar_command_raises_key_error_for_an_unknown_command() -> None:
    """Looking up a command name the grammar does not declare raises ``KeyError``."""
    with pytest.raises(KeyError):
        TOOL.command("sand")


def test_parse_gives_a_repeated_position_every_word() -> None:
    """One or more words go to the repeated position, in order."""
    assert parse(TOOL, MIX, ["red", "--quiet", "blue"]).values["colors"] == ("red", "blue")


def test_parse_backtracks_a_repeated_closed_position_so_a_following_word_can_match() -> None:
    """When a trailing word is outside ``Many1``'s closed domain and fits the optional position after it,
    ``Many1`` yields the shorter span and the optional position takes the trailing word."""
    match = parse(TOOL, COAT, ["primer", "top", "matte"])

    assert match.values["layers"] == ("primer", "top") and match.values["finish"] == "matte"
    assert not match.outside


def test_parse_takes_every_token_after_the_terminator_as_a_word() -> None:
    """After ``--`` a token that looks like an option is a word."""
    assert parse(TOOL, PAINT, ["--", "--quiet"]).values == {
        "target": "--quiet", "quiet": False, "color": None, "team": False, "everyone": False, "why": None}


@pytest.mark.parametrize(("command", "argv", "sentence"), [
    (PAINT, ["fence", "--bogus"], "unrecognized arguments: --bogus"),
    (PAINT, ["fence", "-1foo"], "unrecognized arguments: -1foo"),
    (PAINT, ["fence", "--color"], "argument --color: expected one argument"),
    (PAINT, ["fence", "--color", "--quiet"], "argument --color: expected one argument"),
    (PAINT, ["fence", "--quiet=yes"], "argument --quiet: ignored explicit argument 'yes'"),
    (PAINT, ["fence", "--quiet", "--quiet"], "argument --quiet: given more than once"),
    (PAINT, ["fence", "--color", "always", "--color", "never"], "argument --color: given more than once"),
    (PAINT, ["fence", "--color=always", "--color=never"], "argument --color: given more than once"),
    (PAINT, ["wall", "--team", "--all"], "Give --team or --all, not both."),
    (PAINT, ["wall", "door"], "'paint wall door' names too much; paint one thing."),
    (PAINT, ["fence", "--why", "the lease"],
     "--why describes a change to the project; give --team or --all as well, or leave it out."),
    (MIX, [], "The arguments fit no form of 'tool mix'. Its forms:\n"
              "  tool mix COLOR... [--quiet] [--color WHEN]\n  tool mix --all-colors"),
])
def test_parse_refuses_a_line_without_a_derivation_with_its_sentence(
        command: CommandSyntax, argv: list[str], sentence: str) -> None:
    """An unknown or repeated option, a missing value, a declared refusal, a scoped option without its scope
    and a line that fits no form each raise ``Mismatch`` with the sentence for that cause."""
    with pytest.raises(Mismatch) as refused:
        parse(TOOL, command, argv)

    assert str(refused.value) == sentence


def test_parse_does_not_take_an_abbreviated_option() -> None:
    """Only the full name of an option is the option."""
    with pytest.raises(Mismatch, match="unrecognized arguments: --qui"):
        parse(TOOL, PAINT, ["fence", "--qui"])


@pytest.mark.parametrize("command", [PAINT, MIX, LIST, COAT, SPRAY])
def test_every_example_line_of_a_track_is_derived_by_that_track(command: CommandSyntax) -> None:
    """``command_lines`` and ``parse`` read one grammar: each example of a track parses to the same track,
    in the project's scope exactly when the track has a scoped part."""
    for track in command.tracks:
        for line in command_lines(command, track):
            words = [TOOL.kinds[word][0] if word in TOOL.kinds else word for word in line[1:]]
            match = parse(TOOL, command, words)
            assert match.track is track and not match.outside, line
            assert match.project == any(word in scope_options(TOOL) for word in line), line


@pytest.mark.parametrize(("command", "track", "expected_count"), [
    (MIX, MIX.tracks[1], 1),
    (MIX, MIX.tracks[0], 4),
    (PAINT, PAINT.tracks[1], 3 * 2 * 2),
])
def test_command_lines_expand_every_choice_and_repeat_a_repeated_position_twice(
        command: CommandSyntax, track: Track, expected_count: int) -> None:
    """One line per combination of forms, options and alternatives; a repeated position stands twice."""
    lines = command_lines(command, track)

    assert len(lines) == expected_count
    if command is MIX and track is MIX.tracks[0]:
        assert lines[0] == ("mix", "COLOR", "COLOR")


@pytest.mark.parametrize(("expr", "expected"), [
    (PAINT.tracks[0].expr, ("NAME", "[--quiet]", "[--color WHEN]")),
    (PAINT.tracks[1].expr, ("wall|door|SURFACE", "--team|--all", "[--why REASON]")),
    (MIX.tracks[0].expr, ("COLOR...", "[--quiet]", "[--color WHEN]")),
    (NOZZLE, ("-- NOZZLE-OPTIONS",)),
])
def test_tokens_are_the_boxes_of_the_diagram(expr: Expr, expected: tuple[str, ...]) -> None:
    """A position is its forms, an option with a value is one token, an optional part is bracketed, a rest
    begins with ``--``, and the alternatives of a scope are one token."""
    assert tokens(expr) == expected


@pytest.mark.parametrize(("command", "track", "expected"), [
    (PAINT, PAINT.tracks[1], "paint wall|door|SURFACE --team|--all [--why REASON]"),
    (SPRAY, SPRAY.tracks[0], "spray NAME [--quiet] -- NOZZLE-OPTIONS"),
])
def test_synopsis_joins_the_command_and_its_tokens(
        command: CommandSyntax, track: Track, expected: str) -> None:
    """The synopsis is the command's name followed by every token of the track."""
    assert synopsis(command, track) == expected


@pytest.mark.parametrize(("command", "track", "expected"), [
    (PAINT, PAINT.tracks[0], "paint NAME"),
    (MIX, MIX.tracks[0], "mix COLOR..."),
    (LIST, LIST.tracks[0], "list [NAME]"),
    (LIST, LIST.tracks[1], "list --choices [NAME]"),
    (SPRAY, SPRAY.tracks[0], "spray NAME -- NOZZLE-OPTIONS"),
])
def test_brief_keeps_the_positions_and_required_flags_and_drops_optional_options(
        command: CommandSyntax, track: Track, expected: str) -> None:
    """The brief row keeps required flags, positions and required rests under their usage names and omits
    optional options."""
    assert brief(command, track) == expected


@pytest.mark.parametrize(("prog", "command", "expected"), [
    ("tool paint", PAINT, "usage: tool paint [-h] [--quiet] [--color WHEN] [--team] [--all] [--why REASON] NAME"),
    ("tool list", LIST, "usage: tool list [-h] [--choices] [NAME]"),
    ("tool mix", MIX, "usage: tool mix [-h] [--quiet] [--color WHEN] [--all-colors] [COLOR...]"),
    ("tool spray", SPRAY, "usage: tool spray [-h] [--quiet] NAME -- NOZZLE-OPTIONS"),
])
def test_usage_lists_every_option_once_and_each_position_under_its_usage_name(
        prog: str, command: CommandSyntax, expected: str) -> None:
    """The usage line has the options of all uses, one name per position, and any required rest after ``--``;
    a position some use lacks, or may omit, is bracketed."""
    assert usage(prog, command) == expected


def test_help_gives_the_usage_the_description_the_forms_and_the_documented_parts() -> None:
    """The help begins with the usage paragraph, lists each use as a form, and documents each position and
    option that has a help text, and each closed kind with its words."""
    text = render_help("tool paint", PAINT, "Paint things.", TOOL.kinds)

    assert text.startswith("usage: tool paint [-h] [--quiet] [--color WHEN] [--team] [--all] [--why REASON] NAME\n\nPaint things.\n\n")
    assert "forms:\n  paint NAME [--quiet] [--color WHEN]\n  paint wall|door|SURFACE --team|--all [--why REASON]\n" in text
    assert "arguments:\n  NAME     What to paint.\n  SURFACE  One of floor, roof.\n" in text
    assert "  --color WHEN  When to color.\n" in text and "  -h, --help" in text


def test_help_omits_the_description_paragraph_when_description_is_empty() -> None:
    """Without a description, ``forms:`` immediately follows the blank line after ``usage:``."""
    text = render_help("tool list", LIST, "", {})

    assert text.startswith("usage: tool list [-h] [--choices] [NAME]\n\nforms:\n")


def test_help_wraps_long_text_under_its_own_column() -> None:
    """A description and a help text longer than the page continue on the next line, the help text under
    its column."""
    wordy = CommandSyntax("wax", (Track(Seq((Opt(Flag("--thin", "thin", "coat " * 30)),))),))

    text = render_help("tool wax", wordy, "polish " * 30, {})

    assert max(len(line) for line in text.splitlines()) <= 79
    assert "\n  --thin      coat coat" in text and "\n              coat coat" in text


def test_scope_options_list_every_selector_across_the_grammar_in_order() -> None:
    """``scope_options`` returns each scope flag of the grammar once, in order of first appearance."""
    assert scope_options(TOOL) == ("--team", "--all")


def test_scoped_commands_list_each_command_with_a_scoped_use_in_order() -> None:
    """``scoped_commands`` returns the commands that have a ``Scoped`` track, in section order."""
    assert scoped_commands(TOOL) == ("paint", "coat")


@pytest.mark.parametrize(("command", "expected"), [(PAINT, ("--team", "--all")), (MIX, ())])
def test_selectors_list_a_commands_own_scope_flags(command: CommandSyntax, expected: tuple[str, ...]) -> None:
    """``selectors`` returns the scope flags of one command, or ``()`` when it has none."""
    assert selectors(command) == expected


def test_project_rows_group_commands_sharing_a_scope_and_summary_without_duplicates() -> None:
    """Commands sharing a scope flag and summary share one row, and a command with two tracks under that
    pair appears once."""
    assert project_rows(TOOL) == (("paint | coat --team", "The team's paint."), ("paint --all", "Everyone's paint."))


def test_options_of_a_command_are_in_the_order_of_their_first_appearance() -> None:
    """Each option is listed once, by name."""
    assert list(options_of(PAINT)) == ["--quiet", "--color", "--team", "--all", "--why"]


@pytest.mark.parametrize(("form", "kind"), [("NAME", True), ("PROVIDER:VALUE", True), ("default", False), ("--x", False)])
def test_a_form_that_begins_in_upper_case_is_a_kind(form: str, kind: bool) -> None:
    """An upper-case form stands for a value; any other form is typed as shown."""
    assert is_kind(form) is kind


def test_parse_hands_the_tokens_after_the_terminator_to_a_rest_as_they_are() -> None:
    """On a command with a ``Rest``, what follows the first ``--`` is not read: an option of the command, an
    unknown option and a second ``--`` all arrive in order, and the command's own option stays absent."""
    match = parse(TOOL, SPRAY, ["wall", "--", "--quiet", "-x", "1", "--", "--help"])

    assert match.values == {"target": "wall", "quiet": False, "nozzle_options": ("--quiet", "-x", "1", "--", "--help")}


@pytest.mark.parametrize("argv", [["wall"], ["wall", "--"], ["wall", "--quiet"]])
def test_parse_refuses_a_rest_without_a_token(argv: list[str]) -> None:
    """A ``Rest`` is ``--`` and one or more tokens: without ``--``, or with nothing after it, the line has no
    derivation and the command's refusal speaks."""
    with pytest.raises(Mismatch) as refused:
        parse(TOOL, SPRAY, argv)

    assert str(refused.value) == "Give the nozzle's options after '--'."


@pytest.mark.parametrize("argv", [["wall", "--thick", "--", "-x"], ["--thick=3", "wall", "--", "-x"], ["--thick"]])
def test_parse_gives_the_sentence_of_an_option_the_command_had_earlier(argv: list[str]) -> None:
    """An option that only a refusal names is read as a flag, with or without a value, and the line is refused
    with that refusal's sentence instead of as an unrecognized argument."""
    with pytest.raises(Mismatch) as refused:
        parse(TOOL, SPRAY, argv)

    assert str(refused.value) == "--thick is gone; thin the paint instead."


@pytest.mark.parametrize("tracks", [
    (Track(Seq(())), Track(Seq((NOZZLE,)))),
    (Track(Seq((Opt(NOZZLE),))),),
])
def test_usage_brackets_a_rest_that_is_optional(tracks: tuple[Track, ...]) -> None:
    """When a rest may be omitted, whether by another use or by ``Opt``, the usage line brackets it."""
    command = CommandSyntax("run", tracks)

    assert usage("tool run", command) == "usage: tool run [-h] [-- NOZZLE-OPTIONS]"


@pytest.mark.parametrize(("argv", "nozzle_options"), [
    (["wall"], ()),
    (["wall", "--", "-x", "--quiet"], ("-x", "--quiet")),
])
def test_parse_accepts_an_optional_rest_when_omitted_or_given(
        argv: list[str], nozzle_options: tuple[str, ...]) -> None:
    """A command with ``Opt(Rest(...))`` derives a line with no ``--`` as empty and a line with ``--`` and
    tokens with those tokens verbatim."""
    command = CommandSyntax("run", (Track(Seq((Arg("target", ("NAME",)), Opt(NOZZLE)))),))

    assert parse(TOOL, command, argv).values == {"target": "wall", "nozzle_options": nozzle_options}


def test_parse_refuses_an_empty_terminator_when_the_rest_is_optional() -> None:
    """A standalone ``--`` with no token after it is refused even when ``Rest`` stands inside ``Opt``."""
    command = CommandSyntax("run", (Track(Seq((Arg("target", ("NAME",)), Opt(NOZZLE)))),))

    with pytest.raises(Mismatch):
        parse(TOOL, command, ["wall", "--"])


def test_brief_of_a_scoped_use_keeps_the_selector_and_drops_its_optional_companions() -> None:
    """The row of a use in the project's scope shows the choice of scope options and not ``--why``, which is
    optional after them."""
    assert brief(PAINT, PAINT.tracks[1]) == "paint NAME --team|--all"


@pytest.mark.parametrize(("command", "expected"), [(SPRAY, ("--thick",)), (PAINT, ())])
def test_former_options_are_those_a_refusal_names_and_no_use_takes(
        command: CommandSyntax, expected: tuple[str, ...]) -> None:
    """``--thick`` is named by a refusal of ``spray`` only; the options that the refusals of ``paint`` name
    are options of its uses, so it has no former option."""
    assert former_options(command) == expected


def test_repeated_scalar_and_compound_options_keep_occurrences_in_order() -> None:
    """The option declaration owns its arity, leaving following words for the repeated position."""
    cmd = CommandSyntax("paint", (Track(Seq((
        Opt(Option("--color", "NAME", "colors", repeatable=True)),
        Opt(Option("--set", "KEY", "settings", additional=("VALUE",), repeatable=True)),
        Many1(Arg("surfaces", ("SURFACE",))),
    ))),))
    result = parse(Grammar("tool", (Section("Work", (cmd,)),)), cmd,
                   ["--color", "red", "--set", "a", "1", "--color=blue", "--set", "b", "2", "floor", "roof"])
    assert result.values == {"colors": ("red", "blue"), "settings": (("a", "1"), ("b", "2")), "surfaces": ("floor", "roof")}


def test_incomplete_compound_option_does_not_consume_the_next_flag() -> None:
    """A missing value names the option and both expected fields."""
    cmd = CommandSyntax("paint", (Track(Seq((Option("--set", "KEY", "setting", additional=("VALUE",)), Opt(QUIET)))),))
    with pytest.raises(Mismatch, match="--set: expected KEY VALUE"):
        parse(Grammar("tool", (Section("Work", (cmd,)),)), cmd, ["--set", "color", "--quiet"])


def test_repeated_option_in_the_synopsis_marks_the_whole_group() -> None:
    """The ellipsis repeats an occurrence, not an arbitrary number of trailing values."""
    expr = Opt(Option("--grant", "NAME", "grants", additional=("VALUE",), qualifier=("--justify", "WHY"), repeatable=True))
    assert tokens(expr) == ("[--grant NAME VALUE [--justify WHY]]...",)


@pytest.mark.parametrize("reverse", [False, True])
def test_parser_never_chooses_between_complete_alternatives(reverse: bool) -> None:
    """An open position and a literal have two strict readings in either order."""
    branches = (Arg("family", ("env",)), Arg("name", ("NAME",)))
    cmd = CommandSyntax("add", (Track(Alt(branches[::-1] if reverse else branches)),))
    with pytest.raises(Ambiguous) as failure:
        parse(Grammar("tool", (Section("Work", (cmd,)),)), cmd, ["env"])
    assert "tool add env" in str(failure.value)
    assert "'family': 'env'" in str(failure.value) and "'name': 'env'" in str(failure.value)


@pytest.mark.parametrize("other", [
    Flag("--grant", "allow"), Option("--grant", "NAME", "simple"), Flag("--justify", "standalone"),
])
def test_splitting_an_option_requires_one_syntax(other: Flag | Option) -> None:
    """No other track can reinterpret an option's arity or turn a qualifier into an independent flag."""
    grant = Option("--grant", "NAME", "grant", additional=("VALUE",), qualifier=("--justify", "WHY"))
    with pytest.raises(Mismatch, match="--grant|--justify"):
        options_of(CommandSyntax("add", (Track(grant), Track(other))))


def test_usage_longer_than_two_help_widths_continues_on_indented_lines() -> None:
    """A long usage keeps every part whole and in order, on lines no wider than the 79 columns of the help."""
    options = tuple(Opt(Option(f"--option-{index:02}", "VALUE", f"dest_{index}")) for index in range(12))
    wide = CommandSyntax("wide", (Track(Seq((*options, Arg("name", ("NAME",))))),))

    lines = usage("tool wide", wide).splitlines()

    assert lines[0].startswith("usage: tool wide [-h] ") and len(lines) > 1
    assert all(line.startswith("    [--option-") and len(line) <= 79 for line in lines[1:])
    assert " ".join(line.strip() for line in lines).split()[4:] == [
        *(word for index in range(12) for word in (f"[--option-{index:02}", "VALUE]")), "NAME"]


def test_help_of_one_use_with_a_wrapped_usage_leaves_out_the_forms() -> None:
    """The wrapped usage of a command with one use already is its form; the description is followed by the
    argument table after one blank line."""
    options = tuple(Opt(Option(f"--option-{index:02}", "VALUE", f"dest_{index}")) for index in range(12))
    wide = CommandSyntax("wide", (Track(Seq((*options, Arg("name", ("NAME",), help="What to widen.")))),))

    text = render_help("tool wide", wide, "Widen things.", {})

    assert "forms:" not in text
    assert "NAME\n\nWiden things.\n\narguments:\n  NAME  What to widen.\n" in text
