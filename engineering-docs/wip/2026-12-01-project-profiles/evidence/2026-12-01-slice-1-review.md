# Slice 1 Pair Review Assessment: PR #80 / PR #81 (`PR80.1`)

- **Date:** 2026-12-01
- **Implementor:** Antigravity (`Gemini 4 Carbon`, high effort)
- **Review partner:** Claude Code (`claude-fable-5-2`, `--effort high`, session `75be0622-f2fe-45a3-84aa-4fad1b1f902f`, exit `0`)
- **Slice PR (`PR80`):** [PR #80](https://github.com/mycodespace-ai/devcapsule/pull/80) (`ws-project-profiles/v1` → `release-0.3.1`)
- **Review PR (`PR80.1`):** [PR #81](https://github.com/mycodespace-ai/devcapsule/pull/81) (`ws-project-profiles/v1-review` → `ws-project-profiles/v1`)
- **Verdict:** **Accepted at `2a1a8050` without a revision round**, merged into `ws-project-profiles/v1` at `cb20444f` ([assessment comment](https://github.com/mycodespace-ai/devcapsule/pull/81#issuecomment-7304480962)).

## Accepted Correctness Fixes (6)

1. **`check_starter_destinations` before first prompt and first write (`profiles.py`, `commands/project.py`):** Refuses symbolic links and non-directory parent paths (such as a regular file at `site`) before Git identity elicitation and `initialize_project`, closing a partial-write path where `.devcapsule/` and `.git/` were created before starter materialization failed.
2. **Selection-aware declined acquisition remedies (`configuration/operations.py`):** `_without_acquisition(capability, policy, matrix)` dispatches across required, offered, IDE (`matrix.is_ide`), and `--with` selections so declining an IDE vendor download names `--ide IDE` rather than `Omit '--with vscode-ide'`.
3. **HTML escaping in `.html` starter templates (`profiles.py`):** `materialize_embedded_files` HTML-escapes substituted values when `spec.destination.suffix == ".html"` while keeping Markdown templates literal.
4. **Exact URL loading in `site/checks/check.py` (`site_check.py.asset`, `site_README.md`):** Passes an explicit CLI URL directly to `page.goto` instead of appending `/`, supporting single-page checks such as `check.py http://127.0.0.1:8000/about.html`.
5. **`ThreadingHTTPServer` in `site/checks/check.py`:** Serves each connection on its own daemon thread so an idle browser connection cannot block subsequent requests.
6. **Structured navigation failure in `site/checks/check.py`:** Catches `PlaywrightError` on unreachable URLs and reports a clean per-viewport failure instead of an unhandled traceback.

## Accepted Clarity And Test Improvements

- Added `InitializeReport.summary_lines()` so `ProfileInitializeReport.render()` composes structured lines rather than slicing rendered strings.
- Replaced index-coupled `platform_notes` strings with `PlatformNote(text, capsule_platform, host_os)`.
- Used `project_platform(directory)` in `commands/project.py` so standing multi-platform checkouts resolve against the lock that actually stands on disk.
- Simplified `init_slot_queries` to a single-pass loop and decided `preset = request.preset if existing_manifest is None else None` once in `initialize_project`.
- Rewrote multi-action unit tests in `test_profiles.py` and `test_operations.py` into single-action Hoare triples (*Unit Tests* rule 2), added 12 previously uncovered branch tests across unit and integration suites, and verified 16 planted line reverts fail their corresponding tests.

## Unimplemented Proposals From `PR80.1` (Recorded Disposition)

1. *Pass the capsule `CONTEXT_PATH` (`/etc/devcapsule/launch-context.json`) as a value so a test can construct an in-capsule context without root writes:* Recorded as an optional future refactor for `maintenance` (`runtime_configuration.py` is shared across all `project` commands; verified manually inside this live dogfood capsule).
2. *Tailor the trailing `devcapsule project config authorize NAME true` remedy text on fresh `init` to `--authorize NAME true`:* Shared baseline behavior of `operations.py` across plain and profile `init`; left unchanged to keep `0.3.1` scope minimal.
3. *Per-checkout agent omission flag during `init` (so declining one offered vendor download omits it locally without editing `--offer`):* Product UX choice requiring owner decision; out of `0.3.1` scope.
4. *Derive runtime major versions in `CAPABILITY_DESCRIPTIONS` (`Python 3.12`, `Node.js 22`) from the catalog:* Recorded for the post-`0.3.1` global catalog/CLI discovery workstream (`2026-11-17-cli-syntax-and-discovery.md`).
5. *Remove default field values on `ManifestPreset`:* Optional cleanup; defaults remain harmless for partial preset construction in unit tests.
6. *Extract `should_resolve` and the `git init` fallback command list into pure helpers:* Optional entry-layer tightening for future profile work.
7. *Include `playwright` in the standard review-worktree bootstrap recipe:* Recorded in `review-partner-loop.md` notes when a slice's integration tests invoke Playwright directly.

## Final Merged Branch Validation (`cb20444f`)

- `PYTEST_ADDOPTS="--basetemp=/tmp/pytest-gate" .venv/bin/python -m nox -s build`:
  - `build`: **3,470 passed**, 1 skipped, 514 deselected, 1 xfailed, 1 xpassed; `mypy` clean on 381 files; `validate_unittests_follow_conventions.py` `0` breaches; CLI smoke passed; `dist/devcapsule-local.pex` built and smoke-tested (including `project init --profile help`); `website` `check:content` passed across **249 pages**.
  - `webconsole`: **474 passed**; `mypy` clean on 9 files.
- `PYTEST_ADDOPTS="--basetemp=/tmp/pytest-gate" PLAYWRIGHT_BROWSERS_PATH=/home/devcapsule/.cache/ms-playwright .venv/bin/python -m pytest -v --no-cov -m integration tests/integration/test_project_profiles.py`: **17 passed**, 0 skipped.
- `DEVCAPSULE_DIFF_BASE=origin/release-0.3.1 .venv/bin/python scripts/validate_unittests_follow_conventions.py`: **0 breaches**.
- Rebuilt `dist/devcapsule-local.pex project init --profile static-web --offer none --authorize base-image default`: exited `0` in `<2s` with valid `site/` and `WORKFLOW-LOCAL.md`.
