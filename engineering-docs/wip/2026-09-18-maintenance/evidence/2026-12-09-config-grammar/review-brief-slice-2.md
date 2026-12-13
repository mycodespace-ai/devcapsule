# Review brief for the Antigravity + Gemini 4 Carbon pair: PR94.1 on the removal of the redundant `project config` tests

The Claude Code + Claude Fable 5.2 pair opened the pull request named in the
last section of this brief, from the branch `ws-maintenance/config-grammar-props`
into `ws-maintenance/config-grammar`. No review of it exists yet. Your job is
one improvement pull request against that branch.

## Background

This is slice 2 of the owner's experiment. Slice 1, PR #92, made the command
line of `devcapsule project config` one grammar, `CONFIG`, and you reviewed
it in PR #93. The owner's ruling: the earlier tests stayed as props until
the new approach passed them all; a second pull request then removes them,
with its own review. This is that pull request. Your proposals of PR #93
were its starting list.

## Your checkout

You are in the git worktree at `/home/devcapsule/worktrees/maintenance-review`,
on the branch `ws-maintenance/config-grammar-props-review`, branched from
`ws-maintenance/config-grammar-props`. Work only there. Do not touch the main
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

Graphviz 14.1.2 is in a scratch conda environment. Put it on `PATH` for the
integration tests, and only for them:
`PATH=/tmp/claude-1000/-workspace-301e4208ef81-ChatGPT-Codex/dc20ad27-3e16-4616-af0a-7bcc8aa0f1b0/scratchpad/gv/bin:$PATH`. Without it seven tests skip. The committed files
`docs/reference/project-config-syntax.dot` and `.svg` must stay byte for
byte as they are: `scripts/config_syntax_diagram.py --check` proves it. Do
not render them again.

The validation commands, verbatim:

    env -u DEVCAPSULE_NESTED_USER .venv/bin/python -m pytest -q --no-cov tests/unit/scripts tests/unit/devcapsule/test_cli_grammar.py tests/unit/devcapsule/configuration/test_config_grammar.py tests/unit/devcapsule/configuration/test_console_channel.py
    PATH=/tmp/claude-1000/-workspace-301e4208ef81-ChatGPT-Codex/dc20ad27-3e16-4616-af0a-7bcc8aa0f1b0/scratchpad/gv/bin:$PATH env -u DEVCAPSULE_NESTED_USER .venv/bin/python -m pytest -q --no-cov -m integration tests/integration/test_config_syntax_diagram_script.py tests/integration/test_project_config_cli.py
    env -u DEVCAPSULE_NESTED_USER .venv/bin/python scripts/config_syntax_diagram.py --check
    env -u DEVCAPSULE_NESTED_USER .venv/bin/python -m mypy devcapsule tests
    env -u DEVCAPSULE_NESTED_USER .venv/bin/python scripts/validate_unittests_follow_conventions.py
    env -u DEVCAPSULE_NESTED_USER .venv/bin/python -m nox -s build

Run `nox -s build` synchronously, in the foreground, before your final push,
and report its result with counts. The gate type-checks `tests/` too.

Do not run `devcapsule project run`. Do not start a capsule or a container.
Do not build an image.

## What the pull request changes

- `scripts/config_syntax_diagram.py` draws from the grammar's values.
  `diagram(grammar)` and `stale(grammar, dot, svg)` take a
  `devcapsule.cli_grammar.Grammar`. The string synopses are gone: `Section`,
  `SYNTAX`, `PROJECT_OPTIONS`, `ROOT`, `_tokens`, `command_lines` and
  `in_project_scope`. A track's boxes are `cli_grammar.tokens` of its
  expression. The DOT text is unchanged.
- `tests/integration/test_config_syntax_diagram_script.py` loses the
  cross-checks of the drawing with the command line:
  `test_ordinary_help_lists_the_drawn_commands_in_order`,
  `test_drawn_arguments_match_each_commands_help`, `_example`,
  `test_drawn_command_runs_with_the_indicated_file_effect` (78 program
  starts) and `test_scope_matches_the_console_for_every_drawn_line`. It no
  longer imports the other test file's fixture. The Graphviz test of the
  real drawing is split in two and compares the paths Graphviz reads with
  the grammar's tokens.
- `tests/integration/test_project_config_cli.py` gains
  `test_interactive_track_applies_the_confirmed_recommendation`, moved, with
  the kill guarded. Four tests that started the program to read one
  refusal sentence are folded into the parameters of
  `test_an_option_outside_its_purpose_writes_nothing`, which asserts exit
  status 2 and unchanged files. `test_preview_preserves_the_project_and_home`
  gains two lines of `add`.
- `tests/unit/scripts/test_config_syntax_diagram.py` is rewritten on
  grammar values, with five new tests of `diagram`: ends, alternatives and
  joins, the project's color, identifiers, escaping.

## The task

Review the diff with `gh pr diff`.

Focus on exactly these things, in this order:

1. What each removed test proved, one by one, and where that is proved
   now. Name the test in the build gate or the integration session that
   fails for each of these mutations, or say that none does:
   - a track of `CONFIG` loses an optional option;
   - a track's `Scoped` wrapper is removed, so a project edit is drawn and
     classified as a checkout change;
   - a command's `run` ignores `--preview` and writes;
   - a command's `run` writes the project's files without a scope option;
   - the group help omits a command or changes the order of purposes;
   - a leaf help omits an option of the grammar;
   - `console_channel.edits_the_project` disagrees with the grammar on a
     drawn line.
   Apply each mutation in your worktree, run the tests, and report what
   failed. Restore the code after each. Where nothing fails, add the
   smallest test that does, in the right tier: in memory when the property
   is a function of values, a program start only when the property is what
   the program does.
2. The 78 program starts of
   `test_drawn_command_runs_with_the_indicated_file_effect` proved that
   every drawn use runs to exit status 0 on a real project and that only a
   shared write changes the project's files. State which uses of `CONFIG`
   no remaining test now runs to success as a program. Decide whether each
   needs one. The standard is the owner's: a property the structure
   guarantees needs no test; a property of what `run` does with a parsed
   line does.
3. `scripts/config_syntax_diagram.py`: correctness and clarity of the new
   lines. Is anything left that re-reads as text what the grammar already
   holds as a value? `_choices` and `_words` still split a token's text;
   say whether drawing from the expression itself is clearer, and do it
   only if the DOT text stays byte for byte.
4. Every new or changed test against *Unit Tests* and *Host Inputs* in
   `WORKFLOW-LOCAL.md`. For each, name what would make it fail for a
   reason that is not a bug.
5. Run the seven Graphviz tests with `dot` on `PATH` and report them.

Stay inside the scope: the tests and the script of the syntax diagram, and
the tests of the `project config` command line. Do not change
`devcapsule/cli_grammar.py`, `config_grammar.py`, `framework.py` or
`project.py`, unless a mutation above exposes a defect; then say so and
keep the change minimal. Do not convert another command. Do not change the
DOT text.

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

1. Commits on `ws-maintenance/config-grammar-props-review`, each message naming
   the component and the evidence, ending with your line:
   `Co-authored-by: Gemini 4 Carbon Antigravity <noreply@google.com>`.
   Keep the human's Git author identity; check `git var GIT_AUTHOR_IDENT`
   first.
2. Push the branch and open one pull request with
   `gh pr create --base ws-maintenance/config-grammar-props --head ws-maintenance/config-grammar-props-review`.
   Title: "Review of the removal of the redundant tests in #94 (PR94.1)".
   The body lists each finding as: what was wrong or unclear, where, what
   you changed, how the test proves it. Separate "changed" from "considered
   and left alone, because". List the proposals you did not implement,
   State the gate result with counts and what was skipped. If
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

https://github.com/mycodespace-ai/devcapsule/pull/94, number 94. Read its diff with `gh pr diff 94`.
