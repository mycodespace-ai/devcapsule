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
from dataclasses import dataclass, field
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
        "set memory SIZE --recommended [--because REASON] [--preview]",
        "set cpus COUNT --recommended [--because REASON] [--preview]",
        "set memory|cpus none --recommended [--preview]",
        "forget NAME",
        "forget ide|memory|cpus|ACCESS --recommended [--preview]",
    )),
    Section("Software", (
        "ide IDE [--unverified]",
        "ide IDE --recommended [--because REASON] [--preview]",
        "ide none --recommended [--preview]",
        "add CAPABILITY... [--unverified]",
        "add REQUIREMENT... --required [--because REASON] [--unverified] [--preview]",
        "add CAPABILITY... --offered [--because REASON] [--unverified] [--preview]",
        "remove CAPABILITY... [--unverified]",
        "remove CAPABILITY... --required|--offered [--unverified] [--preview]",
        "use CAPABILITY COMPONENT|default [--unverified]",
        "use CAPABILITY COMPONENT|default --recommended [--preview]",
    )),
    Section("Host access, with security implications", (
        "authorize NAME VALUE",
        "authorize ACCESS GRANT --recommended --because REASON [--preview]",
        "authorize ACCESS none --recommended [--preview]",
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
    # Keep ordinary optional arguments compact. Draw both routes when omission
    # changes the end mark, so a preview can never reach an orange end.
    if drawing and all(word not in (*PROJECT_OPTIONS, "--preview") for choice in choices for word in choice.split()):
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


def edits_the_project(line: Sequence[str]) -> bool:
    """Whether a successful invocation writes in project scope."""
    return "--preview" not in line and any(word in PROJECT_OPTIONS for word in line)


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


def _node_line(ident: str, token: str, *, command: bool) -> str:
    """Draw typed text in bold and supplied arguments in italics, even in a mixed box."""
    styles = ["filled"]
    if not _is_value(_words(token)[0]):
        styles.append("rounded")
    if token.startswith("["):
        styles.append("dashed")
    attributes = [f"label=<{_label(token)}>", f'style="{",".join(styles)}"']
    if command:
        attributes += [f'color="{_COMMAND_LINE}"', f'fillcolor="{_COMMAND_FILL}"']
    return f"    {ident} [{', '.join(attributes)}];"


def _end_line(ident: str, project: bool) -> str:
    color = _PROJECT_LINE if project else _INK
    return (f'    {ident} [shape=circle, label="", width=0.1, height=0.1, fixedsize=true, '
            f'style=filled, color="{color}", fillcolor="{color}"];')


def _legend() -> str:
    """The key under the drawing, as one HTML-like table."""
    word = f'<FONT FACE="{_MONO}"><B>word</B></FONT>'
    box = 'BORDER="1" CELLPADDING="4"'
    rows = (
        (f'<TD {box} STYLE="ROUNDED">{word}</TD>', "Type bold words as shown."),
        (f'<TD {box}><I>NAME</I></TD>', "Supply italic values. An ellipsis means one or more."),
        ("<TD><I>ACCESS</I></TD>", "One of network, docker-daemon, development-sudo or host-browser."),
        ("<TD><I>REQUIREMENT</I></TD>", "A capability name, optionally with &gt;=VERSION in the same argument."),
        (f'<TD {box} STYLE="DASHED">[ ... ]</TD>', "Include or omit the bracketed contents."),
        ("<TD>&#9679;</TD>", "End of command. See and --preview write nothing. Other black ends use checkout scope."),
        (f'<TD><FONT COLOR="{_PROJECT_LINE}">&#9679;</FONT></TD>', "End of command. Write the project&#39;s shared files."),
    )
    body = "\n".join(f'      <TR>{sample}<TD ALIGN="LEFT">{text}</TD></TR>' for sample, text in rows)
    return f'<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="5" CELLPADDING="2">\n{body}\n    </TABLE>'


@dataclass
class _Branch:
    children: dict[str, _Branch] = field(default_factory=dict)
    end: bool | None = None  # None until a command can end here. True for a project write.


def _tracks(section: Section) -> _Branch:
    """Insert each path in a tree. Equal prefixes share their boxes."""
    root = _Branch()
    for synopsis in section.synopses:
        parts = [_choices(token, drawing=True) for token in _tokens(synopsis)]
        for labels in product(*parts):
            branch = root
            for label in labels:
                if label:
                    branch = branch.children.setdefault(label, _Branch())
            branch.end = edits_the_project(" ".join(labels).split())
    return root


def _track(command: str, track: _Branch, prefix: str) -> tuple[str, list[str]]:
    """Build one command from its ends inward. Equal labels may join if their exits match."""
    nodes: dict[tuple[str, tuple[str, ...]], str] = {}
    statements: list[str] = []
    ends: dict[bool, str] = {}

    def declare(label: str, branch: _Branch, *, first: bool = False) -> str:
        exits = [declare(word, child) for word, child in branch.children.items()]
        if branch.end is not None:
            if branch.end not in ends:
                end = ends[branch.end] = prefix + ("_write" if branch.end else "_end")
                statements.append(_end_line(end, branch.end))
            exits.append(ends[branch.end])
        key = (label, tuple(exits))
        if key not in nodes:
            ident = nodes[key] = f"{prefix}_{len(nodes)}"
            statements.append(_node_line(ident, label, command=first))
            statements.extend(f"    {ident} -> {target};" for target in exits)
        return nodes[key]

    start = declare(command, track, first=True)
    return start, statements


def _body(sections: Sequence[Section]) -> Iterator[str]:
    """Draw each section's prefix tree. Merge boxes only when all their exits agree."""
    root = "<BR/>".join(ROOT.split())
    yield (f'  root [label=<<FONT FACE="{_MONO}"><B>{root}</B></FONT>>, style="rounded,filled", '
           f'fillcolor="{_INK}", color="{_INK}", fontcolor="white"];')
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
        tracks = _tracks(section)
        for number, (command, track) in enumerate(reversed(tracks.children.items())):
            prefix = f"s{index}_c{number}"
            start, statements = _track(command, track, prefix)
            starts.append(start)
            yield ""
            yield "    // " + command
            yield f"    subgraph cluster_{prefix} {{"
            yield '      label=""; style=invis; margin=2;'
            for statement in statements:
                yield "  " + statement
            yield "    }"
        yield "  }"
    yield ""
    for target in starts:
        yield f"  root -> {target};"


def diagram(sections: Sequence[Section]) -> str:
    """Return deterministic DOT. Its graph comment identifies the source in a Graphviz rendering."""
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
    return f'{opening}\n  graph [comment="{comment}"];\n{rest}\n'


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
