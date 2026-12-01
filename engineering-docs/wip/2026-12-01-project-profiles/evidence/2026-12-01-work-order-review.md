# Work-Order Review Assessment: `2026-12-01-project-profiles.md`

Date: 2026-12-01.
Work order: [Project Initialization Profiles](../../../work-orders/2026-12-01-project-profiles.md).
Reviewed revision: `5963e344` on `ws-project-profiles/v1` (from `origin/release-0.3.1` at `c226c47d`).
Review partner: Claude Code (`claude-fable-5-2`, `--effort high`), confirmed in stream initialization and assistant messages, session `de05868c-321f-4b9b-b70c-61dfb6393a70`, exit `0`.

## Verdict

**`PROCEED TO SLICE 1`.** No contradiction exists among the six owner decisions and no manifest, lock, or checkout schema change is required. Two platform limits (`N1`, `N2`) are recorded for owner and user visibility, and twenty-one concrete integration details (`T1`–`T21`) are adopted into the work order and Slice 1 design.

## Platform limits recorded for disclosure (`N1`–`N2`)

- **N1 (`linux-arm64` verified edges):** On `linux-arm64`, the embedded matrix currently has no verified edges for `playwright`, `codex`, `claude-code`, or `antigravity-cli` (`resolution_matrix.py:2086-2133`), so `init --profile static-web` on native `linux-arm64` requires `--unverified` (or `--platform linux-amd64` on Apple Silicon). Pass `--unverified` and `--platform` through unchanged and disclose this in `--profile help`, user documentation, and `R-PROFILE-001`.
- **N2 (macOS Docker Desktop host networking):** On macOS, the launcher substitutes `bridge` for `network = host` at launch (`launch/pycharm/_launcher.py:865-870`). Adopt `network = host` and `host-browser = true` as decided, and state in `--profile help`, user documentation, and `R-PROFILE-001` that direct `localhost:8000` host-browser reachability via `network = host` applies on Linux/WSL2 hosts.

## Technical findings adopted (`T1`–`T21`)

1. **Slot queries before `argparse` and capsule-access refusal (`T1`–`T6`):**
   - Scan raw `init` tokens for `--slot VALUE` / `--slot=VALUE` (`VALUE` in `{"help", "list", "?"}`, case-insensitive) on `--profile`, `--ide`, `--require`, `--offer`, `--with`, and `--platform` before `argparse` runs (`capsule_platform_argument` would otherwise fail on `--platform help`) and bypass `ProjectCommand.make_context`'s `CREATES_HERE` launcher check so queries also work inside a capsule.
   - Keep slot queries scoped to `ProjectInitCommand` (leaving shared `_add_owner_options` for `wrap` untouched).
   - Provide a complete capability description table in `devcapsule/profiles.py` tested for exact coverage of `matrix.capabilities()` and disjointness from reserved tokens (`help`, `list`, `?`, `none`).
   - Preserve raw `--ide none` distinct from omitted `--ide`; when `--ide none` is passed explicitly, skip final `resolve_checkout`.

2. **Atomicity, manifest preset authoring, and re-run safety (`T7`–`T12`):**
   - Sequence writes strictly after validation and consent elicitation: (1) read host facts and reject ancestor-Git-repository subdirectories before writing; (2) compute pure `ProfilePlan`; (3) confirm/elicit Git author identity in memory (`omitted_answer="yes"` when host Git identity exists; clear `git config --global` remedy when absent without a TTY); (4) run `initialize_project()`; (5) run `git init` (with `git symbolic-ref HEAD refs/heads/main` fallback if `-b` is unsupported) and seed local `.git/config`; (6) write `WORKFLOW-LOCAL.md` (if absent) and `site/*` files (preserving existing files); (7) run `bootstrap_project(root, today=...)`; (8) run `resolve_checkout(root)` when runnable.
   - Add an optional `ManifestPreset` value on `InitializeRequest` carrying authored `[capabilities.reasons]`, `[capabilities.resolution]`, `[recommendations]`, curated `[host.*]` recommendations, and `[workflow] mode` for fresh manifests. When `ManifestPreset` is present, `_elicit_recommendations` uses its curated host recommendations directly without asking the four authoring prompts—preventing authoring-vs-checkout key collisions (`--authorize network bridge` and `--authorize host-browser false` then work cleanly as checkout overrides without failing the authoring validator or erasing manifest recommendations).
   - On re-running `init --profile static-web` when `.devcapsule/devcapsule.toml` already exists: do not re-inject profile checkout host authorizations over the developer's standing choices; reject conflicting init flags with a pointer to `project config`, ensure `.git` local identity and non-destructive starter/`bootstrap_project` repair complete, and refresh `resolve_checkout(root)` if needed.

3. **Capabilities, default-agent prompt, and acquisition remedies (`T13`–`T17`):**
   - Guard `_with_default_agent` in `configuration/operations.py` so it does not prompt to add `antigravity-agent` as a personal pin when the project policy already requires or offers `antigravity-agent` (avoiding a personal pin that would shadow shared lock upgrades); likewise drop `--with X` from personal additions when `X` is already in the merged shared policy.
   - Correct the work-order wording on vendor acquisition prompts: `claude-code` and `antigravity-cli` prompt during `init` (`codex` has no vendor acquisition gate, and `init` currently asks per-checkout rather than consulting `HomeTrust`).
   - Merge `--require` by canonical capability name (`--require node>=22` refines `node` instead of raising `"Conflicting requirements"`), and treat explicit `--offer` on `init --profile` as replacing the profile's default offered-agent list (`--offer none` offers no agents), updating `_elicit_component_acquisitions`'s refusal remedy to name removing/adjusting required or offered capabilities as appropriate.

4. **Starter placement, `WORKFLOW-LOCAL.md` sections, packaging, and test boundaries (`T18`–`T21` & Section 3):**
   - Write starter files (`site/README.md`, etc.) before `bootstrap_project` so `index.md` automatically indexes `site/README.md`.
   - Keep all six standard headings in `WORKFLOW-LOCAL.md.template`, placing the local-first pre-remote `multiple-streams` rule under `## Exceptions` with its reason and end condition (`ends once a shared remote with a coordination branch is configured`).
   - Store `check.py` as `site/checks/check.py.asset` under `devcapsule/assets/project_profiles/static_web/` with `__init__.py` and explicit `[tool.setuptools.package-data]` entries in `pyproject.toml` so `mypy devcapsule` does not fail on `playwright.sync_api` while wheels and PEX builds include every starter file.
   - Respect *Unit Tests* rule 5 basename pairing: add `tests/unit/devcapsule/test_profiles.py` and extend `tests/unit/devcapsule/configuration/test_operations.py` (without `monkeypatch` or `on_host` in new tests); do not create `tests/unit/devcapsule/commands/test_project.py` (paired with legacy `tests/test_project.py`) and do not modify `workflow_bootstrap.py`, `elicitation.py`, or `owner_commands.py`.
