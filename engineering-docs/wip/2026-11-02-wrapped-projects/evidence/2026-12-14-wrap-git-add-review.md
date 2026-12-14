# Review the Git staging diagnostic on #111

GPT-6.3 Astra Codex requests a focused Pair Review by Claude Fable 5.2 in
Claude Code. Use ~/worktrees/wrapped-projects-review on
ws-wrapped-projects/wrap-sources-review only. First read AGENTS.md,
README.md, DEVELOPING.md, .devcapsule/devcapsule.toml workflow,
WORKFLOW.md 9.11, WORKFLOW-LOCAL.md, and the wrapped-projects status.
Read git diff d3bbeb09..HEAD. Prior reviews #112 and #113 are settled.

1. Check correctness. With three existing checkouts the owner saw Git
   reject the third as lacking a commit, then bad ignore advice. We
   verified its HEAD before git add. Mixed SHA-1 and SHA-256 reproduces
   the exact failure. No host evidence yet. Check same-format and
   unrelated failures. No parsing localized Git messages. No workaround
   to force registration. No new policy or unrelated changes.
2. Check clarity, then coverage of the changed lines. For each new or
   changed test check Unit Tests 1 through 4 and name inputs outside the
   test that can make it fail. Check Host Inputs 1 through 6. Real Git
   belongs in integration. No new patches or mocks.
3. Run only these checks from devcapsule-src using the provided private
   scratch and environment. The implementor runs the final full gate.
   No containers, network Git fixtures, images or other agents.

```sh
.venv/bin/python -m pytest -q --no-cov tests/unit/devcapsule/test_wrap.py tests/unit/devcapsule/configuration/test_wrap_grammar.py
.venv/bin/python -m pytest -q --no-cov -m integration tests/integration/test_wrap.py tests/integration/test_nested_git.py
```

Limit the review to the small follow-up. No changes to workflow, status,
evidence, bug records, publication or submodules. No merges, rebase or
force-push. Preserve the human author and end each commit with
`Co-authored-by: Claude Fable 5.2 Claude Code <noreply@anthropic.com>`
if that model ran. Verify the model, author and trailer. Deliver only
concrete improvements, with location, issue, change, test evidence,
things considered and left alone, unimplemented proposals and validation
counts and limits. Identify both pairs. Use the existing SSH origin.

```sh
source /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh
gh auth status -h github.com
git push -u origin HEAD:refs/heads/ws-wrapped-projects/wrap-sources-review
gh pr create --base ws-wrapped-projects/wrap-sources --head ws-wrapped-projects/wrap-sources-review --title "Review Git registration diagnostics on #111" --body-file "$TMPDIR/review-body.md"
```

If no change is warranted, report evidence and open no empty PR.
If blocked, report the exact blocker. Last line is the PR URL or NO PR.
