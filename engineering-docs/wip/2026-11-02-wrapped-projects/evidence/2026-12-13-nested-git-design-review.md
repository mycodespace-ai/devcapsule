# Gemini 4 Carbon High design review of PR #103

You are the Antigravity reviewer (`gemini-4-carbon-high`) for GPT-6.3 Astra
Codex's first of two PRs. Review the design for nested Git submodules and
raw gitlink migration in 0.3.1. The implementation and its review come later.
The base for #103 is `release-0.3.1`. Its head is
`ws-wrapped-projects/nested-git-design`.

## Checkout and scope

Work only in `/home/devcapsule/worktrees/wrapped-projects-review` on
`ws-wrapped-projects/nested-git-design-review`. Your branch starts from
the implementor's design. Read the root README.md and DEVELOPING.md,
AGENTS.md, the workflow declaration, WORKFLOW.md topic 9.11 and
WORKFLOW-LOCAL.md, then these files in order.

1. `engineering-docs/work-orders/2026-12-13-nested-git-submodules.md`
2. `engineering-docs/decisions/product/d-0018-native-git-submodule-layout.md` and `engineering-docs/wip/2026-11-02-wrapped-projects/CURRENT-STATUS.md`, the section on nested Git.
3. `engineering-docs/requirements/product/r-wrap-001-wrapped-projects.md`,
   R-PRODUCT-002, R-CONFIG-001 and the original wrapped-projects order.
4. `devcapsule-src/devcapsule/wrap.py`, `project.py`, `commands/project.py`,
   `configuration/operations.py`, `launch/pycharm/_launcher.py`, and the
   tests or CI workflows needed to verify a claim.

The owner chose native layout, two narrow binds, public website repair,
interactive launch migration and local or shared exceptions. No new CLI
verbs or flags. The plan replaces a mistaken claim about wrap creating raw
gitlinks with a reproduced defect on rerun after recursive clone.

## Review in this order

1. Correctness. Try to disprove the plan with Git fixtures and code.
   Can both relative directions survive? Can a child trick the launcher into
   exposing unrelated files? Check authorization, rootless Docker, custom
   paths, reuse and unsupported cases. Check changed indexes, URL privacy,
   subsection names, settings persistence, CI and a fresh collaborator clone.
2. Clarity. Can an implementor follow each case without inventing policy?
   Make minimal corrections to the work order itself, preserving owner intent.
   Name any product decision that still needs a human.
3. Coverage. Identify a falsifiable test for each correction and gaps in
   acceptance. For every new or changed test verify WORKFLOW-LOCAL.md Unit
   Tests rules 1 to 4, and name what could fail it apart from a bug. This
   PR changes no tests. Do not start implementation or add software tests.

Edit only the work order. Never edit status, intake, evidence, the workflow,
the website pin, configuration, CI, user docs or source code. Do not claim,
take mail, publish, merge, rebase or force-push. Do not start Docker, an IDE,
a capsule or another agent. Never change the implementor's checkout.
Use temporary directories for fixtures. Do not include secrets or local links.

## Validation and delivery

The separate Python 3.12 environment exists. From the worktree root run
`git diff --check` and check all local links in the work order. From
`devcapsule-src`, before pushing, run the full gate in a process without
outer launcher settings. The measured pytest scratch fits in a fresh temporary directory outside the home
to avoid the host mount fixture. The usual gate directory is unavailable here.

```bash
env -u DEVCAPSULE_NESTED_USER -u DEVCAPSULE_CONTAINER_NAME -u DEVCAPSULE_RECURSIVE_E2E -u DOCKER_HOST PYTEST_ADDOPTS="--basetemp=$(mktemp -d /tmp/agw.XXXXXXXX)" .venv/bin/python -m nox -s build
```

In every shell that uses gh, first run
`source /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh`.
Check `gh auth status -h github.com` once before first use. Never edit a
shell profile. Stop on a credentials, network or gate blocker. Report it.
Verify `git var GIT_AUTHOR_IDENT`, retain Costin Cozianu's identity and use
this exact trailer after a blank line on each commit:

```text
Co-authored-by: Gemini 4 Carbon Antigravity <noreply@google.com>
```

Verify the trailer and diff, then run from the worktree root:

```bash
git push -u origin ws-wrapped-projects/nested-git-design-review
source /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh
gh pr create --repo mycodespace-ai/devcapsule --base ws-wrapped-projects/nested-git-design --head ws-wrapped-projects/nested-git-design-review --title 'Correctness, clarity and coverage review of #103' --body-file "$HOME/.cache/antigravity-nested-git-review.md"
```

Write the body file first. Name both pairs and models. Give each finding,
location, change and evidence. Separate what you left intact and why,
outstanding proposals, gate counts and limitations. Use short active
sentences. No empty PR. If no changes are needed give the review and evidence
in your final output. Finish with only the URL on the final line or `NO PR`.
