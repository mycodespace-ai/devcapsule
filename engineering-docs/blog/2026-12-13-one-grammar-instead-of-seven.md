---
description: "In one day, pull requests #92 to #98 moved `devcapsule project config` onto one typed grammar. What it did to the code, the tests and the test run, and what it cost."
draft: true
---
# One grammar instead of seven

The command line of `devcapsule project config` used to be written down in seven places, and kept in step by about 170 tests that started the program to check that it was. Pull requests #92 to #98 wrote it once, as typed Python data, and made everything else a function of that data. This entry reviews what that did to the code, to the tests and to how long they take to run.

**TL;DR**

- **Seven copies became one.** The parser, the help pages, the console's scope check and the syntax diagram are all read from two values, `CONFIG` and `ADVANCED`. In `commands/project.py`, 414 lines went and 140 came in.
- **The tests moved down the pyramid.** The work removed the integration cases that started a Python interpreter only to check what the grammar now decides, among them 78 runs of drawn command lines, and replaced them with in-memory unit tests of the grammar. Unit passes went from 3,672 to 3,786, integration cases from 670 to 597, and the integration run from 211 to 177 seconds, *with* Graphviz cases that used to be skipped.
- **The old tests had to pass first.** The owner's rule was to keep the earlier tests as props until the new parser passed all of them, then remove the redundant ones in a separate, reviewed pull request. That rule is why this went quickly.
- **The cross-model review found what the author missed.** A second agent reviewed each slice. In slice 1 it found a lost function. In slice 2 it found three gaps that the test removal had opened. In slice 3 it fixed two parser defects.
- **Users can see some of it.** Every help page changed, a repeated option is now refused, and `show --choices=NAME` is no longer accepted. The changelog lists all of it.

## Why: seven places for one grammar

`project config` is the command group where a developer chooses their IDE, memory, host access and environment, and where a project recommends those choices to everyone. Its shape is a small language: `set NAME VALUE`, optionally `--recommended`, which then allows `--because` and `--preview`, and so on.

On December 7 Antigravity (Gemini 4 Carbon) reviewed the tests of the previous round (PRs #84 and #86) and counted where that language was written:

1. the `argparse` declarations in each command's `configure()`;
2. the `if` statements in `run()` that refused combinations `argparse` cannot express;
3. the grouped help tables;
4. the discovery templates that tell a user which command changes a setting;
5. the launcher's console classifier, which refuses console requests that would edit the project's shared files;
6. the web console's own copy of that classifier;
7. the hand-written synopses that drew `docs/reference/project-config-syntax.svg`.

`argparse` models a flat bag of flags, not alternatives of sequences. So the real grammar lived in imperative guards, and the only thing holding the seven copies together was a large integration suite. It expanded the twenty drawn synopses into 78 command lines and ran each one as a fresh interpreter against a real project directory. Worse, those cross-checks were integration-marked, so the build gate did not run them. If a flag changed in `project.py` and nobody touched the drawing, `nox -s build` stayed green.

The note proposed the obvious remedy: write the grammar once as frozen dataclasses (`Arg`, `Flag`, `Seq`, `Alt`, `Opt`, `Scoped`, ...) and derive the rest from it. On December 8 the owner accepted it as an experiment for 0.3.1 and gave three rulings. Implement the parsing from the grammar in full. Keep the earlier tests as props until the new approach passes all of them. Remove the redundant tests only in a second, separately reviewed pull request.

## What changed in the code

The work came in three slices, each followed by a review pull request from a second agent. All of it is dated December 9, 2026.

| PR | What it did | Review |
|---|---|---|
| [#92](https://github.com/mycodespace-ai/devcapsule/pull/92) | Slice 1: `cli_grammar.py` (types, parser, help text), `config_grammar.py` with the eleven ordinary commands, `GrammarCommand` in the framework | [#93](https://github.com/mycodespace-ai/devcapsule/pull/93), 29 min |
| [#94](https://github.com/mycodespace-ai/devcapsule/pull/94) | Slice 2: remove the tests the grammar makes redundant; the diagram script draws from grammar values | [#95](https://github.com/mycodespace-ai/devcapsule/pull/95), 37 min |
| [#96](https://github.com/mycodespace-ai/devcapsule/pull/96) | Slice 3: `ADVANCED`, a second grammar value with the 13 advanced commands, 7 earlier spellings and the recovery command | [#97](https://github.com/mycodespace-ai/devcapsule/pull/97), 30 min |
| [#98](https://github.com/mycodespace-ai/devcapsule/pull/98) | Remove 14 more program starts after slice 3; file the idea of a grammar for the whole command line | none, by owner direction |

Here is what a command looks like now. This is the whole definition of `ide`, from [`config_grammar.py`](https://github.com/mycodespace-ai/devcapsule/blob/93ee6c1c/devcapsule-src/devcapsule/configuration/config_grammar.py):

```python
_IDE = CommandSyntax("ide", (
    Track(Seq((Arg("ide", ("IDE",)), Opt(_UNVERIFIED))), "Choose the IDE the capsule starts."),
    Track(Seq((
        Arg("ide", ("IDE",)),
        Scoped(_recommended("this IDE"), Seq((Opt(_because()), Opt(_preview()))), (_SUGGESTION,)),
    ))),
), refusals=(_NOT_FOR_A_RECOMMENDATION,))
```

There are two tracks. A checkout choice may carry `--unverified`. A project recommendation is `Scoped`, which is what turns it orange in the diagram and what the console classifier reads to refuse it. `--because` and `--preview` exist only inside that scope. One named refusal covers the combination of the two. Before, the same facts were spread over a `configure()` method, two shared guard functions, a help table, a console constant and a string in a drawing script.

Across the range, measured from the base of #92 to the merge of #98 ([`93ee6c1c`](https://github.com/mycodespace-ai/devcapsule/commit/93ee6c1c)):

| File | Added | Removed |
|---|---:|---:|
| `devcapsule/cli_grammar.py` (new) | 692 | 0 |
| `devcapsule/configuration/config_grammar.py` (new) | 357 | 0 |
| `devcapsule/commands/project.py` | 140 | 414 |
| `devcapsule/commands/framework.py` | 69 | 6 |
| `scripts/config_syntax_diagram.py` | 113 | 138 |
| `devcapsule/configuration/console_channel.py` | 7 | 4 |

So production code grew by about 800 lines. Most of it is a small general-purpose parser and text generator, which the rest of the command line can reuse. The command-specific code shrank. The guard functions `_refuse_project_options`, `_check_recommendation_options` and `_add_recommendation_options` are gone, and 32 command classes lost their `argparse` declarations. The committed DOT and SVG stayed byte for byte identical through all three slices, and `config_syntax_diagram.py --check` proves it.

## What changed in the tests

This is the part I find most interesting. The work did not simply add tests to a new module. It moved the proof of the grammar from slow tests at the top of the pyramid to fast ones at the bottom.

**Props first.** Slice 1 added two new unit files (`test_cli_grammar.py` and `test_config_grammar.py`) and did not delete a single earlier test. The new parser had to pass the old suite unchanged: 321 passed and 7 skipped across the five integration files of the command line and the diagram. Only then did slice 2 delete anything. A refactoring that changes its own tests in the same commit can pass for the wrong reasons. This one could not.

**Removing what the structure makes redundant.** Slice 2 deleted the five cross-checks between the drawing and the command line, including the 78 program starts of `test_drawn_command_runs_with_the_indicated_file_effect`. When the drawing is computed from the parser's own data, there is nothing left to compare. Slice 3 and #98 removed 14 more cases of `test_project_config_cli.py` that started the program only to read a help page or a refusal sentence the grammar decides. The unit tests of `config_grammar` now assert those sentences in memory.

**Keeping what the grammar cannot decide.** Eight refusals stay as program starts because code outside the grammar decides them, for example the three refusals that a command gives only when it reads the project. That line is drawn on purpose. An integration test is right where the behaviour depends on the file system, and redundant where it depends only on data.

**Closing the gap in the build gate.** The drift that the build gate could not see is now impossible by construction: the help, the classifier and the drawing are read from the same value the parser uses. The diagram script also gained five unit tests of `diagram()`, a pure function that previously had only Graphviz-gated tests.

The numbers, from the gate runs recorded in the maintenance status file:

| Run | `nox -s build` unit passes | `nox -s integration` |
|---|---:|---|
| Slice 1, before review | 3,672 | 653 passed, 17 skipped, 211 s, no Graphviz |
| Slice 1, after review #93 | 3,721 | 653 passed, 17 skipped |
| Slices 1+2, after review #95 | 3,720 | 578 passed, 10 skipped, 169 s, Graphviz 14.1.2 |
| Slice 3, after review #97 | 3,786 | 587 passed, 10 skipped, 177 s, Graphviz 14.1.2 |

Read the last column with care. The early run had no Graphviz, so the drawing cases were skipped. The later runs had it, so those cases ran. Even so, the integration run is about 35 seconds shorter and has about 70 fewer cases, while the unit suite, which runs on every build, has 114 more. This is a more honest suite as well as a faster one. The checks that used to run only in a separate integration session now run in every `nox -s build`.

## What the reviews caught

Each slice went to Antigravity with Gemini 4 Carbon, with a written brief: the claim to attack, the edge cases to try, the commands to run, and what not to touch. Each review came back in about half an hour as a pull request against the slice's branch. The author accepted all three without another round. Here is what they found:

- **#93, slice 1.** It made a repeated option a refusal. It gave "is this word an option?" one definition, consistent with how `argparse` treats negative numbers. It corrected two `authorize` refusals and brought the new modules to full statement coverage. It also found the one loss of function in the work: `authorize ACCESS none --recommended` used to clear a host recommendation, and the new grammar refused it. The author kept the refusal and made it point to the command that does the job, `forget ACCESS --recommended`.
- **#95, slice 2.** The brief asked the reviewer to break the code on purpose and name the test that fails. Of seven mutations, three had no failing test after the removal: a command dropped from the group help, `forget` ignoring `--preview`, and an unscoped `set` that also wrote the project's files. Each has a test now. This is the most direct evidence I have that deleting tests needs its own review, separate from the one that justified deleting them.
- **#97, slice 3.** It compared the 21 removed `configure()` methods with the grammar one by one. It fixed two defects of the new `Rest` element (`--` and everything after it) under `Opt`, one defect in the author's check for retired options, and a flag, `--unverified` on `require|offer|drop env`, that was accepted and silently ignored. Each of the eight mutations in that brief had a failing test.

The design note was reviewed too. When the note moved into the design notes, the implementing agent checked its citations against their arXiv abstracts. One paper did not say what the note said it said: the "60% more AI-induced defects across 5,000 programs" figure was not in the abstract of the paper cited for it. The note now carries a verification section that says so. The argument does not depend on that figure, but it was good to find out before someone quoted it.

## What a user can meet

The changes in behaviour are small but real, and the 0.3.1 changelog lists them:

- `config COMMAND --help` lists each form of the command under `forms:`, and a line that fits no form is answered with the forms.
- `config --help --advanced` lists one row per use, 16 rows where it had six compact rows.
- An option given twice is refused.
- `show --choices=NAME` is no longer accepted; write `show --choices NAME`. `show NAME --choices` is now accepted.
- Five run-time refusals of the advanced commands now come from the grammar, with the same sentence and exit status 2, followed by the usage line, before the project is read.
- `require`, `offer` and `drop` now refuse `--unverified` after `env`, where they ignored it.

## What is left

- **The web console** keeps its own classifier. It does not import `devcapsule`, so it cannot read the grammar without a delivered copy of the data. Its contract tests compare it with the launcher's.
- **The rest of the command line** still uses `argparse`. `project run` needs repeatable options, options that take two or three tokens, and suppressed help before it can move.
- **Hand-written text** remains in the discovery templates of `choices.py`, though a unit test now parses each of them with the grammar, and in the remedy and hint sentences of other modules.
- **The documentation** still has hand-written tables in `docs/reference/cli.md`. The idea filed with #98 is a reference page and a linked railroad diagram generated from the same `Grammar` values, so that a reader can click from `--recommended` in the drawing to what it means.

The experiment answered the question it was set: for a command group with more than three consumers of its syntax, one typed value is cheaper to change and cheaper to test than seven copies held together by integration tests. Whether to extend it to the whole command line is the owner's next decision.

## About this entry

Drafted on 2026-12-13 by Claude Code (Claude Opus 5.5) at the product owner's request, for the owner's editorial pass. Sources, all on `main`: the design note `engineering-docs/design-notes/devcapsule/2026-12-07-cli-grammar-as-data-and-test-synthesis.md`, the three review briefs under `engineering-docs/wip/2026-09-18-maintenance/evidence/2026-12-09-config-grammar/`, the maintenance status file and the 0.3.1 changelog as of [`93ee6c1c`](https://github.com/mycodespace-ai/devcapsule/commit/93ee6c1c), the merge of #98, and the commit history. The line counts are `git diff --numstat` from the first parent of [`3329b410`](https://github.com/mycodespace-ai/devcapsule/commit/3329b410), the merge of #92, to `93ee6c1c`. The test counts and durations are quoted from the gate runs recorded in the status file; I did not rerun them for this entry. The three slices were written by Claude Code with Claude Fable 5.2 and reviewed by Antigravity with Gemini 4 Carbon. They merged into `release-0.3.1`, which reached `main` through [#99](https://github.com/mycodespace-ai/devcapsule/pull/99).
