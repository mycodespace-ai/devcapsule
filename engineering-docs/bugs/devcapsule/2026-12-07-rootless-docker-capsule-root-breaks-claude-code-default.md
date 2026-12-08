---
status: fixed
severity: untriaged
target: 0.3.1
owner: maintenance
opened: 2026-12-07
requirements: [R-PRODUCT-001]
---

# Under rootless Docker the capsule runs as root, and the seeded Claude Code default then stops Claude Code from starting

## Symptom

Reported by the owner on 2026-12-07, in the maintenance session, about this
repository's own dogfood capsule, whose Docker daemon is rootless:

- After every restart of the capsule, `~/.claude/settings.json` again holds
  the seeded settings, although the owner had removed them by hand.
- With those settings Claude Code refuses to run, because it does not accept
  its bypass mode when the user is root.
- The owner repairs the file by hand after each restart. The owner's words:
  "we do not handle rootless docker nicely", and running as root in the
  container when the daemon is rootless is "one major PIA".

Expected: a capsule on a rootless daemon starts Claude Code without a manual
repair, at the first launch and at every later one.

## Environment and evidence

Observed in the capsule on `release-0.3.1` at `bdbff294`:

- `id` prints `uid=0(root) gid=0(root) groups=0(root)`.
- Claude Code is `2.1.321`, and `CLAUDE_CONFIG_DIR` is
  `/home/devcapsule/.claude`.
- `~/.claude/settings.json` at the time of filing is the owner's repaired
  copy: a `theme` and an empty `permissions` object. It is owned by root and
  has mode `0600`.

Read in the source:

- `devcapsule-src/devcapsule/components/claude_code.py`, `state_seeds`: the
  seed for `settings.json` is
  `{"permissions": {"defaultMode": "bypassPermissions"}, "skipDangerousModePermissionPrompt": true}`,
  with `merge_missing_json=True`.
- `devcapsule-src/devcapsule/commands/project.py`, `_seed_component_state`
  and `_fill_missing_settings`: on every launch the host launcher adds each
  seeded key that the existing JSON object lacks. A key that is present
  keeps its value.
- `devcapsule-src/devcapsule/container_runtime/identity.py` and
  `daemon_is_rootless` in `host_daemon.py`: under rootless Docker the host
  user maps to `0:0` in the container, and the launcher runs the capsule's
  processes as that identity on purpose.
- Nothing connects the two. The seed is the same whether the capsule's user
  is root or not.

Not reproduced by the agent: Claude Code's refusal itself, and its exact
message. Starting a second Claude Code in bypass mode from the session was
not attempted. The Claude Code version the owner saw refuse was not
recorded.

## Cause

Two behaviors that are each as designed combine into a failure.

1. The launcher restores a deleted seed key at every launch. The user
   documentation says so: `docs/working-with-ai/sign-in-and-defaults.md`,
   *Changing or opting out of seeded defaults*, "deleting the key restores
   the capsule default on the next launch".
2. On a rootless daemon the capsule's user is root, and Claude Code refuses
   the seeded mode for root.

So the default the product seeds is one the product's own identity model
makes unusable there. The owner's repair, deleting the keys, is the one edit
the launcher undoes.

## Why it is a bug and not a wish

- `docs/working-with-ai/sign-in-and-defaults.md` promises that DevCapsule
  seeds settings "so tools run without interactive permission prompts inside
  the container", and `docs/working-with-ai/choose-an-agent.md` that each
  agent can "read code, edit files, and run builds and tests autonomously".
  On a rootless daemon the seeded setting does the opposite for Claude Code:
  the agent does not start.
- Rootless Docker is a supported host. The release carries deliberate
  support for the `0:0` identity, and the blocking 0.3.1 record of
  2026-11-15 was fixed for it.
- R-PRODUCT-001 is the batteries-included requirement: an agent the project
  selects should work in the capsule without hand repair.

## Workaround

By the documented merge rule an explicit value survives, so setting the keys
rather than deleting them should stop the restoration:

```json
{
  "permissions": {"defaultMode": "default"},
  "skipDangerousModePermissionPrompt": false
}
```

This was derived from the code and the documentation. It was not tried
across a restart.

## What a fix should settle

1. **The seed under a root identity.** Whether the launcher seeds a
   different Claude Code default, or none, when the capsule's user is root.
   The launcher already knows the daemon is rootless when it seeds. Still
   open for a launch with development sudo, which keeps the root session.
2. **Keeping the no-prompt posture for root.** Whether Claude Code offers a
   supported way to accept its bypass mode as root inside a container, and
   whether the capsule should use it. The container is the boundary the
   documentation relies on, so the posture is the same; what differs is the
   user ID. This needs checking against Claude Code's own documentation for
   the pinned version before it is relied on.
3. **The other agents.** Answered by the owner on 2026-12-07: Codex and the
   Antigravity CLI do not have this problem. The defect is Claude Code's
   alone.
4. **The identity itself.** Whether a capsule on a rootless daemon should
   run its processes as a user other than root, and what that costs in
   ownership of the bind-mounted checkout and state. This is the wider
   complaint, and it may deserve its own design record.
5. **The documentation.** The rootless case is absent from the user
   documentation; whatever is decided, the page on seeded defaults should
   say what a rootless host gets.

## Findings of 2026-12-07, after filing

- `/proc/self/uid_map` in the capsule reads `0 1000 1` and
  `1 100000 65536`: the container's user 0 is the host's user 1000, and
  every other container user is a subordinate ID of the host. A process run
  as user 1000 in the container is host user 100999. It does not own the
  bind-mounted checkout or the state directories, which the container sees
  as owned by root. That is why the launcher runs the capsule as `0:0`.
- The pinned Claude Code binary, `2.1.321`, contains the refusal text
  "cannot be used with root/sudo privileges for security reasons", and reads
  `process.env.IS_SANDBOX==="1"` in the object that also holds `getuid` and
  the Docker detection. The rule that joins them was not read out of the
  minified code, and no run with the variable set was made.
- `unshare --user --map-user=1000` in the capsule fails with "Operation not
  permitted"; the capsule's capability sets are empty. A second user
  namespace inside the capsule is therefore not available as it is launched
  today.

## `IS_SANDBOX` is not a documented contract, 2026-12-07

Checked at the owner's question, by a search of Anthropic's published
documentation and repositories. The search was partial: the environment
variable reference, the command-line reference and the changelog were read
in part only.

- No page read names `IS_SANDBOX`. The permission modes page says Claude
  Code "refuses to start in `bypassPermissions` mode when running as root or
  under `sudo`", that "The check is skipped automatically inside a
  recognized sandbox", and: "To run autonomously in a container, use the dev
  container configuration, which runs Claude Code as a non-root user."
  <https://code.claude.com/docs/en/permission-modes.md>
- The sandbox environments and dev container pages say the same: run the
  container as a non-root user.
- Anthropic's reference dev container sets `"remoteUser": "node"` and does
  not set the variable.
- [Issue 58197](https://github.com/anthropics/claude-code/issues/58197) in
  Anthropic's repository asks for the variable to be documented and calls it
  undocumented. No reply from Anthropic was found there.
- In the pinned binary the refusal is behind a function named
  `isRootOutsideDeliberateSandbox`, reached only when the mode is
  `bypassPermissions`.

So the variable is an internal switch that may change between Claude Code
releases. The only arrangement Anthropic documents is a non-root user. A fix
must not make the default depend on the variable.

## A nested user namespace gives user 1000, 2026-12-07

Tried in throwaway containers on this capsule's rootless daemon, Docker
`29.9.3`, image `devcapsule-local-xfce4-terminal:0ad4e4cd52902d5875ea`. The
process, as container root, called `unshare(CLONE_NEWUSER)` and wrote
`setgroups` `deny`, `uid_map` `1000 0 1` and `gid_map` `1000 0 1`.

| Container options | Result |
|---|---|
| `--cap-drop ALL`, default seccomp, the capsule today | `unshare` refused |
| `--cap-drop ALL`, seccomp unconfined | namespace made; `uid_map` write refused, `gid_map` write accepted |
| `--cap-drop ALL --cap-add SYS_ADMIN`, default seccomp | `uid_map` write refused |
| default capabilities, seccomp unconfined | works |
| `--cap-drop ALL --cap-add SETFCAP --cap-add SYS_ADMIN`, default seccomp | works |
| `--cap-drop ALL --cap-add SETFCAP`, seccomp unconfined | works |

Where it works, the process is `uid=1000 gid=1000` with an empty effective
capability set, a file made by container root shows as `1000:1000`, an
append to it succeeds, and a new file is `1000:1000`.

What this establishes:

- The host's AppArmor restriction on unprivileged user namespaces is not the
  obstacle, although `kernel.apparmor_restrict_unprivileged_userns` is 1.
  Processes in the container carry the label
  `/opt/docker/*/bin/rootlesskit (unconfined)`. No host command is needed.
- Two things the launcher controls are the obstacle: the seccomp profile,
  which refuses `unshare` of a user namespace without `SYS_ADMIN`, and the
  absence of `SETFCAP`, without which the kernel refuses a map that names the
  parent's user 0.
- The earlier finding stands for the capsule as launched today, and is
  superseded as a statement of what is possible.

What it does not establish, and what the simple map costs:

- Claude Code was not started in the nested namespace.
- With the single-line map, every file owned by container root shows as
  owned by user 1000, system files included, and every other owner shows as
  `nobody`. `sudo` refuses to run: "/etc/sudo.conf is owned by uid 1000,
  should be 0". A fuller map, with container root kept as a distinct user,
  was not tried; it would need `SETUID` and `SETGID` in the entry process.
- Which is narrower, `SYS_ADMIN` with the default seccomp profile or a
  custom profile that permits only the user-namespace call, was not
  examined. `SYS_ADMIN` here is confined to the rootless daemon's namespace.
- Only the Docker socket's group and the display were not exercised:
  supplementary groups are fixed by `setgroups` `deny`.
- The image names user 1000 `ubuntu`, not `devcapsule`.

## Fix on `ws-maintenance/rootless-nested-user`, 2026-12-07

At the owner's direction, from `release-0.3.1` at `bdbff294`. It began as a
spike behind a host variable. The owner launched the spike's executable on
the host with the terminal surface and reported that `id`, the user map,
file ownership, `git`, `docker` and Claude Code in its seeded mode all
behaved as expected. The variable is gone from the delivered change.

- Decision, `runs_as_nested_user` in `container_runtime/identity.py`: a
  launch on a rootless daemon without development sudo runs its session as a
  nested user. With development sudo it keeps the `0:0` session, because
  `sudo` cannot work in the nested namespace. A rootful daemon is unchanged.
  The recursive successor launch is unchanged and keeps `0:0`.
- Launcher: the container still starts as `0:0`. It gains
  `--cap-add SETFCAP --cap-add SYS_ADMIN` and
  `DEVCAPSULE_NESTED_USER=<uid>:<gid>`. The runtime plan, `IDE_UID`,
  `IDE_GID`, `IDE_USER` and the passwd and group files are those of a rootful
  launch, for the host user.
- Runtime: `run` in `container_runtime/entrypoint.py`, as its first act and
  while single-threaded, calls `unshare(CLONE_NEWUSER)` and writes the three
  files `nested_user_namespace_files` names. Every supervised child inherits
  the namespace. Since the process is then no longer root, the existing code
  neither wraps children in `gosu` nor changes owners. A refusal by the
  kernel, or a malformed request, ends the launch with a supervisor error
  that names the two things the container needs.
- User documentation: *Rootless Docker* in `docs/platforms/linux.md`, and one
  sentence in `docs/containment/the-boundary.md`.

Checked by the agent on the delivered code, besides the unit tests: the
built executable's `runtime` entry, started in a container with the
launcher's options and a headless job, runs the job and PID 1 as
`uid=1000 gid=1000` with an empty capability set and returns the job's exit
status. Without the two capabilities, and with a malformed request, it ends
with the supervisor error and status 2.

Not verified on the delivered code:

- A launch by the launcher on a rootless host. The agent's capsule is itself
  a rootless capsule whose user is root, so a launch from it asks for `0:0`
  and enters no namespace. The owner's host test ran the spike's build.
- PyCharm and the other IDE surfaces, the contained display, the web console
  and the GitHub SSH proxy under the namespace.

Known limits:

- A process that enters the container by `docker exec` arrives as container
  root, outside the namespace. The review partner measured what it holds:
  `SETFCAP` and `SYS_ADMIN` in the container's namespace, with which it can
  mount and can remount the read-only root filesystem read-write. Before the
  change it held no capability. The reach is the rootless daemon's own user
  namespace.
- With `SYS_ADMIN` granted, Docker's seccomp profile lets any process of the
  session create further namespaces. A custom seccomp profile that permits
  only the user-namespace call would be narrower.
- No automated test launches a capsule on a rootless daemon.

## Pair Review, 2026-12-08

[PR #90](https://github.com/mycodespace-ai/devcapsule/pull/90), by the
Antigravity pair with Gemini 4 Carbon, merged into the fix at `d7f236a9`. It
changed the fix in four ways:

- A host user whose UID is 0 keeps the `0:0` session and gets no capability.
  The first version gave it both capabilities and entered no namespace.
  `runs_as_nested_user` takes the host UID, and `build_run_config` refuses a
  nested user on a rootful daemon, with development sudo, or for such a
  user.
- `nested_user_namespace_files` refuses, before the namespace exists, an ID
  beyond `2**32 - 2`, digits that are not ASCII, and UID 0 with another
  group. The first version could write the user map and then fail on the
  group map.
- A nested-user launch whose host group is 0 writes one line for group 0.
- `_run` reads the host user once and passes it to the launcher and into
  the runtime plan.

The gate passed on the merged branch, and the built executable's `runtime`
entry was checked again in a container: the nested user, and the supervisor
error for the three refusals. The counts are in the maintenance status file.

## Verification target and close criteria

1. On a rootless daemon, a fresh managed state directory and the pinned
   Claude Code: the capsule launches and Claude Code starts without an edit
   to `settings.json`.
2. The same after a restart of the capsule.
3. A user's own explicit value in `settings.json` still survives a launch.
4. On a rootful daemon the seeded default is unchanged.
5. An automated test covers the seed chosen for a root identity.
