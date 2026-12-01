# Workstream Current Status: Project Initialization Profiles

Mnemonic: `project-profiles`

Start date: 2026-12-01

State: paused at integration handoff 2026-12-01; [PR #80](https://github.com/mycodespace-ai/devcapsule/pull/80) (`ws-project-profiles/v1` → `release-0.3.1`) ready for owner merge after Claude Fable 5.2 Pair Review ([PR #81](https://github.com/mycodespace-ai/devcapsule/pull/81) accepted without a round and merged at `cb20444f`) and green full gate

Definition read: WORKFLOW.md@196d3760f99e, WORKFLOW-LOCAL.md@5787d0e0395f

Branch association: `ws-project-profiles/v1` from `origin/release-0.3.1` (`c226c47d`)

Integration target: `release-0.3.1`

Delivery method: pull request, merge commit; Pair Review with Claude Code (`claude-fable-5-2`, `--effort high`); owner merges PR #80

Requirements: `R-PRODUCT-001`, `R-PRODUCT-002`, `R-PRODUCT-004`, `R-CONFIG-001`, `R-GIT-001`, `R-DOCS-002`, and `R-PROFILE-001`

## Goal

Deliver [Work Order: Project Initialization Profiles (`--profile static-web`)](../../work-orders/2026-12-01-project-profiles.md) for `0.3.1`: `devcapsule project init --profile static-web` (composing host Git check and `.git/config` author setup, `initialize_project`, shared IDE/provider and host preview recommendations, `multiple-streams` `bootstrap_project`, and an embedded HTML/CSS/JS + Playwright-checked `site/` starter) plus slot-level value queries (`--profile help` / `list` / `'?'` and sibling `init` catalog flags).

## Current State

- 2026-12-01. Completed the Slice 1 Pair Review Loop ([PR #80](https://github.com/mycodespace-ai/devcapsule/pull/80) / [PR #81 (`PR80.1`)](https://github.com/mycodespace-ai/devcapsule/pull/81), [assessment](evidence/2026-12-01-slice-1-review.md)) with Claude Code (`claude-fable-5-2`, `--effort high`, session `75be0622-f2fe-45a3-84aa-4fad1b1f902f`, exit `0`):
  - Accepted PR #81 at `2a1a8050` without a revision round and merged into `ws-project-profiles/v1` at `cb20444f` ([comment](https://github.com/mycodespace-ai/devcapsule/pull/81#issuecomment-7304480962)).
  - Merged six correctness fixes (`check_starter_destinations` before first prompt/write, `_without_acquisition` selection-aware remedies for required/offered/IDE/`--with`, HTML escaping in `.html` starter templates, and exact URL loading + `ThreadingHTTPServer` + `PlaywrightError` handling in `site/checks/check.py`), five clarity improvements (`InitializeReport.summary_lines()`, `PlatformNote` predicates, `project_platform(directory)` lock lookup, single-pass `init_slot_queries`, and single-point preset selection in `initialize_project`), single-action Hoare-triple unit test splits, and 12 additional branch tests verified against 16 revert mutations.
  - Final full gate on merged `ws-project-profiles/v1` (`cb20444f`):
    - `nox -s build`: passed (`build`: **3,470** unit tests passed, 1 skipped, 514 deselected, 1 xfailed, 1 xpassed; `mypy` clean on 381 files; `validate_unittests_follow_conventions.py` `0` breaches; CLI smoke + `dist/devcapsule-local.pex` build & smoke passed; `website` `check:content` passed across **249 pages**; `webconsole`: **474** tests passed + `mypy` clean on 9 files).
    - `pytest -m integration tests/integration/test_project_profiles.py`: **17 passed**, 0 skipped (live Playwright 1.63.0 + headless Chromium + real PTY).
    - Rebuilt `dist/devcapsule-local.pex project init --profile static-web --offer none --authorize base-image default`: exited `0` in `<2s`.
  - Recorded seven out-of-scope review proposals from `PR80.1` in [2026-12-01-slice-1-review.md](evidence/2026-12-01-slice-1-review.md) (value-injected capsule `CONTEXT_PATH`, fresh-init `--authorize` remedy wording, per-checkout `init` omission flag, catalog-derived version labels in `CAPABILITY_DESCRIPTIONS`, required `ManifestPreset` fields, pure `should_resolve`/`git init` command-list helpers, and Playwright in the review-worktree bootstrap recipe).
- 2026-12-01. Implemented Slice 1 (`89c53606`) after completing the `claude-fable-5-2` (`--effort high`) work-order review ([assessment](evidence/2026-12-01-work-order-review.md), `PROCEED TO SLICE 1`) and resolving all six owner product and routing decisions in [the work order](../../work-orders/2026-12-01-project-profiles.md).

## Planned Next Step

1. Owner reviews the four recorded implementation judgments and merges [PR #80](https://github.com/mycodespace-ai/devcapsule/pull/80) into `release-0.3.1` with a merge commit; afterward, conclude or forward-port to `main` during `0.3.1` release reconciliation (`WORKFLOW.md` topic 11).

## Open Threads

- **Awaiting the human:** Review and merge of [PR #80](https://github.com/mycodespace-ai/devcapsule/pull/80) into `release-0.3.1`.
- **Weighed and unresolved:** Seven out-of-scope `PR80.1` follow-up proposals recorded in [2026-12-01-slice-1-review.md](evidence/2026-12-01-slice-1-review.md) for post-`0.3.1` CLI/catalog work.
- **Deliberately not preserved:** Removed temporary review worktree `/home/devcapsule/worktrees/project-profiles-review` after merging PR #81; left the raw `website` gitlink pointer difference in the main checkout (`3de4a110` vs `eb253238`) unstaged and untouched per `WORKFLOW-LOCAL.md`.

## Workstream Document Index

- [Current status](CURRENT-STATUS.md) — active state, tasks, and open threads
- [Project initialization profiles work order](../../work-orders/2026-12-01-project-profiles.md) — binding scope and six owner decisions
- [Work-order review brief](evidence/2026-12-01-work-order-review-brief.md) — `claude-fable-5-2` (`--effort high`) work-order review instructions
- [Work-order review assessment](evidence/2026-12-01-work-order-review.md) — `claude-fable-5-2` (`--effort high`) findings (`T1`–`T21`, `N1`–`N2`) and `PROCEED TO SLICE 1` verdict
- [Slice 1 review brief](evidence/2026-12-01-slice-1-review-brief.md) — `claude-fable-5-2` (`--effort high`) Pair Review instructions for PR #80 (`PR80.1`)
- [Slice 1 Pair Review assessment](evidence/2026-12-01-slice-1-review.md) — PR #81 (`PR80.1`) acceptance, merged fixes, unimplemented proposals, and final gate counts
- [Intake dispositions](intake-dispositions.md) and [intake](intake/README.md) — coordination queue and log
