"""Validation of complete CLI readings, including lists of arbitrary length."""

import pytest

from devcapsule.cli_grammar import Alt, Ambiguous, Arg, CommandSyntax, Grammar, Many1, Opt, Section, Seq, Track
from devcapsule.grammar_validation import validate


def _grammar(*tracks: Track) -> Grammar:
    return Grammar("tool", (Section("Tools", (CommandSyntax("require", tracks),)),))


_NAMES = Many1(Arg("names", ("NAME",)))
_ENV = Track(Seq((Arg("family", ("env",)), _NAMES)))
_CAPABILITIES = Track(Many1(Arg("names", ("CAPABILITY",))))


@pytest.mark.parametrize("tracks", [(_ENV, _CAPABILITIES), (_CAPABILITIES, _ENV)])
def test_overlap_reports_command_and_both_complete_readings(tracks: tuple[Track, Track]) -> None:
    """An open position collides with a literal prefix in either declaration order."""
    with pytest.raises(Ambiguous) as failure:
        validate(_grammar(*tracks))
    explanation = str(failure.value)
    assert "tool require env FOO" in explanation
    assert "require env NAME..." in explanation and "'names': ('FOO',)" in explanation
    assert "require CAPABILITY..." in explanation and "'names': ('env', 'FOO')" in explanation


def test_equal_bindings_still_have_two_readings() -> None:
    """Two identical branches inside one track have distinct derivations."""
    with pytest.raises(Ambiguous) as failure:
        validate(_grammar(Track(Alt((_NAMES, _NAMES)))))
    assert "alt 1" in str(failure.value) and "alt 2" in str(failure.value)


def test_one_track_has_two_list_boundaries() -> None:
    """Two adjacent repetitions can divide three words in two different ways."""
    with pytest.raises(Ambiguous, match="tool require FOO FOO FOO"):
        validate(_grammar(Track(Seq((_NAMES, Many1(Arg("others", ("OTHER",))))))))


def test_long_collision_with_optional_suffix() -> None:
    """A collision can require more than two repetitions and the omission of a suffix."""
    fixed = Track(Seq((Arg("literal", ("specific",)),) * 7 + (Opt(Arg("last", ("tail",))),)))
    with pytest.raises(Ambiguous, match="tool require" + " specific" * 7):
        validate(_grammar(_CAPABILITIES, fixed))


def test_disjoint_repetitions_with_common_prefix() -> None:
    """An unbounded common prefix cannot hide the disjoint final literals."""
    validate(_grammar(*(Track(Seq((_NAMES, Arg("last", (end,))))) for end in ("start", "finish"))))
