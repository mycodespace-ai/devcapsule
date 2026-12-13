# Review brief for the Codex + GPT-6.2 Astra pair: PR84.1 on the `project config` command line

The Claude Code + Claude Fable 5.2 pair opened PR #84, "Make `project config`
eleven commands by purpose, with scope options", from the branch
`ws-maintenance/config-cli` into `release-0.3.1`. You were the design partner
of this slice on 2026-12-02; your report is in the repository. No code review
of it exists yet. Your job is one improvement pull request against that
branch.

## Your checkout

You are in the git worktree at `/home/devcapsule/worktrees/maintenance-review`,
on the branch `ws-maintenance/config-cli-review`, branched from
`ws-maintenance/config-cli`. Work only there. Do not touch the main checkout
at `/workspace/301e4208ef81-ChatGPT_Codex`.

Read first, in this order: `AGENTS.md`, `WORKFLOW.md` topic 9.11,
`WORKFLOW-LOCAL.md` sections *Unit Tests*, *Host Inputs* and *Pair Review Loop
In This Checkout*, then
`engineering-docs/wip/2026-09-18-maintenance/2026-12-02-project-config-command-line.md`,
the slice record with the grammar, the decisions and the judgments left to
the owner, then your own report
`engineering-docs/wip/2026-09-18-maintenance/evidence/2026-12-02-config-cli/design-consult-report.md`,
then the module docstring of
`devcapsule-src/devcapsule/configuration/console_channel.py`, which is the
contract of the console's requests.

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

This PR touches:

- `devcapsule/commands/framework.py`: grouped help, `--help --advanced`.
- `devcapsule/configuration/choices.py`, new: what `show --choices` answers.
- `devcapsule/commands/project.py`: the `config` adapters.
- `devcapsule/configuration/console_channel.py` and
  `devcapsule/commands/_console_channel.py`: the classification of the
  console's requests and the applying of a kept request.
- `devcapsule/configuration/owner_commands.py`: `declared_as` on a drop, two
  messages. `devcapsule/configuration/listing.py` and `operations.py`: one
  remedy each.
- `devcapsule-webconsole/devcapsule_webconsole/configuration.py` and
  `CONFIGURATION-CHANNEL.md`: the console's copy of the vocabulary.
- Tests: `tests/unit/devcapsule/commands/test_framework.py`,
  `tests/unit/devcapsule/configuration/test_choices.py`, new,
  `tests/unit/devcapsule/configuration/test_console_channel.py`,
  `tests/unit/devcapsule/commands/test_console_channel.py`,
  `tests/unit/devcapsule/configuration/test_operations.py`,
  `tests/integration/test_project_config_cli.py`, new, and
  `devcapsule-webconsole/tests/test_configuration_channel.py`.
- `docs/`, thirteen pages, and `devcapsule-src/README.md`.

The validation commands, verbatim:

    .venv/bin/python -m pytest -q --no-cov tests/unit/devcapsule/commands/test_framework.py tests/unit/devcapsule/configuration/test_choices.py tests/unit/devcapsule/configuration/test_console_channel.py tests/unit/devcapsule/commands/test_console_channel.py
    .venv/bin/python -m pytest -q --no-cov -m integration tests/integration/test_project_config_cli.py tests/integration/test_console_channel_cli.py
    .venv/bin/python -m mypy devcapsule tests
    .venv/bin/python scripts/validate_unittests_follow_conventions.py
    .venv/bin/python -m nox -s build

Run `nox -s build` synchronously, in the foreground, before your final push,
and report its result with counts. The gate type-checks `tests/` too.

Do not build images. Do not start a capsule. Do not run `devcapsule project
run`. The integration tests here start the program only; none launches.

## The task

Review the diff of PR 84 against its base:

    gh pr diff 84

Read `devcapsule/configuration/console_channel.py` first, then
`devcapsule/commands/project.py` from `_project_choices` to the end of
`ConfigGroup`, then `devcapsule/configuration/choices.py`.

Improve it on your branch, focused on exactly these things, in this order:

1. Correctness of the new and modified lines.
   - The console boundary. Can any request written from inside a capsule
     now edit the project's shared files, or widen the next launch without
     the host's confirmation, that could not before this PR? Consider every
     verb that gained an option, `--flag=value`, abbreviations, a scope
     option after `--`, repeated options, `env add`, and tokens that
     argparse would attach to another option. Is `edits_the_project` the
     same in the launcher and in the web console package? Does
     `apply_deferred` cover the request kept before the upgrade, at
     `console apply` and at the launch-time confirmation in
     `commands/_run_flow.py`?
   - `forget`. Does it remove exactly one answer? Can a name that is both a
     value and a binding, or a retired authorization name, forget the wrong
     one or two at once? Is a mistyped name ever reported as forgotten? Is
     the record written when nothing changed?
   - `add` and `remove` with several capabilities: all or none, in the
     checkout and in the project. Does `remove --required` or `--offered`
     ever remove a declaration of the other scope, also for an alias and for
     a name with a minimum?
   - `--recommended`, `--because` and `--preview`: is each refused where it
     does nothing, and does `--preview` ever write?
   - The earlier spellings: does each still do what it did, with the exit
     status and the messages the legacy tests pin?
   - `show --choices`: inside a capsule, in a project without an IDE, with
     an offer the catalog does not know, with a name of two kinds. Does it
     ever write, recover an interrupted activation or register a checkout?
   - The help: can a visible command be missing from both `--help` and
     `--help --advanced`? Does `--advanced` change anything but the help?
2. Clarity of the new and modified lines. The standard is "obviously no
   deficiencies". This includes every help line and every message a user
   reads: is it true, and does it name a command that exists?
3. Test coverage of the new and modified lines. Add tests where a branch is
   not exercised. Every test must fail if the line it covers is broken. Do
   not pad.
4. Every new or changed test against *Unit Tests* in `WORKFLOW-LOCAL.md`:
   it lives in the mirror and names its unit; it establishes its own
   precondition, calls one public operation and asserts a promised
   postcondition; its docstring states the contract. For each, name what
   would make it fail for a reason that is not a bug. A finding here is a
   finding; "confined to tests" does not dismiss it.
5. The changed code and its tests against *Host Inputs* in
   `WORKFLOW-LOCAL.md`, rules 1 to 6: name every read of the host outside an
   entry layer, every parameter default that reads it, every parameter that
   only a test passes, every constructor that does more than store, every
   decision taken inside an entry layer, and every patch in a new or changed
   test.
6. The documentation in `docs/`: every command it shows must be one the
   program accepts, spelled as the help spells it.

Stay inside the PR's scope: the vocabulary of `devcapsule project config`,
its help, its discovery, and the console channel's reading of that
vocabulary. Do not change the flags of `project init` or `project run`, the
manifest format, the checkout record, defaults or consent rules. Do not
remove the earlier spellings and do not edit a legacy test file: both are
the owner's to rule on, and the slice record says why. Do not rename the
commands. If you believe a name or a decision of the grammar is wrong, say
why in the PR body and keep your change minimal.

## What you must not do

- Do not edit `CURRENT-STATUS.md` files, `intake-dispositions.md`, the
  `evidence/` directory, or run `devcapsule workflow publish`.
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
   Title: "Correctness, clarity and coverage review of #84 (PR84.1)".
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
