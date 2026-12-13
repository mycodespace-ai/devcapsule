---
description: "Pull requests #92 to #98 replaced seven copies of the `devcapsule project config` syntax with one typed Python grammar and moved its syntax checks from subprocesses to unit tests."
---
# One grammar instead of seven

The syntax of `devcapsule project config` used to live in seven places across our codebase, kept in sync by roughly 170 integration tests that started the CLI in a subprocess just to check that the copies agreed. On December 9, 2026, pull requests #92 to #98 replaced those copies with typed Python data and generated the parser, the `--help` output, the container permission check and the syntax diagram from it.

**TL;DR**

- Two grammar objects, `CONFIG` and `ADVANCED`, now drive argument parsing, `--help`, the check that blocks project-wide edits from inside a container, and the SVG syntax diagram. `commands/project.py` lost 414 lines and gained 140.
- Subprocess tests that only checked syntax or `--help` text, including 78 runs generated from the diagram, became in-memory unit tests. Across the status file's recorded runs (starting after the first PR's initial unit tests), unit passes went from 3,672 to 3,786 and integration time dropped from 211 s to 177 s, even with previously skipped Graphviz tests running.
- The product owner required the new parser to pass the existing test suite untouched before a separate, reviewed pull request deleted any redundant test.
- A second model reviewed each pull request, catching a broken command for clearing host-access recommendations, three coverage gaps left by the test removal, and two parser bugs in the advanced commands.
- Users will notice a few `project config` changes: `--help` pages list valid forms, duplicate flags are rejected, and `show --choices=NAME` must be written `show --choices NAME`.

## Why: seven places for one grammar

DevCapsule runs a project's development environment inside a container, which we call a *capsule*, started from the host by the `devcapsule` CLI. `devcapsule project config` sets options for one developer's git checkout (IDE, memory, host access, environment) or, with scope flags like `--recommended`, writes shared defaults and requirements committed for the whole team. Those flags have conditional rules: `set NAME VALUE` edits your checkout, while `--recommended` targets shared project files and unlocks `--because` and `--preview`.

After an earlier redesign of `project config` and its SVG railroad diagram (PRs #84 and #86), Antigravity (Gemini 4 Carbon) wrote a December 7 design note reviewing the tests and counted seven places where that syntax was written down:

1. `argparse` declarations in each subcommand's `configure()` method;
2. `if` statements in `run()` rejecting flag combinations `argparse` could not rule out;
3. grouped `--help` tables;
4. example command templates shown when a user queries available settings;
5. a classifier in the host launcher that blocks requests from a running capsule's web console when they would edit shared project files;
6. a duplicate of that classifier inside the web console package;
7. hand-written synopsis strings used to draw `docs/reference/project-config-syntax.svg`.

Python's `argparse` registers flags as a flat list; it cannot express separate branches where one flag unlocks two others. The rules had to live in `if` statements inside `run()`, and only a slow integration suite held the seven copies together. One test expanded the twenty drawn synopses into 78 command lines and ran each in a fresh Python subprocess against a temporary project directory. Because those cross-checks were marked `integration`, our pre-merge check (`nox -s build`) skipped them: if a flag changed in `project.py` and nobody touched the diagram script, `nox -s build` stayed green.

The design note proposed writing the grammar once as frozen dataclasses (`Arg`, `Flag`, `Seq`, `Alt`, `Opt`, `Scoped`, ...) and deriving the rest from them. On December 8 the owner approved that as an experiment for 0.3.1 under three rules: parse directly from the grammar, keep existing tests untouched as scaffolding until the new parser passed all of them, and delete redundant tests in a separate, reviewed pull request.

## What changed in the code

All of the code landed on December 9, 2026 in three incremental pull requests (which our workflow calls *slices*), each paired with a review pull request from a second agent, followed by a short design-idea PR:

| PR | What it did | Review |
|---|---|---|
| [#92](https://github.com/mycodespace-ai/devcapsule/pull/92) | Slice 1: `cli_grammar.py` (types, parser, help formatter), `config_grammar.py` (`CONFIG`, the 11 main subcommands), `GrammarCommand` in the CLI framework | [#93](https://github.com/mycodespace-ai/devcapsule/pull/93), 29 min |
| [#94](https://github.com/mycodespace-ai/devcapsule/pull/94) | Slice 2 (into #92): remove tests made redundant by the grammar; draw the syntax diagram directly from grammar values | [#95](https://github.com/mycodespace-ai/devcapsule/pull/95), 37 min |
| [#96](https://github.com/mycodespace-ai/devcapsule/pull/96) | Slice 3: `ADVANCED` (13 advanced subcommands, 7 older command aliases, and the hidden `capabilities` recovery command), plus a final commit removing 14 subprocess tests | [#97](https://github.com/mycodespace-ai/devcapsule/pull/97), 30 min (final test commit unreviewed, by owner direction) |
| [#98](https://github.com/mycodespace-ai/devcapsule/pull/98) | File an idea note for extending the grammar across the CLI and linking the railroad diagram to reference docs | none, by owner direction |

In [`config_grammar.py`](https://github.com/mycodespace-ai/devcapsule/blob/93ee6c1c/devcapsule-src/devcapsule/configuration/config_grammar.py), the definition of `config ide` is:

```python
_IDE = CommandSyntax("ide", (
    Track(Seq((Arg("ide", ("IDE",)), Opt(_UNVERIFIED))), "Choose the IDE the capsule starts."),
    Track(Seq((
        Arg("ide", ("IDE",)),
        Scoped(_recommended("this IDE"), Seq((Opt(_because()), Opt(_preview()))), (_SUGGESTION,)),
    ))),
), refusals=(_NOT_FOR_A_RECOMMENDATION,))
```

Each `Track` is one valid form of the command: one path in the diagram and one line under `forms:` in `--help`. The first sets an IDE for the local checkout and allows `--unverified`. The second recommends an IDE for the project; `Scoped` marks it as a shared-file edit (coloring it orange in the diagram and blocking it in the web console) and restricts `--because` and `--preview` to that branch. Passing both `--recommended` and `--unverified` triggers `_NOT_FOR_A_RECOMMENDATION` with a specific message. Before, those rules were split across `configure()`, two guard helpers, a help table, a console constant and a string in the diagram script.

Measured from the base of #92 to the merge of #98 ([`93ee6c1c`](https://github.com/mycodespace-ai/devcapsule/commit/93ee6c1c)), the non-test files changed like this:

| File | Added | Removed |
|---|---:|---:|
| `devcapsule/cli_grammar.py` (new) | 692 | 0 |
| `devcapsule/configuration/config_grammar.py` (new) | 357 | 0 |
| `devcapsule/commands/project.py` | 140 | 414 |
| `devcapsule/commands/framework.py` | 69 | 6 |
| `scripts/config_syntax_diagram.py` | 113 | 138 |
| `devcapsule/configuration/console_channel.py` | 7 | 4 |

Non-test code grew by about 800 lines, mostly a reusable parser and help generator in `cli_grammar.py`. Inside `project config`, the command code shrank: `_refuse_project_options`, `_check_recommendation_options` and `_add_recommendation_options` are gone, and 32 command classes dropped their `argparse` declarations. `config_syntax_diagram.py --check` confirmed after every slice that the committed Graphviz `.dot` source and `.svg` diagram stayed byte-for-byte identical.

## What changed in the tests

Slice 1 added `test_cli_grammar.py` and `test_config_grammar.py` without deleting a single existing test. First, the new parser had to pass all five CLI and diagram integration files unchanged: 321 passed and 7 skipped (the seven needed Graphviz, absent in that container). Changing code and rewriting its tests in the same commit makes it easy to weaken a check by accident; keeping the old suite intact during the parser swap prevented that.

Once #92 and its review (#93) passed, slice 2 (#94) deleted the five integration cross-checks between the diagram and the CLI, including the 78 subprocess runs in `test_drawn_command_runs_with_the_indicated_file_effect`. When the diagram is computed from the parser's own data, spawning the CLI 78 times to check that the two match proves nothing new. At the end of slice 3 (#96), after review #97, one last commit deleted 14 more subprocess tests from `test_project_config_cli.py` that only checked `--help` text or refusal messages the grammar now decides; unit tests in `test_config_grammar.py` check those strings in memory.

Eight refusals stayed as subprocess tests because code outside the grammar decides them, including three that fire only after reading a project's files on disk and three `--unverified` checks on legacy environment aliases. Where behavior depends on disk state or CLI wiring rather than grammar data, the subprocess test stayed.

Moving the rest into unit tests closed the blind spot in `nox -s build`: help text, console scope checks and the diagram now read from one value, and `diagram()` gained five in-memory unit tests in place of Graphviz-only coverage.

The maintenance status file recorded four gate runs across the reviews:

| Run | `nox -s build` unit passes | `nox -s integration` |
|---|---:|---|
| Slice 1, before review | 3,672 | 653 passed, 17 skipped, 211 s, no Graphviz |
| Slice 1, after review #93 | 3,721 | 653 passed, 17 skipped |
| Slices 1+2, after review #95 | 3,720 | 578 passed, 10 skipped, 169 s, Graphviz 14.1.2 |
| Slice 3, after review #97 | 3,786 | 587 passed, 10 skipped, 177 s, Graphviz 14.1.2 |

In the first row, `3,672` already includes slice 1's initial grammar unit tests, and Graphviz was absent so seven diagram-rendering tests skipped. In slices 2 and 3, Graphviz 14.1.2 was on `PATH`, turning those seven skips into passes. Even with Graphviz running, the integration run finished 34 seconds faster (177 s vs. 211 s) with 66 fewer passing subprocess tests, while the unit suite gained another 114 tests across the reviews. After that last row, #96's final commit cut 14 more integration tests and added four unit tests. Checks that used to wait for a separate integration session now run on every `nox -s build`.

## What the reviews caught

Each slice went to Antigravity (Gemini 4 Carbon) with a written brief naming invariants to test, edge cases and manual code mutations to try, and files out of scope. Each review came back in roughly half an hour as a pull request against the slice branch, and the implementing agent merged all three without another round.

In #93 (slice 1), the reviewer rejected duplicate options, aligned token splitting with `argparse` so negative numbers like `-1` parse as values rather than flags, fixed two `authorize` error messages, and brought the new modules to 100% statement coverage. It also caught a regression: `authorize ACCESS none --recommended` used to clear a host-access recommendation, and the new grammar rejected it. The implementing agent kept the rejection and pointed its message to `forget ACCESS --recommended`.

In #95 (slice 2), the brief asked the reviewer to introduce seven bugs one by one and name the failing test for each. After the test deletion, three mutations passed undetected: dropping a command from `config --help`, making `forget` ignore `--preview`, and letting an unscoped `set` write shared project files. #95 added a test for each and updated the diagram script to read `Scoped` nodes directly instead of matching flag names. Had we deleted the old tests inside slice 1 instead of reviewing the deletion separately, those three gaps would have shipped.

In #97 (slice 3), the reviewer compared all 21 removed `configure()` methods against `ADVANCED`. It fixed two bugs in optional `Rest` arguments (tokens after `--`, where usage omitted the brackets and a bare `--` slipped through empty), fixed a bug where a companion flag hid the message for a retired option, and rejected `--unverified` on `require env`, `offer env` and `drop env`, which had previously accepted and ignored it. All eight mutations in that brief had a failing test.

The December 7 design note got checked too. When the implementing agent moved it into `engineering-docs/design-notes/`, it checked the academic citations against their arXiv abstracts. One paper's abstract said nothing about the 5,000 programs or 60% more AI-induced defects cited from it. The note keeps its original text and appends a verification section flagging those numbers before anyone quotes them from our repo.

## What changes for users

Most commands behave as before; the visible differences are recorded in the 0.3.1 changelog:

- `config COMMAND --help` now prints every valid form of the subcommand under `forms:`, and an invalid invocation prints those forms in the error output.
- `config --help --advanced` prints one row per command form: 16 rows instead of six combined ones.
- Passing the same option twice on one command line is now an error.
- `show --choices=NAME` is no longer accepted; use `show --choices NAME` (or `show NAME --choices`, which now works).
- Five invalid flag combinations in the advanced commands now fail at parse time rather than inside `run()`, keeping the same error text and exit status 2 while adding a usage line and stopping before any project file is read.
- `require env`, `offer env` and `drop env` now reject `--unverified` instead of silently ignoring it.

## What is left

Four pieces of the old setup remain outside the grammar:

- The web console is a separate Python package that does not import `devcapsule`, so it still keeps its own scope classifier until the grammar is exported as data; contract tests check that the two classifiers agree.
- Every command group outside `project config` still uses `argparse`. Moving `project run` onto `cli_grammar` will require support for repeatable options, multi-argument options (taking two or three tokens), and hidden help entries.
- Example commands in `choices.py` and suggested commands inside error messages are still hand-written strings, though a unit test in the build now parses every `choices.py` template against the grammar.
- `docs/reference/cli.md` still maintains hand-written tables. The proposal filed in #98 is to generate both the reference page and an HTML railroad diagram from the `Grammar` objects, so clicking `--recommended` in the diagram jumps straight to its entry in the docs.

Whether to carry `cli_grammar` across the rest of the CLI is up to the product owner next.

## About this entry

Drafted on 2026-12-13 by Claude Code (Claude Opus 5.5) at the product owner's request. The owner reviewed it and released it. Sources, all on `main`: the design note `engineering-docs/design-notes/devcapsule/2026-12-07-cli-grammar-as-data-and-test-synthesis.md`, the three review briefs under `engineering-docs/wip/2026-09-18-maintenance/evidence/2026-12-09-config-grammar/`, the maintenance status file and the 0.3.1 changelog as of [`93ee6c1c`](https://github.com/mycodespace-ai/devcapsule/commit/93ee6c1c), the merge of #98, and the commit history. The line counts are `git diff --numstat` from the first parent of [`3329b410`](https://github.com/mycodespace-ai/devcapsule/commit/3329b410), the merge of #92, to `93ee6c1c`. The test counts and durations are quoted from the gate runs recorded in the status file; I did not rerun them for this entry. The three slices were written by Claude Code with Claude Fable 5.2 and reviewed by Antigravity with Gemini 4 Carbon. They merged into `release-0.3.1`, which reached `main` through [#99](https://github.com/mycodespace-ai/devcapsule/pull/99).
