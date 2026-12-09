# Grammar for the whole command line, and a railroad diagram in the docs whose blocks link to the grammar's reference page

From: the product owner with Claude Code (Claude Fable 5.2), 2026-12-09, after slice 3 of the grammar experiment (PR #96).

Give the documentation an HTML page that presents the command line's grammar as a railroad diagram. Each block of the diagram is a link to the matching anchor in the full grammar documentation page. Create that page if it does not exist. Behind both stands the same data: the `Grammar` values of `devcapsule.cli_grammar` that the launcher already parses with.

Why it could be worth doing:

- **One source for parser, help, drawing and reference.** `project config` is parsed from `CONFIG` and `ADVANCED`, and its help is computed from them. `docs/reference/cli.md` still carries tables written by hand, and the committed `project-config-syntax.svg` draws `CONFIG` alone. A reference page and a diagram that are computed from the grammar cannot disagree with the program.
- **A reader goes from the shape to the meaning in one click.** Today the SVG is an image: a reader who sees `--recommended` or `ACCESS` must search the tables below it. A linked block answers what the word means, which values it takes and who it affects.
- **The owner sees what is left.** A diagram of every command that has a grammar shows, by what it omits, which commands still use `argparse`.

## 1. The grammar documentation page

One page, generated from the `Grammar` values, with a stable anchor for each command, each use of a command, each option and each kind of argument (`NAME`, `ACCESS`, `CAPABILITY`, ...). Each entry gives the usage line, the summary, the valid values or where they come from, the scope (checkout or project), and the refusals with their sentences. A check in the build gate fails when the committed page differs from the grammar, as `config_syntax_diagram.py --check` does for the drawing. Decide whether this page replaces the `project config` tables of `docs/reference/cli.md` or stands beside them.

## 2. The railroad diagram page

An HTML page that shows the diagram with each block as a link to its anchor of part 1. Graphviz writes a link from a node's `URL` attribute into the SVG, so the present script can carry it; the SVG must then be embedded inline or as an object, because a browser does not follow links in an SVG shown by `<img>`. `cli.md` shows it by an image link today. Draw `ADVANCED` too, as its own drawing or as sections the reader can open.

## 3. The rest of the command line in the grammar

`project config` is the only group in a grammar. `project run`, `project init`, `home`, `runtime`, `workflow` and the console wrappers use `argparse`. `project run` needs repeatable options, carrier options of two or three tokens and suppressed help in `cli_grammar`, which PR #97 named. One `Grammar` value with a visibility on its sections, in place of `CONFIG` and `ADVANCED`, was proposed there too. Parts 1 and 2 are useful for `project config` alone and do not wait for this part.

## Not Checked

- Whether the documentation website's build keeps links inside an inline SVG, and how it resolves relative anchors.
- Whether a drawing of every command stays readable as one picture, or needs one page per group.
- Whether a railroad-diagram library would serve better than Graphviz for a linked, responsive drawing.
