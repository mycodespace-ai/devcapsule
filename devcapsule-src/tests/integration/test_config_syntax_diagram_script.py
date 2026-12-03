"""Cross-check the drawing with Graphviz and the public CLI. All writes use a test directory."""
from __future__ import annotations

import json
import os
import pty
import re
import shutil
import subprocess
import sys
import termios
import time
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from html import unescape
from importlib import import_module
from pathlib import Path
from typing import Any

import pytest

from devcapsule.configuration import console_channel
from tests.integration.test_project_config_cli import Project, project as project

pytestmark = pytest.mark.integration
syntax = import_module("scripts.config_syntax_diagram")

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "config_syntax_diagram.py"
_FILES = (syntax.DOT_NAME, syntax.SVG_NAME)
_LINES = [line for section in syntax.SYNTAX for synopsis in section.synopses for line in syntax.command_lines(synopsis)]
_COMMANDS = list(dict.fromkeys(line[0] for line in _LINES))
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
    grammar = (syntax.Section("See", ("show",)),)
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


@needs_dot
def test_real_tracks_have_separate_ends_and_only_alternative_joins_have_multiple_inputs() -> None:
    """Every synopsis has an end. Only explicit alternatives meet. Orange begins at a project option."""
    graph = _graph(syntax.diagram(syntax.SYNTAX))
    nodes = {box["_gvid"]: box for box in graph["objects"] if "shape" in box}
    inputs = Counter(edge["head"] for edge in graph["edges"])
    outputs = defaultdict(list)
    for edge in graph["edges"]:
        outputs[edge["tail"]].append(edge)
    root, = [node for node in nodes if inputs[node] == 0]
    assert nodes[root]["name"] == syntax.ROOT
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
    assert len(ends) == sum(len(section.synopses) for section in syntax.SYNTAX)
    assert all(not outputs[end] for end in ends)

    sample, = ET.fromstring(graph["label"]).findall(".//TD[@BGCOLOR]")
    stroke, fill = sample.attrib["COLOR"], sample.attrib["BGCOLOR"]
    found = set()

    def follow(node: int, labels: tuple[str, ...], scoped: bool) -> None:
        for edge in outputs[node]:
            target = edge["head"]
            box = nodes[target]
            label = _label(box)
            project = scoped or label in syntax.PROJECT_OPTIONS
            assert (edge["color"] == stroke) == project
            assert (box["color"] == stroke) == project
            if box["shape"] == "box":
                assert (box["fillcolor"] == fill) == project
                if "--preview" in label:
                    assert label == "[ --preview ]" and "dashed" in box["style"]
            else:
                assert (box["fillcolor"] == stroke) == project
            path = (*labels, label) if label else labels
            if target in ends:
                for line in syntax.command_lines(" ".join(path)):
                    found.add((line, project))
            else:
                follow(target, path, project)

    follow(root, (), False)
    assert found == {(line, console_channel.edits_the_project(line)) for line in _LINES}


@needs_dot
def test_graphviz_keeps_readable_paths_distinct_when_words_and_mark_names_coincide() -> None:
    """The same command in two sections has separate prefixes. A literal end marker remains a word."""
    grammar = (syntax.Section("One", ("go", "go (end)", "go --arg NAME x|y done")),
               syntax.Section("Two", ("go --choices [NAME]",)))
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
    dot = syntax.diagram((syntax.Section(title, (f"show {word}",)),))

    image = subprocess.run([_DOT, "-Tsvg"], input=dot, text=True, capture_output=True, check=True)

    labels = [node.text for node in ET.fromstring(image.stdout).iter("{http://www.w3.org/2000/svg}text")]
    assert word in labels and title in labels


def test_ordinary_help_lists_the_drawn_commands_in_order(project: Project) -> None:
    """Each purpose lists the same commands in the help and the drawing, in the same order."""
    result = project.config("--help")
    assert result.returncode == 0
    purposes = re.findall(r"^([^ \n][^\n]*):\n((?:  [^\n]+\n)+)", result.stdout, re.MULTILINE)
    listed = [(title, list(dict.fromkeys(row.split()[0] for row in rows.splitlines())))
              for title, rows in purposes if title not in {"options", "For everyone on the project, written to its shared files"}]
    drawn = [(section.title, list(dict.fromkeys(s.split()[0] for s in section.synopses))) for section in syntax.SYNTAX]
    assert listed == drawn


@pytest.mark.parametrize("command", _COMMANDS)
def test_drawn_arguments_match_each_commands_help(project: Project, command: str) -> None:
    """The tracks cover the options and argument kinds in the public usage line."""
    result = project.config(command, "--help")
    assert result.returncode == 0
    usage = result.stdout.split("\n\n", 1)[0]
    drawn = {word for line in _LINES if line[0] == command for word in line if word.startswith("--")}
    assert drawn == set(re.findall(r"--[a-z][a-z-]*", usage))
    kinds = {"ACCESS": "NAME"}
    values = {kinds.get(word, word) for line in _LINES if line[0] == command for word in line if word.isupper()}
    assert values == set(re.findall(r"\b[A-Z][A-Z:]+\b", usage))


def _example(project: Project, line: tuple[str, ...]) -> list[str]:
    """Supply valid arguments and establish the declaration or answer that this line changes."""
    command = line[0]
    config = project.root / ".devcapsule"
    values = {"NAME": "memory", "VALUE": "4" if "cpus" in line else "4g", "IDE": "frontend-ide",
              "ACCESS": "network", "REASON": "test project", "COMPONENT": "vscode",
              "MANIFEST": str(config / "devcapsule.toml"), "LOCK": str(next(config.glob("*.lock")))}
    if command in {"authorize", "deny"}:
        values.update(NAME="network", VALUE="host")
    if command == "bind":
        values.update(NAME="home", **{"PROVIDER:VALUE": f"host-directory:{project.root}"})
    if command == "use":
        values["CAPABILITY"] = "frontend-ide"
        project.given("ide", "frontend-ide")
        if "default" in line and "--recommended" in line:
            project.given("use", "frontend-ide", "vscode", "--recommended")
    if command == "remove":
        scope = [word for word in line if word in ("--required", "--offered")]
        project.given("add", "graphviz", "maven", *scope)
    if command == "forget":
        name = values.get(line[1], line[1])
        scope = ["--recommended"] if "--recommended" in line else []
        if name == "network":
            project.given("authorize", "network", "host", "--recommended", "--because", "test project")
        elif name == "ide":
            project.given("ide", "frontend-ide", "--recommended")
        else:
            project.given("set", name, "2" if name == "cpus" else "2g", *scope)
    capabilities = iter(("python>=3.12", "graphviz") if command == "add" and "--required" in line else ("graphviz", "maven"))
    arguments = []
    for word in line:
        if word == "CAPABILITY" and command != "use":
            arguments.append(next(capabilities))
        else:
            arguments.append(values.get(word, word))
    return arguments


@pytest.mark.parametrize("line", [line for line in _LINES if "--all-recommended" not in line], ids=" ".join)
def test_drawn_command_runs_with_the_indicated_file_effect(project: Project, line: tuple[str, ...]) -> None:
    """With suitable values, every noninteractive path runs and only a shared write changes project files."""
    arguments = _example(project, line)
    before = project.files()

    result = project.config(*arguments)

    checks_checkout = line[0] == "check" and "--manifest" not in line and "--lock" not in line
    assert result.returncode in ((0, 3) if checks_checkout else (0,)), result.stderr
    after = project.files()
    writes = syntax.in_project_scope(line) and "--preview" not in line
    assert ({p: data for p, data in before.items() if p.is_relative_to(project.root)}
            != {p: data for p, data in after.items() if p.is_relative_to(project.root)}) == writes
    if "--preview" in line or line[0] in {"show", "check"}:
        assert before == after


def test_interactive_track_applies_the_confirmed_recommendation(project: Project) -> None:
    """The bulk authorization track accepts a real terminal confirmation and saves the checkout grant."""
    line, = [line for line in _LINES if "--all-recommended" in line]
    project.given("authorize", "network", "host", "--recommended", "--because", "test project")
    master, slave = pty.openpty()
    with os.fdopen(master, "wb", buffering=0) as keyboard, os.fdopen(slave, "rb") as terminal:
        with subprocess.Popen([sys.executable, "-m", "devcapsule", "project", "--path", str(project.root),
                               "config", *line], cwd=project.root, env=project.environment, stdin=terminal,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as process:
            try:
                # The command flushes pending input when it switches to single-key input.
                deadline = time.monotonic() + 30
                while process.poll() is None and termios.tcgetattr(terminal)[3] & termios.ICANON:
                    if time.monotonic() >= deadline:
                        pytest.fail("The command did not request a confirmation key.")
                    time.sleep(0.02)
                keyboard.write(b"y")
                _, error = process.communicate(timeout=30)
            finally:
                process.kill()
    assert process.returncode == 0, error
    assert project.checkout()["authorization"]["network"]["value"] == "host"


def test_scope_matches_the_console_for_every_drawn_line() -> None:
    """A project option has the same scope in the diagram and the console, including on previews."""
    assert {line for line in _LINES if syntax.in_project_scope(line)} == {
        line for line in _LINES if console_channel.edits_the_project(line)
    }
