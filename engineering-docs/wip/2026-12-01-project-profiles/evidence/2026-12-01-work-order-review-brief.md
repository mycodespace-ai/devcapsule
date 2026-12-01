# Claude Pair Review Brief: Work Order `2026-12-01-project-profiles.md`

Implementor pair: Antigravity (`Gemini 4 Carbon`, high effort).
Review partner: Claude Code (`claude-fable-5-2`, `--effort high`). State the exact model identifier your session runs as in your opening paragraph.

## Your checkout and scope

You are working read-only in `/home/devcapsule/worktrees/project-profiles-review` on branch `ws-project-profiles/v1-wo-review`, forked from `ws-project-profiles/v1`.
Do not edit `/workspace/301e4208ef81-ChatGPT_Codex`, do not edit any repository files, do not commit, and do not open a pull request (`WORKFLOW.md` topic 8.6 rule 2: no pull request ever exists for a record alone). Your deliverable for this work-order review is a structured technical review printed to standard output.

## Reading order

Read these files in order:
1. `AGENTS.md`, `WORKFLOW.md` (topics 2, 9.11, 12.11), and `WORKFLOW-LOCAL.md` (*Validation Commands*, *Unit Tests* rules 1–9, *Host Inputs* rules 1–7, *Pair Review Loop In This Checkout*).
2. `engineering-docs/work-orders/2026-12-01-project-profiles.md` and `engineering-docs/wip/2026-12-01-project-profiles/CURRENT-STATUS.md`.
3. `devcapsule-src/devcapsule/commands/project.py` (`ProjectInitCommand`, `_add_owner_options`, `_init_selection`), `devcapsule-src/devcapsule/commands/framework.py`, `devcapsule-src/devcapsule/elicitation.py`, `devcapsule-src/devcapsule/configuration/operations.py` (`InitializeRequest`, `initialize_project`, `_elicit_identity`, `_elicit_owner_selection`, `_elicit_recommendations`, `_elicit_acquisitions`, `_elicit_host_answers`, `_apply_answers_to_standing_checkout`, `resolve_checkout`), `devcapsule-src/devcapsule/configuration/owner_commands.py` (`recommend`), `devcapsule-src/devcapsule/configuration/authorization.py`, and `devcapsule-src/devcapsule/workflow_bootstrap.py` (`bootstrap_project`).

## What to review

The six product decisions under *Decisions already taken* in `engineering-docs/work-orders/2026-12-01-project-profiles.md` were settled directly by the product owner on 2026-12-01. Do not reopen or replace the owner's product choices. Instead, audit the work order against the real implementation in `devcapsule-src/` for:

1. **Concrete integration traps and edge cases** when piecing together existing functions:
   - Slot-level `help` / `list` / `?` queries across scalar options (`--profile`, `--ide`, `--platform` — note `capsule_platform_argument` runs during `argparse` parsing!) and repeatable `append` options (`--require`, `--offer`, `--with`), including combinations such as `init --require node --ide help` or `init --profile static-web --ide help`.
   - Ordering and atomicity of host `git` verification, Git author confirmation/elicitation, `git init -b main`, `initialize_project()`, `recommend()`, `bootstrap_project()`, starter `site/` file writes, and final `resolve_checkout(root)` freshness, including what happens if the user declines `base-image` or an agent acquisition consent, or re-runs `init --profile static-web` on an already-initialized checkout (`_fully_initialized` / `_apply_answers_to_standing_checkout`).
   - How `optional = ["antigravity-agent", "claude-code-agent", "codex-agent"]` interacts with `_with_default_agent` in `operations.py`, `authorization_declarations`, `HomeTrust` channels, and `usable_lock` so all three agents are pinned and acquired without duplicate prompts or unintended checkout-pin drift.
   - How `site/checks/check.py` and `WORKFLOW-LOCAL.md.template` interact with `bootstrap_project()` (`index.md` markdown scanning, `.gitignore`, non-destructive file preservation) and `/opt/playwright/venv/bin/python`.
2. **Compliance with *Host Inputs* (rules 1–6) and *Unit Tests* (rules 1–9):**
   - Check the proposed boundary between pure `devcapsule/profiles.py` and the entry/operation layers so zero host reads (`shutil.which`, `subprocess.run`, `Path.cwd`, environment) leak into pure functions, zero defaults read the host, and zero test-only parameters or mocks are needed.
3. **Owner stopping points check:**
   - Explicitly state whether you found **any** contradiction among the six owner decisions or any mandatory schema change that requires stopping to ask the product owner before Slice 1 implementation, or whether all findings can be resolved within the workstream's implementation authority.

Write your report concisely (~80% ASD-STE100), grouped into:
1. Confirmed model & files verified
2. Concrete implementation traps & exact remedies to fold into the work order / Slice 1
3. Host Inputs & Unit Tests architecture check
4. Stopping-point verdict (`PROCEED TO SLICE 1` or `STOP FOR OWNER DECISION`)
