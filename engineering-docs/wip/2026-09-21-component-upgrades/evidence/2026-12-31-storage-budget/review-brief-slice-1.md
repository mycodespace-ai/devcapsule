# Review brief for the Codex + GPT-6.3 Astra pair: PR149.1 on the image usage record

The Claude Code + Claude Fable 5.2 pair opened PR #149, "images: record when
this home last used each capsule image (storage budget, slice 1)", from the
branch `ws-component-upgrades/image-usage-record` against `main`. The
branch holds three commits. Two add and rule a design note (they are also
PR #148). The third, `7122674b`, is the slice. No earlier review of this
series exists. Your job is one improvement pull request against that branch.

Background: DevCapsule never removes a capsule image. The owner ruled a
storage budget with removal of the least recently used images. Docker does
not store when an image was last used. This slice makes the launcher record
it. This slice removes nothing. Later slices will delete images by what
this record says, so an error here becomes a deleted image later.

## Your checkout

You are in the git worktree at `/home/devcapsule/worktrees/component-upgrades-review`,
on the branch `ws-component-upgrades/image-usage-record-review`, branched
from `ws-component-upgrades/image-usage-record`. Work only there. Do not
touch the main checkout at
`/project-layout/301e4208ef81-ChatGPT_Codex/myProjects/devcapsule`.

Read first, in this order: `AGENTS.md`, `WORKFLOW.md`, `WORKFLOW-LOCAL.md`,
`engineering-docs/design-notes/devcapsule/2026-12-31-local-storage-budget-and-image-reaping.md`
(the work order; read "Which images are protected", "The usage record" and
"The owner's rulings"),
`engineering-docs/wip/2026-09-21-component-upgrades/CURRENT-STATUS.md` (the
section "Resumed 2026-12-31: Storage Budget" records the judgments), and
the docstring of `devcapsule-src/devcapsule/images/usage.py`, which is the
contract.

## GitHub CLI

In every shell you run, first execute:

    . /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh

Then `gh` is logged in to github.com as the owner's account against
`mycodespace-ai/devcapsule`. Do not edit `.bashrc` or any shell profile.

## Validation environment

Your worktree's `devcapsule-src/.venv` exists. Run unit tests and mypy from
`devcapsule-src` with `PYTEST_ADDOPTS="--basetemp=/tmp/pytest-codex"`.
`/opt/devcapsule-gate` does not exist in this capsule, so do not use it.
Set `DEVCAPSULE_DIFF_BASE=origin/main` for the gate. The slice touches:

- `devcapsule/images/usage.py` (new) and
  `tests/unit/devcapsule/images/test_usage.py` (new);
- `devcapsule/images/usage_host.py` (new, no unit test);
- `devcapsule/environment_realization.py` (one call and one helper);
- `devcapsule/commands/images.py` (the `LAST-USED` column);
- `docs/troubleshooting/cleanup-and-uninstall.md`, the design note and two
  status files.

The gate type-checks `tests/` too. Run `nox -s build` in the foreground
before your final push and report its result. It takes two to eight
minutes here.

You may run `docker image ls` and `docker image inspect`. Do not build
images, do not run capsules, and do not remove any image or container:
other sessions on this host use them. Do not write to the real home; to
try the commands, set `DEVCAPSULE_CONFIG_HOME` to a directory under `/tmp`.
The implementor ran the real build check and removes its own probes.

## The task

Review the diff of the slice:

    git diff ec8b59ce..7122674b

Read `devcapsule/images/usage.py` first, then `usage_host.py`, then the
call in `realize_environment`.

Improve it on your branch, focused on these things, in this order:

1. Correctness of the new and modified lines. Questions to answer:
   - Two launches run at the same time against one record. Can one lose
     the other's entry? Can a reader see a half-written file? Is the lock
     file itself safe when the directory does not exist or is read-only?
   - Adoption must happen once. Find each path by which a home adopts a
     second time, or marks itself adopted without having listed the images.
     Look at the unreadable-file path, at a failed listing, and at a crash
     between the listing and the write.
   - The design protects an image that the home did not record (rule P6).
     Does any path record an image that this home did not build or launch,
     other than the one adoption?
   - `used` keys the record by image ID. What happens when a name moves to
     a new ID, when an image has no tag, when the ID has no `sha256:`
     prefix, when two IDs share their first 12 characters in
     `last_use_dates`?
   - `parse_usage` refuses unknown keys and another format version. Is each
     refusal right for a file that a newer launcher wrote? Is setting the
     file aside the right effect, and can the rename lose data or fail in a
     way that stops a launch?
   - Times: a clock that moves back, a creation time in the future, an
     image whose creation time Docker reports as a string or as year 1.
   - `note_image_use` must never stop a launch. Name each exception type
     that can leave it: from Docker, from the file system, from TOML
     rendering, from a path that cannot be resolved.
   - The condition `require_image is None and fetch` in
     `realize_environment` decides what is a use. Find each caller of
     `realize_environment` and say whether it records, and whether it
     should: `project run`, `--print-command`, `images build`, the
     preparation of a trial in `version_sets.py`, and
     `recursive_successor.py`.
   - `images list` must still print when the record is unreadable.
2. Clarity of the new and modified lines. The standard is "obviously no
   deficiencies".
3. Test coverage of the new and modified lines. Add tests where a branch
   is not exercised. Every test must fail if the line it covers is broken.
   Do not pad.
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
   changed test. Two places need your judgment in particular:
   `note_image_use` reads the home, the clock and Docker and is called from
   `realize_environment`, which is not a command's `run`; and the condition
   in `realize_environment` exists because legacy tests replace that
   function with a stand-in. Say whether a better place for the call exists
   that does not edit a legacy test file in part.

Stay inside the slice: the usage record for images, its recording and its
column. Do not add removal of images, a budget, a setting, protection
rules, or records for downloads and unpacked trees. Do not change the
owner's rulings in the design note; if you believe one is unsafe, say why
in the PR body. Do not edit legacy test files (rule 5 of *Unit Tests*
forbids a partial edit).

## What you must not do

- Do not edit `CURRENT-STATUS.md` files, `intake-dispositions.md`, the
  `evidence/` directory, or run `devcapsule workflow publish`.
- Do not commit the `website` submodule pointer, `.idea/` files,
  `*.egg-info`, `.nox/`, `dist/` or `__pycache__`.
- Do not merge anything. Do not push to `main` or to any branch other than
  your review branch.
- Do not rebase or force-push. Do not build images or run capsules.

## Deliverable

1. Commits on `ws-component-upgrades/image-usage-record-review`, each
   message naming the component and the evidence, ending with your
   `Co-Authored-By:` line:
   `Co-Authored-By: GPT-6.3 Astra Codex <noreply@openai.com>`.
2. Push the branch and open one pull request with
   `gh pr create --base ws-component-upgrades/image-usage-record --head ws-component-upgrades/image-usage-record-review`.
   Title: "Correctness, clarity and coverage review of #149 (PR149.1)".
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
