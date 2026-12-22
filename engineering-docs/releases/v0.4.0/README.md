# DevCapsule 0.4.0 release

Maintenance cut `release-0.4.0` on 2026-12-21 at the owner's direction.
The preparation baseline is `45b19bcb30627dbfeda5fe51b499386534dc046f`,
the merge of [#128](https://github.com/mycodespace-ai/devcapsule/pull/128).
The version commit is `c4e68992`. Reopen main at `0.4.1.dev0`.
The [owner's decision](https://github.com/mycodespace-ai/devcapsule/blob/e818818d483f79b27864142a55426b6aee01d2ed/engineering-docs/decisions/product/d-0019-release-0-4-0-and-upgrade-scope.md)
ends [0.3.1](../v0.3.1/README.md) at RC9. Preserve its refs and evidence.
No RC10 or 0.3.1 final. Use fresh evidence for each 0.4.0 candidate.

[Release procedure](../../implementation-notes/devcapsule/2026-09-01-release-and-validation-process.md)
and [outstanding bugs](bugs.md).

## 0.4.0 published on 2026-12-22

[Publication](https://github.com/mycodespace-ai/devcapsule/actions/runs/51069527970)
made [0.4.0](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.4.0)
the latest stable release. The executable, checksum and manifest are public.
The [download verification](final-verification.json) matched the source,
mainline acceptance record, both catalogs, bases and frozen inputs to RC2.
The final PEX SHA-256 is
`08f5407487ee2f1a461a7f2d04c9b0a18dbcaed940c102c9b4f37046f2abe753`.
The hosted suite recorded 4,273 core passes, one expected failure and
one unexpected pass. Packaging integration passed 763 cases, skipped 19
and deselected three Docker cases.

- The downloaded launcher ran isolated copies of the release project on
  Linux AMD64 with both the tracked lock and the proposed #127 lock from
  `3a4ee03d`. Both reached the PyCharm agreement and passed desktop,
  protected console, six base layers, mounted launcher, configuration,
  agent version and Docker checks. Codex reported 0.178.0 on the tracked
  lock and 0.179.0 on the proposal. Neither shared lock changed.
- In an isolated project initialized by 0.3.1 RC9, the first launch ran
  VS Code 1.148.0. The stable catalog offered the new base and VS Code
  1.151.1. The IDE selection required its own acquisition approval.
  Repeating each preview after selection reported it current. After the
  trial launched, commit and rollback restored the original base and IDE.
  All three launches exited zero. The project lock stayed byte-identical.
- The [deployed test site](https://test-devcapsule.mycodespace.ai/releases/v0.4.0/)
  matched the [website candidate](https://github.com/mycodespace-ai/devcapsule/releases/tag/website-candidate-51071556817-1)
  on [six URLs](website-verification.json). The archive digest and both
  source revisions matched. Production promotion belongs to the owner.

Maintenance sent the evidence to component-catalog and project-management
at `3cfbb045`. Component-catalog can now reconcile and retest #127.

## Scope

Build on the [changes since 0.3.0](../v0.3.1/changelog.md), including
wrapped projects and native submodules, SSH access, the configuration CLI,
recorded scenarios and the macOS and ARM64 work. Include recent files,
the Eclipse terminal update, the December catalog and the
[compatible upgrade experience](../../decisions/product/d-0019-forward-compatible-software-updates.md).
Preserve the development lock until a compatible launcher is published.
Keep [#127](https://github.com/mycodespace-ai/devcapsule/pull/127) separate.
The broader channel work remains with component-upgrades for the next
feature release. On December 21 the owner reopened the freeze for
[checkout upgrade trials](../../decisions/product/d-0020-checkout-upgrade-trials.md)
only. Maintenance delivers that change for RC1 on this release branch.
RC0 remains unchanged.

## Component and agent review

On 2026-12-21 the [vendor survey](https://github.com/mycodespace-ai/devcapsule/blob/9835b1fe2ef2ae670ff2ecc592ac34fcf347d865/engineering-docs/wip/2026-08-09-project-management/2026-12-21-note-0-4-0-component-review.md)
and [catalog checks](../../wip/2026-08-30-component-catalog/2026-12-21-note-040-catalog-validation.md)
document the sources, hashes, actions and limits of the 13 AMD64 upgrades.
They include Eclipse Java, PyCharm, IDEA, Rider, VS Code, both .NET SDK
lines, Playwright, Graphviz, GitHub CLI, Google Cloud CLI and these agents.
Keep VSCodium 1.143.17232 and Xfce Terminal 1.1.3. The latest stable Linux
archives and Noble package respectively matched those versions.

| Date | Agent and vendor source | Previous AMD64 | Candidate AMD64 | Outcome |
|---|---|---|---|---|
| 2026-12-21 | [Codex](https://registry.npmjs.org/@openai%2Fcodex/latest) | 0.178.0 | 0.179.0 | Updated. Verified npm integrity and offline read and write. |
| 2026-12-21 | [Claude Code](https://downloads.claude.ai/claude-code-releases/2.1.353/manifest.json) | 2.1.348 | 2.1.353 | Updated from latest. Verified checksum and MCP listing. |
| 2026-12-21 | [Antigravity CLI](https://antigravity-cli-auto-updater-974169037036.us-central1.run.app/manifests/linux_amd64.json) | 1.5.32 | 1.6.1 | Updated. Verified checksum, help and default mode. |

The three agents retained state on relaunch. ARM64 retains its existing tool
pins pending native validation of new combinations.

The December 22 recheck used the stable Linux AMD64 feeds.

| Agent and vendor source | RC2 pin | Available | Disposition |
|---|---|---|---|
| [Codex](https://registry.npmjs.org/@openai%2Fcodex/latest) | 0.179.0 | 0.179.0 | Current. Passed checkout trials. |
| [Claude Code](https://downloads.claude.ai/claude-code-releases/latest) | 2.1.353 | 2.1.355 | Keep 2.1.353. Review the new release with component-catalog. |
| [Antigravity CLI](https://antigravity-cli-auto-updater-974169037036.us-central1.run.app/manifests/linux_amd64.json) | 1.6.1 | 1.6.2 | Keep 1.6.1. Review the new release with component-catalog. |

Component-catalog owns bases under [the local policy](../../../WORKFLOW-LOCAL.md#base-images).
Use its [native report and Docker Hub verification](../../wip/2026-08-30-component-catalog/2026-12-21-note-040-base-refresh.md).
The [previous Graphviz checks](https://github.com/mycodespace-ai/devcapsule/actions/runs/50709248972)
and [new checks](https://github.com/mycodespace-ai/devcapsule/actions/runs/50718172816)
cover both platforms. The new defaults in embedded-42 use the following
Ubuntu 24.04 recipe 11 manifests under `docker.io/mycodespaceai/devcapsule-base`.

| Platform | SHA-256 |
|---|---|
| linux-amd64 | `be0337ebf88cad8be2bda1e5219547da8182c82067134c217c4d60f69a2799b1` |
| linux-arm64 | `97fa04e301db0213d08937cc4c293e824355e0293907e5c8473c0fb372308142` |

## Candidate history and acceptance

### RC2 accepted on 2026-12-22

Costin Cozianu approved 0.4.0 after returning in RC2. The mounted
executable matched the published SHA-256 below. The [acceptance record](../v0.4.0.json)
identifies the exact source and preparation baseline. Merge the record
into main before tagging `8dc7adec` as `v0.4.0`.

Acceptance covers the tested candidate unchanged.

- Publish the Linux x86-64 download. Apple Silicon remains experimental
  with a source build. Keep the existing ARM64 tool pins.
- Keep the tested `project config` grammar and expanded advanced help.
  Reject duplicate single-value options, contradictory authorization
  flags and the unused `--unverified` flag on environment operations.
- Keep the disclosed fallback for an unavailable compatibility feed.
  The recorded checks do not establish profile migration, licensed IDE
  use or authenticated vendor actions.
- The stable feeds still showed the December 22 versions above at acceptance.
  The newer Claude Code and Antigravity versions arrived after the freeze.
  Neither passed through the candidate's tool and state persistence checks.
  Keep the tested pins. Component-catalog owns the follow-up review.
  A change to either pin would require a new candidate.

### RC2 published on 2026-12-22

After [#133](https://github.com/mycodespace-ai/devcapsule/pull/133) merged,
[publication](https://github.com/mycodespace-ai/devcapsule/actions/runs/51058770320)
passed on `8dc7adec735fea6cb12568e17f06f0274c4ef923`.
The hosted integration run passed 763 tests, skipped 19 and deselected
three Docker cases covered locally. The [download](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.4.0-rc2)
reported `0.4.0rc2`. Its SHA-256 was
`ba22eeca2f4f7dcac5e61d68d061dba433fbfb9a802dc0859a71bc81bb365774`.
Source, tag, main ancestry, both catalog platforms, frozen inputs and
the published manifest matched. The `docs-0.4.0` tree matched the tag.
All seven [end-to-end cases](test-runs.json) passed on Linux AMD64.
The test names and selection rationale match the [notes](notes.md#end-to-end-tests-run).

- The downloaded launcher prepared `project versions --upgrade --all` on
  the linked cache with the development project's `embedded-40` lock.
  Two Xfce terminal sessions used Codex 0.179.0. Discard restored 0.178.0.
  A new explicit trial and the relaunch after commit both used 0.179.0.
  All five exited zero. Only trials showed the reminder. The shared lock
  remained unchanged. This verifies the RC1 blocker.
- The [#127](https://github.com/mycodespace-ai/devcapsule/pull/127) lock
  from `3a4ee03d` passed configuration and a separate terminal launch.
  Bulk upgrade made no changes while the latest stable catalog was absent.
  Both locks ran the downloaded PEX inside the capsule. The terminal,
  shell and a separate job mapped to 1000:1000 without inheriting the
  nested user request. A fresh RC2 capsule ran `nox -s build` on
  `30fdc5d7` with no identity workaround. The 4,273 core passes, one
  expected failure, one unexpected pass and 511 console passes matched
  the development build. See the [remaining checks](bugs.md).
- A fresh project selected `embedded-42`, the published AMD64 base,
  PyCharm 2026.3.2 and Codex 0.179.0. The configuration check passed.
  Eclipse 2026-09-R opened from an empty component cache with the
  unchanged 0.3.1 RC9 lock after Ubuntu archive retries.
- The December 22 review found Codex 0.179.0 still current. Claude Code
  2.1.355 and Antigravity 1.6.2 have appeared since the freeze. See the
  [acceptance decision](#rc2-accepted-on-2026-12-22) above.
  These runs did not exercise personal profile migration, licensed IDE
  use or authenticated vendor actions.

### RC2 preflight on 2026-12-22

Tested `8dc7adec735fea6cb12568e17f06f0274c4ef923`. Use this source for
`v0.4.0-rc2` after the owner merges the third propagation into main.
The release notes, guides and fix are part of this source. The remote
`docs-0.4.0` points at it. Verify the docs tree again before final.

- Build, smoke, type checks and documentation contract passed. Core
  tests recorded 4,273 passes, one expected failure and one unexpected
  pass. All 511 console tests passed.
- [Docker integration](test-runs.json) recorded 766 passed, 19 skipped in 286.89s.
  All 21 forward upgrade cases passed, including the linked-cache case.
- The release documentation check passed. The preview build with the
  promoted manifest verified 316 HTML pages and 27,027 local references.
  Simulating a merge into `a289d592` preserved the main development
  version and workflow. The dogfood configuration is unchanged.
- The downloaded RC2 still must pass linked-cache trial recovery,
  [the named end-to-end checks](notes.md#end-to-end-tests-run) and the
  remaining acceptance review. Do not promote RC1.

### RC1 published on 2026-12-22

The owner merged [#132](https://github.com/mycodespace-ai/devcapsule/pull/132)
at `a289d592`. [Publication](https://github.com/mycodespace-ai/devcapsule/actions/runs/51042410298)
built [0.4.0 RC1](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.4.0-rc1)
from `5da3003e10ffd5681117414ac3a55a48650612d3`. Verified all three assets.
The PEX SHA-256 is `47a51c06b39f6b61c05556e243cc4565a4f2181cc35680b8c9a6a3ac309cbb1e`.
Version, source, release branch, mainline ancestry, both catalog platforms
and frozen inputs agreed with the published manifest. All seven named
[clean machine, cache and runtime cases](test-runs.json) passed on Linux AMD64.

**Do not promote RC1.** A [linked Codex cache](../../bugs/devcapsule/2026-12-22-codex-trial-hardlinked-cache.md)
prevented the upgrade on a copy of the development checkout.
The downloaded launcher returned 2 before opening the trial.
The regression test failed before the fix and passed afterward.

### RC2 preparation on 2026-12-22

A local fixed build ran five terminal sessions in an isolated copy of the
development project on rootless Docker 29.9.3. Bulk preparation kept the
original linked cache. Two launches used Codex 0.179.0, discard restored
0.178.0, an explicit upgrade ran 0.179.0, and a final launch after commit
used 0.179.0 without a trial warning. Each session exited zero. The
desktop, mounted launcher, version report and project lock checks passed.
The shared lock stayed byte-identical. Repeat with the downloaded RC2
before closing the bug.

The [adopter notes](notes.md) and promoted manifest prepare the final
documentation. Keep the release checkout's existing quoted source version
and comment so the mainline merge retains its own development version.
The compatibility endpoint returned HTTP 404 on December 22. Disclose
fallback behavior. Keep the proposed publication scope and CLI differences
open for owner confirmation before final acceptance.

### RC1 preflight with bulk preparation on 2026-12-21

RC1 used `5da3003e10ffd5681117414ac3a55a48650612d3` after the owner
merged [#132](https://github.com/mycodespace-ai/devcapsule/pull/132).
This superseded the earlier source below.

- The full build, type checks, executable smoke checks and documentation
  contract passed. Core tests recorded 4,273 passes, one expected failure
  and one unexpected pass. All 511 console tests passed.
- [Docker integration](test-runs.json) recorded 765 passed, 19 skipped in 251.36s.
  The live all-components and base checks passed. All 20 forward upgrade
  scenarios passed with controlled services. They include preparing
  several changes without launching, trying them in the next session,
  and restoring the original selection.
- On an isolated copy of the proposed dogfood lock from `3a4ee03d`,
  the local executable checked live channels with
  `devcapsule project versions --upgrade --all`. It recognized the
  existing PyCharm and Codex releases, preserved the project checksums,
  reported unavailable channels and opened no trial. The checkout and
  project lock stayed unchanged. Repeat with the downloaded candidate
  and exercise a real upgrade.

### Initial RC1 preflight on 2026-12-21

Tested `e530765f696e6045687cd9d4165cbe4b81d1e0fe` on Linux AMD64.
The release change implements [one upgrade trial per checkout](../../decisions/product/d-0020-checkout-upgrade-trials.md).
This revision predates `project versions --upgrade --all`. Do not tag it.

- The full build passed with 4,273 core tests passing, one expected
  failure and one unexpected pass. All 511 console tests passed.
  Type checks, documentation contract and executable smoke checks passed.
- [Docker integration](test-runs.json) recorded 761 passed, 19 skipped in 251.46s.
  The live all-components and base checks passed. All 16 forward upgrade
  scenarios passed with controlled services, including a failed later run,
  concurrent sessions, cumulative discard and committing offline.
- The built executable reported the committed set on an isolated copy of
  the tracked project and showed only two ordinary trial commands. Live
  JetBrains metadata supplied a stable PyCharm archive and checksum.
  With preparation disabled, `--upgrade all` found a Codex update, kept
  PyCharm and skipped the base because the latest stable manifest has no
  catalog. The checkout record and project lock were unchanged. This
  verifies discovery only. Exercise a real trial with the RC1 download.

### RC0 published on 2026-12-21

[PR #130](https://github.com/mycodespace-ai/devcapsule/pull/130) reopened main
at `0.4.1.dev0` in `92d24206`. [PR #131](https://github.com/mycodespace-ai/devcapsule/pull/131)
merged the release evidence at `9b6b6517`. The mainline gate passed without
exception. [v0.4.0-rc0](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.4.0-rc0)
points to `e84033504c27600d8c87a2b119534ae5e71385f9`.
[Publication run 50794762589](https://github.com/mycodespace-ai/devcapsule/actions/runs/50794762589)
passed. Hosted core tests reported 4,273 passes, one expected failure and
one unexpected pass. Packaging integration reported 750 passes, 19 skips
and three deselections.

The downloaded executable reported `0.4.0rc0` at that revision. SHA-256
`c9fe9a2fca385d8dfa094057ba738b72ae9eb028f7d0fe56a8054047efc3c1e7` matched the
checksum file and manifest. The manifest verifier checked the frozen inputs
and the exact format 1 upgrade catalog, including both base digests and six
IDE entries per platform. The three help commands and offline
`project config check --lock` passed on both locks.

We launched a disposable export of the tagged project twice on Linux AMD64
with rootless Docker 29.9.3. We used the proposed lock from `3a4ee03d`
first and restored the tracked lock for the second launch. We used fresh
profiles and independent checkout settings. A launch-only base grant was
refused. We used `project config authorize` for the base and vendor downloads
in the disposable checkouts. We did not grant home-wide trust.

| Lock | Codex | Claude Code | Antigravity | GitHub CLI | Java | Node | PostgreSQL client |
|---|---|---|---|---|---|---|---|
| Proposed embedded-42 | 0.179.0 | 2.1.353 | 1.6.1 | 2.108.0 | 25.0.5.1 | 22.24.0 | 16.16 |
| Tracked embedded-40 | 0.178.0 | 2.1.348 | 1.5.32 | 2.107.0 | 25.0.4 | 22.23.1 | 16.15 |

Both launches reached the PyCharm User Agreement. We accepted no licence.
The desktop and authorized console returned HTTP 200 and the console
without its token returned 403. All six expected base layers, the nested
launcher checksum and the mounted lock matched in each session. The nested
CLI checked the lock, Docker answered and Python compiled 183 modules.
Both containers were removed and both locks remained byte-identical.
This verifies two fresh launches. Profile migration, same-profile rollback
and a later unknown digest still need their own evidence.

On 2026-12-21 the owner independently verified that 0.4.0 RC0 works
with this project in a parallel checkout. The report did not specify
which lock or profile the checkout used.

### RC0 preflight on 2026-12-21

The integration record at `14db41b7` follows the tested source `e8403350`.

- `nox -r -s build` passed. Core tests recorded 4,273 passes, one expected
  failure and one unexpected pass. All 511 console tests passed. Type
  checks, documentation contract and executable smoke checks passed.
- [Integration including Docker](test-runs.json) passed. 753 passed, 19 skipped in 236.42s.
- The local build `v0.4.0-local-linux-x86_64` had SHA-256
  `5fcd1b551865819a48ac1187be935c7340ae44c2a61afe1c0b4906c8e6587950`. It accepted the
  tracked lock and the proposed lock offline. The source catalog matched
  the two published digests with six IDE entries for each platform.
- A previous disposable profile retained a PyCharm lock. Leave it intact.
  With fresh disposable state, the proposed AMD64 checkout opened a
  PyCharm splash window. The desktop and protected console responded.
  The six base layers, launcher bytes and lock matched. The nested CLI
  validated the lock. The three agents, GitHub CLI, Java, Python, Node,
  PostgreSQL client and Docker answered. The daemon reported 29.9.3 and
  Python compiled 182 project modules. The test container was removed
  and the lock stayed unchanged. Repeat with the downloaded RC0 executable.

### Acceptance checklist

- [x] Run build and Docker integration on the RC1 source.
- [x] Verify RC1 propagation, tag, publication, manifest and checksums.
- [x] Verify a downloaded successor on the linked cache. Prepare upgrades with
  `project versions --upgrade --all`. In an isolated checkout try a component, rerun
  it, discard and verify the original pins. Try again, commit and check
  that the reminder clears and the shared lock stays unchanged.

- [x] Pass build and Docker integration on the candidate source and record it.
- [x] Propagate the record to main and verify ancestry and hosted checks.
- [x] Tag the tested commit `v0.4.0-rc0`. Verify the downloaded PEX checksum,
  version, revision and manifest, including both platforms in upgrade-catalog format 1.
- [x] Test the original lock and the proposed one from `3a4ee03d` in isolation.
  Launch on AMD64, check tools and Docker, then verify recovery on the earlier
  pin. Keep normal authorization prompts and leave existing sessions alone.
- [x] Check cold Eclipse acquisition, rootless nested jobs and IDE, clean-machine
  use, cache reuse, fresh defaults and the remaining [bug checks](bugs.md).
- [x] Resolve the [earlier outstanding rulings](../v0.3.1/README.md#remaining-before-final-031--2026-12-17)
  including ARM64 scope, CLI behavior and compatibility feed disclosure.
  Record the limits on personal and licensed use.
- [x] Verify the documentation branch against RC2, repeat the named
  end-to-end cases on its download and confirm the test section.
- [x] Record owner acceptance and the selected tests with their rationale.
- [x] Verify the final catalog against the candidate after publication.
- [x] Once latest, preview, select, launch and roll back a personal base and
  IDE on an authorized disposable checkout. Check unchanged project pins
  and an identical preview. Retain the launcher for a later digest change
  and a missing-service test. Return #127 to component-catalog for retest.
