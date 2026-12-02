"""Cross-check the drawing with Graphviz and the public CLI. All writes use a test directory."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from html import unescape
from importlib import import_module
from pathlib import Path

import pytest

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
        # Preserve both comments and edit only the visible label.
        text = path.read_text()
        assert "checkout scope" in text
        path.write_text(text.replace("checkout scope", "wrong scope"))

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


@needs_dot
def test_graphviz_paths_keep_sections_prefixes_and_alternative_tails_distinct() -> None:
    """Real graph edges spell exactly the declared paths. Only the shared write ends in orange."""
    assert _DOT is not None
    grammar = (
        syntax.Section("One", ("go", "go a|b --arg NAME [--preview] --recommended", "go a (end)", "go (end)")),
        syntax.Section("Two", ("go --choices [NAME]",), caution=True),
    )
    result = subprocess.run([_DOT, "-Tjson0"], input=syntax.diagram(grammar), text=True, capture_output=True, check=True)
    graph = json.loads(result.stdout)
    nodes = {node["_gvid"]: node for node in graph["objects"]}
    successors: dict[int, list[int]] = {}
    for edge in graph["edges"]:
        successors.setdefault(edge["tail"], []).append(edge["head"])

    legend = ET.fromstring(graph["label"])
    write_key, = [sample for sample in legend.iter("FONT") if sample.get("COLOR") and sample.text == "●"]

    def words(label: str) -> str:
        return " ".join(unescape(re.sub("<[^>]+>", "", label)).split())

    def walk(node: int, prefix: tuple[str, ...]) -> set[tuple[tuple[str, ...], bool]]:
        box = nodes[node]
        if box["shape"] == "circle":
            return {(prefix, box["fillcolor"] == write_key.attrib["COLOR"])}
        label = words(box["label"])
        return {path for target in successors[node] for path in walk(target, (*prefix, label))}

    root, = set(successors) - {edge["head"] for edge in graph["edges"]}
    starts = successors[root]
    clusters = [box for box in nodes.values() if "nodes" in box and box["label"]]
    assert len(clusters) == 2
    one, two = ([start for start in starts if start in cluster["nodes"]] for cluster in clusters)
    assert len(one) == len(two) == 1 and one != two
    assert walk(two[0], ()) == {(("go", "--choices", "[ NAME ]"), False)}
    assert walk(one[0], ()) == {
        (("go",), False), (("go", "(end)"), False), (("go", "a", "(end)"), False),
        *((("go", letter, "--arg NAME", "--recommended"), True) for letter in ("a", "b")),
        *((("go", letter, "--arg NAME", "--preview", "--recommended"), False) for letter in ("a", "b")),
    }
    assert sum(words(box.get("label", "")) == "--arg NAME" for box in nodes.values()) == 1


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
    kinds = {"REQUIREMENT": "CAPABILITY", "ACCESS": "NAME", "GRANT": "VALUE", "SIZE": "VALUE", "COUNT": "VALUE"}
    values = {kinds.get(word, word) for line in _LINES if line[0] == command for word in line if word.isupper()}
    assert values == set(re.findall(r"\b[A-Z][A-Z:]+\b", usage))


def _example(project: Project, line: tuple[str, ...]) -> list[str]:
    """Supply valid arguments and establish the declaration or answer that this line changes."""
    command = line[0]
    config = project.root / ".devcapsule"
    values = {"NAME": "memory", "VALUE": "4g", "SIZE": "4g", "COUNT": "4", "IDE": "frontend-ide",
              "ACCESS": "network", "GRANT": "host", "REASON": "test project", "COMPONENT": "vscode",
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
    if command == "forget" or "none" in line:
        name = values.get(line[1], line[1]) if command in {"forget", "set", "authorize"} else "ide"
        scope = ["--recommended"] if "--recommended" in line else []
        if name == "network":
            project.given("authorize", "network", "host", "--recommended", "--because", "test project")
        elif name == "ide":
            project.given("ide", "frontend-ide", "--recommended")
        else:
            project.given("set", name, "2" if name == "cpus" else "2g", *scope)
    capabilities = iter(("graphviz", "maven"))
    requirements = iter(("python>=3.12", "graphviz"))
    arguments = []
    for word in line:
        if word == "CAPABILITY" and command != "use":
            arguments.append(next(capabilities))
        elif word == "REQUIREMENT":
            arguments.append(next(requirements))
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
    assert ({p: data for p, data in before.items() if p.is_relative_to(project.root)}
            != {p: data for p, data in after.items() if p.is_relative_to(project.root)}) == syntax.edits_the_project(line)
    if "--preview" in line or line[0] in {"show", "check"}:
        assert before == after
