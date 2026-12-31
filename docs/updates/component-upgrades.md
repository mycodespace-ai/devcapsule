---
description: Try a newer component version for one checkout, inspect the result, and roll back to a known-good set or the project lock.
aliases:
  - /docs/guides/component-upgrades/
weight: 5
updated: 2026-12-31
---
# Try a component upgrade and recover

Run these commands in a host terminal in your checkout. To try the latest
stable PyCharm, leave the running IDE alone and start a new session.

```sh
devcapsule project run --upgrade pycharm
```

> **Warning — commit as soon as you're happy with the upgrade.**
>
> Run `devcapsule project versions commit-trial` to keep what you tested.
> Otherwise, **every upgrade in this trial can be rolled back together**.
> Suppose you use the new PyCharm for weeks and then try a Codex update.
> If that session fails or you run `devcapsule project versions discard-trial`,
> you lose both upgrades and go back to the PyCharm you used weeks ago.
> Commit PyCharm first if you want to try Codex separately.

A checkout has one **committed set** of software versions and at most one
**trial**. Each upgrade adds to the same trial. Every ordinary
`devcapsule project run` uses the trial while it's open and prints a reminder.
A clean exit leaves the trial open. A nonzero container exit discards it.
The launcher never waits for a decision about keeping a trial. A failed
download or build leaves the previous selection in place.

```sh
devcapsule project versions
devcapsule project versions commit-trial
```

The first command compares the committed set with the trial. The second keeps
the exact versions for this checkout, without changing the team's lock or
creating a Git commit. To undo the entire trial instead, run
`devcapsule project versions discard-trial`. Neither choice changes running
sessions, edits your files, or reverses IDE settings migrations.

To try a particular stable release, substitute the version you want.

```sh
devcapsule project run --upgrade pycharm@2026.2.4
```

Claude Code has two vendor channels. `--upgrade claude-code` takes the
vendor's `latest` release. To follow the slower `stable` channel, or to pick
one release, name it.

```sh
devcapsule project run --upgrade claude-code@stable
devcapsule project run --upgrade claude-code@2.1.358
```

DevCapsule reads the version and its SHA-256 checksum from Anthropic's
release manifest and verifies the download against it. A release that
DevCapsule hasn't tested is reported as not yet validated. A new release can
change your saved model or settings, and discarding the trial doesn't undo
that.

To keep a new upgrade automatically after a successful session, use
`devcapsule project run --upgrade pycharm --save`. This commits the **whole**
trial. Asking for an already selected version alone leaves any trial open.

## Prepare all upgrades before launching

To download and prepare every supported upgrade without starting a session,
run this from your checkout on the host.

```sh
devcapsule project versions --upgrade --all
```

Run `devcapsule project versions` to review the changes. When ready, use
`devcapsule project run` to try them. Any new upgrades join the open trial.
If nothing changes, the command leaves your current selection alone.
If the launcher requests approval for a new base, check the digest before
repeating the command with `--authorize base-image default`.

To prepare and launch in one step, use `devcapsule project run --upgrade all`.
For a subset, repeat `--upgrade COMPONENT` on `project run`.

DevCapsule can install the base, your
current IDE, Codex and Claude Code. If the latest stable DevCapsule release predates
upgrade catalogs, `all` keeps catalog-only versions and reports that choice.
[Component freshness checks](component-freshness.md) cover additional tools.
Trust, permission and checksum checks still apply.

For detailed inspection, previews and recovery from history, use
`devcapsule project versions --help --advanced`.

## Inspect from the host or inside the capsule

```sh
devcapsule project versions show
devcapsule project config show
```

Both commands are offline, write nothing, and accept `--json`. `versions show`
uses `schema-version: 1`; the current `config show` listing uses
`schema-version: 2`. Both include `context`. An older capsule without a captured
listing can return the legacy schema-1 `config show` report.

Inside a capsule, `versions show` separates the **running session's version
set** (captured when the container started) from the **host's current selection
for the next launch**. Changing versions on the host never mutates a running
container. Mutating `versions` commands run only on the host; if you invoke one
inside a capsule, it refuses and prints the exact host command with your
checkout's host path.

## Critical notices at launch

During an interactive `devcapsule project run`, the launcher checks component
channels after a day, or when the selected version set changes. If a channel publishes an explicit security or
end-of-support notice (for example, an npm deprecation notice on a Codex
release), `project run` pauses before launching:

```text
Security notice for tool 1.0.0: <vendor explanation>
Source: <distribution channel>
Last checked: <date and time>; cached metadata may be stale.
Choose upgrade (review first), later (seven days), keep (silence this notice), or stop launch [later]:
```

- `upgrade` previews the candidate's version changes, downloads, validation
  status, and rollback path, then starts or extends the trial if
  you confirm. Vendor trust or acquisition consent is still checked separately,
  and nothing widens host access.
- `later` (or pressing Enter) launches your current version and asks again in
  seven days.
- `keep` silences this notice for the current version and candidate until a new
  notice or candidate appears.
- `stop` cancels the launch.

Network failures never block an ordinary launch. Passing `--no-update-check` to
`project run` skips the live refresh while preserving cached notices.
Ordinary non-interactive launches skip refresh and print any unsilenced
critical notice and continue with the selected version set.

## Check upstream channels explicitly

```sh
devcapsule project versions show
devcapsule project versions check
```

`versions check` queries the selected components' upstream feeds immediately
and saves observations without changing your software selection. When a vendor
endpoint fails, DevCapsule checks its maintained
[component status feed](component-freshness.md#maintained-status-fallback-when-a-vendor-check-fails)
for known adapter issues or workarounds.

## Follow a team update

Pull the project and run `devcapsule project run` as
usual. The launcher describes changes since your last successful run.
It uses compatible pins from channels you already trust. A new source,
changed terms or a new host permission still needs a decision. A
checkout that approved one base digest needs approval for a different
digest. An explicit local version set stays selected until you choose
`versions follow-project --apply`.

## Try a new base or IDE on this checkout

When PyCharm offers an update, leave the current session alone. In a
host terminal, preview one change at a time. For example, with PyCharm
selected, choose one of these commands.

```sh
devcapsule project versions preview pycharm latest
devcapsule project versions preview base latest
```

For `pycharm`, `intellij` and `rider`, supply `latest` or an exact stable
version listed by JetBrains with an archive and checksum for your platform. For `base`, `eclipse`,
`vscode`, `codium` and `grok-build`, it reads the latest final DevCapsule release's
`release-manifest.json`. These pins can lag upstream announcements. For these
catalog entries, an exact version or full base reference must match the one
currently offered.
A release without a compatible catalog cannot supply a preview. An
ordinary launch needs no catalog download.

Read the diff and use the exact selection command the preview prints.
When the offered pin is already selected, the command says so and
prints no selection command.
For a new base without channel trust, `--authorize base-image default`
approves the previewed digest on this checkout. A local image override
must be removed explicitly first. An unknown base cannot prove a numeric
SDK minimum. The launcher never substitutes another image to satisfy it.
Selection starts or extends the checkout trial. Run it with
`devcapsule project run`. To undo it, use `devcapsule project versions discard-trial`.

## Preview, then choose

For Codex or Claude Code, preview a specific version or a vendor label
(`latest`, or `stable` for Claude Code):

```sh
devcapsule project versions preview codex latest
devcapsule project versions preview claude-code latest
```

`preview` resolves the tag to an exact version and immutable artifact checksums
without downloading binaries or changing your software selection. It saves a
preview record in the home's state directory. The output shows what would
change, whether the combination is matrix-verified, and a `PREVIEW_ID` to pass
to `select`:

```sh
devcapsule project versions select PREVIEW_ID --unvalidated
```

Only the advanced `select` command needs `--unvalidated` for an unverified
combination. A direct `run --upgrade` already requests a trial. The flag acknowledges that the combination has not been verified by
DevCapsule's embedded matrix; it never skips platform, dependency, trust, or
checksum verification. Only the requested component changes—the base image and
other components stay pinned as they are.

`select` downloads and verifies the artifacts and builds the environment image
before updating your checkout selection. Running capsules keep their existing
software, and a failed download or build leaves your previous selection active
so you can retry.

```sh
devcapsule project run
```

When an ordinary session exits with status `0` (not a `--force` IDE override),
DevCapsule records that exact version set in local history as known-good for
this checkout.

## Roll back to a known-good set

Use `discard-trial` to return to the committed set. Advanced rollback
searches the history of successful launches, which can include earlier
trials. Applying a historical selection replaces any open trial.

```sh
devcapsule project versions history
devcapsule project versions rollback
devcapsule project run
```

`rollback` switches back to the most recent *other* version set that completed
a clean session on this checkout, or to a specific identity copied from
`versions history`.

Recovery archives live under `version-sets/<path hash>/artifacts/sha256/` in
your [DevCapsule home's](../configuration/home.md) state directory. The default
root is `~/.local/state/devcapsule`, or `$XDG_STATE_HOME/devcapsule` when set;
a named home uses `$DEVCAPSULE_CONFIG_HOME/state`. `<path hash>` is the full
SHA-256 of the checkout's canonical absolute path, without a trailing newline.
These retained copies are separate from disposable download caches.

Offline rollback needs the base image and either the exact archives or a
matching materialized environment image. A missing base image also requires
`rollback --reacquire`. If recovery resources are missing, rollback keeps your
selection and reports the error. `--reacquire` permits exact downloads, but
withdrawn vendor artifacts might no longer be available.

If Ubuntu’s main or ports archive returns HTTP 404 for a locked package,
DevCapsule tries the same file in [Ubuntu Snapshot](https://snapshot.ubuntu.com/).
The file must match the SHA-256 in your lock. If the snapshots also lack
the file, you need a cached copy or a project lock update. DevCapsule
leaves the lock unchanged.

Rollback switches software versions only: your source tree, host permissions,
persistent home, IDE settings, and agent sign-ins stay untouched. Keep in mind
that rolling back a binary cannot undo config-file migrations an upgraded tool
already wrote inside `~/.codex` or another state directory.

## Follow the project lock again

```sh
devcapsule project versions follow-project
devcapsule project versions follow-project --apply
```

Without flags, `follow-project` diffs your checkout-local version set against
the repository's shared platform lock. Adding `--apply` prepares the project's
version set and clears your local override.

If the shared lock introduces a vendor channel you have not yet accepted in
this home (`devcapsule home trust accept CHANNEL`), or a new version of
software you consented to per checkout (`devcapsule project config approve`),
the command tells you what is needed; `select`, `rollback`, and
`follow-project --apply` also accept `--authorize NAME true` for per-checkout
vendor acquisition consent without touching host permissions.

## Propose a proven upgrade upstream

Once a local version set has exited cleanly at least once on your checkout, you
can export a patch for `.devcapsule/` to share with your team:

```sh
devcapsule project versions propose component-upgrade.patch
git apply --check component-upgrade.patch
```

`propose` writes a new patch file (it refuses to overwrite an existing path)
and never edits the lock, commits, or opens a pull request by itself. If you
tested against a local base image override, the patch notes that the shared
project base was not the one exercised, and any unvalidated edges are marked in
the lock so reviewers see the exact provenance.

## Quiet routine update reminders

```sh
devcapsule project versions defer
devcapsule project versions dismiss
```

Routine reminders for checked candidates appear at most once every seven
days during launches, including non-interactive launches. `defer` quiets checked
candidates and critical notices for seven days. `dismiss` silences both until
a different candidate or a new or revised critical notice appears. Neither
command changes notices printed by an agent's own CLI inside the capsule.
