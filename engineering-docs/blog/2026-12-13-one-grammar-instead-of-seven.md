---
description: "Pull requests #92 to #98 replaced seven copies of the `devcapsule project config` syntax with one typed Python grammar and moved its syntax checks from subprocesses to unit tests."
---
# One grammar instead of seven

The syntax of `devcapsule project config` was written down in seven places in our codebase. Integration tests kept the copies in agreement, and 78 of them each started the CLI in a subprocess to try one command line from the syntax diagram. On December 9, 2026, pull requests #92 to #98 wrote the syntax once, as typed Python data, and five of the seven places now read it from there.

**TL;DR**

- Two grammar objects, `CONFIG` and `ADVANCED`, are now the source for argument parsing and for `--help`. `CONFIG` is also the source for the SVG syntax diagram and for the launcher's check that refuses a project-wide edit requested from inside a container. `commands/project.py` lost 414 lines and gained 140.
- Subprocess tests that only checked syntax or `--help` text were deleted, the 78 diagram runs among them, and in-memory unit tests took over what they checked. Between the first and the last recorded test run, unit passes went from 3,672 to 3,786. The integration run went from 211 s to 177 s, although the later run included Graphviz tests that the earlier one skipped.
- The product owner required the new parser to pass the existing tests unchanged. Only then could a separate pull request, with its own review, delete the redundant ones.
- A second model reviewed each of the three pull requests. It found a command that had stopped clearing host-access recommendations, three behaviors that the test removal had left untested, and two parser bugs in the advanced commands.
- Users of `project config` will see some changes. The `--help` pages list the valid forms of each command, an option given twice is rejected, and `show --choices=NAME` has to be written `show --choices NAME`.

## Why: seven places for one grammar

DevCapsule runs a project's development environment inside a container, which we call a *capsule*, started from the host by the `devcapsule` CLI. `devcapsule project config` sets options for one developer's git checkout (IDE, memory, host access, environment) or, with scope flags like `--recommended`, writes shared defaults and requirements committed for the whole team. The flags depend on each other. `set NAME VALUE` edits your checkout. Add `--recommended` and it edits the shared project files instead, and only then may `--because` and `--preview` follow.

PRs #84 and #86 had redesigned `project config` and added its SVG railroad diagram. On December 7, Antigravity (Gemini 4 Carbon) wrote a design note about the tests of those two pull requests. It counted seven places where the syntax was written down:

1. `argparse` declarations in each subcommand's `configure()` method;
2. `if` statements in `run()` rejecting flag combinations `argparse` could not rule out;
3. grouped `--help` tables;
4. example command templates shown when a user queries available settings;
5. a classifier in the host launcher that refuses a request from a running capsule's web console if it would edit shared project files;
6. a duplicate of that classifier inside the web console package;
7. hand-written synopsis strings used to draw `docs/reference/project-config-syntax.svg`.

Python's `argparse` registers flags as a flat list. It has no way to say that one flag permits two others. So the rules lived in `if` statements inside `run()`, and integration tests were what kept the seven copies in agreement. One test expanded the twenty synopses of the diagram into 78 command lines and ran each in a fresh Python subprocess against a temporary project directory. Those cross-checks were marked `integration`, and our pre-merge check, `nox -s build`, does not run integration tests. If a flag changed in `project.py` and nobody touched the diagram script, `nox -s build` still passed.

The design note proposed writing the grammar once as frozen dataclasses (`Lit`, `Arg`, `Seq`, `Alt`, `Opt`, `Scoped`) and deriving the rest from them. On December 8 the owner approved that as an experiment for 0.3.1, with three rules. The parser must work from the grammar in full. The existing tests stay as they are until the new parser passes all of them. A second pull request, with its own review, then deletes the tests that have become redundant.

## What changed in the code

The code was written and merged on December 9, 2026, in three pull requests. Our workflow calls such an increment a *slice*. A second agent reviewed each slice and delivered its review as a pull request of its own. A seventh pull request filed an idea for later.

| PR | What it did | Review |
|---|---|---|
| [#92](https://github.com/mycodespace-ai/devcapsule/pull/92) | Slice 1: `cli_grammar.py` (types, parser, help formatter), `config_grammar.py` (`CONFIG`, the 11 main subcommands), `GrammarCommand` in the CLI framework | [#93](https://github.com/mycodespace-ai/devcapsule/pull/93), 29 min |
| [#94](https://github.com/mycodespace-ai/devcapsule/pull/94) | Slice 2 (into #92): remove tests made redundant by the grammar; draw the syntax diagram directly from grammar values | [#95](https://github.com/mycodespace-ai/devcapsule/pull/95), 37 min |
| [#96](https://github.com/mycodespace-ai/devcapsule/pull/96) | Slice 3: `ADVANCED` (13 advanced subcommands, 7 older command aliases, and the hidden `capabilities` recovery command), plus a last commit that removed 14 subprocess tests | [#97](https://github.com/mycodespace-ai/devcapsule/pull/97), 30 min; the last commit came after it and had no review |
| [#98](https://github.com/mycodespace-ai/devcapsule/pull/98) | File an idea note for extending the grammar across the CLI and linking the railroad diagram to reference docs | none |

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

Each `Track` is one valid form of the command. It is one path in the diagram and one line under `forms:` in `--help`. The first track sets an IDE for the local checkout and allows `--unverified`. The second recommends an IDE for the project. `Scoped` marks it as an edit of the shared files: the diagram draws it in orange, and the launcher refuses it when it comes from the web console. `--because` and `--preview` are allowed only inside that `Scoped` part. A command line with both `--recommended` and `--unverified` gets the message of `_NOT_FOR_A_RECOMMENDATION`. Before, these rules were spread over `configure()`, two guard functions, a help table, a console constant and a string in the diagram script.

Measured from the base of #92 to the merge of #98 ([`93ee6c1c`](https://github.com/mycodespace-ai/devcapsule/commit/93ee6c1c)), the non-test files changed like this:

| File | Added | Removed |
|---|---:|---:|
| `devcapsule/cli_grammar.py` (new) | 692 | 0 |
| `devcapsule/configuration/config_grammar.py` (new) | 357 | 0 |
| `devcapsule/commands/project.py` | 140 | 414 |
| `devcapsule/commands/framework.py` | 69 | 6 |
| `scripts/config_syntax_diagram.py` | 113 | 138 |
| `devcapsule/configuration/console_channel.py` | 7 | 4 |

Non-test code grew by about 800 lines. Most of the growth is `cli_grammar.py`, a parser and help generator that other command groups could use. The code of the `project config` commands shrank. `_refuse_project_options`, `_check_recommendation_options` and `_add_recommendation_options` are gone, and 32 command classes no longer declare anything to `argparse`. The committed Graphviz `.dot` source and the `.svg` diagram did not change in any of the three slices.

## What changed in the tests

Slice 1 added `test_cli_grammar.py` and `test_config_grammar.py` and deleted no existing test. The new parser had to pass the five integration files of the CLI and the diagram as they were. It did, with 321 passed and 7 skipped. The container had no Graphviz, which seven tests of that suite need. When a commit changes code and rewrites its tests together, a check can get weaker without anyone noticing. Leaving the old tests alone while the parser was replaced ruled that out.

After review #93 was merged, slice 2 (#94) deleted the five integration tests that compared the diagram with the CLI. One of them was `test_drawn_command_runs_with_the_indicated_file_effect`, with its 78 subprocess runs. The diagram is now computed from the same data the parser uses, so a test that compares the two has nothing left to find. At the end of slice 3 (#96), after review #97, one more commit deleted 14 subprocess tests from `test_project_config_cli.py`. They had checked `--help` text or refusal messages that the grammar now decides. Unit tests in `test_config_grammar.py` check the same strings in memory.

Eight refusals are still tested through a subprocess, because code outside the grammar decides them. Three of them happen only after the command has read the project's files. Three more are the `--unverified` checks on `require env`, `offer env` and `drop env`.

`nox -s build` now covers what it used to miss. The help text, the console's scope check and the diagram all read the grammar, so they cannot disagree with the parser. The unit tests of the grammar run in the build. The diagram script's `diagram()` function, which had been tested only where Graphviz was installed, got five unit tests that need no Graphviz.

The maintenance status file records four runs of the full test suite:

| Run | `nox -s build` unit passes | `nox -s integration` |
|---|---:|---|
| Slice 1, before review | 3,672 | only the five CLI and diagram files: 321 passed, 7 skipped |
| Slice 1, after review #93 | 3,721 | 653 passed, 17 skipped, 211 s, no Graphviz |
| Slices 1+2, after review #95 | 3,720 | 578 passed, 10 skipped, 169 s, Graphviz 14.1.2 |
| Slice 3, after review #97 | 3,786 | 587 passed, 10 skipped, 177 s, Graphviz 14.1.2 |

The 3,672 of the first row already includes the unit tests that slice 1 added. The integration run of the second row had no Graphviz and skipped seven diagram tests. The last two rows had Graphviz 14.1.2 and ran them. The last integration run still has 66 fewer passes than the second row's and is 34 seconds shorter. The commit that removed 14 more integration tests and added four unit tests came after the last row.

## What the reviews caught

Each slice went to Antigravity (Gemini 4 Carbon) with a written brief. The brief said which claims to test, which edge cases to try and which files to leave alone. The briefs for slices 2 and 3 also asked the reviewer to break the code in named ways and report which test failed. Each review came back in about half an hour as a pull request against the slice's branch. The implementing agent merged all three without asking for a second round.

In #93 (slice 1), the reviewer made the parser reject an option given twice. It made the parser treat a negative number such as `-1` as a value, as `argparse` does, and not as a flag. It corrected two refusals of `authorize` and brought the two new modules to full statement coverage. It also found a regression. `authorize ACCESS none --recommended` used to clear a host-access recommendation, and the new grammar rejected it. The implementing agent kept the rejection and added a pointer to the command that does clear one, `forget ACCESS --recommended`.

In #95 (slice 2), the brief asked the reviewer to introduce seven bugs, one at a time, and name the test that failed for each. For three of them no test failed after the deletion: a command missing from `config --help`, `forget` ignoring `--preview`, and a `set` without a scope flag that also wrote the shared project files. #95 added a test for each. It also changed the diagram script to take the orange color from `Scoped` and not from a flag's name.

In #97 (slice 3), the reviewer compared the 21 removed `configure()` methods with `ADVANCED`, one by one. It fixed two bugs in `Rest`, the grammar element for a `--` and the tokens after it, when the `Rest` is optional. The usage line showed it as required, and a `--` with nothing after it was accepted as if no `--` had been given. It fixed a case where a second flag hid the message for a retired option. It made `require env`, `offer env` and `drop env` reject `--unverified`, which they had accepted and ignored. Each of the eight bugs that this brief asked for made a test fail.

The design note of December 7 was checked as well. The implementing agent moved it into `engineering-docs/design-notes/` and compared its citations with the arXiv abstracts of the papers. The note attributes 5,000 programs, six models and 60% more AI-induced defects to one paper whose abstract states none of these. The note's text is unchanged, and a verification section at its end says that those figures are not to be cited from it.

## What changes for users

The 0.3.1 changelog lists the differences a user can run into:

- `config COMMAND --help` prints every valid form of the command under `forms:`. A command line that fits none of them gets the forms as the answer.
- `config --help --advanced` prints one row for each use of an advanced command, 16 rows where there were six.
- An option given twice on one command line is an error.
- `show --choices=NAME` is no longer accepted. Write `show --choices NAME`. `show NAME --choices` is accepted now, which it was not before.
- Five refusals of the advanced commands now come from the parser and no longer from `run()`. The message and the exit status 2 are the same. A usage line follows the message, and the command stops before it reads the project.
- `authorize ACCESS none --recommended` no longer clears a host-access recommendation. `forget ACCESS --recommended` does, and the refusal says so.
- `require env`, `offer env` and `drop env` now reject `--unverified`. They used to accept and ignore it.

## What is left

Four things are still written by hand:

- The web console is a separate Python package and does not import `devcapsule`, so it keeps its own copy of the scope classifier. Contract tests compare it with the launcher's. How the grammar could be delivered to the console as data is undecided.
- Every command group outside `project config` still uses `argparse`. Before `project run` can move, `cli_grammar` needs repeatable options, options that take two or three tokens, and options that `--help` does not show.
- The example commands in `choices.py` and the commands that error messages suggest are strings written by hand. A unit test now parses each `choices.py` template with the grammar, except the `env` ones. Nothing checks the suggestions in error messages.
- `docs/reference/cli.md` has tables written by hand. The idea filed in #98 is to generate a reference page and an HTML railroad diagram from the `Grammar` objects, with each block of the diagram linked to its entry in the reference page.

The owner has not yet decided whether the rest of the CLI moves to `cli_grammar`.

## About this entry

Drafted on 2026-12-13 by Claude Code (Claude Opus 5.5) at the product owner's request. The owner reviewed it and released it. Antigravity (Gemini 4 Carbon) then edited it for clarity in #102, and Claude Code (Claude Fable 5.2) checked it against the sources and edited it again. Sources, all on `main`: the design note `engineering-docs/design-notes/devcapsule/2026-12-07-cli-grammar-as-data-and-test-synthesis.md`, the three review briefs under `engineering-docs/wip/2026-09-18-maintenance/evidence/2026-12-09-config-grammar/`, the maintenance status file and the 0.3.1 changelog as of [`93ee6c1c`](https://github.com/mycodespace-ai/devcapsule/commit/93ee6c1c), the merge of #98, and the commit history. The line counts are `git diff --numstat` from the first parent of [`3329b410`](https://github.com/mycodespace-ai/devcapsule/commit/3329b410), the merge of #92, to `93ee6c1c`. The test counts and durations are quoted from the gate runs recorded in the status file; I did not rerun them for this entry. The three slices were written by Claude Code with Claude Fable 5.2, the same model that made the last check of this entry, and reviewed by Antigravity with Gemini 4 Carbon. They merged into `release-0.3.1`, which reached `main` through [#99](https://github.com/mycodespace-ai/devcapsule/pull/99).
