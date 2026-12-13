# Pair Review of the nested Git implementation for 0.3.1

You are Gemini 4 Carbon Antigravity (`gemini-4-carbon-high`), reviewing
GPT-6.3 Astra Codex's implementation. Work only in
`/home/devcapsule/worktrees/wrapped-projects-review` on
`ws-wrapped-projects/nested-git-review`. Your branch starts at the
implementation head. Compare it to `ws-wrapped-projects/nested-git-design`
at 4b2d8774, the design in #103. The owner requested stacked delivery.

## Read first, in order

1. Root README.md, DEVELOPING.md, AGENTS.md, workflow declaration,
   WORKFLOW.md topic 9.11, WORKFLOW-LOCAL.md, workstream status for
   wrapped-projects. Focus on the rules for a review partner.
2. `engineering-docs/work-orders/2026-12-13-nested-git-submodules.md`,
   D-0018 and R-WRAP-001. The owner chose disclosure of verified writable
   metadata and preservation or refusal of explicit custom mounts.
3. `git diff --stat 4b2d8774`, then the changed lines and relevant tests.
   Start at devcapsule-src/devcapsule/git_mounts.py, git_metadata.py,
   commands/_gitlinks.py and configuration/rawlinks.py. Trace the launch
   through commands/project.py and launch/pycharm/_launcher.py.

## Review and correct in this order

1. Correctness. Wrap keeps Git's native layout. Check fresh and repeated
   wraps, nested clones, parent registration and both relative pointers.
   Try to falsify the isolation of the two binds. Check host translation,
   runtime identity, collisions and refusal before Docker. Check the
   launch-only dialogue, secret handling, no preview writes, no staging,
   concurrent edits and confirmation scope. Check the website mapping,
   unchanged pin and CI fallback for old refs.
2. Clarity. Check messages and guidance against what the code does.
   Keep the agreed behavior and CLI. Keep changes small and specific.
3. Coverage of the changed lines. For every new or changed test check
   WORKFLOW-LOCAL.md Unit Tests rules 1–4 and name what could make it
   fail apart from a bug. Check Host Inputs rules 1–6. Supply a reproducer
   or regression test for each correction.

Edit implementation, tests and user guidance only. Preserve the pin.
Never edit workflow rules, status, intake, evidence or the design. Do not
take mail, claim, publish, merge, rebase or force-push. Do not start
containers, IDEs, other agents or image builds. Use disposable fixtures.
Do not touch the implementor's checkout. Stop on a blocker and report it.

## Validate and deliver

Use your own Python 3.12 environment. Outer launcher flags affect the
fixtures. The standard scratch location is unavailable. Use fresh scratch
outside the home directory. From this checkout run:

```bash
git diff --check
cd devcapsule-src
env -u DEVCAPSULE_NESTED_USER -u DEVCAPSULE_CONTAINER_NAME -u DEVCAPSULE_RECURSIVE_E2E -u DOCKER_HOST .venv/bin/python -m pytest -q --no-cov -m integration tests/integration/test_wrap.py tests/integration/test_nested_git.py tests/integration/test_ci_workflow.py
cd ..
git var GIT_AUTHOR_IDENT
```

Retain Costin Cozianu's identity. Commit only your corrections, each with
this exact trailer after a blank line. Verify the commit and diff.

```text
Co-authored-by: Gemini 4 Carbon Antigravity <noreply@google.com>
```

Before pushing run the full gate on the clean commit from the checkout root:

```bash
(cd devcapsule-src && env -u DEVCAPSULE_NESTED_USER -u DEVCAPSULE_CONTAINER_NAME -u DEVCAPSULE_RECURSIVE_E2E -u DOCKER_HOST PYTEST_ADDOPTS="--basetemp=$(mktemp -d /tmp/agw.XXXXXXXX)" .venv/bin/python -m nox -s build)
```

Use the gh activation line in every shell that invokes gh. Check
`gh auth status -h github.com` once before first use. Never edit profiles.
If you have changes write the PR body to the file below. Name both pairs
and the implementation PR. For each finding give location, consequence,
change and proof. Include what you left intact and why, proposals you did
not implement, validation counts and limits. From this checkout run:

```bash
source /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh
gh pr view ws-wrapped-projects/nested-git --json number,url
git push -u origin ws-wrapped-projects/nested-git-review
gh pr create --repo mycodespace-ai/devcapsule --base ws-wrapped-projects/nested-git --head ws-wrapped-projects/nested-git-review --title 'Review nested Git launch and gitlink migration' --body-file "$HOME/.cache/antigravity-implementation-review.md"
```

If no change is needed, report the findings and evidence directly without
an empty PR. Finish with only the URL or `NO PR` on the last line.
