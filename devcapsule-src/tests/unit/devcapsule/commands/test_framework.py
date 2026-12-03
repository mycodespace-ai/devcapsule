"""Unit tests of ``devcapsule/commands/framework.py``: a group's help, and the ``--platform`` value.

The help tests declare their own group, whose commands do nothing, and read
what the group prints. The suite's host is amd64 Linux, which runs
linux-amd64 only.
"""
from __future__ import annotations

import argparse
from typing import Mapping

import pytest

from devcapsule.commands.framework import (
    ADVANCED_HELP_NOTICE, Command, Group, HelpSection, UsageError, asks_advanced, capsule_platform_argument,
    render_help_sections,
)
from devcapsule.platforms import Platform


class Show(Command):
    name = "show"
    help = "Show it."

    @classmethod
    def run(cls, arguments: argparse.Namespace, context: object | None) -> int:
        return 0


class Tune(Command):
    name = "tune"
    help = "Tune it."

    @classmethod
    def run(cls, arguments: argparse.Namespace, context: object | None) -> int:
        return 0


class Extra(Command):
    name = "extra"
    help = "A command no section names."

    @classmethod
    def run(cls, arguments: argparse.Namespace, context: object | None) -> int:
        return 0


class Retired(Command):
    name = "retired"
    hidden = True
    help = "A hidden command."


class Sectioned(Group):
    """A group whose help is grouped: ``show`` is ordinary, ``tune`` is advanced, ``extra`` is in no section."""

    name = "things"
    help = "Things."

    @classmethod
    def subcommands(cls) -> Mapping[str, type[Command] | type[Group]]:
        return {"show": Show, "tune": Tune, "extra": Extra, "retired": Retired}

    @classmethod
    def help_sections(cls) -> tuple[HelpSection, ...]:
        return (HelpSection("See", (("show", "Show it."), ("show --more [NAME]", "Show more.")),),)

    @classmethod
    def advanced_sections(cls) -> tuple[HelpSection, ...]:
        return (HelpSection("Advanced", (("tune KNOB", "Tune it."),)),)


class Plain(Group):
    """A group that declares no section."""

    name = "plain"

    @classmethod
    def subcommands(cls) -> Mapping[str, type[Command] | type[Group]]:
        return {"show": Show, "retired": Retired}


def printed_help(group: type[Group], argv: list[str], capsys: pytest.CaptureFixture[str]) -> str:
    """What ``group`` prints for ``argv``, which asks for help: the group exits 0 after printing."""
    with pytest.raises(SystemExit) as stopped:
        group.invoke("tool things", argv)
    assert stopped.value.code == 0
    return capsys.readouterr().out


def test_grouped_help_prints_its_sections_and_says_that_advanced_help_exists(capsys: pytest.CaptureFixture[str]) -> None:
    """A group with sections prints them in place of the alphabetical listing, leaves the advanced section
    out, and ends with the line that says more is available."""
    text = printed_help(Sectioned, ["--help"], capsys)
    assert "\nSee:\n  show                Show it.\n  show --more [NAME]  Show more.\n" in text
    assert "tune KNOB" not in text and "\nCommands:" not in text
    assert text.endswith(f"\n{ADVANCED_HELP_NOTICE}\n")


@pytest.mark.parametrize("argv", [["--help", "--advanced"], ["--advanced", "--help"]])
def test_advanced_help_adds_the_advanced_sections_in_either_order_of_the_flags(
        argv: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    """``--help --advanced`` and the reverse order both print the advanced section after the ordinary ones,
    and no longer say that more is available."""
    text = printed_help(Sectioned, argv, capsys)
    assert text.index("\nSee:\n") < text.index("\nAdvanced:\n  tune KNOB  Tune it.\n")
    assert ADVANCED_HELP_NOTICE not in text


def test_advanced_alone_on_a_group_prints_the_advanced_help(capsys: pytest.CaptureFixture[str]) -> None:
    """A group invoked with ``--advanced`` and no command prints its help with the advanced section, and
    returns 0 as a group without a command does."""
    assert Sectioned.invoke("tool things", ["--advanced"]) == 0
    assert "\nAdvanced:\n  tune KNOB  Tune it.\n" in capsys.readouterr().out


def test_a_visible_command_that_no_section_names_is_still_listed(capsys: pytest.CaptureFixture[str]) -> None:
    """A command absent from every section, ordinary and advanced, is listed after them, so it cannot drop
    out of the help; a command a section names is not repeated, and a hidden command stays hidden."""
    text = printed_help(Sectioned, ["--help"], capsys)
    assert "\nOther commands:\n  extra  A command no section names.\n" in text
    assert "retired" not in text


def test_a_group_without_sections_keeps_the_alphabetical_listing(capsys: pytest.CaptureFixture[str]) -> None:
    """A group that declares no section lists its visible commands under ``Commands:`` and mentions no
    advanced help."""
    text = printed_help(Plain, ["--help"], capsys)
    assert text.endswith("\nCommands:\n  show  Show it.\n")
    assert "--advanced" not in text


def test_a_leaf_command_takes_advanced_beside_help(capsys: pytest.CaptureFixture[str]) -> None:
    """A leaf hides nothing, so ``--advanced --help`` on a leaf prints its ordinary help and exits 0."""
    with pytest.raises(SystemExit) as stopped:
        Show.invoke("tool things show", ["--advanced", "--help"])
    assert stopped.value.code == 0
    assert capsys.readouterr().out.startswith("usage: tool things show [-h]")


@pytest.mark.parametrize("argv,asked", [
    (["--advanced", "show"], True), (["--help", "--advanced"], True),
    (["show", "--advanced"], False), (["--help"], False), ([], False),
])
def test_advanced_counts_only_among_the_tokens_ahead_of_the_first_subcommand(argv: list[str], asked: bool) -> None:
    """The group's own tokens are those ahead of the first subcommand name: ``--advanced`` among them asks
    for the group's advanced help, and ``--advanced`` after a subcommand name belongs to the subcommand."""
    assert asks_advanced(argv, {"show": Show}) is asked


def test_each_section_aligns_its_own_summaries() -> None:
    """The summaries of a section start in one column, the width of that section's longest synopsis; a long
    synopsis in one section does not widen another."""
    rendered = render_help_sections((
        HelpSection("First", (("a", "One."), ("abc", "Two."))),
        HelpSection("Second", (("a much longer synopsis", "Three."),)),
    ))
    assert rendered == (
        "\nFirst:\n  a    One.\n  abc  Two.\n"
        "\nSecond:\n  a much longer synopsis  Three.\n"
    )


def test_a_platform_this_host_runs_is_accepted() -> None:
    """A platform this host runs parses to its member."""
    assert capsule_platform_argument("linux-amd64") is Platform.LINUX_AMD64


@pytest.mark.parametrize("value,message", [
    ("linux-arm64", "this host runs linux-amd64 capsules, not linux-arm64"),
    ("windows-amd64", "Unsupported platform 'windows-amd64'"),
])
def test_a_platform_this_host_cannot_run_is_a_usage_error(value: str, message: str) -> None:
    """A platform this host does not run, or no platform at all, is a usage error naming why."""
    with pytest.raises(argparse.ArgumentTypeError, match=message):
        capsule_platform_argument(value)


def test_advanced_cannot_dispatch_a_group_command() -> None:
    """The group help modifier is a usage error when combined with a command to execute."""
    with pytest.raises(UsageError, match="--advanced belongs to group help"):
        Sectioned.invoke("tool things", ["--advanced", "show"])


def test_help_spellings_after_the_separator_remain_operands(capsys: pytest.CaptureFixture[str]) -> None:
    """Every operand after the option terminator reaches a leaf unchanged."""
    class Echo(Command):
        @classmethod
        def configure(cls, parser: argparse.ArgumentParser) -> None:
            parser.add_argument("words", nargs="+")

        @classmethod
        def run(cls, arguments: argparse.Namespace, context: object | None) -> int:
            print(*arguments.words)
            return 0

    assert Echo.invoke("echo", ["--", "--advanced", "--help"]) == 0
    assert capsys.readouterr().out == "--advanced --help\n"
