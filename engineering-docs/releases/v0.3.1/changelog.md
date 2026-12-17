# DevCapsule 0.3.1 changelog, since 0.3.0

Maintained by the agent driving the release and updated at every candidate,
from the merged pull requests and the bug records, for adopters: what is
new and what is fixed since 0.3.0. Records, workflow rules and the
project's own housekeeping are left out on purpose. The adopter notes for
the final release, `notes.md`, are written from this file.

RC10 updates the Linux amd64 catalog to Codex 0.178.0, Claude Code 2.1.348,
Antigravity CLI 1.5.32 and PyCharm 2026.3.1. Existing locks and personal
IDE selections stay in effect. This repository now offers GitHub CLI
2.107.0 by default. To review how its new recommendations differ from
your saved version set, run `devcapsule project versions follow-project`.

[v0.3.1-rc9](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc9) was published on 2026-12-16 at `7093544f` with these changes.

- `project wrap` accepts several existing checkouts and remote URLs together.
  A browser authorization can carry its own `--justify` argument. A Git failure
  names the command and shows the diagnostic.
- Add Google Cloud CLI with `gcloud` or GitHub CLI with `github-cli`.
- The launcher checks the base image contract before acquiring components.
  An absorbed submodule retains its default workspace alias. The nested user
  setting no longer passes to child processes.
- `project run` records progress before the image exists. Use `project diagnose`
  to locate the launcher's log while downloads are running. After Ubuntu
  removes a locked package, the launcher tries dated Ubuntu archives and
  checks the same digest.

RC8 was published on 2026-12-13 at `4a52d1b6`: `project wrap` preserves Git's native submodule layout (`D-0018`), capsule launches at absorbed nested submodules bind both the selected working tree and its verified writable Git directory, interactive `project run` offers raw-gitlink migration, `.gitmodules` restores the public `website` mapping, and all ordinary and advanced `project config` commands parse from typed grammar values (verified in real life on the downloaded executable).

RC7 was published on 2026-12-08 at `702dc6a2`: on a rootless Docker daemon the capsule's session runs under the host user's IDs, not as root, so Claude Code accepts its seeded permission mode; and a launch with `--ide xfce4-terminal` no longer uses PyCharm's directories or stops on PyCharm's lock.

RC6 was published on 2026-12-03 at `12ed099c`. It replaces the 22 alphabetical `project config` subcommands with 11 purpose-grouped commands (`show --choices`, `forget`, `add` / `remove`, and `--required` / `--offered` / `--recommended` scope flags) and adds the rendered `project-config-syntax.svg` syntax diagram while keeping the earlier spellings accepted under `--help --advanced` (verified on the downloaded executable).

RC5 was published on 2026-12-02 at `b0eeb374`. It adds `project init --profile static-web` and slot value queries (`help`, `list`, `?`), refreshes Antigravity CLI to `1.5.20` (`embedded-37`), and sends an explicit `User-Agent` header during artifact acquisition so Ubuntu archive `.deb` packages download again on clean caches (verified on the downloaded executable).

RC4 was published on 2026-11-28 at `b32ab2fa`. The downloaded executable passed the live .NET SDK integration test.

RC3 was published on 2026-11-17 at `918f9fc7`; downloaded assets are verified.
It includes the merged SSH proxy and initial presentations support.
The recording-kit, link-command and runtime-help changes below merged after RC3, through
PRs #50–#52, for the next candidate; they are not in the RC3 executable.
Graphviz is also added after RC3 through PR #56 for the next candidate.

The RC4 source also adds Xfce Terminal as a selectable desktop, updates the linux-amd64 component pins to embedded-36, and lets the `ssh-proxy` authorization select a host key. Existing `github-ssh` authorizations remain readable.

## New

- **A `project config` you can read at a glance.** `devcapsule project config --help` now groups eleven commands under what they are for: see, settings, software, host access with its security implications, and the project. `config show --choices` lists every name you can choose with the values it permits, and `config show --choices NAME` says what a host access exposes and prints each command. One verb removes an answer of any kind: `config forget NAME`. Software is `config add` and `config remove`. The same commands write the project's shared files with a scope option: `add graphviz --required`, `add graphviz --offered` (nice to have), `set memory 6G --recommended`, `ide python-ide --recommended`, `authorize network host --recommended --because "..."`. A name given to the wrong command is answered with the right one. The earlier spellings `omit`, `restore`, `unbind`, `require`, `offer`, `drop` and `recommend` are still accepted; `config --help --advanced` lists each with its replacement. The [CLI reference](../../../docs/reference/cli.md#devcapsule-project-config) draws the eleven commands as one [syntax diagram](../../../docs/reference/project-config-syntax.svg).

- **Project initialization profiles and slot queries.** `devcapsule project init --profile static-web` initializes a static HTML/CSS/JavaScript starter project (`site/`, local preview script, Playwright verification script, and project instructions), offers all supported AI coding agents, and recommends `network host` and `host-browser`. Passing `help`, `list`, or `?` to `--profile`, `--ide`, `--require`, `--offer`, `--platform`, `--agent`, or `--network` lists the valid choices and exits `0` without writing files. Merged through PR #80 (reviewed in PR #81). See [Start a new project](../../../docs/your-project/new-project.md).

- **Graphviz diagrams.** Require or offer the `graphviz` capability to supply
  Graphviz 16.1.1 under `/opt/graphviz`, independently of the selected IDE.
  Its pinned source and platform dependencies build offline; `dot`, `neato`,
  `sfdp` and the other packaged tools are on PATH. SVG, PNG and PDF output are
  included. See [Graphviz setup](../../../docs/configuration/capabilities.md#graphviz-diagrams).

- **Recorded scenarios with an agent.** `devcapsule bootstrap project` and
  `devcapsule project wrap` install the complete versioned recording kit in
  project skill directories. Existing kits and customizations are preserved.
  Ask the agent to run a scenario and record a presentation; it reads the
  installed instructions and Python helpers. The initial `presentations`
  commands from RC3 are removed without aliases. For older installed skills,
  follow the [migration procedure](../../../docs/working-with-ai/instructions-for-agents.md#keep-or-update-an-existing-kit).
- **Console content links.** Inside a capsule, `devcapsule instance --get-link
  PATH-OR-URL` prints a current-run link. Filesystem paths always select Files;
  absolute URLs on the current console can select Records or Presentations.
  The command does not create or verify the content.

- **GitHub SSH through the host agent.** An authorized capsule can use GitHub
  SSH through a narrow host-side proxy without copying the host's private keys
  into the capsule. Merged through PR #47; the Git guide describes setup and
  the containment boundary.

- **Apple Silicon Macs, experimental.** The launcher runs natively on an
  M-series Mac against Docker Desktop, built from source as the macOS guide
  describes; no macOS executable is published. A project's capsules run
  natively as `linux-arm64`, the default on a Mac, or as `linux-amd64`
  under Docker Desktop's emulation. VSCodium, VS Code, Eclipse, PyCharm,
  Rider and IntelliJ IDEA start natively as ARM. Docker Desktop's
  differences are handled for you: the capsule user joins the socket's
  group, a project authorized for `network host` launches on bridge
  networking with a warning and reaches your Mac as `host.docker.internal`,
  the host-browser bridge is unavailable with a warning, and the launcher
  delivers the Linux runtime you built from `DEVCAPSULE_RUNTIME_PEX`,
  refusing one of another version. Intel Macs are untested.
- **One lock per capsule platform.** A project has `devcapsule.linux-amd64.lock`,
  `devcapsule.linux-arm64.lock` or both, and runs as the first platform the
  host runs that it has a lock for. On a host that runs more than one,
  `project init` asks which platform a new project is for; `--platform`
  answers without the question and adds a platform's lock to a project
  locked for another. A Linux host runs one platform and is never asked.
- **An arm64 base.** `mycodespaceai/devcapsule-base:linux-arm64-recipe-11-20261104`
  is published and pinned for `linux-arm64` capsules, the image the native
  IDE smokes ran on. Nothing changes for `linux-amd64`, which keeps the
  0.3.0 base.
- **`project wrap` and nested Git submodules.** Run at the top of a wrapper
  Git repository, `project wrap` registers one or more local checkouts or URLs as submodules
  while keeping Git's native submodule layout (`D-0018`), including on reruns
  after `git clone --recurse-submodules`. It requires the capabilities you
  name, creates or extends the manifest and lock, declares each source under
  `[sources."<path>"]` with an optional fork upstream, and
  writes `AGENTS.md` and `README.md` from the manifest without inferring from
  the foreign tree. Launching a capsule on an absorbed nested submodule mounts
  both the submodule working tree and its verified writable Git directory so
  Git works there and in initialized descendants. During interactive `project
  run`, unregistered raw gitlinks offer repair in `.gitmodules`, checkout-local
  or shared acknowledgment, or deferral. `config show` lists each source. See
  [Someone else's repository](../../../docs/your-project/someone-elses-repository.md).
- **The compatibility feed from the website.** `project versions check`
  reads `https://devcapsule.mycodespace.ai/status/compatibility-v1.json`;
  `DEVCAPSULE_STATUS_URL` overrides the address for every check and
  `--status-url` for one. The last successful fetch is cached in
  `~/.cache/devcapsule/`, a snapshot is built into the launcher, and the
  report names which of the three it used. A launcher never fails to start
  because the feed cannot be fetched. The website path is not served yet;
  until it is, every check uses the cache or the snapshot.

- **A Files page in the web console.** Every file of the mounted project,
  listed directory by directory at `/files` and served read-only with its
  media type: a recording or an image opens in the browser, a Markdown
  file opens in Records, and each row has a download link. The raw route
  seeks by byte range, so long videos play from any point. `/filetree`
  leads to the same page. Built by Pair Review as PR #12, merged
  2026-11-08.

## Changed

- **The project's home is `github.com/mycodespace-ai/devcapsule`.**
  Releases from 0.3.1 on are published there; the website's links and the
  install guide name it. The old repository under the personal account
  stays as it was at the move and is not a redirect.
- **The launcher delivers its matching web console.** Materialization installs
  the launcher's own `devcapsule_webconsole` package at
  `/opt/devcapsule/webconsole` on the base image's pinned interpreter, so
  web-console updates ship with each launcher release without a base-image
  rebuild. A built executable runs its own console even on a DevCapsule
  checkout unless `DEVCAPSULE_DEV_WEBCONSOLE=1` opts into the checkout copy.
- **Refreshed Antigravity CLI pin (`embedded-37`).** New locks and upgrades on
  `linux-amd64` select Antigravity CLI `1.5.20` (up from `1.5.17`), retaining
  prior pins so existing locks remain valid. Merged through PR #79.
- **Refreshed Codex and Claude Code pins (`embedded-33`).** New locks and
  upgrades select Codex `0.167.0` (up from `0.166.0`) and Claude Code
  `2.1.321` (up from `2.1.314`) on both `linux-amd64` and `linux-arm64`,
  retaining all prior pins so existing locks remain valid.

- **Typed `project config` grammar.** Both the eleven ordinary `project config` commands (`CONFIG`, PR #92) and the advanced commands, earlier spellings, and `capabilities --recover` (`ADVANCED`, PR #96) are parsed from typed grammar values, which also compute their help pages and the syntax diagram. What a user can meet: `config --help --advanced` lists each use of an advanced command on its own row; `config COMMAND --help` lists each form under `forms:`; a command line that fits no form is answered with the forms; `show --choices=NAME` is no longer taken (write `show --choices NAME` or `show NAME --choices`); repeated options are refused; `authorize ACCESS none --recommended` points to `forget ACCESS --recommended`; and `require`, `offer`, and `drop` refuse `--unverified` after `env`.

- **Project paths after submodule conversion.** After RC8, DevCapsule keeps
  the default `/workspace` path usable through a symlink. Tools that resolve
  it may see a new project under `/project-layout`. If saved sessions seem
  missing, [reopen the project through the link](../../../docs/containment/the-boundary.md)
  or select the prior session from the tool's full history.

## Fixed

- After RC8, IDEs and jobs in a rootless capsule no longer inherit
  `DEVCAPSULE_NESTED_USER`. The launcher uses it once to set up the session.
  Programs started inside the capsule no longer receive that request.

- **A capsule on rootless Docker no longer runs your session as root.** On a rootless daemon the capsule's session now has your own user and group IDs, through a nested user namespace, so Claude Code starts with its seeded permission mode and no repair of `~/.claude/settings.json` is needed after a restart. The capsule starts with the `SETFCAP` and `SYS_ADMIN` capabilities to do this; a capsule with `development-sudo` keeps the root session. See [Rootless Docker](../../../docs/platforms/linux.md#rootless-docker). Shipped in `v0.3.1-rc7` and verified on a rootless host.

- **A terminal capsule starts beside a running PyCharm.** `project run --ide xfce4-terminal` was refused with PyCharm's configuration lock when PyCharm ran in another capsule of the same checkout, and otherwise mounted PyCharm's state directories into the terminal's capsule. It now does neither. Shipped in `v0.3.1-rc7` and verified on a rootless host.

- **Ubuntu archive `.deb` downloads on clean caches.** `acquire_artifact` now
  sends `User-Agent: DevCapsule-artifact-acquisition` instead of Python's
  default `Python-urllib/*` header, which Canonical's CDN on
  `archive.ubuntu.com` and `ports.ubuntu.com` rejects with `HTTP Error 403:
  Forbidden`. Clean-cache acquisition for `xfce4-terminal` and `graphviz` works
  again. Merged through PR #82.

- **Runtime-check help.** `devcapsule pycharm check-runtime --help` and `-h`
  now print usage without running diagnostics, including outside a project.

- **Rootless Docker launch identity.** The launcher uses the container's root
  identity when Docker reports rootless mode, avoiding inaccessible mounted
  launcher settings and cache paths. Non-rootless behavior stays unchanged;
  the owner verified the rootless fix before candidate packaging.
- **Video playback from Files.** Recordings open in the console's media player
  instead of navigating to a raw response whose policy prevents playback.
  Candidate-level browser verification remains before bug closure.

- **Codex version and compatibility checks answer again.** `NpmChannel.check()`
  requests the npm registry's abbreviated install metadata
  (`Accept: application/vnd.npm.install-v1+json`, ~5.2 MiB for `@openai/codex`
  against the channel's 16 MiB cap) rather than the full 18.7 MB package
  history, restoring `project versions check` for Codex and the published
  compatibility feed's Codex probe.
- Eclipse can be acquired from scratch on Linux x86-64 again. The closure's
  two libsoup packages are repinned at `3.4.4-5ubuntu0.10`, the build the
  Ubuntu archive serves since it replaced `0.8` on 2026-10-08; the arm64
  closure already pinned it. A lock generated by an earlier launcher still
  names the removed files; regenerate it with the 0.3.1 launcher. Embedded
  matrix `embedded-32`.

## Not in candidate 0

- A macOS or arm64 executable; the owner's ruling is open.
- The compatibility feed's path on the website; the owner's ruling is open.
- The remaining wrapped-projects slices.
- Antigravity CLI 1.5.3 (held at 1.4.12 pending test-fixture decoupling on
  `main`).
