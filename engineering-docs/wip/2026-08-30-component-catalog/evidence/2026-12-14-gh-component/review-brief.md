# Review brief for the Codex + GPT-6.2 Astra pair: branch review of `ws-component-catalog/gh` (`gh` component for 0.3.1)

The Antigravity + Gemini 4 Neon pair implemented GitHub CLI (`gh` `2.107.0`, MIT, capability `github-cli`) on branch `ws-component-catalog/gh` (`5f9db740`) off `origin/release-0.3.1` (`bfdcee12`). Because `/opt/xtras/miniconda3/envs/gh/bin/gh` is absent in this capsule, the owner authorized branch-based Pair Review over SSH: your job is one improvement review branch (`ws-component-catalog/gh-review`) pushed to `origin` plus a structured review report at `/opt/devcapsule-gate/codex-gh-review/report.md`.

## Your checkout

You are in the git worktree at `/home/devcapsule/worktrees/component-catalog-review`, on the branch `ws-component-catalog/gh-review`, branched from `ws-component-catalog/gh`. Work only there. Do not touch the implementor checkout at `/project-layout/301e4208ef81-ChatGPT_Codex/myProjects/devcapsule-2`.

Read first, in this order:
1. `AGENTS.md`
2. `WORKFLOW.md`
3. `WORKFLOW-LOCAL.md`
4. `engineering-docs/implementation-notes/devcapsule/2026-12-14-gh-component.md`
5. `engineering-docs/wip/2026-08-30-component-catalog/CURRENT-STATUS.md`
6. `devcapsule-src/devcapsule/components/gh.py`

## GitHub delivery (no `gh` CLI in this capsule)

`/opt/xtras/miniconda3/envs/gh/bin/gh` is absent here. Use ordinary `git` over SSH (`origin` points to `git@github.com:mycodespace-ai/devcapsule.git`; `GIT_SSH_COMMAND` uses the host SSH proxy). Do not install `gh` or touch shell profiles.

Inspect the diff against the base with:

    git diff origin/release-0.3.1...ws-component-catalog/gh

## Validation environment

Your worktree's `devcapsule-src/.venv` exists. Run tests, mypy, and checks from `/home/devcapsule/worktrees/component-catalog-review/devcapsule-src` with:

    PYTEST_ADDOPTS="--basetemp=/opt/devcapsule-gate/pytest-codex"

This slice touches:
- `devcapsule-src/devcapsule/components/`: `gh.py` (new), `gh_discovery.py` (new), `gh_pin.py` (new), `catalog.py`
- `devcapsule-src/devcapsule/`: `profiles.py`, `resolution_matrix.py` (`embedded-39`)
- `component-status/`: `policy-v1.json`
- `devcapsule-src/tests/unit/devcapsule/components/`: `test_gh.py` (new), `test_gh_discovery.py` (new)
- `devcapsule-src/tests/unit/devcapsule/`: `test_materialization.py`
- `devcapsule-src/tests/integration/`: `test_gh_component.py` (new), `test_resolution_matrix.py`, `test_all_components_instantiation.py`
- `devcapsule-src/tests/resources/golden_locks/`: all 12 golden locks and `README.md`
- `docs/`: `configuration/capabilities.md`, `updates/component-freshness.md`
- `engineering-docs/implementation-notes/devcapsule/2026-12-14-gh-component.md` (new), `index.md`

Run `.venv/bin/python -m mypy devcapsule tests`, `.venv/bin/python scripts/validate_unittests_follow_conventions.py`, `.venv/bin/python scripts/bump-version.py --check`, `.venv/bin/python scripts/config_syntax_diagram.py --check`, focused unit and offline integration tests (`-m "integration and not docker"`), and `.venv/bin/python -m nox -s tests` / `smoke` / `webconsole` / `docs-contract` before your final push. Note: inside this rootless `uid=0` capsule, pre-existing legacy `tests/test_recursive_host.py::test_staging_cleans_up_after_preparation_failure` fails because `chmod 0o500` does not raise `PermissionError` as `uid=0`; do not modify that unrelated legacy test, and report exact counts and any skipped/inherited failures transparently.

Do not build Docker images, launch capsules, or run `@pytest.mark.docker` tests. The implementor ran the offline `linux-amd64` Docker materialization and non-root `uid/gid 1000:1000` smoke on the pinned `recipe-11` base (`test_gh_component.py`) and will re-run it after merging your review branch.

## The task

Review `git diff origin/release-0.3.1...ws-component-catalog/gh`. Read `gh.py`, `gh_discovery.py`, `gh_pin.py`, and the sibling `gcloud.py` / `gcloud_discovery.py` / `graphviz.py` first.

Improve the change on `ws-component-catalog/gh-review`, focused on these five checks in order:

1. **Correctness of the new and modified lines:**
   - Does `GhComponent.locked_artifacts` reject malformed versions, platforms, delivery policies, build recipes, non-HTTPS/credentialed/query/whitespace/non-`.tar.gz` URLs, and non-64-lowercase-hex SHA-256 digests without subtle gaps (e.g., uppercase hex, control chars, path traversal, non-string types, `bool` masquerading as `int`, etc.)?
   - Does `GhComponent.build_recipe` safely unpack the verified archive offline, preserve `/opt/gh/LICENSE`, avoid leaving `/opt/gh/.build` or temporary files, enforce safe permissions for non-root `uid=1000`, and match `gh version {version} ` accurately without shell injection or false prefix matches?
   - Does `GhComponent.runtime_template` + `state_environment` + `secret_inputs` keep host `~/.config/gh` unmounted by default, isolate persistent auth/config in checkout-scoped mode `0700` `/home/devcapsule/.gh` via `GH_CONFIG_DIR`, suppress update nags (`GH_NO_UPDATE_NOTIFIER=1`), and declare optional `gh/token` -> `GH_TOKEN` cleanly?
   - Does `GhDiscovery.check` refuse unsupported platforms before calling `read_release`, reject drafts, prereleases, missing/non-bool flags, missing `v` tag prefix, prerelease tags, non-list `assets`, missing platform tarball or `checksums.txt`, non-HTTPS download URLs, or malformed asset URLs (e.g., whitespace, credentials, missing host), and compare dotted versions cleanly without offering downgrades?
   - Does `resolution_matrix.py` wire `github-cli` -> `gh`, `canonical_name("gh") == "github-cli"`, `linux-amd64` verified edge, `linux-arm64` pin version matching (without silently serving a mismatched version or claiming an unrun arm64 verification), and `embedded-39` golden locks accurately?
   - Do `docs/configuration/capabilities.md`, `docs/updates/component-freshness.md`, `2026-12-14-gh-component.md`, and `index.md` match the actual code, CLI commands, and verified evidence without overclaiming?
2. **Clarity of the new and modified lines:** "obviously no deficiencies".
3. **Test coverage of the new and modified lines:** Add tests where a branch or refusal condition is not exercised. Every test must fail if the line it covers is broken. Do not pad.
4. **Every new or changed test against *Unit Tests* rules 1–4 in `WORKFLOW-LOCAL.md`:**
   - Mirror placement and declared public surface (`__all__` or module docstring).
   - Hoare triple: establishes precondition from constructed values, performs one public operation, asserts promised postcondition (no release-version/digest hardcoding in unit tests where contract tests should use explicit synthetic values — check `test_gh.py` and `test_materialization.py`!).
   - Plain English docstring on every test function.
   - For each new/changed unit test, name what would make it fail for a reason that is not a bug. A finding here is a finding; "confined to tests" does not dismiss it.
5. **Changed code and tests against *Host Inputs* rules 1–6 in `WORKFLOW-LOCAL.md`:**
   - Name every read of the host outside an entry layer, every parameter default that reads the host, every test-only parameter, every constructor that does more than store, every decision inside an entry layer, and every patch/mock in a new or changed test.

Stay inside the PR's scope: adding the `gh` (`github-cli`) optional component for `0.3.1`. Do not change `gcloud`, `graphviz`, or unrelated components; if you spot a sibling issue outside scope, record it under "Proposals not implemented". Do not widen the contract; keep changes minimal.

## What you must not do

- Do not edit `CURRENT-STATUS.md` files, `intake-dispositions.md`, or `engineering-docs/wip/2026-08-30-component-catalog/evidence/`, and do not run `devcapsule workflow publish`.
- Do not commit the `website` submodule pointer, `.idea/` files, `*.egg-info`, `.nox/`, `dist/`, or `__pycache__`.
- Do not merge anything. Do not push to `main`, `release-0.3.1`, or `ws-component-catalog/gh`; push only to `ws-component-catalog/gh-review`.
- Do not rebase or force-push. Do not build Docker images or run capsules.

## Deliverable

1. Commits on `ws-component-catalog/gh-review`, each message naming the component and the evidence, ending with:
   `Co-authored-by: GPT-6.2 Astra Codex <noreply@openai.com>`
2. Push `ws-component-catalog/gh-review` to `origin` if you made commits (`git push -u origin ws-component-catalog/gh-review`).
3. Write your structured review report to `/opt/devcapsule-gate/codex-gh-review/report.md` (and include the same summary in your final message). List each finding as: what was wrong or unclear, where, what you changed, and how a test proves it. Separate "Changed" from "Considered and left alone, because". List "Proposals not implemented". Include your *Unit Tests* rule 1–4 table (naming what could cause a non-bug failure for each test) and *Host Inputs* rule 1–6 check. State exact validation commands, counts, and limits.
4. Write at about 80% ASD-STE100: one fact per sentence, about twenty words, active voice. Back every claim about behavior with a test or command you ran.
5. Print `REVIEW_BRANCH_HEAD=<sha>` (or `NO CHANGES` if you made no commits) as the last line of your output.

If you hit a blocker (network, credentials, missing tool), stop and state the exact blocker. Do not work around it.
