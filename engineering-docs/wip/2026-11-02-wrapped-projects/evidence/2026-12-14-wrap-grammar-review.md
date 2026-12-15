# Pair Review of the grammar follow-up in PR #111 for Claude Code with Claude Fable 5.2

GPT-6.3 Astra Codex added a follow-up to #111 on `ws-wrapped-projects/wrap-sources` against `release-0.3.1`. The previous improvement PR #112 merged. Review only the new slice since d93a179a. Deliver one improvement PR against `ws-wrapped-projects/wrap-sources`.

## Your checkout

Work only in `~/worktrees/wrapped-projects-review` on
`ws-wrapped-projects/wrap-sources-review`. Do not touch the implementor checkout.
Follow WORKFLOW.md 9.11 as review partner. Read AGENTS.md, README.md, DEVELOPING.md, .devcapsule/devcapsule.toml workflow, WORKFLOW.md, WORKFLOW-LOCAL.md, engineering-docs/wip/2026-11-02-wrapped-projects/CURRENT-STATUS.md (current assignment), then `git diff d93a179a..HEAD` and the relevant code in cli_grammar.py, configuration/wrap_grammar.py, commands/project.py and scripts/config_syntax_diagram.py.

The implementor handles claims, mail, state and publication. Do not edit status, intake, dispositions, evidence, submodule pointers or the review log. Do not invoke workflow commands that write or publish. Do not merge, rebase, force-push, edit the implementor branch or push anything except the review branch. Do not launch containers, build images, change host settings or use other agents. Use only disposable offline fixtures.

## Scope and questions

1. Correctness first. The owner reported that `project wrap --require jdk --ide eclipse --authorize host-x11 true --authorize host-browser true AOC2024 AOC2025 AlgoMavenAggregatorProject` lost all sources to argparse. The owner wants the shared grammar and generated SVG, no argparse workarounds. The catalog accepts `java`, not `jdk`, and the CLI must reject unknown tools before registering sources. With java all three are sources, the second grant has no reason, and normal interactive init asks for the missing recommendation reason. Check one and many sources, repeated options, compound values, justification after sources or before an explicit separator, old single URL behavior, prior config syntax, help and graph consistency. No new spelling, catalog additions, Java switches, migration notes, policy changes or changes to commands unrelated to wrap. A separate maintenance issue covers general detection of overlapping derivations. Do not widen to that.
2. Check clarity, especially how the shared option model owns the syntax and the choice of boundary for a justification. Keep changes small and specific to concrete problems. Flag product decisions.
3. Check missing coverage of the changed lines. Add focused regression cases only for concrete gaps. Confirm each contributes real evidence.
4. For every new or changed test check WORKFLOW-LOCAL Unit Tests 1 through 4. Name any input outside the test that could make it fail without a bug. Check the mirror, declared public operations, own preconditions, one action, promised postconditions and test docstrings. Real Git belongs in integration. Leave legacy modules untouched.
5. Check Host Inputs 1 through 6. Name host reads outside entry layers, host-dependent defaults, test-only parameters, constructors doing work, entry-layer decisions and patches in changed tests. Keep new unit tests value-driven. No new mocks or monkeypatches in unit tests.

## Validation

Use your own devcapsule-src/.venv. The invoking environment supplies Graphviz from the existing package cache and private scratch because /opt/devcapsule-gate is unavailable. Run from devcapsule-src, capturing output outside the checkout.

```sh
.venv/bin/python -m pytest -q --no-cov tests/unit/devcapsule/test_cli_grammar.py tests/unit/devcapsule/configuration/test_config_grammar.py tests/unit/devcapsule/test_wrap.py tests/unit/devcapsule/configuration/test_wrap_grammar.py tests/unit/scripts/test_config_syntax_diagram.py
.venv/bin/python -m pytest -q --no-cov -m integration tests/integration/test_wrap.py tests/integration/test_config_syntax_diagram_script.py tests/integration/test_cli_syntax.py tests/integration/test_nested_git.py
.venv/bin/python -m nox -s build
```

The build includes the unit tests and both drawing checks. Run it on final changes before delivery. Report counts and limits. Leave unrelated issues alone. Use short logs. If the wrap drawing changes, regenerate only it with `.venv/bin/python scripts/config_syntax_diagram.py --wrap`.

## Delivery

Use the GitHub CLI provided by the owner. In each shell using it run

```sh
source /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh
```

Check `gh auth status -h github.com` before first use. Check `git var GIT_AUTHOR_IDENT` before committing and verify the saved author and trailer. Keep the configured human author and end each commit with `Co-authored-by: Claude Fable 5.2 Claude Code <noreply@anthropic.com>` if this is the model that ran. Verify the actual model. Use SSH origin mycodespace-ai/devcapsule only.

```sh
git push -u origin HEAD:refs/heads/ws-wrapped-projects/wrap-sources-review
gh pr create --base ws-wrapped-projects/wrap-sources --head ws-wrapped-projects/wrap-sources-review --title "Review the grammar and SVG follow-up on #111" --body-file "$TMPDIR/review-body.md"
```

Identify both pairs. For each finding give location, issue, change and test evidence. Separately list what you considered and left alone and why, proposals not implemented, validation counts and limits. Use clear short sentences. If nothing needs changes, do not open an empty PR. If blocked by credentials, network or missing tools, stop and give the precise blocker. End your report with the URL or NO PR.
