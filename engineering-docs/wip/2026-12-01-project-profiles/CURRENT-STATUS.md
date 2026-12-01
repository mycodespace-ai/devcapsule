# Workstream Current Status: Project Initialization Profiles

Mnemonic: `project-profiles`

Start date: 2026-12-01

State: active 2026-12-01; Slice 1 implemented and local gates green (`nox -s build` + `test_project_profiles.py`); opening PRn and starting `claude-fable-5-2` (`--effort high`) Pair Review (`PRn.1`) next

Definition read: WORKFLOW.md@196d3760f99e, WORKFLOW-LOCAL.md@5787d0e0395f

Branch association: `ws-project-profiles/v1` from `origin/release-0.3.1` (`c226c47d`)

Integration target: `release-0.3.1`

Delivery method: pull request, merge commit; Pair Review with Claude Code (`claude-fable-5-2`, `--effort high`); owner merges PRn

Requirements: `R-PRODUCT-001`, `R-PRODUCT-002`, `R-PRODUCT-004`, `R-CONFIG-001`, `R-GIT-001`, `R-DOCS-002`, and `R-PROFILE-001`

## Goal

Deliver [Work Order: Project Initialization Profiles (`--profile static-web`)](../../work-orders/2026-12-01-project-profiles.md) for `0.3.1`: `devcapsule project init --profile static-web` (composing host Git check and `.git/config` author setup, `initialize_project`, shared IDE/provider and host preview recommendations, `multiple-streams` `bootstrap_project`, and an embedded HTML/CSS/JS + Playwright-checked `site/` starter) plus slot-level value queries (`--profile help` / `list` / `'?'` and sibling `init` catalog flags).

## Current State

- 2026-12-01. Implemented Slice 1 (`devcapsule/profiles.py`, `devcapsule/assets/project_profiles/static_web/*`, `ManifestPreset` in `configuration/operations.py`, `--profile` + slot `help`/`list`/`?` queries in `commands/project.py`, `noxfile.py` smoke checks, `R-PROFILE-001`, `docs/your-project/new-project.md`, `devcapsule-src/README.md`, `tests/unit/devcapsule/test_profiles.py`, `tests/unit/devcapsule/configuration/test_operations.py`, and `tests/integration/test_project_profiles.py`):
  - Local gates passed: `nox -s build` (`build`: 3,421 unit tests, `mypy` on 381 files, `0` convention breaches, CLI smoke, PEX build + smoke, and `website` content contract across 249 pages; `webconsole`: 474 tests + `mypy` on 9 files) and `pytest -m integration tests/integration/test_project_profiles.py` (6 passed, including real PTY prompt sequence and Playwright Chromium desktop/mobile/overflow verification).
  - Implementation judgments recorded for review:
    1. When `ManifestPreset` is active on a fresh initialization, `_elicit_owner_selection` suppresses the personal default-agent (`antigravity-agent`) prompt even when the user overrides `--offer` (such as `--offer codex-agent` or `--offer none`), because `--profile` already settles the agent selection explicitly.
    2. When a user declines the host Git identity (`no`), `git-user-name` and `git-user-email` require explicit non-empty answers rather than falling back to the declined host values on an empty `Enter`.
    3. `docs/your-project/new-project.md` carries the user-facing `--profile static-web` and slot-query documentation on `release-0.3.1` (`R-DOCS-002`, `R-PRODUCT-002`), verified against `website` `check:content`.
- 2026-12-01. Completed the `claude-fable-5-2` (`--effort high`, session `de05868c-321f-4b9b-b70c-61dfb6393a70`, exit `0`) review of [the work order](../../work-orders/2026-12-01-project-profiles.md) ([assessment](evidence/2026-12-01-work-order-review.md)):
  - Verdict: **`PROCEED TO SLICE 1`** (zero contradictions among the six owner decisions; zero manifest/lock/checkout schema changes).
  - Incorporated twenty-one technical remedies (`T1`–`T21`: pre-`argparse` and in-capsule slot-query handling, strict consent-first write ordering before `git init`/`site/`, `ManifestPreset` on `InitializeRequest` decoupling manifest host recommendations from `--authorize` checkout overrides, non-destructive standing-project re-runs, canonical `--require` merging and `--offer` replacement, `_with_default_agent` guard when policy already offers/requires `antigravity-agent`, `check.py.asset` packaging for `mypy` + wheel/PEX, and legacy-test-mirror avoidance) and two platform disclosures (`N1` `linux-arm64` `--unverified` requirement; `N2` macOS Docker Desktop bridge substitution).
- 2026-12-01. Iteratively resolved all six product and routing decisions with the owner (recorded in [the work order](../../work-orders/2026-12-01-project-profiles.md) before retiring capsule decision document `2026-12-01-project-profiles-work-order.json`):
  1. `1A`: `static-web` only for `0.3.1` with an embedded neutral HTML/CSS/JS `site/` starter and generic Playwright `site/checks/check.py` behind an extensible starter-materializer boundary.
  2. Slot-level `help` / `list` / `'?'` value queries on `project init` instead of adding a new top-level `profiles` command in `0.3.1`.
  3. Host `git` check on `PATH`, interactive confirmation of host `user.name`/`user.email` (or elicitation when absent/declined), `git init -b main`, repository-local `.git/config` seeding, `creator = mailto:<email>`, and suppression of host-recommendation authoring prompts.
  4. Require `node` + `browser-automation`, offer all three agents (`antigravity-agent`, `claude-code-agent`, `codex-agent`) pinned in the shared lock, recommend/select `frontend-ide` = `codium`, skip `graphviz`, and recommend + adopt `network = "host"` and `host-browser = true` with explicit disclosure and CLI override support.
  5. Default to `multiple-streams` workflow with local-first classroom startup guidance and runnable validation commands in `WORKFLOW-LOCAL.md`.
  6. Develop on `ws-project-profiles/v1` off `origin/release-0.3.1` (`c226c47d`), with `claude-fable-5-2` (`--effort high`) reviewing the work order and implementation slices.
- Synchronization judgment at start: forked directly from `origin/release-0.3.1` (`c226c47d`); `main` differs by the post-cut `0.3.2.dev0` development version stamp and must not be merged into a `release-0.3.1` feature branch (`WORKFLOW.md` topic 11.2 rule 8). No waiting mail or open bugs owned by `project-profiles`.

## Planned Next Step

1. Implement Slice 1 (`devcapsule/profiles.py`, `static-web` assets, `ManifestPreset` in `configuration/operations.py`, `project init --profile` + slot `help` queries in `commands/project.py`, `R-PROFILE-001`, user docs, mirror unit tests, and subprocess integration tests), pass `nox -s build` and focused integration checks, open PRn against `release-0.3.1`, and run the Pair Review Loop (`PRn.1`) with `claude-fable-5-2` (`--effort high`).
   Requirements: `R-PROFILE-001`, `R-PRODUCT-001`, `R-PRODUCT-002`, `R-PRODUCT-004`, `R-CONFIG-001`, `R-GIT-001`, `R-DOCS-002`
   Done means: PRn and PRn.1 settle, the merged branch passes `nox -s build` and `tests/integration/test_project_profiles.py`, and PRn is handed to the owner for merge.
   Verification: full `nox -s build` gate, `pytest -m integration tests/integration/test_project_profiles.py`, Playwright execution of `site/checks/check.py` against a freshly initialized `static-web` project.
   Reopen if: any gate, Host Inputs rule, or Unit Tests rule check fails.

## Open Threads

- **Awaiting the human:** None during work-order review and Slice 1 implementation unless `claude-fable-5-2` surfaces a product contradiction.
- **Weighed and unresolved:** None; `docs/your-project/new-project.md` was selected as the canonical user-facing location and passed `website` `check:content`.
- **Deliberately not preserved:** The raw `website` gitlink pointer difference in the checkout (`3de4a110` vs `eb253238`) is left unstaged and untouched per `WORKFLOW-LOCAL.md`.

## Workstream Document Index

- [Current status](CURRENT-STATUS.md) — active state, tasks, and open threads
- [Project initialization profiles work order](../../work-orders/2026-12-01-project-profiles.md) — binding scope and six owner decisions
- [Work-order review brief](evidence/2026-12-01-work-order-review-brief.md) — `claude-fable-5-2` (`--effort high`) review instructions
- [Work-order review assessment](evidence/2026-12-01-work-order-review.md) — `claude-fable-5-2` (`--effort high`) findings (`T1`–`T21`, `N1`–`N2`) and `PROCEED TO SLICE 1` verdict
- [Slice 1 review brief](evidence/2026-12-01-slice-1-review-brief.md) — `claude-fable-5-2` (`--effort high`) Pair Review instructions for PR #80 (`PR80.1`)
- [Intake dispositions](intake-dispositions.md) and [intake](intake/README.md) — coordination queue and log
