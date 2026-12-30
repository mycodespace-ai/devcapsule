# Review brief for the Antigravity + Gemini 4 Carbon pair: PR143.1 on the Grok components

The Claude Code + Claude Fable 5.2 pair opened PR #143, "Add Grok Build agent
(grok) and desktop IDE (grok-build) components", from the branch
`ws-component-catalog/grok` against `main`. The first commit, `b0044d17`, is a
patch that Grok wrote on a machine without our Docker host. The second commit,
`6572f56f`, is the implementor's correction after it checked the patch here.
No earlier review of this series exists. Your job is one improvement pull
request against that branch.

## Your checkout

You are in the git worktree at `/home/devcapsule/worktrees/component-catalog-review`,
on the branch `ws-component-catalog/grok-review`, branched from
`ws-component-catalog/grok`. Work only there. Do not touch the main checkout at
`/project-layout/301e4208ef81-ChatGPT_Codex/myProjects/devcapsule`.

Read first, in this order: `AGENTS.md`, `WORKFLOW.md`, `WORKFLOW-LOCAL.md`,
`engineering-docs/implementation-notes/devcapsule/2026-12-30-grok-components.md`,
`engineering-docs/wip/2026-08-30-component-catalog/CURRENT-STATUS.md` (the
section "December 30. Grok components from a supplied patch"), and the
docstring of `devcapsule-src/devcapsule/components/directory_artifacts.py`.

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

- `devcapsule/components/`: new `grok.py`, `grok_pin.py`, `grok_discovery.py`,
  `grok_build.py`, `grok_build_pin.py`, `grok_build_discovery.py`; changed
  `directory_artifacts.py` (new `extract_deb_directory`), `catalog.py`,
  `discovery.py`, `vscode.py`.
- `devcapsule/`: `materialization.py` (new `unpack_surface_archive`, the
  `deb_subdir` profile field), `resolution_matrix.py` (`embedded-43`),
  `profiles.py`, `commands/project.py`, `configuration/operations.py`,
  `configuration/storage.py`.
- `tests/`: new `deb_fixture.py`, `integration/test_grok_components.py`,
  `integration/test_vscode_selection.py`,
  `unit/devcapsule/components/test_grok*.py`,
  `unit/devcapsule/container_runtime/components/test_vscode.py`,
  `unit/tests/e2e/test_ide_session.py`; changed mirrors under
  `unit/devcapsule/` for `components`, `configuration`, `container_runtime`,
  `launch/pycharm` and `test_materialization.py`; `e2e/ide_session.py`;
  golden locks.
- `docs/`, `component-status/policy-v1.json`, `index.md`, the note above.

The gate type-checks `tests/` too. Run `nox -s build` in the foreground before
your final push and report its result.

Do not build images, run capsules, run `nox -s ide-smoke`, or run tests marked
`docker` or `e2e`. The implementor ran them; the note above records the
results. The implementor repeats them on the merged branch. Tests marked
`integration` without `docker` are allowed. Do not download the vendor
artifacts.

## The task

Review the diff of PR 143 against its base:

    gh pr diff 143

Read first `extract_deb_directory` and its helpers, then
`unpack_surface_archive` and its caller in `materialization.py`, then the two
component modules next to their siblings `vscode.py`, `codium.py`,
`claude_code.py` and `antigravity_cli.py`.

Improve it on your branch, focused on exactly these things, in this order:

1. Correctness of the new and modified lines:
   - `extract_deb_directory` reads a vendor package whose SHA-256 is pinned,
     but treat its content as hostile. Can an `ar` header, a member size, a
     compressed stream or a tar entry make it read without bound, write
     outside `destination`, follow a link, or leave a partial tree behind?
     Are the size and entry limits applied to every data compression? What
     happens with a device node, a FIFO, a GNU long name, a PAX header, a
     directory entry that repeats, or a file that is also a directory prefix?
   - Is a link to a later archive file resolved against the final tree and
     never against the host?
   - Does a failure remove what was written, so that `unpacked_tree` cannot
     mark a partial tree as complete?
   - `unpack_surface_archive`: does every caller get an installation tree
     that holds no cache marker? Does a cached tree from an earlier layout
     stay usable or get rebuilt?
   - Lock validation in `grok.py` and `grok_build.py`: is every field that
     reaches a download or a consent checked, per platform? Compare each
     refusal with the sibling components.
   - `grok_discovery.py` and `grok_build_discovery.py`: bounded reads,
     timeouts, HTTPS only, malformed answers, redirects to another origin.
   - Trust channels: do `grok` and `grok-build` derive the right origin, and
     can a changed lock obtain trust that the home gave to the vendor?
   - The resolution matrix: are the arm64 pins unverified, do the golden
     locks match what the matrix renders, and is `embedded-43` the only
     version step?
   - The state slots: sensitivity, permissions, overlay and deletion text of
     each slot, compared with what the product stores there.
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
   finding; "confined to tests" does not dismiss it. The implementor split
   the legacy file `tests/test_vscode_component.py` across the mirrors;
   check that no behaviour that the legacy file proved was lost. Compare
   with `git show origin/main:devcapsule-src/tests/test_vscode_component.py`.
5. The changed code and its tests against *Host Inputs* in
   `WORKFLOW-LOCAL.md`, rules 1 to 6: name every read of the host outside
   an entry layer, every parameter default that reads it, every parameter
   that only a test passes, every constructor that does more than store,
   every decision taken inside an entry layer, and every patch in a new or
   changed test. The implementor knows of two: `GrokDiscovery(reader=read_text)`
   and `GrokBuildDiscovery` default to network readers, as sibling
   discoveries do.

Judgments that the implementor already took, for you to challenge with
evidence and not to reverse silently:

- The surface trust properties are tested through `review_authorizations`
  in `configuration/test_authorization.py`. A new
  `configuration/test_trust.py` would force the refurbishment of the legacy
  `tests/test_trust.py`.
- The `usable_lock` branch for a provider absent from the catalog has no
  unit test, because only a patch reaches it.
- `--password-store=basic` is not added; the owner decides.
- The README lists and the root status constraint "three agent components"
  are not changed; the owner decides.

Stay inside the PR's scope: the two Grok components, the `.deb` extraction,
and the tests and documents this PR touches. Do not change other components,
the base image recipes, the pinned versions or digests, or the legacy test
files. Do not widen the component interface; if you believe it is wrong, say
why in the PR body and keep your change minimal.

## What you must not do

- Do not edit `CURRENT-STATUS.md` files, `intake-dispositions.md`, the
  `evidence/` directory, or run `devcapsule workflow publish`.
- Do not commit the `website` submodule pointer, `.idea/` files,
  `*.egg-info`, `.nox/`, `dist/` or `__pycache__`.
- Do not merge anything. Do not push to `main` or to any branch other than
  your review branch.
- Do not rebase or force-push. Do not build images or run capsules.

## Deliverable

1. Commits on `ws-component-catalog/grok-review`, each message naming the
   component and the evidence, ending with your `Co-Authored-By:` line:
   `Co-Authored-By: Gemini 4 Carbon Antigravity <noreply@google.com>`.
2. Push the branch and open one pull request with
   `gh pr create --base ws-component-catalog/grok --head ws-component-catalog/grok-review`.
   Title: "Correctness, clarity and coverage review of #143 (PR143.1)".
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
