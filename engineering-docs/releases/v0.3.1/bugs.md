# 0.3.1 — Bug Table

[Release overview](README.md)

Initial review: 2026-11-07 at the cut, `31e8fec7`. Reconciled before
`v0.3.1-rc2` at `be0140ca`; candidate 2 closures recorded 2026-11-10. Reconciled again for rc3 preparation
on 2026-11-17 at release source `a464088d`: nine records, five closed,
four unresolved, one of them blocking. The
linked records own status, severity, target, ownership and technical evidence;
this table mirrors those fields for review and records the release's
disposition and next action. Update the record and its row together; reconcile
before each candidate and record the reconciliation revision here.

RC4 preflight, 2026-11-27, release source `19e677c7`: the project configuration refresh merged in #70. Its bug record still requires verification. The [recursive Docker group zero bug](../../bugs/devcapsule/2026-11-18-recursive-dry-run-rejects-docker-group-zero.md) is fixed on release through #57 and awaits main propagation. Maintenance also received the November 25 launcher/base compatibility notice from project-management. Triage and contract verification are pending.

The [pinned .NET SDK archive](../../bugs/devcapsule/2026-11-27-dotnet-sdk-archive-blocks-rc4.md) was fixed in #78. The live Docker test passed on release merge `b32ab2fa` and again on the published RC4 executable. Main contains the fix through #77. Closed.

RC5 published 2026-12-02 (`v0.3.1-rc5` at `b0eeb374`, propagated to `main` at `6377f785` via #83): the [Ubuntu archive `HTTP 403` download bug](../../bugs/devcapsule/2026-12-01-ubuntu-archive-downloads-return-403.md) merged through #82 (`b0eeb374`), passed pre-candidate `nox -s integration` (`471 passed, 19 skipped`), and passed clean-cache `xfce4-terminal` acquisition on the downloaded `v0.3.1-rc5` executable (`3599117c…`). Closed.

Reconciled 2026-12-05 after `v0.3.1-rc6`, at release source `67121fef`: thirteen records target 0.3.1, eight closed and five unresolved (one confirmed/blocking, one fixing/major, one confirmed/minor, one fixed/untriaged awaiting verification, one confirmed/untriaged). The table gains three rows it lacked: the .NET SDK archive record, the recursive Docker group zero record, closed today, and the `workflow brief` record filed today.

Reconciled 2026-12-07 at release source `bdbff294`: the Files-page video record is closed on the owner's verification with `v0.3.1-rc6`. Thirteen records target 0.3.1, nine closed and four unresolved (one confirmed/blocking, one fixing/major, one confirmed/minor, one confirmed/untriaged).

Reconciled 2026-12-07 on `ws-maintenance/rootless-nested-user`: two records filed and fixed on that branch join the table. Fifteen records target 0.3.1, nine closed and six unresolved (one confirmed/blocking, one fixing/major, one confirmed/minor, one confirmed/untriaged, two fixed/untriaged awaiting the owner's merge and verification on a candidate).

Reconciled 2026-12-08 at release source `da6d6263` after `v0.3.1-rc7`: the two records of 2026-12-07 are closed at the owner's direction. Fifteen records target 0.3.1, eleven closed and four unresolved (one confirmed/blocking, one fixing/major, one confirmed/minor, one confirmed/untriaged).

RC9 preflight, 2026-12-15, release source `7093544f`. Reconciled all 19 targeted records. 13 are closed and 1 retired. 2 fixes await candidate verification. Of 3 confirmed issues, only the project configuration refresh blocks final publication.

RC10 preflight, 2026-12-17, release source `c73bc3bd`. Of 19 records,
13 are closed, one is retired, two are confirmed and three fixes await
candidate verification. The repository setup remains the only blocker
for final publication.

## Records targeted at 0.3.1

| Record | Status | Severity | Owner | Disposition | Next action |
|---|---|---|---|---|---|
| [CLI grammar ambiguity](../../bugs/devcapsule/2026-12-14-cli-grammar-overlapping-derivations.md) | closed | minor | maintenance | #111 rejects competing readings. The independent parse now finds only the environment form for all three verbs. | Verified on `7093544f`. |
| [Wrap blames ignore rules for unrelated Git failures](../../bugs/devcapsule/2026-12-14-wrap-git-add-diagnostics.md) | closed | minor | wrapped-projects | #111 shows the Git invocation and its diagnostic. | Verified by wrapped-projects before merge. |
| [Eclipse acquisition fails after Ubuntu replaces locked packages](../../bugs/devcapsule/2026-12-14-ubuntu-archive-downloads-return-404.md) | fixed | major | maintenance | All 16 missing amd64 and arm64 packages recovered with their locked hashes. | Verify cold Eclipse acquisition on the next downloaded candidate. |
| [The nested-user launch request reaches session children](../../bugs/devcapsule/2026-12-09-nested-user-variable-stays-in-the-session-environment.md) | fixed | untriaged | maintenance | The entrypoint consumes the request once. Both child environment checks pass locally. | Verify the next candidate in a fresh rootless capsule and check the ordinary build. |
| [Submodule conversion changes the capsule project path](../../bugs/devcapsule/2026-12-14-submodule-changes-project-path.md) | retired | untriaged | maintenance | Owner accepted the physical path change on 2026-12-14. Keep the automatic `/workspace` symlink. | No further fix or IDE identity check required. |
| [Ubuntu archive `.deb` artifact downloads fail with `HTTP Error 403: Forbidden`](../../bugs/devcapsule/2026-12-01-ubuntu-archive-downloads-return-403.md) | closed | blocking | maintenance | reported 2026-12-01 on `xfce4-terminal` and `graphviz` downloads from `archive.ubuntu.com` / `ports.ubuntu.com`; `acquire_artifact` in `materialization.py` sent default `User-Agent: Python-urllib/3.12`, rejected with `403 Forbidden` by Canonical's CDN; fixed in PR #82 (`b0eeb374`) and propagated to `main` in PR #83 (`6377f785`) by sending `User-Agent: DevCapsule-artifact-acquisition`; closed 2026-12-02 after clean-cache `xfce4-terminal` acquisition and image build on downloaded `v0.3.1-rc5` (`3599117c…`) | none |
| [Inside a capsule on another machine, `devcapsule` warns on `/home/devcapsule/.cache/pex` and aborts with `Permission denied` reading `/etc/devcapsule/home/settings.toml`](../../bugs/devcapsule/2026-11-15-in-capsule-devcapsule-fails-on-mounted-settings-and-pex-cache.md) | closed | blocking | maintenance | filed 2026-11-15 at owner direction (`blocking` for `0.3.1`); rootless-only fix merged into `release-0.3.1` via PR #38 (`2a3d6f61`): when `docker info` reports `Security Options: rootless`, run container `--user 0:0` and plan `identity=(0, 0, "root")` without `gosu 0:0` / redundant `chown 0:0` (non-rootless unchanged); closed 2026-11-15 after owner verified `devcapsule-local.pex` (`a1a54eba`, SHA-256 `7921e3bb…`) worked on the rootless Docker installation | none |
| [This repository's own project configuration predates 0.3: the committed manifest and lock are not what the release writes](../../bugs/devcapsule/2026-11-13-repository-project-configuration-predates-0.3.md) | fixed | blocking | maintenance | #118 and #119 delivered schema 2, the `embedded-40` lock and optional gh. The merged checkout passed the local terminal and unit checks. | Repeat with downloaded RC10 and confirm hosted tests. |
| [Eclipse cannot be acquired from scratch on amd64: the libsoup package URLs return 404](../../bugs/devcapsule/2026-11-07-eclipse-amd64-libsoup-urls-return-404.md) | closed | major | maintenance | found by PR #338 on 2026-11-04, confirmed at the cut; both packages repinned at `3.4.4-5ubuntu0.10` (PR #10), matrix `embedded-32`; closed 2026-11-08 by a fresh amd64 Eclipse acquisition with an empty home on the downloaded `v0.3.1-rc1` | none; the 0.3.0 executable stays affected, 0.3.1 is the remedy |
| [Codex status and version checks fail: the npm registry document exceeds the channel's 16 MiB cap](../../bugs/devcapsule/2026-11-08-codex-npm-metadata-exceeds-16-mib.md) | closed | major | maintenance | found 2026-11-08 reading the feed: Codex `inconclusive` for 45 runs since 2026-10-01; the full registry document is 18.7 MB against the channel's 16 MiB cap; resolved via PR #20 (`eb8ff8cf`, `Accept: application/vnd.npm.install-v1+json` in `NpmChannel.check()`); closed 2026-11-10 on `origin/component-status` (`0bc31c64`, `result: "ok"`, `consecutive_failures: 0`) and `project versions check` on downloaded `v0.3.1-rc2` (`2c3ace0f…`) | none; the 0.3.0 executable stays affected, 0.3.1 is the remedy |
| [Web console changes in `v0.3.1-rc1` do not reach capsules: the PEX omits the console package and the self-hosting override shadows it](../../bugs/devcapsule/2026-11-08-webconsole-changes-do-not-ship-without-a-base-rebuild.md) | closed | blocking | maintenance | found 2026-11-08 validating `v0.3.1-rc1` (`accdec5b`): `/files`, `/filetree`, and `/api/project/tree` returned `404`; resolved under `D-0017` via stacked PRs #18 (`b84b06e9`) and #16 (`f2bae5cb`); closed 2026-11-10 on downloaded `v0.3.1-rc2` (`2c3ace0f…`) serving `/files` (`200`), `/filetree` (`307 -> /files`), and `/api/project/tree` (`200`) on pre-PR-#12 `/opt/devcapsule-webconsole/venv` without a DevCapsule checkout mount | none |
| [Release-dependent test fixtures cause avoidable release PR churn](../../bugs/devcapsule/2026-10-31-release-dependent-test-fixtures.md) | confirmed | minor | maintenance | test-only; queued for 0.3.1 on 2026-10-31; not a gate of a candidate | the owner keeps it in the cycle or retargets it at planning |
| [Unit tests read the developer's real launcher settings inside a capsule: the consent and trust tests fail or prove nothing there](../../bugs/devcapsule/2026-11-10-unit-tests-read-the-capsules-mounted-launcher-settings.md) | closed | blocking | maintenance | filed 2026-11-10 at the owner's direction, to be fixed before 0.3.1 ships: `nox -s tests` in the owner's capsule gives 17 failed on `v0.3.1-rc2`, all passing once the mounted settings are hidden; the hosted run passes; one expected-to-fail test downloads 1.5 GB of vendor artifacts there, most of the local gate's twelve minutes; test-only, the product behaves as designed; resolved in pull request #29, where the 17 pass and `nox -s tests` passes in the owner's capsule, by tests that name or hand in their home; the test that downloaded is rewritten in memory and `--print-command` no longer fetches; the shared fixture is fixed there too, so no unit test sees the capsule it runs in; since `8af31910` no mark depends on the capsule; closed 2026-11-13 on the owner's word after the merge of #29 (`82b9c07e`): `nox -s tests` on the merged tree in the owner's capsule gives the hosted run's counts, 3212 passed | none |
| [Console video opened from Files does not play](../../bugs/devcapsule/2026-11-10-console-video-opened-from-files-does-not-play.md) | closed | untriaged | maintenance | fix merged through PR #35; closed 2026-12-07 on the owner's report that a video opened from the Files page plays with the published `v0.3.1-rc6` executable | none |
| [The pinned linux-amd64 .NET SDK prevents capsule creation](../../bugs/devcapsule/2026-11-27-dotnet-sdk-archive-blocks-rc4.md) | closed | blocking | component-catalog | found at RC4 preflight 2026-11-27; fixed in #78, live Docker test passed on release merge `b32ab2fa` and on the published RC4 executable; main contains the fix through #77 | none |
| [Recursive dry-run staging rejects a valid Docker socket group](../../bugs/devcapsule/2026-11-18-recursive-dry-run-rejects-docker-group-zero.md) | closed | minor | maintenance | fixed through #57 (`e9d6301a`), in `v0.3.1-rc4` onward; `origin/main` `93a05cbe` contains it; the 12 integration cases passed on release tip `67121fef` on 2026-12-05 | none |
| [`workflow brief` cannot select the workstream on a release branch](../../bugs/devcapsule/2026-12-05-workflow-brief-fails-on-release-branch.md) | confirmed | untriaged | workflow-improvements | filed 2026-12-05 at the owner's direction and targeted at 0.3.1 by the owner: on `release-0.3.1` the command fails without `--workstream`, because the branch is resolved by its `ws-<name>/` prefix alone | `workflow-improvements` rates it and fixes it on the release line; until then `--workstream maintenance` |
| [Under rootless Docker the capsule runs as root, and the seeded Claude Code default then stops Claude Code from starting](../../bugs/devcapsule/2026-12-07-rootless-docker-capsule-root-breaks-claude-code-default.md) | closed | untriaged | maintenance | reported by the owner 2026-12-07 from the dogfood capsule; fixed on `ws-maintenance/rootless-nested-user`: on a rootless daemon the session runs under the host user's IDs in a nested user namespace; the owner's host launch of the spike build behaved as expected; merged through PR #89, shipped in `v0.3.1-rc7`; closed 2026-12-08 at the owner's direction after the owner's launch with that executable on the rootless host, PyCharm included | none |
| [A terminal launch mounts PyCharm's state directories and is refused by PyCharm's configuration lock](../../bugs/devcapsule/2026-12-07-terminal-surface-uses-pycharm-state-and-lock.md) | closed | untriaged | maintenance | reported by the owner 2026-12-07; a surface without state slots was taken for PyCharm; fixed on the same branch in its own commit; merged through PR #89, shipped in `v0.3.1-rc7`; closed 2026-12-08 at the owner's direction after the owner's launch with that executable on the rootless host, PyCharm included | none |



## Moved to the first release after 0.3.1

On December 14 the owner moved [local Nox build optimization](../../bugs/devcapsule/2026-11-10-markdown-only-changes-run-the-python-unit-suite.md)
to the successor. The hosted filter and guard from PR #25 remain in place.
The local build must still pass in a fresh rootless capsule for 0.3.1.

## Related work that is not a release gate

- The seventeen tests expected to fail inside a capsule (#341), diagnosed
  on 2026-11-06 in the maintenance status: test work on `main`, repaired
  slice by slice, reaching the release only with the merges before each
  candidate. Since 2026-11-10 the tests among them that fail for the
  mounted launcher settings are covered by the blocking record above; the
  rest stay here.
- Release Policy rules 9 and 10 (#7) name a test-run record and a notes
  section that no script reads or renders yet. The record is kept by hand
  for 0.3.1; the forcing functions are an implementation slice on `main`.
