# Review brief for the Codex + GPT-6.2 Astra pair: PR84.2 on the syntax diagram of `project config`

The Claude Code + Claude Fable 5.2 pair opened PR #84, "Make `project config`
eleven commands by purpose, with scope options", from the branch
`ws-maintenance/config-cli` into `release-0.3.1`. You reviewed it in PR #85,
which is merged. The owner then asked for one addition to PR #84:

> use graphviz to generate a syntax diagram for the new config options , and
> also generate a .svg file with the rendered dot

The addition is two commits at the head of `ws-maintenance/config-cli`: one
for the script, its two output files, its tests, the page and the gate hook,
and one for the records. No review of it exists yet. Your job is one
improvement pull request against that branch, for the addition only.

## Your checkout

You are in the git worktree at `/home/devcapsule/worktrees/maintenance-review`,
on the branch `ws-maintenance/config-cli-review`, fast-forwarded to the head
of `ws-maintenance/config-cli`. Work only there. Do not touch the main
checkout at `/workspace/301e4208ef81-ChatGPT_Codex`.

Read first, in this order: `AGENTS.md`, `WORKFLOW.md` topic 9.11 and topic
9.6 rule 6, `WORKFLOW-LOCAL.md` sections *Unit Tests*, *Host Inputs* and
*Pair Review Loop In This Checkout*, then the section "The syntax diagram" of
`engineering-docs/wip/2026-09-18-maintenance/2026-12-02-project-config-command-line.md`,
then `devcapsule-src/scripts/config_syntax_diagram.py`.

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
`PYTEST_ADDOPTS="--basetemp=/tmp/pytest-codex"` and
`DEVCAPSULE_DIFF_BASE=origin/release-0.3.1`.

Graphviz 16.1.2 is installed: `/opt/graphviz/bin/dot`, on `PATH`.

The addition touches:

- `devcapsule-src/scripts/config_syntax_diagram.py`, new: the grammar as
  synopses, the DOT text, the freshness check, the entry layer.
- `docs/reference/project-config-syntax.dot` and
  `docs/reference/project-config-syntax.svg`, new: what the script writes.
- `docs/reference/cli.md`: the image, its alternative text and how to read it.
- `devcapsule-src/tests/unit/scripts/test_config_syntax_diagram.py`, new.
- `devcapsule-src/tests/integration/test_config_syntax_diagram_script.py`, new.
- `devcapsule-src/noxfile.py`: `check_config_syntax_diagram` in the `build`
  and `tests` sessions, and the script under the type check.
  `devcapsule-src/pyproject.toml`: the script in the `mypy` files.
- Records: the slice record, the status file, the changelog entry. They are
  not yours to edit.

The validation commands, verbatim:

    .venv/bin/python -m pytest -q --no-cov tests/unit/scripts/test_config_syntax_diagram.py
    .venv/bin/python -m pytest -q --no-cov -m integration tests/integration/test_config_syntax_diagram_script.py tests/integration/test_project_config_cli.py
    .venv/bin/python scripts/config_syntax_diagram.py --check
    .venv/bin/python -m mypy devcapsule tests scripts/config_syntax_diagram.py noxfile.py
    .venv/bin/python scripts/validate_unittests_follow_conventions.py
    .venv/bin/python -m nox -s build

When you change the grammar or the drawing, write both files again with
`.venv/bin/python scripts/config_syntax_diagram.py` and commit them with the
change. Run `nox -s build` synchronously, in the foreground, before your
final push, and report its result with counts.

Do not build images. Do not start a capsule. Do not run `devcapsule project
run`. The integration tests here start the program only; none launches.

## The task

Review the addition:

    git diff a1a8acba..HEAD -- devcapsule-src docs

Improve it on your branch, focused on exactly these things, in this order:

1. The truth of the drawing. The unit tests prove that the parser of each
   command parses every command line of the grammar. They do not prove that
   the command then accepts it: each command's `run` in
   `devcapsule/commands/project.py` refuses some combinations.
   - For every synopsis of `SYNTAX`, read the command's `configure` and
     `run`. Is every command line the synopsis stands for accepted, given
     names and values that exist? Name each one that is refused for its
     combination of options.
   - Does the drawing leave out a combination that the command accepts and a
     user needs? Does it show an order of words that the parser refuses?
   - Is each sentence of the legend true of every path? Is each sentence of
     the new paragraph in `docs/reference/cli.md` true, and is the
     alternative text of the image accurate?
   - Is a path drawn in orange exactly when it writes the project's shared
     files? Consider `--preview`.
   If the drawing and the program differ, change the drawing. Do not change
   a command.
2. Correctness of the script. `_tokens`, `command_lines` and `_body`: a
   synopsis with an option and its value, an optional value, alternatives
   that join, two synopses that begin alike, the same command in two
   sections. Can two different parts get the same node name? Can the DOT
   text be invalid for a word the notation allows? Is the text a function
   of the grammar alone? `stale`: can it report current files as stale, or
   stale files as current? `main`: what does it leave on disk when Graphviz
   fails?
3. Clarity of the script, its docstrings and its messages. The standard is
   "obviously no deficiencies". The DOT file is kept as a source a person
   reads: is it readable?
4. Test coverage. Add a test where a branch is not exercised. Every test
   must fail if the line it covers is broken. Do not pad.
5. Every test against *Unit Tests* in `WORKFLOW-LOCAL.md`: it lives in the
   mirror and names its unit; it establishes its own precondition, calls
   one public operation and asserts a promised postcondition; its docstring
   states the contract. For each, name what would make it fail for a reason
   that is not a bug. The unit file loads the script from its path and
   imports the program's command classes as the reference: say whether that
   stands under rules 1, 2 and 8. A finding here is a finding; "confined to
   tests" does not dismiss it.
6. The script and its tests against *Host Inputs* in `WORKFLOW-LOCAL.md`,
   rules 1 to 6: name every read of the host outside `main`, every
   parameter default that reads it, every parameter that only a test
   passes, every decision taken inside `main`, and every patch in a test.

Stay inside the addition: the script, its two output files, its tests, the
paragraph in `docs/reference/cli.md` and the hook in `noxfile.py`. Do not
change `devcapsule/`, the grammar of the commands, the help, or a legacy
test file. Do not add a diagram of the advanced commands: the slice record
leaves that to the owner. If you believe a decision of the drawing is wrong,
say why in the PR body and keep your change minimal.

## What you must not do

- Do not edit `CURRENT-STATUS.md` files, `intake-dispositions.md`, the slice
  record, the changelog, the `evidence/` directory, or run
  `devcapsule workflow publish`.
- Do not commit the `website` submodule pointer, `.devcapsule/` files,
  `.idea/` files, `*.egg-info`, `.nox/`, `dist/` or `__pycache__`.
- Do not merge anything. Do not push to `main`, to `release-0.3.1` or to any
  branch other than your review branch.
- Do not rebase or force-push. Do not build images or run capsules.

## Deliverable

1. Commits on `ws-maintenance/config-cli-review`, each message naming the
   component and the evidence, ending with your `Co-Authored-By:` line:
   `Co-Authored-By: GPT-6.2 Astra Codex <noreply@openai.com>`. Keep the
   human's Git author identity; check `git var GIT_AUTHOR_IDENT` first.
2. Push the branch and open one pull request with
   `gh pr create --base ws-maintenance/config-cli --head ws-maintenance/config-cli-review`.
   Title: "Correctness, clarity and coverage review of the syntax diagram in #84 (PR84.2)".
   The body lists each finding as: what was wrong or unclear, where, what
   you changed, how the test proves it. Separate "changed" from "considered
   and left alone, because". List the proposals you did not implement.
   State the gate result with counts and what was skipped. If you find
   nothing to change, say so in your final report and open no empty pull
   request.
3. Print the PR URL as the last line of your output, or "NO PR" if you
   opened none.

Write the PR body and your report at about 80% ASD-STE100: one fact per
sentence, about twenty words, active voice. Every claim about behavior must
be backed by a test or a command you ran.

If you cannot proceed, because of a blocker like network or credentials,
stop and say exactly what blocked you. Do not work around a blocker.
