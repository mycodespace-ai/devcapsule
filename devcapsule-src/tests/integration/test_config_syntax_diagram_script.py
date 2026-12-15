"""Run the drawing script and cross-check its drawing with Graphviz. All writes use a test directory.

The command line itself is not started here. That the drawing, the parser,
the help and the console's scope agree is a property of the grammar they
are all computed from; ``tests/unit/devcapsule/test_cli_grammar.py`` and
``tests/unit/devcapsule/configuration/test_config_grammar.py`` hold it.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from html import unescape
from importlib import import_module
from itertools import product
from pathlib import Path
from typing import Any

import pytest

from devcapsule.cli_grammar import (
    Arg, CommandSyntax, Flag, Grammar, Opt, Option, Section, Seq, Track, scope_options, tokens,
)
from devcapsule.configuration.config_grammar import CONFIG

pytestmark = pytest.mark.integration
syntax = import_module("scripts.config_syntax_diagram")

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "config_syntax_diagram.py"
_FILES = (syntax.DOT_NAME, syntax.SVG_NAME)
_DOT = shutil.which("dot")
needs_dot = pytest.mark.skipif(_DOT is None, reason="Graphviz is not installed")


def _run(output: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(_SCRIPT), "--output", str(output), *arguments],
        env={"HOME": str(output.parent), "PATH": os.defpath}, capture_output=True, text=True, check=False,
    )


@pytest.fixture
def output(tmp_path: Path) -> Path:
    directory = tmp_path / "reference"
    directory.mkdir()
    return directory


@pytest.mark.parametrize("invalid", [False, True], ids=["missing", "invalid-utf8"])
def test_check_reports_unusable_files_without_writing(output: Path, invalid: bool) -> None:
    """A read-only check names each missing or unreadable text file and gives the regeneration command."""
    before = {name: b"\xff" for name in _FILES} if invalid else {}
    for name, contents in before.items():
        (output / name).write_bytes(contents)

    result = _run(output, "--check")

    assert result.returncode == 1
    assert all(name in result.stderr for name in _FILES)
    assert "scripts/config_syntax_diagram.py" in result.stderr
    assert {p.name: p.read_bytes() for p in output.iterdir()} == before


def test_missing_renderer_leaves_the_directory_empty(output: Path) -> None:
    """An unavailable Graphviz executable gives a diagnostic and creates neither output."""
    result = _run(output, "--dot", str(output / "absent"))

    assert result.returncode == 1
    assert "Graphviz" in result.stderr and "absent" in result.stderr
    assert list(output.iterdir()) == []


def test_failed_renderer_preserves_both_previous_files(output: Path) -> None:
    """Even a renderer that emits a partial image before failing cannot replace either file."""
    for name in _FILES:
        (output / name).write_bytes(name.encode())
    failing = output.parent / "dot"
    failing.write_text("#!/bin/sh\necho '<svg>'\nexit 3\n")
    failing.chmod(0o755)

    result = _run(output, "--dot", str(failing))

    assert result.returncode == 1 and "exit status 3" in result.stderr
    assert {p.name: p.read_bytes() for p in output.iterdir()} == {name: name.encode() for name in _FILES}


@needs_dot
@pytest.mark.parametrize("changed", [None, syntax.DOT_NAME, syntax.SVG_NAME])
def test_check_identifies_the_changed_member_of_a_real_rendering(output: Path, changed: str | None) -> None:
    """The check accepts a fresh pair and detects edits to either member without calling Graphviz."""
    assert _DOT is not None
    rendered = _run(output, "--dot", _DOT)
    assert rendered.returncode == 0, rendered.stderr
    assert ET.parse(output / syntax.SVG_NAME).getroot().tag == "{http://www.w3.org/2000/svg}svg"
    if changed:
        path = output / changed
        # Edit a visible label while leaving the checksum intact.
        text = path.read_text()
        assert "Type bold words" in text
        path.write_text(text.replace("Type bold words", "Ignore bold words"))

    result = _run(output, "--check", "--dot", str(output / "absent"))

    assert result.returncode == int(changed is not None)
    assert [name for name in _FILES if name in result.stderr] == ([changed] if changed else [])


@needs_dot
def test_stale_rejects_an_intact_image_of_an_earlier_grammar(output: Path) -> None:
    """Changing the grammar invalidates the old rendering even if its own contents are intact."""
    assert _DOT is not None
    rendered = _run(output, "--dot", _DOT)
    assert rendered.returncode == 0, rendered.stderr
    grammar = Grammar("tool", (Section("See", (CommandSyntax("show", (Track(Seq(())),)),)),))
    source = syntax.diagram(grammar)
    image = (output / syntax.SVG_NAME).read_text()

    findings = syntax.stale(grammar, source, image)

    assert [finding.split()[0] for finding in findings] == [syntax.SVG_NAME]


def _graph(dot: str) -> dict[str, Any]:
    assert _DOT is not None
    result = subprocess.run([_DOT, "-Tjson0"], input=dot, text=True, capture_output=True, check=True)
    return json.loads(result.stdout)


def _label(box: dict[str, Any]) -> str:
    return " ".join(unescape(re.sub("<[^>]+>", "", box["label"])).split())


def _boxes(expr: Any) -> list[tuple[tuple[str, ...], bool]]:
    """The paths of boxes that one use draws, as Graphviz shows their labels, and whether each ends in the
    project's scope: one path per combination of the alternatives of its tokens."""
    scope = set(scope_options(CONFIG))
    choices = []
    for token in tokens(expr):
        optional = token.startswith("[")
        words = (token[1:-1] if optional else token).split()
        texts = [" ".join(pick) for pick in product(*(word.split("|") for word in words))]
        choices.append([f"[ {text} ]" if optional else text for text in texts])
    return [(path, any(label in scope for label in path)) for path in product(*choices)]


def _drawing() -> tuple[dict[int, dict[str, Any]], dict[int, list[dict[str, Any]]], Counter[int], dict[str, Any]]:
    """The real drawing as Graphviz reads it: boxes, the edges that leave each, and the edges that enter each."""
    graph = _graph(syntax.diagram(CONFIG))
    nodes = {box["_gvid"]: box for box in graph["objects"] if "shape" in box}
    outputs: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for edge in graph["edges"]:
        outputs[edge["tail"]].append(edge)
    return nodes, outputs, Counter(edge["head"] for edge in graph["edges"]), graph


@needs_dot
def test_real_tracks_have_separate_ends_and_only_alternative_joins_have_multiple_inputs() -> None:
    """The drawing has one root and one end per use, and only the joins of alternatives have several inputs."""
    nodes, outputs, inputs, graph = _drawing()

    root, = [node for node in nodes if inputs[node] == 0]
    assert nodes[root]["name"] == CONFIG.root
    joins = [node for node, box in nodes.items() if box["shape"] == "point"]
    assert all(inputs[node] == 1 for node in nodes if node != root and node not in joins)
    alternatives = Counter(frozenset(_label(nodes[edge["tail"]]) for edge in graph["edges"] if edge["head"] == join)
                           for join in joins)
    assert alternatives == Counter([
        frozenset({"memory", "cpus"}), frozenset({"ide", "memory", "cpus", "ACCESS"}),
        frozenset({"--required", "--offered"}), frozenset({"--required", "--offered"}),
        frozenset({"COMPONENT", "default"}),
    ])
    ends = [node for node, box in nodes.items() if box["shape"] == "circle"]
    assert len(ends) == sum(len(command.tracks) for section in CONFIG.sections for command in section.commands)
    assert all(not outputs[end] for end in ends)


@needs_dot
def test_real_paths_are_the_uses_of_the_grammar_and_orange_begins_at_a_scope_option() -> None:
    """Followed from the root, the boxes spell every use of the grammar and nothing else. A box, an edge
    and an end are in the project's color exactly from a scope option onward, and a preview is dashed."""
    nodes, outputs, inputs, graph = _drawing()
    root, = [node for node in nodes if inputs[node] == 0]
    sample, = ET.fromstring(graph["label"]).findall(".//TD[@BGCOLOR]")
    stroke, fill = sample.attrib["COLOR"], sample.attrib["BGCOLOR"]
    scope = set(scope_options(CONFIG))
    found = set()

    def follow(node: int, labels: tuple[str, ...], scoped: bool) -> None:
        for edge in outputs[node]:
            box = nodes[edge["head"]]
            label = _label(box)
            project = scoped or label in scope
            assert (edge["color"] == stroke) == project
            assert (box["color"] == stroke) == project
            if box["shape"] == "box":
                assert (box["fillcolor"] == fill) == project
                if "--preview" in label:
                    assert label == "[ --preview ]" and "dashed" in box["style"]
            else:
                assert (box["fillcolor"] == stroke) == project
            path = (*labels, label) if label else labels
            if box["shape"] == "circle":
                found.add((path, project))
            else:
                follow(edge["head"], path, project)

    follow(root, (), False)

    assert found == {((command.name, *path), project) for section in CONFIG.sections for command in section.commands
                     for track in command.tracks for path, project in _boxes(track.expr)}


@needs_dot
def test_graphviz_keeps_readable_paths_distinct_when_words_and_mark_names_coincide() -> None:
    """The same command in two sections has separate prefixes. A literal end marker remains a word."""
    grammar = Grammar("tool", (
        Section("One", (CommandSyntax("go", (
            Track(Seq(())), Track(Seq((Arg("mark", ("(end)",)),))),
            Track(Seq((Option("--arg", "NAME", "arg"), Arg("pick", ("x", "y")), Arg("last", ("done",))))),
        )),)),
        Section("Two", (CommandSyntax("go", (Track(Seq((Flag("--choices", "choices"), Opt(Arg("name", ("NAME",)))))),)),)),
    ))
    graph = _graph(syntax.diagram(grammar))
    boxes = {box["_gvid"]: box for box in graph["objects"] if "shape" in box}
    successors = defaultdict(list)
    for edge in graph["edges"]:
        successors[edge["tail"]].append(edge["head"])

    def walk(node: int) -> set[tuple[str, ...]]:
        box = boxes[node]
        if box["shape"] == "circle":
            return {()}
        label = _label(box)
        return {((label, *tail) if label else tail) for target in successors[node] for tail in walk(target)}

    named = {box["name"]: node for node, box in boxes.items()}
    assert walk(named["One: go"]) == {
        ("go",), ("go", "(end)"), ("go", "--arg NAME", "x", "done"), ("go", "--arg NAME", "y", "done"),
    }
    assert walk(named["Two: go"]) == {("go", "--choices", "[ NAME ]")}
    assert _label(boxes[named["One: go --arg NAME"]]) == "--arg NAME"


@needs_dot
def test_graphviz_displays_literal_punctuation_in_words_and_titles() -> None:
    """DOT and HTML punctuation, including Graphviz escapes, render as the literal input text."""
    assert _DOT is not None
    word = 'a<&"b\\N\\'
    title = r"S & \G"
    dot = syntax.diagram(Grammar("tool", (Section(title, (CommandSyntax("show", (Track(Seq((Arg("word", (word,)),))),)),)),)))

    image = subprocess.run([_DOT, "-Tsvg"], input=dot, text=True, capture_output=True, check=True)

    labels = [node.text for node in ET.fromstring(image.stdout).iter("{http://www.w3.org/2000/svg}text")]
    assert word in labels and title in labels


@needs_dot
def test_wrap_draws_the_live_option_groups_and_checks_the_committed_rendering(output: Path) -> None:
    """Wrap's own diagram includes every option and detects edits independently of the config drawing."""
    from devcapsule.cli_grammar import options_of
    from devcapsule.configuration.wrap_grammar import WRAP
    assert _DOT is not None
    rendered = _run(output, "--wrap", "--dot", _DOT)
    assert rendered.returncode == 0, rendered.stderr
    svg = output / "project-wrap-syntax.svg"
    text = " ".join(ET.parse(svg).getroot().itertext())
    assert all(name in text for name in options_of(WRAP.command("wrap")))
    assert "NAME VALUE [--justify JUSTIFICATION]" in text and "DIR_OR_URL..." in text
    assert _run(output, "--wrap", "--check").returncode == 0
    svg.write_text(svg.read_text().replace("DIR_OR_URL", "wrong"))
    check = _run(output, "--wrap", "--check")
    assert check.returncode == 1 and svg.name in check.stderr and "--wrap" in check.stderr
