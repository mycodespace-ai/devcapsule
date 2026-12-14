"""The project wrap language, independent of local files and the capability catalog."""

import pytest

from devcapsule.cli_grammar import Mismatch, parse
from devcapsule.configuration.wrap_grammar import WRAP


def test_repeated_authorizations_leave_every_source_for_wrap() -> None:
    """Two grants without a reason leave all three following operands, even if a capability is unknown."""
    args = ["--require", "jdk", "--ide", "eclipse", "--authorize", "host-x11", "true",
            "--authorize", "host-browser", "true", "AOC2024", "AOC2025", "AlgoMavenAggregatorProject"]
    result = parse(WRAP, WRAP.command("wrap"), args)
    assert result.values["sources"] == ("AOC2024", "AOC2025", "AlgoMavenAggregatorProject")
    assert result.values["carrier_authorize"] == (("host-x11", "true"), ("host-browser", "true"))
    assert result.values["require"] == ("jdk",)
    assert result.values["ide"] == "eclipse"


@pytest.mark.parametrize("family", ["set", "bind", "authorize"])
def test_one_source_after_a_pair_is_never_an_implicit_justification(family: str) -> None:
    """Options before sources take a name and a value, even for one following word."""
    result = parse(WRAP, WRAP.command("wrap"), [f"--{family}", "key", "value", "my source"])
    assert result.values["sources"] == ("my source",)
    assert result.values[f"carrier_{family}"] == (("key", "value"),)


@pytest.mark.parametrize("args", [
    ["--authorize", "host-browser", "true", "Read docs", "--", "library"],
    ["library", "--authorize", "host-browser", "true", "Read docs"],
])
def test_explicit_recommendation_reason_is_one_word(args: list[str]) -> None:
    """A justification before the separator or after the sources belongs to its authorization."""
    result = parse(WRAP, WRAP.command("wrap"), args)
    assert result.values["sources"] == ("library",)
    assert result.values["carrier_authorize"] == (("host-browser", "true", "Read docs"),)


def test_missing_source_gives_a_specific_remedy() -> None:
    """Authorization values alone do not form a wrap invocation."""
    with pytest.raises(Mismatch, match="at least one source"):
        parse(WRAP, WRAP.command("wrap"), ["--authorize", "host-browser", "true"])


def test_source_after_a_justification_is_refused_rather_than_dropped() -> None:
    """Once sources began, two words after a grant are never one reason and one source."""
    with pytest.raises(Mismatch, match="'AlgoMavenAggregatorProject' follows JUSTIFICATION 'AOC2025'"):
        parse(WRAP, WRAP.command("wrap"),
              ["AOC2024", "--authorize", "host-x11", "true", "AOC2025", "AlgoMavenAggregatorProject"])
