# Pair Review of PR 111 for Claude Code with Claude Fable 5.2

GPT-6.3 Astra Codex opened #111 on `ws-wrapped-projects/wrap-sources` against `release-0.3.1`. Deliver one improvement PR against that branch. The owner wants `project wrap [options] DIR_OR_URL ...` with multiple URLs and existing directories in one invocation, reuse of local checkouts, removal of `--java` and an order for Java as a component in 0.3.1.

## Your checkout

Work only in `~/worktrees/wrapped-projects-review` on
`ws-wrapped-projects/wrap-sources-review`. Do not touch the implementor checkout.
Follow WORKFLOW.md 9.11 as the review partner. Read AGENTS.md, README.md, DEVELOPING.md, .devcapsule/devcapsule.toml workflow, WORKFLOW.md, WORKFLOW-LOCAL.md, engineering-docs/wip/2026-11-02-wrapped-projects/CURRENT-STATUS.md (current assignment), engineering-docs/requirements/product/r-wrap-001-wrapped-projects.md, engineering-docs/work-orders/2026-12-14-java-component.md, then devcapsule-src/devcapsule/wrap.py. Inspect the diff against the common ancestor with origin/release-0.3.1.

The implementor handles claims, mail, state and publication. Do not edit status, intake, dispositions, evidence, submodule pointers, or the review log. Do not invoke workflow commands that write or publish. Do not merge, rebase, force-push, edit the implementor branch or push anything except the review branch. Do not launch containers, build images, change host settings or use other agents. Use only disposable local fixtures. Never modify a real project in tests.

## Scope and questions

1. Correctness first. Check mixed operands, preservation of existing child HEAD, work and index, no clone for an explicit checkout inside the wrapper, safe origin handling, preflight, interrupted runs, retry, registered submodules, single-source compatibility and instructions. Existing absolute external Git repositories and bare repositories are clone sources for compatibility with the nested Git suite. No moving external directories. No inference from project code. No new Java option or Java metadata. The owner explicitly excludes migration notes and retired flags from user docs. Preserve legacy annotations as inert data. Java provider delivery is assigned separately to component-catalog. Keep old programmatic declaration and listing support for old schema 2 wrappers. No launch, component, CLI grammar outside wrap or schema redesign.
2. Check clarity, especially selection of clone or registration, batch setup, capability minimums and errors. Correct substantive issues within scope. Flag product decisions.
3. Add focused tests for uncovered behavior. Check for cases where the wrapper could silently lose data or publish a credential. Do not pad coverage.
4. For every new or changed test check WORKFLOW-LOCAL Unit Tests 1 through 4. Name any input outside the test that could make it fail without a bug. Check the mirror, declared public operations, own preconditions, one action, promised postconditions and test docstrings. Real Git belongs in integration tests. Leave legacy modules untouched.
5. Check Host Inputs 1 through 6. Name host reads outside entry layers, host-dependent defaults, test-only parameters, constructors doing work, entry-layer decisions and patches in changed tests. Keep new unit tests value-driven. No new mocks or monkeypatches in unit tests.

## Validation

Use your own devcapsule-src/.venv and private scratch specified at invocation. The default /opt/devcapsule-gate is unavailable in this rootless capsule. Keep pytest paths short for Unix sockets. Run from devcapsule-src, capturing output outside the checkout.

```sh
.venv/bin/python -m pytest -q --no-cov tests/unit/devcapsule/test_wrap.py tests/test_sources.py tests/test_owner_commands.py
.venv/bin/python -m pytest -q --no-cov -m integration tests/integration/test_wrap.py tests/integration/test_nested_git.py
.venv/bin/python -m nox -s build
```

The build includes the unit session. Run it on your final changes before delivery. Report counts and limits. Leave unrelated issues alone. Use short logs and avoid broad exploration.

## Delivery

Use the GitHub CLI provided by the owner. In each shell using it run

```sh
source /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh
```

Check `gh auth status -h github.com` before first use. Check `git var GIT_AUTHOR_IDENT` before committing and verify the saved author and trailer. Keep the configured human author and end each commit with `Co-authored-by: Claude Fable 5.2 Claude Code <noreply@anthropic.com>` if this is the model that ran. Verify the actual model. Use SSH origin mycodespace-ai/devcapsule only.

```sh
git push -u origin HEAD:refs/heads/ws-wrapped-projects/wrap-sources-review
gh pr create --base ws-wrapped-projects/wrap-sources --head ws-wrapped-projects/wrap-sources-review --title "Correctness, clarity and coverage review of #111 (PR111.1)" --body-file "$TMPDIR/review-body.md"
```

Identify both pairs. For each finding give location, issue, change and test evidence. Separately list what you considered and left alone and why, proposals not implemented, validation counts and limits. Use clear short sentences. If nothing needs changes, do not open an empty PR. If blocked by credentials, network or missing tools, stop and give the precise blocker. End your report with the URL or NO PR.
