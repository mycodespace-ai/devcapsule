---
status: retired
severity: untriaged
target: 0.3.1
owner: maintenance
opened: 2026-12-14
closed: 2026-12-14
requirements: [R-PRODUCT-001, R-WRAP-001, R-PRODUCT-002]
---

# Converting a checkout to a submodule changes the capsule project path

## Owner disposition, 2026-12-14

Retired as **will not fix**. Keep the automatic link at the configured
`/workspace` path. The owner accepts that tools which resolve it can see
a different physical directory and treat the project as new. Preserving
IDE identity or restoring every tool's saved state is outside the release
criteria. Users can adapt individual tools with help from their coding agents.
See [path guidance](../../../docs/containment/the-boundary.md).

## Reproduction and impact

Start a standalone checkout on Linux x86-64. Save a Codex session and
create a Python virtual environment with a console script. Stop the
capsule. Register the same directory as a submodule at
`myProjects/devcapsule` and absorb its Git directory. Recreate the
capsule with the same project configuration and persistent home.

On 0.3.1 RC8 the owner found an empty Codex `/resume` picker. All 16
previous sessions still had files under the same Codex home. They
recorded the original working directory, `/workspace/<id>`. The new
session recorded `/workspace/<id>/myProjects/devcapsule`. The existing
`devcapsule` and `nox` scripts still named the interpreter under the
old path. That interpreter path no longer existed.

## Original expectation and cause

The original request was to preserve the project path. RC8
uses the old path as a common ancestor of the two mounts and appends the
relative checkout path in [translate](../../../devcapsule-src/devcapsule/git_mounts.py).
This matches the [original mount design](../../work-orders/2026-12-13-nested-git-submodules.md)
but breaks continuity for tools that save absolute paths. The owner
requested path preservation on December 14.

## Release fix and local verification, December 14

The owner assigned this fix to maintenance on `release-0.3.1` to repair
the current candidate line. The launcher now keeps the configured default
as the IDE input, Docker working directory, `PROJECT_PATH` and runtime
configuration path. It mounts a temporary directory with one symlink
read-only at `/workspace`. Only the working tree and the verified Git
directory bind from the checkout under `/project-layout/<id>`.

The local executable (SHA-256
`0547d9b8e02699e4b72f4a0133c3a0f62e9b23ceb860bcddd090f9a9657312b7`)
passed the following checks on rootless Docker 29.9.3 with the contained
Xfce terminal. The test used the standalone RC8 setup below. It kept the
same home, manifest and venv through conversion and recreation. No manual
link or tmpfs was necessary. The first image build stalled downloading
an Ubuntu package. The test used cached packages verified against all
13 pinned digests for the terminal component.

- Plain Codex 0.177.4 reopened the prior offline prompt through `/resume`
  on the first launch after conversion and again after recreation.
  The original `.venv/bin/pip` ran both times.
- The runtime plan, Docker working directory, environment and launch
  context all named `/workspace/path-probe`. The console started.
  `project info` and `project config show` succeeded in the capsule.
  The shell's physical path was `/project-layout/path-probe/myProjects/sample`.
- A child commit and the project's updated pin were visible outside and
  survived recreation. The parent sentinel and parent Git config stayed
  outside. Docker showed the generated link directory as read-only.
  Preview and session cleanup removed their staging directories.
- Separate launches preserved `/workspace/123456789abc-ChatGPT_Codex`
  as a symlink and `/custom/myProjects/sample` as a direct mount.
  The test stopped and removed the containers and disposable checkout.

## RC8 reproduction and symlink experiment, December 14

The downloaded [RC8 executable](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc8)
matched SHA-256 `827e53e40ad9701bf110ffa2a419d10969bf53c13908c401afb8be31b576e1c9`.
The test used Linux x86-64, rootless Docker 29.9.3, the contained
`xfce4-terminal` desktop, Git 2.43.0 and Python 3.12.3. Each launch
used `project run` with the same isolated home and checkout. The test
copied Codex CLI 0.177.4 into that home and drove the real TUI through
a PTY. It saved a local prompt with the provider offline. This tests
transcript recovery without an account or a model response.

1. Initialize a standalone project with slug `path-probe` and an
   initialized `website` submodule. Create a venv and save a prompt.
   The default picker showed one session. Stop the capsule.
2. Register the existing checkout at `myProjects/sample` and run
   `git submodule absorbgitdirs` in the parent. Relaunch unchanged.
   The default picker showed zero sessions. `codex resume --all`
   showed one. The existing `.venv/bin/pip` failed to start.
3. Use a disposable project configuration with the mount destination
   `/project-layout/myProjects/sample`. The image root is read-only.
   Give the test capsule a 1 MiB tmpfs at `/workspace`. After startup,
   create the following link inside the capsule. RC8 does not create it.

   ```sh
   ln -s /project-layout/myProjects/sample /workspace/path-probe
   ```

4. Enter the link. The existing `.venv/bin/pip --version` worked.
   The test committed an edit in `website` and its new pin in the project. Both commits
   and the edit were visible outside. Docker showed only the two expected
   project binds. The parent sentinel and parent Git config were absent.
   After recreation, both commits remained visible and pip worked with the restored link.
5. In a separate Codex home, save a prompt under the original directory.
   Move that directory aside. From the physical project directory, open
   plain Codex and use `/resume` with the default Cwd filter. It showed
   zero sessions. Restore only the link and repeat. It showed one session.
   Selecting it restored the original prompt. No `--cd` flag was needed.

The link restored access in this test. Bash `pwd -L` retained the old
name. `pwd -P`, Python `os.getcwd()` and `git rev-parse --show-toplevel`
reported the physical destination. The resumed thread's indexed directory
also became the physical destination. A symlink alone does not provide
an identical physical working directory. RC8 shipped without the link.

## Reopen if

Reopen if the launcher fails to recreate the default link, the link
points to the wrong working tree, or the mount layout breaks Git access,
compatible custom destinations or parent isolation under
[D-0018](../../decisions/product/d-0018-native-git-submodule-layout.md).
A tool recording the physical path is an accepted limitation.
