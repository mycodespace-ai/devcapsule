"""Draw the project config and project wrap grammars with Graphviz.

The drawing is a function of the launcher's grammar,
``devcapsule.configuration.config_grammar.CONFIG``: one cluster per
purpose, one track per use, parallel boxes for alternatives, dashed
brackets for an optional part and the project's color from ``Scoped``
onward. Typed words stand in bold fixed-width text and argument kinds in
italics; an ellipsis marks a repeated value. The reference tables give the
valid names and values for each scope.
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from html import escape
from itertools import product
from pathlib import Path

from devcapsule.cli_grammar import (
    Alt, Arg, Expr, Flag, Grammar, Many1, Mismatch, Opt, Option, Rest, Scoped, Section, Seq, is_kind, tokens,
)
from devcapsule.configuration.config_grammar import ADVANCED, CONFIG
from devcapsule.configuration.wrap_grammar import WRAP
from devcapsule.grammar_validation import validate

__all__ = ["DOT_NAME", "SVG_NAME", "diagram", "main", "stale", "wrap_diagram"]

DOT_NAME = "project-config-syntax.dot"
SVG_NAME = "project-config-syntax.svg"

_SANS = "Helvetica,Arial,sans-serif"
_MONO = "DejaVu Sans Mono,Menlo,Consolas,monospace"
_INK = "#1f2937"
_LINE = "#64748b"
_PROJECT_INK = "#9a3412"
_PROJECT_FILL = "#ffedd5"
_PROJECT_LINE = "#c2410c"
_COMMAND_LINE = "#4338ca"
_COMMAND_FILL = "#e0e7ff"
_SECTION_LINE = "#cbd5e1"
_SECTION_FILL = "#f8fafc"
_CAUTION_LINE = "#b91c1c"
_CAUTION_FILL = "#fef2f2"


@dataclass(frozen=True)
class _Box:
    """One box on a track: its words in order, and whether the whole box is optional."""

    words: tuple[str, ...]
    optional: bool = False

    @property
    def text(self) -> str:
        body = " ".join(self.words)
        return f"[{body}]" if self.optional else body


@dataclass(frozen=True)
class _Step:
    """One position on a track: the parallel boxes drawn there, the token naming the step, and its scope."""

    boxes: tuple[_Box, ...]
    token: str
    project: bool = False


def _steps(expr: Expr, *, project: bool = False) -> tuple[_Step, ...]:
    """The steps of ``expr`` in drawing order, read directly from its grammar values."""
    match expr:
        case Arg(forms=forms):
            return (_Step(tuple(_Box((form,)) for form in forms), "|".join(forms), project),)
        case Flag(name=name):
            return (_Step((_Box((name,)),), name, project),)
        case Option(name=name, metavar=metavar):
            return (_Step((_Box((name, metavar)),), f"{name} {metavar}", project),)
        case Many1(inner=inner):
            boxes = tuple(_Box((f"{form}...",)) for form in inner.forms)
            return (_Step(boxes, f"{'|'.join(inner.forms)}...", project),)
        case Rest(metavar=metavar):
            return (_Step((_Box(("--", metavar)),), f"-- {metavar}", project),)
        case Alt(branches=branches):
            branch_steps = [_steps(branch, project=project) for branch in branches]
            boxes = tuple(
                _Box(tuple(word for box in pick for word in box.words),
                     optional=bool(pick) and all(box.optional for box in pick))
                for steps in branch_steps
                for pick in product(*(step.boxes for step in steps))
            )
            token = "|".join(" ".join(step.token for step in steps) for steps in branch_steps)
            return (_Step(boxes, token, project),)
        case Opt(inner=inner):
            inner_steps = _steps(inner, project=project)
            boxes = tuple(
                _Box(tuple(word for box in pick for word in box.words), optional=True)
                for pick in product(*(step.boxes for step in inner_steps))
            )
            return (_Step(boxes, f"[{' '.join(step.token for step in inner_steps)}]", project),)
        case Scoped(by=by, then=then):
            return (*_steps(by, project=True), *_steps(then, project=True))
        case Seq(items=items):
            return tuple(step for item in items for step in _steps(item, project=project))


def _html(text: str) -> str:
    """Quote markup and protect literal backslashes from Graphviz label substitutions."""
    return escape(text).replace("\\", "\\\\")


def _label(box: _Box) -> str:
    """One box as an HTML-like label: typed words bold in a fixed-width face, values in italics."""
    text = " ".join(
        f"<I>{_html(word)}</I>" if is_kind(word) else f'<FONT FACE="{_MONO}"><B>{_html(word)}</B></FONT>'
        for word in box.words
    )
    return f"[ {text} ]" if box.optional else text


def _node_line(ident: str, box: _Box, *, project: bool, command: bool = False) -> str:
    """Draw typed text in bold and supplied arguments in italics, even in a mixed box."""
    styles = ["filled"]
    if not is_kind(box.words[0]):
        styles.append("rounded")
    if box.optional:
        styles.append("dashed")
    attributes = [f"label=<{_label(box)}>", f'style="{",".join(styles)}"']
    if project:
        attributes += [f'color="{_PROJECT_LINE}"', f'fillcolor="{_PROJECT_FILL}"', f'fontcolor="{_PROJECT_INK}"']
    elif command:
        attributes += [f'color="{_COMMAND_LINE}"', f'fillcolor="{_COMMAND_FILL}"']
    return f"    {ident} [{', '.join(attributes)}];"


def _mark(ident: str, project: bool, *, join: bool = False) -> str:
    color = _PROJECT_LINE if project else _LINE if join else _INK
    shape, size = ("point", "0.025") if join else ("circle", "0.1")
    return (f'    {ident} [shape={shape}, label="", width={size}, height={size}, fixedsize=true, '
            f'style=filled, color="{color}", fillcolor="{color}"];')


def _edge(source: str, target: str, project: bool, *, join: bool = False) -> str:
    attributes = [f'color="{_PROJECT_LINE}"'] if project else []
    if join:
        attributes.append("arrowhead=none")
    suffix = f" [{', '.join(attributes)}]" if attributes else ""
    return f"    {source} -> {target}{suffix};"


def _legend() -> str:
    """The key under the drawing, as one HTML-like table."""
    word = f'<FONT FACE="{_MONO}"><B>word</B></FONT>'
    option = f'<FONT FACE="{_MONO}" COLOR="{_PROJECT_INK}"><B>--option</B></FONT>'
    box = 'BORDER="1" CELLPADDING="4"'
    rows = (
        (f'<TD {box} STYLE="ROUNDED">{word}</TD>', "Type bold words as shown."),
        (f'<TD {box}><I>NAME</I></TD>', "Supply italic values. <I>NAME...</I> means one or more."),
        ("<TD><I>ACCESS</I></TD>", "One of network, docker-daemon, development-sudo or host-browser."),
        (f'<TD {box} STYLE="DASHED">[ ... ]</TD>', "Include or omit the bracketed contents."),
        ("<TD>&#9679;</TD>", "The command line is complete."),
        (f'<TD {box} STYLE="ROUNDED" BGCOLOR="{_PROJECT_FILL}" COLOR="{_PROJECT_LINE}">{option}</TD>',
         "Project scope, for everyone: the change goes to the project's shared files. "
         "With --preview the command shows the change and writes nothing."),
        ("<TD></TD>", "Without such an option a command changes this checkout only. The commands under See change nothing."),
    )
    body = "\n".join(f'      <TR>{sample}<TD ALIGN="LEFT">{text}</TD></TR>' for sample, text in rows)
    return f'<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="5" CELLPADDING="2">\n{body}\n    </TABLE>'


def _quoted(text: str) -> str:
    """Quote a DOT identifier, including a literal quote or a final backslash."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _node_id(path: str, used: set[str]) -> str:
    """Use the readable path. Disambiguate collisions with literal words or another section."""
    name = path
    number = 1
    while name in used:
        number += 1
        name = f"{path} #{number}"
    used.add(name)
    return _quoted(name)


def _track(start: str, path: str, uses: Sequence[Sequence[_Step]], used: set[str]) -> Iterator[str]:
    """Draw each use from its command outward. Only a common prefix of the same scope reuses a position.

    The project's color begins at ``Scoped`` and continues to the end of the use.
    """
    positions: dict[tuple[tuple[str, bool], ...], tuple[str, bool]] = {(): (start, False)}
    # Graphviz stacks siblings bottom-up. Put the first use and first alternative on top.
    for use in reversed(uses):
        prefix: tuple[tuple[str, bool], ...] = ()
        source, project = positions[prefix]
        for step in use:
            parent_path = " ".join((path, *(token for token, _ in prefix)))
            next_project = project or step.project
            prefix += ((step.token, next_project),)
            if prefix not in positions:
                project = next_project
                boxes = []
                for choice in reversed(step.boxes):
                    box = _node_id(f"{parent_path} {choice.text}", used)
                    yield _node_line(box, choice, project=project)
                    yield _edge(source, box, project)
                    boxes.append(box)
                target = boxes[0]
                if len(boxes) > 1:
                    target = _node_id(f"{parent_path} {step.token} (join)", used)
                    yield _mark(target, project, join=True)
                    for box in boxes:
                        yield _edge(box, target, project, join=True)
                positions[prefix] = target, project
            source, project = positions[prefix]
        end = _node_id(" ".join((path, *(token for token, _ in prefix), "(end)")), used)
        yield _mark(end, project)
        yield _edge(source, end, project)


def _uses(section: Section) -> dict[str, list[tuple[_Step, ...]]]:
    """The uses under one purpose, by the name of their command, each as its drawing steps."""
    uses: dict[str, list[tuple[_Step, ...]]] = {}
    for command in section.commands:
        uses.setdefault(command.name, []).extend(_steps(track.expr) for track in command.tracks)
    return uses


def _body(grammar: Grammar) -> Iterator[str]:
    """Keep the tracks of each command together within their purpose."""
    root = "<BR/>".join(grammar.root.split())
    yield (f'  {_quoted(grammar.root)} [label=<<FONT FACE="{_MONO}"><B>{root}</B></FONT>>, style="rounded,filled", '
           f'fillcolor="{_INK}", color="{_INK}", fontcolor="white"];')
    used = {grammar.root}
    starts: list[str] = []
    for index, section in enumerate(grammar.sections):
        line, fill, ink = (
            (_CAUTION_LINE, _CAUTION_FILL, _CAUTION_LINE) if section.caution else (_SECTION_LINE, _SECTION_FILL, _INK)
        )
        yield f"  subgraph cluster_{index} {{"
        yield (f'    label=<<B>{_html(section.title)}</B>>; labelloc=t; labeljust=l; style="rounded,filled"; '
               f'color="{line}"; fillcolor="{fill}"; fontcolor="{ink}";')

        # A cluster per command keeps its branches together. Graphviz stacks these
        # tracks from the bottom up, so declare the last command first.
        for number, (command, uses) in enumerate(reversed(_uses(section).items())):
            path = f"{section.title}: {command}"
            start = _node_id(path, used)
            starts.append(start)
            yield ""
            yield f"    subgraph cluster_s{index}_c{number} {{"
            yield '      label=""; style=invis; margin=2;'
            yield "  " + _node_line(start, _Box((command,)), command=True, project=False)
            for statement in _track(start, path, uses, used):
                yield "  " + statement
            yield "    }"
        yield "  }"
    yield ""
    for target in starts:
        yield f"  {_quoted(grammar.root)} -> {target}:w;"


def diagram(grammar: Grammar) -> str:
    """Return the grammar as readable DOT, with one track for each use."""
    return "\n".join([
        "digraph project_config {",
        f'  graph [rankdir=LR, ranksep=0.3, nodesep=0.14, pad=0.2, bgcolor=white, fontname="{_SANS}", '
        f"fontsize=11, labelloc=b, labeljust=l, label=<{_legend()}>];",
        f'  node [shape=box, fontname="{_SANS}", fontsize=11, height=0.28, margin="0.1,0.04", '
        f'color="{_LINE}", fillcolor=white, fontcolor="{_INK}"];',
        f'  edge [color="{_LINE}", arrowsize=0.55];',
        *_body(grammar),
        "}", "",
    ])


def wrap_diagram(grammar: Grammar) -> str:
    """Draw the single wrap track with its independent options in a compact table."""
    command = grammar.command("wrap")
    track, = command.tracks
    assert isinstance(track.expr, Seq)
    *options, sources = track.expr.items
    rows = []
    for item in options:
        assert isinstance(item, Opt) and isinstance(item.inner, (Flag, Option))
        option = item.inner
        suffix = option.spelling.partition(" ")[2] if isinstance(option, Option) else ""
        repeat = "repeatable" if isinstance(option, Option) and option.repeatable else "&#160;"
        rows.append(f'      <TR><TD ALIGN="LEFT"><FONT FACE="{_MONO}"><B>{_html(option.name)}</B></FONT></TD>'
                    f'<TD ALIGN="LEFT"><I>{_html(suffix) or "&#160;"}</I></TD>'
                    f'<TD ALIGN="LEFT"><FONT COLOR="{_COMMAND_LINE}">{repeat}</FONT></TD></TR>')
    return "\n".join([
        "digraph project_wrap {",
        f'  graph [rankdir=LR, ranksep=0.36, pad=0.2, bgcolor=white, fontname="{_SANS}", fontsize=11, '
        'labelloc=b, label="A justification belongs to the authorization immediately before it."];',
        f'  node [fontname="{_SANS}", color="{_LINE}", fontcolor="{_INK}", fontsize=11, shape=box, style="rounded"];',
        f'  edge [color="{_LINE}", arrowsize=0.6];',
        f'  start [label=<<FONT FACE="{_MONO}"><B>{_html(grammar.root)}<BR/>{_html(command.name)}</B></FONT>>, '
        f'style="filled,rounded", fillcolor="{_INK}", fontcolor="white"];',
        '  options [shape=plain, label=<<TABLE BORDER="1" STYLE="ROUNDED,DASHED" CELLBORDER="0" CELLSPACING="3" CELLPADDING="4">',
        f'      <TR><TD COLSPAN="3" BGCOLOR="{_COMMAND_FILL}"><B>Options in any order</B></TD></TR>',
        *rows,
        '    </TABLE>>];',
        f'  sources [label=<<I>{_html(" ".join(tokens(sources)))}</I><BR/><FONT POINT-SIZE="10">one or more</FONT>>];',
        f'  end [shape=circle, label="", style=filled, fillcolor="{_INK}", width=0.10, fixedsize=true];',
        '  start -> options -> sources -> end;',
        '  start -> sources [constraint=false];',
        "}", "",
    ])


_RENDER_MARKER = "<!-- project config render "


def _stamp_svg(dot: str, rendering: str) -> str:
    """Bind the complete renderer output to its source without depending on the Graphviz version."""
    digest = hashlib.sha256((dot + "\0" + rendering).encode()).hexdigest()
    return f"{rendering}{_RENDER_MARKER}{digest} -->\n"


def stale(grammar: Grammar, dot_text: str | None, svg_text: str | None) -> list[str]:
    """Name each missing or changed file. The generator stamps the SVG after rendering.

    Check the DOT against the grammar. Check the SVG checksum against its
    complete text and the expected DOT, even when the source file is missing.
    """
    return _differences(diagram(grammar), dot_text, svg_text, DOT_NAME, SVG_NAME)


def _differences(expected: str, dot_text: str | None, svg_text: str | None, dot_name: str, svg_name: str) -> list[str]:
    findings = []
    if dot_text != expected:
        findings.append(f"{dot_name} differs from the grammar.")
    rendering, marker, _ = (svg_text or "").rpartition(_RENDER_MARKER)
    if not marker or svg_text != _stamp_svg(expected, rendering):
        findings.append(f"{svg_name} differs from the rendering of the current grammar.")
    return findings


@dataclass(frozen=True)
class _Options:
    dot: Path
    svg: Path
    renderer: str
    source: str
    switch: str


def _check(options: _Options) -> int:
    def read(path: Path) -> str | None:
        try:
            return path.read_text(encoding="utf-8")
        except (FileNotFoundError, UnicodeDecodeError):
            return None

    findings = _differences(options.source, read(options.dot), read(options.svg), options.dot.name, options.svg.name)
    for message in _check_messages(findings, options.switch):
        print(message, file=sys.stderr)
    return int(bool(findings))


def _check_messages(findings: list[str], switch: str) -> list[str]:
    if not findings:
        return []
    return [*findings, f"Run 'python scripts/config_syntax_diagram.py{switch}' in devcapsule-src with Graphviz. "
            "Then commit both files."]


def _render(options: _Options) -> int:
    dot = options.source
    try:
        # Keep the new image in memory until Graphviz exits successfully.
        result = subprocess.run([options.renderer, "-Tsvg"], input=dot, encoding="utf-8",
                                stdout=subprocess.PIPE, check=True)
    except OSError as error:
        print(f"Cannot start Graphviz: {error}", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as error:
        print(f"Graphviz ended with exit status {error.returncode}.", file=sys.stderr)
        return 1
    options.dot.write_text(dot, encoding="utf-8")
    options.svg.write_text(_stamp_svg(dot, result.stdout), encoding="utf-8")
    print(f"Wrote {options.dot} and {options.svg}.")
    return 0


def main() -> int:
    """Run the requested operation on the reference directory selected at the command line."""
    parser = argparse.ArgumentParser(description="Draw the project config syntax with Graphviz.")
    parser.add_argument("--check", dest="operation", action="store_const", const=_check, default=_render,
                        help="Check both files without running Graphviz or writing files.")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[2] / "docs" / "reference",
                        help="Directory for the DOT and SVG files (default: docs/reference).")
    parser.add_argument("--dot", default="dot", help="Graphviz executable (default: dot on PATH).")
    parser.add_argument("--wrap", action="store_true", help="Draw or check project wrap instead of project config.")
    arguments = parser.parse_args()
    try:
        for grammar in ((WRAP,) if arguments.wrap else (CONFIG, ADVANCED)):
            validate(grammar)
    except Mismatch as error:
        print(error, file=sys.stderr)
        return 1
    if arguments.wrap:
        options = _Options(arguments.output / "project-wrap-syntax.dot", arguments.output / "project-wrap-syntax.svg",
                           arguments.dot, wrap_diagram(WRAP), " --wrap")
    else:
        options = _Options(arguments.output / DOT_NAME, arguments.output / SVG_NAME, arguments.dot, diagram(CONFIG), "")
    return arguments.operation(options)


if __name__ == "__main__":
    raise SystemExit(main())
