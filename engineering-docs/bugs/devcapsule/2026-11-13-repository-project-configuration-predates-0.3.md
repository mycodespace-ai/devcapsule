---
status: fixed
severity: blocking
target: 0.3.1
owner: maintenance
opened: 2026-11-13
requirements: []
---

# This repository's own project configuration predates 0.3: the committed manifest and lock are not what the release writes

## Symptom and expected behavior on November 13

The committed `.devcapsule/devcapsule.toml` is a schema-1 manifest and the
committed `.devcapsule/devcapsule.linux-amd64.lock` was generated from the
resolution matrix `embedded-28`. 0.3.1 ships `embedded-33` and writes
schema-2 manifests. The owner's checkout carries an uncommitted rewrite of
both files, made by a launcher on 2026-11-04, which is itself two matrix
generations behind the release.

Expected: the repository that ships 0.3.1 commits the project
configuration that a 0.3.1 launcher writes for it, a schema-2 manifest and
a lock from the release's matrix, written by a DevCapsule command and
validated as *Keep The Development Checkout Launchable* in
`WORKFLOW-LOCAL.md` requires.

Owner's rating, 2026-11-13: blocking for 0.3.1. A refreshed `.devcapsule`
is committed before the release ships.

## Environment and evidence

Read on 2026-11-13 in the owner's capsule, launcher `v0.3.1-rc2`, on
`ws-maintenance/launch-phases` at `ed232fea`.

| | Committed | Uncommitted in the owner's checkout | 0.3.1 |
|---|---|---|---|
| Manifest schema | 1, `need = [...]` with `python-ide` | 2, `required = [...]`, the IDE recommended | 2 |
| Last written | manifest `3dbe4cb9`, 2026-10-04; lock `dedb485b`, 2026-10-25 | both files, 2026-11-04 00:34 | |
| Matrix | `embedded-28` | `embedded-31` | `embedded-33` |
| Base digest | `8c97d308…` | `d7047ced…` | `d7047ced…`, what `project init` gives today |
| IDE in the lock | PyCharm 2026.2.0.1 | none, the project no longer requires one | |
| Antigravity CLI | 1.4.2 | 1.4.12 | |
| Claude Code | 2.1.302 | 2.1.314 | 2.1.321 |
| Codex | 0.163.0 | 0.166.0 | 0.167.0 |

The uncommitted manifest also drops the top-level `workflow-type` key and
the hand-written comment that explains why `runtime.devcapsule-command`
declares no `runtime-effect`.

Which command wrote the uncommitted files is not recorded. The lock's base
table carries the build name `v0.3.0-local-linux-x86_64`.

Consequences seen while the files differed:

- Three tests that read these files failed in the owner's checkout and
  passed on the hosted runner, which sees the commit. They are deleted in
  pull request #29; `tests/unit/devcapsule/configuration/test_capability_commands.py`
  reads a frozen copy of the committed pair instead,
  `tests/resources/compat/repository-2026-10-25/`.
- `tests/test_base_contract.py` still reads `.devcapsule/`. It passes with
  the uncommitted files and with the committed ones.

## Fix notes

- Only a DevCapsule command writes these files, and inside a capsule a
  command that changes the capsule's own project is refused: the refresh
  runs on the host, with the launcher that is to be the release's.
  `project init --regenerate` rewrites the lock from the embedded matrix
  and migrates a schema-1 manifest to schema 2, keeping its leading
  comments; see `docs/reference/cli.md`.
- Record the writing executable, its `version --json`, the validation
  command and its result, as the local rule asks. Validate with
  `config check` before and after.
- The uncommitted files of 2026-11-04 are not the fix: they are from
  `embedded-31`. Regenerate; do not commit them as they are.
- A schema-2 manifest cannot be read by launchers older than 0.3.0. The
  owner ruled on 2026-11-12 that compatibility with 0.2.14, 0.2.15 and
  earlier may be dropped.
- Decide whether the IDE stays a recommendation, as the uncommitted
  manifest has it, or is required again; and whether the comment on
  `runtime.devcapsule-command` is kept.
- After the refresh, check `tests/test_base_contract.py` on the new files.
  The frozen copy under `tests/resources/compat/` is not regenerated.

## Progress, 2026-11-13: the refresh checked on a copy; the write waits for the host

The owner asked for `.devcapsule` to be committed. The files in the
checkout were still the pair of 2026-11-04, so nothing is committed yet:
the first fix note stands.

The proposed result, checked before it is applied, as the local rule asks.
Executable: `/usr/local/bin/devcapsule0`, SHA-256 `2c3ace0f…`,
`version --json` gives `0.3.1rc2`, `v0.3.1-rc2`, source revision
`be0140ca`. Its matrix is `embedded-33`, the one `release-0.3.1` carries at
`82b9c07e`; `resolution_matrix.py` is unchanged since the candidate.

- On a copy of the checkout's uncommitted pair, in a scratch directory with
  a home of its own, `project init --regenerate` exits 0. The manifest
  comes out byte for byte as it went in. The lock changes in three places:
  the matrix, `embedded-31` to `embedded-33`; Claude Code, 2.1.314 to
  2.1.321; Codex, 0.166.0 to 0.167.0. The base and the Antigravity CLI stay.
- `project config check` on the regenerated copy: "Configuration contract
  valid", exit 3 for the decisions an empty home has not taken.
- On a copy of the committed pair the same command stops, exit 2, and asks
  for the base and the two download authorizations: that manifest requires
  an IDE. This path was not followed further.
- `devcapsule0 project config check` on the checkout as it is: "Configuration
  contract valid", exit 0; host decisions cannot be assessed inside the
  capsule.

The write itself is refused inside the capsule, as designed:

    devcapsule: This command needs launcher-owned configuration or state.
    Inside this capsule that configuration is read-only. Run outside the
    capsule: devcapsule project --path
    /home/costin/work.provisional/costin3/myProjects/devcapsule init --regenerate

The regenerated copy was not copied over the checkout's files: only a
DevCapsule command writes them. Next: that command on the host with the
candidate's launcher, `config check` there, then the commit of the two
files. The manifest that results keeps the IDE as a recommendation and is
without the comment on `runtime.devcapsule-command`, unless the owner
decides otherwise first.

## RC9 refresh on December 16

On `ws-maintenance/rc9-project-setup`, the starting manifest was already
schema 2 after #70. The committed lock used `embedded-33`. The running
checkout had a local `embedded-37` lock. It was left alone. RC9 wrote
the shared files directly in a separate release checkout. That checkout
is outside the project mounted for the current session, so the launcher's
read-only rule for its own project did not apply.

The writer was the verified public PEX at
`~/.cache/devcapsule-releases/v0.3.1-rc9/devcapsule.pex`.
Its `version --json` returned

```json
{"build_mnemonic":"v0.3.1-rc9","schema_version":2,"source_repository":"https://github.com/mycodespace-ai/devcapsule","source_revision":"7093544f8715db090d741b8a59c298eac953a21b","source_url":"https://github.com/mycodespace-ai/devcapsule/commit/7093544f8715db090d741b8a59c298eac953a21b","version":"0.3.1rc9"}
```

The running capsule's `/usr/local/bin/devcapsule0 version --json` returned

```json
{"build_mnemonic":"v0.3.1-local-linux-x86_64","schema_version":2,"source_repository":"https://github.com/mycodespace-ai/devcapsule","source_revision":"unknown","source_url":"unknown","version":"0.3.1"}
```

First ran `project config check` with both executables and tried the
following commands on a scratch copy. Then repeated them in the release
checkout with a separate DevCapsule home. Here `rc` names the writer.

```sh
rc="$HOME/.cache/devcapsule-releases/v0.3.1-rc9/devcapsule.pex"
reason='Use gh to review pull requests and check GitHub Actions runs.'
"$rc" project config add github-cli --offered --because "$reason" --preview
"$rc" project config add github-cli --offered --because "$reason"
"$rc" project init --regenerate
"$rc" project config check
"$rc" project config show
```

The generated pair matched the previewed trial byte for byte. RC9 selects
`gh 2.107.0` by default and allows a checkout to omit it. The matrix is
`embedded-39`. The three agent versions match the owner's local lock.
The base digest, required software, IDE recommendation, workflow version
and host recommendations are unchanged.

Both launchers accepted the existing and proposed contracts. In the
running checkout, `project config check --manifest PATH --lock PATH` on
the trial and written files exited 0 with each executable. The running
launcher warned that it omits the unknown optional `github-cli`. RC9
resolved it. In an isolated home, both reported a valid contract and
exit 3 for the same outstanding host and download decisions before and
after the change. No access or credentials were granted.

### Clean checkout launch on December 16

On clean review commit `be9f9921`, the downloaded RC9 PEX launched this
project on rootless Docker with no extra capability flags. The run used
a contained terminal to check the shared contract independently of a
developer's IDE choice. The three host access decisions applied to this
run only.

```sh
"$rc" project run --no-update-check --ide xfce4-terminal \
  --authorize network host --authorize docker-daemon none \
  --authorize development-sudo false
```

The desktop returned HTTP 200 and the Xfce Terminal window appeared.
`command -v gh` returned `/opt/gh/bin/gh`, and `gh --version` reported
2.107.0. `GH_CONFIG_DIR` was `/home/devcapsule/.gh` with mode 0700.
The shipped `devcapsule0` identified itself as RC9. No login was attempted.
The test capsule was stopped and removed. On the trial project, removing
and restoring the offer changed only the checkout's selection.

The local build on that commit passed with 4,193 passing tests, one expected
failure, one unexpected pass and 511 web console passes. The host still
needs to validate its own decisions on the merged release checkout. Check
the hosted test result before closing.

### Merged checkout on December 17

[#118](https://github.com/mycodespace-ai/devcapsule/pull/118) merged at
`71e249d1`. [#119](https://github.com/mycodespace-ai/devcapsule/pull/119)
then brought the lock to `embedded-40` at `c73bc3bd`. Its hosted Python,
website and CI gate checks passed. The [catalog record](../../wip/2026-08-30-component-catalog/CURRENT-STATUS.md)
identifies the writer and the before and after checks. No configuration
files needed regeneration during preflight.

On the clean release commit, the downloaded RC9 PEX and the local PEX
built by `nox -s integration` both passed `project config check` with
nothing pending. The isolated test home used existing channel trust,
Xfce Terminal, host networking, no Docker socket and no development sudo.
The local PEX reported `v0.3.1-local-linux-x86_64` and an unknown revision.
Two runs of `project run --no-update-check` opened the contained desktop,
returned HTTP 200 and started Xfce Terminal. The session had Codex 0.178.0,
Claude Code 2.1.348, Antigravity CLI 1.5.32 and gh 2.107.0 without a
capability override. Both containers were removed.

In the development capsule, `nox -s tests` on `c73bc3bd` reported
4194 passed, 783 deselected, 1 xfailed, 1 xpassed in 115.54s. Verify the hosted propagation run and repeat
the checkout checks with the downloaded RC10 bytes before closure.

## 0.4.0 RC0 check on 2026-12-21

The [downloaded RC0 checks](../../releases/v0.4.0/README.md#rc0-published-on-2026-12-21)
include a clean export of the tagged project. The downloaded executable
passed `project config check --lock .devcapsule/devcapsule.linux-amd64.lock`
and `project run` with that lock. Local and hosted core tests passed.
Keep the record open. The owner deliberately retained embedded-40 until
a compatible release ships. The embedded-42 lock is still in draft #127.

## 0.4.0 RC2 check on 2026-12-22

The [downloaded RC2](../../releases/v0.4.0/README.md#rc2-published-on-2026-12-22)
passed `project config check` and a live terminal launch with the tracked
lock and, separately, the proposed draft #127 lock at `3a4ee03d`. The
tracked lock remains at embedded-40 by owner direction. Check the actual
merged checkout again after component-catalog delivers the refreshed lock.

## Verification target and close criteria

1. The committed manifest is schema 2 and the committed lock names the
   matrix of the release candidate that carries it.
2. `config check` with that candidate's launcher passes on a clean
   checkout of the release branch, and the record of the refresh names the
   executable and the command.
3. A launch of this repository's capsule from that clean checkout starts.
4. `nox -s tests` passes on the commit, on the hosted runner and inside the
   capsule.

Reopen if a later candidate's matrix moves and the committed lock is left
behind before the final tag.
