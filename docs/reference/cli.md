---
description: The command tree of the devcapsule launcher, with one line of intent per command and usage for init, run and config.
weight: 1
updated: 2026-12-13
---
# Command reference

Run `devcapsule COMMAND --help` on any command below to see its full argument
and option list. Help, including `devcapsule pycharm check-runtime --help`,
prints usage without running the operation.

`devcapsule project` commands discover the project from the current directory.
To target another directory, pass `--path` before the subcommand:
`devcapsule project --path PROJECT config show`. Inside a capsule, inspection
commands distinguish captured launch data from next-launch choices where available. Commands that need launcher-owned state
print the exact `devcapsule` command to run outside.

## `devcapsule home`

`home` commands act on your [configuration home](../configuration/home.md) and
run from any directory without a project or `--path`. Set
`DEVCAPSULE_CONFIG_HOME` to select a separate self-contained home.

| Command | Intent |
|---|---|
| `show` | Show the home's path and source, format and minimum reader, defaults, and accepted channels. |
| `trust list` | List channels accepted in this home, with vendors, products, origins, and acceptance dates. |
| `trust accept CHANNEL [--yes]` | Show the channel and vendor terms, then ask for acceptance; `--yes` skips the prompt. |
| `trust withdraw CHANNEL` | Remove a channel's acceptance from this home; succeeds cleanly if it was not accepted. |
| `default memory\|cpus VALUE\|none` | Set a memory or CPU default for this home, or clear it with `none`. |

Inside a capsule, `show` and `trust list` read the launcher's settings mounted
read-only until the capsule has its own settings. The first write copies those
settings into the capsule's home. Setting `DEVCAPSULE_CONFIG_HOME` selects that
home instead and disables this fallback to launcher settings.

## `devcapsule project`

| Command | Intent |
|---|---|
| `init` | Create the project manifest and platform lock, record your checkout's IDE and capabilities, and resolve when an IDE is chosen. |
| `wrap` | Register local Git checkouts and clone URLs as submodules, configure the wrapper and write guidance. |
| `run` | Derive the launch plan from the project, this home, and this checkout, ask any open questions, and start the capsule. |
| `config` | Inspect what the next launch uses, change checkout choices or the shared project contract, and validate without launching. |
| `info` | Show selected software, container environment, and persistent storage paths without changing state. |
| `diagnose` | Capture a bounded health snapshot of a running or ended session, and optionally export a sanitized archive. |
| `list` | List checkouts registered in this home. |
| `checkout` | Manage this local checkout's name, notifications, and web-console decision documents. |
| `state` | Adopt an existing host directory into a checkout state slot. |
| `versions` | Check upstream freshness, preview and select checkout-local component versions, or roll back. |
| `recursive-e2e` | Run DevCapsule's own recursive validation harness (contributor tool). |

### `init`

```text
devcapsule project init [--require NAME[>=VERSION]]... [--offer CAPABILITY]... [--ide IDE] [--with CAPABILITY]...
                        [--name NAME] [--slug SLUG] [--creator CREATOR] [--project-mount PATH]
                        [--platform PLATFORM] [--regenerate] [--unverified]
                        [--set NAME VALUE]... [--authorize NAME VALUE]... [--bind NAME VALUE]...
```

`--require` and `--offer` write shared project capabilities into
`.devcapsule/devcapsule.toml` (schema 2) and generate the platform lock. Quote
`NAME>=VERSION` in your shell so `>` does not redirect output. `--ide` chooses
your IDE for this checkout (capability name such as `python-ide` or component
name such as `pycharm` or `vscode`), and repeatable `--with` adds personal
capabilities.

`--regenerate` rewrites the platform lock from the current embedded matrix and
migrates a schema-1 manifest to schema 2 while preserving its leading comments.
Schema-2 manifests cannot be read by candidate 3 or older launchers. When an
IDE is selected, `init` can ask for base or vendor consent; non-interactive
scripts can pass `--authorize NAME VALUE`. `--set`, `--bind`, and `--authorize`
also accept one optional justification argument after the value.

A project has one lock per capsule platform it runs as, such as
`devcapsule.linux-amd64.lock`. A project runs as the first platform this host
runs that it has a lock for; an Apple Silicon Mac runs `linux-arm64` before
`linux-amd64`. On a host that runs more than one, init asks which platform a
new project is for, the native one by default. `--platform PLATFORM` answers
without the question, and adds that platform's lock to a project locked for
another, so on the Mac `devcapsule project init --platform linux-arm64` lets an
emulated project run natively.

### `wrap`

```text
devcapsule project wrap [options] DIR_OR_URL [DIR_OR_URL ...]
```

[![Project wrap syntax. Supply one or more checkout directories or clone URLs. Repeatable options are marked in the table.](project-wrap-syntax.svg)](project-wrap-syntax.svg)

[Graphviz source](project-wrap-syntax.dot)

Run at the wrapper's Git root. Combine existing Git checkout directories
inside the wrapper with URLs to clone. A new local registration uses its
`origin` and current commit, preserving local work. Absolute paths outside
the wrapper and bare repositories are clone sources. Git retains its native
layout.

Each `--set`, `--bind` or `--authorize` takes a name and a value.
The sources can follow the value directly. For a project recommendation
with an explicit reason, put `--justify "reason"` immediately after the
corresponding authorization.

```bash
devcapsule project wrap --require java --ide eclipse --authorize host-x11 true library client
devcapsule project wrap --authorize host-browser true --justify "Read local documentation" library client
```

For one URL, `--path` sets the destination. For one fork, `--upstream`
identifies the original repository. New sources default to learning
without pushing. Existing fork declarations survive a rerun.

Give every address in a form you can share. `wrap` writes it to
`.gitmodules`, the manifest and the guidance, which you commit. It refuses
an address with a password, a user name in an HTTP address or a query
string. Let a Git credential helper or an SSH key authenticate.

The command initializes or extends the wrapper once. It applies
`--require` to the project, declares each `[sources."path"]` and
refreshes generated guidance. Use `--require java` for any JDK or
`--require 'java>=17'` for a minimum.
A retry keeps matching submodules, initializes missing ones and refuses
a conflicting registration. Inspect partial clones before retrying.
See [Try it on an existing codebase](../your-project/project-wrap.md) and
[Someone else's repository](../your-project/someone-elses-repository.md).

### `run`

```text
devcapsule project run [--ide IDE] [--with CAPABILITY]... [--use CAPABILITY=COMPONENT]... [--memory SIZE] [--cpus N] [--env NAME[=VALUE]]...
                       [--upgrade COMPONENT[@VERSION]]... [--trust CHANNEL]... [--authorize NAME VALUE]... [--set NAME VALUE]... [--save]
                       [--name NAME] [--no-update-check] [--no-recursive-e2e] [--print-command] [--force] [-- DOCKER-RUN-OPTIONS...]
```

Use `--upgrade pycharm` for the latest stable release, `--upgrade pycharm@2026.2.4`
for an exact release, or `--upgrade all` for supported channels. Repeated
upgrades share one trial. Ordinary runs use it and print a reminder without
asking for a decision. A successful session leaves it open unless you used
`--save` with a new upgrade. In that case the launcher keeps the whole trial
after success. A nonzero container exit discards the whole trial.

> **Commit as soon as you're happy.** Run `devcapsule project versions commit-trial`.
> Otherwise, a failed session or `discard-trial` can undo weeks of upgrades.

Flags for IDE, capabilities, providers, memory, CPUs, environment variables,
and host access apply to one launch unless you add `--save`. `--save` persists
those choices to the checkout record once review and plan validation succeed.
`--trust CHANNEL` records channel trust in this home without `--save`, provided
no required launch answer remains missing. `--set` on `run` accepts `memory`
(including a declared memory alias) and `cpus`; use `config set` for other
project-declared values.

`--ide IDE --force` launches an alternate IDE for one session when the project
requires a specific IDE. The launcher warns which required IDE is set aside,
records the departure in the launch plan, and leaves the manifest, shared lock,
and saved checkout IDE untouched. Plain `run` enforces the project requirement
again on the next launch. Consent, artifact verification, and dependency checks
still apply. `--force` is refused without `--ide`, with `--save`, when the
project requires no IDE, or when `--ide` already matches the required IDE, and
a forced session does not record a known-good configuration. See
[Capabilities and components](../configuration/capabilities.md#a-required-ide).

`--name` overrides the container name for one launch. `--no-update-check` skips
the daily channel check while keeping cached critical notices active.
`--no-recursive-e2e` disables recursive-validation readiness when running
DevCapsule on itself. Arguments after `--` pass straight to `docker run`,
except flags the launcher owns (`--network`, `--memory`, `--cpus`,
`--shm-size`, and managed mounts); conflicts fail with the DevCapsule flag or
command to use instead.

An interactive launch can offer to [repair a gitlink without a clone URL](../your-project/someone-elses-repository.md#repair-a-missing-submodule-url).
Enter defers the question. Batch launches warn and continue. A preview
makes no migration changes. Opening a configured project inside an absorbed
submodule can add a [writable Git directory](../containment/the-boundary.md#git-inside-a-submodule).

Without an interactive terminal, any unanswered required question stops launch
with exit status `3` and prints the flag or command that settles each item.
Unanswered host-access recommendations fall back to secure defaults for a plain
launch, whereas `config check` exits `3` until they are answered.

`--print-command` stops before starting a container and never saves checkout
answers. It pulls no image, downloads no component and builds nothing: it
prints the command of an environment that is already on your machine. When
the base image or the environment's image is not there yet, it exits `2` and
names what a launch would pull, download and build; launch once with
`project run`, then print. Printed secret and environment values are
redacted.

## `devcapsule project config`

`devcapsule project config --help` groups the commands by what they are for,
and `--help --advanced` adds the rest. A change is one command; the next
`project run` uses it.

[![Syntax of the eleven ordinary project config commands. Orange starts at --required, --offered or --recommended and marks project scope. With --preview the command writes nothing. Advanced commands and earlier spellings are omitted.](project-config-syntax.svg)](project-config-syntax.svg)

Follow a track from the left to its end mark. Type bold words as shown and
supply the italic values. A dashed box is optional. `NAME...` means one or
more names. For a checkout change, follow the track without a scope option.
For a project change, follow the orange track from `--required`, `--offered`
or `--recommended`. Add `--preview` to see the change without writing shared
files. The See commands write nothing. The tables below also list the advanced
commands and earlier spellings omitted from the drawing.
[Graphviz source](project-config-syntax.dot)

See (`--json` on `show` and `check`):

| Command | Intent |
|---|---|
| `show` | Show every effective choice for the next launch, where it came from, and the command for any pending item. |
| `show --choices [NAME]` | Show what can be chosen: every name by kind, the values it permits and what the project says about it. With `NAME`, one name in full: what a host access exposes, and each command for this checkout and for the project. |
| `check [--manifest FILE --lock FILE]` | Validate configuration without writing or launching; exits `3` on the host when decisions are pending. With `--manifest` and `--lock`, checks only that candidate pair. |

Settings (stored outside the repository):

| Command | Intent |
|---|---|
| `set NAME VALUE` | Set `memory` (`6GiB`, `6g`), `cpus` (`4`), or a project-declared value; `none` leaves an optional declared value out. |
| `forget NAME` | Forget your answer for a setting, a host access or a binding, so the default applies again or the next launch asks. |

Software (stored outside the repository):

| Command | Intent |
|---|---|
| `ide [--unverified] IDE` | Set this checkout's IDE (`python-ide`, `frontend-ide`, `vscode-ide`, `grok-build-ide`, `java-ide`, `eclipse-ide`, `dotnet-ide`, `xfce4-terminal`, or a component name such as `codium`, `vscode`, or `grok-build`). |
| `add [--unverified] CAPABILITY...` | Add a personal capability not declared by the project, or bring back an offered capability you left out. |
| `remove [--unverified] CAPABILITY...` | Leave out an offered project capability or remove a personal addition. A required capability cannot be removed. |
| `use [--unverified] CAPABILITY COMPONENT\|default` | Pick a provider when several exist (such as `codium` or `vscode` for `frontend-ide`), or return to the project/catalog default. |

Host access, with security implications (stored outside the repository):

| Command | Intent |
|---|---|
| `authorize NAME VALUE` | Grant host access or per-checkout software consent, such as `network host` or `host-x11 true`; `--all-recommended` walks through project recommendations interactively. `show --choices NAME` says what the grant exposes. |
| `deny NAME` | Record an explicit host-access denial for this checkout. |
| `bind NAME PROVIDER:VALUE` | Bind a declared state slot to a host directory or a secret input to a host variable; `forget NAME` removes that binding. |

For everyone on the project (for repository owners; writes the shared files,
schema 2). The same commands take a scope option:

| Command | Intent |
|---|---|
| `add 'CAPABILITY[>=VERSION]'... --required [--because REASON]` | Require capabilities on every checkout, with an optional minimum version. |
| `add CAPABILITY... --offered [--because REASON]` | Offer capabilities that are nice to have: every checkout gets them unless its developer removes them. |
| `remove CAPABILITY... --required`, `remove CAPABILITY... --offered` | Remove a requirement or an offer. The scope must match the declaration. |
| `set memory\|cpus VALUE --recommended [--because REASON]` | Set an ordinary project default that applies unless a checkout overrides it. |
| `ide IDE --recommended [--because REASON]` | Recommend an IDE to developers who have not chosen one. |
| `use CAPABILITY COMPONENT\|default --recommended` | Recommend a component provider (such as `vscode` or `codium` for `frontend-ide`), or clear it with `default`. |
| `authorize network\|docker-daemon\|development-sudo\|host-browser VALUE --recommended --because REASON` | Recommend wider host access with a reason so each developer is asked. It grants nothing. |
| `forget ide\|memory\|cpus\|ACCESS --recommended` | Remove the project's recommendation. |

Every command with a scope option accepts `--preview` to validate and print the
resulting change without writing files. Capability changes and provider
recommendations update the manifest and every platform lock together.
Environment declarations and the other recommendations update only
`.devcapsule/devcapsule.toml`.

Advanced, listed by `--help --advanced`:

| Command | Intent |
|---|---|
| `env set NAME [VALUE] [--from-host]` | Save a private variable value, prompt with hidden input when `VALUE` is omitted, or pass a host variable through at launch. |
| `env unset NAME` | Delete a saved or pass-through checkout environment entry. |
| `env list [--json]` | List configured checkout environment variable names and sources without revealing values. |
| `env add NAME... --required\|--offered [--because REASON]` | For everyone on the project: declare application environment variables; a required one is prompted hidden on first launch and stored per checkout. |
| `env remove NAME...` | For everyone on the project: remove an environment declaration. |
| `docker-args set -- OPTIONS...` | Replace this checkout's saved `docker run` options, including entries saved with `config env set`. |
| `docker-args list [--json]` | List saved `docker run` arguments with inline environment values masked. |
| `docker-args clear` | Clear all saved `docker run` options, including entries saved with `config env set`. |
| `approve [NAME...\|--all]` | List pending per-checkout software updates, or approve named updates (or `--all`). |
| `trust list [--json]` | List channels referenced by this checkout's lock alongside channels accepted in this home. |
| `console list [--json]` | List pending web-console configuration requests awaiting host confirmation. |
| `console apply\|discard ID` | Apply a queued web-console request on the host, or discard it. |

Earlier spellings are still accepted, and `--help --advanced` lists each with
its replacement:

| Earlier spelling | Now |
|---|---|
| `omit CAPABILITY` | `remove CAPABILITY` |
| `restore CAPABILITY` | `add CAPABILITY` |
| `unbind NAME`, `set NAME default` | `forget NAME` |
| `require CAPABILITY...`, `require env NAME...` | `add CAPABILITY... --required`, `env add NAME... --required` |
| `offer CAPABILITY...`, `offer env NAME...` | `add CAPABILITY... --offered`, `env add NAME... --offered` |
| `drop CAPABILITY...`, `drop env NAME...` | `remove CAPABILITY... --required` or `--offered`, `env remove NAME...` |
| `recommend NAME VALUE` | `set`, `ide`, `use` or `authorize` with `--recommended`; clear a provider with `use CAPABILITY default --recommended` and other recommendations with `forget NAME --recommended` |

See [Vendor software and trust](../configuration/software-approvals.md) for
home trust vs. per-checkout consent, and
[Project versus personal](../configuration/project-versus-personal.md#from-the-console)
for confirming web-console requests.

## Other project commands

Each command below follows `devcapsule project`:

| Command | Intent |
|---|---|
| `info [--json]` | Inspect software versions, container environment, and persistent storage paths; see [project info fields](project-info.md). |
| `diagnose [--session ID] [--export [PATH]] [--include-ide-logs] [--json]` | Capture a bounded session health snapshot or mode-`0600` sanitized `.tar.gz` bundle; see [Diagnostics and logs](../troubleshooting/diagnostics-and-logs.md). |
| `list` | List checkout records registered in this home. |
| `checkout register NAME` | Name an unregistered checkout (refuses to rename an already registered checkout). |
| `checkout notifications list\|post\|read\|dismiss` | Read, post, mark read, or dismiss checkout notifications used by the capsule web console. |
| `checkout decisions from-table\|check\|hand-off` | Build a web-console decision file from a Markdown table, validate it, or print chat handoff text and the console link. |
| `state adopt --from SOURCE SLOT` | Use an existing host directory directly for a declared checkout state slot; no files are copied. |
| `versions` | Compare committed versions and any open trial. Use `versions --help --advanced` for inspection and recovery tools. |
| `versions --upgrade --all [--authorize NAME VALUE]...` | Prepare all supported upgrades in one checkout trial without launching a session. Try them with `devcapsule project run`. |
| `versions commit-trial` | Keep every upgrade in this trial for the checkout. |
| `versions discard-trial` | Undo every upgrade in this trial and restore the committed versions. |
| `versions show [--json]` | Show the effective version set, its origin, validation evidence, and local launch history. |
| `versions history` | List exact version sets that have completed an ordinary launch on this checkout. |
| `versions check` | Query upstream distribution channels for newer releases or notices without changing selections. |
| `versions preview COMPONENT VERSION` | Preview `base latest`, the selected IDE or a supported tool with exact pins and no binary downloads. |
| `versions select PREVIEW [--unvalidated] [--authorize NAME VALUE]` | Prepare a previewed version set and start or extend the checkout trial. |
| `versions follow-project [--apply] [--authorize NAME VALUE]` | Diff against the shared project lock, or return this checkout to the project lock with `--apply`. |
| `versions rollback [IDENTITY] [--reacquire] [--authorize NAME VALUE]` | Restore the previous known-good version set (or a named `history` identity). |
| `versions propose OUTPUT` | Write a reviewable Git patch updating the shared lock from a proven local version set. |
| `versions defer`, `versions dismiss` | Quiet checked update candidates for seven days, or until upstream candidates change. |
| `recursive-e2e preflight\|run\|launch-successor\|inspect-successor` | Preflight and run DevCapsule's recursive self-hosting validation suite. |

See [Component upgrades](../updates/component-upgrades.md) for version-set workflows.

## `devcapsule instance`

```text
devcapsule instance --get-link PATH-OR-URL
```

Run inside the current capsule to print a link to existing project content.
A filesystem path, relative to the current directory or absolute, always selects
Files. An absolute URL on this capsule's console origin can select `/files/`,
`/records/`, or `/presentations/`. The command formats a link; it does not create
content, open a browser, or check presentation playback.

```bash
devcapsule instance --get-link README.md
devcapsule instance --get-link "$DEVCAPSULE_CONSOLE_URL/records/README.md"
devcapsule instance --get-link "$DEVCAPSULE_CONSOLE_URL/presentations/tests/e2e/evidence/login"
```

The targets must exist inside the mounted project. Hidden paths, `node_modules`,
escaping symlinks, URLs with credentials, and other console origins are refused.
URL paths are relative to the project root; percent-encode spaces in URLs.
The command adds the current run token. If it cannot read the token, it prints
a notice and a tokenless link requiring an existing browser session. Keep tokened
links in chat, outside Git and saved reports. See [console content links](../sessions/web-console.md#link-to-project-content).

## Retired spellings

Retired commands such as `config list`, `config resolve`, `config need`,
`config agent add`, and `config tool omit` exit with status `2`, write nothing,
and print their replacements. Retired `init`/`run` flags do the same.
`project config default` and mutating `project config trust` subcommands are
absent; use `devcapsule home default` and `devcapsule home trust` instead.
`project config capabilities --recover` remains available solely to repair an
interrupted manifest/lock write.

The `presentations` command group has been removed, without aliases. Workflow
bootstrap and `project wrap` install the recording helpers with the skill;
`instance --get-link` supplies content links. See [recording with an agent](../working-with-ai/instructions-for-agents.md#record-a-scenario).

<a id="home-and-development-commands"></a>

## Launcher, image and workflow commands

Each command below follows `devcapsule`:

| Command | Intent |
|---|---|
| `version [--json]` | Print the launcher version, package version, and source revision provenance. |
| `images build --type {base,environment} ...` | Build a curated base image, for the capsule platform `--platform` names, or materialize a project environment image. |
| `images list [--include-legacy]` | List DevCapsule base and environment images in the local Docker store. |
| `bootstrap project [--project DIR] [--refresh-workflow-definition]` | Install workflow files, project status records, and missing recording skill kits; refresh only reusable definitions when requested. |
| `workflow brief` | Print the active workstream summary, live claims, waiting mail, sync distance, and validation commands. |
| `workflow status` | Show published state across all open workstreams on the coordination branch. |
| `workflow claim [--hours N \| --release] [SLICE]` | Publish or release an advisory work claim on the coordination branch. |
| `workflow publish` | Push the current workstream's status and disposition records to the coordination branch. |
| `workflow mail check\|send\|take` | Check waiting mail, deliver an intake item, or take waiting mail into the current workstream's `intake/`. |
| `runtime PLAN.json [-- COMMAND ...]` | Execute a capsule runtime plan inside the container (internal entry point). |
| `pycharm build`, `pycharm check-runtime` | Legacy standalone PyCharm image builder and runtime check. |
