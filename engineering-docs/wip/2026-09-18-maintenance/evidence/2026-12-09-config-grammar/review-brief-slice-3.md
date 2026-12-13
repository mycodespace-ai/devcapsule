# Review brief for the Antigravity + Gemini 4 Carbon pair: the rest of `project config` in the grammar

The Claude Code + Claude Fable 5.2 pair opened the pull request named in the
last section of this brief, from the branch
`ws-maintenance/config-grammar-advanced` into `ws-maintenance/config-grammar`.
No review of it exists yet. Your job is one improvement pull request against
that branch.

## Background

This is slice 3 of the owner's experiment. Slices 1 and 2, PR #92 with PR #94,
made the eleven ordinary commands of `devcapsule project config` one grammar,
`CONFIG`, and removed the tests it made redundant. You reviewed them in
PR #93 and PR #95. The owner then ruled: "let's finish project config, it
should all be folded into ebnf". This pull request writes every other
command of `project config` that takes a command line in a second grammar
value, `ADVANCED`, and parses them with it.

## Your checkout

You are in the git worktree at `/home/devcapsule/worktrees/maintenance-review`,
on the branch `ws-maintenance/config-grammar-advanced-review`, branched from
`ws-maintenance/config-grammar-advanced`. Work only there. Do not touch the
main checkout at `/workspace/301e4208ef81-ChatGPT_Codex`.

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

The committed files `docs/reference/project-config-syntax.dot` and `.svg`
must stay byte for byte as they are: `scripts/config_syntax_diagram.py
--check` proves it. Do not render them again. They draw `CONFIG` only.

The validation commands, verbatim:

    env -u DEVCAPSULE_NESTED_USER .venv/bin/python -m pytest -q --no-cov tests/unit/scripts tests/unit/devcapsule/test_cli_grammar.py tests/unit/devcapsule/configuration/test_config_grammar.py tests/unit/devcapsule/commands/test_framework.py
    env -u DEVCAPSULE_NESTED_USER .venv/bin/python -m pytest -q --no-cov -m integration tests/integration/test_project_config_cli.py
    env -u DEVCAPSULE_NESTED_USER .venv/bin/python -m pytest -q --no-cov -m legacy tests/test_retired_spellings.py tests/test_software_approvals.py tests/test_owner_commands.py tests/test_checkout_environment.py
    env -u DEVCAPSULE_NESTED_USER .venv/bin/python scripts/config_syntax_diagram.py --check
    env -u DEVCAPSULE_NESTED_USER .venv/bin/python -m mypy devcapsule tests
    env -u DEVCAPSULE_NESTED_USER .venv/bin/python scripts/validate_unittests_follow_conventions.py
    env -u DEVCAPSULE_NESTED_USER .venv/bin/python -m nox -s build

Run `nox -s build` synchronously, in the foreground, before your final push,
and report its result with counts. The gate type-checks `tests/` too.

Do not run `devcapsule project run`. Do not start a capsule or a container.
Do not build an image.

## What the pull request changes

- `devcapsule/cli_grammar.py` gains two things.
  - `Rest(dest, metavar)`: a standalone `--` and one or more tokens after
    it, taken as they are. On a command with a `Rest`, `_split` returns
    those tokens apart from the words. On any other command they stay
    words, as before.
  - A refusal may name an option that no use takes. `former_options` lists
    them. `_split` reads such an option as a flag, so that the line has no
    derivation and the refusal's sentence is given.
  - `_State` and `_derive` were rewritten around `dataclasses.replace` and a
    `_Line` value. `brief` shows a scoped use as its selector without the
    optional companions.
- `devcapsule/configuration/config_grammar.py` gains `ADVANCED`, with the
  root of `CONFIG` and three sections: "Advanced" (`env set`, `env unset`,
  `env list`, `env add`, `env remove`, `docker-args set`, `docker-args list`,
  `docker-args clear`, `approve`, `trust list`, `console list`,
  `console apply`, `console discard`), "Earlier spellings, still accepted"
  (`omit`, `restore`, `unbind`, `require`, `offer`, `drop`, `recommend`) and
  "Recovery" (`capabilities`, which no help lists). A command under a group
  is named with the group.
- `devcapsule/commands/framework.py`: `GrammarCommand.syntax` names the
  command in the grammar when it differs from `name`.
  `grammar_help_sections` leaves out a section without rows.
- `devcapsule/commands/project.py`: those 21 commands are `GrammarCommand`s
  of `ADVANCED` and have no `configure`. `ConfigGroup.advanced_sections`
  is `grammar_help_sections(ADVANCED)`. `_OwnerEnvironmentCommand`,
  `_add_scope_options` and the checks that the grammar now makes are gone.
  `ProjectGroup.make_context` gives the sentence of a retired option of
  `capabilities` before the launcher check, from the grammar.
- `scripts/config_syntax_diagram.py` draws a `Rest` as one box.
- The retired commands (`list`, `resolve`, `need`, `unset`, `set-env`, ...,
  `agent add`, `tool omit`) are not in a grammar. They take any command line
  and answer with their replacement.

The behavior changes that the author knows:

1. `config --help --advanced` lists the advanced commands one row per use,
   16 rows, where it had six compact rows.
2. The `--help` page of each converted command is the grammar's page.
3. A repeated option is refused on these commands too.
4. Five run-time refusals are now refusals of the grammar, with the same
   sentence and exit status 2, followed by the usage line: `env set` with
   VALUE and `--from-host`; `env add` without a scope; `docker-args set`
   without options; `approve --all NAME`; `capabilities` without
   `--recover`. They are given before the project is read.
5. `env add` without a NAME and without a scope gives the scope sentence.
6. `docker-args set WORD -- OPTIONS` says that the arguments fit no form.

## The task

Review the diff with `gh pr diff`.

Focus on exactly these things, in this order:

1. Equivalence. For each of the 21 converted commands, compare the removed
   `configure` (read it with `git show origin/ws-maintenance/config-grammar:devcapsule-src/devcapsule/commands/project.py`)
   with its `CommandSyntax`: every position, its arity, every option, every
   destination that `run` reads. Report each command line that the earlier
   parser accepted and the grammar refuses, and each the grammar accepts
   and the earlier parser refused, beyond the six listed above. Decide for
   each whether it is a defect.
2. `Rest`. Is the reading of `--` right on a command with a `Rest` and
   unchanged on every other command? Try: no `--`; `--` with nothing after
   it; a second `--`; `--help` and `-h` after `--`; an option of the command
   after `--`. `project run` is to take a `Rest` in a later slice, as
   `Opt(Rest(...))` beside words and options: say whether this design
   serves it, without converting it.
3. Former options. Is "an option that only a refusal names is read as a
   flag" sound? Name a command line on which it gives a wrong or
   misleading sentence, if one exists. Check `capabilities` inside a
   capsule: `tests/test_retired_spellings.py` covers it.
4. `require`, `offer` and `drop`: the word `env` selects the first use.
   Check `require env`, `require env NAME --unverified`, `require tool X`,
   `drop env NAME --because r`.
5. Mutations. Apply each in your worktree, run the tests, report the test
   that fails, restore. Where none fails, add the smallest test in the
   right tier.
   - `ADVANCED` loses a command.
   - A converted class names the wrong `syntax`.
   - `env add` loses its `Scoped` wrapper.
   - `Rest` accepts an empty rest.
   - `_split` sends the tokens after `--` to the words on a command with a
     `Rest`.
   - `docker-args set` run ignores `docker_options`.
   - `approve` with NAME approves everything.
   - `grammar_help_sections` keeps a section without rows.
6. Every new or changed test against *Unit Tests* and *Host Inputs* in
   `WORKFLOW-LOCAL.md`. The test of the command tree is in
   `tests/unit/devcapsule/configuration/test_config_grammar.py` because
   `tests/test_project.py`, a legacy file about another module, blocks the
   name `tests/unit/devcapsule/commands/test_project.py`. Say whether that
   place is acceptable.
7. Two grammar values, `CONFIG` and `ADVANCED`, against one value with a
   mark on its advanced sections. The author chose two so that the drawing,
   the console channel's constants and the tests that walk `CONFIG` stay as
   they are. Say whether one value would be clearer, and what it would
   cost. Do not make that change; propose it.

Stay inside the scope: `cli_grammar.py`, `config_grammar.py`,
`framework.py`, the `project config` commands in `project.py`, the diagram
script, and their tests. Do not convert a command outside `project config`.
Do not change the DOT text. Do not change `CONFIG`.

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

1. Commits on `ws-maintenance/config-grammar-advanced-review`, each message
   naming the component and the evidence, ending with your line:
   `Co-authored-by: Gemini 4 Carbon Antigravity <noreply@google.com>`.
   Keep the human's Git author identity; check `git var GIT_AUTHOR_IDENT`
   first.
2. Push the branch and open one pull request with
   `gh pr create --base ws-maintenance/config-grammar-advanced --head ws-maintenance/config-grammar-advanced-review`.
   Title: "Review of the rest of project config in the grammar (PR96.1)".
   The body lists each finding as: what was wrong or unclear, where, what
   you changed, how the test proves it. Separate "changed" from "considered
   and left alone, because". List the proposals you did not implement.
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

https://github.com/mycodespace-ai/devcapsule/pull/96, number 96. Read its diff with `gh pr diff 96`.
