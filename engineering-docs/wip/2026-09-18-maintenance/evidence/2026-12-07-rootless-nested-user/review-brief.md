# Review brief for the Antigravity + Gemini 4 Carbon pair: PR89.1 on the capsule's user under rootless Docker

The Claude Code + Claude Fable 5.2 pair opened PR #89, "Run a rootless
capsule's session as the host user, and stop a terminal launch answering to
PyCharm's lock", from the branch `ws-maintenance/rootless-nested-user` into
`release-0.3.1`. No review of it exists yet. Your job is one improvement
pull request against that branch.

## Your checkout

You are in the git worktree at `/home/devcapsule/worktrees/maintenance-review`,
on the branch `ws-maintenance/rootless-nested-user-review`, branched from
`ws-maintenance/rootless-nested-user`. Work only there. Do not touch the main
checkout at `/workspace/301e4208ef81-ChatGPT_Codex`.

Read first, in this order: `AGENTS.md`, `WORKFLOW.md` topic 9.11,
`WORKFLOW-LOCAL.md` sections *Unit Tests*, *Host Inputs* and *Pair Review Loop
In This Checkout*, then the two bug records, which hold the design, the
experiments, what is unverified and the known limits:

- `engineering-docs/bugs/devcapsule/2026-12-07-rootless-docker-capsule-root-breaks-claude-code-default.md`
- `engineering-docs/bugs/devcapsule/2026-12-07-terminal-surface-uses-pycharm-state-and-lock.md`

Then the module docstring and the two new functions of
`devcapsule-src/devcapsule/container_runtime/identity.py`, which are the
contract of the change.

Do not read `WORKFLOW-humane.md`, `WORKFLOW-LOCAL-humane.md`, `PREAMBLE.md`
or `INFORMATION-MODEL.md`.

## GitHub CLI

In every shell you run, first execute:

    . /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh

Then `gh` is logged in to github.com as the owner's account against
`mycodespace-ai/devcapsule`. Do not edit `.bashrc` or any shell profile.

## Validation environment

Your worktree's `devcapsule-src/.venv` exists. Run every command from
`devcapsule-src` with
`PYTEST_ADDOPTS="--basetemp=/var/tmp/pytest-antigravity"` and
`DEVCAPSULE_DIFF_BASE=origin/release-0.3.1`.

This PR touches:

- `devcapsule/container_runtime/identity.py`: two new functions,
  `runs_as_nested_user`, the launcher's decision, and
  `nested_user_namespace_files`, what the entrypoint writes.
- `devcapsule/container_runtime/entrypoint.py`: `run` enters the namespace
  before it does anything else.
- `devcapsule/launch/pycharm/_launcher.py`: the option and configuration
  field `nested_user`, `_nested_user_args`, the session's identity, the
  account files; and, for the second bug, `plan_driven_surface`,
  `_surface_state_mount_args` and the storage summary.
- `devcapsule/commands/project.py`: `_run` decides `nested_user` and the
  identity of the runtime plan.
- Tests: `tests/unit/devcapsule/container_runtime/test_identity.py` and
  `tests/unit/devcapsule/launch/pycharm/test_launcher.py`.
- `docs/platforms/linux.md` and `docs/containment/the-boundary.md`.
- Records: two bug records, the 0.3.1 bug table, overview and changelog, and
  the maintenance status file. Do not edit the records.

The validation commands, verbatim:

    .venv/bin/python -m pytest -q --no-cov tests/unit/devcapsule/container_runtime tests/unit/devcapsule/launch/pycharm/test_launcher.py
    .venv/bin/python -m pytest -q --no-cov -m integration tests/integration/test_runtime_entrypoint_cli.py
    .venv/bin/python -m mypy devcapsule tests
    .venv/bin/python scripts/validate_unittests_follow_conventions.py
    .venv/bin/python -m nox -s build

Run `nox -s build` synchronously, in the foreground, before your final push,
and report its result with counts. The gate type-checks `tests/` too.

Do not run `devcapsule project run`. Do not start a capsule. Do not build an
image.

You may start throwaway containers with `docker run --rm` from the image
`devcapsule-local-xfce4-terminal:1d50df696ed201698368`, which is on this
daemon, to observe the kernel's behavior. The daemon is rootless. A bind
mount from your worktree does not work: the daemon is on the host and does
not see this capsule's paths. Give a container its input on standard input.
Remove every container you start. You are user 0 in this capsule, and
`unshare` of a user namespace is refused here, so the namespace itself can
only be observed in such a container.

## The task

Review the diff of PR 89 against its base:

    gh pr diff 89

Read `devcapsule/container_runtime/identity.py` first, then `run` in
`devcapsule/container_runtime/entrypoint.py`, then `_nested_user_args`,
`build_docker_args`, `write_user_files` and `build_run_config` in
`devcapsule/launch/pycharm/_launcher.py`, then the changed lines of `_run`
in `devcapsule/commands/project.py`.

Improve it on your branch, focused on exactly these things, in this order:

1. Correctness of the new and modified lines.
   - The namespace. Under rootless Docker the container's user 0 is the host
     user. The entrypoint calls `unshare(CLONE_NEWUSER)` and writes
     `setgroups`, `uid_map` and `gid_map`. Is the order right? Is every
     write the kernel may refuse reported as the supervisor error, and never
     as a traceback? Can the process have a second thread at that point?
     What do the supplementary groups of the container become, and does the
     host Docker socket stay reachable through `--group-add`? What does a
     process see for a file owned by another container user?
   - The request. `DEVCAPSULE_NESTED_USER` comes from the launcher. Consider
     an empty value, `0:0`, a value with spaces or signs, IDs beyond the
     kernel's range, a host user whose UID is 0, and a host user whose GID
     is 0 while the UID is not. Is a partial move possible, where the user
     map is written and the group map is not?
   - The identity. After the move the plan's identity is the host user and
     the process is that user. Does anything in `container_runtime` still
     take the root path: `CapsuleUser.command`, `owner_changes`,
     `display._own`, `logs.own`, `diagnose`? Does anything need root after
     the move that had it before?
   - The launcher. A nested-user launch keeps `--user 0:0`, adds two
     capabilities and the variable, and plans the session for the host
     user. Is the decision made once, in `_run`, and carried as a value?
     Do `--cap-drop ALL` and `--cap-add` combine as intended in every Docker
     mode the launcher builds: `host`, `none` and `dind`? Does a rootless
     launch with development sudo keep exactly its earlier arguments and
     account files? Does the recursive successor launch, which does not set
     `nested_user`, keep exactly its earlier behavior? Does a rootful launch
     change in any argument?
   - The move of `selected_sudo` in `_run`: is its value the same as before
     on every path, `--no-recursive-e2e` included?
   - The account files of a nested-user launch: the host user's line, the
     root line, the group file when the host Docker group is 0.
   - The second bug. `plan_driven_surface` is now true for a surface without
     state mounts when the plan's component is not `pycharm`. Does PyCharm,
     with or without a plan, keep its named directories and its lock check?
     Does a surface with slots keep its mounts? Is there another place that
     reads `interactive_state_mounts` as "is this PyCharm", such as
     `_session_ide_logs`, the home mount points or the storage summary, and
     is each right for the terminal?
2. Clarity of the new and modified lines. The standard is "obviously no
   deficiencies". This includes the supervisor error a user reads and the
   two changed pages under `docs/`: is every sentence true?
3. Test coverage of the new and modified lines. Add tests where a branch is
   not exercised. Every test must fail if the line it covers is broken. Do
   not pad. The entry layer's new lines have no automated test: an
   integration test of `run` would need a container on a rootless daemon.
   Say whether you see a test that is a function of inputs it builds; do
   not add one whose result depends on the daemon it happens to meet.
4. Every new or changed test against *Unit Tests* in `WORKFLOW-LOCAL.md`:
   it lives in the mirror and names its unit; it establishes its own
   precondition, calls one public operation and asserts a promised
   postcondition; its docstring states the contract. For each, name what
   would make it fail for a reason that is not a bug. The two new launcher
   tests read the user that runs them, as their neighbors do; say what that
   costs. A finding here is a finding; "confined to tests" does not dismiss
   it.
5. The changed code and its tests against *Host Inputs* in
   `WORKFLOW-LOCAL.md`, rules 1 to 6: name every read of the host outside an
   entry layer, every parameter default that reads it, every parameter that
   only a test passes, every constructor that does more than store, every
   decision taken inside an entry layer, and every patch in a new or changed
   test.
6. Security. The capsule gains `SETFCAP` and `SYS_ADMIN` on a rootless
   daemon, where it had no capability. State what a process of the session
   can do after this change that it could not do before, and what a process
   that enters by `docker exec` can do. The implementor's claim is that
   both capabilities reach no further than the rootless daemon's own user
   namespace and that no session process holds either. Test the claim.

Stay inside the PR's scope: the identity of a capsule's session on a
rootless daemon, and the state of a surface that declares no slots. Do not
change the behavior of a rootful launch. Do not change the recursive
successor. Do not add a seccomp profile, a configuration setting or a
command-line flag. Do not change what Claude Code is seeded with. If you
believe a decision is wrong, say why in the PR body and keep your change
minimal.

## What you must not do

- Do not edit `CURRENT-STATUS.md` files, `intake-dispositions.md`, the bug
  records, the files under `engineering-docs/releases/`, the `evidence/`
  directory, or run `devcapsule workflow publish`.
- Do not commit the `website` submodule pointer, `.devcapsule/` files,
  `.idea/` files, `*.egg-info`, `.nox/`, `dist/` or `__pycache__`.
- Do not merge anything. Do not push to `main`, to `release-0.3.1` or to any
  branch other than your review branch.
- Do not rebase or force-push. Do not build images or run capsules.

## Deliverable

1. Commits on `ws-maintenance/rootless-nested-user-review`, each message
   naming the component and the evidence, ending with your `Co-Authored-By:`
   line: `Co-authored-by: Gemini 4 Carbon Antigravity <noreply@google.com>`.
   Keep the human's Git author identity; check `git var GIT_AUTHOR_IDENT`
   first.
2. Push the branch and open one pull request with
   `gh pr create --base ws-maintenance/rootless-nested-user --head ws-maintenance/rootless-nested-user-review`.
   Title: "Correctness, clarity and coverage review of #89 (PR89.1)".
   The body lists each finding as: what was wrong or unclear, where, what
   you changed, how the test proves it. Separate "changed" from "considered
   and left alone, because". List the proposals you did not implement.
   State the gate result with counts and what was skipped. If you find
   nothing to change, say so in your final report and open no empty pull
   request.
3. Print the PR URL as the last line of your output, or "NO PR" if you
   opened none.

Write the PR body and your report at about 80% ASD-STE100: one fact per
sentence, about twenty words, active voice. Every claim about behavior must
be backed by a test or a command you ran.

If you cannot proceed, because of a blocker like network or credentials,
stop and say exactly what blocked you. Do not work around a blocker.
