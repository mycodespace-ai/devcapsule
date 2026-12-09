# Review brief for the Antigravity + Gemini 4 Carbon pair: PR92.1 on the grammar of `project config` as data

The Claude Code + Claude Fable 5.2 pair opened the pull request named in the
last section of this brief, from the branch `ws-maintenance/config-grammar`
into `release-0.3.1`. No review of it exists yet. Your job is one
improvement pull request against that branch.

## Background

The owner directed an experiment for 0.3.1. The command line of
`devcapsule project config` is written once, as typed data, and the parser,
the help, the scope classification and the syntax diagram are functions of
that data. The design note is
`engineering-docs/design-notes/devcapsule/2026-12-07-cli-grammar-as-data-and-test-synthesis.md`.
You wrote its analysis. Its verification note is the implementor's.

The owner's rulings for this slice:

- Implement the parsing from the grammar in full.
- The earlier tests stay as props. The new approach must pass them all.
- A second pull request, after this one, removes the tests that the
  structure makes redundant. Do not remove them in this review.

## Your checkout

You are in the git worktree at `/home/devcapsule/worktrees/maintenance-review`,
on the branch `ws-maintenance/config-grammar-review`, branched from
`ws-maintenance/config-grammar`. Work only there. Do not touch the main
checkout at `/workspace/301e4208ef81-ChatGPT_Codex`.

Read first, in this order: `AGENTS.md`, `WORKFLOW.md` topic 9.11,
`WORKFLOW-LOCAL.md` sections *Unit Tests*, *Host Inputs* and *Pair Review Loop
In This Checkout*, then the module docstring of
`devcapsule-src/devcapsule/cli_grammar.py`, which is the contract of the
change, then `devcapsule-src/devcapsule/configuration/config_grammar.py`.

Do not read `WORKFLOW-humane.md`, `WORKFLOW-LOCAL-humane.md`, `PREAMBLE.md`
or `INFORMATION-MODEL.md`.

## GitHub CLI

In every shell you run, first execute:

    . /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh

Then `gh` is logged in to github.com as the owner's account against
`mycodespace-ai/devcapsule`. Do not edit `.bashrc` or any shell profile.

## Validation environment

Your worktree's `devcapsule-src/.venv` exists. Run every command from
`devcapsule-src` with
`PYTEST_ADDOPTS="--basetemp=/var/tmp/pytest-antigravity"`,
`DEVCAPSULE_DIFF_BASE=origin/release-0.3.1`, and the variable
`DEVCAPSULE_NESTED_USER` removed from the environment: prefix each command
with `env -u DEVCAPSULE_NESTED_USER`. This capsule's session inherits that
variable, and one legacy test fails with it. That is the filed bug
`engineering-docs/bugs/devcapsule/2026-12-09-nested-user-variable-stays-in-the-session-environment.md`.
Do not fix it here.

Graphviz is not installed in this capsule. The committed files
`docs/reference/project-config-syntax.dot` and `.svg` must stay byte for
byte as they are: `scripts/config_syntax_diagram.py --check` proves it. A
change that alters the DOT text cannot be rendered here and is out of
scope.

The validation commands, verbatim:

    env -u DEVCAPSULE_NESTED_USER .venv/bin/python -m pytest -q --no-cov tests/unit/devcapsule/test_cli_grammar.py tests/unit/devcapsule/configuration/test_config_grammar.py tests/unit/devcapsule/commands/test_framework.py tests/unit/devcapsule/configuration/test_choices.py tests/unit/devcapsule/configuration/test_console_channel.py tests/unit/scripts
    env -u DEVCAPSULE_NESTED_USER .venv/bin/python -m pytest -q --no-cov -m integration tests/integration/test_project_config_cli.py tests/integration/test_config_syntax_diagram_script.py tests/integration/test_cli_syntax.py
    env -u DEVCAPSULE_NESTED_USER .venv/bin/python scripts/config_syntax_diagram.py --check
    env -u DEVCAPSULE_NESTED_USER .venv/bin/python -m mypy devcapsule tests
    env -u DEVCAPSULE_NESTED_USER .venv/bin/python scripts/validate_unittests_follow_conventions.py
    env -u DEVCAPSULE_NESTED_USER .venv/bin/python -m nox -s build

Run `nox -s build` synchronously, in the foreground, before your final push,
and report its result with counts. The gate type-checks `tests/` too.

Do not run `devcapsule project run`. Do not start a capsule or a container.
Do not build an image.

## What the pull request changes

- `devcapsule/cli_grammar.py`, new and pure. The types `Arg`, `Flag`,
  `Option`, `Seq`, `Alt`, `Opt`, `Many1`, `Scoped`, `Track`, `Refusal`,
  `CommandSyntax`, `Section`, `Grammar`. The parser `parse`. The texts
  `tokens`, `synopsis`, `brief`, `usage`, `render_help`, `command_lines`,
  `project_rows`. The readings `options_of`, `selectors`, `scope_options`,
  `scoped_commands`, `destinations`, `domain`.
- `devcapsule/configuration/config_grammar.py`, new: `CONFIG`, the eleven
  ordinary commands under four purposes, with their refusals.
- `devcapsule/commands/framework.py`: `GrammarCommand`, whose `invoke`
  parses with the grammar and prints help from it, and
  `grammar_help_sections`.
- `devcapsule/commands/project.py`: `show`, `check`, `set`, `forget`,
  `ide`, `add`, `remove`, `use`, `authorize`, `deny` and `bind` are
  `GrammarCommand`s without `configure`. The guards
  `_refuse_project_options`, `_check_recommendation_options` and
  `_add_recommendation_options` are gone. `ConfigGroup.help_sections` is
  read from the grammar. `set`, `forget` and `authorize` say what a name
  outside the project's scope is, in `outside`.
- `devcapsule/configuration/console_channel.py`: `PROJECT_SCOPE_OPTIONS`
  and `PROJECT_SCOPE_VERBS` are read from the grammar.
- `scripts/config_syntax_diagram.py`: `SYNTAX`, `PROJECT_OPTIONS` and
  `ROOT` are read from the grammar. Its drawing code and its string API are
  unchanged, because the prop tests use them.
- Tests: `tests/unit/devcapsule/test_cli_grammar.py` and
  `tests/unit/devcapsule/configuration/test_config_grammar.py`, new;
  additions to `tests/unit/devcapsule/commands/test_framework.py` and
  `tests/unit/devcapsule/configuration/test_choices.py`.
- Records: the design note's move, a bug record, the 0.3.1 overview and
  changelog, the maintenance status file. Do not edit the records.

Not converted, and named as such in the pull request: the advanced
commands `env`, `docker-args`, `approve`, `trust`, `console`, the earlier
spellings and the hidden commands keep `argparse`. The discovery templates
of `devcapsule/configuration/choices.py` are still written by hand; a unit
test now parses each of them with the grammar. The web console's own
classifier in `devcapsule-webconsole` is unchanged; its contract tests
compare it with the launcher's.

## The task

Review the diff of the pull request against its base with `gh pr diff`.

Improve it on your branch, focused on exactly these things, in this order:

1. Correctness of the parser against the grammar it claims.
   - The claim: the language `parse` accepts for a command is exactly the
     language of its tracks, closed under moving an option among the
     words. Find a command line that a track draws and `parse` refuses, or
     one that `parse` accepts and no track draws. Consider an option given
     twice, an option value that begins with `-`, `--name=value`, `--`
     the terminator, a word such as `-1`, a single `-`, an empty word, and
     a repeated position followed by an optional word.
   - `_derive`: is every alternative tried? Can a `Many1` followed by
     another position starve it? Does `Opt` prefer the longer reading
     without losing the shorter? Is the first track that derives the line
     the right one when two could?
   - The relaxed pass: `outside` is reported only when no strict
     derivation exists. Can a line be read as `outside` where a refusal or
     the scope sentence is the truer answer?
   - `_diagnose`: order of the causes, and the sentence for an option that
     belongs only to the project's scope. Compare each sentence with the
     one the removed guard gave at the base revision.
   - `_split`: compare with what `argparse` did at the base revision for
     these eleven commands, token by token. State every difference in
     accepted input. The implementor knows of these: an option may now
     stand between `--choices` and its `NAME`, and `show NAME --choices`
     is accepted; `--choices=NAME` is no longer accepted; the sentence for
     missing words changed. Find the others.
2. Correctness of the eleven commands. For each, compare `run` at the base
   with `run` now. A check that left `run` must be in the grammar, as a
   track's shape or a refusal, or in `outside`. Name any check that is in
   neither. Compare the exception type and the exit status of every
   refusal with the base. `authorize` is the densest: read every branch.
3. The grammar as the single source. Name every place that still writes a
   part of this grammar by hand: in `devcapsule`, in
   `devcapsule-webconsole`, in `scripts`, in `docs`. For each, say whether
   a test in the build gate now fails when it drifts.
4. Clarity of the new and modified lines. The standard is "obviously no
   deficiencies". That includes the help a user reads: run
   `python -m devcapsule project config --help` and `--help` of each of
   the eleven commands, and compare with the base.
5. Test coverage of the new and modified lines. Add a test where a branch
   is not exercised. Every test must fail if the line it covers is broken.
   Do not pad.
6. Every new or changed test against *Unit Tests* in `WORKFLOW-LOCAL.md`:
   mirror, one public operation, a promised postcondition, a docstring.
   For each, name what would make it fail for a reason that is not a bug.
   `Dim.seen` in `test_framework.py` is state on a class: say what it
   costs and replace it if a value serves.
7. The changed code and its tests against *Host Inputs* in
   `WORKFLOW-LOCAL.md`, rules 1 to 6.
8. Security. `edits_the_project` in `console_channel.py` refuses a
   console request that would edit the project's shared files. Its two
   constants now come from the grammar. Prove that no request that the
   base refused is accepted now, abbreviations and `=VALUE` forms included.

Stay inside the scope: the eleven ordinary commands of `project config`.
Do not convert another command. Do not remove or weaken a prop test. Do
not change the DOT text. Do not change `choices.py` templates. Do not
change the web console. If you believe a decision is wrong, say why in the
PR body and keep your change minimal.

## What you must not do

- Do not edit `CURRENT-STATUS.md` files, `intake-dispositions.md`, the bug
  records, the design note, the files under `engineering-docs/releases/`,
  the `evidence/` directory, or run `devcapsule workflow publish`.
- Do not commit the `website` submodule pointer, `.devcapsule/` files,
  `.idea/` files, `*.egg-info`, `.nox/`, `dist/` or `__pycache__`.
- Do not merge anything. Do not push to `main`, to `release-0.3.1` or to any
  branch other than your review branch.
- Do not rebase or force-push.

## Deliverable

1. Commits on `ws-maintenance/config-grammar-review`, each message naming
   the component and the evidence, ending with your line:
   `Co-authored-by: Gemini 4 Carbon Antigravity <noreply@google.com>`.
   Keep the human's Git author identity; check `git var GIT_AUTHOR_IDENT`
   first.
2. Push the branch and open one pull request with
   `gh pr create --base ws-maintenance/config-grammar --head ws-maintenance/config-grammar-review`.
   Title: "Correctness, clarity and coverage review of #92 (PR92.1)".
   The body lists each finding as: what was wrong or unclear, where, what
   you changed, how the test proves it. Separate "changed" from "considered
   and left alone, because". List the proposals you did not implement,
   among them what the second pull request should remove and what should
   replace it. State the gate result with counts and what was skipped. If
   you find nothing to change, say so in your final report and open no
   empty pull request.
3. Print the PR URL as the last line of your output, or "NO PR" if you
   opened none.

Write the PR body and your report at about 80% ASD-STE100: one fact per
sentence, about twenty words, active voice. Every claim about behavior must
be backed by a test or a command you ran.

If you cannot proceed, because of a blocker like network or credentials,
stop and say exactly what blocked you. Do not work around a blocker.

## The pull request under review

https://github.com/mycodespace-ai/devcapsule/pull/92, number 92. Read its diff with `gh pr diff 92`.
