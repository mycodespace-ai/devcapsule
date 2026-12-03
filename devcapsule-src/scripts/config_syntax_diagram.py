"""Draw the ordinary ``devcapsule project config`` commands with Graphviz.

SYNTAX groups synopses by purpose. Spaces separate words, brackets enclose
an optional group, and a vertical bar separates alternatives within a word.
Uppercase words stand for arguments. An ellipsis repeats the preceding value.
The reference tables give the valid names and values for each scope.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from html import escape
from itertools import product
from pathlib import Path

__all__ = [
    "DOT_NAME", "PROJECT_OPTIONS", "ROOT", "SVG_NAME", "SYNTAX", "Section",
    "command_lines", "diagram", "in_project_scope", "main", "stale",
]


@dataclass(frozen=True)
class Section:
    """One purpose of the help and the synopses under it; ``caution`` marks the one with security implications."""

    title: str
    synopses: tuple[str, ...]
    caution: bool = False


SYNTAX: tuple[Section, ...] = (
    Section("See", (
        "show [--json]",
        "show --choices [NAME]",
        "check [--json] [--manifest MANIFEST] [--lock LOCK]",
    )),
    Section("Settings", (
        "set NAME VALUE",
        "set memory|cpus VALUE --recommended [--because REASON] [--preview]",
        "forget NAME",
        "forget ide|memory|cpus|ACCESS --recommended [--preview]",
    )),
    Section("Software", (
        "ide IDE [--unverified]",
        "ide IDE --recommended [--because REASON] [--preview]",
        "add CAPABILITY... [--unverified]",
        "add CAPABILITY... --required|--offered [--because REASON] [--unverified] [--preview]",
        "remove CAPABILITY... [--unverified]",
        "remove CAPABILITY... --required|--offered [--unverified] [--preview]",
        "use CAPABILITY COMPONENT|default [--unverified]",
        "use CAPABILITY COMPONENT|default --recommended [--preview]",
    )),
    Section("Host access, with security implications", (
        "authorize NAME VALUE",
        "authorize ACCESS VALUE --recommended --because REASON [--preview]",
        "authorize --all-recommended",
        "deny NAME",
        "bind NAME PROVIDER:VALUE",
    ), caution=True),
)
"""The eleven commands of the ordinary help, under its four purposes."""

PROJECT_OPTIONS = ("--required", "--offered", "--recommended")
"""These options select project scope. A preview in that scope writes nothing."""

ROOT = "devcapsule project config"
"""The words every command line of the grammar begins with."""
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


def _tokens(synopsis: str) -> list[str]:
    """Keep bracketed groups intact and pair a required option with its argument."""
    tokens: list[str] = []
    for word in re.findall(r"\[[^\]]+\]|\S+", synopsis):
        if (tokens and _is_value(word) and " " not in tokens[-1]
                and all(part.startswith("--") for part in tokens[-1].split("|"))):
            tokens[-1] += " " + word
        else:
            tokens.append(word)
    return tokens


def _is_value(word: str) -> bool:
    return word[:1].isupper()


def _choices(token: str, *, drawing: bool) -> list[str]:
    """Expand alternatives within each word. Omission applies to the whole group."""
    optional = token.startswith("[")
    choices = [" ".join(words) for words in product(*(word.split("|") for word in _words(token)))]
    if not optional:
        return choices
    if drawing:
        return [f"[{choice}]" for choice in choices]
    return ["", *choices]


def command_lines(synopsis: str) -> tuple[tuple[str, ...], ...]:
    """Give one example per combination, with repeated arguments represented twice."""
    lines = []
    for choices in product(*(_choices(token, drawing=False) for token in _tokens(synopsis))):
        words = []
        for word in " ".join(choices).split():
            words.extend([word[:-3], word[:-3]] if word.endswith("...") else [word])
        lines.append(tuple(words))
    return tuple(lines)


def in_project_scope(line: Sequence[str]) -> bool:
    """Whether a command line in the diagram carries a project scope option."""
    return any(word in PROJECT_OPTIONS for word in line)


def _words(token: str) -> list[str]:
    """The words of one part of a synopsis, without the brackets of an optional part."""
    return (token[1:-1] if token.startswith("[") else token).split()


def _html(text: str) -> str:
    """Quote markup and protect literal backslashes from Graphviz label substitutions."""
    return escape(text).replace("\\", "\\\\")


def _label(token: str) -> str:
    """A part of a synopsis as an HTML-like label: typed words bold in a fixed-width face, values in italics."""
    text = " ".join(
        f"<I>{_html(word)}</I>" if _is_value(word) else f'<FONT FACE="{_MONO}"><B>{_html(word)}</B></FONT>'
        for word in _words(token)
    )
    return f"[ {text} ]" if token.startswith("[") else text


def _node_line(ident: str, token: str, *, project: bool, command: bool = False) -> str:
    """Draw typed text in bold and supplied arguments in italics, even in a mixed box."""
    styles = ["filled"]
    if not _is_value(_words(token)[0]):
        styles.append("rounded")
    if token.startswith("["):
        styles.append("dashed")
    attributes = [f"label=<{_label(token)}>", f'style="{",".join(styles)}"']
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


def _track(start: str, path: str, synopses: list[list[str]], used: set[str]) -> Iterator[str]:
    """Draw each use from its command outward. Only a common prefix reuses a position."""
    positions: dict[tuple[str, ...], tuple[str, bool]] = {(): (start, False)}
    # Graphviz stacks siblings bottom-up. Put the first use and first alternative on top.
    for tokens in reversed(synopses):
        prefix: tuple[str, ...] = ()
        source, project = positions[prefix]
        for token in tokens:
            parent_path = " ".join((path, *prefix))
            prefix += (token,)
            if prefix not in positions:
                choices = _choices(token, drawing=True)
                project = project or all(in_project_scope(_words(choice)) for choice in choices)
                boxes = []
                for choice in reversed(choices):
                    box = _node_id(f"{parent_path} {choice}", used)
                    yield _node_line(box, choice, project=project)
                    yield _edge(source, box, project)
                    boxes.append(box)
                target = boxes[0]
                if len(boxes) > 1:
                    target = _node_id(f"{parent_path} {token} (join)", used)
                    yield _mark(target, project, join=True)
                    for box in boxes:
                        yield _edge(box, target, project, join=True)
                positions[prefix] = target, project
            source, project = positions[prefix]
        end = _node_id(" ".join((path, *prefix, "(end)")), used)
        yield _mark(end, project)
        yield _edge(source, end, project)


def _body(sections: Sequence[Section]) -> Iterator[str]:
    """Keep the tracks of each command together within their purpose."""
    root = "<BR/>".join(ROOT.split())
    yield (f'  {_quoted(ROOT)} [label=<<FONT FACE="{_MONO}"><B>{root}</B></FONT>>, style="rounded,filled", '
           f'fillcolor="{_INK}", color="{_INK}", fontcolor="white"];')
    used = {ROOT}
    starts: list[str] = []
    for index, section in enumerate(sections):
        line, fill, ink = (
            (_CAUTION_LINE, _CAUTION_FILL, _CAUTION_LINE) if section.caution else (_SECTION_LINE, _SECTION_FILL, _INK)
        )
        yield f"  subgraph cluster_{index} {{"
        yield (f'    label=<<B>{_html(section.title)}</B>>; labelloc=t; labeljust=l; style="rounded,filled"; '
               f'color="{line}"; fillcolor="{fill}"; fontcolor="{ink}";')

        # A cluster per command keeps its branches together. Graphviz stacks these
        # tracks from the bottom up, so declare the last command first.
        tracks: dict[str, list[list[str]]] = {}
        for synopsis in section.synopses:
            command, *tokens = _tokens(synopsis)
            tracks.setdefault(command, []).append(tokens)
        for number, (command, synopses) in enumerate(reversed(tracks.items())):
            path = f"{section.title}: {command}"
            start = _node_id(path, used)
            starts.append(start)
            yield ""
            yield f"    subgraph cluster_s{index}_c{number} {{"
            yield '      label=""; style=invis; margin=2;'
            yield "  " + _node_line(start, command, command=True, project=False)
            for statement in _track(start, path, synopses, used):
                yield "  " + statement
            yield "    }"
        yield "  }"
    yield ""
    for target in starts:
        yield f"  {_quoted(ROOT)} -> {target}:w;"


def diagram(sections: Sequence[Section]) -> str:
    """Return the grammar as readable DOT, with one track for each use."""
    return "\n".join([
        "digraph project_config {",
        f'  graph [rankdir=LR, ranksep=0.3, nodesep=0.14, pad=0.2, bgcolor=white, fontname="{_SANS}", '
        f"fontsize=11, labelloc=b, labeljust=l, label=<{_legend()}>];",
        f'  node [shape=box, fontname="{_SANS}", fontsize=11, height=0.28, margin="0.1,0.04", '
        f'color="{_LINE}", fillcolor=white, fontcolor="{_INK}"];',
        f'  edge [color="{_LINE}", arrowsize=0.55];',
        *_body(sections),
        "}", "",
    ])


_RENDER_MARKER = "<!-- project config render "


def _stamp_svg(dot: str, rendering: str) -> str:
    """Bind the complete renderer output to its source without depending on the Graphviz version."""
    digest = hashlib.sha256((dot + "\0" + rendering).encode()).hexdigest()
    return f"{rendering}{_RENDER_MARKER}{digest} -->\n"


def stale(sections: Sequence[Section], dot_text: str | None, svg_text: str | None) -> list[str]:
    """Name each missing or changed file. The generator stamps the SVG after rendering.

    Check the DOT against the grammar. Check the SVG checksum against its
    complete text and the expected DOT, even when the source file is missing.
    """
    expected = diagram(sections)
    findings = []
    if dot_text != expected:
        findings.append(f"{DOT_NAME} differs from the grammar.")
    rendering, marker, _ = (svg_text or "").rpartition(_RENDER_MARKER)
    if not marker or svg_text != _stamp_svg(expected, rendering):
        findings.append(f"{SVG_NAME} differs from the rendering of the current grammar.")
    return findings


@dataclass(frozen=True)
class _Options:
    dot: Path
    svg: Path
    renderer: str


def _check(options: _Options) -> int:
    def read(path: Path) -> str | None:
        try:
            return path.read_text(encoding="utf-8")
        except (FileNotFoundError, UnicodeDecodeError):
            return None

    findings = stale(SYNTAX, read(options.dot), read(options.svg))
    for message in _check_messages(findings):
        print(message, file=sys.stderr)
    return int(bool(findings))


def _check_messages(findings: list[str]) -> list[str]:
    if not findings:
        return []
    return [*findings, "Run 'python scripts/config_syntax_diagram.py' in devcapsule-src with Graphviz. "
            "Then commit both files."]


def _render(options: _Options) -> int:
    dot = diagram(SYNTAX)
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
    arguments = parser.parse_args()
    options = _Options(arguments.output / DOT_NAME, arguments.output / SVG_NAME, arguments.dot)
    return arguments.operation(options)


if __name__ == "__main__":
    raise SystemExit(main())
