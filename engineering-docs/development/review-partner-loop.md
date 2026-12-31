# Pair Review Loop

<a id="the-review-partner-loop"></a>

**Pair Review** is the short name. Previously called the review-partner loop.

How a slice is built by two agent pairs of different engines in this
repository: the rule is topic 9.11 of [`WORKFLOW.md`](../../WORKFLOW.md),
the local arrangements are *Pair Review Loop In This Checkout* in
[`WORKFLOW-LOCAL.md`](../../WORKFLOW-LOCAL.md). This document carries what
the rules leave to practice: the brief template, the round brief, the
assessment comment, the invocation recipes, and the record of the loops
run so far. Keep it current with every loop.

## How to ask for it

The human says, in chat: *implement <the slice> with Pair Review,
with <engine, model> as the review partner.* The agent that receives
it is the implementor. It restates the slice, names the open choices, and
starts when the human says so. Any of the three capsule agents can be
either side.

## The shape

```dot
digraph loop {
  rankdir=LR; node [shape=box];
  owner [label="human\nbrief, decisions, merges PRn"];
  impl [label="implementor pair\nslice as PRn, stacked when needed"];
  rev [label="review partner\nanother engine\nPRn.1 from <branch>-review\nin its own worktree"];
  gate [label="full gate\nin each pair's checkout"];
  main [label="integration branch", shape=folder];
  owner -> impl [label="the slice"];
  impl -> rev [label="written brief:\nscope, files, questions,\nvalidation, delivery"];
  rev -> impl [label="PRn.1: findings,\nevidence, proposals\nnot implemented"];
  impl -> rev [label="round brief,\nat most three", style=dashed];
  impl -> gate; rev -> gate;
  impl -> owner [label="PRn ready;\njudgments listed"];
  owner -> main [label="merge commit"];
}
```

1. The implementor builds the slice on `ws-<workstream>/<slice>` and opens
   PRn with a body that holds a diagram when the change has structure, what
   changed, the judgments for the human, and the validation with counts.
2. The implementor writes the brief, commits it under the workstream's
   `evidence/` directory, creates or resets the review worktree on
   `ws-<workstream>/<slice>-review`, and starts the review partner.
3. The review partner opens PRn.1 against PRn's branch. While it runs, the
   implementor tails its event stream and tells the human in chat when it
   started, what it committed, when its gate ran and when it ended; the
   human reads progress where the human is, not in a log (owner direction,
   2026-10-28, after a print-mode run that was silent for 36 minutes).
4. The implementor reads the diff, posts the assessment, merges or pushes
   back with a round brief. Three rounds at most.
5. The implementor runs the full gate on PRn's branch, records it in PRn and
   in the status file, and hands PRn to the human.

## The brief template

One file. Replace every `<...>`. Every section below earned its place in a
loop; leave none out.

```markdown
# Review brief for the <engine> + <model> pair: PR<n>.1 on <the slice>

<One paragraph: which pair opened PR<n>, its number, title, branch and
base; which earlier reviews of this series exist. Your job is one
improvement pull request against that branch.>

## Your checkout

You are in the git worktree at <absolute path>, on the branch
`<slice branch>-review`, branched from `<slice branch>`. Work only there.
Do not touch the main checkout at <absolute path of the implementor's
checkout>.

Read first, in this order: `AGENTS.md`, `WORKFLOW.md`, `WORKFLOW-LOCAL.md`,
<the work order>, <the workstream status file, naming the section that
records this slice's judgments>, <the module whose docstring is the
contract>.

## GitHub CLI

In every shell you run, first execute:

    . /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh

Then `gh` is logged in to github.com as the owner's account against
<owner/repository>. Do not edit `.bashrc` or any shell profile.

## Validation environment

Your worktree's `devcapsule-src/.venv` exists. Run unit tests and mypy from
`devcapsule-src` with `PYTEST_ADDOPTS="--basetemp=/opt/devcapsule-gate/pytest-<engine>"`.
This PR touches: <the files, grouped by package, new ones marked>. The gate
type-checks `tests/` too. Run `nox -s build` before your final push and
report its result.

<What the review partner must not run: images, capsules, the console
smoke; who runs them instead and where the evidence lands.>

## The task

Review the diff of PR <n> against its base:

    gh pr diff <n>

<What to read first inside the diff: the contract, the module docstring,
the sibling contract.>

Improve it on your branch, focused on exactly three things, in this order:

1. Correctness of the new and modified lines: <the concrete list of
   behaviours to check, written as questions a careful engineer would ask:
   validation and refusals, bounded reads, atomic writes, ordering,
   malformed input, files that vanish mid-scan, what a careless or hostile
   agent could put there, what a host-side command could do to the wrong
   checkout>.
2. Clarity of the new and modified lines. The standard is "obviously no
   deficiencies".
3. Test coverage of the new and modified lines. Add tests where a branch is
   not exercised. Every test must fail if the line it covers is broken. Do
   not pad.
4. Every new or changed test against *Unit Tests* in `WORKFLOW-LOCAL.md`:
   it lives in the mirror and names its unit; it establishes its own
   precondition, calls one public operation and asserts a promised
   postcondition; its docstring states the contract. For each, name what
   would make it fail for a reason that is not a bug. A finding here is a
   finding; "confined to tests" does not dismiss it.
5. The changed code and its tests against *Host Inputs* in
   `WORKFLOW-LOCAL.md`, rules 1 to 6: name every read of the host outside
   an entry layer, every parameter default that reads it, every parameter
   that only a test passes, every constructor that does more than store,
   every decision taken inside an entry layer, and every patch in a new or
   changed test.

Stay inside the PR's scope: <the scope in one sentence>. Do not change
<the neighbours>. Do not widen <the contract>; if you believe it is wrong,
say why in the PR body and keep your change minimal.

## What you must not do

- Do not edit `CURRENT-STATUS.md` files, `intake-dispositions.md`, the
  `evidence/` directory, or run `devcapsule workflow publish`.
- Do not commit the `website` submodule pointer, `.idea/` files,
  `*.egg-info`, `.nox/`, `dist/` or `__pycache__`.
- Do not merge anything. Do not push to `main` or to any branch other than
  your review branch.
- Do not rebase or force-push. Do not build images or run capsules.

## Deliverable

1. Commits on `<slice branch>-review`, each message naming the component
   and the evidence, ending with your `Co-Authored-By:` line:
   `Co-Authored-By: <model name> <engine> <attribution address>`.
2. Push the branch and open one pull request with
   `gh pr create --base <slice branch> --head <slice branch>-review`.
   Title: "Correctness, clarity and coverage review of #<n> (PR<n>.1)".
   The body lists each finding as: what was wrong or unclear, where, what
   you changed, how the test proves it. Separate "changed" from
   "considered and left alone, because". List the proposals you did not
   implement. State the gate result with counts and what was skipped. If
   you find nothing to change, say so in the PR body and open the PR with
   the added tests only, or, if there are none, say that in your final
   report instead of opening an empty PR.
3. Print the PR URL as the last line of your output, or "NO PR" if you
   opened none.

Write the PR body and your report at about 80% ASD-STE100: one fact per
sentence, about twenty words, active voice. Every claim about behavior
must be backed by a test or a command you ran.

If you cannot proceed, because of a blocker like network or credentials,
stop and say exactly what blocked you. Do not work around a blocker.
```

## The round brief

Short, and only about the change requested. It continues the same review
session where the engine allows it.

```markdown
Round <k> of the review of your PR<n>.1 (<URL>) is posted as a comment by
the first pair. Read it with:

    . /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh && gh pr view <n.1> --comments

<Which findings are accepted as written.> One change is requested: <the
change, where, and the test that proves it>.

Make that change on your branch `<slice branch>-review` in this worktree,
run the focused tests and `mypy devcapsule`, run the build gate as before,
commit with a message naming the component and the evidence plus your
Co-Authored-By line, push, update the PR body's gate result, and reply on
the PR with one comment that says what changed and the gate result. The
same limits as before apply: no status files, no publish, no merges, no
rebase or force-push. Print the comment URL as the last line.
```

## The assessment comment

Posted by the implementor on PRn.1, one per round, labelled by pair.

Accepted without a round:

```text
**Accepted at `<sha>` (<pair>, no round needed).** Verified in the review
worktree: <what the implementor ran, with counts>. <Why each finding is
real and each fix the right size, in one sentence each.> Merging into
`<slice branch>` with a merge commit; the gate <and any real-session check>
repeat on the merged branch.
```

Pushed back:

```text
**Round <k> (<pair>).** <What is accepted as it is.> One regression from
finding <i> blocks the merge: <the failure, reproduced, with the command
and its output>. Please <the change>; add <the tests>. Nothing else to
change.
```

Then the merge, by the implementor:

```text
gh pr merge <n.1> --merge --subject "Merge PR #<n.1>: correctness, clarity and coverage review of #<n> (PR<n>.1)" --body "<pair> review of <the slice>, accepted <without a round | after k rounds>. <The findings in one sentence each.>"
```

## Invocation recipes

The review partner runs detached in its worktree so that the implementor's
session can wait for it. `$S` is the implementor's session scratchpad; the
log ends with an exit line the implementor waits for.

Codex, the form every loop so far ran, with the brief on standard input:

```text
cd ~/worktrees/<workstream>-review && nohup setsid bash -c "codex exec -m <model> -s danger-full-access -c 'projects.\"$HOME/worktrees/<workstream>-review\".trust_level=\"trusted\"' - < $S/<brief>.md > $S/<log> 2>&1; echo CODEX_EXIT=\$? >> $S/<log>" > /dev/null 2>&1 &
```

A round continues the same Codex session; the session id is on the
`session id:` line of the first log. `resume` takes no `-s`; the sandbox
goes in as a config override, and `-` reads the round brief from standard
input. Proven on PR240.1, 2026-10-22, after the quoted-prompt form from
the October transcripts failed on Codex 0.157.1:

```text
cd ~/worktrees/<workstream>-review && nohup setsid bash -c "codex exec resume <session-id> -c 'sandbox_mode=\"danger-full-access\"' -c 'projects.\"$HOME/worktrees/<workstream>-review\".trust_level=\"trusted\"' - < $S/<round brief>.md > $S/<log> 2>&1; echo CODEX_EXIT=\$? >> $S/<log>" > /dev/null 2>&1 &
```

Claude Code, the brief on standard input, smoke-tested and run in a full loop 2026-10-22:

```text
cd ~/worktrees/<workstream>-review && nohup setsid bash -c "claude -p --model <model> --dangerously-skip-permissions --output-format stream-json --verbose < $S/<brief>.md > $S/<log> 2>&1; echo CLAUDE_EXIT=\$? >> $S/<log>" > /dev/null 2>&1 &
```

Note on `claude -p`: in single-turn print mode (`-p`), a Bash tool call launched with `run_in_background: true` is killed as soon as the turn finishes waiting. Instruct the review partner in the brief (or pre-warm `.nox/build` and `.nox/webconsole`) to run `nox -s build` synchronously in the foreground; if a `-p` run exits early after starting a background command, resume the same session in the worktree with `claude -c -p --model <model> --dangerously-skip-permissions "<prompt>"`.

Antigravity, proven on PR244.1, 2026-10-22. `-p` takes the prompt as its
own argument, so the model flag goes before it and the brief goes on
standard input behind a one-line instruction; `antigravity -p --model …`
fails, since `-p` then takes `--model` as the prompt. Print mode speaks only
at the end, so the log stays empty until the report:

```text
cd ~/worktrees/<workstream>-review && nohup setsid bash -c "antigravity --model <model> --dangerously-skip-permissions -p 'Follow the review brief on standard input exactly. It is your only instruction.' < $S/<brief>.md > $S/<log> 2>&1; echo ANTIGRAVITY_EXIT=\$? >> $S/<log>" > /dev/null 2>&1 &
```

A round continues the most recent conversation in the worktree with `-c`
before `-p`, the round brief on standard input the same way.

Streaming forms, owner direction of 2026-10-28: print mode speaks only at
the end, so the log is empty until the report and the implementor cannot
tell waiting from a stall. Each engine streams one event per step instead:
Antigravity `--output-format stream-json` before `-p`; Claude Code
`-p --output-format stream-json --verbose`; Codex `exec --json`. The Codex
form was proven on PR304.1, 2026-10-29: `codex exec --json -m <model>
-c 'model_reasoning_effort="high"' -s danger-full-access -c '…trust_level…' -
< brief`, the log a JSONL stream whose `thread.started` event carries the
session id for a round, and whose `item.completed` events of type
`command_execution`, `agent_message` and `error` the implementor filters
into chat, with `CODEX_EXIT=` as the last line. The other two forms are
still to be proven. Until then the signals of progress are the engine's
own log, for Antigravity `~/.gemini/antigravity-cli/cli.log`, the review
worktree's commits and nox environments, and the pull request list.

Prepare the worktree once per slice:

```text
git worktree add ~/worktrees/<workstream>-review -b <slice branch>-review <slice branch>
cd ~/worktrees/<workstream>-review && git submodule update --init website
cd ~/worktrees/<workstream>-review/devcapsule-src && python3.12 -m venv .venv && .venv/bin/python -m pip install -r dev-requirements.txt && .venv/bin/python -m pip install -e . --no-deps
mkdir -p /opt/devcapsule-gate/pytest-<engine>
```

Without the `website` submodule the gate skips the documentation contract
and reports no page count; both pairs of PR304.1 hit this on 2026-10-29.

A later slice resets the same worktree: fetch the slice branch, reset the
worktree hard to it, create the new review branch. Remove the worktree
when the workstream pauses, and say so in its open threads.

## Record of the loops run

| Date | Workstream | Implementor | Review partner | Slices and reviews | Outcome |
|---|---|---|---|---|---|
| 2026-12-31 | component-upgrades, storage budget slice 1: the image usage record | Claude Code, Claude Fable 5.2 (`claude-fable-5-2`) | Codex, GPT-6.3 Astra (`gpt-6.3-astra`, high effort, `exec --json`, about 50 minutes) | [#149](https://github.com/mycodespace-ai/devcapsule/pull/149) / [#150](https://github.com/mycodespace-ai/devcapsule/pull/150), [brief](../wip/2026-09-21-component-upgrades/evidence/2026-12-31-storage-budget/review-brief-slice-1.md) | Accepted `4850ed79` without a round, merged at `60d9d1a5`. The recording moved from `realize_environment` to the callers, because legacy fixtures reached it and listed the real Docker store. A reservation file makes adoption happen once across crashes. Records of another schema stay in place. A brief that said "an error here becomes a deleted image later" got a review of crash and recovery paths. Gate on the merged branch: 4727 passed. |
| 2026-12-31 | component-upgrades, vendor-direct upgrade channel for Claude Code and two pages on components and channels ([issue #145](https://github.com/mycodespace-ai/devcapsule/issues/145)) | Claude Code, Claude Fable 5.2 (`claude-fable-5-2`) | Antigravity, Gemini 4 Carbon (`gemini-4-carbon-high`, print mode, 27 minutes) | [#146](https://github.com/mycodespace-ai/devcapsule/pull/146) / [#147](https://github.com/mycodespace-ai/devcapsule/pull/147), [brief](../wip/2026-09-21-component-upgrades/evidence/2026-12-31-claude-channel/review-brief.md) | Accepted `c7ad4dd2` without a round, merged at `656ecda1`. Two escaped exception types in `select` were real and reproduced; leading-zero versions refused; feed URL checked; documentation facts corrected. A brief that named each document's reader and its most likely error got corrections of fact and no notes inside the pages. Gate on the merged branch: 4649 passed. |
| 2026-12-30 | component-catalog, `grok` (xAI Grok Build CLI `2.0.31`, capability `grok-agent`) and `grok-build` (Cursor `.deb` `3.36.19`, capability `grok-build-ide`), matrix `embedded-43`, from a patch that Grok supplied | Grok (patch, model not recorded), then Claude Code, Claude Fable 5.2 (`claude-fable-5-2`) | Antigravity, Gemini 4 Carbon (`gemini-4-carbon-high`, `--output-format stream-json`, 57 minutes) | [#143](https://github.com/mycodespace-ai/devcapsule/pull/143) / [#144](https://github.com/mycodespace-ai/devcapsule/pull/144), [brief](../wip/2026-08-30-component-catalog/evidence/2026-12-30-grok-components/review-brief.md) | accepted at `643b794e` without a round, merged at `fa741869`; bounded `ar` and tar reading, step-wise link resolution and failure cleanup in `.deb` extraction; cache marker out of every unpacked installation; HTTPS and SHA-256 lock validation; same-origin bounded discovery; four lost VS Code behaviours restored. The reviewer could not fetch the vendor packages, so the implementor ran its code on both real packages before the merge. Gate on the merged branch: 4586 passed |
| 2026-12-21 | component-catalog, compatible base and IDE upgrades | GPT-6 Codex | Claude Code with Claude Fable 5.2 (`claude-fable-5-2`) | [#128](https://github.com/mycodespace-ai/devcapsule/pull/128) / [#129](https://github.com/mycodespace-ai/devcapsule/pull/129) · [brief](../wip/2026-08-30-component-catalog/evidence/2026-12-21-forward-upgrades/review-brief.md) | Accepted `7f91a539` without another round. Merged at `a952b27b`. Avoid identical selections, name the pending digest, cover successive approvals. Follow-ups at `f24485a4`. |
| 2026-12-14 | wrapped-projects, Git refusal diagnostics | GPT-6.3 Astra Codex | Claude Code with Claude Fable 5.2 (`claude-fable-5-2`) | [#111](https://github.com/mycodespace-ai/devcapsule/pull/111) / [#114](https://github.com/mycodespace-ai/devcapsule/pull/114) | Round 1 reconciled the separate advice decision and URL tests with full command reporting. Both pairs passed 96 unit and 109 integration cases. Accepted `a5c720a2`, merged at `b81e7bf9`. |
| 2026-12-14 | wrapped-projects, wrap grammar and diagrams | GPT-6.3 Astra Codex | Claude Code with Claude Fable 5.2 (`claude-fable-5-2`) | [#111](https://github.com/mycodespace-ai/devcapsule/pull/111) / [#113](https://github.com/mycodespace-ai/devcapsule/pull/113) | Named justifications resolved the lost directory at `5d10bb05`. Round 1 moved catalog checks and verified disjoint readings. Round 2 corrected retry syntax and invalid none inputs. Accepted `fbd0faca`, merged at `b636fd4c`. Both pairs passed 297 focused tests. |
| 2026-12-14 | wrapped-projects, multi-source wrap for 0.3.1 | GPT-6.3 Astra Codex | Claude Code with Claude Fable 5.2 (`claude-fable-5-2`) | [#111](https://github.com/mycodespace-ai/devcapsule/pull/111) / [#112](https://github.com/mycodespace-ai/devcapsule/pull/112) | Eight findings accepted at `8735df5e`. Round 1 withheld credentials in typed and recorded addresses. Accepted at `e1bf2372`, merged into #111 at `fd44fd0e`. Both pairs passed 163 focused and 92 integration cases. |
| 2026-12-14 | component-catalog, `gh` (GitHub CLI `2.107.0`, capability `github-cli`, matrix `embedded-39`) for 0.3.1 | Antigravity, Gemini 4 Neon | Codex, GPT-6.2 Astra (`gpt-6.2-astra`, high effort, `exec --json`; owner-approved after Codex `0.167.0` refused `gpt-6.3-astra`) | `ws-component-catalog/gh` / `ws-component-catalog/gh-review` (branch-based over SSH, owner-approved while `gh` is absent in this capsule); [brief](../wip/2026-08-30-component-catalog/evidence/2026-12-14-gh-component/review-brief.md), [assessment](../wip/2026-08-30-component-catalog/evidence/2026-12-14-gh-component/assessment.md) | Accepted at `8d1dab11` without a round, merged into `ws-component-catalog/gh` at `83766899`. Reviewer extracted shared strict URL/authority/port/version validation (`gh_release.py`), replaced shell `tar \| grep` with a Python offline installer (`_INSTALL_ARCHIVE`) rejecting links/traversal/`.build` and checking fixed modes, non-empty `LICENSE`, exit code, and exact first-line version banner, simplified `runtime_template` with `dataclasses.replace`, proved `GH_TOKEN` stays out of persisted checkout records and `docker run` argv, aligned unit tests with *Unit Tests* rules 1–4, and added four synthetic-archive recipe integration tests. Merged gate: 4,043 unit passes (1 known `uid=0` legacy test in `tests/test_recursive_host.py` excluded), 99% diff coverage (127/128 lines, 100% branch coverage on `gh*.py`), 678 offline integration passes (28 skipped), 43 `gh`/matrix/catalog integration passes including real `linux-amd64` Docker smoke on the revised installer, 511 web console passes, 413 `mypy` files, 0 convention breaches, PEX built and smoked (`docs-contract` skipped for uninitialized `website`). Thread `01a274b4-0669-73d3-b1dd-ea9e413dfa9a` exited 0; note `-o <report>` overwrote the reviewer's detailed report with its final summary (recovered from `stream.jsonl`; use a separate `-o` file). Three unimplemented proposals recorded in workstream Open Threads. |
| 2026-12-14 | maintenance, launcher and base image contract for 0.3.1 | GPT-6.3 Astra Codex | Claude Code with Claude Fable 5.2 (`claude-fable-5-2`) | [#108](https://github.com/mycodespace-ai/devcapsule/pull/108) / [#109](https://github.com/mycodespace-ai/devcapsule/pull/109) | Accepted at `0365f0b2`, merged into #108 at `0981ca8d`. Partial legacy provider tables, label boundaries and installer coverage. Three rounds settled decimal parsing, optional services and one warning per successful selection. Review gate passed 3,934 Python and 511 console tests. 128 focused integration tests passed. [Brief](../wip/2026-09-18-maintenance/evidence/2026-12-14-launcher-base-review.md). |
| 2026-12-13 | wrapped-projects, nested Git implementation for 0.3.1 | GPT-6.3 Astra Codex | Gemini 4 Carbon Antigravity (`gemini-4-carbon-high`) | [#104](https://github.com/mycodespace-ai/devcapsule/pull/104), [brief](../wip/2026-11-02-wrapped-projects/evidence/2026-12-13-nested-git-implementation-review.md), [#105](https://github.com/mycodespace-ai/devcapsule/pull/105) | Round 1 delivered ffc9fa9a. Accepted and merged at b4da861d after checking Git admission, Docker mount collisions, rawlink storage and migration, website CI and regression tests. No further round. |
| 2026-12-13 | wrapped-projects, nested Git design for 0.3.1 | GPT-6.3 Astra Codex | Antigravity, Gemini 4 Carbon High (`gemini-4-carbon-high`) | [#103](https://github.com/mycodespace-ai/devcapsule/pull/103), [brief](../wip/2026-11-02-wrapped-projects/evidence/2026-12-13-nested-git-design-review.md) | Automated review halted on HTTP 404. The owner supplied a read-only Gemini review of cac875a9. The implementor [assessed F1–F7](../wip/2026-11-02-wrapped-projects/evidence/2026-12-13-nested-git-design-assessment.md) on #103. No partner commit or separate review PR. |
| 2026-12-13 | maintenance, blog entry "One grammar instead of seven": clarity and language review | Claude Code, Claude Opus 5.5 (`claude-opus-5-5`) | Antigravity, Gemini 4 Carbon (`gemini-4-carbon-high`, `--effort high`, `--output-format stream-json`) | [#101](https://github.com/mycodespace-ai/devcapsule/pull/101) / [#102](https://github.com/mycodespace-ai/devcapsule/pull/102) | the first Pair Review of prose; accepted at `c97d1d15` without a round; 13 minutes; the brief asked for clarity for an outside reader and no LLM phrasing, facts unchanged; the reviewer defined repository terms at first use, removed bold lead-ins, announcing sentences and the closing moral, and corrected the PR of the 14-test removal (#96, not #98); it also introduced two overstated figures and a counterfactual, which the implementor corrected after the merge; no gate, Markdown only. [Brief](../wip/2026-09-18-maintenance/evidence/2026-12-13-blog-config-grammar/review-brief.md) |
| 2026-12-09 | maintenance, the grammar of `project config` as data, slice 2: removal of the redundant tests | Claude Code, Claude Fable 5.2 (`claude-fable-5-2`) | Antigravity, Gemini 4 Carbon (`gemini-4-carbon-high`, `--output-format stream-json`) | [#94](https://github.com/mycodespace-ai/devcapsule/pull/94) / [#95](https://github.com/mycodespace-ai/devcapsule/pull/95) | accepted at `388e6894` without a round, merged at `6be27cb8`; 37 minutes; the brief asked for seven mutations with the failing test of each, and three had none after the removal; the reviewer added those tests and made the diagram script read the expression itself; gate on the merged branch 3,720 unit and 578 integration passes |
| 2026-12-09 | maintenance, the grammar of `project config` as data, slice 3: the advanced commands and the earlier spellings | Claude Code, Claude Fable 5.2 (`claude-fable-5-2`) | Antigravity, Gemini 4 Carbon (`gemini-4-carbon-high`, `--output-format stream-json`) | [#96](https://github.com/mycodespace-ai/devcapsule/pull/96) / [#97](https://github.com/mycodespace-ai/devcapsule/pull/97) | accepted at `1c0dd4ba` without a round, merged at `85b06045`; 30 minutes; the brief asked for an equivalence check of 21 commands against their removed `argparse` declarations and for eight mutations; the reviewer found two defects of the new `Rest` under `Opt`, one of the author's retired-option check, and one ignored flag; every mutation had a failing test; gate on the merged branch 3,786 unit and 587 integration passes |
| 2026-12-09 | maintenance, the grammar of `project config` as data, slice 1 (0.3.1 experiment) | Claude Code, Claude Fable 5.2 (`claude-fable-5-2`) | Antigravity, Gemini 4 Carbon (`gemini-4-carbon-high`, `--output-format stream-json`) | [#92](https://github.com/mycodespace-ai/devcapsule/pull/92) / [#93](https://github.com/mycodespace-ai/devcapsule/pull/93) | accepted at `a194e459` without a round, merged at `6b74de3f`; 29 minutes; the reviewer refused repeated options, aligned negative numbers with `argparse`, corrected two `authorize` refusals and the default `outside` on a repeated position, and found that `authorize ACCESS none --recommended` lost its function; gate on the merged branch 3,721 unit and 653 integration passes |
| 2026-12-02 | maintenance, the `project config` command line | Claude Code, Claude Fable 5.2 (`claude-fable-5-2`) | Codex, GPT-6.2 Astra (`gpt-6.2-astra`, reasoning effort high) | [#84](https://github.com/mycodespace-ai/devcapsule/pull/84) / [#85](https://github.com/mycodespace-ai/devcapsule/pull/85) | accepted at `f8506fa6` without a round, merged at `a1a8acba` (preceded by a read-only [design consultation](../wip/2026-09-18-maintenance/evidence/2026-12-02-config-cli/design-consult-report.md) with the same partner, which moved consent back to its own verb and discovery to `show --choices` before code was written). PR #85 stopped the console's scope scan at the option terminator and held both packages to the same vectors, re-classified a kept request at confirmation, kept `--advanced` within help, made discovery read without repairing an activation and read the mounted selection in a capsule, made `forget` identify one answer before removing it, resolved a scoped software edit to the declared spelling, and limited `use --recommended` to a provider choice. Merged gate: 3,551 unit passes, 511 web console passes, 384 `mypy` files, 0 convention breaches, 250 contract pages, executable built and smoked; 317 command-line integration passes run locally. `codex exec --json -m gpt-6.2-astra -c 'model_reasoning_effort="high"' -s danger-full-access -c 'projects."…".trust_level="trusted"' -o <report> - < brief` streamed its events and exited 0 both times; `--basetemp=/tmp/pytest-codex`. The implementor ran the reviewed discovery inside a running capsule, the one path the reviewer could only read. [Brief](../wip/2026-09-18-maintenance/evidence/2026-12-02-config-cli/review-brief.md) committed; four proposals recorded in the workstream status. |
| 2026-12-02 | maintenance, the syntax diagram of `project config`, added to #84 after its review settled | Claude Code, Claude Fable 5.2 (`claude-fable-5-2`) | Codex, GPT-6.2 Astra (`gpt-6.2-astra`, reasoning effort high) | [#84](https://github.com/mycodespace-ai/devcapsule/pull/84) / [#86](https://github.com/mycodespace-ai/devcapsule/pull/86) | accepted at `895e6319` after one round, merged at `e7b65462`. Round 0 found that a preview was drawn as a write and that the project's `set` and `forget` took any name, wrote both files only after Graphviz succeeds, bound the image to its source with a checksum of the rendering, and moved the comparisons with the program to the integration suite, where each of the grammar's command lines runs against the real program. It also redrew the diagram with merged tails and shared end marks. The round brief asked for the same truth in the earlier shape, in eight named changes, and round 1 delivered them. The round continued the session with `codex exec resume <thread id> --json -m <model> -c 'sandbox_mode="danger-full-access"' - < <round brief>`. |
| 2026-12-01 | project-profiles, `project init --profile static-web` and slot value queries for `0.3.1` | Antigravity, Gemini 4 Carbon (high effort) | Claude Code, Claude Fable 5.2 (`claude-fable-5-2`, `--effort high`) | [#80](https://github.com/mycodespace-ai/devcapsule/pull/80) / [#81](https://github.com/mycodespace-ai/devcapsule/pull/81) | accepted at `2a1a8050` without a round, merged at `cb20444f` (preceded by a read-only work-order review [`2026-12-01-work-order-review.md`](../wip/2026-12-01-project-profiles/evidence/2026-12-01-work-order-review.md) catching `T1`–`T21` before code was written); PR #81 refused unusable starter paths (`site` symlink or regular file) before the first prompt/write, fixed declined IDE vendor-download remedies (`_without_acquisition`), HTML-escaped `.html` template values, hardened `site/checks/check.py` (exact URL loading, `ThreadingHTTPServer`, `PlaywrightError` handling), replaced report line-slicing with `InitializeReport.summary_lines()`, and split multi-action unit tests into single-action Hoare triples with 12 added branch tests and 16 revert checks. Merged gate: 3,470 unit passes, 474 webconsole passes, 381+9 `mypy` files, 0 convention breaches, 249 `website` contract pages, 17 Playwright/PTY/CLI integration passes (0 skipped), and rebuilt PEX smoke passed. Inside a root (`uid=0`) dogfood capsule, `IS_SANDBOX=1 claude -p --model claude-fable-5-2 --effort high --dangerously-skip-permissions --output-format stream-json --verbose` streamed 918 JSONL events cleanly and exited 0; `--basetemp=/tmp/pytest-<engine>` avoided both read-only `/opt` and `/home/devcapsule` mount-backing collisions. [Brief](../wip/2026-12-01-project-profiles/evidence/2026-12-01-slice-1-review-brief.md) and [assessment](../wip/2026-12-01-project-profiles/evidence/2026-12-01-slice-1-review.md) committed; seven out-of-scope proposals recorded in workstream status. |
| 2026-11-18 | maintenance, Graphviz component and CI policy | gpt-6.1-sol Codex | Claude Code, Fable 5.2 (`claude-fable-5-2`) | [#56](https://github.com/mycodespace-ai/devcapsule/pull/56) / [#58](https://github.com/mycodespace-ai/devcapsule/pull/58) | accepted at `5b39c09b` after one correction round, merged at `9df832f9`; fixed grouped staging modes and ARM version matching, aligned smoke PATH with production, strengthened runtime/validation checks and tests. Round 1 made the umask regression establish 077 and restore it, with red-before/green-after proof. Reviewer gate: 3,433 unit and 474 console passes, 26 integration passes; docs contract skipped for its absent website. Implementor independently passed 74 focused and 26 integration cases; final merged gate and native rerun are recorded in the maintenance status. Both detached turns exited 0 in the same confirmed-model session. [Brief](../wip/2026-09-18-maintenance/evidence/2026-11-18-graphviz-review/review-brief.md) and [round 1](../wip/2026-09-18-maintenance/evidence/2026-11-18-graphviz-review/round-1.md) retained. Larger public-API and test-documentation proposals remain optional follow-ups. |
| 2026-11-18 | maintenance, recursive dry-run Docker group zero | GPT-6 Codex pair | Antigravity, Gemini 4 Hydrogen (`gemini-4-hydrogen`) | #57 / no review PR | accepted `9eca39f0` without edits or a round; validates non-negative groups, unique root-group entry, invalid-ID rejection and whole-file integration migration. Both pairs: 3,409 unit passes, 12 focused integration passes, 474 console passes, types/conventions and CLI/PEX smoke passed. Reviewer docs contract skipped (website absent); implementor passed it. Exact model confirmed in streaming init; detached reviewer exited 0. Brief: maintenance evidence/2026-11-18-recursive-group/review-brief.md. |
| 2026-11-18 | maintenance, RC4 CLI documentation audit | GPT-6 Codex pair | Antigravity, Gemini 4 Hydrogen (`gemini-4-hydrogen`) | #55 / no review PR | accepted `bab6ec85` without edits or a round; reviewer checked docs against adapters, kit layout, help and links. Full gate: 3412 unit passes and the same three local fixture failures; reviewer docs contract skipped (website absent). Implementor: 249 contract pages, 253 website pages / 20,978 links, 93 help pages, 51 shell blocks, 32 focused integration and 474 console passes, PEX/smoke passed. Bootstrap's wrong default-path help is filed as a maintenance bug. Streaming init confirmed the model; detached reviewer exited 0. Brief: maintenance evidence/2026-11-18-cli-docs/review-brief.md. |
| 2026-11-17 | maintenance, final RC4 presentation CLI rewiring | GPT-6 Codex pair | Antigravity, `gemini-4-hydrogen` pair | [#52](https://github.com/mycodespace-ai/devcapsule/pull/52)/[#54](https://github.com/mycodespace-ai/devcapsule/pull/54) | accepted at `7e95e2d5` after one correction round, merged at `40ae058b`; direct formatter coverage and defensive project-root normalization. Round 1 corrected explicit port 0 versus omitted/default ports, with 8 red-before/green-after cases and default 80/443 equivalence retained. Reviewer: 36 formatter, 32 focused integration, 191 integration/13 skips, 474 console passes; final full gate 3412 unit passes with 3 known environment failures; its docs contract skipped for uninitialized website, implementor separately verified 249 pages. First invocation could not see stdin brief; same-session continuation read its committed path. Exact model confirmed, all invocations exited 0. [Brief](../wip/2026-09-18-maintenance/evidence/2026-11-17-cli-syntax/rc4-review-brief.md) and [round 1](../wip/2026-09-18-maintenance/evidence/2026-11-17-cli-syntax/rc4-round-1.md) retained. No unimplemented review proposal remains. |
| 2026-11-17 | maintenance, initial CLI help/recording-kit slice for RC4 | GPT-6 Codex pair | Antigravity, `gemini-4-hydrogen` pair | [#52](https://github.com/mycodespace-ai/devcapsule/pull/52)/[#53](https://github.com/mycodespace-ai/devcapsule/pull/53) | accepted at `d0f2e8bb` after one correction round, merged at `ec38720d`; staged kit installation and blank-version validation. Round 1 restored existing symlink behavior and proved cleanup with an actual EFBIG subprocess failure (red with direct writes, green with staging). Reviewer: 31 focused unit, 4 integration passes; full gate 3376 unit passes and three previously observed environment failures. Post-merge validation and pending product choices are in maintenance status. Exact model confirmed in both streaming invocations, same conversation, both exit 0. [Brief](../wip/2026-09-18-maintenance/evidence/2026-11-17-cli-syntax/review-brief.md) and [round 1](../wip/2026-09-18-maintenance/evidence/2026-11-17-cli-syntax/round-1.md) committed; no unimplemented reviewer proposal remains. |
| 2026-11-16 | presentations, portable E2E authoring for 0.3.1 | GPT-6 Codex pair | Antigravity, Gemini 4 Hydrogen High pair (`gemini-4-hydrogen-high`, `--effort high`) | #43/#46 | accepted at `e331693f` after one correction round, merged at `d4564313`; guarded direct Script inputs, encoder command/output and console URLs, retained undecodable-token fallback, and added recorder/CLI/PEX coverage. Round 1 split multi-operation unit tests and removed fixed-cadence assertions. Reviewer: 148 focused, 11 integration, 474 console tests; 353 mypy files; full gate stopped at inherited Docker-group failure; docs contract skipped in review worktree. Implementor final checks recorded in the presentations validation record. Both invocations streamed events; the `-c` continuation retained conversation `861df986-5407-4636-8a5d-3a2d26da53fc`, model and high effort; both exited 0. Briefs are committed under the workstream evidence directory. |
| 2026-11-16 | github-auth, launcher-owned GitHub SSH proxy for release 0.3.1 | GPT-6 Codex | Antigravity, Gemini 4 Hydrogen High (`gemini-4-hydrogen-high`, high effort) | #47/#44 | Accepted after round 2 at `455d3acc`, merged at `9638cb11`; bounded handshake and cleanup, diagnostics/disclosure and parser/authorization/process coverage. 64 focused tests; 3320 unit passes with two inherited Docker gid-zero failures; types/conventions, PEX/smoke, docs and 474 console tests passed. Rebuilt PEX authenticated read and missing-socket control passed. [Final record](../wip/2026-11-16-github-auth/evidence/2026-11-16-final-review.md) states limits and follow-ups. |
| 2026-11-12 | maintenance, the rewrite of PR #26 with host inputs as values and no patch in a touched test (`0.3.1`) | Claude Code, Claude Fable 5.2 pair | Codex, gpt-6-astra (high) pair | #26/#28 | accepted at `04770142` without a round, merged at `83d238b8`; the first loop whose brief holds the code to *Host Inputs* and asks the reviewer to review the rule itself, as an agent that must follow it with no other context; the reviewer restored 0.3.0's order of launch file and launch variable, replaced two integration oracles that repeated the implementation, proved the real owner change by passing the caller's uid as a value, and closed three of the implementor's five uncaught faults with integration tests and no patch; its "On the rule" table named seven places where two agents would read the rule differently, recorded in the `maintenance` status for the owner's ruling; 12 planted faults of its own, 4 caught by mirror tests, 1 by a legacy unit test, 5 by integration tests, 2 by nothing; the capsule's 17 standing failures unchanged; brief committed under `evidence/2026-11-12-host-inputs-as-values/review-brief.md` |
| 2026-11-11 | maintenance, PR #18's test-only parameters removed and the tests set the host at its source (follow-up to #18, `0.3.1`) | Claude Code, Claude Fable 5.2 pair | Codex, gpt-6-astra (high) pair | #26/#27 | accepted at `1b5d3fc7` without a round, merged at `60ad2c5a`; the first loop whose brief asks for the hosted check's result and names the capsule's standing unit failures, and whose review started only on a green hosted run; the reviewer corrected a docstring that claimed more than the launcher enforces, ended each process-wide test patch with its action, read the session environment when the supervisor is made, replaced an expected value derived from the constant under test, and added a test of the default build-record lookup that the implementor had recorded as impossible; 13 planted faults of its own and 25 of the implementor's 26 caught by the unit files, the last by the integration file; GitHub runs no check on a pull request into a slice branch, so the hosted run of #26 after the merge is the one that counts; the capsule's 17 standing failures keep `nox -s build` from passing as one session, its parts were run one by one; four proposals recorded in the `maintenance` status; brief committed under `evidence/2026-11-11-host-inputs-at-source/review-brief.md` |
| 2026-11-08 / 2026-11-09 | maintenance, launcher-delivered web console (`D-0017`, 0.3.1 candidate 2 blocker, stacked on #18) | Antigravity, Gemini 4 Argon (High) pair | Claude Code, Claude Fable 5.1 pair | #16/#17 | accepted at `e23e22c7` without a round, merged at `9919f4ce`, and rebased onto PR #18 (`ws-maintenance/webconsole-legacy-tests`) per owner decision `stacked-delivery-branch = force-push-pr-16`; the reviewer removed the dead per-start `import psutil` subprocess probe (`WEBCONSOLE_RECIPE` 11 settles compatibility on the host) and unified console package precedence in `console_package_path`, fixed `extract_webconsole_bundle` to mask `external_attr >> 16` with `S_IFMT` so typeless regular zip entries (`ZipFile.writestr`) extract, pinned `match=` on every bundle refusal test (99% bundle coverage), tightened `DEVCAPSULE_DEV_WEBCONSOLE` to `1`/`true`/`0`/`false`, and aligned `D-0017` and the bug record; stacked gate 2904 unit tests, 40 integration (3 skipped), 458 webconsole, 332 mypy files, 104 legacy / 44 conforming files with 0 breaches, 249 contract pages, plus live base-Python HTTP check; remaining unimplemented proposals recorded in `maintenance` status; brief committed under `evidence/2026-11-08-webconsole-delivery/review-brief.md` |
| 2026-11-09 | maintenance, whole-file legacy test retirement and 4-file refurbishment (`0.3.1` prerequisite) | Antigravity, Gemini 4 Argon (High) pair | Claude Code, Claude Fable 5.1 pair | #18/#19 | accepted at `4aac5dfc` without a round, merged at `a1aad17f`; completed `__all__` in `console.py`, `entrypoint.py` and `materialization.py`, dropped a dead `subprocess` import in `project.py`, stated basename pairing and mirror test deletion refusal across rule 5, the companion, the developer guide and the checker with 4 new checker tests, proved `entrypoint.run` writes session variables only into the supplied `environ`, and restored interpreter-path matching in `test_console_tools.py`; hosted CI on `e301367d` caught `/ide-config` state-slot paths in `test_entrypoint.py` (masked inside the PyCharm capsule), resolved by confining `make_plan` to `tmp_path` and injecting `runtime_root`, `caller_uid`, and `configure_logs` across `filesystem.py`, `identity.py`, and `entrypoint.run` (`test_filesystem.py` added, implementing PR #19's third proposal with zero global state); gate 2842 unit, 36 integration (1 skipped), 458 webconsole, 330 mypy files, 104 legacy / 43 conforming files with 0 breaches, 249 contract pages; two remaining proposals recorded in `maintenance` status; brief committed under `evidence/2026-11-08-webconsole-legacy-tests/review-brief.md` |
| 2026-11-08 | maintenance, the web console's Files page (slice 2 of 0.3.1) | Antigravity, Gemini 4 Argon (High) pair | Claude Code, Claude Fable 5.1 pair | #12/#13 | accepted at `49bb2e8e` without a round, merged at `83949a30`; the first loop with the pairs reversed at the owner's word, the reviewer's pair writing the implementor brief from the owner's order; the reviewer removed a raw-route branch that detected its own test and repointed the legacy permission test at the streaming open, and smoked the routes against a standalone console; gate on the merged branch 458 console tests, 2825 unit tests, 0 breaches, 249 contract pages; both briefs committed under the workstream's evidence; the Antigravity stream-json form relayed one event per tool step, proving that form |
| 2026-10-30 | maintenance, user-docs 0.3.0 CLI alignment Batch 1 (`reference`, `updates`, `troubleshooting`) | Antigravity, Gemini 4 Argon (High) pair | Codex, gpt-6-astra (high) pair | #319/#320 | accepted at `71243a0c` without a revision round, merged at `0c0006c4`; 10-file audit with 106 CLI `--help` and scratch probes; 13 source-verified fixes across 9 files (`omit --unverified` vs. `recommend`, `docker-args` shared store, direct `state adopt` directory semantics, `DEVCAPSULE_CONFIG_HOME` disabling in-capsule settings fallback, secret vs. directory bindings and channel IDs, `project info --json` types and text sections, all 11 freshness adapters, schema-2 `config show --json`, offline rollback base-image prerequisite, `launcher-updates.md` component-channel check vs. GitHub releases, `already fully initialized` vs. `Honored existing`, JetBrains `log` slot, and `checkouts/NAME.checkout.toml` cleanup paths); two CLI help/migration-hint gaps filed as a `maintenance` bug; 192 contract pages, 23 website tests, 196 HTML pages, 14,441 links/anchors, and 92 `release_docs` tests passed |
| 2026-10-30 | maintenance, CI path gating and advisory diff coverage | GPT-6 Codex | Claude Code, Claude Fable 5.1 | #312/#314 | accepted at `2dd3f14e` without a revision round; commit pin, real test inputs, large-PR fallback and routing/nested-path tests; 70 focused tests and reviewer full gate passed; stream-json/verbose invocation proven; native GUI warning verified by closed probe #313 |
| 2026-10-29 | maintenance, the explicit IDE requirement override (0.3.0) | Claude Code, Claude Fable 5.1 pair | Codex, gpt-6-astra (high) pair | #304/#306 | accepted at `6dd56fee` without a round, merged at `3bfb3a16`; the reviewer found the software-approval offer running before the IDE request was checked, the advertised override failing for a saved IDE that already conflicted with a later requirement, the optional-download recovery rebuilding the plan without the departure, and the local-base minimum guards reading the departed IDE's minimum; four fixes, 15 tests; one proposal, the legacy-lock replacement defect, filed as a bug; the first loop on Codex's `exec --json` event stream, relayed in chat as the owner directed; the review's docs check failed on a `versions.yaml` line the implementor's merge of `main` had dropped, fixed on the base before the review PR opened; the brief committed under the workstream's evidence |
| 2026-10-28 | maintenance, VS Code as an IDE surface (0.3.0) | Antigravity, Gemini 4 Argon (High) pair, then Claude Code, Claude Fable 5.1 pair | Antigravity, Gemini 4 Argon (High) pair | #301/#302 | accepted at `bd3c6ade` without a round, merged at `241e7b10`; the implementing session was cut by a power outage with the slice uncommitted and its smoke unfinished, and the second pair took it over, committed it, ran the recorded IDE smoke from a temporary clone inside a capsule and opened the PR; the reviewer found the lock's version, url and sha256 unchecked, an empty-credential or whitespace URL establishing a trust channel, the discovery accepting a hostless URL by prefix, and `config ide` reporting the recommendation rather than the composed lock; 2544 unit tests on the merged branch; print mode was silent for 36 minutes, which produced the owner's direction on streaming output and on relaying progress; the brief committed under the workstream's evidence |
| 2026-10-28 | maintenance, the configuration home and the home commands (0.3.0) | Codex, gpt-6-astra pair | Claude Code, Claude Fable 5.1 pair | #299/#300 | accepted at `36bec84` without a round, merged at `e83c0881`; the implementor was dispatched from the project-management session with the work order as its brief and stopped twice on blockers, the evidence location and an undeclared dependency, both cleared from the dispatching side; the reviewer reproduced every launcher-owned write failing inside a capsule under the launcher's exported home and replaced the order's in-capsule refusal with a read of the mounted settings until the capsule has its own; 2515 unit tests on the merged branch; all briefs committed under the workstream's evidence |
| 2026-10-27 | maintenance, session diagnostics snapshot and export | Antigravity, Gemini 4 Argon (High) pair | Codex, gpt-6-astra pair | #293/#295 | accepted at `c190d1cf` without a round and merged at `5cc52392`; nine hardenings (bare/quoted/`%`-encoded and structured JSON credential redaction, live container verification across unfinished sessions, bounded `O_NOFOLLOW`/`O_NONBLOCK` manifest and IDE log reads with a 4,096-entry cap, shared `dir_fd`-pinned mode-`0600` output helper, WebSocket Ping/split-frame greeting buffering, tar-slip session/slot path validation, and CLI `OSError` diagnostics) with 33 new focused regression checks (42 total); post-merge gate 2380 unit / 17 packaging / 357 webconsole, 189 docs pages, plus real-container E2E fault-injection check passed; three unimplemented proposals recorded in `maintenance` status; the brief committed under the workstream's evidence |
| 2026-10-30 | maintenance, user documentation 0.3.0 CLI alignment and prose review (Batch 3: README, getting-started, your-project, containment) | Antigravity, Gemini 4 Argon (High) pair | Codex, gpt-6-astra (high) pair | #323/#324 | accepted at `f218a6d5` without a round, merged at `18728ce8`; ten source-verified fixes across all 10 files (embedded SCIE Python runtime in `install.md` per `build-pex.sh:279`, `authorize network/docker-daemon default` grant vs. deny distinction in `granting-and-withdrawing.md` per `authorization.py:54,333`, one-run `--authorize` host-access scope in `the-boundary.md` per `_run_flow.py:153`, `development-sudo` capability/security-opt behavior per `_launcher.py:1706`, schema-2 manifest table reference and `drop env`/`--preview`/`recommend cpus` in `declare-needs.md` per `manifest_schemas.py:57`, and shared `docker-args`/`config env` replacement semantics in `services-and-ports.md`); `docs-contract` 192 pages, `website.sh build && check` 23 tests / 196 HTML pages / 14,449 links-anchors, 92 `release_docs` tests, and `smoke` passed; one Batch 5 follow-up (`docs/sessions/what-persists.md:8`) recorded; brief committed under `evidence/2026-10-30-docs-batch-3/review-brief.md` |
| 2026-10-27 | maintenance, release documentation automation (C20 for 0.3.0) | Codex, gpt-6-astra pair | Claude Code, Claude Fable 5.1 pair | #294/#296 | accepted at `59d56c2` after one round, merged at `7bb8883`; the implementor was dispatched from the project-management session with the work order as its brief, and corrected the order's sequence from the final-tag protocol, promotion before the last candidate; the reviewer found the placeholder rule refusing the 0.2.14 notes as published and the manifest reader refusing a candidate listed as development, both proven against the repository's own files; the round was on a placeholder wrapped across lines, which the reviewer's first rule had let through; 2430 unit tests on the merged branch; both briefs committed under the workstream's evidence |
| 2026-10-26 | maintenance, the manifest's two schemas as classes | Claude Code, Claude Fable 5.1 pair | Codex, gpt-6-astra pair | #289/#290 | accepted at `94d2108` without a round; the reviewer made schema admission lossless (explicit empty fields, duplicates and reasons kept so `manifest_for` reproduces the file), validated the schema-1 policy before migration, refused a plain `init` write to a schema-1 file, tightened the legacy-lock rule for evidenced locks with unrecognized generations, and corrected a remedy the order had named but admission made unreachable; 2338 unit tests on the merged branch; the brief committed under the workstream's evidence |
| 2026-10-24 | project-management, the CLI UX redesign work order | Claude Fable 5.1 pair | Codex, gpt-6-astra pair | #258/#259 | the first loop on a document rather than code; accepted at `30ecdca` after one round; the reviewer reproduced 23 catalogued deficiencies with 67 CLI invocations and no container, overturned two of the draft's claims and added two reproduced gaps and thirteen owner questions; the round was on review notes written into the user-facing part, moved to the decisions part; the briefs committed under the workstream's evidence |
| 2026-10-23 | maintenance, general saved Docker arguments | GPT-6 Codex | Claude Code, Claude Fable 5.1 | #253/#255 | accepted at `af39c59` after two rounds; persistent session-log masking, conservative refusal of ambiguous environment edits, overlapping candidate masking, attached launcher-owned short flags; 319 independent focused tests; reviewer gate 1769 unit / 17 packaging / 293 webconsole, 188 docs pages; separate environment spellings documented, no GPU execution |
| 2026-10-30 | maintenance, user documentation 0.3.0 CLI alignment and prose review (Batch 4: everyday-development, working-with-ai) | Antigravity, Gemini 4 Argon (High) pair | Codex, gpt-6-astra (high) pair | #325/#326 | accepted at `5f734995` without a round, merged at `65fa4958`; fifteen source-verified fixes across all 10 files (including residual `GIT_USER_NAME`/`GIT_USER_EMAIL` forwarding vs. generic `container_runtime` in `git.md`, linked-worktree `.git` and same-UID agent slot scope, `--force` rejecting `--save` per `_run_flow.py:85`, `/opt/xtras` -> `/home/devcapsule/xtras` symlink per `materialization.py:627`, all three Playwright env vars, `config restore` offer-only scope per `project.py:1740`, `config unbind` before `omit` per `bindings.py:131`, managed-only `_seed_component_state` per `project.py:2638`, Antigravity origin/credential scope per `trust.py:144` & `antigravity_cli.py:147`, and `bash -n` shell syntax fix in `hosted-and-local-models.md`); `docs-contract` 192 pages, `website.sh build && check` 23 tests / 196 HTML pages / 14,471 links-anchors, 92 `release_docs` tests, and `smoke` passed; unimplemented proposals recorded; brief committed under `evidence/2026-10-30-docs-batch-4/review-brief.md` |
| 2026-10-23 | maintenance, checkout environment for 0.3.0 | GPT-6 Codex | Claude Code, Claude Fable 5.1 | #253/#254 | accepted at `65bed97` without a round; record lookup without recovery, early validation, file diagnostics, idempotent removal and coverage; review gate 1745 unit / 17 packaging / 293 webconsole, 188 docs pages; host-mounted scratch broke an unrelated unmountable-path test, tmpfs scratch passed; keep gate logs outside pytest basetemp |
| 2026-10-09 to 2026-10-10 | capsule-webconsole | Claude Fable 5.1 pair | Codex, gpt-6-astra pair | #184/#185, #186/#187, #188/#189, #190/#191, #192/#193, #194/#195, #196/#197, #199/#200, #201/#202, #203/#204, #205/#206 | every review merged; one round on #185 and one on #200; stacked branches kept consistent by merging, after a GitHub rebase of a base had broken the stack once |
| 2026-10-11 | maintenance, session diagnostics | Claude Fable 5.1 pair | Codex, gpt-6-astra pair | #207/#208; #209/#210, #211, #212 | #208 merged without a round with five real gaps; #210's proposals became a design change; #212 used the third round; the owner changed the design once between rounds and the loop absorbed it |
| 2026-10-12 | maintenance | | | | the process record sent to the trading-research sample project's `project-management` as an intake item; it is the source of the lessons below |
| 2026-10-30 | maintenance, 0.3.0 user documentation CLI alignment — Batch 5 (`sessions/`, `collaboration/`, `platforms/`) | Antigravity, Gemini 4 Argon (High) pair | Codex, gpt-6-astra pair | #327/#328 | accepted at `59bc1bae` without a round, merged at `edcab618`; file-by-file review across all 9 pages (`several-projects.md` and `another-machine.md` stubs retired) fixed 8 files (`256 MiB` default session-log budget, `HomeDefaults` keys `memory`/`cpus` and URL-encoded `<creator>/<slug>` paths, `project list` host vs in-capsule behavior and `DEVCAPSULE_CONFIG_HOME` isolated-home guidance, home-wide console `trust` scope, `env set` leading-dash rule, `HttpOnly; SameSite=Strict` RFC 6265 host-shared cookie behavior on `127.0.0.1`, `--workstream` subcommand scope, and `project-management` non-forwardability); 92 `release_docs` tests, 17 shell fences, 26 CLI checks, 40 request-classification checks, `docs-contract`, and website check (`196` HTML pages, `14,462` links/anchors) passed; one unimplemented runtime proposal (instance/port-isolated console auth cookies) recorded in `maintenance` status; the brief committed under `evidence/2026-10-30-docs-batch-5/review-brief.md` |
| 2026-10-22 | maintenance, e2e scenario video recorder | Antigravity, Gemini 4 Argon (High) pair | Claude Code, Claude Fable 5.1 pair | #236/#241 | #241 (PR236.1) merged without a round: ten concrete fixes (`ActionStep` and `seed_files` path/symlink validation, `ffmpeg` stderr log file and pipe/process reaping, extracted `start_controller_server` with HTTP 400/504 and atomic `controller.json`, `ide-smoke --scenario` CLI flag guards) and 50 new unit tests with a 17-point mutation check; three unimplemented proposals recorded in `maintenance` status |
| 2026-10-22 | maintenance, release 0.3.0, C10 | Claude Fable 5.1 pair | Antigravity, Gemini 4 Argon (High) pair | #244/#246 | one round, on three of the reviewer's own proposals taken as defects; the first Antigravity review in the workstream, its form proven and recorded above; the briefs committed under the workstream's evidence |
| 2026-10-22 | maintenance, release 0.3.0 | Claude Fable 5.1 pair | Codex, gpt-6-astra pair | #240/#242 | the first loop under topic 9.11; one round, on a name special-case where the declaration carried the fact; the briefs committed under the workstream's evidence; the resume form corrected |
| 2026-10-30 | maintenance, user-docs 0.3.0 CLI alignment Batch 2 (`configuration`) | Antigravity, Gemini 4 Argon (High) pair | Codex, gpt-6-astra (high) pair | #321/#322 | accepted at `a082a710` without a revision round, merged at `b7849132`; 10-file audit with 46 `--help` invocations and 68 isolated scratch CLI probes; 11 source-verified fixes across all 10 files (required-IDE `--force` departure links, shared `docker-args`/`env` file and `--from-host` blocking, console auto-applied restrictive `authorize` table and 4-token `env set`, conditional read-only `settings.toml` mount and empty `DEVCAPSULE_CONFIG_HOME`, `project info` runtime allowlist vs. `config show` declared inputs, generic `/opt/xtras/bin` example, immediate directory check on `bind`/`adopt`/`init --bind` and `unbind` semantics, `default` vs. `none` on declared values vs. `memory`/`cpus`, `images list` columns vs. `devcapsule.source.revision` label and `--allow-local-source` console limit, re-acceptance origin replacement and bare `config approve` exit `1`, and provider-recommendation / omitted-offer / numeric `+` metadata rules); two CLI hint proposals (`_launcher.py:160-163` missing `--tag` and `project.py:1138` retired `config resolve` hint) recorded in `maintenance` status; 192 contract pages, 23 website tests, 196 HTML pages, 14,425 links/anchors, and 92 `release_docs` tests passed |

The reviews' briefs of these loops lived in the implementors' session
scratchpads and are gone; their structure is the template above. From
2026-10-22 briefs are committed under the workstream's `evidence/`.

## What the loops taught

- The brief is the reviewer's only context. What it leaves out, the
  reviewer does not know. Files in reading order and concrete questions get
  concrete findings.
- A reviewer that runs its own gate and reports counts and limits is
  trustworthy; one that only summarizes is not.
- "Proposals not implemented" is the most valuable section. The strongest
  findings were about lifecycle and failure: signals, reaping, crashes
  mid-rotation. Twice a proposal was a defect in the design.
- The implementor must read the diff. Twice the summary was right and the
  diff needed a merge decision the summary did not state.
- Accepting without a round and pushing back are both decisions with
  reasons; both go into the record.
- A rebase of a stacked branch's base rewrites history the branches above
  it carry; merge commits keep a stack consistent.
- A document has readers the way a module has callers. When the slice is a
  document, the brief names each part's reader; a reviewer that writes its
  notes into a part addressed to the user has changed that part's reader,
  and the round is spent moving the notes to where the decider reads them.
- A round took twenty to forty minutes of wall time, most of it the
  reviewer's own gate. Three rounds were enough every time.
- The same partner can be consulted on the design before the code and
  review the code after it. The consultation of 2026-12-02 cost one
  read-only run and changed three decisions of the grammar; the review
  then spent its findings on behaviour, not on names.
- A contract test between two packages that compares constants passes
  while the two readers disagree. Feed both readers the same inputs.
- When the slice is a picture, say in the brief what it is for and whom it
  serves. The brief of 2026-12-02 for a syntax diagram asked only whether
  each path was true. The reviewer made every path true and the drawing
  hard to read, and a round was spent on restoring its shape. A property
  of the laid-out graph that a test can count, such as one edge into every
  node, holds the shape the next time.
