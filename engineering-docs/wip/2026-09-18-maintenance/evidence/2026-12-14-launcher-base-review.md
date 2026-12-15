# Pair Review of PR 108 for Claude Code with Claude Fable 5.2

GPT-6.3 Astra Codex opened #108, “Check launcher requirements against the selected base image”, on `ws-maintenance/launcher-base-contract` against `release-0.3.1`. This is the first review of this slice. Deliver a single improvement PR against that branch. The owner asked for a separate interface, tests, enforcement, user guidance and engineering documentation.

## Your checkout

Work only in `~/worktrees/maintenance-review` on
`ws-maintenance/launcher-base-contract-review`. Do not touch the implementor checkout under `/project-layout`.
Follow WORKFLOW.md 9.11 as the review partner. Read AGENTS.md, README.md, DEVELOPING.md, .devcapsule/devcapsule.toml workflow, WORKFLOW.md, WORKFLOW-LOCAL.md, maintenance CURRENT-STATUS.md section “Launcher and base compatibility”, engineering-docs/specifications/devcapsule/launcher-base-contract.md, then devcapsule-src/devcapsule/images/contract.py and images/compatibility.py. Keep your review confined to the diff against origin/release-0.3.1. The November 25 maintenance assignment calls for a documented and enforced contract before cached reuse, local or pinned launch, with optional degradation. R-COMPAT-001 preserves old project locks. D-0017 allows no console.

The implementor handles claims, mail, state, and publication. Do not edit any status, intake, dispositions, evidence, submodule pointers, or the review log. Do not invoke workflow commands that write or publish. Do not merge, rebase, force-push, edit the implementor branch or push anything except the review branch. Do not launch containers, build images, change host settings or use other agents.

## Scope and questions

1. Correctness first. Review the pure contract reader and launch policy, service and installer derivation for old and current locks, authorized local bases, explicit overrides and cached formations. Does a compatible older recipe still run? Does a missing requirement fail early with useful recovery? Check optional omissions, host X11 consent and console behavior on regular and recursive runs. Compare documentation with behavior. Keep the existing recipe and schema, release numbering, capability policy and unrelated CLI intact. Flag product choices instead of broadening the slice.
2. Check clarity, especially how the public interface separates requirements from Docker, the CLI, builder provenance and the running environment.
3. Add focused tests of concrete missing branches. Ensure each would fail on a broken implementation. Check the dependency review test and the recipe and service boundaries. No padding.
4. For every new or changed test verify WORKFLOW-LOCAL Unit Tests 1 through 4. Name any input outside the test that could make it fail without a bug. Check the mirror, declared public operations, own preconditions, one action, promised postconditions and test docstrings. The three legacy modules only change shared fixture builders. Do not edit individual legacy tests.
5. Check Host Inputs 1 through 6. Name host reads outside entry layers, host-dependent defaults, test-only parameters, constructors doing work, entry-layer decisions and patches in changed tests. Keep new unit tests value-driven. No new mocks or monkeypatches in unit tests.

## Validation

Your worktree has its own devcapsule-src/.venv. Use the private scratch directory specified at invocation. The default /opt/devcapsule-gate is unavailable in this rootless capsule. Keep pytest paths short for Unix sockets. Run from devcapsule-src and capture output outside the checkout.

```sh
.venv/bin/python -m pytest -q --no-cov tests/unit/devcapsule/images/test_compatibility.py tests/unit/devcapsule/images/test_contract.py
.venv/bin/python -m pytest -q --no-cov -m integration tests/integration/test_base_image_metadata.py
.venv/bin/python -m nox -s build
```

Run the gate in the foreground with a long timeout. The build includes the unit session. Run it on your final changes before delivery. Report counts and limits. Leave unrelated issues alone. Use short logs and avoid broad exploration.

## Delivery

Use the GitHub CLI provided by the owner. In each shell using it run

```sh
source /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh
```

Check `gh auth status -h github.com` before first use. Check `git var GIT_AUTHOR_IDENT` before committing and verify the saved author and trailer. Keep the configured human author and end each commit with `Co-authored-by: Claude Fable 5.2 Claude Code <noreply@anthropic.com>` if this is the model that ran. Verify the actual model. Use SSH origin mycodespace-ai/devcapsule only.

```sh
git push -u origin HEAD:refs/heads/ws-maintenance/launcher-base-contract-review
gh pr create --base ws-maintenance/launcher-base-contract --head ws-maintenance/launcher-base-contract-review --title "Correctness, clarity and coverage review of #108 (PR108.1)" --body-file "$TMPDIR/review-body.md"
```

Identify both pairs. For each finding give location, issue, change and test evidence. Separately list what you considered and left alone and why, proposals not implemented, validation counts and limits. Use clear short sentences. If nothing needs changes, do not open an empty PR. If blocked by credentials, network or missing tools, stop and give the precise blocker. End your report with the URL or NO PR.
