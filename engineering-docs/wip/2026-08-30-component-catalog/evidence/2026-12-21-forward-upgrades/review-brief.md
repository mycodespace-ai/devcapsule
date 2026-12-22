# PR #128 Pair Review for Claude Code with Claude Fable 5.2

GPT-6 Codex implemented forward-compatible upgrades, including both fresh base defaults, on
`ws-component-catalog/040-launcher` against main. This is the first review.
Review that diff and make one focused improvement PR against that branch if warranted.

## Checkout and scope

Work only in `/home/devcapsule/worktrees/component-catalog-review` on
`ws-component-catalog/040-launcher-review` branched off the implementor.
Leave `/home/devcapsule/devcapsule-project-management` and every other checkout alone.
Follow the review role in WORKFLOW.md 9.11. Read AGENTS.md, README.md, DEVELOPING.md,
the workflow declaration, WORKFLOW.md and WORKFLOW-LOCAL.md, then D-0019 in
`engineering-docs/decisions/product/`, the December 21 section in
`engineering-docs/wip/2026-08-30-component-catalog/CURRENT-STATUS.md`,
`engineering-docs/specifications/devcapsule/launcher-base-contract.md`,
R-UPGRADE-001 and the module docstrings. The owner selected personal and
project upgrades, automatic continuation with a change summary for trusted
updates, and an independent review by Claude Fable 5.2. Keep #127 on hold.

Activate GitHub CLI in every shell that uses it. Check auth once per session.

    source /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh && gh auth status -h github.com
    source /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh && gh pr diff 128

Also use `git diff origin/main...HEAD`. Review the catalog, resolution matrix,
capability selection and commands, image compatibility and realization,
version_sets, upgrade_catalog, project and versions commands, release-manifest,
their tests, golden locks and upgrade guides.

1. Check correctness first. Can a compatible future official digest pass offline checks
   without receiving authorization, validation evidence or a guessed minimum version?
   Are required services, platform and contract enforced before cache reuse?
   Are channel consent, checkout-only consent, overrides, and mandatory versus optional
   capabilities handled? Are preview sources, platform-specific archives, checksums,
   terms, installation contracts and release metadata sound? Test failed preparation,
   rollback and reporting. No changes to unrelated components or the repository lock.
2. Check clarity, including whether guidance is actionable and accurate.
3. Check changed-line coverage. Add focused tests for gaps. Do not pad the count.
4. For every new or changed test verify Unit Tests rules 1 to 4, including public surface,
   mirror, precondition, one action, promised postcondition and docstring. Name for each
   what would make it fail for a reason other than a bug. Distinguish integration tests.
5. Apply Host Inputs rules 1 to 6. Identify host reads outside entry layers, defaults
   reading the host, test-only parameters, constructor work, decisions in entry layers
   and patches in new or changed unit tests.

## Validation and delivery

Use the prepared private environment. /opt is read-only here, so use the spacious
alternative allowed by Validation Commands. From devcapsule-src run

    export PYTEST_ADDOPTS=--basetemp=/var/tmp/devcapsule-gate/pytest-claude
    export DEVCAPSULE_DIFF_BASE=origin/ws-component-catalog/040-launcher
    .venv/bin/python -m pytest -q -m 'integration and not docker' --no-cov tests/integration/test_forward_upgrades.py tests/integration/test_base_image_metadata.py tests/integration/test_capability_policy.py
    .venv/bin/python -m nox -s build

The gate includes tests and mypy. Report its counts and omissions. Do not run
containers, image builds, live launches, or alter the host. Do not edit status,
intake, evidence or workflow records. Do not claim, publish coordination,
merge, rebase or force-push. Do not touch generated files or submodules.
Only push your review branch to origin via Git over SSH. Stop on credential failure.
Before committing check `git var GIT_AUTHOR_IDENT`. Preserve the owner's author.
End commits with `Co-authored-by: Claude Fable 5.2 Claude Code <noreply@anthropic.com>`.
Verify the saved author and trailer. After green validation, from the checkout root run

    git push -u origin HEAD:refs/heads/ws-component-catalog/040-launcher-review
    source /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh && gh pr create --base ws-component-catalog/040-launcher --head ws-component-catalog/040-launcher-review --title 'Correctness, clarity and coverage review of #128 (PR128.1)' --body-file /var/tmp/devcapsule-gate/claude-128-body.md

Name both engines and models. For each finding say what was wrong, where, how you
changed it and how a test proves it. List what you left alone and why, proposals
not implemented, validation counts, limits and what CI omits. If there are no changes,
open no PR. Keep the report concise. Print the PR URL or NO PR as the final line.
