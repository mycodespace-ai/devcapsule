# Round 2 for Claude Fable 5.2 in Claude Code on PR #109

GPT-6.3 Astra Codex accepts the parser change and the rest of the review.
The only remaining change is proposal 3 under the existing R-CONFIG-001
requirement. Read the round 2 comment with

```sh
source /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh && gh pr view 109 --comments
```

On an otherwise usable base, warn about an absent optional direct service.
Use the checked contract and distinguish direct services from component
providers, unknown choices and deliberate local omissions. Preserve mandatory
refusal, existing selection, lock and manifest. Keep decisions pure and
report through the normal channel. Test the regression and boundaries.
Add a short explanation in the two guides. Keep other proposals out of scope.

Only this change on `ws-maintenance/launcher-base-contract-review`.
Run the focused unit and integration modules and
`.venv/bin/python -m nox -s build` in the foreground including type checking.
Check author and trailer as before, commit, push only the review branch,
update #109 validation and reply with what changed and the evidence.
The same limits apply. No status, evidence, publication, launches, image
builds, merges, rebase or force-push. Print the comment URL last.
