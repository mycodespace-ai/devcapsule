"""Draw the syntax of ``devcapsule project config`` as a Graphviz diagram.

The grammar is written here once, in ``SYNTAX``, as the synopses the help
prints. ``diagram`` turns a grammar into DOT text. ``main`` writes that text
beside the command-line reference and has Graphviz render it to SVG, or, with
``--check``, says whether the committed files are still what the grammar gives.
``tests/unit/scripts/test_config_syntax_diagram.py`` holds every synopsis to
the program's own parsers, so the drawing cannot show a command the program
refuses to parse or leave out an option it declares.

A synopsis is read word by word:

- a lowercase word or an option is typed as shown;
- an uppercase word is a value the user supplies, and ``NAME...`` is one or
  more of them;
- ``[ ... ]`` is optional;
- ``A|B`` is one of the two, and the path joins again after it.

Synopses that begin alike share their first nodes, so each command is one
track that branches where its uses differ. Every path from the root to an end
mark is a command line.

Public names: the grammar ``SYNTAX`` and its ``Section``; ``ROOT``, the words
every command line begins with; ``PROJECT_OPTIONS``; the file names
``DOT_NAME`` and ``SVG_NAME``; and the operations ``command_lines``,
``edits_the_project``, ``diagram``, ``stale`` and ``main``.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from html import escape
from itertools import product
from pathlib import Path

__all__ = [
    "DOT_NAME", "PROJECT_OPTIONS", "ROOT", "SVG_NAME", "SYNTAX", "Section",
    "command_lines", "diagram", "edits_the_project", "main", "stale",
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
        "set NAME VALUE --recommended [--because REASON] [--preview]",
        "forget NAME",
        "forget NAME --recommended [--preview]",
    )),
    Section("Software", (
        "ide IDE [--unverified]",
        "ide IDE --recommended [--because REASON] [--preview]",
        "add CAPABILITY... [--unverified]",
        "add CAPABILITY... --required|--offered [--because REASON] [--preview] [--unverified]",
        "remove CAPABILITY... [--unverified]",
        "remove CAPABILITY... --required|--offered [--preview] [--unverified]",
        "use CAPABILITY COMPONENT|default [--unverified]",
        "use CAPABILITY COMPONENT|default --recommended [--preview]",
    )),
    Section("Host access, with security implications", (
        "authorize NAME VALUE",
        "authorize NAME VALUE --recommended --because REASON [--preview]",
        "authorize --all-recommended",
        "deny NAME",
        "bind NAME PROVIDER:VALUE",
    ), caution=True),
)
"""The eleven commands of the ordinary help, under its four purposes."""

PROJECT_OPTIONS = ("--required", "--offered", "--recommended")
"""With one of these a command edits the project's shared files, for everyone, and not this checkout."""

ROOT = "devcapsule project config"
"""The words every command line of the grammar begins with, and the name of the drawing's first node."""
DOT_NAME = "project-config-syntax.dot"
SVG_NAME = "project-config-syntax.svg"

_SANS = "Helvetica,Arial,sans-serif"
_MONO = "DejaVu Sans Mono,Menlo,Consolas,monospace"
_INK = "#1f2937"
_LINE = "#64748b"
_PROJECT_INK = "#9a3412"
_PROJECT_LINE = "#c2410c"
_PROJECT_FILL = "#ffedd5"
_COMMAND_LINE = "#4338ca"
_COMMAND_FILL = "#e0e7ff"
_SECTION_LINE = "#cbd5e1"
_SECTION_FILL = "#f8fafc"
_CAUTION_LINE = "#b91c1c"
_CAUTION_FILL = "#fef2f2"


def _tokens(synopsis: str) -> list[str]:
    """The parts of a synopsis: an optional part ``[ ... ]`` whole, and an option together with its value."""
    tokens: list[str] = []
    for word in re.findall(r"\[[^\]]*\]|\S+", synopsis):
        if tokens and _is_value(word) and tokens[-1].startswith("--") and not re.search(r"[| ]", tokens[-1]):
            tokens[-1] = f"{tokens[-1]} {word}"
        else:
            tokens.append(word)
    return tokens


def _is_value(word: str) -> bool:
    """Whether the user supplies this word: it begins in upper case."""
    return word[:1].isupper()


def _choices(token: str) -> list[list[str]]:
    """The words one part of a synopsis may put on a command line, one list for each way to take it."""
    if token.startswith("["):
        return [[], _words(token)]
    choices = []
    for alternative in token.split("|"):
        words = alternative.removesuffix("...").split()
        choices.append(words * 2 if alternative.endswith("...") else words)
    return choices


def command_lines(synopsis: str) -> tuple[tuple[str, ...], ...]:
    """Every command line a synopsis stands for, a value standing for itself.

    An optional part is once absent and once present, an alternative is taken
    each way, and a repeated value is given twice.
    """
    taken = product(*(_choices(token) for token in _tokens(synopsis)))
    return tuple(tuple(word for words in combination for word in words) for combination in taken)


def edits_the_project(line: Sequence[str]) -> bool:
    """Whether a command line carries an option that sends the change to the project's shared files."""
    return any(word in PROJECT_OPTIONS for word in line)


def _words(token: str) -> list[str]:
    """The words of one part of a synopsis, without the brackets of an optional part."""
    return (token[1:-1] if token.startswith("[") else token).split()


def _label(token: str) -> str:
    """A part of a synopsis as an HTML-like label: typed words bold in a fixed-width face, values in italics."""
    text = " ".join(
        f"<I>{escape(word)}</I>" if _is_value(word) else f'<FONT FACE="{_MONO}"><B>{escape(word)}</B></FONT>'
        for word in _words(token)
    )
    return f"[ {text} ]" if token.startswith("[") else text


def _quoted(ident: str) -> str:
    """A node's name as a DOT string. A node is named by the command line that leads to it."""
    return '"' + ident.replace('"', r"\"") + '"'


def _node_line(ident: str, token: str, *, command: bool, project: bool) -> str:
    """One part of a synopsis as a node: rounded when typed, dashed when optional, colored by what it changes."""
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
    return f"    {_quoted(ident)} [{', '.join(attributes)}];"


def _point_line(ident: str, project: bool, *, end: bool) -> str:
    """A mark without a label: the end of a command line, or the point where alternatives join."""
    color = _PROJECT_LINE if project else _INK if end else _LINE
    size = "0.1" if end else "0.02"
    return (f'    {_quoted(ident)} [shape=circle, label="", width={size}, height={size}, fixedsize=true, '
            f'style=filled, color="{color}", fillcolor="{color}"];')


def _legend() -> str:
    """The key under the drawing, as one HTML-like table."""
    word = f'<FONT FACE="{_MONO}"><B>word</B></FONT>'
    option = f'<FONT COLOR="{_PROJECT_INK}" FACE="{_MONO}"><B>--option</B></FONT>'
    box = 'BORDER="1" CELLPADDING="4"'
    rows = (
        (f'<TD {box} STYLE="ROUNDED" COLOR="{_LINE}">{word}</TD>', "Type it as shown."),
        (f'<TD {box} COLOR="{_LINE}"><I>NAME</I></TD>', "You supply it. <I>NAME...</I> is one or more."),
        (f'<TD {box} STYLE="ROUNDED,DASHED" COLOR="{_LINE}">[ ... ]</TD>', "Optional."),
        ("<TD>&#9679;</TD>", "The command line is complete."),
        (f'<TD {box} STYLE="ROUNDED" BGCOLOR="{_PROJECT_FILL}" COLOR="{_PROJECT_LINE}">{option}</TD>',
         "For everyone on the project: the change is written to its shared files."),
        ("<TD></TD>",
         "Without such an option, a command changes this checkout only. The commands under See change nothing."),
    )
    body = "".join(f'<TR>{sample}<TD ALIGN="LEFT">{text}</TD></TR>' for sample, text in rows)
    return f'<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="5" CELLPADDING="2">{body}</TABLE>'


def _body(sections: Sequence[Section]) -> Iterator[str]:
    """The statements of the graph after its defaults: the root, the nodes of each section, then the edges."""
    declared: set[str] = set()
    members: list[list[str]] = []
    edges: dict[tuple[str, str], tuple[bool, bool]] = {}

    def connect(sources: Sequence[str], target: str, project: bool, *, arrow: bool = True) -> None:
        for source in sources:
            edges.setdefault((source, target), (project, arrow))

    for section in sections:
        lines: list[str] = []
        members.append(lines)

        def declare(ident: str, line: str) -> None:
            if ident not in declared:
                declared.add(ident)
                lines.append(line)

        for synopsis in section.synopses:
            frontier = [ROOT]
            path: list[str] = []
            project = False
            for token in _tokens(synopsis):
                alternatives = [token] if token.startswith("[") else token.split("|")
                project = project or any(alternative in PROJECT_OPTIONS for alternative in alternatives)
                reached = [" ".join([*path, alternative]) for alternative in alternatives]
                for ident, alternative in zip(reached, alternatives):
                    declare(ident, _node_line(ident, alternative, command=not path, project=project))
                    connect(frontier, ident, project)
                path.append(token)
                if len(reached) > 1:
                    join = f"{' '.join(path)} (join)"
                    declare(join, _point_line(join, project, end=False))
                    connect(reached, join, project, arrow=False)
                    reached = [join]
                frontier = reached
            end = f"{' '.join(path)} (end)"
            declare(end, _point_line(end, project, end=True))
            connect(frontier, end, project)

    root = "<BR/>".join(escape(word) for word in ROOT.split())
    yield (f'  {_quoted(ROOT)} [label=<<FONT FACE="{_MONO}"><B>{root}</B></FONT>>, style="rounded,filled", '
           f'fillcolor="{_INK}", color="{_INK}", fontcolor="white"];')
    for index, (section, lines) in enumerate(zip(sections, members)):
        line, fill, ink = (
            (_CAUTION_LINE, _CAUTION_FILL, _CAUTION_LINE) if section.caution else (_SECTION_LINE, _SECTION_FILL, _INK)
        )
        yield f"  subgraph cluster_{index} {{"
        yield (f'    label=<<B>{escape(section.title)}</B>>; labelloc=t; labeljust=l; style="rounded,filled"; '
               f'color="{line}"; fillcolor="{fill}"; fontcolor="{ink}";')
        # Graphviz stacks the nodes of a left-to-right cluster from the bottom up, in the order they are
        # declared. Declared last first, the commands read from the top in the order of the help.
        yield from reversed(lines)
        yield "  }"
    for (source, target), (project, arrow) in edges.items():
        attributes = [f'color="{_PROJECT_LINE}"'] if project else []
        if not arrow:
            attributes.append("arrowhead=none")
        suffix = f" [{', '.join(attributes)}]" if attributes else ""
        yield f"  {_quoted(source)} -> {_quoted(target)}{suffix};"


def _fingerprinted(sections: Sequence[Section]) -> tuple[str, str]:
    """The DOT text of a grammar, and the comment in it that names the fingerprint of the rest of the text."""
    opening = "digraph project_config {"
    rest = "\n".join([
        f'  graph [rankdir=LR, ranksep=0.3, nodesep=0.14, pad=0.2, bgcolor=white, fontname="{_SANS}", '
        f"fontsize=11, labelloc=b, labeljust=l, label=<{_legend()}>];",
        f'  node [shape=box, fontname="{_SANS}", fontsize=11, height=0.28, margin="0.1,0.04", '
        f'color="{_LINE}", fillcolor=white, fontcolor="{_INK}"];',
        f'  edge [color="{_LINE}", arrowsize=0.55];',
        *_body(sections),
        "}",
    ])
    fingerprint = hashlib.sha256(f"{opening}\n{rest}".encode()).hexdigest()[:16]
    comment = f"project config syntax, source {fingerprint}"
    return f'{opening}\n  graph [comment="{comment}"];\n{rest}\n', comment


def diagram(sections: Sequence[Section]) -> str:
    """The grammar as DOT text: one track per command, joined where synopses begin alike.

    The text is a function of the grammar alone. Its ``comment`` holds a
    fingerprint of the rest of the text; Graphviz copies the comment into what
    it renders, so an image says which source it was rendered from.
    """
    return _fingerprinted(sections)[0]


def stale(sections: Sequence[Section], dot_text: str | None, svg_text: str | None) -> list[str]:
    """What is out of date in the two files, each finding one sentence that begins with the file's name.

    Empty when both are current. ``None`` stands for a file that does not exist.
    """
    expected, comment = _fingerprinted(sections)
    findings = []
    if dot_text != expected:
        findings.append(f"{DOT_NAME} is not what the grammar gives.")
    if svg_text is None or comment not in svg_text:
        findings.append(f"{SVG_NAME} was not rendered from the present {DOT_NAME}.")
    return findings


def _read(path: Path) -> str | None:
    return path.read_text(encoding="utf-8") if path.is_file() else None


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--check", action="store_true",
                        help="Write nothing; exit 1 when the committed files are not what the grammar gives.")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[2] / "docs" / "reference",
                        help="The directory of the two files; default: docs/reference of this repository.")
    parser.add_argument("--dot", default="dot", help="The Graphviz 'dot' program; default: the one on PATH.")
    arguments = parser.parse_args(argv)
    dot_path, svg_path = arguments.output / DOT_NAME, arguments.output / SVG_NAME
    if arguments.check:
        findings = stale(SYNTAX, _read(dot_path), _read(svg_path))
        for finding in findings:
            print(finding, file=sys.stderr)
        if findings:
            print("Run 'python scripts/config_syntax_diagram.py' in devcapsule-src, with Graphviz installed, "
                  "and commit both files.", file=sys.stderr)
        return 1 if findings else 0
    program = shutil.which(arguments.dot)
    if program is None:
        print(f"Graphviz is needed to render the diagram: {arguments.dot!r} was not found.", file=sys.stderr)
        return 1
    dot_path.write_text(diagram(SYNTAX), encoding="utf-8")
    rendered = subprocess.run([program, "-Tsvg", str(dot_path), "-o", str(svg_path)], check=False)
    if rendered.returncode != 0:
        print(f"Graphviz ended with exit status {rendered.returncode}: {svg_path} is not current.", file=sys.stderr)
        return 1
    print(f"Wrote {dot_path} and {svg_path}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
