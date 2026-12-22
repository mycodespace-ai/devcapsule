---
description: Try software upgrades in one checkout, wrap existing Git repositories and use a refreshed development environment.
updated: 2026-12-22
---
# DevCapsule 0.4.0

You can try a new IDE or agent in one checkout while the rest of your team
continues using the project's locked versions. You can also bring existing
Git repositories into a capsule without reorganizing their working trees.

## Upgrading from 0.3.0

Install the launcher once from the [new release repository](https://github.com/mycodespace-ai/devcapsule/releases).
Older launchers look for releases under the former repository owner.
Verify the downloaded executable with its published SHA-256 checksum.
Existing project locks and personal selections remain in effect.

The published executable runs on Linux x86-64. Windows users can run it
inside WSL2. On Apple Silicon, the experimental launcher builds from source
and uses Docker Desktop. A project can carry separate Linux AMD64 and ARM64
locks. Use `project init --platform` to add another platform.

## Try a software upgrade

With PyCharm selected, run these commands on the host.

```sh
devcapsule project run --upgrade pycharm
devcapsule project versions
```

The first command launches the latest stable PyCharm in a trial. Use
`--upgrade pycharm@2026.3.2` to request a specific stable version.
The second command compares the trial with the committed software.
A successful session leaves the trial open. Ordinary runs keep using it
and print a reminder without waiting for input.

> **As soon as you are happy, run `devcapsule project versions commit-trial`.**
> Every upgrade joins the same trial. If you try Codex weeks after upgrading
> PyCharm, a nonzero session exit or `devcapsule project versions discard-trial`
> rolls back both upgrades. Committing PyCharm first lets you try Codex
> separately. Changing versions cannot reverse settings migrations or file edits.

To prepare all supported upgrades without launching, run
`devcapsule project versions --upgrade --all`. Try them with
`devcapsule project run`. For a single step, use `devcapsule project run --upgrade all`.
Adding `--save` to a new upgrade keeps the whole trial after a successful session.
None of these choices changes the team's lock.

The launcher can install compatible updates for the base image, your current
IDE and Codex. It checks compatibility, download integrity and permissions.
Some other tools have update checks only. Use
`devcapsule project versions --help --advanced` for previews, history and recovery.

## Bring existing projects into a capsule

- `devcapsule project wrap` accepts local checkouts and remote URLs together.
  It preserves Git's native submodule layout. Git commands work inside nested
  submodules, including after a recursive clone.
- With your permission, a capsule can use GitHub SSH through the host's
  agent. Your private keys stay on the host.
- `devcapsule project init --profile static-web` creates a starter site with
  local preview and browser verification scripts.
- The web console's Files page opens recordings and other project files.
  Inside a capsule, `devcapsule instance --get-link PATH` prints a session
  link. Bootstrap and wrap install the recording kit for agent-led scenarios
  and preserve existing customizations.

## Configuration and startup

- Use `devcapsule project config show --choices` to see available settings
  and `devcapsule project config --help --advanced` for the full syntax.
  Give each single-value option once. To clear a host access
  recommendation, use `project config forget ACCESS --recommended`
  in place of `authorize ACCESS none --recommended`. Remove `--unverified` from `require env`, `offer env`
  and `drop env` commands.
- On rootless Docker, sessions run with your user and group IDs unless
  you grant development sudo. IDEs and jobs no longer inherit the internal
  nested-user setting.
- `devcapsule project diagnose` can locate the launch log during downloads.
  If Ubuntu removes a locked package, the launcher tries a dated archive
  and verifies the original checksum.

## Software catalog and limits

New projects use refreshed Ubuntu 24.04 bases for both Linux architectures.
The Linux AMD64 catalog includes Eclipse Java 2026-12-R, PyCharm, IntelliJ
IDEA and Rider 2026.3.2, VS Code 1.151.1, .NET SDKs 10.0.405 and 11.0.101,
Playwright 1.66.1, Graphviz 16.1.3, GitHub CLI 2.108.0 and Google Cloud
CLI 596.0.1.

| Agent tested on Linux AMD64 | Version | Check |
|---|---|---|
| Codex | 0.179.0 | Read and wrote a local file offline |
| Claude Code | 2.1.353 | Listed MCP servers |
| Antigravity CLI | 1.6.1 | Checked help and default mode |

The catalog checks reached the JetBrains agreement screens. Licensed work
and signed-in agent actions require your own account. VSCodium 1.143.17232
and Xfce Terminal 1.1.3 stayed current at the catalog review. ARM64 keeps
its earlier tool versions pending native validation of the new combinations.

The live compatibility feed was unavailable at review time. If an upstream
check fails, the launcher can use a cached diagnosis or its built-in snapshot.
Check the source and date in the report. An unknown result leaves the update
status unresolved. Ordinary offline launches remain available.

## End-to-end tests run

These tests cover a clean machine without Python or network access, component cache reuse and invalidation, delivery of the exact launcher into both IDE images and the runtime session on the default Linux AMD64 base. The separate checkout trial tests exercise upgrades on real project pins. This subset does not establish licensed IDE use, authenticated vendor actions or native ARM64 behavior.

- `tests/e2e/test_self_contained_pex.py::test_self_contained_pex_runs_without_python_or_network`
- `tests/e2e/test_component_cache.py::test_installation_is_reused_across_images_and_invalidated_by_recipe`
- `tests/e2e/test_component_cache.py::test_formation_receives_exact_launcher_on_runtime_free_base`
- `tests/e2e/test_runtime_image.py::test_pex_runtime_help_inside_disposable_image`
