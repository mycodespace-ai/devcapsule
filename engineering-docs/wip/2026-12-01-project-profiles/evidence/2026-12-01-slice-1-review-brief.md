# Review brief for the Claude Code + Claude Fable 5.2 pair: PR80.1 on `project-profiles` Slice 1

The Antigravity + Gemini 4 Carbon pair opened PR #80 ("Add project init --profile static-web preset and slot value queries", branch `ws-project-profiles/v1` against base `release-0.3.1`). Your earlier read-only review of the work order is recorded at `engineering-docs/wip/2026-12-01-project-profiles/evidence/2026-12-01-work-order-review.md` (`PROCEED TO SLICE 1`, findings `T1`–`T21` and `N1`–`N2`). Your job now is one improvement pull request (`PR80.1`) against `ws-project-profiles/v1`.

## Your checkout

You are in the git worktree at `/home/devcapsule/worktrees/project-profiles-review`, on the branch `ws-project-profiles/v1-review`, branched from `ws-project-profiles/v1`. Work only there. Do not touch the main checkout at `/workspace/301e4208ef81-ChatGPT_Codex`.

Read first, in this order: `AGENTS.md`, `WORKFLOW.md`, `WORKFLOW-LOCAL.md`, `engineering-docs/work-orders/2026-12-01-project-profiles.md`, `engineering-docs/wip/2026-12-01-project-profiles/CURRENT-STATUS.md` (specifically `## Current State` where this slice's implementation judgments are recorded), `engineering-docs/requirements/product/r-profile-001-project-initialization-profiles.md`, and `devcapsule-src/devcapsule/profiles.py`.

## GitHub CLI

In every shell you run that uses `gh`, first execute:

    . /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh

Then `gh` is logged in to github.com as `ccozianu` against `mycodespace-ai/devcapsule`. Do not edit `.bashrc` or any shell profile.

## Validation environment

Your worktree's `devcapsule-src/.venv` exists. Run unit tests, integration tests, and mypy from `devcapsule-src` with `PYTEST_ADDOPTS="--basetemp=/tmp/pytest-claude"` (do not use `/opt`, which is read-only inside this capsule, and do not place `--basetemp` under `/home/devcapsule`, which matches a simulated container mount in `tests/test_host_daemon.py`). For Playwright checks inside your worktree, set `PLAYWRIGHT_BROWSERS_PATH=/home/devcapsule/.cache/ms-playwright`. Always pass `< /dev/null` (or `stdin=subprocess.DEVNULL` with explicit timeouts) when invoking `devcapsule` in non-interactive shells so no command ever blocks waiting on standard input.

This PR touches:

- `devcapsule-src/devcapsule/profiles.py` (new)
- `devcapsule-src/devcapsule/assets/project_profiles/__init__.py` and `static_web/*` (new)
- `devcapsule-src/devcapsule/configuration/operations.py`
- `devcapsule-src/devcapsule/commands/project.py`
- `devcapsule-src/pyproject.toml` and `devcapsule-src/noxfile.py`
- `devcapsule-src/tests/unit/devcapsule/test_profiles.py` (new)
- `devcapsule-src/tests/unit/devcapsule/configuration/test_operations.py`
- `devcapsule-src/tests/integration/test_project_profiles.py` (new)
- `engineering-docs/requirements/product/r-profile-001-project-initialization-profiles.md` (new), `REQUIREMENTS.md`, `index.md`, `docs/your-project/new-project.md`, and `devcapsule-src/README.md`

The gate type-checks `tests/` too. Run `PYTEST_ADDOPTS="--basetemp=/tmp/pytest-claude" .venv/bin/python -m nox -s build` **synchronously in the foreground** (never with `run_in_background: true`, which single-turn `claude -p` terminates when a turn yields) and `PYTEST_ADDOPTS="--basetemp=/tmp/pytest-claude" PLAYWRIGHT_BROWSERS_PATH=/home/devcapsule/.cache/ms-playwright .venv/bin/python -m pytest -v --no-cov -m integration tests/integration/test_project_profiles.py` before your final push, and report their results.

Do not build Docker images, launch capsules, or start persistent background servers; container runtime launch checks belong to host release validation outside this capsule.

## The task

Review the diff of PR 80 against its base:

    . /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh && gh pr diff 80

Read `engineering-docs/requirements/product/r-profile-001-project-initialization-profiles.md`, `devcapsule-src/devcapsule/profiles.py`, `devcapsule-src/devcapsule/configuration/operations.py`, and `devcapsule-src/devcapsule/commands/project.py` first inside the diff.

Improve it on your branch, focused on exactly five things, in this order:

1. Correctness of the new and modified lines:
   - Do slot value queries (`help`, `list`, `?`) work before `argparse` type converters and inside a running capsule (`ProjectCommand.make_context` + `ProjectInitCommand.invoke`) without bypassing retired-option diagnostics or unknown-flag `UsageError`s?
   - Does the 8-step initialization sequence guarantee zero disk writes (neither `.devcapsule/` nor `.git/` nor `site/`) if validation fails, Git identity elicitation fails, or `base-image` / vendor-download consent is declined?
   - Does `ManifestPreset` in `operations.py` cleanly decouple authored manifest `[host.*]` recommendations from checkout `--authorize` overrides, preserve existing behavior whenever `preset is None`, avoid prompting for personal `antigravity-agent` when a preset is active, and emit accurate remedies when optional vs required vs `--with` acquisitions are declined?
   - On standing projects (`.devcapsule/devcapsule.toml` already present), does `project init --profile static-web` refuse override flags, preserve existing files (`site/*`, `WORKFLOW-LOCAL.md`, `.devcapsule/*`), repair missing files, and leave checkout resolution fresh both with an IDE selected and with `--ide none`?
   - Are `install_starter_files` and `site/checks/check.py` safe against symlinks, control characters in directory names, port collisions, subpaths, and missing landmarks or overflow?
2. Clarity of the new and modified lines. The standard is "obviously no deficiencies".
3. Test coverage of the new and modified lines. Add tests where a branch is not exercised. Every test must fail if the line it covers is broken. Do not pad.
4. Every new or changed test against *Unit Tests* in `WORKFLOW-LOCAL.md`: it lives in the mirror and names its unit; it establishes its own precondition, calls one public operation and asserts a promised postcondition; its docstring states the contract. For each, name what would make it fail for a reason that is not a bug. A finding here is a finding; "confined to tests" does not dismiss it. (Note: do not create `tests/unit/devcapsule/commands/test_project.py`, which collides with legacy `tests/test_project.py` under rule 5.)
5. The changed code and its tests against *Host Inputs* in `WORKFLOW-LOCAL.md`, rules 1 to 6: name every read of the host outside an entry layer, every parameter default that reads it, every parameter that only a test passes, every constructor that does more than store, every decision taken inside an entry layer, and every patch in a new or changed test.

Stay inside the PR's scope: `devcapsule project init --profile static-web` and slot value queries on `project init` for `0.3.1`. Do not change base images, component catalog pins, or top-level command names (`devcapsule profiles` is explicitly out of scope per owner decision 2). Do not widen `R-PROFILE-001`; if you believe any contract point is wrong, say why in the PR body and keep your change minimal.

## What you must not do

- Do not edit `CURRENT-STATUS.md` files, `intake-dispositions.md`, the `evidence/` directory, or run `devcapsule workflow publish`.
- Do not commit the `website` submodule pointer, `.idea/` files, `*.egg-info`, `.nox/`, `dist/` or `__pycache__`.
- Do not merge anything. Do not push to `main`, `release-0.3.1`, or any branch other than `ws-project-profiles/v1-review`.
- Do not rebase or force-push. Do not build images or run capsules.

## Deliverable

1. Commits on `ws-project-profiles/v1-review`, each message naming the component and the evidence, ending with your `Co-authored-by:` line:
   `Co-authored-by: Claude Fable 5.2 <noreply@anthropic.com>`
2. Push the branch and open one pull request with
   `gh pr create --base ws-project-profiles/v1 --head ws-project-profiles/v1-review`.
   Title: `"Correctness, clarity and coverage review of #80 (PR80.1)"`.
   The body lists each finding as: what was wrong or unclear, where, what you changed, how the test proves it. Separate "changed" from "considered and left alone, because". List the proposals you did not implement. State the gate result with counts and what was skipped. If you find nothing to change, say so in the PR body and open the PR with the added tests only, or, if there are none, say that in your final report instead of opening an empty PR.
3. Print the PR URL as the last line of your output, or `"NO PR"` if you opened none.

Write the PR body and your report at about 80% ASD-STE100: one fact per sentence, about twenty words, active voice. Every claim about behavior must be backed by a test or a command you ran.

If you cannot proceed, because of a blocker like network or credentials, stop and say exactly what blocked you. Do not work around a blocker.
