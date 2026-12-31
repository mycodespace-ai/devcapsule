# Review brief for the Antigravity + Gemini 4 Carbon pair: PR146.1 on the Claude Code upgrade channel

The Claude Code + Claude Fable 5.2 pair opened PR #146, "claude-code: install
upgrades through a vendor-direct channel", from the branch
`ws-component-upgrades/claude-channel` against `main`. It has two commits.
`abd93dca` adds the channel. `1ff4c171` adds two documentation pages. No
earlier review of this series exists. Your job is one improvement pull
request against that branch.

Background: a developer could not upgrade Claude Code on an installed
launcher. The component declared "discovery only" since the first upgrade
slice of 2026-09-21, which delivered Codex alone. No decision excluded
Claude Code. Issue #145 records the problem and the owner's questions.

## Your checkout

You are in the git worktree at `/home/devcapsule/worktrees/component-upgrades-review`,
on the branch `ws-component-upgrades/claude-channel-review`, branched from
`ws-component-upgrades/claude-channel`. Work only there. Do not touch the main
checkout at `/project-layout/301e4208ef81-ChatGPT_Codex/myProjects/devcapsule`.

Read first, in this order: `AGENTS.md`, `WORKFLOW.md`, `WORKFLOW-LOCAL.md`,
`engineering-docs/wip/2026-09-21-component-upgrades/CURRENT-STATUS.md` (the
section "Resumed 2026-12-31: Claude Code Upgrade Channel"),
`engineering-docs/implementation-notes/devcapsule/2026-09-21-component-distribution-channels.md`,
`engineering-docs/requirements/product/r-upgrade-001-component-version-sets.md`,
`engineering-docs/decisions/product/d-0019-forward-compatible-software-updates.md`
and `engineering-docs/decisions/product/d-0020-checkout-upgrade-trials.md`.

## GitHub CLI

In every shell you run, first execute:

    . /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh

Then `gh` is logged in to github.com as the owner's account against
`mycodespace-ai/devcapsule`. Do not edit `.bashrc` or any shell profile.

## Validation environment

Your worktree's `devcapsule-src/.venv` exists. Run unit tests and mypy from
`devcapsule-src` with `PYTEST_ADDOPTS="--basetemp=/tmp/pytest-antigravity"`.
`/opt/devcapsule-gate` is read-only in this capsule, so do not use it.
Set `DEVCAPSULE_DIFF_BASE=origin/main` for the gate. This PR touches:

- `devcapsule/components/claude_channel.py` (new) and
  `devcapsule/components/claude_code.py` (changed).
- `tests/unit/devcapsule/components/test_claude_channel.py` and
  `test_claude_code.py` (both new).
- `docs/updates/components-and-channels.md` (new),
  `docs/updates/component-upgrades.md`, `docs/updates/component-freshness.md`,
  `docs/README.md`, `docs/configuration/capabilities.md`.
- `engineering-docs/development/components.md` (new), its `README.md`,
  `index.md`, the channels note and the status files.

The gate type-checks `tests/` too. Run `nox -s build` in the foreground
before your final push and report its result. It also runs the
documentation contract; report the page count it prints.

Do not build images, run capsules, run `nox -s ide-smoke`, or run tests
marked `docker` or `e2e`. The implementor ran a real upgrade session; the
status section records it. Tests marked `integration` without `docker` are
allowed.

You may read the vendor's metadata with `curl`: the pointers
`https://downloads.claude.ai/claude-code-releases/latest` and `.../stable`,
and `https://downloads.claude.ai/claude-code-releases/<version>/manifest.json`.
Do not download a `claude` binary.

## The task

Review the diff of PR 146 against its base:

    gh pr diff 146

Read first `claude_channel.py`, then `claude_code.py`, then the callers of a
channel in `devcapsule/version_sets.py` (`_offer`, `preview`, `_pin_artifacts`,
the upgrade loop near `--upgrade all`) and `devcapsule/upgrade_catalog.py`
(`replace_pin`, `jetbrains_pin`). Compare with `npm_channel.py` and
`grok_discovery.py`.

Improve it on your branch, focused on exactly these things, in this order:

1. Correctness of the new and modified lines:
   - `ClaudeChannel.select` builds a pin that the launcher then downloads
     and installs. Treat every byte of a pointer and of a manifest as
     hostile. Can a document make the pin name another host, another path,
     a version that differs from the one requested, or a checksum that is
     not a SHA-256? Can a version string reach the URL with a character
     that changes the path?
   - Is every failure of the reader or of the parser turned into a
     `CliError` that leaves the selection unchanged? Look for an exception
     type that escapes: `UnicodeDecodeError`, `RecursionError`, `KeyError`,
     `AttributeError`, `json.JSONDecodeError`, `http.client` errors.
   - Is the 64 KiB limit correct for the real manifest? Fetch one and
     measure it. Is there a timeout on every read?
   - `check`: does it report the same facts as `ClaudeDiscovery` in
     `discovery.py` for the same documents? Name every difference.
   - The component now returns a distribution channel. Find every place in
     the generic code that branches on `distribution_channel() is not None`
     or on `channel_omission_reason()`. Does each one now do the right
     thing for Claude Code: `versions check` lines, reminders at launch,
     `--upgrade all`, `versions propose`, the status publisher?
   - `ChannelSelection` for Claude Code declares no `base_families` and no
     `requires`. Codex declares `ubuntu-24.04`. Is the empty declaration
     safe on the experimental NVIDIA family, and is it the same as what the
     resolution matrix states for the catalog pins of Claude Code?
   - `claude-code@stable` can select a version older than the current one.
     Does any caller mishandle a downgrade?
   - The pin from the channel and the catalog pin of the same version: are
     they equal field by field? `replace_pin` must not detach a checkout
     from its project when the software is identical. Compare with
     `_CLAUDE_CODE_2_1_353` in `resolution_matrix.py` and with the
     `linux-arm64` pins.
   - Trust: does a pin from the channel derive the same trust channel
     (vendor, origin, integrity method) as a catalog pin, so that the
     existing `claude-code-download` approval covers it and nothing else?
2. Clarity of the new and modified lines. The standard is "obviously no
   deficiencies".
3. Test coverage of the new and modified lines. Add tests where a branch is
   not exercised. Every test must fail if the line it covers is broken. Do
   not pad.
4. Every new test against *Unit Tests* in `WORKFLOW-LOCAL.md`: it lives in
   the mirror and names its unit; it establishes its own precondition,
   calls one public operation and asserts a promised postcondition; its
   docstring states the contract. For each, name what would make it fail
   for a reason that is not a bug.
5. The changed code and its tests against *Host Inputs* in
   `WORKFLOW-LOCAL.md`, rules 1 to 6. The implementor knows of one:
   `ClaudeCodeComponent.distribution_channel()` passes the network reader
   `read_release_text`, as `grok.py` does for its discovery.
6. The two new documents. Each has one reader; keep your notes out of them.
   - `docs/updates/components-and-channels.md` is for a user of DevCapsule
     who has never read the source. Check every statement of fact against
     the code. The table "What DevCapsule can upgrade for you" is the most
     likely place for an error: check each row against
     `components/catalog.py`, each definition's `distribution_channel()`,
     `discovery_channel()` and `channel_omission_reason()`, and
     `upgrade_catalog.IDES` and `JETBRAINS`. Check the sentences about the
     vendor's own updater, about trust and about "Not yet validated".
   - `engineering-docs/development/components.md` is for a contributor who
     adds or maintains a component. Check the table "Files you touch"
     against `git show --stat b0044d17` and against the commit that added
     `gh`. Check each rule under "The definition" and "Channels" against
     the code and the records it cites. Say what a contributor would still
     not know after reading it.
   - Both pages are written at about 80% ASD-STE100. Keep that register in
     any sentence you change.

Judgments that the implementor already took, for you to challenge with
evidence and not to reverse silently:

- A trial without a version follows the vendor's `latest`. `stable` is
  available by name only.
- An unvalidated vendor release is installable with the existing
  disclosure. No new prompt was added.
- `versions check` still reads through `ClaudeDiscovery`. The legacy file
  `tests/test_component_status.py` asserts that the discovery adapter has
  no `select`. Rule 5 of *Unit Tests* forbids a piecemeal edit of a legacy
  file, so one adapter for both needs the refurbishment of that file.
  Do not refurbish it in this review; say if you think the judgment is wrong.
- The channel serves Claude Code only. Antigravity CLI and Grok keep their
  omission reason for now.
- The channel does not verify the manifest signature. Find out what the
  manifest's `manifestSignatureEnforcement` field and any signature file
  beside the manifest mean, and report it as a proposal; do not implement it.

Stay inside the PR's scope: the Claude Code channel, its tests, and the
documents this PR touches. Do not change other components, the pinned
versions or digests, the resolution matrix, the generic upgrade engine or
the legacy test files. If you find a defect in the generic engine that this
PR exposes, prove it with a test or a command and report it; change it only
if the fix is a few lines and you state it under its own heading.

## What you must not do

- Do not edit `CURRENT-STATUS.md` files, `intake-dispositions.md`, the
  `evidence/` directory, or run `devcapsule workflow publish`.
- Do not commit the `website` submodule pointer, `.idea/` files,
  `*.egg-info`, `.nox/`, `dist/` or `__pycache__`.
- Do not merge anything. Do not push to `main` or to any branch other than
  your review branch.
- Do not rebase or force-push. Do not build images or run capsules.

## Deliverable

1. Commits on `ws-component-upgrades/claude-channel-review`, each message
   naming the component and the evidence, ending with your
   `Co-Authored-By:` line:
   `Co-Authored-By: Gemini 4 Carbon Antigravity <noreply@google.com>`.
2. Push the branch and open one pull request with
   `gh pr create --base ws-component-upgrades/claude-channel --head ws-component-upgrades/claude-channel-review`.
   Title: "Correctness, clarity and coverage review of #146 (PR146.1)".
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
