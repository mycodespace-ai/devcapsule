# Workstream Current Status: Maintenance

Mnemonic: `maintenance`

Start date: 2026-09-18

State: paused after verified 0.4.0 delivery. Owner review of the test website remains.

Definition read: WORKFLOW.md@85b770bdd9e5, WORKFLOW-LOCAL.md@17b8af81f6b9

Integration target: `main`

Delivery method: pull request for owner merge with the next deliverable.



Branch association: `ws-maintenance/0.4.0-delivery` from main `5ca5e769`.

Retained release branch: `release-0.4.0` from main `45b19bcb`, closed at `a3e58672`.

Previous cycle (ended at RC9): `release-0.3.1` from main 31e8fec7, the workstream's selection from the cut to the final tag (`ws-maintenance/launcher-base-contract` merged in #108, reviewed in #109. `4PR-12-release-0.3.1` merged in #107; `4PR-11-release-0.3.1` merged in #99; `ws-maintenance/blog-config-grammar` merged to `main` in #101; `ws-maintenance/compatibility-feed-note` merged to `main` in #100; `ws-maintenance/config-grammar-advanced` merged in #96 and #98; `ws-maintenance/config-grammar` merged in #92; `4PR-10-release-0.3.1` merged in #91; `4PR-9-release-0.3.1` merged in #87; `ws-maintenance/rootless-nested-user` merged through PR #89 (`702dc6a2`, reviewed in #90); `4PR-8-release-0.3.1` merged in #83); `ws-maintenance/config-cli` merged through PR #84 (`12ed099c`, reviewed in #85 and #86); `ws-maintenance/ubuntu-archive-403` merged through PR #82 (`b0eeb374`); `ws-maintenance/graphviz-031`, Graphviz PR56 synchronized with release `5fcd1684`;  `ws-maintenance/recursive-test-fixture`, from release `5fcd1684`; `ws-maintenance/cli-docs`, documentation follow-up from release `3a5aea22`; `ws-maintenance/cli-syntax`, created from presentations handoff db9721dd, carrying final CLI decisions af0d3616; `ws-maintenance/0.3.1-rc3-preflight`, merged through PR #48; `4PR-6-release-0.3.1`, merged through PR #49; `ws-maintenance/website-gitlink-actions` from release-0.3.1 2a3d6f61, recursive fetch of the `website` raw gitlink in GitHub Actions, awaiting owner pull request and merge; `ws-maintenance/0.3.1-blocking-bugs` from release-0.3.1 82b9c07e, records of the two blocking bugs, the owner merges; `ws-maintenance/launch-phases` merged through #29 and closed; `ws-maintenance/host-inputs-at-source` merged through #26 and closed; `ws-maintenance/python-route-guard` merged through #25 and closed; `ws-maintenance/pile-of-ideas` merged through #23 and closed; `ws-maintenance/0.3.1-agent-freshness` merged through #21 and closed; `ws-maintenance/codex-npm-metadata` merged through #20 and closed; `ws-maintenance/webconsole-legacy-tests` merged through #18 and closed; `ws-maintenance/webconsole-delivery` merged through #16 and closed; `ws-maintenance/move-to-organization` merged through #1 and closed; `ws-maintenance/base-consent-test` from main 445469f1; `ws-maintenance/coverage-in-pr` merged through #336 and closed; `ws-maintenance/test-conventions` merged through #335 and closed; `ws-maintenance/0.3.1-preparation` from main 31d44fa4; `release-0.3.0` closed after final publication and retained with its tags; `ws-maintenance/0.3.0-acceptance` merged through #332 and closed; earlier slice branches are historical

Requirements: `R-PRODUCT-006`, `R-COMPAT-001`, `R-PRODUCT-002`, `R-CONSOLE-001`


## 0.4.0 final tag on 2026-12-22

Owner merge [#134](https://github.com/mycodespace-ai/devcapsule/pull/134)
at `5ca5e769` delivered the [acceptance record](../../releases/v0.4.0.json).
Main checks, ancestry, the record and documentation checks passed.
Tagged `v0.4.0` at `8dc7adec735fea6cb12568e17f06f0274c4ef923`, the
accepted RC2 commit. Retain all tags and the release branch.

[Final publication](https://github.com/mycodespace-ai/devcapsule/actions/runs/51069527970)
succeeded. The [download](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.4.0)
and [delivery checks](../../releases/v0.4.0/README.md#040-published-on-2026-12-22)
passed. The release workstream has returned to maintenance on the new
branch above. Component-catalog and project-management received mail at
`3cfbb045`. Main retains 0.4.1.dev0.

## 0.4.0 RC2 accepted on 2026-12-22

The owner returned in RC2 and approved 0.4.0. The installed PEX matched
the published download. Keep [the accepted scope](../../releases/v0.4.0/README.md#rc2-accepted-on-2026-12-22).
The [promotion record](../../releases/v0.4.0.json) points to `8dc7adec`.
The preparation baseline is `45b19bcb`. Leave #127 in draft through final.

## 0.4.0 RC2 published and tested on 2026-12-22

The owner merged #133 into main at `e7d9c9f2`. Published `v0.4.0-rc2`
from `8dc7adec`. The [release overview](../../releases/v0.4.0/README.md#rc2-published-on-2026-12-22)
records checksum, hosted checks, seven automated cases and live trials.
Closed the linked-cache, Ubuntu archive and nested user bugs. The build
passed in a fresh RC2 capsule. Both development locks launched. Keep #127 in draft through final.
The release branch carries evidence only after the tested revision.

## 0.4.0 RC2 ready for owner merge on 2026-12-22

[RC2 preflight](../../releases/v0.4.0/README.md#rc2-preflight-on-2026-12-22)
passed on `8dc7adec735fea6cb12568e17f06f0274c4ef923`. The website preview passed
on the promoted manifest. [Integration](../../releases/v0.4.0/test-runs.json)
recorded 766 passed, 19 skipped in 286.89s. The following evidence commit is for
propagation. Use the tested source for the candidate tag.
Release docs match `docs-0.4.0`. No synchronization from main.

## 0.4.0 RC1 published and RC2 in preparation on 2026-12-22

The owner merged #132 at `a289d592`. The [release record](../../releases/v0.4.0/README.md#rc1-published-on-2026-12-22)
covers publication, checksums and the linked cache failure. Keep RC1
immutable and exclude it from final promotion. The regression and five
local sessions passed on the fix. Prepare RC2 with the adopter notes and
promoted documentation. The website preview on the original manifest
passed 265 pages and 21,285 links, assets and anchors. Check the promoted
manifest after creating `docs-0.4.0`. Do not synchronize the release
branch. Main keeps its development version. Keep #127 in draft.

## 0.4.0 RC1 checkout trials on 2026-12-21

After RC0 dogfood the owner chose to add subsequent upgrades to the
same trial and reopened the release for this change on the maintenance
branch. [D-0020](../../decisions/product/d-0020-checkout-upgrade-trials.md)
records both decisions. Show committed versions and one optional trial.
Use `commit-trial` and `discard-trial`. Remind on every trial launch to
commit promptly because a later failure or discard undoes all upgrades.
Do not prompt about the trial. Keep existing advanced inspection available.

The release branch stays separate from main. The mainline reopening
changes the version and must stay there. Keep #127 in draft.

The owner requested `devcapsule project versions --upgrade --all` in
[PR #132](https://github.com/mycodespace-ai/devcapsule/pull/132). Prepare
the same upgrades as `run --upgrade all` without starting a session.
The next ordinary run uses the trial. A live metadata check exposed
a spurious Codex upgrade when the project and npm express checksums
differently. Bulk upgrades now retain existing SHA-256 pins for the same
npm package release and URLs.

[RC1 preflight](../../releases/v0.4.0/README.md#rc1-preflight-with-bulk-preparation-on-2026-12-21)
passed on `5da3003e10ffd5681117414ac3a55a48650612d3`, superseding `e530765f`.
Integration recorded 765 passed, 19 skipped in 251.36s. The following evidence commit
is for propagation. The candidate tag belongs on the tested source.
A merge simulation preserved main's development version, workflow,
documentation manifest and dogfood configuration.

## 0.4.0 RC0 published on 2026-12-21

After #130 and #131 merged, the release gate verified mainline ancestry
at `9b6b6517`. The workflow definitions differ only by version. Keep the
release branch separate. [v0.4.0-rc0](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.4.0-rc0)
tags `e84033504c27600d8c87a2b119534ae5e71385f9`. Its downloaded PEX
SHA-256 is `c9fe9a2fca385d8dfa094057ba738b72ae9eb028f7d0fe56a8054047efc3c1e7`.
The [release overview](../../releases/v0.4.0/README.md#rc0-published-on-2026-12-21)
records publication, the verified manifest and two live PyCharm launches
to the agreement screen. Both locks survived. This completes the owner's
brief dogfood request. Final acceptance remains open.

The owner also reported a successful RC0 run of this project in a
parallel checkout on December 21. The lock and profile were unspecified.
The owner asked about updating a whole checkout in one command. RC0
supports individual previews and following project pins. No change to
release scope was requested.

## 0.4.0 RC0 preflight on 2026-12-21

Build, console and [integration](../../releases/v0.4.0/test-runs.json)
passed on `e84033504c27600d8c87a2b119534ae5e71385f9`. The [release overview](../../releases/v0.4.0/README.md)
records the local PyCharm check with the held lock. The downloaded
candidate still needs its own checks. The main reopening is
[#130](https://github.com/mycodespace-ai/devcapsule/pull/130) and
the first propagation uses `4PR-1-release-0.4.0`.

## 0.4.0 cut on 2026-12-21

The owner directed maintenance to cut 0.4.0 from the merge of #128 at
`45b19bcb30627dbfeda5fe51b499386534dc046f`. It includes #121 and the
previous preflight record. The project-management decision ends 0.3.1
at RC9. Retain the old branch and tags. Cancel RC10 and the 0.3.1 final.
The new cut includes the changed base ownership rule. Never synchronize
either release branch with main. Keep #127 in draft.

Maintenance acknowledged all twelve December 21 handoffs in the
[release checklist](../../releases/v0.4.0/README.md) and
[bug review](../../releases/v0.4.0/bugs.md). The published digests replace
the provisional image IDs. #125 assigns preparation and publication to
component-catalog. Maintenance owns downloaded acceptance including
the upgrade catalog, both locks, recovery and the pending live checks.
The cut commit is `c4e68992`. The main reopening descends from it so
the first disposable copy can stay unmodified and the development
version can survive integration. The live maintenance record and main
agreed on the previous handoff. Preserve the extra integrated history on main.

## RC10 preflight — 2026-12-17

The owner returned this checkout to maintenance after merging #118 and
#119. The [release overview](../../releases/v0.3.1/README.md) and
[test runs](../../releases/v0.3.1/test-runs.json) cover the merged
checkout, local unit and Docker integration runs on
`c73bc3bdc39d29e37b0077dbdf0b920d1caec6de`. The [project setup bug](../../bugs/devcapsule/2026-11-13-repository-project-configuration-predates-0.3.md)
records the clean launches. No new mail. Under topic 11.2, keep the
release source separate from main. The workflow difference is the version
stamp. Propagate the release with its evidence through the disposable copy.

## Repository setup with RC9 — 2026-12-16

The owner asked to refresh the project and include GitHub CLI. RC9
regenerated the release checkout directly. It shares the same project
identity as the running capsule but has a separate path. The
[bug record](../../bugs/devcapsule/2026-11-13-repository-project-configuration-predates-0.3.md)
has the executable identities, commands and checks. The local edit in the
original checkout remains untouched.

As with #70 and #116, the review branch starts at the release tip
`dee3161e` and targets `release-0.3.1`. Keep main's development version
off the release under topic 11. The project's offered capability permits
older launchers to omit gh. No GitHub permissions or credentials changed.

The downloaded PEX launched the clean review branch at `be9f9921` with
Xfce Terminal. GitHub CLI 2.107.0 was on PATH without a checkout override.
Its private state was in `/home/devcapsule/.gh` with mode 0700. See the bug
record for the scoped host decisions and local gate results.

## RC9 published — 2026-12-16

The owner merged [#117](https://github.com/mycodespace-ai/devcapsule/pull/117) at `3fc33541`. Main contains the
tested source and Docker record. Its workflow version remains `0.3.2.dev0`.
Release branches stay separate under topic 11. The annotated [v0.3.1-rc9](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc9)
tag points to `7093544f8715db090d741b8a59c298eac953a21b`.

[Publication](https://github.com/mycodespace-ai/devcapsule/actions/runs/49759511955/attempts/2), checksum, manifest, version, help and three-checkout
Eclipse wrap passed. The [release overview](../../releases/v0.3.1/README.md)
and [test runs](../../releases/v0.3.1/test-runs.json) record the evidence.
The downloaded PEX is in `~/.cache/devcapsule-releases/v0.3.1-rc9/`,
SHA-256 `af13bd18854d24149e758b1b5396312659dde6ab489d0197f2031d15d0cf8e6c`.

## RC9 publication attempt 1 — 2026-12-16

The owner merged [#117](https://github.com/mycodespace-ai/devcapsule/pull/117)
at `3fc33541`. Verified ancestry of the source and Docker record on main.
The workflow version on main remains `0.3.2.dev0`. Under topic 11 the
release branch stays separate. The release gate passed without an exception.
The annotated `v0.3.1-rc9` tag points to
`7093544f8715db090d741b8a59c298eac953a21b`.

[Run 49759511955, attempt 1](https://github.com/mycodespace-ai/devcapsule/actions/runs/49759511955/attempts/1)
passed source validation then failed before staging any assets. See the
[release overview](../../releases/v0.3.1/README.md) for the download timeout.
The local build wrapped three Java checkouts with Eclipse and preserved
their pins and uncommitted edits. The downloaded PEX still needs verification.

## RC9 preflight — 2026-12-15

The owner requested RC9 after #111 merged at `7ea85c2c`. The [release overview](../../releases/v0.3.1/README.md)
and [test runs](../../releases/v0.3.1/test-runs.json) record the initial
failures, test corrections and successful live Docker integration on
`7093544f8715db090d741b8a59c298eac953a21b`. Main at `57b127ee` has the development version stamp.
Keep release history separate under topic 11.2. Propagate via the disposable
branch at the release evidence commit. Tag the tested revision, not the
later evidence commit. The website link still points to `eb253238`.

The #111 grammar reproduction now has one environment reading per verb.
The [record](../../bugs/devcapsule/2026-12-14-cli-grammar-overlapping-derivations.md)
is closed. The separate original checkout and its local files remain untouched.

## Locked Ubuntu packages — 2026-12-14

The [Eclipse download fix](../../bugs/devcapsule/2026-12-14-ubuntu-archive-downloads-return-404.md)
uses the same snapshot service as Ubuntu APT. Existing locks have no snapshot
ID. After a live pool 404, try November 7 for the libsoup refresh, October 4
for Eclipse dependencies and November 18 for the Graphviz and Xfce packages
selected on November 17 and 18. The download still uses the original
lock digest. All 16 missing packages verified from fresh caches and on reuse.
After the owner reported long silent waits, [PR #116](https://github.com/mycodespace-ai/devcapsule/pull/116)
also reports numbered transfers, snapshot attempts and build progress by
default. Normal project runs repeat the current activity on stderr every
ten seconds until it changes. The local preview combines #111 and #116.
A two-file probe exercised the real GStreamer download, snapshot recovery
and reuse. It stopped before Docker. The 73 materialization unit tests
and ten focused integration tests passed.
The owner requested persistent output before materialization. Normal
`project run` opens the launcher log before checking Docker. A separate
launcher found a live preparation through `project diagnose`. A failed
pull left an ended record. The handoff test verified that the ID, start
time and earlier lines survive container configuration. The local preview
includes release through #115 and the two open PRs #111 and #116.
No changes to package pins, lock format or the offline installer.

## Candidate acceptance handoffs — 2026-12-14

- When [#111](https://github.com/mycodespace-ai/devcapsule/pull/111) lands, confirm that require, offer and drop read `env FOO` unambiguously, run the ambiguity checks and reconcile the owner's separate local maintenance record. PR #111 was still open at session start.
- Include the [Java provider](https://github.com/mycodespace-ai/devcapsule/blob/3524f8c7/engineering-docs/work-orders/2026-12-14-java-component.md) in 0.3.1 acceptance after component-catalog delivers it. Verify current installation and selection guidance. The owner excluded migration guidance.

## Submodule path decision — 2026-12-14

The owner [retired the remaining path issue](../../bugs/devcapsule/2026-12-14-submodule-changes-project-path.md).
Keep the automatic default symlink and the two isolated project binds.
Tools may record a different physical path. Exact IDE or agent session
identity is outside the release criteria. The [user guide](../../../docs/containment/the-boundary.md)
explains how to reconnect saved sessions. Four bugs remain active in
the [release table](../../releases/v0.3.1/bugs.md). Keep this release on its
own history under workflow topic 11.

## Launcher and base compatibility — 2026-12-14

The owner assigned the November 25 launcher/base work on
`ws-maintenance/launcher-base-contract` for a maintenance PR to
`release-0.3.1`, with Claude Fable 5.2 in Claude Code as Pair Review partner.
The release stays on its own history. Keep the existing checkout lock,
`issues.md` and `spike-test` outside this work.

[Engineering contract](../../specifications/devcapsule/launcher-base-contract.md)
and [user recovery guide](../../../docs/updates/launcher-updates.md).
R-COMPAT-001, R-RUNTIME-001, R-CONSOLE-001 and R-CONFIG-001 apply.

- Use the oldest retained Ubuntu recipe (5) for both existing recipe
  families. Historical builds identify the family and recipe before
  declaring services and runtime. Materialization replaces the embedded
  entrypoint on recipe 5. Leave the CUDA variant experimental.
- Check mandatory services and installers against the selected image before
  downloads or cache reuse. Keep the console and panel optional. Require
  explicit consent for host X11 on recursive launches too.
- Inspected the local base pinned by the checkout. Its recipe 11 labels
  satisfy Python, Docker CLI and the Node installer for Codex. No Docker
  build or live launch was needed for this check.
- The initial gate exposed a shared synthetic image in the version-set
  suite without recipe metadata. After correcting that fixture all 109
  tests in that module passed. Integration covered 14 cases offline.

### Pair Review of [#108](https://github.com/mycodespace-ai/devcapsule/pull/108)

[Review brief](evidence/2026-12-14-launcher-base-review.md).
Claude Code with Claude Fable 5.2 delivered
[#109](https://github.com/mycodespace-ai/devcapsule/pull/109).
The first review found that a personal pin on a legacy lock can leave
only partial provider evidence. The fix recovers mandatory direct services
and adds tests for installer failures and optional retries.

- [Round 1](evidence/2026-12-14-launcher-base-round-1.md) resolved the
  host-dependent decimal parser. The reader now limits recipe numbers to
  nine ASCII digits. The boundary tests passed with Python conversion
  limits of 640 and 0 as well as the default.
- [Round 2](evidence/2026-12-14-launcher-base-round-2.md) applied
  R-CONFIG-001 to optional direct services missing from the selected base.
- [Round 3](evidence/2026-12-14-launcher-base-round-3.md) addressed warning
  delivery after a retry and without a progress reporter.

Accepted at `0365f0b2` and merged into the implementation branch at
`0981ca8d`. The two contract unit modules passed 59 cases and the metadata
and capability-policy integration modules passed 128 cases. The review
gate passed 3,934 Python and 511 web console tests. Recursive warning
forwarding was checked by inspection. Retry delivery was tested at the
realization boundary. No live capsule, image build or candidate qualification
was part of this PR.

The post-merge `nox -s build` passed on the implementation branch. The
Python suite passed 3,934 cases with one expected failure and one unexpected
pass. Coverage for `images/compatibility.py` was 50 of 50 statements and
12 of 12 branches. The 511 console tests, type checks, 250-page content
contract and PEX smoke passed. Both integration modules passed again
(128 cases). The clean, merged reviewer worktree and branch were removed.

## Base image metadata tests — 2026-12-14

The November 25 launcher/base assignment remains open for 0.3.1.
R-COMPAT-001, R-RUNTIME-001 and R-CONSOLE-001 apply. The image records
the builder release and source revision for provenance. A rebuild with a
different release can carry the same contract.

Under `devcapsule-src/tests/`, 14 new unit cases in
`unit/devcapsule/images/test_contract.py` and
`unit/devcapsule/test_materialization.py` cover unreadable recipes,
legacy defaults, service declarations, console fallback and invalid
managed-base labels. Five cases in `integration/test_base_image_metadata.py`
passed with `pytest -m integration`. They feed final Dockerfile labels
from both recipes, with and without contained display, to the base
validator and contract, console and display readers. The separate Docker
test of installed software was outside this check. The local
`nox -s build` passed with 3,883 Python tests and 511 web console tests
passing. The convention check reported zero breaches.

### Earlier open threads for launcher compatibility (addressed in PR #108)

The launcher checks management, schema, kind, platform and any pinned
identity. A successful check alone says nothing about required services.
Specify which capabilities each launcher needs and how to handle missing
or unknown declarations on older images. Then test refusal and optional
degradation across pinned, local and cached launches. No support cutoff
was chosen. Keep the release branch on its own history.

## Local build optimization moved to the first release after 0.3.1 — 2026-12-14

The owner's December 14 decision supersedes the efficiency portion of
`0420d950`. Keep full local build reliability and fresh-candidate verification
in 0.3.1. The hosted input filter and guard stay in place. The existing
validation and PR rules still apply. Project management and
workflow-improvements received the correction at `f88b5e5e`.

Maintenance owns [the open optimization](../../bugs/devcapsule/2026-11-10-markdown-only-changes-run-the-python-unit-suite.md)
for the first release after 0.3.1. Bind its exact target when the owner
names the version. Compare full, unchanged and unrelated-input runs on the
same host. Account for environment setup, tests and packaging. Verify that
product, documentation, mixed and uncertain changes still run the necessary
checks. Coordinate corresponding rule changes with workflow-improvements.

## Local build reliability — 2026-12-14

The [December 9 bug](../../bugs/devcapsule/2026-12-09-nested-user-variable-stays-in-the-session-environment.md)
now targets 0.3.1 under the December 13 assignment. The launcher still
supplies the requested identity. The entrypoint consumes it once. Eclipse
unit tests now inspect a session built from values, and staging tests use
explicit mounts. No test needs a real namespace change to check a command.
R-PRODUCT-001. Release fixes flow to main at the next candidate integration.

The baseline on `350ede38` had 241 failures with a long explicit pytest
base. One Eclipse test entered an unmapped namespace, followed by 227
UID lookup failures. The rest were one mount fixture collision and 12 long
socket paths. Both child environment regression tests failed before the fix.

- Plain `.venv/bin/python -m nox -s build` passed twice in the existing
  rootless session with `DEVCAPSULE_NESTED_USER` still present, first after
  the Eclipse fix (132 s), then with staging also fixed (126 s). Both runs
  passed 3,869 Python tests and 511 web console tests. The final gate
  reported 89 legacy files and zero convention breaches. Both runs reused
  Nox environments and built and smoked the local PEX. The dirty checkout
  excluded the public PEX.
- The two affected integration modules passed 18 checks, with one distinct
  group ownership check skipped. All 19 mount and staging checks passed
  with scratch under the mounted home. The 109 release docs and protocol
  checks passed. The Nox type check passed. A separate direct type check
  in `.venv` with Playwright 1.63.0 installed reports a Cookie versus
  SetCookieParam mismatch at `tests/e2e/test_concurrent_auth.py:85`.
- First passing pytest tree about 60 MiB. Sampled /tmp usage rose by
  at most 84 MiB over baseline in that run. Long explicit temporary paths
  still risk Unix socket limits. Sent a proposed correction of the 2 GB
  guidance to workflow-improvements at `6f62dc0f`. No validation rule or
  hosted input filter changed.
- The pre-existing Linux lock edit, `issues.md` and `spike-test` remain
  uncommitted and unchanged. They belong to the owner.

### Open threads for local builds

- Owner rating for the nested-user record remains open. Verify the actual
  IDs and child environment in a fresh rootless session on the next candidate.
- Transient test directories and local build logs are outside the records.

## RC8 checkout conversion — 2026-12-14

The owner assigned [project path preservation](../../bugs/devcapsule/2026-12-14-submodule-changes-project-path.md)
to maintenance for this release. The later decision above supersedes the
request for candidate verification of IDE identity.
Requirements: R-PRODUCT-001, R-WRAP-001, R-PRODUCT-002.

The local build first failed with 233 tests, including the
[nested-user failure](../../bugs/devcapsule/2026-12-09-nested-user-variable-stays-in-the-session-environment.md)
and a host staging test under the mounted home. A fresh Nox environment,
`env -u DEVCAPSULE_NESTED_USER` and pytest scratch under `/tmp` passed
the gate (3,853 unit passes, 511 web console passes). Build scratch stayed
on disk. The ordinary launch environment still needs the December 13 work.

The symlink fix passed the same gate with the workaround (3,862 unit
passes, 511 web console passes), plus 160 focused unit and integration
checks. The local executable passed the live Codex, venv and nested Git
checks, including recreation, historical names and a custom destination.
See the linked bug for evidence and the accepted limitation.

## Codex upgrade triage — 2026-12-13

Triage severity and release target for the [confirmed Codex runtime mismatch](../../bugs/devcapsule/2026-12-13-codex-upgrade-starts-older-runtime.md). Verify the proposed cold-start repair against a populated checkout.

## December 13 build assignment — efficiency rescheduled December 14

Project-management moved both parts into 0.3.1, superseding the earlier successor scheduling. During release acceptance, reproduce the ordinary full build failure in a fresh rootless nested-user session, reconcile the December 9 environment bug and the local criterion of the November 10 Markdown-only build bug, and compare full, unchanged and unrelated-input builds on the same host. Preserve the hosted input guard and coordinate validation-rule changes with workflow-improvements. The full assignment is in receipt `0420d950`.

## RC8 published and `wrap` / Git submodules verified in real life — 2026-12-13

The owner merged [PR #107](https://github.com/mycodespace-ai/devcapsule/pull/107) (`4PR-12-release-0.3.1`, reconciled at `a068a0c0`) into `main` at `57b127ee`. Maintenance verified `origin/main` ancestry (`main` stays at `0.3.2.dev0`, GitHub's `website` submodule link on `main` confirmed at `eb253238…`) and `scripts/release-protocol.py v0.3.1-rc8` (`mainline`, `0` unintegrated commits), tagged `4a52d1b661d94034b0cd35539c0610d037c4737e` as `v0.3.1-rc8`, and pushed the tag.

- [Publication run 49143483296](https://github.com/mycodespace-ai/devcapsule/actions/runs/49143483296) succeeded in `10m19s` (`3,853` hosted unit passes; `637 passed, 18 skipped, 1 deselected` hosted packaging integration passes) and published [prerelease `v0.3.1-rc8`](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc8).
- Downloaded into `/home/devcapsule/.cache/devcapsule-releases/v0.3.1-rc8`: `devcapsule.pex`, SHA-256 `827e53e40ad9701bf110ffa2a419d10969bf53c13908c401afb8be31b576e1c9`; checksum, manifest, and `version --json` (`0.3.1rc8` / `v0.3.1-rc8` / `4a52d1b6`) agree.
- **Real-life `project wrap` and nested Git submodule verification on downloaded `v0.3.1-rc8`:** all five journeys passed against isolated `DEVCAPSULE_CONFIG_HOME`, real PTYs, live rootless Docker `29.9.3`, and public GitHub HTTPS (recorded in [test-runs.json](../../releases/v0.3.1/test-runs.json)):
  1. `project wrap` preserved native Git submodule pointer files (`D-0018`), kept foreign `L2` clean, generated guidance and recorded-E2E skill kits, survived recursive collaborator clone (`L1 -> L2 -> L3 -> L4`) and clean/dirty `wrap` reruns, and launched a live `L1` `xfce4-terminal` capsule reporting `0.3.1rc8` and recursive submodule status.
  2. Live capsule launch at absorbed intermediate submodule `L1/L2/L3` created exactly two host-translated workspace binds (`L3` working tree and `L1/.git/modules/L2/modules/alt-L3`), enforced strict ancestor isolation (`L1` and `L2` files and Git databases absent; web console `/api/project/tree` scoped to `L3`), answered `project info` and `config show`, committed inside `L4` and added a nested `L5` submodule inside `L4`, survived capsule relaunch, and left host Git status clean and parent pins unchanged.
  3. Untrusted external `objects/info/alternates` was refused before Docker (`exit 2`).
  4. Interactive PTY raw-gitlink repair wrote `.gitmodules` without touching the Git index or pin and proceeded quietly on repeat launch.
  5. Credential-free anonymous HTTPS `git clone --recurse-submodules` of `v0.3.1-rc8` populated `website` at `eb25323894966a240c2d4391bfb0be1cffc5bccc` with clean `git status`.
- **Two minor CLI usability observations surfaced to the owner (non-blocking):** (1) `project wrap --help` renders `argparse`'s `usage: ... [--authorize NAME [VALUE ...]] URL` with `URL` after `nargs="+"` `--authorize`, so placing `URL` right after `--authorize` swallows `URL` unless `URL` is placed first (`wrap URL ...`, as the guide shows) or after `--`; (2) when `.devcapsule/devcapsule.toml` already exists, `project wrap` silently ignores checkout/init flags (`--ide`, `--authorize`, `--set`, `--bind`, `--with`, `--name`, `--slug`, `--creator`, `--project-mount`).
- **Intake acknowledged (`2026-12-13-project-management-local-build-inputs.md`, receipt `bca76a82`):** per owner scheduling of 2026-12-13, local build input-skipping moves out of `0.3.1` to the first release after `0.3.1` (`maintenance` leads, coordinating validation and PR rules with `workflow-improvements`); during `0.3.1` bug reconciliation, reconcile local criterion 2 of [`2026-11-10-markdown-only-changes-run-the-python-unit-suite.md`](../../bugs/devcapsule/2026-11-10-markdown-only-changes-run-the-python-unit-suite.md) with this ruling while keeping the hosted route fix and evidence intact.
- Planned next step: continue `0.3.1` release acceptance on the downloaded `v0.3.1-rc8` executable (`SHA-256: 827e53e40ad9701bf110ffa2a419d10969bf53c13908c401afb8be31b576e1c9`), reconcile [`2026-11-10-markdown-only-changes-run-the-python-unit-suite.md`](../../bugs/devcapsule/2026-11-10-markdown-only-changes-run-the-python-unit-suite.md) with the 2026-12-13 successor ruling, and resolve the remaining items in [the release overview](../../releases/v0.3.1/README.md).


## RC8 preflight — 2026-12-13

On `release-0.3.1` at `4a52d1b661d94034b0cd35539c0610d037c4737e`, after the owner merged [PR #96](https://github.com/mycodespace-ai/devcapsule/pull/96), [PR #98](https://github.com/mycodespace-ai/devcapsule/pull/98), [PR #103](https://github.com/mycodespace-ai/devcapsule/pull/103), and [PR #104](https://github.com/mycodespace-ai/devcapsule/pull/104) (reviewed in [PR #105](https://github.com/mycodespace-ai/devcapsule/pull/105)) and directed preparing `v0.3.1-rc8` and testing `project wrap` and Git submodules in real life with the RC8 executable.

- **Owner decisions recorded:** (1) test `project wrap` and nested Git submodules in real life using the downloaded `v0.3.1-rc8` executable rather than adding a pre-RC8 test PR; (2) nested Git submodules are orthogonal to IDE surfaces; (3) work in this checkout on `release-0.3.1`, keeping the pre-existing unstaged `.devcapsule/devcapsule.linux-amd64.lock` edit and untracked `spike-test` untouched.
- **Synchronization:** do not merge `main` into `release-0.3.1` (`WORKFLOW.md` topic 11.2 rule 8); `WORKFLOW.md` on `origin/main` (`74f17355`) differs only in its `0.3.2.dev0` version stamp. `0` waiting mail; `15` open `maintenance` bug records on `origin/main` reviewed at session start.
- **Submodule link verification:** `git submodule status` on `4a52d1b6` reports clean `eb25323894966a240c2d4391bfb0be1cffc5bccc website`, and GitHub's contents API resolves `website` on `4a52d1b6` as `type: submodule` pointing to `https://github.com/mycodespace-ai/devcapsule-website/tree/eb25323894966a240c2d4391bfb0be1cffc5bccc`.
- **Pre-candidate integration:** `nox -s integration` (with `DEVCAPSULE_NESTED_USER` unset) passed on `4a52d1b661d94034b0cd35539c0610d037c4737e`: **`638 passed, 18 skipped in 202.25s`**, including live Docker `test_all_supported_components_instantiate_live_capsule`, `test_wrap.py` (26), `test_nested_git.py` (38), `test_ci_workflow.py` (79), and `test_project_config_cli.py` (81). Recorded in [test-runs.json](../../releases/v0.3.1/test-runs.json), [the release overview](../../releases/v0.3.1/README.md), and [changelog.md](../../releases/v0.3.1/changelog.md).
- **Full gate on the preflight tree:** `nox -s build` passed: `3,853 passed, 680 deselected, 1 xfailed, 1 xpassed` in `98.56s`; `mypy` clean over `401` source files and `9` web console files; `0` convention breaches; `config_syntax_diagram.py --check` clean; CLI and `devcapsule-local.pex` smoke passed; documentation contract passed across `250` pages; web console `511 passed`.
- **Main propagation check:** `git merge-tree` against `origin/main` (`74f17355`) shows mechanical conflicts only (`devcapsule-src/tests/integration/test_ci_workflow.py` from `a080b05a` vs PR #104, `engineering-docs/development/review-partner-loop.md` table rows from PR #101 vs PR #104, and adjacent status entries in this file from PRs #100/#101), while `.github/workflows/website.yml` auto-merges cleanly.
- **Awaiting the human:** merge of [PR #107](https://github.com/mycodespace-ai/devcapsule/pull/107) (`4PR-12-release-0.3.1`) into `main`.
- Planned next step: after `4PR-12-release-0.3.1` merges into `main`, fetch `origin/main`, verify `scripts/release-protocol.py v0.3.1-rc8`, tag `4a52d1b661d94034b0cd35539c0610d037c4737e` as `v0.3.1-rc8`, push the tag, download and checksum-verify `devcapsule.pex`, and run real-life `project wrap` and nested Git submodule tests with the downloaded `v0.3.1-rc8` executable.


## Blog entry on the grammar of `project config`, with Pair Review — 2026-12-13

On `ws-maintenance/blog-config-grammar`, from `main` at `9f986636`. The owner asked for a blog entry reviewing PRs #92 to #98 and its publication against `main`.

- **Delivered:** `engineering-docs/blog/2026-12-13-one-grammar-instead-of-seven.md`, in [PR #101](https://github.com/mycodespace-ai/devcapsule/pull/101). The owner reviewed the draft and released it; `draft: true` is removed.
- **Pair Review, PR101.1:** Antigravity with Gemini 4 Carbon (`gemini-4-carbon-high`, high effort), on the owner's direction, for clarity and for language that does not read as model output. Delivered [PR #102](https://github.com/mycodespace-ai/devcapsule/pull/102) in 13 minutes. Accepted at `c97d1d15` without a round. The reviewer found one error of the draft: the 14-test removal `7a92a61c` shipped in #96, not #98. The implementor corrected three overstatements of the review after the merge.
- **Second check, at the owner's request:** Claude Code with Claude Fable 5.2 compared the entry with the sources and edited its language. Corrected: the 211 s integration run belongs to the gate after review #93, not to slice 1 before review; the lede's "roughly 170 integration tests" had no source; no record says that the owner directed #98 or the 14-test commit to go without review; the note proposed `Lit`, not `Flag`; the console's scope check and the diagram read `CONFIG` only; five of the seven places read the grammar, not all seven. Added the `authorize ACCESS none --recommended` change to the list for users.
- **Proposals not implemented, from PR #102:** embed the syntax diagram next to the `_IDE` example; show one `config ide --help` block with its `forms:` section.
- **Awaiting the human:** the merge of PR #101 into `main`.


## Components: our promise to the developer, and what stands behind it — 2026-12-10

On `ws-maintenance/compatibility-feed-note`. The draft of 2026-12-09 about the feed's hosting became [a decision in two parts](2026-12-09-decision-components-promise-and-published-information.md) in the session with the owner. Part 1 starts from what the user is promised. Its section 2 lists the owner's twelve rulings; the details around them were written by the author on the owner's instruction to finish the specification, and stand until the owner changes them.

- **Owner, on components:** a component is software that helps a developer in their codebase, that DevCapsule knows how to install and that works in a capsule; it unpacks into a directory or is a single file, with no system package installer; each definition carries a minimal check command, run in our lab across the base and the components, with an agent-driven effort for IDEs and no regression suite for anything; users report problems through a command that prepares a GitHub report, a backend validates them and the validated ones are distributed; we distribute security advisories; a tool with no identifiable source of security data is not a public component, though a team may keep it privately; base images and images built on demand carry a standard bill of materials; upgrading an environment is trivial by 1.0; by 1.0 a team keeps its own information base on its components.
- **Owner, on the address:** the feed's home is the organization's Pages site: the website repository becomes `mycodespace-ai/mycodespace-ai.github.io` and a repository `mycodespace-ai/status` serves the feed at the address the launchers already ask, so `FEED_URL` and the executable do not change; 0.3.1 ships without waiting for the live feed, and its notes say so; 0.3.0 keeps a `compatibility-v1.json` at the address it asks, so `ccozianu/devcapsule` is not archived; the website's promotion rule needs no exception.
- **Checked, 2026-12-09:** the address still returns 404; the host can serve no redirect; the earlier repository's schedule still refreshes the feed 0.3.0 reads; this repository's feed branch is current but generated at irregular hours, with no commit on 2026-12-01, cause unknown.
- **Open:** the signed published file that names software to fetch, which upgrading on the day of a security notice requires; whether our lab may run the tools with per-user terms; the standard for the bill of materials; an ARM machine for the lab; who validates reports; for the address, the owner's confirmation of the push with a deploy key and of the rename's order.
- **Not done:** nothing is implemented. No workflow, test, requirement, user document or repository is changed. Nothing of Part 1 enters 0.3.1.
- Planned next step: a decision record under `engineering-docs/decisions/product/` for Part 1 and its mail to `project-management`; the audit of the 14 components against the entry rules; for Part 2, the `component-status.yml` slice and the mail to `website` once the owner confirms the mechanism.
## Grammar of `project config` as data, slice 3 — 2026-12-09

On `ws-maintenance/config-grammar-advanced`, from `ws-maintenance/config-grammar`. The owner's ruling of 2026-12-09: "let's finish project config, it should all be folded into ebnf". The owner merged [PR #92](https://github.com/mycodespace-ai/devcapsule/pull/92), slices 1 and 2, into `release-0.3.1` at `3329b410` at 08:16 UTC, while this slice was in review; [PR #96](https://github.com/mycodespace-ai/devcapsule/pull/96) now targets `release-0.3.1`.

- **Added:** `config_grammar.ADVANCED`, a second grammar value with the root of `CONFIG`: 13 advanced commands (`env set`, `env unset`, `env list`, `env add`, `env remove`, `docker-args set`, `docker-args list`, `docker-args clear`, `approve`, `trust list`, `console list`, `console apply`, `console discard`), 7 earlier spellings (`omit`, `restore`, `unbind`, `require`, `offer`, `drop`, `recommend`) and the recovery command `capabilities`. The 21 command classes lose their `argparse` declarations. `config --help --advanced` is computed from it.
- **Added to `cli_grammar`:** `Rest`, a standalone `--` and the tokens after it taken as they are, which `docker-args set` uses; `former_options`, the options that only a refusal names, read as flags so that a retired option gets its sentence. `GrammarCommand.syntax` names a command under a group.
- **Unchanged:** `CONFIG`, the committed DOT and SVG, the console channel's constants.
- **Behavior changes, for the owner:** (1) `config --help --advanced` lists the advanced commands one row per use, 16 rows, where it had six compact rows. (2) The `--help` page of each converted command is the grammar's page. (3) A repeated option is refused on these commands too. (4) Five run-time refusals are refusals of the grammar: the same sentence and exit status 2, followed by the usage line, given before the project is read. (5) `env add` without a NAME and without a scope gives the scope sentence. (6) `docker-args set WORD -- OPTIONS` says that the arguments fit no form. (7) From the review: `require`, `offer` and `drop` with `env NAME --unverified` are refused; the flag was accepted and ignored.
- **Pair Review, PR96.1:** Antigravity with Gemini 4 Carbon (`gemini-4-carbon-high`) ran from 08:07 to 08:37 UTC and delivered [PR #97](https://github.com/mycodespace-ai/devcapsule/pull/97). Accepted at `1c0dd4ba` without a round, merged at `85b06045`. The reviewer compared the 21 removed `configure` methods with the grammar and found them equivalent beyond the listed changes. It fixed two defects of `Rest` under `Opt` (the usage line showed it as required; a bare `--` passed as an absent rest), one defect of the author's check in `make_context` (a companion option hid the retired option's sentence), and the ignored `--unverified`. Each of the eight mutations of the brief had a failing test.
- **Evidence, merged branch:** `nox -s build` passed: 3,786 unit passes, 621 deselected, 1 xfailed, 1 xpassed; mypy 391 files and 9 web console files; 0 convention breaches; web console 511. `nox -s integration` with Graphviz 14.1.2 on `PATH`: 587 passed, 10 skipped in 177.21s.
- **Tests removed after the review, owner direction "go for it":** 14 cases of `tests/integration/test_project_config_cli.py` started the program only to read what the grammar decides: the two group help pages, the help of `env add`, `env add` without a scope, three advanced refusals, and seven of the ten cases of an option outside its purpose. The unit tests of the grammar assert the same sentences. Four unit cases replace what had no unit proof: `--because=`, a repeated option on `forget`, the group's help sections taken from `CONFIG` and `ADVANCED`, and the help of `env add`. Eight refusals stay as program starts, because code outside the grammar decides them: three of `--unverified` on `require|offer|drop env`, the retired `capabilities` option beside `--preview`, `--advanced` without `--help`, and three that the command gives when it reads the project. Evidence: the integration file 81 passed in 51.91s; `nox -s build` passed. This commit had no Pair Review.
- **Proposals not implemented, from PR #97:** one `Grammar` value with a visibility on its sections in place of `CONFIG` and `ADVANCED`; repeatable options, carrier options of two or three tokens and suppressed help in `cli_grammar`, which `project run` needs; refurbish `tests/test_project.py` so that the test of the command tree can move to `tests/unit/devcapsule/commands/test_project.py`.
- **Awaiting the human:** the merge of PR #96 into `release-0.3.1`; the ruling on the behavior changes above and on the two of slice 1; severity and target of the bug of 2026-12-09.
- **Unresolved:** the retired commands are outside the grammar by design: they take any command line. Every command outside `project config` keeps `argparse`; `project run` needs the extensions named above. The test of the command tree stands in `test_config_grammar.py`.
- Planned next step: after the owner's merge of PR #96, the next candidate, `v0.3.1-rc8`, by the procedure of RC7.


## Grammar of `project config` as data, slice 2 — 2026-12-09

On `ws-maintenance/config-grammar-props`, from `ws-maintenance/config-grammar` after its review. The owner's ruling: once the new approach passes the earlier tests, a second pull request removes them, with its own review.

- **Removed:** from `tests/integration/test_config_syntax_diagram_script.py`, the five cross-checks of the drawing with the command line, among them the 78 program starts of `test_drawn_command_runs_with_the_indicated_file_effect`. Four tests of `test_project_config_cli.py` that started the program to read one refusal sentence became parameters of `test_an_option_outside_its_purpose_writes_nothing`.
- **Moved:** the interactive confirmation test, to `test_project_config_cli.py`.
- **Changed:** `scripts/config_syntax_diagram.py` draws from the grammar's values; its string synopses and their re-parsing are gone; 387 lines became 315. The DOT text is unchanged. Its unit tests are rewritten on grammar values, with five new tests of `diagram`.
- **Evidence:** `nox -s build` passed: 3,717 unit passes, 608 deselected, 1 xfailed, 1 xpassed; mypy clean; 0 convention breaches; web console 511. `nox -s integration` with Graphviz 14.1.2 on `PATH`: 574 passed, 10 skipped in 165.52s. Before slice 2 the session ran 653 passed, 17 skipped in 211.28s without Graphviz.
- **Pair Review, PR94.1:** Antigravity with Gemini 4 Carbon (`gemini-4-carbon-high`) ran from 01:07 to 01:44 UTC and delivered [PR #95](https://github.com/mycodespace-ai/devcapsule/pull/95). Accepted at `388e6894` without a round, merged at `6be27cb8`; [PR #94](https://github.com/mycodespace-ai/devcapsule/pull/94) then merged into `ws-maintenance/config-grammar` at `79ba77bb`. The reviewer applied seven mutations and named the failing test of each. Three had none after the removal: a command dropped from the group help, `forget` ignoring `--preview`, an unscoped `set` that also wrote the project's files. Each has a test now. The reviewer also made the script read the expression itself (`_steps`), so the project's color comes from `Scoped` and not from a flag's name; the DOT text is unchanged.
- **Gate on the merged slice 1 branch, both slices:** `nox -s build` passed: 3,720 unit passes, 612 deselected, 1 xfailed, 1 xpassed; mypy 391 files and 9 web console files; 0 convention breaches; 250 contract pages; web console 511. `nox -s integration` with Graphviz 14.1.2 on `PATH`: 578 passed, 10 skipped in 169.28s.
- **Proposals not implemented, from PR #95:** derive the expected alternative sets of the Graphviz test from `CONFIG`; read SVG text through `itertext()`.
- **Awaiting the human:** the merge of [PR #92](https://github.com/mycodespace-ai/devcapsule/pull/92) into `release-0.3.1`, which carries both slices; the ruling on the two behavior changes of slice 1; severity and target of the bug of 2026-12-09.
- **Unresolved:** the advanced commands, the earlier spellings and the hidden commands keep `argparse`. The discovery templates of `choices.py`, the remedies of `listing.py` and the error hints of `project.py` and `owner_commands.py` are written by hand; only the first is parsed by a test. The web console keeps its own classifier, held by its contract tests. `_steps` in the script and `tokens` in `cli_grammar` both compute a token's text.
- **Deliberately not preserved:** the scratch conda environment with Graphviz and the reviewers' event logs, in the session scratchpad. The review worktree `~/worktrees/maintenance-review` stays, on the merged branch `ws-maintenance/config-grammar-props-review`.
- Planned next step: after the owner's merge of PR #92, the next candidate, `v0.3.1-rc8`, by the procedure of RC7.

## Grammar of `project config` as data, slice 1 — 2026-12-09

On `ws-maintenance/config-grammar`, from `release-0.3.1`. The owner's direction and rulings are in the section of 2026-12-08 below.

- **Built:** `devcapsule/cli_grammar.py`, the typed grammar, its parser and its texts; `devcapsule/configuration/config_grammar.py`, the eleven ordinary commands; `GrammarCommand` in the framework. `show`, `check`, `set`, `forget`, `ide`, `add`, `remove`, `use`, `authorize`, `deny` and `bind` have no `argparse` declaration and no option guard in `run`. The group's help, the leaf help, the console channel's scope constants and the diagram's `SYNTAX` are read from the grammar.
- **Evidence:** the committed DOT and SVG are unchanged, `config_syntax_diagram.py --check` passes. The earlier tests pass unchanged: 321 passed, 7 skipped in the five integration files of the command line and the diagram. `nox -s build`: 3,672 unit passes, 694 deselected, 1 xfailed, 1 xpassed; mypy 391 files; 0 convention breaches; 250 contract pages; web console 511. The gate ran with `DEVCAPSULE_NESTED_USER` removed, see the bug below.
- **Not converted:** the advanced commands, the earlier spellings and the hidden commands keep `argparse`. The discovery templates of `choices.py` stay written by hand; a unit test parses each with the grammar. The web console keeps its classifier; its contract tests compare it with the launcher's.
- **Behavior a user can meet:** in the changelog entry of this slice.
- **Filed:** [the nested-user request stays in the session's environment](../../bugs/devcapsule/2026-12-09-nested-user-variable-stays-in-the-session-environment.md), met when the unit suite failed in the RC7 capsule. Not fixed in this slice. Severity and target are the owner's.
- **Assumption:** the owner named "gpt-6 carbon" as the reviewer. Maintenance took Antigravity with Gemini 4 Carbon at high effort, the pair of PR #90 and the author of the design note's analysis.
- **Pair Review, PR92.1:** Antigravity with Gemini 4 Carbon (`gemini-4-carbon-high`) ran from 00:17 to 00:46 UTC on 2026-12-09 and delivered [PR #93](https://github.com/mycodespace-ai/devcapsule/pull/93). Accepted at `a194e459` without a round, merged at `6b74de3f`. The reviewer made a repeated option a refusal, gave the word test one definition with `argparse`'s negative numbers, corrected two `authorize` refusals, made the default `outside` name the offending word of a repeated position, replaced class state in a test with a value, and brought the new modules to full statement coverage. It found one loss of function the implementor had missed: `authorize ACCESS none --recommended` cleared a recommendation at the base and is now refused. The implementor kept the refusal and added the pointer to `forget NAME --recommended` (`f-up` commit after the merge).
- **Gate on the merged branch:** `nox -s build` passed: 3,721 unit passes, 694 deselected, 1 xfailed, 1 xpassed; mypy 391 files and 9 web console files; 0 convention breaches; 250 contract pages; web console 511. `nox -s integration` passed: 653 passed, 17 skipped. With Graphviz 14.1.2 from a scratch conda environment on `PATH`, `test_config_syntax_diagram_script.py` passed 102 with no skip.
- **For the owner's ruling:** a repeated option is refused, where the base took it; `authorize ACCESS none --recommended` is refused, where the base cleared the recommendation.
- Planned next step: slice 2 on `ws-maintenance/config-grammar-props`, from this branch: remove the tests the structure makes redundant, draw the diagram from the grammar's values, with its own review.

## Owner direction: the `project config` grammar becomes data, in 0.3.1 — 2026-12-08

The owner confirmed `v0.3.1-rc7` from inside a capsule launched with it on the rootless host: the session is the host user and Claude Code accepts its seeded mode. The owner then stated that the session runs in the terminal of PyCharm launched with RC7 and that the bugs are fixed; both bug records of 2026-12-07 are closed.

- **Decision, the owner's:** 0.3.1 ships an experiment. The grammar of `devcapsule project config` is written once as typed data, and the parser, the help, the discovery templates, the scope classification and the syntax diagram are derived from it. Basis: [the design note](../../design-notes/devcapsule/2026-12-07-cli-grammar-as-data-and-test-synthesis.md), moved from the repository root at the owner's direction, with a verification note.
- **Owner's rulings, same day:** implement the parsing from the grammar in full; the earlier tests stay as props until the new approach passes them all, then a second review removes them; Pair Review with the Carbon reviewer.
- **Unresolved:** how the web console's classifier, which does not import `devcapsule`, receives the grammar.
- Planned next step: slice branch `ws-maintenance/config-grammar` from `release-0.3.1`.

## RC7 published — 2026-12-08

The owner merged [PR #91](https://github.com/mycodespace-ai/devcapsule/pull/91) into `main` at `906f0123`. Maintenance verified `origin/main` ancestry and `release-protocol.py` (no unintegrated commits, `main` stays at `0.3.2.dev0`), tagged `702dc6a2d0eef6e7f91c3cb4c47a616182e68a73` as `v0.3.1-rc7`, and pushed the tag.

- [Publication run 48046509197](https://github.com/mycodespace-ai/devcapsule/actions/runs/48046509197) succeeded (3,604 hosted unit passes; `652 passed, 17 skipped, 1 deselected` hosted packaging integration) and published [prerelease `v0.3.1-rc7`](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc7).
- Downloaded into `/home/devcapsule/.cache/devcapsule-releases/v0.3.1-rc7`: `devcapsule.pex`, SHA-256 `f029abab96d9a36f3438c207e48864a3347531b16c1bacdd3c60eb25c3010b2c`; checksum, manifest and `version --json` agree.
- **Awaiting the human:** a launch of the downloaded executable on the rootless host, with `--ide xfce4-terminal` and with PyCharm. On a pass, close the two bug records of 2026-12-07.
- Planned next step: release acceptance on the downloaded `v0.3.1-rc7` executable and the remaining 0.3.1 items in [the release overview](../../releases/v0.3.1/README.md).

## RC7 preflight — 2026-12-08

At the owner's direction, "a new release candidate, with this fix", after the owner merged [PR #89](https://github.com/mycodespace-ai/devcapsule/pull/89) into `release-0.3.1` at `702dc6a2`.

- `nox -s integration` on `702dc6a2`: `644 passed, 26 skipped in 208.62s`, recorded in [test-runs.json](../../releases/v0.3.1/test-runs.json).
- `4PR-10-release-0.3.1` created at the release tip for the merge into `main`; `git merge-tree` against `origin/main` (`93a05cbe`) reports no conflict.
- **Awaiting the human:** the merge of that pull request.
- Planned next step, done the same day (see *RC7 published*): after the merge, run `scripts/release-protocol.py v0.3.1-rc7`, tag `702dc6a2d0eef6e7f91c3cb4c47a616182e68a73` as `v0.3.1-rc7`, push the tag, watch the candidate workflow, download and verify the executable, and record the hosted run with the checksum.
- Unverified: a launch of the merged code on a rootless host, PyCharm included. The owner tests it on the downloaded RC7.

## Files-page video bug closed — 2026-12-07

On `release-0.3.1` at `bdbff294`, after the owner merged [PR #88](https://github.com/mycodespace-ai/devcapsule/pull/88) (the records of 2026-12-05).

- Closed [the Files-page video bug](../../bugs/devcapsule/2026-11-10-console-video-opened-from-files-does-not-play.md) at the owner's direction: the owner verified with the published `v0.3.1-rc6` executable that a video file opened from the Files page plays. The record says which close criteria the report did not itemize.
- [The bug table](../../releases/v0.3.1/bugs.md) and [the release overview](../../releases/v0.3.1/README.md) now count nine closed and four unresolved of thirteen.
- Mailed `project-management` the item `2026-12-07-maintenance-files-page-renders-html.md` (coordination `81a386ba`) at the owner's direction: a proposed backlog entry, priority `wanted`, that the Files page lets the user view an HTML file rendered. Today the raw route serves HTML as plain text by design, which the owner met on `website/_site/docs/index.html` with `v0.3.1-rc6`. It is a backlog entry and not a bug: the documentation's Files bullet does not promise HTML.
- Filed [Under rootless Docker the capsule runs as root, and the seeded Claude Code default then stops Claude Code from starting](../../bugs/devcapsule/2026-12-07-rootless-docker-capsule-root-breaks-claude-code-default.md) on the owner's report from this capsule: owner `maintenance`, no release target, severity unrated. The launcher restores a deleted seed key at every launch, as documented, and Claude Code refuses the seeded bypass mode for root. The refusal itself was not reproduced by the agent.
- Filed and fixed: [A terminal launch mounts PyCharm's state directories and is refused by PyCharm's configuration lock](../../bugs/devcapsule/2026-12-07-terminal-surface-uses-pycharm-state-and-lock.md). The owner met it launching the terminal beside this capsule's PyCharm.
- Fixed the rootless bug above on `ws-maintenance/rootless-nested-user`, from `release-0.3.1` at `bdbff294`: on a rootless daemon without development sudo, the capsule's entrypoint enters a nested user namespace, so the session runs under the host user's IDs and not as root. It began as a spike behind a host variable; the owner launched the spike's executable on the host with the terminal surface and reported that everything tried worked, Claude Code in its seeded mode included. The delivered change has no variable. The bug record carries the design, the experiments, what is unverified and the known limits.
- Judgments taken, for the owner: both new bugs are targeted at `0.3.1` because the fix is offered to the release branch; development sudo and the recursive successor keep the root session; the capsule gains `SETFCAP` and `SYS_ADMIN` on a rootless daemon, where a custom seccomp profile would be narrower; no decision record was written for the change of the capsule's identity on rootless daemons.
- Pair Review of the branch is the owner's direction: review partner Antigravity, Gemini 4 Carbon at high effort. Rounds and outcome are recorded below when they settle.
- Planned next step: finish the Pair Review and hand the pull request to the owner; then release acceptance on the downloaded `v0.3.1-rc6` executable.

## Release records reconciled — 2026-12-05

At the owner's direction, on `release-0.3.1` at `67121fef`, records only.

- Filed [`workflow brief` cannot select the workstream on a release branch](../../bugs/devcapsule/2026-12-05-workflow-brief-fails-on-release-branch.md): owner `workflow-improvements`, target `0.3.1` by the owner's ruling, severity unrated. Sessions on this branch run `workflow brief --workstream maintenance` until it is fixed. Inside the dogfood capsule the command is `devcapsule0`.
- Filed [The workflow says nothing about gitlinks, and no tooling keeps one consistent](../../bugs/devcapsule/2026-12-05-workflow-is-silent-on-gitlinks.md): owner `workflow-improvements`, no release target, severity unrated. The standing `website` diff in this checkout is a stale local checkout at `3de4a110`, five commits behind the pin `eb253238`; the pin is the same on `release-0.3.1` and `origin/main` and is the tip of the website repository's `main`.
- Closed [the recursive Docker group zero bug](../../bugs/devcapsule/2026-11-18-recursive-dry-run-rejects-docker-group-zero.md): `origin/main` (`93a05cbe`) contains the fix `e9d6301a`, and the 12 integration cases in `tests/integration/test_recursive_orchestrator.py` passed on this tip.
- Reconciled [the bug table](../../releases/v0.3.1/bugs.md) to thirteen records, eight closed and five unresolved, and gave [the release overview](../../releases/v0.3.1/README.md) a current remaining-work list that replaces the table of 2026-11-17.
- Corrected *Planned Next Step* below, which still named the RC4 download.
- Not done, and why: the `workflow brief` fix belongs to `workflow-improvements`; the blocking project configuration refresh is a host-only write; the Files-page video check needs Chrome on a shipped executable; the two rulings are the owner's.
- Planned next step: unchanged, release acceptance on the downloaded `v0.3.1-rc6` executable.

## RC6 published — 2026-12-03

[PR #87](https://github.com/mycodespace-ai/devcapsule/pull/87) (`4PR-9-release-0.3.1`) merged into `main` at `93a05cbe`. Maintenance verified `origin/main` ancestry and `release-protocol.py` (`0` unintegrated commits, `main` preserved at `0.3.2.dev0`), tagged `12ed099cc02d45fcd895252ef28b24d523d5917f` as `v0.3.1-rc6`, and pushed the tag.

- [Publication run 47110839042](https://github.com/mycodespace-ai/devcapsule/actions/runs/47110839042) succeeded in `8m7s` (`3,562` hosted unit passes; `652 passed, 17 skipped, 1 deselected` hosted packaging integration passes) and published [prerelease `v0.3.1-rc6`](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc6).
- Downloaded public `devcapsule.pex` (`SHA-256: 792e87bf8988709742f2ceba870f9d4dcf0c8827b7a09dc857fd7da9f255df3b`), verified checksum, manifest, and `version --json` (`0.3.1rc6` / `v0.3.1-rc6`).
- With an empty `DEVCAPSULE_CONFIG_HOME`, the downloaded `v0.3.1-rc6` executable verified `project config --help`, `config show --choices network`, `config add graphviz --offered`, `config set memory 6G --recommended`, and `config forget memory --recommended`.
- Planned next step: continue release acceptance on the downloaded `v0.3.1-rc6` executable (`SHA-256: 792e87bf8988709742f2ceba870f9d4dcf0c8827b7a09dc857fd7da9f255df3b`) and resolve the remaining `0.3.1` items in [the release overview](../../releases/v0.3.1/README.md).

## RC6 preflight and main propagation — 2026-12-03

The owner merged [PR #84](https://github.com/mycodespace-ai/devcapsule/pull/84) (`ws-maintenance/config-cli`, reviewed in [PR #85](https://github.com/mycodespace-ai/devcapsule/pull/85) and [PR #86](https://github.com/mycodespace-ai/devcapsule/pull/86)) into `release-0.3.1` at `12ed099cc02d45fcd895252ef28b24d523d5917f` and directed starting the next release candidate (`v0.3.1-rc6`).

- Do not merge `main` onto `release-0.3.1` (`WORKFLOW.md` topic 11.2 rule 8); `0` waiting mail; `17` standing open `maintenance` bug records on `origin/main` reviewed at session start.
- Pre-candidate `nox -s integration` passed on `12ed099cc02d45fcd895252ef28b24d523d5917f`: **`644 passed, 26 skipped in 249.00s`**, including `test_project_config_cli.py` (78 cases), `test_config_syntax_diagram_script.py` (95 CLI grammar checks; 7 `dot` cases skipped where host Graphviz is absent), and `test_all_supported_components_instantiate_live_capsule` (live Docker Xfce Terminal, Graphviz `16.1.1`, Antigravity CLI `1.5.20`, .NET SDK `11.0.100`, and Playwright). Recorded in [test-runs.json](../../releases/v0.3.1/test-runs.json), [release overview](../../releases/v0.3.1/README.md), and [changelog.md](../../releases/v0.3.1/changelog.md).
- Throwaway branch `4PR-9-release-0.3.1` at `release-0.3.1`'s tip merges cleanly into `origin/main` (`6377f785`) with zero conflicts and zero reconciliation commits (Release Policy rule 8), keeping `main` at `0.3.2.dev0`.
- Planned next step: after the owner merges `4PR-9-release-0.3.1` into `main`, fetch `origin/main`, verify ancestry and `release-protocol.py` (`0` unintegrated commits), tag `12ed099cc02d45fcd895252ef28b24d523d5917f` as `v0.3.1-rc6`, push the tag, and verify the published `v0.3.1-rc6` assets.

## The `project config` command line — 2026-12-02

Owner instruction of 2026-12-02: make `devcapsule project config` easy to
read for three tasks: a setting, a host access with its security
implications, and software for the checkout, as a requirement and as an
offer. The owner directed the implementor to decide the grammar with Codex
GPT-6.2 Astra, and named Codex as the Pair Review partner. The slice is on
`ws-maintenance/config-cli`, forked from `release-0.3.1` at `b62ffdeb`.
[The slice record](2026-12-02-project-config-command-line.md) holds the
grammar, the mapping, the decisions and the judgments for the owner.

- The design consultation ran read-only in the review worktree. Its
  [brief](evidence/2026-12-02-config-cli/design-consult-brief.md) and
  [report](evidence/2026-12-02-config-cli/design-consult-report.md) are
  kept. The report moved consent back to its own verb, discovery to
  `show --choices`, and the scope words to `--required`, `--offered` and
  `--recommended`.
- The help of `config` is grouped by purpose: 11 ordinary commands, from 22
  in alphabetical order. `--help --advanced` adds five commands and the
  seven earlier spellings with their replacements.
- `forget` removes an answer of any kind. `add` and `remove` change
  software. `--required`, `--offered` and `--recommended` on the same
  commands replace `require`, `offer`, `drop` and `recommend`.
- The console channel refuses a request that would edit the project's
  shared files, whatever its verb, and does not run one kept before the
  upgrade.
- Synchronization: `main` differs from the release in the version stamp,
  one CI test and `docs/versions.yaml`. The release ref is not
  synchronized. The slice keeps the release baseline.
- The owner's two `.devcapsule` edits and the `website` gitlink are left
  out of every commit.
- [PR #84](https://github.com/mycodespace-ai/devcapsule/pull/84) into
  `release-0.3.1`, opened at `f05b1eac`. Gate passed: `3544 passed, 567
  deselected, 1 xfailed, 1 xpassed`, 0 convention breaches, executable
  built and smoked, documentation contract on 250 pages, web console
  `498 passed`. Local command-line integration: `292 passed`, 53 of them
  new. The web console session first failed two launcher-contract tests;
  the last commit names the earlier verbs apart on both sides.
- Pair Review, round 0: Codex GPT-6.2 Astra reviewed PR #84 at `676b9081`
  and opened [PR #85](https://github.com/mycodespace-ai/devcapsule/pull/85).
  The implementor read its diff, ran its tests in the review worktree
  (`211` focused unit, `317` integration, 0 breaches) and ran the reviewed
  discovery inside a running capsule. Accepted at `f8506fa6` without a
  round; the
  [assessment](https://github.com/mycodespace-ai/devcapsule/pull/85#pullrequestreview-6144016338)
  is on the pull request. Merged at `a1a8acba`. The slice record lists
  what the review changed.
- Gate on the merged branch `a1a8acba`: passed. `3551 passed, 592
  deselected, 1 xfailed, 1 xpassed`, 0 convention breaches, `mypy` over
  384 files, executable built and smoked, documentation contract on 250
  pages, web console `511 passed`. Local command-line integration:
  `317 passed`. No Docker-marked or end-to-end test ran, and no capsule
  was launched.
- The syntax diagram, an owner instruction of 2026-12-02 after the Pair
  Review settled: "use graphviz to generate a syntax diagram for the new
  config options, and also generate a .svg file with the rendered dot".
  `devcapsule-src/scripts/config_syntax_diagram.py` holds the grammar of
  the 11 ordinary commands as twenty synopses and writes
  [`project-config-syntax.dot`](../../../docs/reference/project-config-syntax.dot)
  and
  [`project-config-syntax.svg`](../../../docs/reference/project-config-syntax.svg)
  in `docs/reference/`. The command reference shows the image. Project
  scope is orange. The `build` and `tests` sessions check that both files
  are what the grammar gives. The slice record has the section and its
  judgments.
- Pair Review of the diagram: Codex GPT-6.2 Astra reviewed it at
  `2516769e` and opened
  [PR #86](https://github.com/mycodespace-ai/devcapsule/pull/86). Round 0
  found that a preview was drawn as a write and that the project's `set`
  and `forget` took any name; it made the rendering whole or absent, and
  moved the comparisons with the program to the integration suite. Its
  drawing was truer and harder to read. The implementor sent it back with
  [a round brief](evidence/2026-12-02-config-cli/review-round-1-diagram.md)
  of eight changes. Round 1 restored one track for each use and orange
  for project scope. Accepted at `895e6319` after one round, merged at
  `e7b65462`. The owner remarked during the round that the task ran long;
  the implementor closed it without a further round.
- Gate on the merged branch `e7b65462`, with the diagram: passed. `3562
  passed, 694 deselected, 1 xfailed, 1 xpassed`, 0 convention breaches,
  `mypy` over 387 files, executable built and smoked, documentation
  contract on 250 pages, web console `511 passed`. The diagram's
  integration file, run locally with Graphviz 16.1.2: `102 passed`; it
  runs the grammar's command lines against the real program. No
  Docker-marked or end-to-end test ran.
- Planned next step: the owner reviews and merges PR #84, or retargets it
  to `main`. After the merge, maintenance propagates it with the next
  `4PR-NNN-release-0.3.1` before a candidate tag, and adds the pre-candidate
  integration run on the new revision to `test-runs.json`.

### Open Threads (`project config` command line — 2026-12-02)

- **Awaiting the human:** the target of the pull request, `release-0.3.1`
  as opened or `main`; and whether the earlier spellings stay accepted
  until their legacy tests are refurbished, which departs from the ruling
  of 2026-11-17. Both are stated in the slice record.
- **Proposals not implemented, the diagram:** a second diagram for the
  advanced commands; tracks generated from the parsers, which do not hold
  the rules of each command's `run`; a freshness check that renders again,
  which needs Graphviz on every checker.
- **Proposals not implemented:** removal of the earlier spellings with the
  fourteen legacy test files that call them; `project init` and `project
  run` aligned with this grammar; `show --choices --json`; a visible
  `recover`. From the review: a top-level `config`, and a separate
  refactor of the host reads and decisions that remain in the command
  entry layers.
- **Unresolved, small:** the refusal of an ambiguous `forget` points to
  `set NAME default` and `unbind NAME`, both earlier spellings. The slice
  that removes them gives `forget` its own way to name the answer.
- **Deliberately not preserved:** the session scratch project under the
  scratchpad, and the Codex JSONL streams of the consultation and the
  review. The review worktree `~/worktrees/maintenance-review` stays, on
  the merged branch `ws-maintenance/config-cli-review`.

## RC5 published — 2026-12-02

[PR #83](https://github.com/mycodespace-ai/devcapsule/pull/83) (`4PR-8-release-0.3.1`) merged into `main` at `6377f785`. Maintenance verified `origin/main` ancestry and `release-protocol.py` (`0` unintegrated commits, `main` preserved at `0.3.2.dev0`), tagged `b0eeb374a2aadbe3deb0e2fecc6059614d1a31ea` as `v0.3.1-rc5`, and pushed the tag.

- [Publication run 46779985363](https://github.com/mycodespace-ai/devcapsule/actions/runs/46779985363) succeeded in `8m36s` (`3,472` hosted unit passes; `479 passed, 10 skipped, 1 deselected` hosted packaging integration passes) and published [prerelease `v0.3.1-rc5`](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc5).
- Downloaded public `devcapsule.pex` (`SHA-256: 3599117c19be673006f40f3dab7474960665dce0ac460436639977c6112bb34f`), verified checksum, manifest, and `version --json` (`0.3.1rc5` / `v0.3.1-rc5`).
- With an empty `DEVCAPSULE_CONFIG_HOME`, the downloaded `v0.3.1-rc5` executable initialized `--profile static-web` (`--profile '?'` listed `static-web`) and acquired all 13 `xfce4-terminal` Ubuntu archive `.deb` packages cleanly to build `devcapsule-local-xfce4-terminal:c6b6f7c74c8439217cd4`. Closed [the blocking Ubuntu archive HTTP 403 bug](../../bugs/devcapsule/2026-12-01-ubuntu-archive-downloads-return-403.md).
- Recorded the owner's post-RC5 next-major-release idea in [`engineering-docs/pile-of-ideas/2026-12-02-debian-base-and-redistributed-package-channel.md`](../../pile-of-ideas/2026-12-02-debian-base-and-redistributed-package-channel.md) (moving the base family from `ubuntu-24.04` to Debian 13 `trixie`, redistributing DFSG-compliant Debian `main` closures from a DevCapsule-controlled channel, and modeling NVIDIA CUDA on `debian13` via user-consented `local-materialization`).
- Planned next step: continue release acceptance on the downloaded `v0.3.1-rc5` executable (`SHA-256: 3599117c19be673006f40f3dab7474960665dce0ac460436639977c6112bb34f`) and resolve the remaining `0.3.1` items in [the release overview](../../releases/v0.3.1/README.md).

### Open Threads (session pause — 2026-12-02)

- **Awaiting the human:** remaining `0.3.1` release rulings and host-side repository manifest/lock refresh listed in [the 0.3.1 release overview](../../releases/v0.3.1/README.md); next-release triage of [`2026-12-02-debian-base-and-redistributed-package-channel.md`](../../pile-of-ideas/2026-12-02-debian-base-and-redistributed-package-channel.md) by `project-management`.
- **Unresolved findings noted for separate catalog triage:** 14 pinned Ubuntu WebKitGTK/GStreamer/libsoup `.deb` URLs in Eclipse's native closure (`eclipse_native_pin.py` and `linux_arm64_pins.py`) return `HTTP 404` on live `archive.ubuntu.com` / `ports.ubuntu.com` due to Ubuntu Noble security package rotation (verified still served with `HTTP 200` on `https://snapshot.ubuntu.com/ubuntu/<TIMESTAMP>/pool/...`).
- **Deliberately not preserved:** temporary clean-cache smoke directories (`/home/devcapsule/.cache/devcapsule-releases/rc5-clean-smoke` and `/var/tmp/rc5i`, removed after verification) and the standing unstaged `website` raw gitlink diff in this checkout.

## RC5 preflight and main propagation — 2026-12-01

The owner merged [PR #82](https://github.com/mycodespace-ai/devcapsule/pull/82) (`ws-maintenance/ubuntu-archive-403`) into `release-0.3.1` at `b0eeb374a2aadbe3deb0e2fecc6059614d1a31ea` (following PR #79 at `c226c47d` and PR #80 at `4e837df4`) and directed cutting `v0.3.1-rc5`.

- Do not merge `main` onto `release-0.3.1` (`WORKFLOW.md` topic 11.2 rule 8); `0` waiting mail.
- Pre-candidate `nox -s integration` passed on `b0eeb374a2aadbe3deb0e2fecc6059614d1a31ea`: **`471 passed, 19 skipped in 144.54s`**, including `test_all_supported_components_instantiate_live_capsule` (live Docker Xfce Terminal, Graphviz `16.1.1`, Antigravity CLI `1.5.20`, .NET SDK `11.0.100`, and Playwright). Recorded in [test-runs.json](../../releases/v0.3.1/test-runs.json), [release overview](../../releases/v0.3.1/README.md), and [changelog.md](../../releases/v0.3.1/changelog.md).
- Throwaway branch `4PR-8-release-0.3.1` at `release-0.3.1`'s tip merges cleanly into `origin/main` (`86008370`) with zero conflicts and zero reconciliation commits (Release Policy rule 8), keeping `main` at `0.3.2.dev0`.
- Planned next step: after the owner merges `4PR-8-release-0.3.1` into `main`, fetch `origin/main`, verify ancestry and `release-protocol.py` candidate gate (`0` unintegrated commits), tag `b0eeb374a2aadbe3deb0e2fecc6059614d1a31ea` as `v0.3.1-rc5`, push the tag, and verify the published `v0.3.1-rc5` assets.

## Ubuntu archive HTTP 403 fix — 2026-12-01

Resumed at owner direction on `ws-maintenance/ubuntu-archive-403` forked from `origin/release-0.3.1` (`4e837df4`, after PR #80 merged; no mainline merge onto the release-targeted fix branch per `WORKFLOW.md` topic 11.2 rule 8; no waiting mail; standing open `maintenance` bug queue scanned at session start: 13 `confirmed`, 1 `fixing`, 2 `fixed`).

- Filed [Ubuntu archive `.deb` artifact downloads fail with `HTTP Error 403: Forbidden`](../../bugs/devcapsule/2026-12-01-ubuntu-archive-downloads-return-403.md) (`status: fixed`, `severity: blocking`, `target: 0.3.1`, `owner: maintenance`) and added its row to [the 0.3.1 bug table](../../releases/v0.3.1/bugs.md) and `index.md`.
- Root cause: `acquire_artifact` in `devcapsule/materialization.py` passed a bare URL string to `urllib.request.urlopen`, sending `User-Agent: Python-urllib/3.12`, which Canonical's CDN on `archive.ubuntu.com` and `ports.ubuntu.com` rejects with `HTTP Error 403: Forbidden`.
- Fix: `acquire_artifact` now wraps `spec.url` in `Request(spec.url, headers={"User-Agent": ARTIFACT_USER_AGENT})` (`ARTIFACT_USER_AGENT = "DevCapsule-artifact-acquisition"`).
- Verification: `test_acquire_artifact_sends_explicit_user_agent_over_http` in `tests/unit/devcapsule/test_materialization.py` (red before fix, green after), full `nox -s build` gate, live `acquire_artifact` SHA-256 verification on `xfce4-terminal` (`amd64` + `arm64`) and `graphviz` `.deb` packages, and HTTP 200 verification across all 180 pinned `xfce4-terminal` and `graphviz` URLs. (Incidental finding recorded in the bug record: 14 pinned Ubuntu WebKitGTK/GStreamer/libsoup `.deb` URLs in Eclipse's native closure now return `404 Not Found` after Ubuntu Noble package rotation.)
- Next step: owner merges the PR into `release-0.3.1`, then propagate to `main` before the next candidate tag.

## RC4 published — 2026-11-28

PR #77 merged at `86008370`. Maintenance verified release ancestry and the exact integration record on remote main, then tagged `b32ab2fa` as `v0.3.1-rc4`. The [publication run](https://github.com/mycodespace-ai/devcapsule/actions/runs/46090756293) passed. The [candidate history](../../releases/v0.3.1/README.md) and [test-run record](../../releases/v0.3.1/test-runs.json) contain the download checksum, identity and successful live SDK verification. The blocking SDK bug is closed.

## RC4 release merge verified — 2026-11-27

The owner merged PR #78 into the release at `b32ab2fad7e56717143c980c05016ccadf66d9c5`. Maintenance validated that exact revision in a clean checkout. The full build passed, including 3,386 unit tests and 474 web-console tests. Integration passed with 460 passed and 13 skipped, including the live all-components Docker case. The [test-run record](../../releases/v0.3.1/test-runs.json) carries the evidence.

[PR #77](https://github.com/mycodespace-ai/devcapsule/pull/77) is the owner’s release-to-main merge. After it merges, fetch canonical main, verify candidate ancestry and the matching test-run record, and tag the release commit above as `v0.3.1-rc4`. Subsequent release records document the run.

## RC4 main integration — 2026-11-27

[Draft PR #77](https://github.com/mycodespace-ai/devcapsule/pull/77) carries release `1c111155` and main `f47c1627` in reconciliation commit `a6269335`. Six documentation conflicts are resolved. The merged tree keeps main’s `0.3.2.dev0`, both workflow stamps, the documentation manifest and all additions from both branches since RC3. The local build passed with 3,380 unit tests, 474 web-console tests, executable smoke checks and the 258-page documentation contract. GitHub reports the PR mergeable. It remains draft pending the SDK correction. Read the PR for live hosted-check status.

## RC4 preflight result — 2026-11-27

The full build passed at `17f31669`, including 3,380 unit tests and 474 web-console tests. Integration had 459 passes, 13 skips and one failure. With the fixture consent corrected, project initialization passed and the pinned .NET SDK archive prevented formation. Component-catalog received the patch and the [blocking bug](../../bugs/devcapsule/2026-11-27-dotnet-sdk-archive-blocks-rc4.md) at coordination `cc15c87befd5`. The scratch change was removed after delivery. RC4 remains untagged.

## RC4 preparation — 2026-11-27

Requirements: R-PRODUCT-006, R-COMPAT-001, R-RUNTIME-001, R-CONSOLE-001.

The remote release tip at the start of preflight was `19e677c7`. PRs #56 and #57 have merged. The last published candidate is RC3 at `918f9fc7`. The [release overview](../../releases/v0.3.1/README.md) records the delta. Keep the release branch on its own history.

Next task: validate the release tip, deliver its fixes and integration evidence to main, verify the owner merge and then tag RC4. Main at `f47c1627` conflicts in six documentation files. On 2026-11-27 the owner authorized one reconciliation commit on the temporary RC4 integration branch as an exception to Release Policy rule 8. Preserve main’s development version and documentation, carry the recorded preflight outcome, and leave the final merge to the owner.

Maintenance acknowledges project-management's November 25 notice. Before final 0.3.1, triage the launcher/base compatibility bug, document the contract and validate enforcement and optional degradation. The filing workstream retains the original bug record until integration.

## Graphviz CI correction and Pair Review — 2026-11-18

The owner rejected the unexplained `push: branches: [main, release-0.3.1]`
trigger and requested a different-engine Pair Review. The correction makes the
native Graphviz Docker workflow manual-only. Comments explain its scope,
network boundary and source-build evidence limit. The developer brief and local
validation commands document this opt-in check. The owner's in-progress YAML
removal was incorporated; the original project configuration and website edits
remain untouched.

Main synchronization stays deferred for this release-targeted slice: the only
workflow difference is the development-version stamp, not a rule change.
Release remains at `5fcd1684`. No release ref is merged, rebased or retagged.
Claude Code `claude-fable-5-2` reviewed all PR56 changes in its own checkout.
[Review PR58](https://github.com/mycodespace-ai/devcapsule/pull/58) was accepted at
`5b39c09b` after one correction round and merged at `9df832f9`. Both detached
turns exited 0 in session `3c7d4449-78ce-4f62-a06f-32056f838b6f`; streaming init
confirmed the model. The implementor read the complete diff, passed 74 focused
cases and [recorded the assessment](https://github.com/mycodespace-ai/devcapsule/pull/58#issuecomment-6971885045).

The review fixes restrictive-umask staging modes, matches ARM pins by version,
derives smoke PATH from component declarations, checks final-image libraries
and licenses, and repairs masked/refusal/composition test coverage. The requested
[round 1](evidence/2026-11-18-graphviz-review/round-1.md) makes the permission test
set umask 077 and restore it, with red-before/green-after evidence. Reviewer gate:
3,433 unit and 474 console passes, clean types/conventions, 26 integration passes;
only docs-contract skipped for its uninitialized website. The implementor's
merged gate passes all checks, including the documentation contract (249 pages):
3,433 unit tests, 474 console tests, types over 368 files, conventions, CLI/PEX
smoke. The merged focused integration command passes all 26 cases.

The manual native workflow passes on both architectures in
[run 44257920433](https://github.com/mycodespace-ai/devcapsule/actions/runs/44257920433),
source `9df832f9`. Six final-image checks and all five renders pass on each
platform as uid/gid 1000:1000, with no network during build or runtime. Reports
in `evidence/graphviz-0.3.1/` now record that source and run. Source in this
checkout matches that tested commit; later changes retain records only.
The review worktree is removed after its clean-state check; its briefs and
outcomes remain committed. No candidate or release acceptance is claimed.
The review brief is [retained here](evidence/2026-11-18-graphviz-review/review-brief.md).
The concurrent pair has since delivered recursive-test fix PR57, accepted by
Antigravity; it awaits owner merge and is outside this checkout's scope.

## Graphviz component delivered in PR56 — 2026-11-18

Requirements: R-TOOLS-001, R-PRODUCT-001, R-CONFIG-001, R-UPGRADE-001.

The owner selected `maintenance-031` after clarifying that Graphviz must be a
selectable component for all capsules. [PR56](https://github.com/mycodespace-ai/devcapsule/pull/56)
targets `release-0.3.1` from `ws-maintenance/graphviz-031`. This branch starts
at release `7ad956d4` and merges CLI PR52 (`3a5aea22`) and documentation PR55
(`5fcd1684`). Only overlapping records needed mechanical reconciliation; the
release's CLI/doc history and Graphviz's record were both retained. No main
merge into a release branch, workflow refresh, tag or publication occurred.

Graphviz 16.1.1 is built offline from checksum-pinned upstream source and Ubuntu
build dependencies, exporting `/opt/graphviz` and its command PATH. GTS supplies
default sfdp triangulation; required runtime libraries and licenses are exported,
build inputs and package-manager changes are not. The matrix is embedded-34.
The freshness backend has a stable-release probe. Native amd64 and arm64
build/render CI passes in Actions run `44207529778`, with durable reports in
`evidence/graphviz-0.3.1/`. Both platforms are admitted without --unverified.

The final local full gate passes: 3,417 unit tests, 474 console tests, types
(368 files), conventions (97 remaining legacy files, 1,277 legacy tests, zero
breaches), CLI/PEX smoke and documentation. Twenty-six focused integration
cases pass; the built PEX initializes a project requiring Graphviz. The required
legacy matrix-test retirement separates synthetic decisions from catalog/file
integration checks. Final code-head hosted checks pass at `0ee93d84`: native rendering run `44209697362` and Python/website run `44209697433`.

Planned next step in this checkout: owner review and merge of PR56 into the
release, then release-driver propagation to main and candidate acceptance.
No product choice or implementation work remains for this component. This does
not waive the remaining 0.3.1 gates or conclude maintenance. The concurrent
pair's `ws-maintenance/recursive-test-fixture` work remains separate.

The original two user configuration files are preserved in stash
`graphviz-031-preserve-project-config`, with hashes and refs in
`.git/graphviz-031-preservation.json`, outside source commits. Their original
bytes were restored and hash-verified after source delivery. The shipped runtime
passes its offline configuration-contract check; host launch permissions and
downloads are not claimed by that check. The website's original branch and
commit remain untouched. The mistaken local Graphviz Conda install and its
37 own command links were removed; neither was used for component validation.
The routing choice is recorded here and in R-TOOLS-001, so its capsule decision
page was retired. No transcript or tokened URL is retained in Git.

Coordination: the tool stores one claim per workstream; the concurrent pair's
claim is released only by the checkout that owns it. Live publication
preserves the other pair's status along with this component handoff. This
limitation was handed to workflow-improvements at coordination `a6fd5bf232ec`
without changing its code. No maintenance mail was waiting at pause.



## Recursive test failure follow-up — 2026-11-18

The owner authorized accepting Docker group 0 and moving the failing checks to
integration. The real socket here has gid 0; namespace gid 0 maps to host gid
1000. The successor launcher already handles rootless identity 0:0. The older
dry-run staging code's blanket positive Docker-group requirement was stale.
A disposable source probe reproduced two failures unchanged and two passes
when only that rejection was removed; no test assertion was skipped.

The fix accepts non-negative integer Docker groups, rejects booleans and
fractional IDs, and uses the existing root group for gid 0 rather than emitting
a duplicate group ID. The separate successor identity and sudo-group contracts
are unchanged. This does not claim rootless identity support for the old dry-run
command: its positive runtime UID/GID guard remains outside this narrow slice.

The whole six-test legacy orchestration file is retired into integration, as
Unit Tests rule 5 requires complete retirement. These checks compose real
packaging metadata, sockets, file staging and cleanup. All six behaviors remain;
the failure tests now require the intended oversized-Xauthority error. Six
parameter cases additionally cover zero, distinct and primary Docker groups,
unique group entries, and invalid IDs. Focused integration: 12 passed.

Branch: `ws-maintenance/recursive-test-fixture`, from release `5fcd1684`.
Main's only workflow difference is its development-version stamp; the touched
source/test files have no main/release difference. Retain the release baseline
under the existing release-fix arrangement.
[PR57](https://github.com/mycodespace-ai/devcapsule/pull/57) targets the release;
the owner merges. No release/main merge, tag or E2E launch is claimed. Full gate passed: 3,409 unit passes, 1 skipped, 239 deselected, 1 xfailed and
1 existing xpassed; mypy 362 files, conventions zero breaches, CLI/PEX smoke,
docs contract and 474 console tests passed. Twelve focused integration cases
passed separately. Antigravity `gemini-4-hydrogen` accepted `9eca39f0` without edits or a round.
Its independent gate passed with the same unit/console counts and 12 integration
passes; docs contract skipped only in its uninitialized website checkout. The
implementor independently passed that check. No review PR or unimplemented
proposal remains. Streaming init confirmed the model; the detached reviewer
exited 0, conversation `586ff691-4744-4b9f-80de-013841edf6be`, under the
[review brief](evidence/2026-11-18-recursive-group/review-brief.md).
[Bug record](../../bugs/devcapsule/2026-11-18-recursive-dry-run-rejects-docker-group-zero.md). The initial gate could not create its
scratch under read-only /opt; use writable scratch, without changing permissions.
Preserve the user's two `.devcapsule` edits. The published Graphviz handoff is
retained verbatim above; this checkout does not change that slice's source/state.


## CLI documentation follow-up — 2026-11-18

[PR55](https://github.com/mycodespace-ai/devcapsule/pull/55) aligns current guides
with the RC4 CLI merged through PR52 at `3a5aea22`, verified by SSH fetch.
It covers the CLI reference, console links, installed recording kits and migration,
bootstrap/wrapper guides and specification, and upcoming release changelog.
Contributor examples now use current configuration, memory, IDE and Docker-argument
commands. Current project/home grammar remains; the broader migration is after 0.3.1.
No production source or tests changed. Both user `.devcapsule` edits are preserved.

Antigravity `gemini-4-hydrogen` accepted `bab6ec85` without edits or a round.
No empty review PR was opened. The implementor posted the assessment on PR55.
The exact model was confirmed in the streaming init event; the detached run exited 0.
Its independent gate repeated 3412 passes and the same three local fixture failures;
its docs contract was skipped because the website checkout is absent.
The existing [bootstrap help mismatch](../../bugs/devcapsule/2026-11-18-bootstrap-help-wrong-default-project.md)
is recorded for maintenance. No documentation finding remains outstanding.

Implementor validation: 93 visible help pages outside a project/capsule, with no
scratch writes; 51 shell blocks parse. Docs contract: 249 pages. Website build:
253 HTML pages and 20,978 local links/assets/anchors passed. Full build passed
version, syntax, mypy (362 files) and conventions. Unit result: 3412 passed,
3 known fixture failures, 1 skipped, 227 deselected, 1 xfailed, 1 xpassed.
Failures are mount-backed scratch in unmountable-staging and two gid-zero
recursive fixtures. No full-gate pass is claimed. Separate smoke, PEX,
docs-contract and webconsole passed (474 console tests, types over 9 files).
Focused CLI integration: 32 passed. No native discovery/playback or release
acceptance is established. Hosted source-commit website and Python jobs pass;
reverify final-head checks before merge. Final pre-push unit validation repeats
the same counts and failures; final docs contract and website build pass.

Synchronization remains deferred for this RC4 follow-up: main's workflow rules
are identical, only its development-version stamp differs. The slice stays on
`ws-maintenance/cli-docs` from release `3a5aea22`; no release ref was synchronized.
Mail and intake are empty at handoff. Publish the pause and release the claim.

## RC4 CLI cleanup ready for owner integration — 2026-11-17

[PR52](https://github.com/mycodespace-ai/devcapsule/pull/52) completes the work
order's RC4 help and presentation cleanup. It fixes dependency-check help,
installs the complete versioned recording kit, removes the public presentations
commands without aliases, and adds `instance --get-link PATH-OR-URL` using the
current capsule's existing Files/Records/Presentations routes. Paths always use
Files; URLs explicitly select a viewer on the current console origin. Installed
instructions and current guides use local resources and explain manual migration
of older customized skills. No serving/routing or other domain behavior changed.

Antigravity `gemini-4-hydrogen` reviewed both portions. Initial review PR53 merged
at `ec38720d`. Final RC4 review [PR54](https://github.com/mycodespace-ai/devcapsule/pull/54)
was accepted at `7e95e2d5` after one revision round and merged at `40ae058b`.
The implementor [assessed the final diff](https://github.com/mycodespace-ai/devcapsule/pull/54#issuecomment-6964288424).
It adds formatter coverage and defensive root normalization; the round corrects
explicit port 0 versus omitted/default port equality. Eight regressions failed
before the correction and pass afterward; explicit default 80/443 equivalence
is retained. No unimplemented reviewer proposal remains. The first RC4 invocation
could not read stdin; the same session resumed using the committed brief's path.
All invocations reported the selected model and exited 0.

On the merged tree, version/syntax, types (362 files) and conventions pass.
Full gate: 3412 unit passes, 1 skipped, 227 deselected, 2 xfailed and the same
three known environment failures: mount-backed scratch in unmountable-staging
and two Docker gid-zero fixtures. No full-gate pass is claimed. Final focused
integration passes all 32 cases. Separate PEX build/smoke, CLI smoke, docs contract
(249 pages) and web console (474 tests, types over 9 files) pass. Built-executable
probes verify Files-only paths, explicit Records URLs, external-origin refusal,
help/discovery and all four removed presentation paths.
The full integration suite before the narrow port correction passed 191 tests
with 13 skips; reviewer focused checks after it passed 36 formatter and 32 CLI
integration cases. Reviewer docs-contract was skipped for its uninitialized
website; the implementor independently checked 249 pages. Hosted checks on
`45c133dd` passed; the merge head's checks remain to be reverified.

The owner merges PR52 into `release-0.3.1`. No release tag, image, container,
recording or native agent-discovery acceptance was produced. Mail is empty.
Preserve the user's two `.devcapsule` edits. Decision outcomes are recorded in
the work order; raw answers and tokened links remain outside Git. Publish the
pause and release the claim after committing this record.

## CLI choices answered and RC4 resumed — 2026-11-17

Owner answers at 23:19:31 UTC select prefix-only `--project`, retained global
and instance verbs, and Files-only filesystem links. Current-console URLs can
select existing content viewers. Recorded in the work order and implementation
boundary. No product choice remains pending for this implementation. Preserve
the RC4/post-0.3.1 release split; the owner emphasized CLI rewiring, not new
serving behavior. PR52 is still open, with all applicable hosted checks passing.
Retain the release baseline: main's workflow difference is only its version stamp.
Mail is empty and the implementation claim is renewed.

RC4 implementation removes the presentations group, adds current-capsule
`instance --get-link` formatting existing content routes, and migrates installed
instructions and current guides. The new module is the only production Python
addition; no domain/console-serving behavior changes. The pre-review full build
passes version/syntax, types over 362 files and conventions, then records 3376
unit passes and the same three environment failures. Focused integration initially
passed 28 cases; additional origin checks and the full packaging/integration suite
are running. The committed RC4 brief starts a second bounded review cycle of the
still-open PR52. Review PR54 at `fe0d2563` adds helper normalization and 24
formatter unit cases; reviewer has 3400 unit passes, 32 focused integration
passes, 191 integration passes/13 skips and 474 console passes. The implementor
requested round 1 for exact origin-port comparison: explicit port 0 must not
be treated as omitted. Reviewer docs-contract was skipped; implementor verified
249 pages. All applicable hosted checks on `45c133dd` pass. This keeps the complete RC4 delivery in one implementation PR
rather than duplicating its pending release merge.

## CLI initial slice reviewed — 2026-11-17

[PR53](https://github.com/mycodespace-ai/devcapsule/pull/53) was accepted at
`d0f2e8bb` after one correction round and merged into the implementation branch
at `ec38720d`. Antigravity's launch and continuation both reported the requested
`gemini-4-hydrogen`, used the same conversation, streamed events and exited 0.
The reviewer fixed partial installations with sibling staging and rejects blank
version provenance. Round 1 reverted the unrelated symlink-root behavior change
and added an actual child-process EFBIG regression: it failed with direct writes
and passed with staging. No unimplemented review proposal remains; the original
syntax/link decisions remain pending.

The implementor read the final three-file diff and posted the
[acceptance assessment](https://github.com/mycodespace-ai/devcapsule/pull/53#issuecomment-6963537095).
[PR52](https://github.com/mycodespace-ai/devcapsule/pull/52) targets `release-0.3.1`
and contains only the initial help/kit slice. Only the owner merges that PR.
Presentation command removal, instruction migration and general links are still
unfinished; the broader syntax changes belong after 0.3.1.

Post-merge validation on `ec38720d`: version/syntax, mypy (361 files) and test
conventions pass; 3376 unit tests pass, with 1 skipped, 202 deselected, 1 xfailed,
1 xpassed and the same three environment-dependent legacy failures (two Docker
gid-zero fixtures and mount-backed scratch in the unmountable-staging fixture).
All four focused CLI integration tests pass. Separate `smoke`, `pex`,
`docs-contract` (249 pages) and `webconsole` (474 tests, types over 9 files) sessions
pass. The built `devcapsule-local.pex` prints both help forms outside a project
without project writes and installs byte-identical packaged helpers, instructions
and 0.3.1 provenance in both skill locations. Hosted Python validation on the
review merge is still running at this checkpoint. No full-gate pass or release
acceptance is claimed; native agent discovery and running-console playback are
not established by these checks.

Preserve the user's two `.devcapsule` edits. No image, capsule or release tag was
created. Mail was empty; release the claim and publish this pause. The capsule
decision document remains pending; tokened
links and scratch logs are deliberately not preserved in Git.

## CLI review round 1 — 2026-11-17

Antigravity `gemini-4-hydrogen` completed its first review with exit 0 and opened
[PR53](https://github.com/mycodespace-ai/devcapsule/pull/53) at `5f6017c2`.
It stages helper installation, rejects blank provenance, and changes symlinked
root behavior. Reviewer checks: 32 focused unit and 3 integration passes; full
gate stopped with 3377 unit passes and the same three local fixture failures.
The implementor read the diff and requested round 1: retain staging and blank
version validation, revert the unrelated symlink-root behavior change, and add
an actual write-failure regression for staging. No review merge yet. Briefs are
kept in `evidence/2026-11-17-cli-syntax/`. Three syntax choices remain pending.

## CLI Pair Review resumed — 2026-11-17

The owner replaced Claude with Antigravity `gemini-4-hydrogen`. The exact model
launched successfully with the repository's prescribed permission mode and
reported `gemini-4-hydrogen` in its streaming init event. No launch exception is
needed. The old Claude launch question is superseded, not a remaining blocker.

[PR #52](https://github.com/mycodespace-ai/devcapsule/pull/52) is a draft against
`release-0.3.1`. Its pre-PR unit session repeated the same 3374 passes and three
local environment-dependent failures. The review brief is committed under
`evidence/2026-11-17-cli-syntax/review-brief.md`.

The three grammar/link choices in `cli-syntax-implementation` remain pending.
Review the independent initial slice now: safe dependency-check help and complete
kit installation. Its implementation PR targets `release-0.3.1` for RC4; the human
merges. Other work-order commands and instruction migration remain unfinished.
Fetched main and release have the same workflow rules; main differs only by the
version stamp. Retain the release baseline for this slice. Mail is empty and a
fresh claim names Antigravity. The reviewer has its own worktree and virtualenv at
`/home/devcapsule/worktrees/maintenance-review` on `ws-maintenance/cli-syntax-review`.
Use writable home scratch because `/opt` is read-only. No container is launched.

## CLI implementation start — 2026-11-17

The owner requested implementation with Pair Review by Claude Fable 5.2.
[Implementation boundary and command inventory](2026-11-17-cli-syntax-implementation.md)
record the release split and pending syntax choices. The first bounded edits add
complete recording-kit installation and stop `pycharm check-runtime --help` from
running diagnostics. They are not a completed implementation slice.

Synchronization: canonical upstream/main is `0baf70bd`; the rules differ only
in the version stamp and WORKFLOW-LOCAL is identical. Retain the owner-selected
release baseline for the RC4 slice; synchronize the later broader slice with main.
The local manifest still declares workflow `0.2.14.dev0` while WORKFLOW.md says
`0.3.1`; this pre-existing mismatch is reported, not silently repaired. Both
pre-existing `.devcapsule` edits are user state and excluded from our commits.
The canonical coordination remote is `upstream`; an initial command using its
`origin` default read stale pre-move records. All subsequent coordination commands
explicitly select upstream. Mail is empty and a claim was made before editing.

Claude's ordinary invocation now succeeds and reports `claude-fable-5-2`.
The prescribed permission-bypass flag still refuses uid 0. A read-only launch
exception was requested from the owner, as WORKFLOW-LOCAL requires. No review
has run and no review acceptance is claimed. GitHub authentication passed.

Validation: 29 focused authoring unit tests and 3 real-process CLI integration
tests passed. The required full build, with `DEVCAPSULE_DIFF_BASE=upstream/main`,
passed version, syntax, types (361 files) and conventions, then stopped with
3374 passing unit tests and 3 failures: the two previously recorded gid-0
recursive-orchestrator fixtures and `test_unmountable_staging_fails_loudly`,
whose mount-backed home scratch does not satisfy its unmountable precondition.
No affected product code appears in those failures. No full-gate pass is claimed;
packaging and console checks were not reached. The separate docs contract passed
for 249 pages. An initial build used the tool's stale origin/main default and
reported two unrelated conventions breaches; using the canonical base cleared
those. No tests or guards were waived.

No PR or independent review exists yet. The recording-kit instruction migration,
command removals, instance links, and all broader syntax work remain pending.
The accepted public vocabulary is unchanged by this preliminary save point.

The focused authoring tests pass: 29. The configured `/opt/devcapsule-gate`
directory is absent and `/opt` is read-only; the permitted alternate scratch is
`/home/devcapsule/skill-validation/pytest-cli-syntax`. Initial attempts with the
missing scratch failed at fixture setup, before exercising product code.

## CLI work-order handoff — 2026-11-17

The owner requested a maintenance branch from the current presentations checkout.
Created `ws-maintenance/cli-syntax` from `db9721dd`, which preserves final decisions
in `af0d3616` and pauses presentations. The reviewed
[CLI work order](../../work-orders/2026-11-17-cli-syntax-and-discovery.md)
now belongs to maintenance. No source, version or implementation behavior changed.
The prior author reread and Claude Fable 5.2 assessment remain its review evidence.

Synchronization judgment: preserve the requested branch baseline for this handoff.
Compared with main `0baf70bd`, the workflow differs only in its release-version
stamp; the local workflow is identical. Reassess synchronization and the target
branch before an implementation slice. Do not merge main into a release branch.
RC4 gets the help bug fix and presentations cleanup; broader CLI cleanup remains
for the first release after 0.3.1, whose version has not been selected.

Acknowledged the three presentations handoff notices received in `52154b3f`.
PR #50 and #51 are merged into release (through `7ad956d4`); automatic setup
supersedes the earlier manual/direct-install guidance. Release propagation,
candidate validation and RC4 tagging remain maintenance tasks. No tag is cut
by this branch setup. Native agent discovery remains unverified. The work order
records the subsequent decision to install the full helper kit and remove the
standalone presentations commands; that implementation is still pending.

Validation is limited to branch ancestry, unchanged source, whitespace and the
documentation contract for this records-only handoff. The prior full gate's two
inherited gid-0 failures remain disclosed; no new full-gate success is claimed.

## RC3 publication — 2026-11-17

The owner merged PR #49; fetched main `0baf70bd` contains release `918f9fc7`
and preserves `0.3.2.dev0`, the main docs manifest and the three main-only
records. Both presentations #43 and preflight correction #48 are merged.
Returned to `release-0.3.1` and fast-forwarded from its own remote; no main
merge into the release. Candidate gate passed with no unintegrated commits.
Annotated tag `v0.3.1-rc3` pushed on the owner's instruction at `918f9fc7`.
[Build 44004959133](https://github.com/mycodespace-ai/devcapsule/actions/runs/44004959133)
attempt 1 passed source checks, then failed downloading Python metadata
with GitHub API HTTP 403 rate limit exceeded. No assets were staged. The same
workflow/tag was retried; attempt 2 passed (3370 unit tests; packaging
integration 167 passed, 4 skipped). All three public assets were downloaded;
checksum, manifest and executable identity match rc3 at 918f9fc7. See the
release overview for the checksum and test-runs.json for evidence. This section supersedes
the historical preparation below.
Main PR final hosted checks passed. Local integration after presentations:
158 passed, 13 skipped; the two local gid-0 unit failures remain disclosed.
See the release overview for final acceptance obligations and the bug tally.

## Main propagation with version preservation — historical RC3 pre-merge checkpoint, 2026-11-17

The owner approved the requested exception to Release Policy rule 8:
"Yes, please prepare the push of changes to main without changing main's
version." The integration copy may carry the preservation commit; this does
not authorize an agent merge into main or a change to release version 0.3.1.

Fetched canonical refs: main `dac6b9d4`, release `918f9fc7`. Both presentations
PR #43 (`c8b56a07`) and integration correction PR #48 (`918f9fc7`) are merged.
The release tip is the parent of `4PR-6-release-0.3.1`; no main synchronization
is performed on the release branch. Main's workflow text differs only in its
version; retain the existing definition, not a workflow refresh.

The integration copy preserves `0.3.2.dev0` with the supported bump command,
including both workflow stamps, while retaining the presentation package-data
addition to pyproject.toml. It preserves main's docs manifest, the three
main-only documents and their blog/index entries. Release source and runtime
changes, including SSH proxy and presentation tools, otherwise stay intact.
[PR #49](https://github.com/mycodespace-ai/devcapsule/pull/49) targets main;
inspect its hosted checks before the human merge.
Then fetch, verify main ancestry and contents, return to the release branch,
and tag the release commit as rc3 under the owner's existing authorization.
Never tag the integration copy or main's merge tip.

Pre-push validation of the integration copy: clean prospective main merge
produces exactly the branch tree; main version/stamps, manifest and all three
preserved documents match main, and presentation package data and index entries
are present. Required local build: version and syntax pass, mypy 360 files,
conventions 0 breaches; unit suite 3367 passed, two inherited gid-0 failures,
1 skipped, 194 deselected, 1 xfailed, 1 xpassed. Full local build is not green.
The remaining sessions pass: CLI/PEX smoke, docs contract 251 pages (devel
0.3.2.dev0), console 474 tests. Integration retry against the rebuilt PEX:
158 passed, 13 skipped in 62.11 s. The first integration attempt exhausted
/var/tmp; /opt was read-only; neither failed setup run counts as validation.
The successful run used verified writable disk-backed /home/devcapsule/rc3i.
Logs are disposable scratch under /var/tmp/rc3-main. No containers launched.
The main PR's hosted checks must pass; the two local failures stay disclosed.


## RC3 preparation and accepted intake — 2026-11-17

Preflight correction slice, based on release `bf4fa1f0`: the print-command
integration fixture now answers the exact read-only security-options query
and still refuses every modifying Docker command; its assertions require
image inspection and allow that identity read. The filesystem integration
test checks its required distinct-group chown capability on a separate probe
before calling the product, skipping only when the host lacks that permission.
Validation on `87c35bab`: full `nox -s integration` passes (155 passed,
13 skipped, 61.68 s); focused files 4 passed, 10 skipped. The required local
build passes version/syntax, mypy (351 files), conventions (0 breaches), then
stops with 3320 passing unit tests and the same two inherited gid-0 failures
(1 skipped, 191 deselected, 1 xfailed, 1 xpassed, 87.12 s). Later build steps
were not reached in this run. No product behavior or legacy unit test is changed. This does not waive the
two rootless-local legacy unit failures. Delivered through PR #48, now merged
into the release at `918f9fc7`; its hosted checks passed.

The owner completed all 18 project-management intake decisions, then selected
maintenance to cut rc3 and tally the work left for 0.3.1. Project-management is
paused with its answers recorded and published. No questionnaire remains.

Synchronization: fast-forwarded this release branch from its own canonical
remote to `a464088d` (PR #47). Did not merge main into a release branch. Main
is `dac6b9d4` (PR #42); its definitions differ only in the development version.
The release rule overrides the older CLI's generic synchronization advice.

Current release facts and remaining work are maintained in
[the 0.3.1 overview](../../releases/v0.3.1/README.md). Local unit preflight at
`579d0e6a`: 3320 passed, two known failures rejecting Docker gid 0 in
`tests/test_recursive_orchestrator.py`; 1 skipped, 191 deselected, 1 xfailed,
1 xpassed. The full output is reproducible scratch at
`/var/tmp/rc3-preflight/unit.log`, not release acceptance evidence. PR #47's
hosted checks passed; PR #43 also passed hosted checks and is now merged.

The main-preservation constraint is implemented on the integration copy under
the explicit owner exception recorded above. The earlier scratch patch is
superseded: presentations added package-data settings since it was prepared,
so restoring the old whole pyproject.toml would discard shipped functionality.
Only its authored version was changed by the bump command.

Eight mails were received at `579d0e6a`; their full bodies remain in that
commit. All are acknowledged in the disposition log with these obligations:

- SSH proxy delivery and its main-preservation constraint belong to this
  release. The earlier rootless propagation request is satisfied by PR #42
  on main and PR #38/#39 on the release; preserve the owner's closure.
- Presentations PR #43 is an owner-directed 0.3.1 dependency, reviewed and
  merged at `c8b56a07`. Maintenance integrates the delivered slice;
  it does not duplicate presentations implementation.
- The upgrade experience is mandatory in the first release after 0.3.1,
  whether called 0.3.2 or 0.4.0. Carry this obligation into the next cut;
  do not treat it as a 0.3.1 gate or invent the next version number.
- Before accepting every release, including 0.3.1, review every existing
  component. Each gets exactly one recorded outcome: upgraded with evidence;
  no update needed with reason; or deferred with an open bug targeted at the
  next release. An unsuccessful check is not proof of no update. Bind the
  exact next version when the owner names it. Component-upgrades owns the
  automation inventory with component-catalog support; full automation is
  not a condition of this release. The release driver owns the sweep table.
- Sample-project release-gate work is accepted for later design with
  sample-projects: maintain the project list, run each project end to end,
  update it, then provide recordings/presentations. Maintenance owns release
  acceptance integration. The first enforcing release and pass criteria
  remain undecided; this is not silently a 0.3.1 blocker. The complete work
  order is retained in the received maintenance-intake-decisions mail at
  `579d0e6a`, pending normal integration of project-management's canonical
  `engineering-docs/work-orders/2026-11-17-sample-project-release-gate.md`.
- Historical intake links are repaired to their immutable pre-disposition
  source. No bug status changes. The release-merge validation mail's known
  unit/integration failures stay explicit; local preflight checks them again.

## A launch's preparation in three phases: read, decide in memory, write — 2026-11-12

Owner direction, 2026-11-12, on the 17 standing failures: the processing of
configuration reads its files and the command line into memory first, and
then decides; a test of a decision sets its precondition as data in memory
and skips the reading, which is tested apart. This section records the first
slice, on `ws-maintenance/launch-phases`, stacked on PR #26.

**What the check of the direction found.**

- The code was half-way there: `prepare_launch` loaded a `CheckoutState`,
  reviewed in memory and wrote at the end. What kept a test from skipping
  the reading was that the state's constructor did the reading, and that
  the state's methods read again: the home's directory, the record's
  existence and the console's requests, on every listing.
- There are three phases, not two. The writes are the third, and
  "writes nothing" in a test's name is a statement about it.
- The product does not use Pydantic. It is in `requirements.txt` only as a
  dependency of `python-on-whales`. The documents are dictionaries checked
  by code of our own, so the reading does need its own tests.
- The 17 do not turn green by this refactoring alone. They are legacy tests
  that call `prepare_launch` or the command line with a path, so they read
  the mounted settings whatever the code below does. Each must be rewritten
  on the decision phase, and rule 5 makes that the retirement of its whole
  file: six files, 191 tests, 3172 lines.

**The product code.**

- `configuration/derivation.py`: `CheckoutState` is a dataclass of values,
  with the home's directory, whether the record exists, and the console's
  deferred requests among them. `load_state` does all the reading and is
  the only reader. No caller changed.
- `commands/_launch_review.py`, new: `review_launch(state, flags, ask=...)`
  is the decision phase. It returns a `LaunchReview`, or refuses, and writes
  nothing. `ask` is how a decision reaches the developer; None when there is
  no terminal. `RunFlags` and `Prepared` moved here and are still exported
  by `_run_flow`.
- `commands/_run_flow.py`: `prepare_launch` is the three phases in order:
  `read_launch_state`, `review_launch`, `save_launch`. The terminal dialogue
  stays here and is passed to the review as `ask`.

**The tests.** `tests/unit/devcapsule/commands/test_launch_review.py`, 33
tests, none with a project directory, a home, `tmp_path` or a patch. Each
builds its checkout in memory with the operations `project init` uses:
`generate_lock` for the lock, `with_selection` and `authorize` for the
record. A state built that way was compared with the one `load_state` reads
from a project `init` wrote: manifest, lock and record are equal. The two
tests the owner named are among them, and they pass in the owner's capsule,
where their legacy forms are 2 of the 17.

**Evidence.** The whole unit suite, 3008 tests before, passes as before
with the 17 standing failures; with the fallback to the mounted settings
switched off by a diagnostic plugin, it fails only the two tests of the
fallback itself, before and after. 27 faults planted in the changed code: 6
caught by the new tests, 15 by legacy tests, 6 by nothing:

- the refusal of contradictory flags before the reading, which the review
  repeats; only the order of two refusals could show it;
- "no terminal" checked a second time in the loop, redundant before this
  change too;
- the state brought up to date after the developer applies, and after they
  discard, a console request during a review; the two lines are new, and
  the console's storage reads the home from the environment, so no test can
  reach them from values yet;
- the saved environment not loaded: the reading is unchanged, and no unit
  test covers it;
- the clock that `load_state` binds, one line that names the real one.

**What the decision phase asked of the host, and what it asks now.** The
first commit of the slice left five reads. The owner asked why. All are
closed. The state carries a `Host`, bound by `load_state`: the shell's
environment, a lookup of a bound directory, a lookup of a local base image,
and the clock. The review is given two functions besides: `ask`, the
dialogue with the developer, and `announce`, for a run-once authorization.
A test passes its own of each.

**The owner's ruling on the last read, 2026-11-12: option 3.** The listing
and the configuration review asked `os.environ` and the file system inside
`assess_checkout` and `Configuration`, which five legacy files call 19
times. Rule 5 of *Unit Tests* would retire a file for an edited call, and
rule 2 of *Host Inputs* forbids an argument whose default reads the host.
The owner chose the optional argument until those files are retired:
`host_environment` and `directory` on `assess_checkout`, `directory` on
`Configuration`, `review_configuration` and `resolve_configuration_bindings`.
Left out, this process and this machine are asked, as before. The launch
passes them from the `Host`. The rule's text is not amended; each default
names the ruling in its docstring.

**The owner's second ruling, 2026-11-12: option 2 as well.** Rule 5 of
*Unit Tests* now lets a call in a legacy test gain or lose keyword
arguments when the function's signature changes in the same pull request,
and nothing else. The checker holds the form: it compares the two versions
of the test as syntax and accepts a difference only in which keyword
arguments calls in the body name; a change of layout alone is still
refused. That the signature changed is the reviewer's to see. The optional
arguments of option 3 stay, and rule 2 of *Host Inputs* names the two
functions that keep them. No legacy call was changed under the allowance
yet.

**`tests/test_ide_requirement_override.py` passes in the capsule.** Its own
`home` fixture now names the home, `DEVCAPSULE_CONFIG_HOME` under the
test's directory. A named home is the product's own way to say that a home
is the whole truth, so the fallback to the mounted settings does not apply.
No test function changed and no product code. All 33 cases pass; the
capsule's standing failures are 15. The earlier trial of the same variable
in the suite's shared fixture broke 31 tests that assert the XDG layout;
none of them is in this file. By that trial's log, the same line in the
other five files would turn 14 of the 15 green; one test of
`tests/test_run_flow.py` asserts the layout.

**`tests/test_run_flow.py`: its 8 failures fixed with the configuration in
memory, 2026-11-12.** The owner's correction of the fix above: a test says
what its home holds by constructing it, not through the environment.
`prepare_launch` takes the home's settings document as `home`, and passes
it through `read_launch_state` to `load_state`, which then does not read
the home's file. An empty document is a home with no settings file; any
other is admitted as a file is. The four failing tests pass `home={}` on
their five calls. This is the first use of rule 5's allowance, and the
checker accepts it. All 48 cases of the file pass in the capsule; the
standing failures are 7, in four files. Six new tests of `load_state` in
`tests/unit/devcapsule/configuration/test_derivation.py`.

No command passes `home`: only tests do, which rule 2 of *Host Inputs*
forbids in general and the owner allowed here. The default, reading the
home, is still what the other 20 calls of the file run. Five planted
faults: two caught by the new mirror tests, one more after a test was
added, and two caught only by the four legacy tests inside a capsule. Those
two are the lines by which `prepare_launch` and `read_launch_state` pass
`home` on; on the hosted runner a home is empty either way, so the hosted
gate does not catch their loss.

Of the 7 that remain, one calls `prepare_launch` and takes the same fix
(`tests/test_trust.py`); five go through `cli.main` and one calls
`write_settings`, which reads the mounted settings itself before it merges.

**`tests/test_trust.py`: two of its three failures fixed in memory,
2026-11-12.** One test calls `prepare_launch` and now passes `home={}`. The
other tests the atomic write of the settings file and first accepts a
channel through the file's helper `accept`; inside a capsule the launcher's
mounted settings already hold that channel, so nothing was written and the
test found no file. `accept_channel` now takes the home's settings as
`home`, and `write_settings` takes the document it merges onto as
`current`; the test passes `home={}` to the helper. Three new tests of
`write_settings` in the storage mirror. Three planted faults: the mirror
tests catch the writer ignoring `current`; the legacy test catches
`accept_channel` ignoring `home`, inside a capsule only; nothing catches
`accept_channel` not passing `current` on, because the file it then writes
differs only in tables the test does not read. `accept_channel` has no
caller in the product; it is the tests' helper.

One finding for the owner in the product: `write_settings` reads the
settings it merges onto, and inside a capsule with no settings file of its
own that read is of the launcher's mounted settings. So the first write in
a capsule copies the launcher's home into the capsule's own file, with the
one table changed. Its docstring now says so.

The standing failures are 5, in four files, and all five drive `cli.main`.
No call in them can be handed a value.

**The console-channel holding-pen test, rewritten, 2026-11-12.** The one
test of `tests/unit/devcapsule/legacy_refactoring/test_console_channel.py`
was three tests in one, and an integration test by nature: the launcher
answers each request by running `project config` as a process. Inside a
capsule it failed, behind its mark, on its last claim, that the vendors'
consents stay pending. It is now:

- in memory, in `test_derivation.py`: five tests of a checkout's selection,
  the provider chosen for an IDE, the refusal where one component supplies
  a capability, the refusal for a capability not selected, `default`, and
  the IDE change that forgets the old provider;
- in memory, in `test_launch_review.py`: a checkout that adds the Claude
  Code agent and chooses Visual Studio Code ends pending on both vendors'
  channels;
- as processes, in the new `tests/integration/test_console_channel_cli.py`:
  four tests that send requests through a real channel directory, let the
  launcher sweep it in a process whose environment the test builds, with a
  named home, and read the record, the results and `config show`.

The mirror of `commands/_console_channel.py` and of
`configuration/console_channel.py` would both be named
`test_console_channel.py`, which the gate pairs with the legacy file of
that name; so no test of those two modules could be added, and none was
needed. The holding-pen file and its empty target module are deleted; the
command-line debt list has 6 files. Five planted faults, three in the
channel and two in the selection, are each caught. `nox -s tests` in the
capsule: 3095 passed, 9 expected to fail, 10 unexpectedly passed. The
integration tests that need no Docker: 128 passed, 3 skipped, and the one
standing failure.

**`tests/test_console_channel.py` retired; the pex integration file
retired in place, 2026-11-13.** Owner direction: say what `nox` sets up
that makes the console channel file pass, document it in the file, move it
to the integration tests, and fix the approach of what belongs in the
gate; mark the failing pex test expected to fail for now.

Why it passed under `nox -s tests` and failed under
`.venv/bin/python -m pytest`: the launcher answers a console request by
running `project config` as a process. The legacy file named no home, so
inside a capsule each such process read the launcher's mounted settings,
which carry `minimum-devcapsule`, and compared it with the version of the
`devcapsule` distribution installed in its interpreter. `nox` installs the
current version in its session environment. The checkout's `.venv` holds an
editable install whose metadata still says 0.2.15, so every command was
refused with "requires DevCapsule 0.3.0; this launcher is 0.2.15". Outside a
capsule there is no mount and both interpreters pass. `nox` sets up nothing
else for it.

- The file's 26 tests are 61 test functions in three new mirror files,
  `configuration/test_console_channel.py`,
  `configuration/test_console_requests.py` and
  `commands/test_console_channel.py`, 4 more in `test_launch_review.py`,
  and 9 more in `tests/integration/test_console_channel_cli.py`, whose
  docstring carries the explanation above. The mirror names were free once
  the legacy file was gone.
- The unit tests start no `config` command: the runner is a value of the
  test. Seams for that, behaviour unchanged: `handle_request`, `sweep`,
  `ChannelWatcher` and `apply_deferred` take `run`; `run_config` is
  `child_environment` and `run_command` composed; `request_rows` in the
  store; `launch_listing` in the launch review module, given the
  checkout's name; `running_listing_document` and `render_running_listing`
  for the listing inside a capsule.
- The process tests give every process a named home, so they pass in a
  capsule and under the stale interpreter. Four of them run `project run`
  on a pseudo-terminal with a stand-in for `docker`, and apply or leave a
  kept request at the launch's question.
- The pex test was not marked: the conventions gate refuses a mark on a
  legacy test, and the fix cost the same.
  `tests/integration/test_pex_runtime.py` is retired in place, its eight
  tests given docstrings and an environment the test builds, and the
  failing one passes.
- 22 planted faults are each caught.
- `nox -s typecheck tests` in the capsule: 3212 passed, 1 expected to fail,
  1 unexpectedly passed. The same suite with `.venv/bin/python`: 3212
  passed. The integration tests that need no Docker: 146 passed, 3 skipped,
  none failed, for the first time in this capsule.
- The gate: 99 legacy files holding 1,315 tests; 58 files follow the
  conventions.

What moved out of the pull-request gate with the process tests: the
terminal's question about a kept request in `commands/_run_flow.py`, whose
coverage in the unit suite fell from 87% to 71%, and the three
`config console` commands in `commands/project.py`, 93% to 91%. The
integration suite covers them. Not covered by any test now: the eight
lines of `_show_inside_capsule` in `project.py` that choose between the
channel and the older report, the two lines of `run_config` that pass
`host_confirmed` on, and the wrapper `launch_listing_document`.

One finding for the owner, not acted on: *Release Policy* rule 9 says the
candidate workflow refuses a candidate whose test-run record has no run on
its revision or a failing one. No script or workflow reads
`test-runs.json`, on this branch or on `main`.

**The holding pen emptied; the mounted-settings bug is `fixed`,
2026-11-13.** Owner direction: delete the `test_home.py` test, fix
`test_trust.py`.

- The five marked tests of the holding-pen `test_trust.py` drove the
  command line and patched the upgrade offer. They are now 10 tests of the
  launch review, 2 of the review of authorizations and 5 of the trust
  listing, all in memory; 3 process tests in the new
  `tests/integration/test_home_trust_cli.py`; and 1 more in
  `test_print_command_cli.py`.
- One of the process tests runs `project run` on a pseudo-terminal and
  answers no to the trust question. The terminal's dialogue is in
  `_run_flow.py`, whose mirror is blocked by the legacy file of the same
  name, and the launch asks only when its input is a terminal; a process on
  a pty tests both. Run five times, about 1.2 s each, no failure.
- Two extractions in the product, behaviour unchanged. The rows and lines
  of `config trust list` moved from the command class to
  `configuration/trust_listing.py`. The flags of the second review after an
  upgrade became `flags_after_upgrade` in `_launch_review.py`, called from
  `ProjectCommand._run`.
- The one test of the holding-pen `test_home.py` is deleted. Its reader
  gone, the Python route's input `docs/**` in
  `.github/ci-python-inputs.yml` narrowed to `docs/versions.yaml`: a pull
  request that changes only other files under `docs/` no longer runs the
  hosted Python job. The suite passes under the guard with the narrower
  list, so no unit test reads another path there.
- `devcapsule/legacy_refactoring/` and its test package are removed. The
  command-line debt list has 3 files.
- Twelve planted faults are each caught. One wiring line is held by
  nothing: that `_run` hands the second review what `flags_after_upgrade`
  returns with respect to `--trust`. With that line made to give `--trust`
  again, the whole unit suite passes. A legacy test of
  `tests/test_run_flow.py` holds the same line for saved flags. The deleted
  test held it, by patching the upgrade offer; nothing can without that
  patch until `_run` takes the offer as a value.
- `nox -s typecheck tests` in the capsule: 3129 passed, 1 expected to fail,
  1 unexpectedly passed, 155 seconds. The hosted run at `8af31910`: the
  same counts. Integration tests that need no Docker: 132 passed, 3
  skipped, and the one standing failure.

The bug record is `fixed`: all four close criteria hold. It closes on the
owner's validation and the merge of pull request #29.

Closed 2026-11-13: the owner merged #29 at `82b9c07e` and asked for the
record to be closed. `nox -s tests` on the merged tree in the capsule: 3212
passed, 1 expected to fail, 1 unexpectedly passed, the hosted counts.

**The shared fixture fixed and the last two failing marked cases
rewritten, 2026-11-12.** Owner direction: go at the first item of the
debt list.

- `private_user_directories` in `tests/conftest.py` now makes the test's
  machine no capsule: it sets `CONTEXT_PATH` and `CHANNEL_PATH` of
  `devcapsule.runtime_configuration` to places that do not exist. The
  product reads both as attributes of the module at each call. `HOME_PATH`
  is left: it is read only behind `CONTEXT_PATH`, and it is also where the
  launcher mounts the settings in a capsule it starts, which a launcher
  test expects unchanged; setting it failed that test. Naming the home in
  the fixture instead breaks 31 tests that assert the layout.
- The five per-file fixtures that named the home, added earlier the same
  day, are removed: one mechanism. The ten `home={}` calls stay.
- `test_realize_environment_requires_explicit_claude_download_authorization`
  became four tests of `review_authorizations`, where the decision is
  taken, in `tests/unit/devcapsule/configuration/test_authorization.py`:
  unanswered, answered by the home's trust, denied by the checkout over
  the home's trust, granted by the checkout alone. It could not go to the
  mirror of `environment_realization.py`: the legacy twin stands, and
  retiring it breaks `tests/test_trust.py`, one of whose tests imports a
  helper from it. That `realize_environment` refuses before it obtains
  anything is still held by the legacy test of the base authorization.
- `test_a_selected_agent_brings_its_own_acquisition_gate` became two tests
  of the launch review: an added agent waits for its vendor's channel and
  the message names both ways to accept; the checkout's own authorization
  of the download settles it without the home.
- Both holding-pen files and their empty target modules are deleted; the
  command-line debt list has 4 files.
- Five planted faults are each caught. With the fixture's lines removed,
  its own test and the seven command-line tests fail in the capsule.
- `nox -s typecheck tests` in the capsule: 3112 passed, 1 expected to
  fail, 10 unexpectedly passed, 146 seconds.

The blocking bug stays `fixing`. What is left is six stale marks on nine
passing cases in two holding-pen files, `test_trust.py` (five tests that
drive the command line) and `test_home.py` (a walk of the repository for a
retired word). The owner decides whether the second is worth keeping.

**The two `test_repository_manifest_compatibility.py` files, replaced by
one, 2026-11-12.** Owner direction: delete what tests nothing real,
consolidate the rest in one properly written file.

The three marked tests did not fail because of the capsule. They read this
repository's own `.devcapsule` files, and the owner's working tree holds the
schema-2 files a 0.3 launcher wrote; each test ended in a `KeyError` of its
own. The hosted run passed because the commit still holds the schema-1
files. Of the four tests in the two files:

- three compared the repository's manifest and lock with vocabulary copied
  by hand from v0.2.15. That is the 2026-10-04 rule, one frozen release must
  read every shared declaration, which the owner superseded on 2026-10-05
  in *Keep The Development Checkout Launchable*. They tested no code.
- one, `test_repository_lock_is_launchable_by_this_launcher`, had a real
  claim, that the launch still reads a lock an earlier matrix wrote, on a
  live input.

Both files and the empty target module are deleted. The new
`tests/unit/devcapsule/configuration/test_capability_commands.py` tests
`check_documents`, the work of `project config check`, on frozen projects
under `tests/resources/compat`: `v026.2`, `v0.2.11`, and
`repository-2026-10-25`, a byte copy of this repository's manifest and lock
as committed. Seven cases: the three captures pass with no warning and are
left as given; a locked component this launcher does not know and nothing
needs is passed over; an unknown needed capability, an unknown
`runtime-effect` and a locked component without its version are each
refused by name. `capability_commands.py` gained `__all__`, which *Unit
Tests* rule 4 requires before a module is tested. Seven planted faults are
each caught.

`nox -s typecheck tests` in the capsule: 3105 passed, 3 expected to fail,
10 unexpectedly passed. The holding pen has four files with 8 marks on 11
cases: 9 pass, 2 fail for the mounted settings. The open record of
2026-10-18 says what is still missing. The owner then ruled that
compatibility with 0.2.14, 0.2.15 and earlier may be dropped, and that the
compatibility promise gets a defined story and packaging after 0.3.1; see
Open Threads. One observation there for the owner: the `v026-formation`
capture does not pass the check.

**The capability-commands holding-pen test, rewritten, 2026-11-12.** The
one test of
`tests/unit/devcapsule/legacy_refactoring/test_capability_commands_v2.py`
had three cases, all failing inside a capsule behind their mark. Its claim:
a provider chosen for a capability, by the project's recommendation, on the
checkout, or with `--provider` for one run, accepts no vendor's channel, and
a launch with `--save` that ends pending writes no part of the save. It
set its checkout up through seven `config` commands and replaced the
platform's capability table with a patched one, to have an agent
capability with two providers.

It is now four tests in `test_launch_review.py`, in memory, on the platform's
real table: `frontend-ide` is supplied by VSCodium, which waits for no
channel, and by Visual Studio Code, which waits for Microsoft's. Three cases
build the choice of Visual Studio Code in each of the three places and end
pending on that channel with the state's record and home as they were; the
fourth is the same saving launch with no choice, planned with VSCodium and
the memory staged. `checkout_of` in that file takes what the project
recommends. No product code changed.

Five planted faults are each caught: the command line's provider ignored,
the project's recommendation ignored, the checkout's choice dropped, the
memory left on the state by a pending save, a named provider's channel
counted as accepted. What the four tests do not hold: that `prepare_launch`
calls the writer only after the review returns. That is three lines, and
two legacy tests of `tests/test_run_flow.py` hold it on files, among them
`test_missing_pass_through_variable_blocks_and_does_not_save`: a saving
launch ends pending and the test's whole directory is as it was.

The holding-pen file and its empty target module are deleted; the
command-line debt list has 5 files. `nox -s typecheck tests` in the
capsule: 3099 passed, 6 expected to fail, 10 unexpectedly passed. The
holding pen has five files with 11 marks on 14 cases: 9 pass, 2 fail for
the mounted settings, 3 for the repository's own manifest.

**`project run --print-command` fetches nothing, 2026-11-12.** Owner
direction: whoever asks for the command to be printed did not ask for the
environment to be downloaded. Until now `--print-command` did all a launch
does before `docker run`: it pulled the base image, downloaded the
artifacts and built the environment's image, and `docs/reference/cli.md`
said so. Now `realize_environment` and `ensure_materialized_surface` take
`fetch`; `--print-command` passes false. An environment that is on the
machine has its command printed. A missing base image, a missing
environment image, or one whose boot configuration needs its rebuild ends
the command with exit 2 and a message that names what a launch would pull,
download and build, and the launch command to run once. The option's help,
the reference page and the package README say the same.

- Tests: three mirror tests of the look without fetching in
  `test_materialization.py`; one integration test,
  `tests/integration/test_print_command_cli.py`, that runs the built launcher
  with a stand-in script where `docker` is and proxies that point at a closed
  port. The launcher asks the stand-in one thing, whether the base image is
  local.
- Evidence: the real command in the owner's capsule, on a project never
  launched, ends in 0.4 s with exit 2, names the image and three artifacts,
  and writes no file to the cache. Two faults planted in the wiring, each
  with the executable rebuilt, fail the integration test.
- Not covered by an automated test: the one line by which
  `realize_environment` hands `fetch` to the materializer. Its mirror file
  has a legacy twin, and the function finds the runtime executable through
  the environment. The capsule run above is its evidence.
- Not done: printing the command of an environment that is not built. Its
  image name follows from the lock alone, but the display and the console
  are read from image labels, so that preview could differ from the launch.

**The downloading test, rewritten.** The owner's second point: the test
that reached that download was the only test of its holding-pen file, and
belongs in a proper unit test that downloads nothing. It is now two tests
of `review_launch` in `test_launch_review.py`, in memory. The file
`tests/unit/devcapsule/legacy_refactoring/test_capability_minimums.py` and
its empty target module are deleted, and the command-line debt list has 7
files. The fixture line added to `tests/test_capability_minimums.py` for
that test is taken out again. `nox -s tests` in the capsule: 3088 passed,
10 expected to fail, 10 unexpectedly passed. The integration tests that
need no Docker: 124 passed, 3 skipped, 1 failed; the failure is the
standing one of `test_pex_runtime.py`, which builds its environment in the
test's body from `os.environ` and so reads the mounted settings.

**The last five, and the unit session green in the capsule, 2026-11-12.**
The five that remained drive `cli.main`, where no call can be handed a
value. On the owner's word their files' fixtures name the home, as the
IDE-override file's does: `project` in `tests/test_trust.py`,
`tests/test_capability_policy.py` and `tests/test_owner_commands.py`, and a
new autouse fixture in `tests/configuration/test_contract.py`, whose
`checkout` fixture is imported from another legacy file. For a test of the
command line the environment is input as `argv` is. One fixture beyond the
five: `project` in `tests/test_capability_minimums.py`, used by the test
that downloaded vendor artifacts; with it that test stops at its consent,
and the network guard no longer fails the session. `nox -s tests` passes
inside the owner's capsule for the first time since 2026-11-03: 3083 passed,
10 expected to fail, 11 unexpectedly passed, 175 seconds. The blocking bug's
record has a progress section and is `fixing`, not closed: the shared
fixture is unchanged and the expected-to-fail marks remain; the record
counts them.

**`tests/test_ide_requirement_override.py`, ordered retired whole. It is not
yet.** Of its 26 test functions, 12 now have a form that needs no file, no
home and no patch: 10 in `test_launch_review.py`, 1 as three tests in the
new `tests/unit/devcapsule/configuration/test_capabilities.py`, 1 in
`test_capability_selection.py`. The other 14 wait for five changes to the
product, because each reaches something the code takes from a global:

1. Six drive `project run` through `cli.main` with the Docker launch and the
   materialization replaced by patches on `commands.project`. The command's
   body, `ProjectCommand._run`, is some 300 lines that read files, settings
   and those two module names. It must take them as values first.
2. Three more go through `cli.main` for a refusal and need no stand-in. They
   become integration tests that start the program.
3. Three read or write the launch's files: the listing of a departed launch,
   the plan file of the launch after it, and `config show`. The last one
   patches `runtime_configuration.CHANNEL_PATH`, the capsule's fixed
   `/run/devcapsule-configuration`.
4. One patches a method of a component class to give Codex a dependency on
   an IDE; `usable_lock` takes the component catalog from a global.
5. One tests `realize_environment`, whose mirror file has a legacy twin of 9
   tests; adding a test there retires that twin too.

Until then rule 5 keeps the legacy file whole and the 12 tests stand twice.

**Differences in behaviour.** Two orders of refusal: a checkout that cannot
be given a free record name is now refused before a wrong IDE is, and the
console's requests are read once per review, so one that arrives during a
review is seen at the next run.

**Not done.** The retirement of the six legacy files; see the first of them above. `load_state` still
finds the home through the environment, so the reading has no test from
values yet. `_run_flow.py` has no mirror test, since its legacy twin
`tests/test_run_flow.py` stands.

**Next action.** The owner's: whether `ProjectCommand._run` is restructured
before 0.3.1, which the retirement of this file and of `tests/test_run_flow.py`
both need; and whether the 17 wait for that or get the one-line fixture
change first.

## Two rules held by machine: no network in a unit test, the command line only in `test_cli.py` — 2026-11-12

The owner asked why the capsule's 17 unit tests fail and when that began,
then ruled twice. This section records the answers and the two checks.

**The 17, dated.** The cause is in the blocking bug record of 2026-11-10.
The dates: the isolation fixture is from 2026-10-10 (`93c83d4b`), when
settings lived under the XDG directories. On 2026-10-28, in the home slice
of 0.3.0 (PR #299), `21472b9d` made the fixture delete
`DEVCAPSULE_CONFIG_HOME` and `36bec846` added the fallback to the mounted
settings; together they opened the hole, and 0.3.0 shipped with it. The
owner accepted `claude-code` on 2026-11-01 and the first thirteen failures
of this cause appeared on 2026-11-03; `1c00b940` of 2026-11-05 marked them
expected to fail and left the fixture. The owner accepted `devcapsule-base`
and `vscode` on 2026-11-08, which turned today's 17 red with no change to
the code.

**Measured.** With every connection and name lookup but loopback refused in
the test process, the unit suite gave the same 17 failed and 2961 passed, in
78 seconds where the ordinary run takes thirteen and a half minutes. One
test in the whole suite tried to use the network:
`test_offered_agent_still_needs_consent_and_can_be_omitted`, which calls
`cli.main` four times and, its consent already given, downloads 1.5 GB.

**The rulings.** A unit test opens nothing on the network. Unless a test is
in `test_cli.py`, the mirror of `cli.py`, it has no business invoking the
command line. They are rules 9 and 8 of *Unit Tests* in `WORKFLOW-LOCAL.md`,
with the companion paragraph and the guide.

**The checks.**

- Rule 8, by reading imports, in
  `scripts/validate_unittests_follow_conventions.py`, which already runs
  before pytest in `nox -s tests`, `nox -s build` and the hosted workflow.
  A file that is not legacy is refused when it imports `devcapsule.cli` or
  `devcapsule.__main__`, directly or through a module under `tests`; a
  `conftest.py` is refused too. It is not in the legacy
  `tests/configuration/test_architecture.py`, because rule 5 and the gate
  refuse a test added to a legacy file.
- Eight mirror files breach rule 8 today: three ordinary ones and five under
  `legacy_refactoring/`. They are listed in
  `devcapsule-src/tests/command_line_debt.txt`. The check refuses a line
  whose file no longer needs it, and a line the base's list does not have.
  32 of the 102 legacy files reach the command line too; they meet the rule
  when they are retired.
- Rule 9, at run time, in `tests/conftest.py`: `NetworkGuard`, on the
  interpreter's audit hook, beside the repository-input guard. While a unit
  test runs, a connect or a send to another machine, or a lookup of anything
  but this machine, fails the test before anything is sent, with an
  exception that `except Exception` does not catch; the session then ends
  with a failing status and a list of the attempts. Loopback stays open.
  Tests of the heavier suites are not held to it.

**Evidence.** 27 faults planted in the new code, one at a time, in a scratch
copy: 23 caught by the unit tests of the checker and of the guard, 4 by the
new integration file `tests/integration/test_network_guard.py`, none
uncaught. The four are the wiring: the hook's installation, attending and
leaving a test, and failing a session whose breach failed no test. The
hosted pull-request gate does not run integration tests, so it does not
catch a break in that wiring.

**Validation, in the capsule.** `nox -s typecheck`: mypy over 342 files
passes. `nox -s tests`: 17 failed, the standing ones by file and count, 3008
passed, in 170 seconds with coverage; the guard names the one downloading
test, which now ends at once as the expected failure it is marked to be.
The convention check: 102 legacy files, 1350 legacy tests, 54 conforming
files, 0 breaches, 8 files in command-line debt. Five integration files, 94
tests, pass.

**Limits.** The import check does not see a test that starts the program as
a process; that is what an integration test does, and a unit test that did
it would breach rule 2 unseen. The network guard does not see the network
use of a program a test starts. `prepare_launch` reaches the same settings
and the same download without the command line; no rule names it yet. The
17 failures and their cause are untouched.

**Next action.** The owner's: whether the eight files in debt are fixed
before 0.3.1, and the fix of the blocking bug.

## The rule *Host Inputs*, and the partner's review of the rewrite — 2026-11-12

After reading the report of the section below, the owner asked for "a very
simple set of rules that reflect what you did", and then for the Codex
review.

**The rule.** Commit `7ed906c9` adds the section *Host Inputs* to
`WORKFLOW-LOCAL.md`, seven rules: only an entry layer reads the host; every
other module takes what it read as required values; a frozen dataclass binds
shared values and its constructor only stores; a decision returns what to do
and the entry layer does it; a new or changed unit test builds values and
patches nothing; an entry layer is a short sequence tested as a program; the
pull request states what the hosted gate no longer catches, and the reviewer
verifies rules 1 to 6. The companion paragraph, a pointer in the unit test
guide and the reviewer's duty in the brief template are in the same commit.
The section is separate from *Unit Tests* because four of its rules bind
product code and the numbers of *Unit Tests* are cited in many records.

**The review.** Codex + GPT-6 Astra, high effort, on
`ws-maintenance/host-inputs-at-source-review-2`, brief under
`evidence/2026-11-12-host-inputs-as-values/review-brief.md`. It opened
[PR #28](https://github.com/mycodespace-ai/devcapsule/pull/28) with one
commit, `04770142`. Accepted without a round and merged at `83d238b8`. What
it changed:

- `run` set the surface's launch variable before its properties file was
  written; 0.3.0 wrote the file first, and set the session variables before
  it planned the launch. `Session.environment` no longer carries the launch
  variables; `run` sets them after the files. A new integration test proves
  both failure cases in a real process.
- The two version integration tests computed their expected output with the
  code under test. They now copy the package into scratch, give it an
  authored version and a stamp, and assert text and JSON written out in the
  test. This closes the fault of the record looked for outside the package.
- The decisions integration test accepted any failure. It now requires the
  console's diagnostic to name a file the test wrote, which closes the fault
  of the dropped arguments. It skips where the image has no console.
- A new integration test runs the real `os.chown` with a uid and a gid that
  differ, by passing 0 as the caller's uid and a supplementary group of the
  runner. It closes the fault of the swapped uid and gid.
- A fixture of `test_contract.py` no longer inherits PyCharm's `/ide-config`.
  Two mirror tests cover a directory named `__init__.py` and the precedence
  of a component's variables. The integration helpers skip where the
  supervisor's signal calls are absent and never write bytecode.

Of the five faults that no test caught, three are now caught by integration
tests. The probe's timeout, twice, stays uncaught; the reviewer argues that a
test of it would depend on the clock, and proposes none. Of its own twelve
planted faults, four are caught by mirror tests, one by a legacy unit test,
five by integration tests, two by nothing. I planted the swapped owner
change and the dropped arguments again in the review worktree; each new test
failed on its fault and passed after the restore.

**What the review leaves for the owner.**

1. One difference from 0.3.0 remains. The rewrite creates every directory,
   sets the private modes and then changes the owners. 0.3.0 changed the
   owners directory by directory, then set the modes. The final state is the
   same; the state after a start that fails between the two is not.
2. Deviations from the rule in the code as merged, each named in PR #28's
   body: `ConsoleInstallation.child` checks a path, prints a notice and
   returns a callback that opens a socket; `DecisionTools.run` starts a
   program with the inherited environment; `prepare_filesystem` performs
   `os.chown` below the entry layer; `current_build_info()` and
   `is_built_distribution()` find the package without an argument; `run`
   branches twice on an answer of the session; the helper of the legacy
   `tests/test_contained_display.py` still patches; the autouse fixtures of
   `tests/conftest.py` still patch for every test.
3. Where the reviewer found the rule open to two readings:
   - Rule 1: whether reading a file or a socket at a path or address that was
     passed in is a read of the host. Rule 5 calls such a file a value; rule
     1's "only" can be read to forbid it.
   - Rule 1: "the one function that such a layer calls first" does not
     settle `main` to `run`, or `VersionCommand.run` to `current_build_info`.
   - Rules 2 and 3: whether a factory with no argument that names fixed
     paths, `ConsoleInstallation.of_image`, is allowed.
   - Rule 4: whether a helper below the entry layer may perform an effect
     that a decision returned.
   - Rule 5: whether a changed helper of an unchanged legacy test, or an
     inherited autouse fixture, makes a test "changed".
   - Rule 6: whether applying a returned boolean with `if` is a decision of
     the entry layer.
   - Rule 7: which evidence states "what the hosted gate does not catch": a
     list of tests not run, or planted faults.
4. The reviewer's proposals: run the three integration files in the hosted
   pull-request gate and count skips apart from passes; give release
   acceptance an environment with a console so the forwarding test does not
   skip there; keep a version check on the built executable itself; retire
   the display fixture and split four contract tests that make two calls.

**Validation on the merged branch, `83d238b8`, in the capsule.**
`nox -s tests`: 17 failed, 2961 passed; the 17 are the standing ones, by file
and count. The convention check: 102 legacy files, 1350 legacy tests, 53
conforming files, 0 breaches. In the review worktree: 157 mirror tests, 25
integration tests with no skip, 69 legacy tests of the neighbours, mypy over
341 files, all pass. Not run: `nox -s webconsole`, the end-to-end sessions,
`nox -s build` as one session, a built executable.

**Next action.** The owner reads PR #26 and rules on the open readings of
the rule; the rule's text changes only on that ruling. The review worktree
`~/worktrees/maintenance-review` is kept until then.

## PR #26 rewritten: host inputs are values, and no touched test patches — 2026-11-12

On 2026-11-11 the owner read the first judgment of the section below and
rejected its premise. The direction, in the owner's words: a value that an
inner module would be patched to supply, an environment variable for example,
"should have been a parameter at construction"; "only a very top layer does
the mapping", in a declarative style, with at most a small convenience method
that is obviously right; the inner module is "unaware that the value comes
from an OS env var"; a unit test "simply needs to construct regular values";
and classes exist "to bind values that are used again and again". The owner
then asked for PR #26 to be rewritten on those lines, with lessons and rules
to follow from the result. This section records the rewrite. It supersedes
judgments 1 to 3 of the section below; the product code of that section is
replaced, not kept beside the new one.

**Delivery.** The same branch and pull request,
`ws-maintenance/host-inputs-at-source` and
[PR #26](https://github.com/mycodespace-ai/devcapsule/pull/26).

**The product code.**

- `container_runtime/identity.py`: `CapsuleUser(identity, caller_uid)`
  replaces `foreground_command`. `command` wraps a child's command behind
  `gosu` for a root caller. `owner_changes` returns the `(path, uid, gid)`
  changes that give new directories to the capsule user. Nothing in the
  module reads the operating system.
- `container_runtime/filesystem.py`: `create_directories(plan)` creates the
  directories and returns the ones it created. `prepare_filesystem(plan, user)`
  performs the owner changes `CapsuleUser.owner_changes` decides, in a loop
  with no branch. `RUNTIME_ROOT`, added on 2026-11-11 so a test could patch
  it, is removed.
- `container_runtime/console.py`: `ConsoleInstallation(python, launcher_source)`
  holds the two image paths; `package_path` and `child` are its methods and
  replace `console_package_path` and `console_child`. `of_image()` builds the
  one at the image's fixed paths. `probe_address` is a public function.
- `container_runtime/session.py`, new: `Session(plan, job, user, console)`
  decides everything `run` used to decide inline: the filesystem plan, the
  surface's launch with the files and variables it needs, the variables to
  set given the existing ones, whether the contained display is shown,
  whether the JetBrains profile lock is held, the log settings, and the
  children in start order with their log files.
- `container_runtime/entrypoint.py`: `run` reads `os.geteuid()` and
  `os.environ` once, builds the session, and performs its answers in
  sequence. `log_rotation` and `logged_children` moved into `Session`.
- `console_tools.py`: `DecisionTools(in_capsule, console, runtime_plan_path)`
  with `command` and `run` replaces the two functions and their four optional
  parameters. `CheckoutDecisionsCommand.run` reads the environment variable
  and names the image's paths.
- `build_info.py`: `distribution_build_info(package_locations, pyproject_path,
  installed_version)` and `embedded_build_info(package_locations)` take every
  location as a value; `installed_version` is a function, asked only when
  needed, as before. `current_build_info()` and `is_built_distribution()`
  take no argument and name the running distribution's locations. The record's
  file name is inside the tested function. `build_info_text` is the text
  form `version` prints.

**The tests.** The mirror files of these units, and the three integration
files, hold no `monkeypatch` use; the files held 26 before. A test builds a
`CapsuleUser`, a `ConsoleInstallation` over files in its own directory, or a
`Session`, and asserts on what the call returns.

- The readiness probe is tested against a real socket on loopback. The 0.2
  second timeout, which only a stand-in connection could observe, is no longer
  asserted.
- `run`, `VersionCommand.run` and `CheckoutDecisionsCommand.run` have no
  mirror test. Three integration files start the real programs in a process
  whose environment the test builds: a headless session and an interactive
  one with a stand-in program where the IDE is installed, `devcapsule version`,
  and `project checkout decisions`.
- `tests/unit/devcapsule/commands/test_version.py` is deleted: its two tests
  patched `current_build_info`, and the text and JSON forms are now tested on
  `build_info.py`.

**Rule 5.** `tests/test_runtime_entrypoint.py` called `foreground_command`
and `prepare_filesystem` with their old signatures and patched
`identity.os.geteuid`. The whole file is refurbished: its 22 tests are in
the mirrors of `contract`, `filesystem`, `identity`, `session`, `entrypoint`,
`graphics` and `components/jetbrains`, and the file is deleted. `graphics.py`
and `components/jetbrains.py` declare `__all__` for that. The convention
check counts 102 legacy files and 1350 legacy tests, from 103 and 1372, with
0 breaches. Two consequences outside the mirror:

- `tests/test_contained_display.py`, legacy, imported three helpers from the
  deleted file. They are now defined in it, and its fixture patches
  `entrypoint.os.geteuid`. No test function of the file changed.
- `tests/conftest.py` patched `console.LAUNCHER_CONSOLE_SOURCE` for every
  test. No unit test reads that constant through an entry layer any more, so
  the patch is removed.

`tests/test_vscode_component.py` and `tests/test_eclipse_component.py`,
legacy, still call `run` under their own patches and pass unchanged.

**Evidence.** 43 faults were planted one at a time in a scratch copy: the 26
of 2026-11-11, placed where the same decision lives now, and 17 more in the
performing layer and the session.

| Caught by | Of the first 26 | Of all 43 |
| --- | --- | --- |
| the mirror files, which patch nothing | 19 | 26 |
| legacy unit files that reach `run` under patches | 2 | 4 |
| the integration files | 2 | 8 |
| nothing | 3 | 5 |

The hosted pull-request gate runs the first two rows: 21 of the first 26,
where the patched tests of 2026-11-11 caught 25. The five that no test
catches:

- the readiness probe's timeout made a hundred times longer, and removed;
- `checkout decisions` dropping its arguments, which shows only where the
  image has a console;
- the uid and gid swapped in the one `os.chown` call, which runs only for root;
- the stamped record looked for outside the package, which shows only in a
  built executable.

**Validation, in the capsule.** `nox -s tests`: 17 failed, 2959 passed; the
17 are the standing ones of the blocking bug, the same test for test as
before the rewrite. `nox -s typecheck smoke pex docs-contract`: all pass,
mypy over 341 files. The integration tests that need no Docker: 116 passed,
3 skipped, 1 failed; the failure is in `test_pex_runtime.py`, which runs the
existing `dist/devcapsule-local.pex` and finds the capsule's trust already
accepted, the family of the blocking bug. Not run: `nox -s webconsole`, the
end-to-end sessions, `nox -s build` as one session.

**Judgments taken for the owner.**

1. A lazy input stays lazy: `installed_version` is passed as a function, so
   a built executable does not read its installed metadata on every start.
2. `run` keeps its signature and stays the layer that reads the host. Two
   legacy files therefore keep passing without an edit; the alternative was
   to refurbish 644 more lines of unrelated component tests in this change.
3. The command classes are not given a constructor. The framework calls them
   as classes; changing that is a change to every command.
4. `display.py` and `diagnose.py` still read `os.geteuid`, a fixed socket
   directory and `CONSOLE_PYTHON` themselves. They were not in PR #18.

**Proposals, not implemented.**

- Run the integration tests that need no Docker in the hosted pull-request
  gate. Three of the files are the only tests of the layer that reads the
  host, and they take five seconds.
- Give the command framework a context that `cli.main` builds from the
  process, so a command reads `context.environ` and a test passes one.
- Apply the same change to `display.py`, whose legacy tests patch three names.

**Review.** PR #27 reviewed the code this section replaces. The partner
reviewed the rewrite as PR #28; see the section above, which also corrects
this one: the launch variable is no longer part of `Session.environment`, and
three of the five uncaught faults are now caught.

**Next action.** See the section above.

## PR #18's test-only parameters removed; the tests set the host at its source — 2026-11-11

Superseded in part on 2026-11-12: the product code and judgments 1 to 3 of this section are replaced by the section above.

On 2026-11-10 the owner asked for an independent assessment of
[PR #18](https://github.com/mycodespace-ai/devcapsule/pull/18), then asked
for its shortcomings to be fixed, by Pair Review with Codex and GPT-6 Astra
as the review partner. The assessment's findings, each measured on the tree
at the merge `b84b06e9`:

- PR #18 gave eight production signatures twenty keyword parameters that no
  production caller passes, so that no new test would patch a `devcapsule.*`
  attribute. Each test passed the parameter, so the branch that ships, the
  default, was run by no new test. Of six production faults planted in those
  defaults, the four retired legacy files had caught five; the whole unit
  suite after PR #18 caught none of the six.
- `entrypoint.run` forwarded `caller_uid` and `runtime_root` only when given,
  so that two legacy tests' `lambda *args: None` stand-in for
  `prepare_filesystem` kept working.
- `VersionCommand` and `CheckoutDecisionsCommand` carried test inputs through
  the command framework's group-context argument and told them apart by type.
- The hosted run was red on five consecutive pushes while the slice was
  reviewed, accepted and recorded as validated; both pairs had validated
  inside a capsule, where `/ide-config` exists.

Delivered on `ws-maintenance/host-inputs-at-source`, from `release-0.3.1` at
`2f1109db`, as [PR #26](https://github.com/mycodespace-ai/devcapsule/pull/26):

- `entrypoint.run`, `console_child`, `plan_filesystem`, `prepare_filesystem`,
  `foreground_command`, `VersionCommand`, `CheckoutDecisionsCommand` and
  `run_console_decisions` have their signatures of before PR #18 again:
  seventeen of the twenty parameters, the type aliases that served them and
  the private `_DecisionsInvocation` are gone, and `console_child` loses the
  `launcher_source` parameter PR #16 added in the same style. `run`'s body is
  the one 0.3.0 shipped. The one addition is a name for a fact,
  `filesystem.RUNTIME_ROOT`, `/tmp`.
- The mirror tests set each host input where the code reads it:
  the caller's uid, ownership changes and the readiness connection through
  `os.geteuid`, `os.chown` and `socket.create_connection`; the image's fixed
  locations through the public constants `CONSOLE_PYTHON`,
  `LAUNCHER_CONSOLE_SOURCE`, `RUNTIME_ROOT` and `RUNTIME_PLAN_PATH`; the
  environment with `monkeypatch`; and, for `run` alone, the supervisor, the
  display and the log setup by stand-ins. The code a test runs is the code
  that ships.
- `identity.py` has its mirror file. `images/contract.py` no longer calls the
  runtime's check at start a backstop for the recipe. The integration test of
  the wrapper's help builds a base without a console interpreter again.

Judgments taken, for the owner's review:

1. A production signature has a parameter only when production passes it.
   This reverses the choice recorded on 2026-11-08, that no refurbished test
   patches a `devcapsule.*` attribute. The tests patch public names only,
   and never a private one; the conforming tests merged on 2026-11-04 and
   2026-11-05 do the same (`status.read_metadata`,
   `runtime_artifact.current_build_info`).
2. `current_build_info` keeps its three parameters. The reason first
   recorded here, that a test cannot build the stamped record where the
   function looks for it, was wrong, and the review showed it: its test
   builds a package directory and replaces `files` at its lookup site. The
   parameters stay because the authored `pyproject.toml` is found through a
   private constant, which a test does not patch.
   `console_decisions_command` keeps the four it had before PR #18; its
   defaults are now run by the tests of `run_console_decisions`.
3. `commands/project.py` gets no mirror test: a mirror would oblige its
   public surface to be declared and `tests/test_project.py` to be retired
   in the same change. The one line by which `project checkout decisions`
   delegates is run by the integration file only.
4. The target is `release-0.3.1`, as it was for PR #18.

Pair Review (`Codex + GPT-6 Astra`,
[brief](evidence/2026-11-11-host-inputs-at-source/review-brief.md)) opened
[PR #27](https://github.com/mycodespace-ai/devcapsule/pull/27) (`PR26.1`),
accepted at `1b5d3fc7` without a round and merged at `60ad2c5a`. The review
started only after the hosted run of PR #26 was green, and read it again
before reporting. It found that the new sentence in `images/contract.py`
claimed more than the launcher enforces, since `_launcher.py` plans a
console when no label result is supplied, and reworded it; ended each
process-wide patch (`os.environ`, `os.geteuid`, `os.chown`,
`socket.create_connection`) with the action it serves; made the environment
test read the environment when the supervisor is made and assert the
graphics defaults; asserted the runtime directory under `/tmp` and not under
the constant the code reads; kept the console tools mirror to its own unit;
isolated the fake interpreter from Python startup settings; and added the
test of the default build-record lookup. Its own 13 planted faults were all
caught. GitHub runs no check on a pull request into a slice branch, so the
hosted run of PR #26 after the merge is the one that counts.

Evidence: 26 faults planted one at a time in a scratch copy of the tree and
run against the touched unit files. On the merged branch 25 are caught
there, among them the five that PR #18 had lost and the one no unit test
had ever caught, a built executable that never finds its stamped record.
The last, the command dropping its arguments, is caught by the integration
file only.

Validation in the owner's capsule, on the merged branch at `60ad2c5a`:
`nox -s tests` gives 17 failed and 2914 passed, the 17 of the
[blocking record](../../bugs/devcapsule/2026-11-10-unit-tests-read-the-capsules-mounted-launcher-settings.md)
and no other, as before the review at `8274a546` with 2913 passed; the
convention check counts 103 legacy files with 1372 legacy tests and 49
conforming files, 0 breaches; mypy is clean over 336 files; the CLI smoke
passes; the executable builds and its smoke passes; the documentation
contract holds over 249 pages; the console session gives 458 passed; the
integration file gives 10 passed. `nox -s build` as one session cannot pass
in this capsule while those 17 stand, so its parts were run one by one. Hosted run of PR #26: 2949 passed at
`9dc4acfe` before the review, 2950 passed at the merge `60ad2c5a`, none
failed in either. The commit of these records after it changes no input of
the suite.

Next action: the owner's review of PR #26 and of the four judgments. The
review partner's worktree, `~/worktrees/maintenance-review`, is kept until
the owner has decided.

Proposals not implemented, for the owner:

- *Unit Tests*, rule 2 or its companion: a parameter is added to production
  code for a test only when production passes it, and the default a release
  ships stays under a test of the gate.
- *Pair Review Loop*: a review is accepted, and a slice recorded as
  validated, only on a green hosted run of the head; the brief asks for it.
- The gate's smoke compares `version --json` of the built executable with
  the stamp the build wrote; today it reads the exit status only. The
  review's unit test proves the lookup, not the contents of a built
  executable.
- From the review: test the delegation of `project checkout decisions` in
  the gate when the owner orders the refurbishment of
  `tests/test_project.py`; decide whether the launcher's low-level default,
  a console planned without labels read, should stand.
- `WORKFLOW-LOCAL.md`, *Pair Review Loop In This Checkout*, rule 3 still
  names `/opt/devcapsule-gate` as the review partner's scratch, which the
  owner retired on 2026-11-04.

## The Python route becomes a list of inputs the suite is held to — 2026-11-10

The owner re-rated
[Markdown-only changes run the whole Python unit suite](../../bugs/devcapsule/2026-11-10-markdown-only-changes-run-the-python-unit-suite.md)
major and chose the wider fix: the hosted Python job runs only when a
changed file is in `.github/ci-python-inputs.yml`, and a guard in
`tests/conftest.py` fails any counted unit test that opens or lists a
repository path outside that list, so no test can come to depend on a file
the route skips. Branch `ws-maintenance/python-route-guard` from
`release-0.3.1` at `137c4591`. The legacy `tests/test_ci_reporting.py`, whose
filter test the change breaks, is refurbished whole under rule 5.

Judgments taken, for the owner's review: `docs/**` is listed as an input,
because one legacy scan reads all of `docs/` and counts on the hosted
runner, so docs-only pull requests run the suite until that scan is
retired; the routing tests are integration tests now and leave the hosted
job; the bug's target is set to 0.3.1 without the owner having named it.

Found on the way and added to the blocking record: inside the owner's
capsule one expected-to-fail unit test downloads 1.5 GB of vendor artifacts
on every run, which is most of the local gate's twelve minutes and what
fills `/tmp`.

PR #25. Hosted runs: the guard alone at `772c3e77`, 2976 passed with no
breach; the flip at `3bd6cc27`, 2947 passed, the new filter matching the 11
changed files under `devcapsule-src/` and `.github/` and none of the 5 under
`engineering-docs/`.

PR #25 is merged into `release-0.3.1` at `2f1109db`. Next action, on the
owner's word: the local gate's routing and the retirement of the `docs/`
scan.

## The pile of ideas, a workflow rule for 0.3.1 — 2026-11-10

Owner direction of 2026-11-10: a directory, `engineering-docs/pile-of-ideas/`,
holds one file per idea nobody has triaged, and `project-management` triages
it. The rule is topic 12.13 of `WORKFLOW.md` with its glossary entry, file
role, one sentence in topic 7.3, the 0.3.1 changes entry and the humane
paragraph; the packaged definition carries the same rules under *Pile Of
Ideas*, so adopters get it with 0.3.1. The owner chose to ship it in the
definition before it has been used here. Two ideas open the pile: the
recursive test machinery out of the adopter's executable, and a tiling
desktop with the IDE on the side. Branch `ws-maintenance/pile-of-ideas` from
`release-0.3.1` at `c4bd458b`; PR #23 to `release-0.3.1` is open for the
owner, and the merge to `main` follows it.

Finding, not caused by this slice and not diagnosed: `nox -s tests` in the
owner's capsule on this branch gives 17 failed, 2893 passed, and the same 17
fail on the untouched `v0.3.1-rc2` tree in the same environment. They are in
`tests/test_run_flow.py` (8), `tests/test_trust.py` (3),
`tests/configuration/test_contract.py` (2),
`tests/test_ide_requirement_override.py` (2),
`tests/test_capability_policy.py` (1) and `tests/test_owner_commands.py`
(1). None is among the tests marked expected to fail on 2026-11-04.

Diagnosed the same day: the capsule's read-only mount of the host's launcher
settings, where `devcapsule-base` and `vscode` were accepted on 2026-11-08;
all 17 pass with the mount hidden. Filed at the owner's direction as
[blocking for 0.3.1](../../bugs/devcapsule/2026-11-10-unit-tests-read-the-capsules-mounted-launcher-settings.md).
Next action: make the isolation fixture a private home; no fix started.

Also filed the same day, reported by the owner:
[Markdown-only changes run the whole Python unit suite](../../bugs/devcapsule/2026-11-10-markdown-only-changes-run-the-python-unit-suite.md),
minor, no target. Next action: the owner chooses among the fix notes.

## Candidate 2 (`v0.3.1-rc2`) published and verified — 2026-11-10

After the owner merged PR #20 (`eb8ff8cf`) and PR #21 (`3ea05e68`) into
`release-0.3.1`, `nox -s integration` passed on `3ea05e68` (`40` passed, `3`
skipped in `39.65s`, recorded at `be0140ca` in `test-runs.json`). Pre-candidate
PR #22 (`4PR-3-release-0.3.1` -> `main`, keeping `main` at `0.3.2.dev0` while
preserving `_webconsole_bundle.zip` in `pyproject.toml`) merged at `aabace3c`.

- Tagged `v0.3.1-rc2` on `be0140ca19b426cc9eea4dafa1a8958826d20c56` (`mainline`,
  zero unintegrated commits, `0.3.1rc2`). Hosted workflow run
  [`42734994462`](https://github.com/mycodespace-ai/devcapsule/actions/runs/42734994462)
  passed (`2,929` unit passed, `66` deselected, `1` xfailed, `1` xpassed;
  packaging integration `40` passed, `3` skipped in `54.14s`) and published the
  non-draft [prerelease](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.3.1-rc2).
- Downloaded into `/home/devcapsule/.cache/devcapsule-releases/v0.3.1-rc2`
  (`devcapsule.pex` SHA-256 `2c3ace0f2f5b94ef4dfce9f568a09cf00ce045964fbbf6bf90ff06b1fe54a5d4`,
  `version --json` `0.3.1rc2` at `be0140ca…`) and closed both remaining
  candidate-gating bugs:
  - [`2026-11-08-codex-npm-metadata-exceeds-16-mib.md`](../../bugs/devcapsule/2026-11-08-codex-npm-metadata-exceeds-16-mib.md):
    `origin/component-status` (`0bc31c64`, `2026-11-10T00:58:45Z` from
    `aabace3c`) reports Codex `ok` with `consecutive_failures: 0` and candidate
    `0.167.0`; `devcapsule.pex project init` + `project versions check` on a
    fresh adopter project with empty `DEVCAPSULE_CONFIG_HOME` locked `codex
    0.167.0` and `claude-code 2.1.321` (`embedded-33`) and reported both
    `available` live.
  - [`2026-11-08-webconsole-changes-do-not-ship-without-a-base-rebuild.md`](../../bugs/devcapsule/2026-11-08-webconsole-changes-do-not-ship-without-a-base-rebuild.md):
    `_webconsole_bundle.zip` extracted from the downloaded `v0.3.1-rc2`
    `devcapsule.pex` and served on the pre-PR-#12 base interpreter
    (`/opt/devcapsule-webconsole/venv/bin/python`) against that non-DevCapsule
    project answered `200 OK` on `/files`, `/api/project/tree`, and
    `/api/project/raw`, and `307` (`Location: /files`) on `/filetree`;
    `is_built_distribution()` returned `True`, leaving `console_development_source()`
    empty by default on DevCapsule checkouts.
- Also updated this capsule's persistent `/home/devcapsule/.gemini/config/AGENTS.md`
  co-author address from `<noreply@google.com>` (unclaimed on GitHub, no commit
  avatar) to Google's official Gemini GitHub App noreply address
  `<176961590+gemini-code-assist[bot]@users.noreply.github.com>` at the owner's
  request.
- Planned next step: await the owner's rulings on Mac/arm64 published
  executables, the compatibility feed's website path, and whether Antigravity
  CLI stays held at `1.4.12` for `0.3.1`; then run the end-to-end test selection
  on the accepted candidate (*Release Policy* rule 10), write `notes.md`, run
  `release-docs.py promote 0.3.1`, and prepare final `v0.3.1`.

## Agent CLI freshness refresh for 0.3.1 candidate 2 (`embedded-33`) — 2026-11-09

Stacked on PR #20 (`ws-maintenance/codex-npm-metadata` at `8f458a12`) as
`ws-maintenance/0.3.1-agent-freshness`:

- Rechecked live vendor pointers on 2026-11-09: Codex `0.167.0`, Claude Code
  `2.1.321` (up from `2.1.319` at the 2026-11-07 cut after Anthropic's model
  launch), and Antigravity CLI `1.5.3`.
- Downloaded and cryptographically verified both `linux-amd64` and
  `linux-arm64` artifacts for Codex `0.167.0` (against npm SHA-512 SRI:
  meta `e858522a…`, `linux-x64` `2dc9aa87…`, `linux-arm64` `e24d7b6f…`) and
  Claude Code `2.1.321` (against `2.1.321/manifest.json` SHA-256: `linux-x64`
  `426c3381…`, `linux-arm64` `6bea0633…`).
- Verified offline layout, seeded configuration (`config.toml` /
  `settings.json`), `--version` (`codex-cli 0.167.0`, `2.1.321 (Claude Code)`),
  and `--help` inside `mycodespaceai/devcapsule-base:v0.3.0-base-20261031`
  (`--network none`) using `materialization.npm_install_step`.
- Advanced `resolution_matrix.py` to `embedded-33` (appending `_CODEX_0_167_0`,
  `_CLAUDE_CODE_2_1_321`, and their `_VerifiedEdge` entries while keeping all
  prior pins), added matching `linux-arm64` entries in
  `components/linux_arm64_pins.py`, and regenerated all 11 golden locks.
- Held Antigravity CLI at `1.4.12` (surfaced to the owner): advancing
  `antigravity-cli` alters four literal `"1.4.12"` assertions in `1,396`-line
  legacy `tests/test_project_init.py` (documented in
  `2026-10-31-release-dependent-test-fixtures.md`), which *Unit Tests* rule 5
  requires refurbishing whole.
- Planned next step: once PR #20 and this stacked freshness PR merge into
  `release-0.3.1`, run `nox -s integration` on `release-0.3.1` (recording
  `test-runs.json`), merge `release-0.3.1` into `main` through a throwaway
  `4PR-3-release-0.3.1` PR keeping `main`'s `0.3.2.dev0` version files, and tag
  `v0.3.1-rc2` on the owner's word.

## Codex npm registry metadata > 16 MiB fix for 0.3.1 candidate 2 — 2026-11-09

After the owner merged stacked PRs #18 (`b84b06e9`) and #16 (`f2bae5cb`) into
`release-0.3.1`, the owner directed fixing
[the Codex npm metadata cap bug](../../bugs/devcapsule/2026-11-08-codex-npm-metadata-exceeds-16-mib.md)
first, followed by the agent CLI freshness upgrade (noting Anthropic's new model
launch; live vendor pointers read 2026-11-09: Codex `0.167.0`, Claude Code
`2.1.321`, Antigravity CLI `1.5.3`) and cutting `v0.3.1-rc2`.

On `ws-maintenance/codex-npm-metadata` (from `release-0.3.1` at `f2bae5cb`):

- `NpmChannel._metadata` in `devcapsule/components/npm_channel.py` sends
  `Accept: application/vnd.npm.install-v1+json` when `version == ""` (`check()`),
  keeping full single-version fetches in `select()` and the 16 MiB cap intact,
  and exposes `__all__` plus an optional `opener` parameter for pure unit tests
  while preserving `urlopen` module-level compatibility for legacy
  `test_distribution_channels.py` and `test_version_sets.py`.
- Added 6 single-action Hoare-triple unit tests in
  `tests/unit/devcapsule/components/test_npm_channel.py` (`45` conforming files,
  `104` legacy files, `0` breaches).
- Verified live against `https://registry.npmjs.org/@openai%2Fcodex` (`5,456,187`
  bytes / `5.20 MiB`, `5,786` versions): `CodexComponent().distribution_channel().check("0.166.0", ...)`
  returns `0.166.0` `available` and candidate `0.167.0` `available` on both
  `linux-amd64` and `linux-arm64`.
- Planned next step: open PR to `release-0.3.1`, prepare the agent CLI freshness
  upgrade slice (`0.167.0` / `2.1.321` / `1.5.3` across `linux-amd64` and
  `linux-arm64`), merge `release-0.3.1` to `main`, and cut `v0.3.1-rc2`.

## Blocking 0.3.1rc1 finding and D-0017 fix: launcher-delivered web console (stacked on PR #18) — 2026-11-08 / 2026-11-09

Validating `v0.3.1-rc1` (`accdec5b`) inside a running capsule found that
`GET /files`, `GET /filetree`, and `GET /api/project/tree` all returned `404`.
Two couplings caused the failure: `devcapsule.pex` did not carry
`devcapsule-webconsole/` (so adopter capsules ran the pre-PR-#12 package baked
into the pinned `linux-amd64` and `linux-arm64` recipe-11 bases), and
`console_development_source()` unconditionally put a mounted DevCapsule
checkout's `devcapsule-webconsole/` first on `PYTHONPATH` (shadowing built
candidates on older branches and masking missing delivery on `release-0.3.1`).
Filed as [the blocking bug record](../../bugs/devcapsule/2026-11-08-webconsole-changes-do-not-ship-without-a-base-rebuild.md)
on `ws-maintenance/webconsole-delivery` (local `main` fast-forwarded 122
commits to `origin/main` `46ded16d`, `git cherry` clean).

The owner answered both design decisions through the capsule console, recorded
in [D-0017](../../decisions/product/d-0017-launcher-delivers-web-console-package.md)
and [R-CONSOLE-001](../../requirements/product/r-console-001-capsule-web-console.md):

1. `console-delivery = launcher-package`: `scripts/build-pex.sh` treats
   `devcapsule-webconsole/` as a tracked clean build input and embeds
   `devcapsule/_webconsole_bundle.zip` inside `devcapsule.pex` via
   `devcapsule/webconsole_bundle.py`; `materialization.py` extracts and installs
   `/opt/devcapsule/webconsole` read-only alongside
   `/opt/devcapsule/bin/devcapsule.pex` (bound to `runtime.pex-sha256` in
   formation identity); `container_runtime/console.py` and `console_tools.py`
   share `console_package_path` (`console.source_path` ->
   `/opt/devcapsule/webconsole` -> `/opt/devcapsule-webconsole`), while the host
   launcher settles interpreter compatibility via `WEBCONSOLE_RECIPE` (`11`).
2. `self-hosting-override = source-or-opt-in`: `is_built_distribution()` in
   `build_info.py` distinguishes built executables from source runs;
   `console_development_source()` leaves `console.source_path == ""` by default
   for built executables even on a DevCapsule checkout, keeps automatic checkout
   mounting for unbuilt source runs, and honors `DEVCAPSULE_DEV_WEBCONSOLE`
   (`1`/`true` or `0`/`false`).

Reviewed under Pair Review by `Claude Code + Claude Fable 5.1` in
[PR #17](https://github.com/mycodespace-ai/devcapsule/pull/17) (`PR16.1`,
[brief](evidence/2026-11-08-webconsole-delivery/review-brief.md)), accepted at
`e23e22c7` without a round and merged at `9919f4ce`. PR #17 unified
`console_package_path` and dropped the dead `psutil` probe, masked
`external_attr >> 16` with `stat.S_IFMT` in `extract_webconsole_bundle` while
pinning `match=` on every refusal test (`99%` bundle coverage), tightened
`DEVCAPSULE_DEV_WEBCONSOLE` to `1`/`true`/`0`/`false`, and aligned `D-0017` and
the bug record. Per subsequent owner decision (`2026-11-08-stacked-legacy-tests`:
`legacy-marker-scope = retire-four-plus-gate`,
`stacked-delivery-branch = force-push-pr-16`,
`psutil-probe-in-pr1 = drop-in-pr1`), `ws-maintenance/webconsole-delivery` was
then rebased onto [PR #18](https://github.com/mycodespace-ai/devcapsule/pull/18)
(`ws-maintenance/webconsole-legacy-tests`) so all new `D-0017` unit tests extend
the refurbished mirror modules with zero legacy/mirror test twins and zero
`devcapsule.*` attribute patches (`test_pycharm.py` untouched).

Stacked gates on `ws-maintenance/webconsole-delivery` passed: `nox -s build`
(mypy clean across `332` files, `0` unit-convention breaches across `104` legacy
files holding `1,387` legacy tests and `44` conforming files, `2,904` unit tests
passed at `89%` total coverage, `smoke_pex`, `249`-page content contract),
`nox -s integration` (`40` passed, `3` skipped), `nox -s webconsole` (`458`
passed), and a live HTTP check on this capsule's pre-PR-#12
`/opt/devcapsule-webconsole/venv/bin/python` serving `/files` (`200`),
`/filetree` (`307` -> `/files`), `/api/project/tree` (`200`), and
`/api/project/raw?path=hello.txt` (`200`) from `dist/devcapsule-local.pex`
against a non-DevCapsule project. Three remaining proposals from PR #17 stay
queued for `main` follow-up (PR #17's fourth proposal, migrating private
`materialization` test imports, was completed in PR #18): (1) declare `__all__`
on `launch/pycharm/_launcher.py` for its pre-existing mirror test file; (2)
share a single "one member by suffix" PEX zip helper between
`read_pex_build_info` and `extract_webconsole_bundle`; and (3) add a test tying
`WEBCONSOLE_RECIPE` to `BASE_RECIPE_VERSION` and
`devcapsule-webconsole/requirements.in`. Planned next step: await the owner's
merge of PR #18 into `release-0.3.1` followed by PR #16 into `release-0.3.1`,
then implement the Codex 16 MiB npm cap slice before `v0.3.1-rc2`.

## Whole-file legacy test retirement and 4-file refurbishment for 0.3.1, by Pair Review — 2026-11-08

Reviewing the initial `0.3.1` web-console delivery PR (#16), the owner noted
that per-function shrinkage under *Unit Tests* rule 5 had left two
`test_materialization.py` files side by side (and 38 mirror files with only
two retired legacy files across the tree). By owner decision
(`2026-11-08-stacked-legacy-tests`: `legacy-marker-scope = retire-four-plus-gate`,
`stacked-delivery-branch = force-push-pr-16`, `psutil-probe-in-pr1 = drop-in-pr1`),
this prerequisite slice (`ws-maintenance/webconsole-legacy-tests` ->
`release-0.3.1`) tightens rule 5 and its gate checker so legacy unit-test
files are retired whole when touched or mirrored, and refurbishes all four
legacy files touched by the web-console delivery slice (`test_build_info.py`,
`test_console_runtime.py`, `test_console_tools.py`, and
`test_materialization.py`), dropping legacy files from `108` to `104`
(`1,445 -> 1,387` legacy tests, `-58`) and raising conforming files from
`34` to `43`. Each touched module declares `__all__` and exposes explicit
input/collaborator parameters (`current_build_info`, `VersionCommand.invoke`,
`console_child`, `plan_filesystem`, `entrypoint.run`, `run_console_decisions`,
`CheckoutDecisionsCommand.invoke`) so no refactored test patches
`devcapsule.*` attributes; the dead per-start `import psutil` subprocess
probe in `console.py` is removed (`WEBCONSOLE_RECIPE` 11 on the host already
gates console planning).

Pair Review (`Claude Code + Claude Fable 5.1`, [brief](evidence/2026-11-08-webconsole-legacy-tests/review-brief.md))
opened [PR #19](https://github.com/mycodespace-ai/devcapsule/pull/19)
(`PR18.1`), accepted at `4aac5dfc` without a round and merged at `a1aad17f`:
completed `__all__` in `container_runtime/console.py`,
`container_runtime/entrypoint.py`, and `materialization.py`; removed a dead
`subprocess` import in `commands/project.py`; aligned rule 5, its companion,
`engineering-docs/development/unit-tests.md`, and the checker diagnostic on
basename pairing and mirror test deletions (4 new checker tests); added an
`environ` isolation test in `test_entrypoint.py`; and restored interpreter-path
matching in `test_console_tools.py`. Hosted CI on `e301367d` caught a
capsule-masked host-filesystem leak in `test_entrypoint.py` (`make_plan`
inherited `pycharm_runtime_template()`'s `/ide-config` state slots and
`/tmp/devcapsule-jetbrains.properties`, which existed inside the PyCharm
capsule but raised `PermissionError: '/ide-config'` on GitHub Actions); fixed
by rooting `make_plan`'s `state_slots` and `properties_path` under `tmp_path`
and implementing PR #19's third proposal (`runtime_root`, `caller_uid`, and
`configure_logs` seams across `filesystem.py`, `identity.py`, and
`entrypoint.run`, with `__all__` on `filesystem.py` and `identity.py` plus
mirror unit tests in `test_filesystem.py` so the unit tests touch no host
paths, `os.geteuid()`, `os.environ`, or the root logger). Two unimplemented proposals from PR #19 remain
recorded for later owner review: pairing legacy files with mirrors by imported
`devcapsule.*` modules rather than file name alone, and descending into nested
`Test*`-in-`Test*` classes in `_test_functions`. Gate passed (`330` mypy files,
`0` breaches across `104` legacy / `1,387` legacy tests and `43` conforming
files, `2,842` unit passed, `458` webconsole passed, `249` contract pages;
`nox -s integration`: `36` passed, `1` skipped).
[PR #18](https://github.com/mycodespace-ai/devcapsule/pull/18) is ready for
owner merge into `release-0.3.1`, with PR #16
(`ws-maintenance/webconsole-delivery`) stacked directly on top.

## Slice 2 of 0.3.1: the web console's Files page, by Pair Review — 2026-11-08

The owner asked how hard a file browser in the web console would be,
heard the answer, and ordered it as a slice of 0.3.1 with the pairs
reversed from the usual: the Antigravity + Gemini 4 Argon (High) pair
implementing, the Claude Code + Claude Fable 5.1 pair reviewing. The
implementor brief, written by the reviewer's pair for the owner, decided
the shape: a listing route `/api/project/tree`, a page at `/files` with
`/filetree` redirecting to it, byte ranges and a `download=1` disposition
on the raw route, media types for well-known extensions, nothing hidden,
no library, no editing. The implementor delivered PR #12 against
`release-0.3.1` in five commits with 84 new console tests and a Node page
test, all four gates green. The review, PR #13, found one defect: the raw
route carried a branch that detected whether a test had replaced
`read_project_bytes` and read the whole file through it, written to keep
one existing test green under the brief's rule against touching existing
test files; the reviewer removed the branch and repointed that test at the
streaming open. A live smoke against a standalone console confirmed the
206 bytes, the 416, the disposition and the redirect. The implementor
accepted at `49bb2e8e` without a round, merged PR #13 at `83949a30`, reran
the gate on the merged branch (458 console tests, 2825 unit tests, 0
breaches, 249 contract pages) and handed PR #12 to the owner at
`61446044`. Both briefs are under
`evidence/2026-11-08-console-files-page/`. Two proposals were left for a
later change: a structured answer when the tree route is asked about a
file, and `Last-Modified` with `If-Range` on the raw route.

## Release 0.3.1 cut — 2026-11-07

The owner's decision, once the website's links named the organization:
"let's cut the release 0.3.1 as we have plenty for a minor release: we have
the mac platform ability and we have some the wrap functionality". Recorded
in [the scope and cut decision](2026-11-07-decision-release-0-3-1-scope-and-cut.md);
the release work lives in [the 0.3.1 overview](../../releases/v0.3.1/README.md)
with [the bug table](../../releases/v0.3.1/bugs.md) and
[the changelog since 0.3.0](../../releases/v0.3.1/changelog.md).

Done on `release-0.3.1`, cut from `main` at `31e8fec7`, the merge of PR #7:
the version set to 0.3.1 by `nox -s bump` as the branch's first commit; the
`devel` entry of `docs/versions.yaml` declaring `source-version: "0.3.1"`
on the branch alone, as 0.3.0 did; the decision record, the overview, the
bug table, the changelog and the index entries; the registry row and this
file. The agent freshness review read the vendors on 2026-11-07: Codex
0.167.0, Claude Code 2.1.319 and Antigravity CLI 1.5.3 are ahead of the
pins 0.166.0, 2.1.314 and 1.4.12; the attempt is a slice of the cycle.

Found at the cut, from PR #338's note and confirmed against the archive:
the amd64 Eclipse closure pins `libsoup-3.0` build `3.4.4-5ubuntu0.8`,
which Ubuntu replaced with `0.10` on 2026-10-08; the two URLs return 404
and the archive serves `0.10` for amd64, the build the arm64 closure
already pins. [The bug record](../../bugs/devcapsule/2026-11-07-eclipse-amd64-libsoup-urls-return-404.md)
is filed as major for 0.3.1: an adopter who requires Eclipse on a Linux
host with an empty cache cannot acquire it. Fixed on the release branch on
2026-11-07 by the owner's ruling, the cycle's first slice: both packages
at `0.10`, hashes from the signed index, matrix `embedded-32`, golden
locks regenerated; closed when a fresh acquisition succeeds on candidate 1.
The owner also asked for a first cut of how the pin promise is reconciled
with an archive that recycles its files; that proposal is a design matter
for the owner, outside the release.

The full gate passed on the branch, `nox -s build`: 2825 unit tests, mypy
over 323 files, the conventions gate, the smoke, the local PEX, the web
console, the content contract at 249 pages. The integration session, run
before the candidate as rule 9 asks, failed three of eighteen on its first
run: the fixture repository of the clean-revision build test lacked the
compatibility policy that `build-pex.sh` embeds since PR #3, a break on
`main` the candidate workflow would have found at the tag. Fixed at
`7570b14e`; the conventions gate then refused the change to the legacy
file, and the test moved at `3aa21dc0` to `test_build_pex.py`, four
tests of one contract each; 26 passed, recorded in the release's
`test-runs.json`.

Three rulings are asked of the owner before candidate 0, in the overview:
whether 0.3.1 publishes a macOS or an arm64 executable, where the
compatibility feed lives on the website's domain, and whether the Eclipse
repin is the cycle's first slice. The full gate, the integration tests and
their record are done; `main` reopened at `0.3.2.dev0` through PR #8 and the
release branch reached `main` through PR #9 from the throwaway copy, both
merged by the owner on 2026-11-07. On the owner's word of the same day,
`v0.3.1-rc0` was tagged on `8bcee1d0`; the backend run passed, the
prerelease is public with its three assets, and the download verified its
checksum and version. The candidate record is under *Candidates* in the
overview; the hosted run's integration result is the second entry of
`test-runs.json`. The cycle's slices wait for the three rulings.

## Rule 2 names the isolation criterion — 2026-11-06

Before the repair of the seventeen tests expected to fail, the owner asked
for a shared understanding of unit, integration and end-to-end tests, in
general and as the repository defines them, and then reaffirmed the
general criterion that *Unit Tests* rule 2 had left implicit: a unit is
tested in isolation, from no service even a local one, from no clock,
from no other process whose work the test does not fully control; a
digest of a file the test wrote is fine, a Docker build never is. The
agent's refinement, taken: the criterion is that the outcome is a
function of inputs the test constructs; a unit that needs the time takes
it as a parameter; another program runs in a unit test only when running
it is the unit's contract and the test controls its inputs; what can be
computed in process, a digest among them, is computed there; a test that
needs a program for what the program does is an integration test. Rule 2
gained those sentences, the humane companion its paragraph, and the
unit-tests guide its summary, on the branch
`ws-maintenance/unit-test-isolation-rule`.

The same conversation settled the integration tests. The owner preferred
the ordinary meaning to the local one: a subsystem tested together with
the real external things it uses, the services it does not test faked;
Docker commands are allowed, and the guide's "without Docker" was the
hosted runner's limit written into a definition. The type check and the
documentation contract are gate checks, not tests. A `docker` marker names
the need, and the candidate workflow's selection became `integration and
not docker`. The owner then ruled that the integration tests run before a
candidate is produced: in the workflow where they can, and otherwise with
a run record the workflow can find and check,
*Release Policy* rule 9. The agent proposed the record's place and
fields, `engineering-docs/releases/vX.Y.Z/integration-runs.json` with the
source revision, the selection, the environment, the operator, the date
and the result; the workflow's check of it is the next slice, after the
owner confirms the shape.

For the end-to-end tests the owner asked for a synthesis of the general
practice with the local rules, so that nothing general is left out, and
ruled: on demand, at least one for every release, the release notes
naming the tests run and arguing a subset, with an executable forcing
function. The guide gained the nine rules, two of them new in words, the
deadline as the only wait and the rerun as a finding; *Release Policy*
rule 10 states the release obligation; the record of rule 9 became the
test-run record of both kinds, `test-runs.json`, with the candidate's
checksum on end-to-end entries, a notes section rendered from it, and a
check at the final tag. Schema, renderer and check are one implementation
slice with the rule 9 check. The owner then asked whether the last
candidate and the final are identical; checked on 0.3.0: `v0.3.0-rc9` and
`v0.3.0` point at the same commit, `475427da`, the workflow rebuilds the
final under its own version and proves the same source, frozen inputs
and base references against the accepted candidate's manifest, so the
bytes differ, `413b1d45` against `f59e05cd`, while everything that went
into them is the same. Hence the record lives on `main`, read as the
acceptance record is, keyed by source revision for integration runs and
by the candidate's checksum for end-to-end runs; a record in the tagged
revision would force a commit after the one the candidate was built from.

The seventeen stand as follows on 2026-11-06, after the sample
submodules left the tree: sixteen of the moved tests fail inside a capsule
as expected, thirteen for the mounted settings and three for the live
repository configuration; the three scope-word tests pass now that no
virtualenv sits under the resources; the workflow-parity test of
`tests/test_workflow_bootstrap.py`, marked non-blocking since 2026-08-22,
fails because the root and the packaged `WORKFLOW.md` differ; the
coordination claim test of 2026-09-22 passes when its two calls fall in
the same second. The repair is planned against the criterion above and
waits for the owner's rulings on its slices.

## The compatibility feed: website address, override, cache, built-in snapshot — 2026-11-05

Owner ruling: from 0.3.1 and its candidates the feed is read from the
website's domain, not from a repository; the address is overridable from
the command line for a check against the test site; the last successful
fetch is cached; a snapshot is built into the launcher; and under no
circumstances does a launcher fail to start because the feed cannot be
fetched. Checked first: the last point already held, the fetch being
bounded, caught and off the ordinary start path, and the cache existed per
project. The override and the snapshot did not exist.

Delivered on `ws-maintenance/status-feed-fallbacks`:

- `component_status.FEED_URL` is
  `https://devcapsule.mycodespace.ai/status/compatibility-v1.json`;
  `DEVCAPSULE_STATUS_URL` overrides it for every check and
  `project versions check --status-url` for one.
- The cache moved from each project's state to the cache home,
  `~/.cache/devcapsule/compatibility-v1.json`, so a new project starts from
  the newest feed the machine has seen. Lookup order: fetched, cached,
  built in; the report names the source.
- `scripts/build-pex.sh` generates the snapshot from
  `component-status/policy-v1.json` with the publisher's new
  `--without-probes`, asking no vendor, and packages it as
  `devcapsule/_compatibility-v1.json`. A snapshot is not a publication: its
  advisories apply within their own review windows, while a fetched or
  cached feed stays bound to its three-day validity.
- Unit tests in the `component_status`, `component_status_publisher` and
  `commands/versions` mirrors, against constructed feeds, no network.

Blocked, and the owner's ruling is needed before the first 0.3.1 candidate:
the website path does not exist yet. The production site is a promoted
candidate deployed whole by `deploy-pages`, so a file refreshed daily
cannot ride on it without changing how the site is published. Two ways
keep the ruling that the feed lives on the website's domain: the
component-status workflow pushes the feed into the website repository and
that repository's publish workflow redeploys production on such a push,
daily; or a subdomain, `status.devcapsule.mycodespace.ai`, served by a small
Pages repository the workflow pushes to. Until one exists, a 0.3.1 launcher
falls back to its cache, then its snapshot, on every check.
## Integration tests leave the gate — 2026-11-05

Owner ruling: the integration tests run on demand, as the end-to-end
suites do, never inside `nox -s build`, `nox -s tests` or a plain
`pytest`. The unit selection already deselected them through the
`integration` marker; `build` ran them through its packaging step. That
step is removed; `nox -s integration` stays as the on-demand session and
the release workflow keeps running them against the release executable.
`WORKFLOW-LOCAL.md`, the developer brief and the integration-test document
say so.

## The website and sample repositories move too — 2026-11-05

The production site went dark with a 404 from GitHub: the custom domain
had disappeared from the website repository's Pages settings while its
DNS and its last deployment were sound, and putting it back on a
repository under the personal account was refused, which is what the
organization's verification of `mycodespace.ai` does to any repository
outside it. At the owner's direction, the website repository was
transferred to the organization on 2026-11-05, keeping its settings, with
GitHub redirecting the old name. The five sample repositories were
transferred with it and transferred back the same day: the owner ruled
that no sample project moves, so they stay under the personal account
and the organization holds `devcapsule` and `devcapsule-website` only. The
production domain was set on `mycodespace-ai/devcapsule-website`, the last
promoted candidate was redeployed there, and the site answers again. The
owner then changed both DNS records to the organization's Pages host.

The owner ruled the same day that the sample projects are no longer
submodules of this repository: which samples users get to try DevCapsule
with, and in what form, is decided later, and probably not as submodules.
The branch `ws-maintenance/submodules-in-organization` therefore removes
the four sample gitlinks and their `.gitmodules` entries, with the pytest,
mypy and unit-test-gate exclusions that existed only for them, and points
the one remaining submodule, the website, and the two workflows that fetch
it at the organization.

One link in the publishing chain is broken by the move and is not yet
fixed: the promotion script of the website repository,
`scripts/candidate.mjs`, downloads candidates from
`ccozianu/devcapsule`. That is not a redirect: the personal repository
still exists, since this one was migrated branch by branch rather than
transferred, and a candidate built by the organization's repository
never appears there. The next promotion needs the script pointed at
`mycodespace-ai/devcapsule` first, a change in the website repository
together with its records that name the old owner. For the same reason
a checkout whose `origin` still names the personal repository pushes
there, silently; remotes are repointed by hand.

## The repository moves to the `mycodespace-ai` organization — 2026-11-05

The owner created the free organization `mycodespace-ai` and the empty
repository `mycodespace-ai/devcapsule`, and ruled the move branch by
branch: what git holds is preserved, nothing else. The reason is the
merge queue, which GitHub grants only to repositories an organization
owns; a personal repository can require a check on the pull request's
head but cannot run that check on the merged result before landing it.
`PR #338` merged with a red check and the seventeen tests of the section
above reached `main` the same way.

What moved on 2026-11-05: 26 branches, every one the old repository had
except the two stray `upstream/*` refs, and 44 tags, every one except the
`website-candidate-*` build tags. `main` is the default branch; merge
commits are the only merge method, deleted branches on merge and
auto-merge are on. Ruleset 26585527 guards `main`: no deletion, no force
push, changes through a pull request only, the `ci-gate` check required,
and the merge queue required, so a pull request enters the queue when
`ci-gate` is green on its head and lands only when `ci-gate` is green on
the merge commit the queue builds. `tests.yml` already runs on
`merge_group` and confines coverage publication to the pull request run,
so the workflow needed no change for the gate. The old repository had no
Actions secrets or variables to carry.

What did not move: the issues, the closed pull requests and the stars stay
at `ccozianu/devcapsule`, and the records keep linking to them. There is
no redirect. The website and the sample-project submodules are separate
repositories still under `ccozianu`, so `.gitmodules` is unchanged.

This branch renames the repository everywhere the live code and
documentation name it: the coverage and component-status workflow
conditions, the launcher's release page in `images/contract.py` and in
the settings-admission message, the component-status feed and page, the
trust note, the promotion script's default, the READMEs, the platform and
update docs, the compare link in `WORKFLOW-LOCAL.md` and the canonical
URL in the root status. The one legacy test asserting the release URL,
`test_minimum_refusal_precedes_content_and_command_diagnoses`, moved into
the `storage` mirror with the new URL and a docstring; the legacy test
data naming the old repository in `test_pycharm.py` and `test_wrap.py`
is left as data.

Open for the owner's ruling:

1. Launchers already shipped, 0.3.0 included, check for updates against
   `ccozianu/devcapsule` releases and read the compatibility feed from its
   `component-status` branch. Without a redirect they keep doing so. Either
   0.3.1 is also published there, with the feed branch kept current on both
   repositories for a while, or 0.3.0 users update once by hand. The old
   repository cannot be archived before this is ruled.
2. The Pages site `test-devcapsule.mycodespace.ai` is served by the old
   repository. The new one has no Pages site yet; the domain's DNS record
   must point at `mycodespace-ai.github.io`, then the domain is removed
   from the old repository and set on the new.
3. Whether `devcapsule-website` and the sample-project repositories move
   too. If they do, `.gitmodules`, the submodule URLs in the workflows and
   the website's own records follow in a second slice.
4. Every checkout renames its remotes; the owner's wrap checkout had the
   organization as `upstream` already.

## Seventeen tests expected to fail for reading the capsule — 2026-11-04

The owner ran the unit suite in the capsule after syncing
`ws-wrapped-projects/wrap` with `main` at `cc8f1288`: 17 failed, 2809
passed. A clean checkout of `main` fails the same tests, so no workstream
broke them; each reads a precondition from outside the test, which *Unit
Tests* rule 2 forbids. The owner's disposition: mark every one of them
expected to fail with the reason `TODO: fix the wrong approach to testing`
and assign the fix to this workstream. Three causes:

1. **The capsule's mounted launcher settings.** Inside a capsule
   `mounted_settings_path` in `devcapsule/runtime_configuration.py`
   answers `/etc/devcapsule/home/settings.toml` whenever the launch context
   file exists, and the owner's capsule has accepted the Claude Code
   download there. `private_user_directories` in `tests/conftest.py`
   redirects `HOME` and the XDG variables but has no hold on that path, so
   every test that assumes no accepted vendor channel sees one. Pointing
   `HOME_PATH` at an empty directory makes them pass. Thirteen tests:
   six in `tests/test_trust.py`, three in
   `tests/test_capability_commands_v2.py`, one each in
   `tests/test_capability_minimums.py`, `tests/test_console_channel.py`,
   `tests/test_environment_realization.py` and `tests/test_project_init.py`.
   This is the private-home fixture already noted in
   `engineering-docs/development/unit-tests.md` for the 0.3.1 fixture slice.
2. **The live repository configuration.** The three tests in
   `tests/test_repository_manifest_compatibility.py` load this checkout's
   `.devcapsule/devcapsule.toml`; the owner's uncommitted schema-2 rewrite
   renames `need` to `required` and they raise `KeyError`.
3. **An ignored directory under the resources.** `test_replaced_scope_word_is_absent`
   in `tests/test_home.py` walks `tests/resources` and finds a `.venv`
   inside the `fastapi-webapp` sample project, vendored pip sources included.

The marker is on the 14 functions (three are parametrized). As written in
the eight legacy files the convention gate refused it, 14 breaches of the
form `changed in a legacy file`, since rule 5 never marks a legacy test
expected to fail and the gate compares each function's source, decorators
included, with the base. The owner's second disposition: move the marked
tests out of the legacy files into the mirror, against a dummy target
where the unit has none. So each test left its legacy file verbatim, with
a one-line docstring naming its cause, and sits in
`tests/unit/devcapsule/legacy_refactoring/test_<legacy file>.py`, one
file per legacy file because their `project` fixtures and `config` and
`snapshot` helpers collide by name; each imports its fixtures and helpers
from the legacy module as the existing mirror files do. The targets are
the temporary package `devcapsule/legacy_refactoring/`, eight modules
holding no code but a docstring saying why they exist; each is deleted
when its last test is rewritten against its real unit, and the package
with the last module. The owner's worry at the merge, that the move undermines the safety
the bad tests still gave, is answered by the marker's condition: it is
`pytest.mark.xfail(IN_CAPSULE, ...)`, with `IN_CAPSULE` the presence of
the launch context file, so the tests are expected to fail only inside a
capsule, where they inherit its state, and run as the tests they were on
the hosted workflow and on any host. The one change to a body is in
`test_replaced_scope_word_is_absent`, whose path to `devcapsule-src` is
taken from the mirror file's deeper place. Verified in the capsule: `nox -s tests` green, the
checker at 108 legacy files holding 1447 legacy tests, 30 files following
the convention, 0 breaches; `nox -s typecheck` green. Nothing committed;
the move is in the owner's checkout.

Two environment findings from the same run, both for the owner:

- Under `devcapsule-src/.venv`, `tests/test_console_channel.py` fails 16
  tests that pass under the nox session's own environment. The venv's
  site-packages still carries `devcapsule-0.2.15.dist-info`, so a
  subprocess started outside `devcapsule-src`, as the console channel's
  `config` command is, reports itself as 0.2.15 and is refused by the
  0.3.0 home. The documented one-module command
  `.venv/bin/python -m pytest tests/<module>.py` is therefore unreliable in
  this checkout until the editable install is redone:
  `.venv/bin/python -m pip install -e . --no-deps` from `devcapsule-src`.
- The suite used about 215 MB of the capsule's 2 GB `/tmp`; no scratch
  relocation is needed.

## The first legacy test moves — 2026-11-04

The owner had marked `test_consent_names_the_contract_and_the_recipe_source`
expected-to-fail with a note to rewrite or eliminate it, the rc6 string pin
dissected on 2026-11-03. Under *Unit Tests* rule 5 the fix is the move: the
test leaves `tests/test_base_contract.py`, and its unit,
`devcapsule.configuration.authorization`, gains the mirror file
`tests/unit/devcapsule/configuration/test_authorization.py` with four
triples over constructed locks: the full declaration with contract, builder
and recipe permalink; a lock without a builder; a lock predating recorded
contracts with the legacy recipe path; a lock without a base. Every expected
value is derived from the lock the test built. Rule 4 applies to the unit:
the module now declares `__all__`. Checker: 110 legacy files, 1523 tests,
4 files follow the convention, 0 breaches. Delivered as
[PR #337](https://github.com/ccozianu/devcapsule/pull/337). The xfail stays uncommitted in
the owner's checkout until this merges and is dropped at the next sync.

## Coverage numbers in the pull request — 2026-11-04

The owner merged #335 at 650e2be3 and asked for the next slice from the
2026-11-03 question: the diff coverage and the overall coverage in the pull
request's summary, and later in the merge commit's detail. CI already
computed both, the overall figure into the job summary and diff-cover's
report into an artifact and annotations; nothing reached the pull request.

Delivered on `ws-maintenance/coverage-in-pr` as
[PR #336](https://github.com/ccozianu/devcapsule/pull/336) to `main`:
`scripts/publish_coverage_numbers_to_pr.py` reads `coverage.json` and
`diff-cover.json`, renders one block between `<!-- coverage-numbers:begin -->`
and `<!-- coverage-numbers:end -->`, and replaces that block in the pull
request's description through the REST API, appending it when absent; the
author's text is never touched. The pytest job gains `pull-requests: write`
and runs the step on pull requests after diff coverage. Its tests are the
third mirror file, 9 cases in triple form. The merge commit part needs no
code: the owner sets the repository's default merge commit message to the
pull request's title and description, and the block travels into `main`'s
history as it stands at merge time. The owner set it from the command line
the same day; verified through the API: `merge_commit_title` PR_TITLE,
`merge_commit_message` PR_BODY. Recorded under *Integration Method* in
WORKFLOW-LOCAL.md. The first run on #336 spliced the block into prose that
quoted the markers and reported 100% of zero measured lines; both fixed at
87bba34e, the second run appended the block correctly.

## Unit-test conventions — 2026-11-03

The owner resumed from travel and ran `nox -s build` in the dogfood capsule:
18 failures, 2711 passed, none a product regression. Thirteen tests read the
owner's accepted claude-code channel through the launcher's mounted settings
at `/etc/devcapsule/home/settings.toml`, which `settings_source` consults
whenever a home has no settings of its own and no named home; the autouse
isolation fixture moves HOME and XDG but deletes `DEVCAPSULE_CONFIG_HOME`,
so inside a capsule every test's private home falls back to the mount.
Four tests read the repository's own manifest and lock, which the owner's
checkout carries migrated to schema 2 against a local base build. One
scanned `tests/` for a forbidden word and hit a sample project's `.venv`.
Verified: the thirteen pass with the launch context hidden, the four pass
on a clean worktree of HEAD.

The owner's diagnosis, accepted: these tests state no contract. A hard-coded
value tests only that the file still says what it said; the precondition the
assertion hinges on was inherited from the machine. Measured over the
project's own suite: 1525 test functions, 61 with a docstring, 237 with more
than twelve lines before the first assertion, 29 asserting a version or
digest literal, 46 of 110 files named after a module; over the 0.3.0 cycle
the tests changed 13.3k lines against 12.7k in the product, with 9 of 402
commits touching tests alone. Pair review had endorsed the dissected test by
name and dismissed its private monkeypatch as "confined to tests".

Delivered on `ws-maintenance/test-conventions`, by owner order, as
[PR #335](https://github.com/ccozianu/devcapsule/pull/335) to `main`;
the owner merges:

- *Unit Tests* in `WORKFLOW-LOCAL.md`: mirror placement, the Hoare triple
  with the precondition established by the test, a docstring stating the
  contract, a declared public surface as the precondition of testability,
  the `legacy` marker on existing files that only shrink, fix-and-move on
  touch, the reviewer's duty in the Pair Review Loop. The humane companion
  carries the motivation.
- `scripts/validate_unittests_follow_conventions.py`, run in the `tests` and `build` sessions
  and as a `tests.yml` step against the PR's base SHA: placement, docstrings,
  and legacy files compared with the merge base. Its own tests are the first
  mirror file, `tests/unit/scripts/test_validate_unittests_follow_conventions.py`, 15 cases in
  triple form. Against the suite: 110 legacy files, 1525 legacy tests, 0
  breaches.
- All 110 existing test files marked `legacy`; the marker registered in
  `pyproject.toml`; the review brief template and the unit-tests guide
  updated, the guide's stale fixture list corrected.

Out of this slice, queued: the isolation fixture should set
`DEVCAPSULE_CONFIG_HOME` so a capsule's mount is never consulted (joins the
release-independent fixtures item); the shared `project`, `config` and
`record` helpers imported across test modules move to the unit tree's
conftest before legacy tests start moving; a workstream for the measured
refactor of the legacy debt, module by module, with the owner choosing the
module; frameworks for contracts and property-based testing to be decided
inside its first slice.

## Paused for travel — 2026-10-31

The owner requested a travel break. Maintenance is deliberately paused on
ws-maintenance/0.3.1-preparation. Final 0.3.0 artifacts and production website
are independently verified, the production handoff is complete, and no
release operation remains. The 0.3.1 queue below is preserved; implementation
has not started. No waiting mail was present at pause. Records are committed,
pushed and published; the active claim is released.

Resume only on the owner's return. Read Open Threads and the 0.3.1 preparation
queue, recheck remote/main and live coordination state, then settle the first
slice. Release-independent test fixtures remain the proposed starting point.

## 0.3.0 delivery complete — 2026-10-31

The owner confirmed production promotion complete ("All done"). Independent
HTTPS inspection of production build-info confirms current 0.3.0, content
31d44fa4 and the exact reviewed website-candidate-41188626026-1 with matching
bundle digest. [Evidence](../../releases/v0.3.0/website-verification.json).
No release handoff remains. Earlier pending-production statements below are
superseded. Maintenance remains on ws-maintenance/0.3.1-preparation; no new
implementation task was started by this release-closing checkpoint.

## 0.3.0 published; 0.3.1 preparation — 2026-10-31

Verified owner merge of #332 at main 31d44fa473a86f608110caa53ee38c6aef40a717.
Validated acceptance identity/ancestry, exact candidate documentation and
matching docs-0.3.0 tree before creating v0.3.0 at accepted RC9 source
475427da033633ff5ee0e44e09face700630bf36. No release synchronization or source
change was needed. Final publication succeeded in
[run 41188312058](https://github.com/ccozianu/devcapsule/actions/runs/41188312058).
[The release](https://github.com/ccozianu/devcapsule/releases/tag/v0.3.0) is
public, non-draft and final, with all three assets.

Independently downloaded/checksummed the final PEX and verified version,
mnemonic, source, embedded mainline acceptance, base and frozen build inputs.
Final PEX SHA-256 f59e05cdbb5ab157641aae5a27f269f963400a650c1ae3db1650e1881a6df714.
[Final verification](../../releases/v0.3.0/final-verification.json).
The release branch and tags are retained and closed for development. Local
release-side records remain at 4aedfb74; all their delivery reached main
through #332. Do not tag their tip or merge it over main's metadata.

At the owner's direction to prepare 0.3.1, selected a fresh branch
ws-maintenance/0.3.1-preparation from fetched main 31d44fa4. This is still
maintenance. Main already carries 0.3.1.dev0, so no version bump or release
branch cut is needed. Its current workflow and local rules are unchanged
apart from the intentional main development-version frontmatter. New status
and release-verification records travel with the next deliverable, and live
state is published on coordination; no administrative PR is opened.

Test-site run 41188626026 succeeded (build, deploy and candidate). Live
build-info and HTTP checks verify current 0.3.0, content main 31d44fa4 and
docs-0.3.0 at 7a813b80. [Website verification](../../releases/v0.3.0/website-verification.json).
The published candidate is website-candidate-41188626026-1, bundle SHA-256
feb14cb499782540f4d7b051122201650d787bb89cb76c217547702b60ab90ca.
The owner reviews test-devcapsule.mycodespace.ai and promotes this candidate
through devcapsule-website's Publish production website workflow. This is the
remaining release handoff; production deployment was not performed here.
Delivery/routing notice sent to project-management and website through
coordination mail at 35e5c6a599cd. GitHub Latest now resolves to v0.3.0.

### 0.3.1 preparation queue

| Item | Owner | Disposition / next action |
|---|---|---|
| Seventeen tests reading the capsule, the repository config or an ignored directory | maintenance | Marked expected to fail on 2026-11-04 at the owner's direction, reason `TODO: fix the wrong approach to testing`, and moved to `tests/unit/devcapsule/legacy_refactoring/` against the temporary targets in `devcapsule/legacy_refactoring/`. Next: rewrite each against its real unit, the private-home fixture first, and delete the targets as they empty. See *Seventeen tests expected to fail for reading the capsule* above. |
| [Release-independent test fixtures](../../bugs/devcapsule/2026-10-31-release-dependent-test-fixtures.md) | maintenance | Confirmed minor, target 0.3.1; proposed first implementation slice. Use stable fixtures for behavior tests and retain independent real-pin/historical-contract checks. |
| [October 25 documentation order](../../work-orders/2026-10-25-documentation-orientation-and-concepts.md) | maintenance | Parts A and B assigned to 0.3.1; plan their delivery against the now-complete 0.3.0 guides. |
| C17 generic project-operation instructions | workflow-improvements | Moved to 0.3.1 planning by the owner's final disposition; scheduling mail delivered at 6fe8ac4cfbb9. Do not implement from maintenance. |
| Nine September 28 documentation proposals | project-management / user-docs | Moved to 0.3.1 planning; item-level choices still pending, not blanket implementation approval. |
| Claude Code freshness | maintenance | Final check found 2.1.316 versus accepted 2.1.314; recheck the vendor before a 0.3.1 pin update. No new pin selected yet. |
| Image/cache cleanup and empty-cache IDE reuse | maintenance | Excluded from 0.3.0; revisit scope in 0.3.1 planning. The older bug target still needs reconciliation with the recorded deferral. |
| Remaining open bug triage | maintenance | Legacy-lock IDE replacement, JSON-help/retired-command hints, old-project compatibility proof, unchanged-manifest writes; targets remain unassigned. The old workstation-command record is stale after the delivered home API and needs evidence-based reconciliation. |

No 0.3.1 implementation, new release branch or candidate has been started.
The retained 0.9/1.0 bugs stay at their own targets; preparation does not
silently pull them into 0.3.1. The workstream intake contains only its README;
no mail waited at resumption. Earlier release sequences below are historical.

## Acceptance delivery PR #332 — 2026-10-31

[PR #332](https://github.com/ccozianu/devcapsule/pull/332),
ws-maintenance/0.3.0-acceptance -> main, delivers the canonical acceptance
record and accumulated post-tag audit. Initial head a5d88954. The promotion
helper redownloaded and verified RC9; protocol identity/ancestry validation
passes. Main's product code, build inputs, workflow files and docs are
unchanged; main remains 0.3.1.dev0. No repeat product suite is warranted
for this acceptance/evidence-only delivery; prior exact-artifact evidence
is retained. The release-side acceptance commit is 4aedfb74 (local only).
The main-derived branch avoids propagating release-only version metadata.

The owner merges #332. Then fetch and validate the record on remote main,
tag v0.3.0 at 475427da (not this PR's commit), and verify final publication.
No renewed acceptance or tag approval is needed. The temporary decision
state was removed after the durable outcome commit. Scheduling mail was
already sent; no other workstream files were edited.

## Final acceptance decision — 2026-10-31

The owner answered "Yes to both questions, let's move ahead" to decision
`2026-10-31-final-030-dispositions`. Recorded outcomes:

1. Move C17's remaining generic project-operation instructions and the nine
   undecided September 28 documentation proposals to 0.3.1 planning. They
   no longer gate 0.3.0. The proposals still require item-level decisions;
   this is not approval to implement all nine. Existing owners remain.
2. Accept exact RC9 with the documented provider/editor verification limits.
   Do not invent additional Claude/Antigravity authenticated tool actions or
   full IDE editor acceptance from this answer. Codex/PyCharm live use and
   the recorded automated, browser and lifecycle proofs remain the evidence.

Scheduling notice delivered to project-management, workflow-improvements and
user-docs through coordination mail at 6fe8ac4cfbb9. Their records remain
their own to reconcile.

This supersedes the older pending scope/acceptance statements below.
The six fixed maintenance bugs now close on their RC9 verification and this
acceptance; the cookie bug was already closed. Generated the machine-checked
[acceptance record](../../releases/v0.3.0.json) with prepare-promotion.py,
which independently downloads and checksum-verifies RC9. Its source remains
475427da033633ff5ee0e44e09face700630bf36. Mainline ancestry holds at 4b59b10d.

Delivery uses the release guide's separate acceptance-record path: commit
on the release branch, then carry only acceptance/audit records on
ws-maintenance/0.3.0-acceptance from origin/main. This avoids merging the
release's 0.3.0 metadata over main's 0.3.1.dev0. No release code or tag moves.
The machine-consumed acceptance record is a required promotion deliverable,
not an administrative records-only PR. The human merges this PR into main.
After verification of that merge, final tagging/publication is already
authorized. The owner then promotes the verified test website to production.

The 0.3.1 planning plate includes release-independent test fixtures, the
October 25 documentation order, C17/nine proposal decisions with their owners,
and a Claude 2.1.316 freshness review. Start ordinary 0.3.1 maintenance on a
fresh main-derived branch after final delivery; do not develop on the closed
release branch. This stays within the user-selected maintenance workstream.

## Final promotion requested — 2026-10-31

The owner requests final 0.3.0 publication and then preparation for 0.3.1.
After the host cleared the saved RC0 local-base override, the live capsule
matches RC9 and the new published base, including the exact fixed console
security code. Nine runtime inspection probes, unknown-subcommand diagnosis,
18 packaged cache/network regression cases, the published-PEX attached
recursive successor and a fresh Codium run-once host-network proof all pass.
See [final audit](evidence/2026-10-31-rc9/README.md#final-promotion-audit--2026-10-31).
The active checkout is still maintenance on release-0.3.0. Main remains
4b59b10d; its workflow difference is only the intentional development-version
frontmatter, so no synchronization is needed or allowed for this promotion.

A reviewable promotion draft with RC9 identity/checksum and ancestry baseline
3c91183ffd2130f6c7b40d2f9e3fd41588f977eb passes the protocol validator. It
remains outside Git until the explicit final-tag obligations are resolved.
Decision `2026-10-31-final-030-dispositions` is pending in capsule state:
(1) move C17 and nine undecided September 28 documentation proposals to 0.3.1
planning, or retain their 0.3.0 gate; (2) owner-confirm provider actions,
accept the documented coverage limits, or request further verification.
The October 27 scope record explicitly retains these obligations; the
October 25 deferral does not decide them. Do not infer an answer from the
request to release or from elapsed time. No final tag has been created.

Final freshness recheck: Codex 0.166.0 and Antigravity 1.4.12 still current;
Claude offers 2.1.316. Preserve tested RC9's 2.1.314 for this requested
promotion and record the newer version for 0.3.1. The existing 0.3.1 plate
includes release-independent test fixtures and October 25 documentation.
No 0.3.1 implementation or workstream switch has occurred yet.

Once dispositions arrive: persist them, generate the canonical acceptance
record with prepare-promotion.py, deliver it and these audit records on a
main-derived maintenance acceptance branch (separate record delivery allowed
by the release guide, preserving main's 0.3.1.dev0 metadata), and create the
PR. The owner merges into main under WORKFLOW-LOCAL.md; verify it, tag exact
RC9 source, await publication, download/check final assets, and verify the
test-site dispatch. The current user instruction authorizes final tagging
once those conditions hold; do not ask for publication approval again.

## RC9 published and downloaded verification — 2026-10-31

Owner merge of [#331](https://github.com/ccozianu/devcapsule/pull/331) verified
at main `4b59b10daede8b77ff7c7aee753b9df483d62458`; release remains
`475427da033633ff5ee0e44e09face700630bf36`. Returned this clean checkout to
`release-0.3.0`. No main-to-release synchronization: the approved integration
preserves main's development metadata, and the release source is already an
ancestor of main. The candidate gate passes with no unintegrated commits.

Tagged and published [v0.3.0-rc9](https://github.com/ccozianu/devcapsule/releases/tag/v0.3.0-rc9)
at that release source. [Hosted publication](https://github.com/ccozianu/devcapsule/actions/runs/41181720227)
passed. Downloaded all three public assets and verified checksum, manifest,
version `0.3.0rc9`, mnemonic and source SHA. PEX SHA-256:
`413b1d45bac9c39b6fa5fab68090e43550c9e255108de48b387c50a715c4fcf2`.

Downloaded-artifact validation: ordinary E2E suite **8 passed** (129.38 s),
including component cache, exact executable delivery, runtime lifecycle and
clean-machine execution; shared-browser regression **1 passed** (22.90 s).
Two fresh projects use the fixed default base with one browser context;
tokenless console navigation/reload and noVNC reconnection pass, sibling
credentials are refused, and containers/project records are removed.
The blocking cookie bug is closed on this evidence. Existing locks still
require explicit refresh; noVNC uses a WebSocket token URL, not the console
cookie. See [downloaded verification evidence](evidence/2026-10-31-rc9/README.md#downloaded-rc9-verification).

These post-tag records are committed locally and published on coordination;
they travel with the acceptance integration, without a records-only PR.
The immutable RC9 tag stays at 475427da. This is candidate verification,
not final-release acceptance. Historical preparation statements below are
superseded by this checkpoint.

## Web-console port-scoped authentication cookie fix for 0.3.0 — 2026-10-31

SSH fetch verified owner merges of all five `0.3.0` user-documentation batches
into `release-0.3.0` at `338f94ab` (`#319` at `add23bb0`, `#321` at `031de0a5`,
`#323` at `b28af13d`, `#327` at `6a5d9803`, `#325` at `338f94ab`) and of
`4PR-10-release-0.3.0` (`#317`) into `main` at `ce08ebad`.

At the owner's direction on `2026-10-31`, filed and fixed blocking `0.3.0` bug
[`2026-10-31-webconsole-cookie-collides-across-ports.md`](../../bugs/devcapsule/2026-10-31-webconsole-cookie-collides-across-ports.md)
(`status: fixed`, `severity: blocking`, `target: 0.3.0`, `owner: maintenance`,
`requirements: [R-CONSOLE-001]`) on `ws-maintenance/0.3.0-webconsole-port-cookie`
targeting `release-0.3.0`:

- `devcapsule-webconsole/devcapsule_webconsole/security.py`: scopes session
  cookie names to the browser-facing port in the HTTP `Host` header
  (`devcapsule-console-token-<port>`, falling back to `devcapsule-console-token`
  when portless) so concurrent capsules on `127.0.0.1` no longer overwrite one
  another's cookie under RFC 6265 §8.5, and reads `;` cookie pairs directly
  across all `Cookie` headers so non-RFC2109 cookies set on `127.0.0.1` by
  sibling local applications cannot abort credential parsing.
- `devcapsule-src/devcapsule/_redaction.py`: widens `_CONSOLE_COOKIE_RE` to
  scrub suffixed `devcapsule-console-token-<port>=` cookies while keeping the
  cookie name and port readable in diagnostic exports.
- `docs/sessions/web-console.md`, `docs/sessions/several-projects.md`,
  `docs/troubleshooting/diagnostics-and-logs.md`, and
  `devcapsule-webconsole/README.md`: replace the multi-profile workaround note
  with the port-scoped `0.3.0` cookie behavior.
- Local validation passed: `374` web-console tests (up from `357`, including
  dual-port cookie jar isolation, live two-`uvicorn` + `http.cookiejar`
  loopback proof, IPv6/portless/malformed `Host` handling, HTTP/2 split
  `Cookie` headers, and sibling localhost cookies) and strict `mypy` (`9`
  files); runtime `mypy` (`264` files), syntax checks, CLI and PEX smokes, `18`
  packaging/install integration tests, `2,644` unit tests (`40` deselected, `1`
  `xfail`, `1` `XPASS`), `192`-page `docs-contract` (`18` aliases), and website
  build/check (`196` HTML pages, `14,636` links/assets/anchors, `23` tests).
- Next step: owner review and merge into `release-0.3.0`, propagation to `main`,
  and before the final `v0.3.0` tag, rebuilding and re-pinning the published
  `ubuntu-24.04@11` base image in `resolution_matrix.py` from a `0.3.0`
  candidate carrying this commit so non-self-hosting adopters receive the
  updated `/opt/devcapsule-webconsole` without building a local base.

## 0.3.1 test maintenance follow-up — 2026-10-31

Owner requested [release-independent behavioral fixtures](../../bugs/devcapsule/2026-10-31-release-dependent-test-fixtures.md)
for 0.3.1. Next action after 0.3.0: isolate generic CLI/contract tests from
current production pins and the repository lock; demonstrate reduced changed-file
count on a representative pin refresh while preserving independent assertions
and historical compatibility coverage. This does not expand the RC9 code slice.

## RC9 main integration — 2026-10-31

SSH fetch verified #329 merged into release at
`475427da033633ff5ee0e44e09face700630bf36`. Its tree matches tested preparation
head b6dd2335. Main remains ce08ebad. Created [PR #331](https://github.com/ccozianu/devcapsule/pull/331)
from `4PR-11-release-0.3.0`, an untouched copy at the release tip.

Prepared main integration on this maintenance working branch. Resolved three
conflicted metadata files: retain current RC9 status and main's nonconflicting
history; remove one identical duplicated Batch 1 section; keep promoted
0.3.0 documentation and omit devel's release-only source-version. The three
version declarations retain main's 0.3.1.dev0 without manual changes.
Main's existing explicit launcher-version fixtures in test_home.py and
test_settings.py are also preserved.
Product code and tests merge without conflicts. Release remains at 475427da.

The resolved main integration tree passed the full local gate under
0.3.1.dev0: 2,645 unit tests, 18 packaging tests, 374 console tests,
type/syntax checks, CLI/PEX smoke and documentation contract. Website
build/check passed (252 pages, 21,031 links/assets/anchors). Manual
resolution touches only the three metadata files. The main version
frontmatters, pyproject version and existing fixture fixes match origin/main.
The prepared correction is merge commit `cf34b85e95cea697428cc616e0a3a48704173ef2`.
The owner approved applying it in chat on 2026-10-31: "Approved go ahead".
This answers decision `2026-10-31-rc9-main-integration` and grants the narrow
exception to WORKFLOW-LOCAL.md Release Policy 8 for #331. Publish that tested
merge and this approval record to `4PR-11-release-0.3.0`; keep release at
475427da and main at 0.3.1.dev0. The copy is now an integration branch under
the explicit exception; never reset it back to the release tip.

Local gate evidence remains applicable: after cf34b85e only the root and
maintenance status records change. Hosted checks and the owner's main merge
remain before the candidate tag. Candidate acceptance uses the downloaded
published executable.

## Intended final candidate RC9 — 2026-10-31

**Cookie fix integration, 2026-10-31:** SSH fetch confirms
[PR #330](https://github.com/ccozianu/devcapsule/pull/330) merged to release at
`36b5e660`, carrying fix `3af21584`. Merged the release into this preparation
branch; the only conflict was this file's State line. Both the RC9
preparation and the parallel session's fix/verification records are retained. Workflow
files are identical to the preparation branch, so no definition update is
needed. The release branch itself is not synchronized or rewritten.

The owner selected **base-first** in decision
`2026-10-31-rc9-base-refresh`, answered 2026-10-31 at 02:14:16 UTC.
That sequence is complete: recipe 11 was rebuilt with the supported strict
public-source builder from commit `12a30fa60322de585810048881ee166fcdb26854`,
published as `mycodespaceai/devcapsule-base:v0.3.0-base-20261031`, and pinned
at `sha256:d7047ced8556cd35964fcc058a1101cf2b5b202f7a5daa2fdd434dcda5ed82c9`
in catalog embedded-31. Registry pull matches the built image. Only the
console layer differs from rc6, and its security module matches the merged
fix byte-for-byte. Old pins remain valid; existing locks are not rewritten.

Two real fresh-project capsules on that default pin passed one shared-browser
check: tokenless console navigation/reload, noVNC reload/reconnect, and refusal
of sibling credentials. Console cookies use browser-facing port suffixes;
noVNC uses its WebSocket token URL. Both test containers and their project
records were cleaned up. Evidence retains image lineage, sanitized facts
and screenshots. The base/concurrency hold on #329 is resolved.

Final local validation: full build gate passed (2,645 unit tests, 18 packaging
tests, 374 console tests, type/syntax/CLI/PEX/documentation checks), 112 focused
catalog/init/contract tests, concurrent browser regression (1 passed), and
website build/check (252 pages, 21,031 links/assets/anchors). The first gate
exposed a test assumption that every retained base pin increases the recipe
number; corrected to require identical contracts for same-recipe rebuilds.
The new pin's exact builder SHA supplies its recipe-source permalink.
Main remains ce08ebad and release 36b5e660; no new synchronization is needed.

Owner requests the intended final candidate after all PRs merge. Verified
main `ce08ebad` includes #317; release `338f94ab` includes all five user-docs
batches. Those documentation batches still need pre-candidate main integration.
The next unused tag is v0.3.0-rc9; no tag has been created. The owner selected
**upgrade** in `2026-10-31-rc9-agent-pins`, answered 00:50:18 UTC, and asked
also to check IDE updates because of security fixes. The choice and note
are preserved here before the console decision state is removed.

Current slice: `ws-maintenance/0.3.0-rc9-preparation`, based on release
`338f94ab`, for the required component pin updates, release notes and docs
promotion. The release remains the integration selection. Main has no newer
workflow definition to import; do not merge main into the release without
a new owner direction. The approved main-metadata adjustment is already
merged through #317 and must be preserved in subsequent main delivery.

Selected vendor stable versions: Codex 0.166.0, Claude Code 2.1.314,
Antigravity 1.4.12; PyCharm/IntelliJ/Rider 2026.2.4, VSCodium 1.143.17232,
VS Code 1.144.0. Eclipse Java stays 2026-09-R. All nine full downloads passed
vendor integrity checks. Catalog embedded-31 keeps prior pins for old locks.
The base refresh above supersedes the initial embedded-30 preparation.
No repository configuration migration was made. The running rc8
baseline validates the repository's existing schema-1 manifest and lock.

Initial component-refresh validation: full build gate passed (2,644 unit tests, 18 packaging tests,
type/syntax/CLI/PEX/docs checks, 357 console tests); 101 focused catalog/init
tests; 92 release-document tests; website check (252 pages and 21,031 links).
All three agents passed recipe-11 startup/seed checks. All five updated IDEs
passed desktop/console/window/pixel startup checks. Rider's SDK built and ran
the C# fixture; Rider/IntelliJ component browsers rendered HTML. JetBrains
screenshots stop at first-use agreements, VS Code at welcome/sign-in;
provider authentication and editor use are not claimed. See the
[evidence ledger](evidence/2026-10-31-rc9/README.md).

Notes and documentation promotion are ready: 0.3.0 current, 0.2.15 deprecated,
0.2.14/0.2.12 unsupported. `docs-0.3.0` was published at promotion commit `68b21a18`; docs-only commit
`7a813b80` adds #330's guide corrections, and its docs tree matches this
preparation branch. The
promotion itself remains on the release review slice until the owner merges. Deliver `ws-maintenance/0.3.0-rc9-preparation` into
`release-0.3.0`, then use the prescribed untouched release copy for the main
PR. The human merges both. Tag only after main disposition passes, then
verify the downloaded published PEX. Final acceptance still needs the
fixed-bug/provider checks and the C17/nine-doc-proposal dispositions from
the October 27 scope record. No candidate or final release is tagged yet.

Read-only merge-tree preview against main ce08ebad finds three record conflicts:
root CURRENT-STATUS.md, docs/versions.yaml, and this status file. Keep current
RC9 progress plus nonconflicting main history; use the promoted documentation
list but omit devel's release-only source-version on main. Main's authored
0.3.1.dev0 versions merge unchanged. Resolve the delivery method after release
integration: the prescribed untouched copy cannot receive correction commits
without owner direction (the #317 exception was specific to that PR).

Live main rules checked 2026-10-31: deletion and non-fast-forward prevention,
no required status check. `ci-gate` enforcement still requires the owner's
repository setting; workflow propagation did not configure it.

## User documentation 0.3.0 CLI alignment and prose review (Batch 1) — 2026-10-30

Implementation [PR #319](https://github.com/ccozianu/devcapsule/pull/319)
(`ws-maintenance/0.3.0-docs-batch-1-reference-updates-troubleshooting` ->
`release-0.3.0`) received Pair Review [PR #320](https://github.com/ccozianu/devcapsule/pull/320)
from `Codex (gpt-6-astra)`, accepted at `71243a0c` without a revision round and
merged at `0c0006c4`.

Batch 1 covers all 10 files in `docs/reference/` (3), `docs/updates/` (4), and
`docs/troubleshooting/` (3) under
[`2026-10-30-user-docs-0-3-0-cli-alignment.md`](../../work-orders/2026-10-30-user-docs-0-3-0-cli-alignment.md)
(merged to `main` in PR #316 at `ebab228a` and acknowledged from coordination
mail at `2d4aa223`), retiring two `status: planned` stubs
(`docs/reference/project-info.md` and
`docs/troubleshooting/cleanup-and-uninstall.md`) and folding in the human-prose
pass from `2026-10-24-maintenance-docs-language-review-before-0-3-0.md`.
Codex ran 106 CLI `--help` and isolated `DEVCAPSULE_CONFIG_HOME` probes across
all 10 files, confirming `supported-versions.md` and applying 13 source-verified
fixes across the other 9 files; two unimplemented CLI help/migration-hint gaps
(`STABLE_JSON_HELP` schema-1 string on schema-2 `config show --json`, and
missing replacement hints on `project config default` and mutating `project
config trust`) are filed as
[`2026-10-30-config-show-json-help-and-retired-home-command-hints.md`](../../bugs/devcapsule/2026-10-30-config-show-json-help-and-retired-home-command-hints.md);
see the [Batch 1 verification ledger](evidence/2026-10-30-docs-batch-1/README.md).
Next step: owner merge of PR #319 into `release-0.3.0`; Batch 2
(`docs/configuration/`, 10 files) proceeds on its own slice branch.

## Release-to-main integration — 2026-10-30

Owner requested a PR carrying everything currently on release-0.3.0 to main.
Opened [PR #317](https://github.com/ccozianu/devcapsule/pull/317), head
`4PR-10-release-0.3.0`, an untouched copy of the release tip under local
Release Policy 8. Read-only merge-tree preview against main `ebab228a`
found two conflicts: WORKFLOW.md (retain the Pair Review short name) and
the CI work order (retain the implementation evidence). Main's development
version remains 0.3.1.dev0; its final tree must omit the release-only
source-version override in docs/versions.yaml.

Owner authorized main-to-release synchronization on 2026-10-30 and
requested a PR to inspect the resolution. [PR #318](https://github.com/ccozianu/devcapsule/pull/318),
`ws-maintenance/0.3.0-main-sync` into `release-0.3.0`, contains merge
`fb8d8f10` with parents release `c2742621` and main `ebab228a`. This
owner-requested review branch is a temporary maintenance slice; the release
remains the workstream's integration selection. No merge is pushed directly
to the release branch. `git show --remerge-diff fb8d8f10` isolates the
resolution edits for the owner:
- retain the Pair Review short-name sentence and the explicit-trigger rule;
- retain CI implementation/acceptance evidence, acknowledge #312's merge,
  and use the local ast-grep proposal link now that its file is present.

The automatic merge carries main's accepted Pair Review naming and packaged
definition; a separate application of that accepted patch is no longer
needed after #318 lands. Other incoming work orders retain their own scope
and owners. All three source-version fields remain 0.3.0; docs/versions.yaml
keeps its release-only source-version override. No new tests are warranted
for these textual conflict resolutions. The full combined gate at `fb8d8f10`
passed: 2,644 unit tests (40 deselected, one xfail and one XPASS), 18 packaging
tests, 357 web-console tests, type checks, source/PEX smokes and the 192-page
documentation contract including 18 aliases. Log: local scratch
`/var/tmp/maintenance-ci/main-sync-gate.log`; counts are preserved here and
in PR #318. Only status records changed after this gate.

Owner merge of #318 verified at `9a412058` by GitHub and SSH fetch.
Its tree equals tested head `a2485dd4`. PR #317's untouched release copy
was fast-forwarded to that release tip; main `ebab228a` is an ancestor,
so the textual conflicts are resolved.

The owner explicitly authorized the four-file main-metadata correction on
#317's branch on 2026-10-30, a one-time exception to Release Policy 8.
Commit `2e8709ad` on `4PR-10-release-0.3.0` applies it: standard
`nox -s bump -- 0.3.1.dev0` updates pyproject.toml and both workflow
frontmatters; docs/versions.yaml loses its release-only source-version
override. The exact prepared patch was verified by reverse apply-check.
The release branch remains at `def205a4` with version 0.3.0. This copy is
now a main integration branch by the owner's exception; do not overwrite
its correction by resetting it to the release tip. This project-local rule
conflict needs clarification before the next release propagation.

The first main-version gate exposed three existing tests with hard-coded
0.3.0 launcher expectations (home display, settings round-trip, refusal
message). Runtime behavior correctly normalizes 0.3.1.dev0 to 0.3.1 and is
already covered by the release-comparison matrix. Commit `580b4ce0` gives
those three tests explicit 0.3.0 launcher inputs; both affected modules pass
39 tests. No runtime behavior changes. The final full gate at `580b4ce0`
passed: 2,644 unit tests (40 deselected, one xfail and one XPASS), 18 packaging
tests, 357 web-console tests, type checks, source/PEX smokes and the 192-page
documentation contract including 18 aliases, with devel correctly identified
as 0.3.1.dev0. Log: `/var/tmp/maintenance-ci/main-metadata-final.log`.
The earlier three-failure run is retained in `main-metadata-gate.log`.
Only status records changed after the successful gate. Hosted CI is linked
from #317; website verification passed and Python was still running at this
checkpoint. PR #317 is ready for owner review and merge after its checks pass. Existing documentation batch
status and dispositions from coordination have been preserved; these pending
PRs are not silently folded into this integration. No final
tag or publication was requested. Required ci-gate enforcement remains a
separate GitHub setting.

## CI path gating and advisory diff coverage — 2026-10-30

Owner merge verified by GitHub and SSH fetch: PR #312 merged into
`release-0.3.0` at `9eb500da4177e85aa4c4aa353e936327c2bded10` on
2026-10-30. Its tree equals the validated PR head `3aba7d04`; final hosted
run 40990774517 passed Python, website and ci-gate. No repeat gate is
needed for the unchanged tree. The clean maintenance checkout now selects
`release-0.3.0`, fast-forwarded to that remote merge; no main synchronization.
The mainline Pair Review naming change was read but remains the accepted
separate release patch. Required-check configuration and release propagation
to main remain open; the PR merge alone does not establish either.
This post-merge record is committed locally and published on coordination;
it travels with the next deliverable, with no records-only PR.

Implementation [PR #312](https://github.com/ccozianu/devcapsule/pull/312)
has received [review PR #314](https://github.com/ccozianu/devcapsule/pull/314),
accepted at `2dd3f14e` without a revision round and merged into the slice.
The implementor read the full diff and independently passed all 70 focused
tests. The reviewer fixed the annotated-tag pin, protected actual release-doc
inputs, guarded GitHub's 3000-file API limit and strengthened routing and
nested-path tests. The reviewer full gate passed: 2,644 unit, 18 packaging,
357 web-console tests and 192 documentation pages. The implementor’s final
combined gate at `0ea320e9` independently passed the same counts, type checks,
source/PEX smokes and documentation contract. Hosted run 40989994671 also
passed Python, website verification and ci-gate on that reviewed source.

Native Files changed placement is observed in a Chromium screenshot from
closed probe PR #313: a warning on lines 1–2 with 0% diff coverage and green
CI. Its fixture is absent from the implementation. Evidence is retained in
[the acceptance record](evidence/2026-10-30-ci-gating/acceptance.md).
The owner still must add required ci-gate; the release-targeted PR is merged.
No main/release branch was merged by the agent.


Owner-selected slice: implement the
[work order](../../work-orders/2026-10-30-ci-path-gating-and-diff-coverage.md)
for 0.3.0 with GPT-6 Codex implementing and Claude Code / Claude Fable 5.1
reviewing through Pair Review. Owner decisions 1B and 2B bind: advisory
coverage without a percentage gate; serial tests, no parallelism work.
The owner merged the order's mainline PR #311 at `27f24fc6`. The exact order
is copied here for release delivery; no mainline source is merged.

Clean checkout `/home/devcapsule/worktrees/maintenance-ci`, from released
branch tip `000c8656` (PR #310). Main synchronization is forbidden for the
open release and is not performed. Read the changed mainline naming rule;
its delivered release patch is a separate accepted task below. The
owner-requested Pair Review uses a temporary slice branch
`ws-maintenance/ci-gating-030` targeting `release-0.3.0`, as prior release
slices did; the release remains maintenance's integration selection. This
resolves the overlap between topic 11.3's selection and topic 9.11's
required PR/review branches without reopening a closed maintenance branch.
The human merges the implementation PR into the release branch.

Acknowledged all three delivered items:
- CI gating and advisory diff coverage: implement now, then review and
  validate; reporting errors fail, low coverage does not.
- October 25 documentation proposals: retain Parts A and B for 0.3.1;
  canonical work-order and release-overview scheduling records now reflect
  the deferral. The separate
  language review, C16 and C20 remain 0.3.0 obligations.
- Pair Review Loop naming and packaged definition: accepted for 0.3.0,
  apply the supplied release patch as the next separate workflow slice
  after the CI review settles. Main PR #309 is already merged.

Implementation judgments: retain the existing hosted runtime suite and its
separate local console-gate contract; classify unknown paths conservatively;
use PR head for both measured coverage and annotation coordinates against
the event base SHA; keep the badge publisher separate. No Docker or new
hosted console suite is added. Native warnings are capped at ten per step;
complete reports remain in the artifact. Fifty-six focused tests passed,
including actual coverage/diff-cover execution below 85% without failure;
review expanded this to 70 focused tests, all passing.

GitHub settings inspected 2026-10-30 through the read-only API: the only
active ruleset is `main: no force push, no deletion` (25144717), with
`deletion` and `non_fast_forward` rules. Both main and release-0.3.0's
classic protection endpoints return `Branch not protected`. No existing
required CI check needs replacement. The owner must add `ci-gate` as required
after the representative hosted runs succeed; no settings are changed here.

Existing IDE and sample-project changes stay in the original PM checkout.
Claude availability check returned `claude-fable-5-1`; no API key is used.
Validation scratch uses `/var/tmp/maintenance-ci` because the configured
`/opt/devcapsule-gate` is unavailable; no container or service is needed.

## User documentation 0.3.0 CLI alignment and prose review (Batch 2) — 2026-10-30

Implementation [PR #321](https://github.com/ccozianu/devcapsule/pull/321)
(`ws-maintenance/0.3.0-docs-batch-2-configuration` -> `release-0.3.0`) received
Pair Review [PR #322](https://github.com/ccozianu/devcapsule/pull/322) from
`Codex (gpt-6-astra)`, accepted at `a082a710` without a revision round and
merged at `b7849132`.

Batch 2 updates all 10 `docs/configuration/*.md` files under
[`2026-10-30-user-docs-0-3-0-cli-alignment.md`](https://github.com/ccozianu/devcapsule/blob/main/engineering-docs/work-orders/2026-10-30-user-docs-0-3-0-cli-alignment.md)
(merged to `main` in PR #316 at `ebab228a`) and folds in the human-prose pass
from `2026-10-24-maintenance-docs-language-review-before-0-3-0.md`, retiring
`status: planned` on `docs/configuration/ide-preferences.md` (complete 22-slot
IDE storage reference across `pycharm`, `intellij`, `rider`, `codium`, `vscode`,
and `eclipse`) and correcting `antigravity-cli` channel origin, `images build
--type base --tag`, missing `docs/configuration/index.md` guide links, and
leaked internal RC notes. Codex ran 46 `--help` calls and 68 isolated scratch
CLI probes across all 10 files and applied 11 source-verified refinements
(required-IDE `--force` links, console auto-applied restrictive authorizations,
`project info` runtime allowlist vs. `config show` declared inputs, `default`
vs. `none` value omission, `images list` columns vs. `devcapsule.source.revision`
label, and immediate directory checks on `bind`/`adopt`/`init --bind`); see the
[Batch 2 verification ledger](evidence/2026-10-30-docs-batch-2/README.md).
Two unimplemented CLI hint proposals surfaced during review are recorded for a
separate code slice: `_launcher.py:160-163` omits required `--tag` in the
printed `images build --type base` hint, and `project.py:1138` still prints
retired `config resolve` when non-software decisions accompany `config approve`.
Next step: owner merge of PR #321 into `release-0.3.0`; Batch 3 (`docs/README.md`,
`docs/getting-started/`, `docs/your-project/`, `docs/containment/` — 10 files)
proceeds on its own slice branch.

## Goal

Own defects no open workstream covers and drive maintenance releases. This
reserved workstream remains open for the lifetime of multiple-stream mode.
Its 2026-09-18 start is the recorded adoption exception.

## Explicit IDE requirement override — 2026-10-29

Owner direction of 2026-10-29: pick the
[work order of 2026-10-28](../../work-orders/2026-10-28-explicit-ide-requirement-override.md)
up from `main`, bring it into the 0.3.0 scope and implement it. The order
was delivered on `main` by PR #303 (`39dbb6ec`) with no implementation
owner and no release target; this workstream acknowledges it as its task,
release target 0.3.0, and the release overview's *Scope And Owner Decisions*
records the ruling. Work on `ws-maintenance/0.3.0-ide-override`, forked from
`origin/release-0.3.0` (`7545a536`, PR #301's merge), targeting
`release-0.3.0`, in `/home/devcapsule/worktrees/ide-override`, by Claude
Code, Claude Fable 5.1. The order's document and its `index.md` line came
onto the branch as one commit from `main`; nothing else of `main` was
merged, under the exception that the release branch synchronizes with
`main` on the owner's word each time.

Judgments taken, for the owner's review in the pull request:
1. The departure is a value, `RequirementDeparture(policy, capability,
   replacement)` with the one policy identity `ide-requirement`, carried
   in memory by the launch's `CheckoutState`; the manifest, the lock and
   the record are never written with it. Every derivation a launch uses
   takes the policy with that requirement set aside
   (`CapabilityPolicy.departing`): pin selection, composition, the usable
   lock, the listing, the resolution's baseline digest.
2. The records of the departure: the resolution's
   `[departures.ide-requirement]` table, the launch listing's IDE row
   (`this launch (--force); the project requires python-ide`) and note, and
   the stderr warning. A forced launch that exits 0 records no known-good
   generation and no proven version set, since it satisfied the developer,
   not the project. After a forced launch, commands that admit the
   on-disk resolution (`images build`, the recursive successor) ask for a
   plain `run`, which is honest and cheap.
3. `--force` is refused where it would select a replacement itself:
   without `--ide`, with the required IDE, on a project requiring no IDE;
   and with `--save`. The `--save` question was the order author's, Codex,
   not the owner's; on 2026-10-29 the owner ruled the refusal final: the
   developer must make up her mind, since saving the IDE beside a
   transient departure leaves a checkout that no longer launches plainly.
4. A second surface that a remaining capability's closure needs is
   refused by name in `usable_lock` (`Capability 'x' needs pycharm, an IDE
   that cannot accompany the selected IDE codium`) instead of the catalog's
   internal error; no catalog component has such a dependency today, the
   test monkeypatches one.
5. The saved-IDE conflict message of `compose_lock` now names the
   override too; its head is unchanged for the existing test.
6. `--force` replaces the retired spelling of the same name
   (`_retired_option`), `--force-config` stays retired.

Tests: `tests/test_ide_requirement_override.py`, 18 tests at the policy,
plan and CLI boundaries, the eight acceptance items of the order among
them; the built-executable flag propagation in
`tests/integration/test_pex_runtime.py`; the help and retired-spelling
expectations updated. Recorded acceptance session, 2026-10-29, inside this
capsule with the executable built from `fcf5c4e6`:
`nox -s ide-smoke -- --display --required-ide` passed in 50.5 s; the
refusal without force, VSCodium owning the display on the forced launch
(class `codium codium`, the fixture folder open), the unchanged project
files and checkout record, the forced plan's `departures` table, then
PyCharm owning the display on the plain launch (class `jetbrains-pycharm`)
with a plan without departures; see
[evidence/2026-10-29-ide-override](evidence/2026-10-29-ide-override/README.md).
Opened as [PR #304](https://github.com/ccozianu/devcapsule/pull/304) into
`release-0.3.0`. D-0016 records the owner's choice; R-CONFIG-001 gains the explicit launch
exception; the CLI reference, the capabilities guide and the IDE page
describe the flag; the 0.3.0 changelog carries it.

Pre-review gate passed: `nox -s build` and `webconsole` on `fcf5c4e6` with the records uncommitted: mypy clean on 263 source files; 2,559 unit tests passed, 40 deselected, 1 xfailed, 1 xpassed; the local executable built and smoked; 18 packaging tests passed; `docs-contract` 190 pages including 17 aliases passed; 357 web console tests passed, mypy clean on 9 files.

Post-merge gate passed on `3bfb3a16`, the slice with the review's PR #306 merged: mypy clean on 263 source files; 2,574 unit tests passed, 40 deselected, 1 xfailed, 1 xpassed; the executable built and smoked; 18 packaging tests passed; `docs-contract` 192 pages including 18 aliases passed; 357 web console tests passed, mypy clean on 9 files. The owner merged PR #304 into `release-0.3.0` at `cfa45937` on 2026-10-30.

## User documentation 0.3.0 CLI alignment and prose review (Batch 3) — 2026-10-30

Slice branch `ws-maintenance/0.3.0-docs-batch-3-onboarding-project-containment`
(from `origin/release-0.3.0` at `c2742621`) updates 10 `docs/*.md` files across
`docs/README.md` (1), `docs/getting-started/` (3), `docs/your-project/` (4), and
`docs/containment/` (2) under
[`2026-10-30-user-docs-0-3-0-cli-alignment.md`](https://github.com/ccozianu/devcapsule/blob/main/engineering-docs/work-orders/2026-10-30-user-docs-0-3-0-cli-alignment.md)
and folds in the human-prose pass from
`2026-10-24-maintenance-docs-language-review-before-0-3-0.md`.

Key changes:
- Authored `docs/your-project/declare-needs.md` and
  `docs/your-project/services-and-ports.md` in full (`status: planned` retired
  on both), covering schema-2 manifests and platform locks, all 17 catalog
  capabilities, `require`/`offer`/`drop`/`recommend`, `init --regenerate`,
  `config check --manifest --lock`, loopback `--publish=127.0.0.1:PORT:PORT` vs.
  `network host`, and host/Testcontainers/embedded service patterns.
- Updated `docs/README.md` (retired `"coming soon"` notice, refreshed section
  links), `docs/getting-started/install.md`, `first-session.md` (exact `0.3.0`
  `project init` prompts including `antigravity-agent` default and recipe-11+
  web console URL), `stop-and-come-back.md` (corrected container process
  restart wording), `existing-repository.md` and `new-project.md` (added
  `eclipse-ide`, `dotnet-ide`, component-name IDE aliases, and `checkout
  register`), and `the-boundary.md` / `granting-and-withdrawing.md` (`config
  deny` 5-node scope vs. `authorize <vendor>-download false`, `default`/`none`
  keywords, `vscode-download`); see the
  [Batch 3 verification ledger](evidence/2026-10-30-docs-batch-3/README.md).
- Opened [PR #323](https://github.com/ccozianu/devcapsule/pull/323) against
  `release-0.3.0`, dispatched `Codex (gpt-6-astra)` under
  [`review-brief.md`](evidence/2026-10-30-docs-batch-3/review-brief.md),
  accepted [PR #324](https://github.com/ccozianu/devcapsule/pull/324)
  (`f218a6d5`, 10 source-verified fixes across all 10 files) without a revision
  round, and merged it at `18728ce8`.
- Recorded unimplemented Batch 5 follow-up (`docs/sessions/what-persists.md:8`
  mount-scope wording); post-merge gate passed (`docs-contract`: `192` pages;
  `website.sh build && check`: `23` tests, `196` HTML pages, `14,449`
  links/anchors; `pytest -q -k release_docs`: `92` passed; `nox -s smoke`:
  passed). Ready for owner merge into `release-0.3.0`; next step: execute Batch
  4 (`docs/everyday-development/` + `docs/working-with-ai/`, 10 files, 5 stubs).

## Diagnostics snapshot and export — 2026-10-27

Owner-directed work on `ws-maintenance/0.3.0-diagnostics-snapshot`, forked
from `origin/release-0.3.0` (`5585e09d`), targeting `release-0.3.0`, with
Codex (`gpt-6-astra`) as the review partner under topic 9.11. Recorded
outcomes of console decision `2026-10-27-session-direction` before removing
its state file: `next-slice = diagnose-slice` (Deliverable 4 and the manual
browser-evidence contract of Deliverable 5 in
[2026-10-08-persistent-session-diagnostics.md](../../work-orders/2026-10-08-persistent-session-diagnostics.md)),
`checkout-alignment = clean-worktree` (keep `/workspace/301e4208ef81-ChatGPT_Codex`
untouched on `ws-maintenance/e2e_videos-2` with its pre-existing `.devcapsule/`
and `.idea/` edits; work in `/home/devcapsule/worktrees/diagnostics-snapshot`),
and conditional item `workstation-cli-home` skipped as not applicable (#287
already merged). Under topic 5.4.3, local `main` fast-forwarded cleanly to
`origin/main` (`0\t219` commits, empty `git cherry main origin/main`, now
`8afa5f6dfa0cef54e8649f008b5f3f26181bcf59`).

Judgments and scope settled with the owner before implementation:
1. CLI surface: `devcapsule project diagnose` (`CapsuleAccess.INSPECTS`),
   supporting `--path <dir>`, `--session <id>` (defaults to the active running
   session, or the latest ended session when none is running), `--json`
   (`schema-version: 1`), `--export [PATH]` (atomic mode-`0600` `.tar.gz`),
   and `--include-ide-logs` (requires `--export`; IDE-native logs `idea.log`,
   VSCodium `logs/`, and Eclipse `.metadata/.log` are excluded by default
   because they can contain source excerpts, while `snapshot.json` records
   their paths, file counts, and byte sizes).
2. Bounded stdlib-only probing: `devcapsule runtime diagnose-probe` scans
   `/proc` (supervisor, `Xvnc`, `openbox`, `tint2`, parent `websockify`,
   `novnc-worker` children, stopped `T` processes, `Z` zombies, and redacted
   `argv`), reads cgroup v2 (`memory.current`, `memory.max`, `memory.peak`,
   `memory.events` `oom`/`oom_kill`, `cpu.stat` throttling, `cpu.max`, `pids`),
   inspects sockets/listeners, and runs 2-second monotonic probes labeled with
   `User-Agent: devcapsule-diagnose/<version>` and `X-DevCapsule-Diagnostic: 1`
   on `rfb.sock` (verifying the 12-byte `RFB 003.008\n` greeting), `/vnc.html`,
   authenticated `/websockify` (WebSocket `101` upgrade plus the first RFB
   greeting frame, reading `/run/devcapsule-display-token` in memory only),
   and web console `/` (`X-DevCapsule-Token` in memory). Host collection runs
   bounded `docker inspect` (3 s, extracting `Config.Env` variable names only,
   never values, and degrading cleanly when `--rm` removed the container),
   `docker exec` (5 s), and host-loopback HTTP probes (2 s).
3. Redaction and honesty boundaries: scrubs `?token=`, URL-encoded `token%3D`,
   `devcapsule-console-token` cookies, `Authorization`/`Cookie`/`Set-Cookie`/
   `X-DevCapsule-Token` headers, secret CLI flags, inline secret assignments,
   and saved checkout Docker environment values across `snapshot.json`,
   `session.json`, `.log`, and `.log.<n>.gz` files; states explicitly that
   arbitrary child output and IDE logs are not universally scrubbable; sets
   `browser_evidence.collected = false` (`mode: "manual-devtools"`) and
   documents manual DevTools capture in `docs/troubleshooting/diagnostics-and-logs.md`.
4. Dogfood test-isolation fix included: isolated `runtime_configuration.CHANNEL_PATH`
   in the synthetic in-capsule fixtures of `tests/test_checkout_commands.py`
   and `tests/test_version_sets.py` so they do not read the outer rc8 capsule's
   mounted `/run/devcapsule-configuration/listing.json`.

Pre-review gate passed on `c0bec50d`: `nox -s build` + `webconsole` (`mypy`
clean on 254 source files and 9 webconsole files; 2,347 unit tests passed, 37
deselected, 2 xfailed; 17 packaging tests passed; `docs-contract` 189 pages
passed; 357 webconsole tests passed) plus real-container E2E fault-injection
test `tests/e2e/test_session_diagnostics.py` (1 passed in 16.73 s: live healthy
probes, `SIGSTOP` `Xvnc` hang proving `/vnc.html` 200 and socket accept are
not mistaken for health, `SIGCONT` recovery, Ctrl+C exit 130 + `--rm`, and
post-mortem mode-`0600` `.tar.gz` with zero token leakage). Opened
[PR #293](https://github.com/ccozianu/devcapsule/pull/293) against
`release-0.3.0` and committed the review brief at
[brief-pr293-1.md](evidence/2026-10-27-diagnostics-snapshot/brief-pr293-1.md).

Codex (`gpt-6-astra`) delivered
[PR #295](https://github.com/ccozianu/devcapsule/pull/295) (`c190d1cf`),
accepted without a round and merged into `ws-maintenance/0.3.0-diagnostics-snapshot`
at `5cc52392`. The review added nine substantive hardenings and 33 new focused
regression checks (42 total in `test_diagnostics.py` and
`test_runtime_diagnose.py`):
1. Extended `_redaction.py` and `_sanitize_plain_bytes` to cover bare `TOKEN`
   keys, quoted inline values, `%`-bearing encoded tokens, and structured JSON
   credential fields while keeping non-secret path keys and `token_gate_active`.
2. Verified live container state across unfinished sessions from newest to
   oldest so a newer crashed session cannot shadow an older live container.
3. Replaced manifest text reads with a bounded 1 MiB `O_NOFOLLOW | O_NONBLOCK`
   regular-file reader refusing FIFOs, symlinks, and oversized manifests.
4. Added descriptor-pinned `_open_directory` traversal and `.absolute()` path
   preservation so ancestor symlinks and post-discovery directory-to-symlink
   swaps are refused on read.
5. Unified snapshot and archive writes under `_private_output` (`dir_fd`-pinned
   mode `0600` creation, atomic replacement, guaranteed scratch cleanup).
6. Bounded IDE log discovery at `MAX_IDE_LOG_ENTRIES = 4096` via lazy
   `os.scandir` and documented the limit in `docs/troubleshooting/diagnostics-and-logs.md`.
7. Preserved buffered WebSocket bytes across split or coalesced TCP reads,
   replied to Ping (`0x9`) with masked Pong (`0x8A`), and rejected malformed or
   masked server frames.
8. Anchored archive session identity to validated `session_dir.name` and
   stripped `.` in `_safe_slot_dir`, closing tar-slip injection from a mutated
   in-capsule `session.json`.
9. Converted `OSError` failures in `ProjectDiagnoseCommand.run` into redacted
   `DiagnosticsError` CLI errors (exit code 2).

Reviewer proposals not implemented (for owner consideration on a future slice):
1. Add an overall runtime-probe deadline budget that preserves partial probe
   results when multiple sequential 2 s probes time out inside the 5 s outer
   `docker exec` timeout.
2. Distinguish unlimited cgroup v2 `"max"` values from unreadable cgroup limit
   files in the snapshot schema (both currently serialize as `null`).
3. Automatic browser-side console/network capture (outside this slice per
   Deliverable 5's manual DevTools contract).

Post-merge gate passed on `5cc52392`: `nox -s build` + `webconsole` (`mypy`
clean on 254 source files and 9 webconsole files; 2,380 unit tests passed, 37
deselected, 1 xfailed, 1 xpassed; 17 packaging tests passed; `docs-contract`
189 pages including 17 aliases passed; 357 webconsole tests passed) and
real-container E2E `tests/e2e/test_session_diagnostics.py` against the newly
built `dist/devcapsule-local.pex` (1 passed in 21.15 s). Slice state:
integrating; [PR #293](https://github.com/ccozianu/devcapsule/pull/293) is
ready for the owner's merge into `release-0.3.0`.

## User documentation 0.3.0 CLI alignment and prose review (Batch 4) — 2026-10-30

Slice branch `ws-maintenance/0.3.0-docs-batch-4-everyday-dev-and-ai` (from
`origin/release-0.3.0` at `c2742621`) updates 10 `docs/*.md` files across
`docs/everyday-development/` (5) and `docs/working-with-ai/` (5) under
[`2026-10-30-user-docs-0-3-0-cli-alignment.md`](https://github.com/ccozianu/devcapsule/blob/main/engineering-docs/work-orders/2026-10-30-user-docs-0-3-0-cli-alignment.md)
and folds in the human-prose pass from
`2026-10-24-maintenance-docs-language-review-before-0-3-0.md`.

Key changes:
- Authored all 5 `status: planned` stubs in full (`status: planned` retired):
  `docs/everyday-development/git.md`, `docs/everyday-development/run-debug-test.md`,
  `docs/everyday-development/previews-and-ports.md`,
  `docs/working-with-ai/hosted-and-local-models.md`, and
  `docs/working-with-ai/review-and-change-agents.md`.
- Updated `ides-and-terminals.md` (`config ide`, `use frontend-ide vscode`,
  `run --ide codium --force` departure behavior, Eclipse `/ide-workspace`,
  Rider/`dotnet`), `clipboard-and-browser.md` (`host-browser` broker and `F11`
  fullscreen), `choose-an-agent.md` (`role: agents` preserved, retired stale
  pre-`0.3.0` personal-agent trust limit, added web-console `add` and writable
  `.git` guidance), `sign-in-and-defaults.md` (`codex/openai-api-key` and
  `antigravity-cli/gemini-api-key` secret bindings, `host-browser`, seeded
  settings), and `instructions-for-agents.md`; see the
  [Batch 4 verification ledger](evidence/2026-10-30-docs-batch-4/README.md).
- Opened [PR #325](https://github.com/ccozianu/devcapsule/pull/325) against
  `release-0.3.0`, dispatched `Codex (gpt-6-astra)` under
  [`review-brief.md`](evidence/2026-10-30-docs-batch-4/review-brief.md),
  accepted [PR #326](https://github.com/ccozianu/devcapsule/pull/326)
  (`5f734995`, 15 source-verified fixes across all 10 files) without a revision
  round, and merged it at `65fa4958`.
- Recorded unimplemented proposals (residual `_launcher.py` `GIT_USER_NAME` /
  `GIT_USER_EMAIL` forwarding under `inherit_legacy_configuration=False`, Batch
  5 follow-up on `docs/sessions/what-persists.md:18` Antigravity credential
  scope, and `bash -n` docs-contract check); post-merge gate passed
  (`docs-contract`: `192` pages; `website.sh build && check`: `23` tests, `196`
  HTML pages, `14,471` links/anchors; `pytest -q -k release_docs`: `92` passed;
  `nox -s smoke`: passed). Ready for owner merge into `release-0.3.0`; next
  step: execute final Batch 5 (`docs/sessions/`, `docs/collaboration/`,
  `docs/platforms/`, 9 files, 2 stubs).

## General saved Docker arguments — 2026-10-23

The owner broadened PR #253 before merge, then requested the same reviewer
for the implementation. Accepted the superseding
[work order](../../work-orders/2026-10-23-saved-docker-arguments.md).
One private JSON argument list replaces the experimental env-file store;
set-env remains a hidden-input convenience over that list. GPU options,
mounts and other raw options persist with token order intact. One-off options
follow saved options; Docker owns duplicate semantics. Inline env values are
masked in listings and printed previews; actual Docker arguments are unchanged.
The generalization gate passed: 1756 unit tests, 36 deselected, one xfail and
one xpass; 17 packaging tests; 293 webconsole tests; docs contract passed.
Focused tests passed (31 storage/argument checks and 15 renderer/argument checks).
A fake-value Docker probe proved literal tokens, empty values and one-off env
precedence on the existing recipe-11 base. No GPU execution was tested.
Claude Code / Claude Fable 5.1 delivered
[PR #255](https://github.com/ccozianu/devcapsule/pull/255), accepted at
`af39c59` after two revision rounds and merged into this branch. The review
masked the persistent launch session log, refused ambiguous environment
convenience operations before writes, handled overlapping split-token
candidates in redaction, and closed attached launcher-owned short spellings.
The implementor independently ran the six affected test modules: 319 passed.
The reviewer's final gate passed: 1769 unit tests, 36 deselected, two xfails;
17 packaging tests; docs contract 188 pages; 293 webconsole tests. The second
xfail is the known non-strict clock-dependent workflow claim test, which
xpassed in earlier runs.

Review evidence: [initial brief](evidence/2026-10-23-checkout-env/general-review-brief.md),
[round 1](evidence/2026-10-23-checkout-env/general-round-1.md),
[round 2](evidence/2026-10-23-checkout-env/general-round-2.md).
The final combined `nox -s build` gate passed: 1769 unit tests, 36 deselected,
one xfail and one xpass; 17 packaging tests; docs contract 188 pages;
293 webconsole tests. Log: `/tmp/checkout-args-final-gate.log` (temporary).
Slice state: integrating, ready for the human merge. The review checkout
was clean and has been removed with its merged local branch. No maintenance
mail was pending at handoff; publish and claim release follow this record.

Retained limits: the existing raw-option warning stays; ambiguous saved
lists still launch literally, but environment convenience commands refuse
rather than guess Docker's option schema. The helpers recognize the five
documented separate environment spellings, not environment letters inside
short-option clusters; such clusters pass through without masking. The user
page now states this boundary. No actual GPU execution, full IDE launch or
real credentials were used. No unanswered product choice blocks delivery.
Next: the human merges PR #253 into release-0.3.0, then host dogfooding with
application settings. Release tip and workflow are unchanged; no main merge
is needed. The previous env-file validation record below is historical,
superseded by this slice's work order and final evidence.

## Checkout environment slice — 2026-10-23

Owner-directed work on `ws-maintenance/0.3.0-checkout-env`, from release tip
`fb1970e`, targeting `release-0.3.0`. The owner explicitly authorized leaving
the completed e2e_videos branch. The original checkout's IDE changes remain
untouched. Accepted [work order](../../work-orders/2026-10-23-checkout-environment.md).
Implementation ready for the Claude Fable 5.1 PR review loop. The full gate
passed: 1732 unit tests, 36 deselected, one xfail and one xpass; 17 packaging
tests; docs contract 188 pages; 293 webconsole tests. Follow-up focused checks
passed (14 environment tests; 20 combined checks before the added CR case).
A Docker probe against the existing recipe-11 base passed literal values,
empty values and explicit --env precedence, using fake credentials only.
No full IDE launch or real service credentials were used.
Review brief: [implementation review](evidence/2026-10-23-checkout-env/review-brief.md).
[PR #253](https://github.com/ccozianu/devcapsule/pull/253) is the implementation.
Claude Code / Claude Fable 5.1 delivered
[PR #254](https://github.com/ccozianu/devcapsule/pull/254), accepted at `65bed97`
without a round and merged into the implementation branch. The review fixed
record lookup triggering unrelated recovery, validation after the optional
upgrade offer, corruption/OS error messages and absent-key rewrites. It added
lock-contention, registration, runtime-routing and broader no-disclosure tests.
Its full gate passed: 1745 unit tests, 36 deselected, one xfail and one xpass;
17 packaging; 188 docs pages; 293 webconsole. The implementor independently
ran 98 focused tests, all passed. The final full gate on the combined tree
passed too: 1745 unit tests, 36 deselected, one xfail and one xpass; 17 packaging
tests; docs contract 188 pages; 293 webconsole tests. The clean review checkout
and its merged local branch were removed. Slice state: integrating, ready for
the human to merge PR #253. Next: merge into release-0.3.0, then exercise the
commands on the host with real application settings during candidate dogfood.
No tag, candidate publication or mainline integration is implied by this PR.

Review limitations retained: env-file validation follows the earlier software
approval offer; list-env uses the existing host-only MUTATES guard, whose
message calls configuration read-only; use the hidden prompt for values that
begin with a dash because the shared CLI handles `--` as passthrough. The
managed format intentionally rejects comments and bare names rather than
silently importing host environment values. No wider parsing/guard change is
part of this slice. A cosmetic index spacing suggestion needs no follow-up.

Review environment finding: placing pytest scratch under the mounted home
makes `test_unmountable_staging_fails_loudly` see a mountable path. The reviewer
passed the gate with `/tmp/checkout-env-review-scratch`. Its first gate log
was inside the pytest scratch and was removed by pytest; gate logs must be
outside basetemp. Final validation uses tmpfs scratch and an external log. No merge from main is planned: this is a release slice based on
the current release tip, whose workflow and approval changes are already
present. The release branch is not synchronized or rewritten.

## User Documentation 0.3.0 CLI Alignment — Batch 5 (`sessions/`, `collaboration/`, `platforms/`) — 2026-10-30

Slice branch: `ws-maintenance/0.3.0-docs-batch-5-sessions-collab-platforms` ([PR #327](https://github.com/ccozianu/devcapsule/pull/327) targeting `release-0.3.0`, final batch of [2026-10-30-user-docs-0-3-0-cli-alignment.md](../../work-orders/2026-10-30-user-docs-0-3-0-cli-alignment.md)).

- Updated 9 `docs/*.md` files across `docs/sessions/` (5), `docs/collaboration/` (1), and `docs/platforms/` (3), retiring the final 2 `status: planned` stubs (`docs/sessions/several-projects.md` and `docs/sessions/another-machine.md`) so all 49 `docs/**/*.md` files and all 12 stubs across Batches 1–5 (`#319`, `#321`, `#323`, `#325`, `#327`) are complete with zero overlaps.
- Pair Review [PR #328](https://github.com/ccozianu/devcapsule/pull/328) (`PR327.1` by `Codex / gpt-6-astra`, `59bc1bae`) reviewed all 9 pages against `devcapsule-src/` and `devcapsule-webconsole/`, verified `macos.md` clean, and fixed 8 pages (`256 MiB` default log budget in `what-persists.md`, `HomeDefaults` keys `memory`/`cpus` and URL-encoded `<creator>/<slug>` paths in `another-machine.md`, `project list` host vs runtime scope and `DEVCAPSULE_CONFIG_HOME` isolated homes in `several-projects.md`, home-wide console `trust` scope, `env set` leading-dash rule, and `HttpOnly; SameSite=Strict` RFC 6265 host-shared cookie behavior in `web-console.md`, `--workstream` subcommand scope and `project-management` non-forwardability in `working-in-workstreams.md`, and ephemeral port wording / 3-command check scope in `start-stop-reconnect.md`, `linux.md`, and `windows-wsl2.md`). Verified independently, accepted without a round, and merged (`edcab618`).
- Unimplemented runtime proposal from PR #328 (out of scope for docs slice): isolate web-console authentication cookies per console instance/port so multiple consoles opened on `127.0.0.1` in one browser profile do not overwrite `devcapsule_console_token`.
- Post-merge validation passed: `docs-contract` (`192` pages), `./scripts/website.sh build && ./scripts/website.sh check` (`23` tests, `196` HTML pages, `14,462` links/assets/anchors), `92` `release_docs` unit tests, `nox -s smoke`, and `bash -n` on all 17 shell blocks. Ready for owner review and merge alongside PRs `#319`, `#321`, `#323`, and `#325`.

## The CLI UX redesign in rc4 — 2026-10-24

The owner answered the
[CLI UX redesign work order](../../work-orders/2026-10-24-cli-ux-redesign.md)
on 2026-10-24: items 1 to 9 in their words, items 10 to 24 as the agent's
proposals accepted for implementation, the release 0.3.0 rc4 (item 8), and
directed the implementation through the review-partner loop with the Codex,
gpt-6-astra pair, as a stack of pull requests to `release-0.3.0`. The stack,
one slice per pull request, each stacked on the previous, each with its
own review loop and brief under `evidence/2026-10-24-cli-ux/`:

0. **The work order itself**, `ws-maintenance/cli-ux-0-work-order`: the
   document and its records, reviewed in #258/#259 on `main`, carried here
   because the implementation lands on the release branch.
1. **The manifest, schema 2, and the owner's commands**: one writer with
   bare keys and the leading comment block kept; `[environment.required]`
   and `[environment.optional]` with reasons; `[recommendations]` for the
   IDE, memory and CPUs; `config require|offer|drop tool|env`, `config
   recommend`; `init --require/--offer/--ide/--agent` writing the new form
   with a project-only lock; `need` read, never written.
2. **The checkout's choices and the truthful listing**: `config ide`,
   `agent add|remove`, `tool omit|restore`, `set NAME VALUE|default`,
   `authorize|deny|forget`, `env`, `docker-args`; launcher-owned `memory`
   and `cpus` with workstation defaults; `config show` with EFFECTIVE,
   SOURCE and PENDING, computed, writing nothing; exit code 3 for a pending
   decision.
3. **`run` derives, reports and asks**: the resolve step retired, the
   resolution regenerated by `run`; the first launch asks what is pending,
   or exits 3 without a terminal; `--ide --agent --memory --cpus --env
   --authorize --save`; the second checkout registered by itself; a new
   mandatory need against a saved version set; `init` ends ready to run.
4. **Workstation trust and host access**: the D-0011 trust record, one
   acceptance per channel and vendor per workstation, replacing per-checkout
   base-image and vendor-download consents; D-0012's silent secure defaults,
   host X11 only by explicit consent, a recorded answer never re-asked.
5. **The console writes through the launcher**: a mounted request
   directory with write-then-rename files, the launcher applying each for
   the next launch, its computed listing mounted for the capsule's own
   `config show`.
6. **Removals, documentation, changelog**: Part 4 of the work order, the
   user pages, the command reference, rc4's changelog section.

Slice 0 is #260. Slice 1 is #261, `ws-maintenance/cli-ux-1-manifest`,
delivered 2026-10-24: 1813 unit tests, 36 deselected, one xfail and one
xpass; mypy clean; 37 new tests; its brief is
[brief-pr261-1.md](evidence/2026-10-24-cli-ux/brief-pr261-1.md). The
Codex gpt-6-astra pair's PR261.1 is #262, accepted at `468b1a2` without a
round and merged at `45bbf61`: the writer dropped root scalars and typed
extension values and left DEL unescaped; a manifest-only promotion rewrote
the lock; owner edits dropped unknown fields; init wrote shared files before
the consent batch failure; the rc3 flag mapping mishandled component aliases;
64 regression cases; the reviewer's gate 1877 unit tests, mypy clean.
Slice 2 is #263, `ws-maintenance/cli-ux-2-checkout`, delivered 2026-10-24:
1899 unit tests, mypy clean, 33 new tests; its brief is
[brief-pr263-1.md](evidence/2026-10-24-cli-ux/brief-pr263-1.md). Its
PR263.1 is #264, accepted at `49ebac4` without a round and merged at
`1451c94`: inspection no longer recovers an activation; a cpus edit keeps
legacy memory answers; missing pass-through variables and corrupt saved
arguments reported; legacy host answers and the base's display support
shown; the workstation digest normalized; 60 regression cases; the
reviewer's gate 1964 unit tests, mypy clean.
Slice 3 is #265, `ws-maintenance/cli-ux-3-run`, delivered 2026-10-24: 1967
unit tests, mypy clean, 10 new tests; its brief is
[brief-pr265-1.md](evidence/2026-10-24-cli-ux/brief-pr265-1.md). Its
PR265.1 is #267, one round: the review staged every answer so nothing is
written before the last blocking decision, fixed the registration names,
the run-once selections, the print-only path, the carriers and the saved
set's refusal (36 cases); round 1 asked for the second derivation to carry
a saved required consent (`run --save --authorize base-image default`
exited 2 on both branches), fixed at `189e54f` with the flag matrix;
accepted there, merged at `1a22a17`; the reviewer's gate 2006 unit tests,
mypy clean. Merged forward into slice 4, where the trust acceptance moved
onto the staged model (written with the answers, never before) and the
base selection takes the workstation trust at every reader: the
realization, the version-set history, the legacy resolve. The merged
slice's gate: 2010 unit tests, 36 deselected, one xfail, one xpass, mypy
clean (the merge commit's message overstates the count; this line is the
record).
Slice 4 is #266, `ws-maintenance/cli-ux-4-trust`, delivered 2026-10-24:
1972 unit tests, mypy clean, 6 new tests in `tests/test_trust.py`; the
trust record `trust.toml` under the launcher's config root, schema 1; the
review's `trusted` status and `superseded` host answers; the `trust`
decision, `--trust CHANNEL`, `config trust list|accept|withdraw`; its
brief is [brief-pr266-1.md](evidence/2026-10-24-cli-ux/brief-pr266-1.md).
Its PR266.1 is #270, accepted at `8975126` without a round and merged at
`694dfe8`: the integrity method bound into the acceptance, HTTPS
checksum-pinned origins only, re-acceptance keeping earlier origins; the
composed lock as the channel's source; the trusted base reaching
derivation, display inspection and realization over an older per-checkout
consent; denials normalized before trust; the staged trust reaching the
preview; the kept host answer disclosed with its new reason; the account
scope in the statement; 23 regression cases; the reviewer's gate 2045 unit
tests, mypy clean. One policy question for the owner from the reviewer:
D-0011 kept Antigravity's bare Cloud Run origin on per-version consent;
the slice lets the user trust that deployment explicitly, with the note
that the URL alone does not prove Google's ownership; confirm or restore
the exception.
Slice 5 is #268, `ws-maintenance/cli-ux-5-console`, delivered 2026-10-24:
1993 unit tests, mypy clean, the console session 299 tests, mypy clean;
21 new launcher tests and 6 console tests; the channel contract
`devcapsule-webconsole/CONFIGURATION-CHANNEL.md`, the launcher's watcher
and deferred requests, `config console list|apply|discard`, the in-capsule
listing "At launch, <time>". One design choice the work order did not
state, for the owner: a request from the capsule that widens the next
launch (a grant, a trust, a mount, a Docker option) is deferred to the
user's confirmation on the host, because anything inside the capsule can
write the mounted directory. Its brief is
[brief-pr268-1.md](evidence/2026-10-24-cli-ux/brief-pr268-1.md).
Its PR268.1 is #272, accepted at `8807a53` without a round and merged at
`fd1fdb5`: `forget` and any `env set` that is not a literal value wait
for the host (a forgotten denial restores workstation trust; a host
binding exposes a variable), explicit secure authorizations apply; the
watcher's child gets record locations only, its own session and process
group, EOF on stdin, the group killed on timeout; only the worker drains
at stop and saves what it did not run; requests carry a UUID and the
deferred store is keyed by project identity and canonical checkout path;
malformed files contained on both sides, a full queue refused, result
text bounded; a confirmed command's disk changes overlaid on the staged
answers; the page shows exposures, bounds its polling and says sending
confirms nothing; 46 launcher cases and the page script run under Node;
the reviewer's gates 2091 unit tests and 320 console tests, mypy clean.
For the owner, from the reviewer: a durable inbox for requests written
after the launcher stops, and direct console approval of wider access,
which a writable capsule directory cannot establish as the human's.
Slice 6 is #269, `ws-maintenance/cli-ux-6-docs`, delivered 2026-10-24:
five user pages rewritten, the command reference written, nine pages
patched, the changelog's candidate-4 section; the website's content
contract check against the checkout passed (188 pages); no code changed.
The retired spellings stay hidden in the code, each answering with its
replacement, because deleting them would rewrite the tests that use
`config resolve` as a fixture step; the owner decides whether to delete
them. Its brief is [brief-pr269-1.md](evidence/2026-10-24-cli-ux/brief-pr269-1.md).
Its PR269.1 is #271, accepted at `b6f5124` without a round and merged at
`4ab687a`, run from a second review worktree so it ran beside PR266.1:
thirteen findings, every page measured against the executable (94 help
paths, 62 focused cases); the pages now say what the launcher does. One
limitation it documented was already gone with PR #270 (the trust lookup
reads the checkout's selected lock) and was re-verified and removed in the
merge. The reviewer's seven code gaps, for the owner, each documented as
current behavior: `--print-command` can still materialize images and
write caches (Part 3.4 promised a read-only preview); `init --ide` still
asks for a per-checkout base consent instead of the channel trust, and
refuses without a terminal; `init --less-pedantic` is still accepted
silently and `run --force-config` fails as an unknown argument without
the migration note (Part 4); a raw `--shm-size` is refused with no user
setting (answer 6 named only memory and CPUs); `checkout register` cannot
rename a registered checkout; `pycharm check-runtime --help` runs its
checks. None of these is in the stack; each is a one-line direction.
The stack to `release-0.3.0`, in order: #260, #261, #263, #265, #266,
#268, #269, every slice with its review merged and merged forward; the
tip of #269 carries everything. The owner merges it in that order, or
merges #269 alone once the lower ones are reviewed as part of it.

The owner read the stack on 2026-10-24 and accepted the code. On the
documentation the owner found machine prose throughout, not only in the
fifteen pages this stack changed, and a missing conceptual entry page per
section, `docs/configuration/index.md` the named first case: what a
configuration is before capabilities, IDEs, approvals and limits. A final
review round of the documentation's language before 0.3.0 is the owner's
direction; it went to `project-management` by mail at `9fcfdb8db440` as
the booking, with the owner's words and the evidence, and is recorded in
the release overview as a condition of the final tag. Maintenance does not
begin the rewrite until project-management assigns it.

## Current State

The December 21 cut above supersedes the earlier candidate cycle.

Current as of 2026-11-17: rc3 published and download verified; see *RC3 publication*
above and the release overview. The dated entries below are historical.

**2026-10-28: VS Code as an IDE surface implemented, smoked and reviewed; PR #301 ready.**
Item 3 of [the scope decision of 2026-10-27](../2026-08-09-project-management/2026-10-27-decision-release-0-3-0-scope-at-rc8.md),
on `main`: Visual Studio Code joins 0.3.0 as a second provider of
`frontend-ide`, VSCodium the default, acquired on the developer's machine
from Microsoft under the `vscode-download` authorization and a D-0011 trust
channel, never redistributed. Implemented by Antigravity, Gemini 4 Argon
(High), in a session a power outage cut before its smoke finished, with the
slice uncommitted; taken over by Claude Code, Claude Fable 5.1, on the
owner's word, committed in two commits, pushed as `ws-maintenance/0.3.0-vscode`
from the release tip `9e78dce1`, and opened as
[PR #301](https://github.com/ccozianu/devcapsule/pull/301) into
`release-0.3.0`. The slice: the `vscode` component with Microsoft's
acquisition contract and the vscode-family runtime template at `/opt/vscode`;
pin 1.143.1 from the stable feed with url and sha256, matrix `embedded-29`,
`frontend-ide: (codium, vscode)` and `vscode-ide: (vscode)`; `canonical_name`
accepts a component named by one capability among several providers; the
usable lock keeps the pinned surface's closure and refuses a missing provider
by name; a surface without per-file artifacts establishes its channel from
the lock's own url and sha256; discovery from Microsoft's stable update
feed; the IDE lists and the docs. The second pair added the per-checkout
consent a surface's launch needs to the IDE smoke, since the smoke runs
non-interactively against an empty home and the launcher stops at
`vscode-download` otherwise. Recorded IDE smoke, run inside this capsule
from a temporary clone of the branch at `d74666ff`
(`~/worktrees/vscode-e2e-tmp`) with the executable built from it, on the
recommended v0.3.0-rc6 base: `nox -s ide-smoke -- --display --surface
vscode` passed in 87.5 s, Visual Studio Code downloaded from Microsoft and
verified, the formation built, the desktop and the console answered, an X11
window of class `code code` titled `… - Visual Studio Code` owned the
display, 645 distinct colours; the same for `codium` passed in 18.2 s. The
recording, the screenshot, the facts and the redacted launcher log are under
[evidence/2026-10-28-vscode](evidence/2026-10-28-vscode/README.md); the
matrix's verified edge says what that run proved and that no relaunch or
persistence check has run. The review (PR #302, PR301.1, Antigravity, Gemini
4 Argon (High), accepted without a round, merged at `241e7b10`) found the
lock's version, url and sha256 unchecked by `locked_artifacts`; an
empty-credential or whitespace URL establishing a trust channel, since
`urlparse` reports an empty username as `""`; the discovery accepting a
hostless or credentialed URL by prefix; `config ide` reporting the
recommendation table rather than the composed lock it had written; a
docstring contradicting the wrapped VS Code tarball; and the IDE lists in
two orders, with no statement of when the download happens, both fixed.
Gate on the merged tip `241e7b10`: mypy clean over 261 files and 9 console
files, 2544 unit tests passed, 38 deselected, one xfail and one xpass,
packaging 17, the documentation contract 190 pages including 17 aliases
(the website submodule initialized in the worktree for it), the console
357; log `/opt/devcapsule-gate/2026-10-28-vscode-merged-build.log`. The
review partner's print mode was silent for 36 minutes, with progress visible
only in the engine's own log and the worktree; the owner directed the
streaming forms and the relay rule, recorded in `WORKFLOW-LOCAL.md` items 4
and 8 and in the loop document, and a work order in three layers sent to
project-management as
`2026-10-28-maintenance-agent-run-supervision.md` (coordination `b04131ea`).
Judgments for the owner in PR #301: the `vscode-ide` capability beside the
provider form the order named; the closure generalization in `usable_lock`;
the channel fallback for surfaces without artifacts. Awaiting the owner's
merge of PR #301 into `release-0.3.0`; the next candidate carries it, and
the changelog's next-candidate entry follows at the cut.
**2026-10-28: the configuration home and the home commands implemented; PR #299 ready.**
The slice of the [work order of 2026-10-27](../../work-orders/2026-10-27-configuration-home-and-the-home-commands.md),
designed by the owner in the project-management session and ordered
there (in PR #297 to `main`), implemented by Codex, gpt-6-astra, with
Claude Code, Claude Fable 5.1, as the review partner, dispatched from the
project-management session on the owner's word. `DEVCAPSULE_CONFIG_HOME`
names the one configuration home; set, data, state and cache are
subdirectories of it; unset, the four XDG directories as before.
`settings.toml` holds the defaults and the accepted channels under a
schema integer and `minimum-devcapsule`, the first file to declare its
minimum reader; `workstation.toml` and `trust.toml` are not read. The
`devcapsule home` group holds `show`, `trust list|accept|withdraw` and
`default`, from any directory; the three mutating spellings under
`project config` are deleted; a project-less `trust accept` takes the
channel from the embedded matrix's pin through the one function the lock
path uses. The word "workstation" is gone from code, docs and D-0011,
which is amended and renamed. The implementor stopped twice: on the
order's evidence location, capsule-local and so invisible to the host
daemon, moved to the host-backed home; and on `packaging`, a dependency
the PEX does not carry, caught by the packaging gate and replaced by a
three-integer comparison. The review (PR #300, PR299.1, accepted without
a round, merged at `e83c0881`) found the launcher exporting the variable
into the capsule as `/etc/devcapsule/home`, so every launcher-owned write
inside a capsule, the recursive dogfood's among them, failed under a
root-owned mount parent, reproduced with `checkout notifications post`;
now the capsule reads the launcher's settings from the mount until it has
settings of its own, writes only its own, and names no home, which
retires the order's in-capsule refusal, a rule change recorded for the
owner under the pull request's judgments. The review also deleted the
renderers the one document made dead and an environment reach in
`atomic_write`; the implementor had already routed session logs and the
managed bindings through the home before the review was cut. Gates on
the merged tip: mypy clean over 259 files and 9 console files, 2515
unit tests, 37 deselected, one xfail and one xpass, packaging 17, the
documentation contract 190 pages, the console 357. No image, capsule,
tag or dispatch was used. Awaiting the owner's merge of PR #299 into
`release-0.3.0`; the next candidate carries it.
**2026-10-27: diagnostics snapshot and sanitized export ready for merge (#293).**
Implemented `devcapsule project diagnose` and `devcapsule runtime diagnose-probe`
on `ws-maintenance/0.3.0-diagnostics-snapshot` targeting `release-0.3.0`
([PR #293](https://github.com/ccozianu/devcapsule/pull/293)), completing
Deliverable 4 and the manual browser-evidence contract of Deliverable 5 in
[2026-10-08-persistent-session-diagnostics.md](../../work-orders/2026-10-08-persistent-session-diagnostics.md).
Codex (`gpt-6-astra`) review [PR #295](https://github.com/ccozianu/devcapsule/pull/295)
(`c190d1cf`) was accepted without a round and merged at `5cc52392` (nine
hardenings, 42 focused checks). Post-merge `nox -s build` + `webconsole` passed
(`mypy` 254 + 9 files; 2,380 unit, 17 packaging, 189 docs pages, 357 webconsole)
and real-container E2E `tests/e2e/test_session_diagnostics.py` passed (`21.15 s`).
Awaiting the owner's merge of PR #293 into `release-0.3.0`.
**2026-10-27: C20, release documentation automation, implemented; PR #294 ready.**
The slice of the [work order of 2026-10-27](../../work-orders/2026-10-27-release-documentation-automation.md),
ordered by project-management on the owner's direction and merged into
`main` by PR #292, implemented by Codex, gpt-6-astra, with Claude Code,
Claude Fable 5.1, as the review partner, dispatched from the
project-management session on the owner's word. One helper,
`devcapsule-src/scripts/release-docs.py`: `promote` applies the lifecycle
on the release branch, `check` names every unmet obligation at the tag,
`notes` prints the release body without its front matter, `published`
refuses a listed version without a final download; PyYAML joins the
development dependencies. The release workflow's final-tag path checks
before it publishes, passes the notes as the body, and dispatches the
test-site build after; the website workflow runs `published` in both
modes. The `docs-<version>` rule, the contract's `source-version`
wording, the runbook and the overview changed with it. The implementor
found the order's ordering loose: the final tag's commit must equal the
accepted candidate's, so the promotion, the notes and the `docs-X.Y.Z`
push go before the last candidate, not merely before the final tag; the
runbook says so. The review (PR #296, PR294.1, accepted after one round,
merged at `7bb8883`) fixed two correctness defects: the placeholder rule
refused the 0.2.14 notes as published, which carry `--path <checkout>` in
code spans, so a placeholder is now angle-bracketed prose outside code
and autolinks, wrapped across lines or not but never across a paragraph
break, the round's correction; and the manifest reader refused a candidate
listed as `development`, a shape R-DOCS-003 admits, which would have
failed the website guard on a valid file. The reviewer's gate on the
merged tip: mypy clean over 249 files, 2430 unit tests passed, 36
deselected, one xfail and one xpass; packaging integration 17; the
documentation contract 189 pages; the console mypy clean over 9 files,
357 tests; the implementor's gate on the merged branch the same. No
`actionlint` on the capsule: the two workflows were checked by reading,
by `yaml.safe_load` and by `bash -n` on every run block; the final-only
steps run for the first time at the final tag, before anything is public.
Not proven: the content check on a promoted manifest, since `docs-0.3.0`
does not exist yet; the pinned consumer's parser accepted the promoted
file on its own. The 0.3.0 sequence the runbook now has: notes and
`promote 0.3.0` on the release branch, the `docs-0.3.0` push at that
commit, the merge to `main`, the last candidate, its acceptance, `check
0.3.0`, the final tag; the owner reads the test site and promotes it.
Next: the owner merges PR #294 into `release-0.3.0`; the slice rides the
next candidate; the status line above and the changelog's next-candidate
entry follow with it.

**2026-10-26: rc8 tagged, published and verified.** The owner merged
PR #291 at `8afa5f6`; `8d41fab` is an ancestor of `main`; `v0.3.0-rc8` on
`8d41fab`, the candidate gate `mainline` with no unintegrated commits from
a detached checkout, the atomic push, run 40271738816 passed, the
prerelease public with its three assets; downloaded, the checksum
verified (SHA-256 `5f1f8429…`), the manifest's base reference the
published recipe-11 digest, `version --json` from an empty directory
`0.3.0rc8` at `8d41fab`. The downloaded executable migrated a copy of the
trading sample to schema 2. The overview's rc8 entry and the changelog's
candidate-8 line record it. Note for the next cut: run the downloaded
executable directly after `chmod +x`; `python3 -I devcapsule.pex` picked
up another installation in this capsule and reported a different version.
The owner's gate of 2026-10-26 is met. Next: the owner regenerates this
repository's, the website's and the samples' manifests; the diagnostics
snapshot, image cleanup and C20; the documentation round before the
final tag.

**2026-10-26: rc8 in preparation.** The owner merged PR #289; the
release tip is `9e4a2a8`. Full `nox -s build` on it from a separate
worktree: mypy clean over 248 files, 2338 unit tests passed, 36 deselected, 1 xfailed, 1 xpassed, packaging integration 17, console 357; the
documentation contract 189 pages. The throwaway copy
`4PR-9-release-0.3.0`, the release tip (this record's commit) plus the
cherry-pick of `62fa063`, is the pull request for the owner's merge. On
that merge, the rc7 steps with `rc8` in place of `rc7`: the ancestry
check, the annotated tag on the tip, the release protocol from a detached
checkout expecting `mainline`, the atomic push of branch and tag, the
backend run, the download into `~/.cache/devcapsule-releases/v0.3.0-rc8`
with checksum and version verified, the overview's rc8 entry and the
changelog's candidate-8 line. The owner's gate of 2026-10-26 is met by
this candidate; the diagnostics snapshot, image cleanup and C20 stay with
the next; the documentation round before the final tag.

**2026-10-26: the manifest's two schemas as classes, implemented; PR #289 ready.**
The slice of the order of 2026-10-26, implemented by Claude Code, Claude
Fable 5.1, with Codex, gpt-6-astra, as the review partner (PR #290,
PR289.1, accepted at `94d2108` without a round, merged at `f4d0566`). One
pure module, `configuration/manifest_schemas.py`: `ManifestV1`,
`ManifestV2`, `read_manifest`, `upgrade` by the order's laws; the
boundary `manifest.current_manifest`, the IDE question answered by the
component catalog since the configuration core may not import the matrix;
every consumer reads schema 2; `CapabilityPolicy.layered` deleted, the
compatibility branches it gated keyed on the lock (`legacy_lock`: no
provider evidence, or a generation before embedded-27, which no release
carried between 22 and 27); `init --regenerate` writes a schema-1 file as
schema 2 with the leading comment block kept and says so, a schema-2 file
stays byte for byte, plain `init` honors either schema and refuses to
append a recommendation to a schema-1 file. Departures from the order's
letter, each for the owner in the PR body: `ManifestV2.read` folds a
carried-over `workflow-type` instead of refusing it, since rc4 to rc7
wrote such files; the environment and recommendation tables are kept as
written beside their values; the IDE a schema-1 file required is the
owner's checkout default at `init`, and the recommended IDE is the
`run` default only when the lock pins none; the two-IDE refusal cannot
name `config drop`, which the same admission refuses first. The review
made admission lossless (`document()` reproduces the file, explicit
empties included), validated the schema-1 policy before migration, and
added the launch test for a migrated project's old checkout. Gate on
`f4d0566`: mypy 248 files, 2338 unit tests (36 deselected, 1 xfailed,
1 xpassed), 17 packaging, 357 console, docs 189 pages. Acceptance on
scratch copies of the trading sample and the rc3 AI Learning manifest in
the PR body. Awaiting the owner's merge; then the repository's own,
the website's and the samples' manifests are the owner's regeneration.

**2026-10-26: the manifest's two schemas as classes; regenerate migrates.**
The owner, on learning that `init --regenerate` left the AI Learning
manifest at schema 1, ruled that regeneration migrates the manifest to
schema 2 and that the codebase keeps schema 1 and schema 2 explicitly
represented as classes; a gate of the final 0.3.0 tag. Written as
[2026-10-26-manifest-schemas-as-classes.md](../../work-orders/2026-10-26-manifest-schemas-as-classes.md),
listed in `index.md`, on `ws-maintenance/manifest-schema-classes` from the
release tip `e415e5b`, for the owner's edits in the IDE and merge. The
design: one pure module with `ManifestV1`, `ManifestV2`, `read_manifest`
and `upgrade`, each class strict about the other's words, tolerant of
unknown tables; the upgrade laws (need to required, a required IDE to the
IDE recommendation, the SDK-major table dropped, `workflow-type` folded
into `[workflow].mode`); every consumer reads a `ManifestV2`;
`init --regenerate` writes the migrated manifest with the leading comment
block kept and says so, a schema-2 file stays byte for byte; the owner
commands migrate through the same path. The gate is recorded in the
overview. Merged the same day: PR #283 (the documentation order), #285
(D-0015) and #287 (the workstation-commands bug).

**2026-10-25: rc7 tagged, published and verified.** The owner merged
PR #286 at `77ac058`; `73bbe53` is an ancestor of `main`; `v0.3.0-rc7` on
`73bbe53`, the candidate gate `mainline` with no unintegrated commits from
a detached checkout, record at `/opt/devcapsule-gate/rc7-release-protocol.json`;
pushed; backend run 40198740279 passed; the prerelease is public with its
three assets; the download under `~/.cache/devcapsule-releases/v0.3.0-rc7`
verifies, SHA-256 `1fe418a2…`, the manifest's base reference the published
recipe-11 digest, `devcapsule version` reporting `0.3.0rc7` at `73bbe53`.
The overview's rc7 entry and the changelog's candidate-7 line are
written. Next, the owner's: regenerate a project lock with rc7 and test
the console on the published base; then the diagnostics snapshot, image
cleanup and C20 for the next candidate; the documentation language review
before the final tag.

**2026-10-25: rc7 in preparation.** The owner merged PR #284; the
release tip is `349b3ad`. Full `nox -s build` on it from a separate
worktree: mypy 246 files, 2282 unit tests, packaging integration 17,
console 357; the documentation contract 189 pages. The throwaway copy
`4PR-8-release-0.3.0`, the release tip (this record's commit) plus the
cherry-pick of `62fa063`, is the pull request for the owner's merge. On
that merge, the rc6 steps with `rc7` in place of `rc6`: the ancestry
check, the annotated tag on the tip, the release protocol from a detached
checkout expecting `mainline`, the atomic push of branch and tag, the
backend run, the download into `~/.cache/devcapsule-releases/v0.3.0-rc7`
with checksum and version verified, the overview's rc7 entry and the
changelog's candidate-7 line. The published-base gate is met by this
candidate. The diagnostics snapshot, image cleanup and C20 stay with the
next candidate; the documentation language review before the final tag;
D-0015, a project's own constraint on its base, is proposed for V1.

**2026-10-25: the published recipe-11 base pinned; rc7 next.** The
owner built the base from the published rc6 executable and pushed it as
`mycodespaceai/devcapsule-base:v0.3.0.rc6`, digest `8c97d308…`; the registry
copy re-inspected by digest: linux/amd64, `ubuntu-24.04@11`, contained
display, launcher-supplied runtime, the six services, the console at
`/opt/devcapsule-webconsole`, source revision `2ed8ecf`. The pin is
[PR #284](https://github.com/ccozianu/devcapsule/pull/284) on
`ws-maintenance/base-recipe-11-pin` from `b19d654`, implemented by the
Codex and gpt-6-astra pair from the brief under
`evidence/2026-10-25-base-recipe-11/`, session
`01a172d9-a9a3-7f43-b7ec-1e6f8c7547b2`, reviewed by Claude Fable 5.1:
`_V0_3_0_RC6_BASE` appended newest-last, the recipe-9 pin kept (retirement
is the owner's act under D-0007) with a test that its locks still resolve
as a known base of the family; matrix `embedded-28`; the ten golden locks
and this repository's lock regenerated by the executable, each diff the
matrix line and the base table only; the lock's base table gains
`recipe-source` so consent links the recipe at its current path without a
matrix lookup, older locks falling back to the legacy path; the rc6 and
rc2 executables read the new lock. Full gate at `dedb485`: 2282 unit,
packaging 17, console 357; the review re-ran the base-contract and matrix
modules (49) and checked every lock diff. Accepted, no round. On the
owner's merge: the rc7 record, the pre-candidate copy, the tag; a
regenerated lock in any project then moves to recipe 11, the AI Learning
bootstrap among them. `config show` prints the base's digest and not its
contract; left as is.

**2026-10-25: documentation work order from the owner's outside list.**
The owner brought an analysis, made outside this project, of a
complementary product's documentation and eight improvements it suggests for
ours, and asked for it as a work order attached to an existing workstream.
Written as
[2026-10-25-documentation-orientation-and-concepts.md](../../work-orders/2026-10-25-documentation-orientation-and-concepts.md),
listed in `index.md`, on `ws-maintenance/docs-orientation-order` from the
release tip `7c86141`, the rc7 publication record, for the owner's edits in the IDE and merge. Grounded
against `docs/` at that tip, the rc6 executable and the content contract:
the sidebar's first group is the six role pages in the contract's order,
not a misordered section; *What persists* is already the storage table;
the configuration entry page already defines the words; glossary and
recipes are items 5 and 6 of the eleven open user-docs proposals, taken as
decided by the owner's handing-over. Kept, corrected: *what it is not* on
the overview and `/why/`; a *What a capsule is* page leading Getting
started; two columns and a *when the manifest changes* section on *What
persists*; a `docs/recipes/` area, four recipes on catalog capabilities; a
background-agents section in the workstreams guide; and, as Part B after
the final tag's documentation round, the Windows role moved up in the
contract, a five-step landing strip as a new contract section, one
dogfooding journal entry. Dropped: a separate concepts area, a Scala recipe,
product names in `docs/`. Attached to `maintenance`, joining the booked
language review (`9fcfdb8db440`) so the pages are rewritten once.

**2026-10-25: rc6 tagged, published and verified.** The owner merged
PR #282 at `b64187f`; `2ed8ecf` is an ancestor of `main`; `v0.3.0-rc6` on
`2ed8ecf`, the candidate gate `mainline` with no unintegrated commits from
a detached checkout, record at `/opt/devcapsule-gate/rc6-release-protocol.json`;
pushed; backend run 40162886659 passed; the prerelease is public with its
three assets; the download under `~/.cache/devcapsule-releases/v0.3.0-rc6`
verifies, SHA-256 `6cef940e…`, `devcapsule version` reporting `0.3.0rc6`
at `2ed8ecf`. The overview's rc6 entry and the changelog's candidate-6
line are written. Next, the owner's: test the download, the console's
configuration page first; then the diagnostics snapshot, image cleanup
and C20 for the next candidate; the documentation language review before
the final tag.

**2026-10-25: rc5 regression repaired; rc6 in preparation.** The owner's
test of the rc5 download found the console's configuration page failing:
`/api/configuration` ran `config list`, retired by candidate 5, status 2.
[PR #281](https://github.com/ccozianu/devcapsule/pull/281) on
`ws-maintenance/console-config-show` from the release tip `1f1a5cc`:
`cd128bb` points the console's `cli.py`, the runtime configuration's
launcher command, the PyCharm launcher's lock hint and the channel's
read-only verbs at `config show`; `ed01b4d` adds the forcing functions,
the console's nox session installing the launcher from this checkout, a
`READ_COMMANDS` table in the console, and `test_launcher_contract.py`
against the launcher's own command tree (commands exist and take
`--json`; the channel's verbs equal the launcher's applied, deferred and
subverb sets; widening equals deferred; the secure authorizations agree;
the channel document lists the verbs; the listing row's fields). Full
gate on `ed01b4d` after clearing a stale `__pycache__`: mypy 246 files,
2281 unit tests, packaging integration 17, console 357 (31 new). The
owner merged it; the release tip is `5daf5a2`, the same tree. The owner's
direction: cut rc6 now. The throwaway copy `4PR-7-release-0.3.0`, the
release tip (this record's commit) plus the cherry-pick of `62fa063`, is
the pull request for the owner's merge; on that merge, the rc5 steps
with `rc6` in place of `rc5`: the ancestry check, the annotated tag on
the tip, `scripts/release-protocol.py v0.3.0-rc6 --output
/opt/devcapsule-gate/rc6-release-protocol.json` from a detached checkout,
expecting `mainline`; the atomic push of the branch and the tag; the
backend run; the download into `~/.cache/devcapsule-releases/v0.3.0-rc6`
with checksum and version verified; the overview's rc6 entry and the
changelog's candidate-6 line. The diagnostics snapshot, image cleanup
and C20 stay with the next candidate; the documentation language review
before the final tag.

**2026-10-25: rc5 tagged, published and verified.** The owner merged
PR #280 at `35d74d9`; `03ed348` is an ancestor of `main`; `v0.3.0-rc5` on
`03ed348`, the candidate gate `mainline` with no unintegrated commits from
a detached checkout, record at `/opt/devcapsule-gate/rc5-release-protocol.json`;
pushed; backend run 40147675417 passed; the prerelease is public with its
three assets; the download under `~/.cache/devcapsule-releases/v0.3.0-rc5`
verifies, SHA-256 `429aefee…`, `devcapsule version` reporting `0.3.0rc5`
at `03ed348`. The overview's rc5 entry and the changelog's candidate-5
line are written. Next, the owner's: test the model's commands on the
download; then the diagnostics snapshot, image cleanup and C20 for the
next candidate; the documentation language review before the final tag.

**2026-10-25: rc5 in preparation.** The owner merged the three slices;
the release tip is `d01fb8c`. Full `nox -s build` on it from a separate
worktree: mypy 246 files, 2281 unit tests, packaging integration 17,
console 326; the documentation contract 189 pages. The throwaway copy
`4PR-6-release-0.3.0`, the release tip (this record's commit) plus the
cherry-pick of `62fa063`, is the pull request for the owner's merge. On
that merge: confirm the release tip is an ancestor of `main`; `git tag -a
v0.3.0-rc5 <tip> -m 'DevCapsule 0.3.0 candidate 5'`; from a detached
checkout of the tag, `scripts/release-protocol.py v0.3.0-rc5 --output
/opt/devcapsule-gate/rc5-release-protocol.json`, expecting `mainline`;
push the tag; the backend run; download into
`~/.cache/devcapsule-releases/v0.3.0-rc5`, verify the checksum and the
version; record rc5 in the overview and the changelog's candidate-5 line.

**2026-10-25: capabilities and components, slice 3 accepted; the stack is
complete.** Slice 3, the retired spellings deleted, the documentation on
the model, the configuration entry page and the candidate-5 changelog, is
[PR #279](https://github.com/ccozianu/devcapsule/pull/279) on
`ws-maintenance/capabilities-3-docs` into slice 2's branch, Codex session
`01a1702e-7625-7230-adc1-7a9fb6d98e4b`. One review round: the console's
configuration channel still named the deleted `agent` and `tool` verbs on
both sides (the brief's "do not touch the web console" caused it; the
round lifted it), the listing labelled rows "agent" by a credentials-slot
rule, `init` kept its own grammar and lacked `--with`, the pages carried
the previous day's date; fixed at `1ae09df`. Accepted there: full gate
from a separate worktree, mypy 246 files, 2281 unit tests, packaging
integration 17, console 326; the documentation check 189 pages; the
commands and the channel classifier verified by hand. The three slices
(#276, #277, #279) are the owner's to merge in order into
`release-0.3.0`; each later PR targets the previous slice's branch, so
GitHub retargets it as the earlier one merges. The next candidate, rc5,
follows the merges, with the diagnostics snapshot, image cleanup and C20
still to come, and the documentation language review before the final tag.
**2026-10-25: capabilities and components, slice 2 accepted; slice 3
running.** Slice 2, the owner's and the developer's commands, the
resolution recommendation and the provider choice, is
[PR #277](https://github.com/ccozianu/devcapsule/pull/277) on
`ws-maintenance/capabilities-2-commands` into slice 1's branch, Codex
session `01a17009-1972-75e1-a5e1-29bc111a6de4`. Codex stopped first on a
real blocker: the rc4 reader refuses an unknown key under
`[recommendations]`, so the order's `[recommendations.resolution]` was
unreadable by rc4; the reviewer verified with the rc4 executable that an
unknown table under `[capabilities]` is tolerated silently, moved the
table to `[capabilities.resolution]` and corrected the order (`168181d`);
the reviewer also struck the reason on a resolution recommendation, by
the owner's rule of removal, nothing reading it (`34fa5f1`). One review
round: `compose_lock` had become a writer, the resolver's steps were not
legible and the lock's shape depended on inputs, the resolution's reason
was encoded in a key, two messages named retired words, base rows showed
a provider; fixed at `be3821c`. Accepted there: full gate from a separate
worktree, mypy 244 files, 2191 unit tests, packaging integration 17,
console 320; the commands verified by hand on a scratch project. Slice 3,
the retired spellings deleted, the documentation on the model, the
configuration entry page and the candidate-5 changelog, is running on
`ws-maintenance/capabilities-3-docs`, worktree `maintenance-impl-3`,
session `01a1702e-7625-7230-adc1-7a9fb6d98e4b`. The owner merges #276 then
#277; #277's PR targets #276's branch.
**2026-10-24, night: capabilities and components, slice 1 accepted.** The
owner merged the work order (PR #275) and swapped the roles: Codex with
gpt-6-astra implements, Claude Fable 5.1 reviews, the owner merges.
Slice 1, the catalog and derivation on one capability table with the rc4
commands still working, is [PR #276](https://github.com/ccozianu/devcapsule/pull/276)
on `ws-maintenance/capabilities-1-model` into `release-0.3.0`, Codex
session `01a16fe7-2eeb-7b70-8013-0d585196e04b`, brief under
`evidence/2026-10-24-capabilities/`. One review round: the listing had
rewritten the capability's name with its minimum, the base refusal
special-cased "Python", a versionless locked provider failed without a
minimum, and the retired-table note had two spellings; fixed at `5530843`.
Accepted there: full gate from a separate worktree, mypy 243 files, 2130
unit tests, packaging integration 17, console 320; the acceptance greps
hold; the owner's three-requirement use case and the AI Learning rc2
files verified by hand (refusal naming 3.12; byte-identical regenerated
lock; the old table dropped on the next owner write). Slice 2, the
commands, run flags, resolution recommendation and provider choice, is
running on `ws-maintenance/capabilities-2-commands`, stacked on slice 1,
worktree `maintenance-impl-2`, session `01a17009-1972-75e1-a5e1-29bc111a6de4`.
The owner merges #276 when ready; slice 2's PR targets slice 1's branch.

**2026-10-24, late: the next work order drafted.** Reviewing rc4's
vocabulary, the owner found the split of components into IDEs, agents
and tools unjustified and settled the model with the agent in
conversation: capabilities (the project's word) provided by components
(the catalog's), the surface the one special role, cardinality a property
of the capability, and the project able to require, offer or recommend a
capability and, optionally, recommend its resolution. The draft
[work order](../../work-orders/2026-10-24-capabilities-and-components.md)
refactors the redesign's output: it deletes the `-agent` kind, the
matrix's refusal of agents in the shared contract and the three command
families, and adds `[recommendations.resolution]` and a minimum version on any
requirement; the SDK major is removed entirely by the owner's ruling. Its
Part 5 asks the owner nothing: the implementation choices are taken by the
agent within the rulings and the owner reverses any by a word; the two
that change scope, deleting the rc4 aliases and targeting the final 0.3.0
tag, are marked. The owner struck cardinality from the model and tabled
the renaming of the IDE role to the capsule's entry point as D-0014,
proposed and in scope for V1; the order and the records say the IDE owns
the container's lifetime and can make use of the display, never that it
owns the display. The owner's complaint that every work order makes work
for them is taken: an order is written as decisions taken, not as
questions. Nothing is implemented.

**2026-10-24, evening: rc4 tagged, published and verified.** The owner
merged PR #274 at `c04cb4e`; `78a9c66` is an ancestor of `main`;
`v0.3.0-rc4` on `78a9c66`, the candidate gate `mainline` with no
unintegrated commits from a detached checkout, record at
`/opt/devcapsule-gate/rc4-release-protocol.json`; pushed with the branch;
backend run 40123896286 passed; the prerelease is public with its three
assets; the download under `~/.cache/devcapsule-releases/v0.3.0-rc4`
verifies, SHA-256 `474fea1e…`, `devcapsule version` reporting `0.3.0rc4`
at `78a9c66`. The overview's rc4 entry and the changelog's candidate-4
line are written. The AI Learning setup the owner asked for is delivered
in chat from the dry run described below. Next, the owner's: test the
redesigned commands on the download; then the diagnostics snapshot, image
cleanup and C20 for the next candidate; the documentation language review
before the final tag, booked with project-management.

**2026-10-24, evening: rc4 in preparation.** The owner merged the CLI UX
stack, #260 to #269, the release tip at `3cc8a50`. The full `nox -s build`
on it failed in the packaging integration: one test of seventeen expected
`config check` to pass without the base channel trusted and the retired
`--sdk-major` flag to resolve; the unit gates the slices ran never execute
that suite. Fixed as a test-only change at `fe886ad`, pushed to the release
branch directly as a release-blocking gate fix; the full gate on it passed
(mypy 242 files, 2091 unit tests, packaging integration 17, the console
session). The throwaway copy `4PR-5-release-0.3.0`, the release tip (this
record's commit) plus the cherry-pick of `62fa063`, test-merged cleanly into `main` and is the pull
request for the owner's merge. On that merge: confirm the release tip is
an ancestor of `main`; `git tag -a v0.3.0-rc4 <tip> -m 'DevCapsule 0.3.0
candidate 4'`; from a detached checkout of the tag,
`scripts/release-protocol.py v0.3.0-rc4 --output
/opt/devcapsule-gate/rc4-release-protocol.json`, expecting `mainline`;
`git push --atomic origin release-0.3.0 v0.3.0-rc4`; the backend run;
download into `~/.cache/devcapsule-releases/v0.3.0-rc4`, verify the
checksum and the version; record rc4 in the overview and the changelog's
candidate-4 line. The owner also asked for the AI Learning bootstrap
project's optimal setup with the rc4 launcher; the dry run against a scratch
clone found `init --regenerate` leaves the lock byte-identical on the
unchanged matrix, the owner commands rewrite the manifest to schema 2, and
non-interactive `init` still needs `--authorize base-image default` and the
agent download consents despite workstation trust, the gap already recorded.

**2026-10-24: rc3 tagged, published and verified.** The owner merged
PR #257 at `cf760b8`; `a22a215` is an ancestor of `main`; `v0.3.0-rc3` on
`a22a215`, the candidate gate `mainline` with no unintegrated commits from
a detached checkout, record at `/opt/devcapsule-gate/rc3-release-protocol.json`;
pushed atomically with the branch; backend run 40052369307 passed; the
prerelease is public with its three assets; the download under
`~/.cache/devcapsule-releases/v0.3.0-rc3` verifies, SHA-256 `be739875…`,
`devcapsule version` reporting `0.3.0rc3` at `a22a215`. The overview's rc3
entry, the table and the changelog's candidate-3 date are written. Next,
the owner's: test the saved Docker arguments and the approvals prompt on
the download; provider acceptance of the new agent pins; the network
node's check on a fresh project. Then rc4's slices: forced configuration,
the diagnostics snapshot, the schema-version slice on the owner's go,
image cleanup after the design review, C20.

**2026-10-24: rc3 in preparation, by the owner's direction.** The owner
needs the saved Docker arguments on a downloaded candidate to test
development scenarios, environment variables and GPUs among them, so
candidate 3 is tagged now with what the release branch carries: software
approvals at launch (PR #250, review #251), the saved Docker arguments
(PR #253, review #255) and the regenerated shared lock (`0c1a555`).
Forced configuration, the diagnostics snapshot and the schema-version
slice move to rc4 with image cleanup and C20; the overview records the
direction and the changelog has its candidate-3 section. `main` is ahead
of the release branch by PR #252, the AI Learning sample, and PR #256, the
`.idea` rule; a test merge of the copy into `main` was clean, and `main`
is not merged into the release branch this time, since nothing on it is
release content and the owner gave no such direction. The full gate on
the release tip `a22a215`: mypy clean over 224 files, 1769 unit tests
passed, 36 deselected, 2 xfailed, packaging integration 17 passed, the
documentation contract 188 pages, the web console clean and its tests
passed. The throwaway copy `4PR-4-release-0.3.0`, the release tip plus the
cherry-pick of `8b7fbc3` keeping `main`'s version files, is
[PR #257](https://github.com/ccozianu/devcapsule/pull/257) into `main`, the
gate posted on it. The session is interrupted here by the owner; the claim
is released; nothing is uncommitted. On resumption, after the owner's
merge: fetch and confirm the release tip `a22a215` is an ancestor of
`main`; `git tag -a v0.3.0-rc3 a22a215 -m 'DevCapsule 0.3.0 candidate 3'`;
from a detached checkout of the tag, `scripts/release-protocol.py
v0.3.0-rc3 --output /opt/devcapsule-gate/rc3-release-protocol.json`,
expecting `mainline`; `git push --atomic origin release-0.3.0 v0.3.0-rc3`;
the backend run; download the three assets into
`~/.cache/devcapsule-releases/v0.3.0-rc3`, verify the checksum and the
version; record rc3 in the overview, the table and the changelog's
candidate-3 date. Then the owner's test of the saved Docker arguments and
of the approvals prompt on the download, provider acceptance of the new
agent pins, and the network node's check on a fresh project.

**2026-10-23: the repository's `.idea` rule reversed and executed,
[PR #256](https://github.com/ccozianu/devcapsule/pull/256) into `main`.**
The owner sorted the directory with this session: the hand-written,
portable part is three small files; the churn is the module files PyCharm
generates from every `pyproject.toml` it finds, the website test fixtures
and the sample projects included. The owner's rule, replacing the
unexecuted ruling of 2026-10-01: track what PyCharm itself does not ignore,
JetBrains' own `.idea/.gitignore` being the contract; `misc.xml` stays out;
DevCapsule writes nothing into `.idea` and relies on the IDE cooperating
with Git, taking no responsibility for IDE settings across ecosystems.
Research before the go, from PyCharm 2026.2's *Share project settings*
and this capsule's IDE state: a run configuration stored as a project file
is portable in the module-SDK form, empty `SDK_HOME`, `$PROJECT_DIR$`
paths, the interpreter by the module's name; the one per-machine step is
registering the venv, which PyCharm names by its path and the module file
carries as a `$MODULE_DIR$` macro, the same on the host and in this
capsule; `SDK_HOME` is machine-bound and the uv-managed name is the
documented exception. On `ws-maintenance/idea-tracking` off `main`, in a
worktree: the ignore rule, the generated modules as the IDE wrote them, two
shared run configurations (the unit tests, the `devcapsule` CLI), the rule
in `DEVELOPING.md` under *IDE project files*, the backlog's reversal. The
run configurations are hand-written from the form the IDE produced here;
the owner's next IDE open verifies them. Next: the owner reviews and
merges PR #256; the generated module for the AI Learning sample arrives
with the next IDE open on `main`.

**2026-10-23: the two C10 records are closed on rc2.** The owner verified
the downloaded `v0.3.0-rc2` on the host: Ctrl+C ends the launcher with a
result, and the terminal summary, the links, the ready line and the result
with the log paths without the IDE's output, worked as expected. Both
records, [the terminal](../../bugs/devcapsule/2026-10-22-healthy-launch-looks-unhealthy-in-the-terminal.md)
and [Ctrl+C](../../bugs/devcapsule/2026-10-22-ctrl-c-ends-the-launcher-with-a-traceback.md),
are closed and the bug table's rows with them. Since the pause, PR #250,
software approvals at launch, and PR #253, general saved Docker arguments
with its review PR #255, are merged into the release branch by the owner;
neither is in a candidate yet, and `main` has taken PR #252, the AI
Learning sample, so the next pre-candidate merge reconciles both sides.
Still open on rc2: the network node's check on a fresh project. Next: the
go for the schema-version slice; the rc3 slices.

**2026-10-22, night: PR #250's review loop is settled; the slice awaits the
owner.** PR250.1, [PR #251](https://github.com/ccozianu/devcapsule/pull/251)
by the Codex and gpt-6-astra pair, is merged after one round: inspecting
the approvals could recover an interrupted activation, a write, so the
launch defers to its loader and the command refuses with the resolve
command; EOF on the keypress is a refusal; saved approvals are named when
the resolution fails after them; the history lookup is best effort on
every error; the page and the help say what a by-name approval leaves
alone; the index lists the page; regression cases for the strict
qualification, the in-capsule refusal through a real runtime context and
the replacement order. The round: the activation journal's suffix spelled
once in `storage.py` with a predicate both sites call. Full gate on the
merged branch, 1719 unit tests, the documentation contract with 47 pages.
Both briefs are under `evidence/2026-10-22-software-approvals/`. Open
thread from the review, for the consent slice of D-0011: a stored consent
holds only its value and digest, so it cannot prove yesterday's terms,
only that the lock matches today's contract. Next: the owner merges
PR #250; the schema-version slice on the owner's go; then rc3 with the
regenerated lock.

**2026-10-22, evening: software approvals at launch, PR #250, the first
slice of rc3.** The owner's finding on the host after merging the
regenerated lock: `config resolve` asked for the Antigravity and Claude Code
consents again, one per component, nothing new to decide. The diagnosis:
the acquisition consent's digest covers the component's whole lock entry,
version included, so a pin bump re-asks; D-0011 of 2026-10-01 rules that
out, once per vendor product per user, and its slice is out of 0.3.0 with
the consent work. The owner's direction instead: when the only pending
decisions are new versions of vendor software approved before, from the
same vendors under the same terms, `project run` offers the whole list
with one y/n; on no, it names `project config approve` and a page,
*software approvals*. Three design points settled with the owner: this
replaces the digest change, the strict definition of "only component
upgrades", the command and the page. On
`ws-maintenance/0.3.0-software-approvals` off the release branch:
`devcapsule/configuration/approvals.py`, the qualification and the list;
`devcapsule/commands/_software_approvals.py`, the launch-time offer, the
last launched version from the newest known-good record, approve and
resolve, the quoted command, the page's address, the keypress helper
moved beside it; the `config approve` command, mutating, refused inside a
capsule for its own project; the hook before the launch's loading, never
in `--print-command`; the page under `docs/configuration/`. Fifteen tests
through the real command line; the documentation contract passed with the
page; the full gate, 1686 unit tests.
[PR #250](https://github.com/ccozianu/devcapsule/pull/250) into
`release-0.3.0`; the review partner is the Codex and gpt-6-astra pair, by
the owner's word, running detached. Also this evening: the owner's
requirement that configuration files declare their format and the minimum
DevCapsule that reads them went to `project-management` by mail at
`ced0ed1aab9a`; the manifest rewrite by `config capabilities` is filed as a
bug; the owner's ruling that a writer emitting the `required`/`optional`
vocabulary bumps the manifest's schema version to 2 is the next slice,
beside this one, for rc3.

**2026-10-22, afternoon: rc2 tagged and verified; the shared lock
regenerated and proven.** PR #249 merged at `e998dc0`; `v0.3.0-rc2` on
`e5b5a8b`, the candidate gate `mainline` from a detached checkout, pushed
atomically; backend run 39803285881 passed; the prerelease is public with
its three assets; the download under `~/.cache/devcapsule-releases/v0.3.0-rc2`
verifies, SHA-256 `abb9a8e1…`, version `0.3.0rc2` at `e5b5a8b`. Then the
lock, on the owner's word, the way the owner suggested: `project config
capabilities --required …` ran on a fresh clone of the release branch
inside this capsule, which the capsule rule allows for any project but its
own; it wrote the lock on matrix embedded-27, Codex 0.163.0, Claude Code
2.1.302, Antigravity CLI 1.4.2, the capabilities digest unchanged;
`config check` on the clone, the running rc1 launcher's `config check` on
this checkout and the full gate, 1672 unit tests, all passed; committed at
`0c1a555`. The recursive attached launch from a fresh clone of that commit
built the formation on the new pins and ran a successor through its eleven
inspection checks, 170 s, nothing left behind. The rc1 launcher's `versions
show` lists the running capsule on the old pins and the shared lock on the
new. Findings: the command also rewrote the manifest in canonical TOML,
dropping its comments and turning `need` into `required` and `optional`;
only the lock was taken, since the vocabulary would shut the released
0.2.15 client out of the shared checkout and the comments carry the
devcapsule0 rationale; the rewrite of an unchanged manifest is a defect
against the conservative-writers ruling, for the owner's word. The gate
scratch under `/opt/devcapsule-gate` vanished again mid-session and `/opt`
is root-owned; recreated with sudo; the filed gap stands.

**2026-10-22, evening: rc2 is go; the second synchronization.** The owner
answered yes to candidate 2 and to merging `main` into the release branch
again: PR #244 merged at `a809970`, PR #247 on `main`; `main` at `e03b060`
is merged into `release-0.3.0` at `245f067`, the status file keeping both
checkouts' entries, the version files the release side, the exception now
worded for the cycle. The changelog has its candidate-2 section and the
overview its rc2 entry. Next: the pre-candidate merge from
`4PR-3-release-0.3.0`, the tag on the tip after it, the backend, the
download, the records. The design-review record of the session logs'
Python data path is filed for V1 at the owner's direction.

**2026-10-22, later: PR #244's review loop is settled; the slice awaits the
owner.** PR244.1, [PR #246](https://github.com/ccozianu/devcapsule/pull/246)
by the Antigravity and Gemini 4 Argon (High) pair, the first review by that
engine in this workstream, is merged after one round: it hardened the
attached run, the bounded daemon stop, the kill race, the notice inside
the guarded block, an unreadable log directory, and proved the mid-chunk
tee fallback; the round took three of its own proposals as defects, the
readiness watcher stopped on the first Ctrl+C, a session the launcher gave
up on left open in its manifest so the pruner's abandonment rule governs
it, and the manifest docstring. Full gate on the merged branch, 1610 unit
tests; the interrupted-launch end-to-end test passed again against that
build. Both briefs and the transcripts are under `evidence/2026-10-22-c10/`.
Open threads from the review: the supervisor blocks SIGINT during a
child's readiness wait, so an interrupt before the desktop is ready waits
for the readiness check; a second Ctrl+C within 250 ms of the first is
absorbed by Python's own wait. Neither changes this slice. Next: the owner
merges PR #244, then rc2 on the owner's word, carrying the network node
and C10; the C17 local half and forced configuration follow.

**2026-10-22, morning: C10 is PR #244; its review partner is the
Antigravity and Gemini 4 Argon (High) pair, by the owner's word.** The two
records are filed, [the terminal](../../bugs/devcapsule/2026-10-22-healthy-launch-looks-unhealthy-in-the-terminal.md)
and [Ctrl+C](../../bugs/devcapsule/2026-10-22-ctrl-c-ends-the-launcher-with-a-traceback.md),
with their rows in the release bug table. On
`ws-maintenance/0.3.0-first-session-summary` off the release branch: the
tee writes a child's output to its file only, the console the fallback
when the file fails; the launcher runs `docker run` under `Popen` and
waits through Ctrl+C, asks the daemon after sixty seconds, stops waiting
on a second Ctrl+C naming the container, records 130 and returns it; every
session ends with one result line and the path of every log file of the
session, the owner's addition; the infrastructure exit code moved into the
runtime contract; four user pages say the result in place of the
traceback. No knob keeps the old streaming, as ruled. The full gate
passed. The end-to-end proof, `tests/e2e/test_interrupted_launch.py`,
launched a fresh VSCodium project in its own process group, sent SIGINT to
the group and read the result: the lines, exit 130, the files, the
container gone, the IDE's output in its file; the transcript is under
`evidence/2026-10-22-c10/`. [PR #244](https://github.com/ccozianu/devcapsule/pull/244)
into `release-0.3.0`. The review partner runs detached in the review
worktree with the brief on standard input; Antigravity's print mode takes
the model flag before the prompt, `antigravity --model <model>
--dangerously-skip-permissions -p '<instruction>' < <brief>`, proven on
2026-10-22 and to be recorded in the developer document. The scratch
directory under `/opt/devcapsule-gate` was recreated after the restart;
the gap is with `project-management`.

**2026-10-22, night: the network-node slice is PR #240, reviewed by
PR240.1; the first loop under topic 9.11.** On
`ws-maintenance/0.3.0-network-node` off the release branch: `network`
joins the host capabilities every project has, with `bridge` as the deny
value already recorded; a unit test on a manifest without the
recommendation proves the run-once command, the bridge default, the
persistent form, the refusal and the listing; the node-registry test's
pinned set gains the node, found by the full gate's first run; two
documentation rows and the README say the node is on every project. The
full gate passed on the branch. [PR #240](https://github.com/ccozianu/devcapsule/pull/240)
into `release-0.3.0`. The review partner, the Codex and gpt-6-astra pair,
answered with [PR #242](https://github.com/ccozianu/devcapsule/pull/242),
PR240.1: the listing attributed an unanswered workstation default to the
manifest, a real defect that predates the slice; a sharper description;
lifecycle tests for the stale transitions when a recommendation appears
and disappears, the unset path, the bulk exclusion and the init
postconditions; the run-once test now proves nothing is written. One
round: the fix was keyed on the node's name where the declaration already
carries `project_recommended`; the general condition went in, correcting
one assertion for `development-sudo`. Accepted at `494e7b0` and merged
into the slice branch; the gate on the merged branch is under
*Validation*. The briefs are committed under
`evidence/2026-10-22-network-node/`, the first under the new rule. The
scratch-mount gap went to `project-management` by mail at `cf12c9eb0393`.
Learned: this Codex version resumes a session with the prompt on standard
input and the sandbox as a config override; the developer document's
recipe says otherwise and is corrected by a small pull request to `main`.
The bug record says fixed; the IDE smoke on a fresh project closes it on
rc2. Next: C10, its two records filed first; then rc2.

**2026-10-22 (`ws-maintenance/e2e_videos-2`): updated landing-page hero eyebrow
and demo video caption in `README.md`, and fixed leftover IntelliJ WebVTT
captions ([ccozianu/devcapsule-website#10](https://github.com/ccozianu/devcapsule-website/pull/10),
[PR #245](https://github.com/ccozianu/devcapsule/pull/245)).**
- Handed the two `README.md` landing-page wording choices to the owner via the
  capsule web console (`2026-10-22-hero-eyebrow-and-caption`) and recorded the
  owner's selections (`answered-at: 2026-10-22T09:35:04+00:00`):
  - `hero-eyebrow`: `ide-list-only` (`PyCharm · IntelliJ IDEA · Eclipse · Rider · VSCodium`),
    replacing `Linux x86-64 · Windows via WSL2 · Apache-2.0 · Pre-V1`.
  - `video-caption`: `polished-close` (`"See a sample of a full graphical IDE running inside DevCapsule's isolated Docker container. More scenario illustrations coming soon."`).
- After PR #236 merged (`423819f`), the owner spotted that the `<track
  kind="captions" src="/assets/session-demo.vtt">` on the landing-page video
  still showed the 4 cues from the earlier IntelliJ IDEA persistence session
  (`"Contained Linux desktop opens after container stop and relaunch; IntelliJ IDEA 2026.2.3 starts in the workspace."`).
- Updated `website/src/assets/session-demo.vtt` ([ccozianu/devcapsule-website#10](https://github.com/ccozianu/devcapsule-website/pull/10),
  merged to `website` `main` at `2bcfe6e` and integrated via [PR #245](https://github.com/ccozianu/devcapsule/pull/245)
  at `e91b965`) and saved a matching copy at
  `engineering-docs/blog/assets/2026-10-21-eclipse-debug/eclipse-hello-time-debug.vtt`
  with 5 timed cues (`00:00.000` to `00:27.420`) mapped from the 329 recorded
  frames of `eclipse-hello-time-debug.webm`.
- Verified with `npm test` (`23 passed`), `npm run check:content` (`187 pages`),
  `npm run build`, and `npm run check` (`191 HTML pages, 13876 local links/assets/anchors`).

**2026-10-22 (`ws-maintenance/e2e_videos-2` / `ws-maintenance/4PR-e2e_videos-2`):
review-partner loop on [PR #236](https://github.com/ccozianu/devcapsule/pull/236)
completed with Claude Fable 5.1; [PR #241](https://github.com/ccozianu/devcapsule/pull/241)
(PR236.1) accepted and merged without a round; PR #236 merged at `423819f`.**
- Synchronized `ws-maintenance/e2e_videos-2` with `origin/release-0.3.0` (`106f8b3`)
  to bring in the review-partner loop rules (`WORKFLOW.md` topic 9.11,
  `WORKFLOW-LOCAL.md` *Review Partners In This Checkout*, and
  `engineering-docs/development/review-partner-loop.md`), preserving `main`'s
  `0.3.1.dev0` version on the four version-bearing files.
- Committed the review brief at
  [evidence/2026-10-22-pr236-review-brief.md](evidence/2026-10-22-pr236-review-brief.md)
  (`e2f41cd`) and ran the review partner (`claude -p --model claude-fable-5-1 --dangerously-skip-permissions`)
  in an isolated worktree (`/home/devcapsule/worktrees/maintenance-review` on
  `ws-maintenance/4PR-e2e_videos-2-review`).
- Operational finding recorded in `engineering-docs/development/review-partner-loop.md`:
  in `claude -p` (single-turn print mode), a Bash tool call started with
  `run_in_background: true` is killed when the turn exits; running `nox -s build`
  synchronously in the foreground (and resuming with `claude -c -p` when needed)
  completed the full gate in 2 minutes.
- Claude Fable 5.1 opened [PR #241](https://github.com/ccozianu/devcapsule/pull/241)
  (`a33338a`, `a9eb87b`) with ten concrete improvements and 50 new unit tests
  (96 total across the 4 touched test modules, verified with a 17-point mutation
  check):
  1. `ActionStep.parse` validates `seconds` with `_require_int` (rejecting booleans),
     refuses steps setting both `ms` and `seconds`, and requires non-empty `text`
     for `press` and `type`.
  2. `ScenarioSpec.from_dict` and `seed_scenario_workspace` reject empty,
     whitespace-padded, directory-only, absolute, and `..` paths in `seed_files`,
     and verify `target.resolve()` stays inside `workspace.resolve()` before writing.
  3. `BurstFrameRecorder.encode_webm` writes `ffmpeg` stderr to
     `scenario-video.webm.ffmpeg.log` instead of an unread pipe, reaps `proc`,
     joins `reader`, and closes pipes on every exit path; `_resolve_ffmpeg_cmd`
     catches `(OSError, subprocess.SubprocessError)` and returns `None`.
  4. `start_controller_server` and `ControllerQueue` extract the loopback HTTP
     controller so it is unit-testable without a container, returning `400` on
     malformed JSON/UTF-8 or non-dict payloads without queueing and `504` on
     command timeout; `write_json_atomically` writes `controller.json` via temp
     file + `os.replace` after unlinking stale copies; `ctl` exits `2` on
     non-object JSON and `1` when `ok` is false.
  5. `noxfile.py` (`ide_smoke`) requires a single `--surface` and refuses
     `--agent` when `--scenario` is passed.
- Accepted PR #241 without a round, merged it into `ws-maintenance/4PR-e2e_videos-2`
  and `ws-maintenance/e2e_videos-2` (`e17065e`), removed the review worktree,
  and reran `nox -s build` (`1649 passed`, `mypy` clean over 216 files,
  `17 passed` packaging, `187 pages` docs-contract, `293 passed` webconsole).

**2026-10-22, later: PR #237 and PR #239 merged; `main` merged into the
release branch.** PR #238, stacked on #237's branch, merged into that
branch instead of `main` because the branch survived #237's merge while
#238 was open against it; PR #239 carried its content and the rule-8
rewrite to `main`. Then, by the owner's direction, `main` at `c779dc2` is
merged into `release-0.3.0`, a one-time synchronization recorded under
*Exceptions* in `WORKFLOW-LOCAL.md`: nothing was developed on `main`
outside the candidate process, and the cycle's workflow rules must bind
this checkout. The version-bearing files keep the release side. The
website submodule's working tree was brought to the committed pointer so
the documentation contract could run; it passed, as did the version and
workflow suites.

**2026-10-22: two workflow pull requests to `main`, at the owner's
direction, before the network-node slice.**
[PR #237](https://github.com/ccozianu/devcapsule/pull/237), from
`ws-maintenance/gh-cli-rule` off `main`: the local file's *GitHub
Integration* section replaced by the conditional rule of 2026-10-21, the
GitHub CLI used when the human provides it under `/opt/xtras`, detected by
its file, activated per shell call, its login checked once per session,
the compare link handed over when it is absent; and Release Policy rule 8,
the throwaway copy, rewritten in the controlled style with the companion
paragraph it lacked. [PR #238](https://github.com/ccozianu/devcapsule/pull/238),
stacked on it: the review-partner loop, the mechanism of the webconsole
and diagnostics slices extracted from the transcripts of 2026-10-09 to
2026-10-12 as topic 9.11 of `WORKFLOW.md` with its Changes bullet and
companion, the local section *Review Partners In This Checkout*, and the
developer document with the brief template, the assessment forms, the
recipes per engine and the record of the loops run. The definition change
is noticed to `workflow-improvements` by mail at `574b6bc68268`. Both go
to `main` directly because a workflow rule binds every workstream now;
the release branch's copies lag as they already do for the main-reopens
rule. A finding on the way: the gate's scratch under `/opt/devcapsule-gate`
is on the container's overlay and died with the restart; the owner sees a
product gap, a host-backed scratch mount in the capsule contract, to be
filed with `project-management` on the owner's word. The network-node
branch created for the rule was deleted unused; the slice starts clean.

**2026-10-21 (`ws-maintenance/e2e_videos-2`): reusable scenario-driven E2E IDE
controller and pause-free WebM recorder packaged; Proof of Concept #1 Eclipse
Java debugger video (`eclipse-hello-time-debug.webm`) recorded, saved, and
wired into `README.md` (`website:demo`).**
- Merged PR #234 (`ccozianu/devcapsule`), PR #9 (`ccozianu/devcapsule-website`),
  and PR #235 (submodule bump to `f4d35d2`), then opened continuation branch
  `ws-maintenance/e2e_videos-2`.
- Packaged `devcapsule-src/tests/e2e/scenario_recorder.py` (`ActionStep`,
  `ScenarioSpec`, `BurstFrameRecorder`, `run_scenario_replay`,
  `serve_interactive_controller`, `send_controller_command`) and wired
  `--scenario` (`DEVCAPSULE_SMOKE_SCENARIO`) into `devcapsule-src/noxfile.py`
  (`ide-smoke`) and `devcapsule-src/tests/e2e/test_ide_comes_alive.py`, with
  unit tests in `devcapsule-src/tests/test_scenario_recorder.py`.
- Packaged the Proof of Concept #1 scenario definition at
  `devcapsule-src/tests/e2e/scenarios/eclipse-hello-time-debug.json` and saved
  the recorded 27.4 s (`1600×1000`, `1.35 MB`, 12 fps pause-free) WebM video
  and key screenshots under
  `engineering-docs/blog/assets/2026-10-21-eclipse-debug/`.
- Updated `engineering-docs/development/e2e-tests.md`, added
  `engineering-docs/development/running-e2e-scenario-recordings.md` and
  `engineering-docs/implementation-notes/devcapsule/2026-10-21-e2e-scenario-video-recorder.md`
  (indexed in `index.md`), and updated `README.md` (`website:demo`) to display
  `eclipse-hello-time-debug.webm` + `eclipse-hello-time-debug-poster.png` with
  a concise visitor-facing caption and no QA/audit boilerplate.

**2026-10-21: resumed under rc1; the owner's rulings.** This capsule runs
under the downloaded rc1 (`devcapsule0 version`: `v0.3.0-rc1`, source
`7016cdd`), on the local recipe-11 base; the console answers. The shared
lock is unchanged since 2026-10-04, so the agents in this capsule are the
old pins, Codex 0.157.1, Claude Code 2.1.283, Antigravity 1.2.12; the rc1
pins have run nowhere yet, and the freshness table's provider acceptance
stays open until the owner's lock command. `main` moved past the release
branch with PR #234 and PR #235 from the second checkout, the landing-page
work and the hero-video work order on `ws-maintenance/e2e_videos`; a test
merge of the release branch into `main` is clean. That session published
this file with the rc0 state line; this publish restores the live copy.
The owner's rulings of 2026-10-21: the console-link fix is verified on
rc1 against both bases and
[the record](../../bugs/devcapsule/2026-10-18-console-link-printed-on-a-base-without-the-console.md)
is closed, the console working as 0.3.0 requires it; the base is published
later, in the promotion of the accepted candidate; the candidates are
grouped, rc2 the network node and C10, rc3 forced configuration and the
diagnostics snapshot, rc4 image cleanup and C20; C17 stays a gate in both
halves, the generic rule in `WORKFLOW.md` with `workflow-improvements` and
this project's own operating instructions in `WORKFLOW-LOCAL.md`, since a
concrete, complex case is how the abstract rule gets debugged. The local
half, build, the three test tiers separately, selective tests, the main
program and the debugger with its attachment, is a maintenance slice of
this cycle; the generic half waits in `workflow-improvements`' mailbox
since 2026-10-11, which the owner knows.

**2026-10-19 (`ws-maintenance/e2e_videos`): landing-page work order
(`2026-10-18-landing-page-why-devcapsule.md`) baseline verified; bounded
stretch-goal inspection completed.**
- **Baseline (Deliverables 1–4):** Recorded the work order at
  `engineering-docs/work-orders/2026-10-18-landing-page-why-devcapsule.md` and
  indexed it in `index.md`. Extended Contract v1 (`website/CONTRACT.md` and
  `engineering-docs/specifications/product/content-website-contract.md`) with
  `website:demo`, `website:continuity`, multi-paragraph `website:hero`, and
  self-hosted `.webm`/`.mp4` assets. Replaced the invented right-hand hero
  schematic with a framed `1152×720` (`16:10`) 26-second (`2.6×`) WebM excerpt
  (`after-restart-hero-excerpt.webm`) and poster (`after-restart-hero-poster.png`)
  from the verified 2026-10-04 IntelliJ persistence session, with WebVTT captions,
  step summary, modal `<dialog>` expansion, and direct links to both full
  recordings (`after-restart.webm`, `first-session.webm`) and the validation
  note (`2026-10-04-intellij-playwright-validation.md`). Reorganized
  `website:benefits` into three outcome-led cards, added the four-fact
  `website:continuity` handoff excerpt, and aligned `/why/`. Verified with
  `npm test` (`23 passed`), `npm run check:content`, `npm run build`,
  `npm run check`, `nox -s docs-contract`, 50 documentation unit tests,
  `scripts/browser-check.mjs` (59 viewport/palette/WCAG A/AA audits), and
  Playwright layout/playback checks at `1366×768` and `390×844`.
- **Stretch-goal inspection (15-minute budget):** Inspected the cached
  `devcapsule-local-eclipse:59ccaf413ce00f743fbc` image. It includes Eclipse
  2026-09 R (`/opt/eclipse`), OpenJDK `25.0.4+7` (`/opt/java/jdk-25.0.4+7`),
  Apache Maven `3.9.16`, JUnit 5/6, EclEmma `3.1.12` (`org.eclipse.eclemma.ui`
  + JaCoCo `0.8.15` for source coverage highlighting), and CLI `jfr`. Two
  prerequisites for the 6-step 1BRC stretch scenario are absent without
  component/harness changes: (1) no coding agent (`claude`, `codex`, `agy`) is
  installed in the cached Eclipse image and the E2E harness does not copy parent
  agent credentials into child IDE capsules, and (2) no graphical profiler UI
  (`JDK Mission Control` / `org.openjdk.jmc.*` / `VisualVM`) is bundled in
  `eclipse-ide` (`--network none` prevents runtime Marketplace installs). Per
  the work order's stop condition, stopped the stretch pass, retained the
  verified baseline recording, and recorded the follow-up stretch-goal work
  order at
  `engineering-docs/work-orders/2026-10-19-eclipse-java-1brc-hero-video.md`
  (indexed in `index.md`) with a preamble of reusable work and unblocking
  options.

**2026-10-19: the console-link fix is PR #232, along the owner's lines.**
The launcher reads the base's promise from its labels before the launch,
`web_console_availability` in the images contract: the
`devcapsule.base.webconsole` label and recipe 11 or later, the recipe
that gives the console its process monitor. `project run` reads it beside
the display transport and hands it to the launcher, which on a base
without the console plans nothing, no port, no token, no console section,
no published port, no origin, no readiness watcher, and prints one
statement in place of the link: the base, the recipe the console needs,
the one `images build` command with the launcher's own source revision,
and the guide. The guide is new, `docs/configuration/local-base.md`, the
page the C16 gate was missing: build a base, list it, select it with
`config authorize base-image`, what the selection is and is not, the way
back. [PR #232](https://github.com/ccozianu/devcapsule/pull/232) into the
release branch; the full gate passed end to end and the hosted run passed;
the bug record says fixed, verification on a downloaded candidate against
the recipe-9 and a recipe-11 base closes it. The implementor-and-reviewer
loop's review round is the owner's to run.

**2026-10-19: the console works on a recipe-11 base built from rc0.** The
owner built the base on the host with the candidate's own `images build`,
provenance `53ebc17`, selected it for the second checkout with `config
authorize base-image`, the developer-owned selection the product
provides, resolved and launched: the console answered on the printed
link. Two things follow for the cycle. The published recipe-11 base, a
gate before the final tag, is what makes this the default for everyone;
and the user documentation has no page that walks through building and
selecting a base, which belongs to the C16 documentation gate.

**2026-10-18, the owner's first finding on rc0: a console link on a base
without the console.** The launcher prints the web console link for every
run, and the runtime then says the base has no console, which is true of
the published `ubuntu-24.04@9`. Filed as a bug by the owner's word, target
0.3.0, a release fix in this cycle:
[the record](../../bugs/devcapsule/2026-10-18-console-link-printed-on-a-base-without-the-console.md).
Then, the owner reports, the launcher waits 180 s for that console and
advises opening the link; the readiness watcher shared with the display
cannot hear the runtime's notice. The launcher can read the base's
recipe label before it prints; the fix is one statement that is true,
link or substitute line, and no port, token or wait for a console that
cannot answer. It sits beside C10, the
first-session summary, and goes in the same slice or just before it. The
changelog's *Known in candidate 0* and the bug table carry it.

**2026-10-18, rc0 tagged.** PR #231 merged; the owner said go. The tag
`v0.3.0-rc0` is on `53ebc17`, the release branch's tip at the merge, whose
source is byte-identical to the fully gated PR #230 tree; the two record
commits after it carry no source. The candidate gate script, run from a
detached checkout of the tag before the push, reported `mainline` and no
unintegrated commits. Pushed atomically with the branch; backend run
39175482525 passed, the prerelease is public with its three assets, and
the download under `~/.cache/devcapsule-releases/v0.3.0-rc0` verifies:
checksum file and manifest agree on the executable, which reports
`0.3.0rc0` at `53ebc17`. Deliverable 1 of the work order is done to its
letter. Next the owner's test on the other checkout; the local Docker
proofs against this download follow that. The owner keeps this capsule, the old workhorse,
running meanwhile.

**2026-10-18, night, second: the pre-candidate merge goes through a
throwaway copy, PR #231.** PR #229 and PR #230 are merged. The owner
keeps delete-on-merge on and rules the workaround for the one ref that
must survive its merges: each merge of the release branch into `main` is
a pull request from `4PR-NNN-release-X.Y.Z`, the owner's spelling of the
same night so that no copy starts with the `release-` prefix, a copy
created at the release branch's tip for that pull request alone, deleted
on merge;
*Release Policy* 8 in `WORKFLOW-LOCAL.md` and the runbook's step 2 say
so, with the copy named a throwaway integration ref, never a release ref,
since the definition wants release refs told by name alone.
[PR #231](https://github.com/ccozianu/devcapsule/pull/231) from
`release-0.3.0-4PR-1` is the first: the pre-candidate merge, carrying
PR #230, the policy rule and this file's record; `main` keeps 0.3.1.dev0.
After it merges, every commit of the release branch is reachable from
`main`, the main disposition for rc0 is ancestry, and the tag waits for
the owner's word.

**2026-10-18, last: the red test was wrong, not the lock; PR #230.** The
owner read `test_resolution_reconstitutes_the_dogfood_environment` and
ruled it unacceptable: it asserted that the repository's committed lock
equals the matrix's newest selection, repository housekeeping rather than
a behaviour of the code, unsatisfiable from inside a capsule since only a
host launcher command writes the lock, and silent about whether an older
project still launches. The analysis went through three candidate
triples; the owner kept one. [PR #230](https://github.com/ccozianu/devcapsule/pull/230)
into the release branch deletes the test and adds
`test_repository_lock_is_launchable_by_this_launcher`: precondition the
committed lock as written by an earlier matrix; action
`parse_locked_environment`, the reader `project run` uses; postcondition
a launchable environment, the surface, the base, one validated artifact
set per materialized component. Its TODO names the wider contract as a
new work item, [the bug record](../../bugs/devcapsule/2026-10-18-no-test-proves-old-projects-launch-with-new-releases.md):
every project initialized by an earlier release keeps launching with a
new one, to be enforced over configurations captured from each released
client; no target, next planning. The hosted unit run on the pull request
passed; the full local gate passed end to end, so the lock command on the
host is no longer a gate for rc0, only the dogfooding it always was. After
the merge, the pre-candidate merge of the release branch into `main`
carries the fix there; PR #229 stays separate.

**2026-10-18, late: `main` reopens at the cut, PR #229.** After PR #228
carried 0.3.0 onto `main`, the owner weighed cherry-pick stacking and
chose, on the agent's analysis, a protocol change instead: a development
version orders before the release it names under PEP 440, so `main` on
the old development version sits behind the release branch for the whole
cycle. From now on `main` reopens with the next development version at
the cut, by pull request, and the merges of the release branch into `main`
before each candidate tag carry no version conflict after the first.
[PR #229](https://github.com/ccozianu/devcapsule/pull/229) is the rule
and its first application: `main` to 0.3.1.dev0, the manifest's
release-branch line removed from `main`, *Version Scheme* rule 4 and an
*Exceptions* entry in `WORKFLOW-LOCAL.md` against topic 11.2.7, the
runbook's steps 1 and 7 following; the definition change is mailed to
`workflow-improvements`. Its gate fails only the lock test, as `main` does
since PR #228; the documentation contract passes with `devel` at
0.3.1.dev0. The release branch keeps its own `source-version` line, since
its source declares 0.3.0. Cherry-pick stacking was set aside: it would
need every non-merge release commit cherry-picked or excepted at each
candidate, and the version commit never can be.

**2026-10-18, night: everything merged, the release branch merged into
`main`, the branch restored, the lock still the owner's.** The owner
merged PR #224 into the release branch at `6b97657` and then the release
branch into `main` by [PR #228](https://github.com/ccozianu/devcapsule/pull/228)
at `7c20292`. `main` therefore carries the release version 0.3.0, the
matrix at embedded-27 and the manifest's release-branch line; the
decision's "`main` stays at 0.2.16.dev0" gave way to the owner's merge,
as in 0.2.14, and the prepared-merge-branch thread below is closed by it.
`main` reopens with the next development version after the final tag, as
the version scheme says. GitHub deleted `release-0.3.0` on that merge: the
repository has `delete_branch_on_merge` on, which deletes every branch a
merged pull request came from, release branches included. The ref is
restored at `6b97657`, the exact tip it had, nothing lost; the setting is
the owner's to turn off, or every pre-candidate merge will delete the
release branch again. The shared lock is still at embedded-23 on both
branches, so the dogfood-reconstitution test fails on `main` and on the
release branch until the owner's host command runs; the candidate
workflow runs the unit suite, so rc0 cannot be tagged before it.

**2026-10-18, evening: the unit gate with coverage runs on pull requests
against `main` and `release-*`; PRs #225 to #227 merged.** The owner's request of the day, as part of this
release: `tests.yml` now triggers on pull requests against `main` and
against `release-*` branches, the owner's addition of the same evening,
as well as on pushes to `main`: the same job, the summary and the report
before the merge, rapid pushes to one pull request cancelling the older
run; the badge still comes from `main` alone. [PR #225](https://github.com/ccozianu/devcapsule/pull/225)
into `release-0.3.0`, with the unit-tests document updated. Left to the
owner: making the `Python 3.12` check required in the repository rules,
and a coverage threshold if one is wanted. The owner merged PR #225 with
the `main` trigger while the `release-*` addition was still in flight;
that commit follows as PR #226 from the same branch, and since GitHub
reads a pull request's workflow from its merge commit, PR #226 is the
first real run of the `release-*` trigger.

**2026-10-18, later: the agent freshness slice is PR #224, gated on one
owner step.** The upgrade attempt the runbook asks of every release is on
`ws-maintenance/0.3.0-agent-freshness`, forked from the release branch's
tip, as [PR #224](https://github.com/ccozianu/devcapsule/pull/224) into
`release-0.3.0`: the matrix at `embedded-27` with Codex 0.163.0, Claude
Code 2.1.302 and Antigravity CLI 1.4.2, every artifact checked against its
vendor's own integrity value, the golden locks regenerated, provisional
verified edges, and a two-pass startup smoke in a disposable container on
the local recipe-11 base, where the three CLIs reported their versions as
a fresh uid-1000 user, Codex listed its 175 feature flags over the seeded
`config.toml`, Claude's debug log took `mode=bypassPermissions` from the
seeded settings without a flag, and the seed files stayed byte-identical.
The evidence is in the [overview](../../releases/v0.3.0/README.md). The
branch is not gated: the test that resolves this checkout's own need
against the matrix fails until `.devcapsule/devcapsule.linux-amd64.lock`
carries the new pins, and the local rule lets only a DevCapsule command
write it, outside the capsule, where `config capabilities` and `config
check` both refuse as launcher-only. The command for the owner, with the
PEX built from the slice in the shared checkout, is in the PR and the
overview. Judgment recorded: the slice went on its own branch for the
implementor-and-reviewer loop the owner directed for the cycle, which
reads against topic 11.3's "open no new working branch under the name";
the decision record already hands the standing rule to
`workflow-improvements`.

**2026-10-18: release 0.3.0 is cut; maintenance drives it.** The owner
decided the scope, the driver and the cut in the project-management session
of the same day: [the decision](../2026-08-09-project-management/2026-10-18-decision-release-0-3-0-scope-and-cut.md)
and [the work order](../../work-orders/2026-10-18-release-0-3-0.md). The
order was taken from the mail and acknowledged, together with the two items
of 2026-10-11 that were waiting in the intake: the bootstrap retargeting is
applied, the [record](../../bugs/devcapsule/2026-08-03-ecosystem-aware-project-bootstrap.md)
now says 0.9 with the dated ruling; the pre-candidate sequence is superseded
by the cut decision, which moves consent out of 0.3.0 and forced
configuration into the candidate cycle. The cut commit is
`3c91183ffd2130f6c7b40d2f9e3fd41588f977eb`, `main` at the merge of PR #223,
chosen because nothing of maintenance was unmerged, PR #207 and PR #209
having reached `main` on 2026-10-11 and through #216 on 2026-10-15, and
because that commit carries the decision and the order themselves.
`release-0.3.0` starts there; its first commit, `6965c5e`, sets the version
to 0.3.0 in the three authored copies, by `nox -s bump`. `main` stays at
0.2.16.dev0 until the final tag. The release overview, the bug table and
the checklist are under [releases/v0.3.0](../../releases/v0.3.0/README.md).
The agent freshness review of this date found every vendor ahead of the
pins: Codex 0.163.0 against 0.157.1, Claude Code 2.1.302 against 2.1.283,
Antigravity 1.4.2 against 1.2.12; the table is in the overview, and the
upgrade attempt is the next step, before rc0 as 0.2.15 did it, unless the
owner says rc0 ships the current pins. The gate on the branch is under
*Validation*.

Judgment where the contract is silent, recorded as topic 3 asks: the
website's content check, which the gate runs, reads the checkout as `main`
and requires the `devel` entry's source to declare a development version;
on the release branch the source declares 0.3.0, so the check failed. The
manifest on the release branch now carries `source-version: "0.3.0"` on
the `devel` entry, the form the check itself names, with a comment that the
line is release-branch metadata, not carried to `main`, where the source
declares a development version. The durable rule, a check that knows a
release branch, or a manifest form for it, is project-management's, as the
contract's owner; mailed on 2026-10-18.

**2026-10-12: the process record was mailed to the trading-research sample
project.** At the owner's request, an intake item describing the
implementor, reviewer and owner loop with pull requests, what it produced,
what we learned, and how it may inform that project's LLM debates, was
delivered to `project-management` of
`ccozianu/devcapsule-sample-trading-research` with `devcapsule workflow
mail send`, run in the submodule checkout. That repository had no
coordination branch; the tool created it, commit `9d26eed`. A sender from
another repository is outside the definition; the item says so and the
owner directed it. The submodule pointer is untouched.

**2026-10-11, after the owner's report: the stack's conflict resolved.**
PR1's branch was rebased on GitHub onto the newer `main`; its commits kept
their content and changed their hashes, so PR2, which carried the old
merge, showed a conflict in every file. One merge of the rewritten PR1
tip into PR2's branch resolved it: every conflict took PR2's version, the
tree changed only by the coverage badge, and both PRs read mergeable
again. Note for the next time: a rebase of a stacked branch's base rewrites
history the branches above it carry; the local rule, merge rather than
rebase for published branches, exists for this.

**2026-10-11, last: round three merged; the rounds on PR2 are used; the
owner's turn.** [PR #212](https://github.com/ccozianu/devcapsule/pull/212),
the Codex pair's review of the in-process rotation, was merged: compression
completes before any history is expired, a gap in the archives ages its
slot out, short raw writes are completed and accounted, a second failure
while closing cannot stop the tee from draining the pipe, and the docs
state the limits: synchronous compression on the writer, a non-atomic
sequence with a crash table, a write rather than a line as the unit. Two
proposals stay as threads below. The gate on the merged branch is recorded
under *Validation*. The owner also asked that this change go through the
same review scheme; it did.

**2026-10-11, later again: the owner clarified the rotation; every writer rotates its
own file.** The owner's mental model was the piped rotator, the writer
that rotates on write when the size is reached, and asked for "the solid
approach with no overshooting". PR2 changes accordingly: `SegmentedFile`
in `devcapsule.logs` rotates the live file the moment a write would carry
it past its segment, compresses it to `.1.gz`, shifts the older segments
and drops the one beyond the count; the tee and the Python handler both
write through it. The logrotate child, its stanza, the reopen-on-rename
logic and base recipe 12 are gone; the base stays at recipe 11 and the
behavior is the same on every base. Exact bound: the live file never
exceeds its segment, except a single write longer than the segment, which
goes into a fresh file alone. The budget knob, the segment derivation, the
manifest and the pruning are unchanged. The earlier logrotate acceptance
evidence stands as history; the rotation it proved is replaced, and the
unit suite now proves rotation with a real child writing 4000 lines
through the tee. A third Codex round reviews this change.

**2026-10-11, late: acceptance passed on a real capsule; PR #207 and PR
#209 await the owner.** From a clean clone of PR2's branch at `174480f`, a
public PEX built the recipe-12 base through `nox -s e2e -- --build-base`:
nine end-to-end tests passed, the built base carries recipe-version 12 and
answers `logrotate --version`. A fresh codium project then ran through the
real launcher on that base with a 16 MiB budget. The session directory
held every component's file, user-owned, plus `logrotate.conf` and
`session.json`; the supervisor's record shows logrotate as the first child
and the session's end; a log padded to 1.5 MiB was rotated to `.1` by the
next tick with no complaint in `devcapsule-logrotate.log`; the launcher
recorded the `docker run` and the end, and `session.json` carries
`ended-at` and the exit code. Evidence under
[evidence/2026-10-11-session-logs](evidence/2026-10-11-session-logs/).
Not shown by this run: compression, which needs a second rotation of the
same file, and a writer's reopen, since the padded panel printed nothing
afterwards; both are pinned by unit tests.

**2026-10-11, night: PR2.1 accepted; logrotate became a supervised child.**
The Codex pair's review of PR2, [PR #210](https://github.com/ccozianu/devcapsule/pull/210),
was merged: UTC arithmetic for abandonment, the budget falls back to the
default with a warning instead of refusing the launch, `nocreate` so the
writers own the replacement file, and both rotation keys required
together. Its three proposals were right and were taken as defects: the
rotation thread was created before the supervisor blocks its signals, so a
SIGTERM could end PID 1 without the orderly stop, and the supervisor's reap
loop could take logrotate's exit first. Commit `adfbff7` runs logrotate as
a supervised child, a `sh` loop that sleeps the interval and runs
logrotate, started first and stopped last, teed into
`devcapsule-logrotate.log`. The gate passed again. The second round,
[PR #211](https://github.com/ccozianu/devcapsule/pull/211), found no
runtime defect and was merged: it pins SIGTERM and SIGKILL of the loop
under the real supervisor, hostile paths through `shlex.join`, and the
`gosu` wrap, and corrects the wording on shutdown. Rounds used on PR2: two
of three. Acceptance on a real capsule follows; see *Validation*.

**2026-10-11, evening: PR1.1 accepted; slice 2 is
[PR #209](https://github.com/ccozianu/devcapsule/pull/209), stacked on PR1.**
The Codex pair's review of PR1, [PR #208](https://github.com/ccozianu/devcapsule/pull/208),
was merged into PR1's branch without a round. It found five real gaps:
the tee waited for a newline, the per-child drain could delay signal
forwarding, `DEVCAPSULE_LOG_LEVEL` never entered the container, a log
directory an external daemon cannot see produced an empty bind, and the
console's access log could persist tokens under INFO. Its two proposals are
open threads below.

Slice 2, by the owner's brief of the same day: logrotate owns the rotation
and one knob, `DEVCAPSULE_LOG_BUDGET`, bounds the checkout's logs directory
(256 MiB by default, 16 MiB floor). The entrypoint writes `logrotate.conf`
and runs logrotate as the capsule user every 30 seconds; the writers reopen
after a rotation; the segment per file is one thirty-second of the budget
within 1 to 10 MiB, four rotations, delayed compression; the launcher
records the session's end in `session.json` and prunes only ended sessions;
base recipe 12 ships logrotate and an older base keeps the 50 MiB cut. The
reviewed PR1 is merged into the slice. Gate green; see *Validation*.

Judgments for the owner's review in PR #209: the knob is an environment
variable, not a configuration node, because a node changes the manifest
vocabulary released launchers guard; the directory may exceed the budget by
the running sessions and a file its segment by thirty seconds of output,
both stated in the docs.

**2026-10-11, later: persistent session diagnostics, slice 1, is
[PR #207](https://github.com/ccozianu/devcapsule/pull/207).** The owner
merged PR #172 and said "go for it" on item 1 of the plate, with the brief:
every critical component writes a log recognizable by its file name, at the
WARNING equivalent of slf4j, with the launcher, the supervisor, the desktop
manager, the IDE and the web console as the components; where a component
has no level, redirect its stderr and stdout through a tee so the console
keeps them. Slice 1 is the Python logging framework and that wiring:

- `devcapsule.logs`: `devcapsule-<component>.log`, WARNING baseline,
  `DEVCAPSULE_LOG_LEVEL` override, lifecycle events at INFO always, a
  UTC-stamped rotating file (10 MiB, five segments), the tee with a 50 MiB
  cut, the newest 20 sessions kept per checkout.
- The runtime plan carries a `logs` section; the supervisor tees every
  child and records starts, readiness, exits and signals; Xvnc logs at
  status (`-Log *:stderr:10`); the console honours the override; the
  launcher creates `<state namespace>/logs/<session id>`, binds it at
  `/var/log/devcapsule`, writes `session.json` and its own log, and prints
  the directory; `project info` lists the row; the diagnostics page is
  written.
- Delivery follows the owner's review scheme from the web console work:
  stacked PRs, each reviewed by the Codex and gpt-6-astra pair as PRn.1
  from a `-review` branch, at most three rounds, the owner merges.

Judgments recorded for this slice, for the owner's review in the PR:

- Xvnc's baseline is its status level, not errors only, because connection
  accepted and closed are the events the original incident needs.
- The web console writes no file of its own; its stderr is teed like every
  other child, so one mechanism covers every component.
- The IDE's native log stays in its slot; the session directory holds the
  IDE's standard streams.
- The size numbers are the work order's proposal; compression and the
  aggregate budget are the next slice, with the snapshot command after.

**2026-10-11: resumed; `main` merged in; the diagnostics work order is
accepted.**

- The owner merged PR #174 into this branch on 2026-10-08. PR #172 stays
  open against `main`.
- `origin/main` was merged in at `86f78eb`: 118 commits, no conflicts.
  The definition changed since the last read: the controlled-language
  edition, decisions handed to the human through capsule state and chat,
  work orders, materialized views, diagrams first in DOT, recorded visual
  end-to-end tests. The local file adds the web console session to the
  gate and the rules for definition changes. All are read and apply from
  now.
- Three mail items were taken and decided; see the decision log. The two
  capsule-webconsole items on the `project info` checkout name are
  superseded: the owner directed that fix into capsule-webconsole, and
  `checkout_name_for` is on `main`. The project-management item assigns
  persistent session diagnostics to maintenance, target ready for 0.3.0,
  urgent. It is accepted onto the plate below. Its work order text is the
  intake item at coordination `a535ccf`; project-management owes the
  committed file at
  `engineering-docs/work-orders/2026-10-08-persistent-session-diagnostics.md`.
- The C10 first-session bug records (a ready/stopped/error summary, Ctrl+C
  ends with a result) are not filed on `main` yet. The diagnostics slice
  coordinates with that work, as the assignment asks.
- This capsule's base has no web console tools, so decisions reach the
  owner as numbered chat text under topic 8.8.
- The gate on the merged tree passed; see *Validation And External State*.

**2026-10-08: PR #172 reviewed at `4be56a7`; fixes are in
[PR #174](https://github.com/ccozianu/devcapsule/pull/174), from
`ws-maintenance/pr172-correctness` into `ws-maintenance/post-0.2.15`.** The owner requested no edits to
#172 and a stacked fix PR. Seven regressions failed before the correction;
the focused suite now passes 69 tests. The unpack cache now locks each digest
through inspection and publication, validates completion records and root
containment, and cleans/reuses one staging path after failure. The full build
gate passed: 1,177 unit cases, nine packaged integrations, mypy, source/PEX
smokes and the documentation contract. See [review and evidence](2026-10-08-pr172-review.md).

Synchronization exception: this owner-directed review branches from #172,
leaving its source branch unchanged; main synchronization belongs to the parent
integration. Main's newer configuration-writer rules were read; this review
changes no project configuration. The explicit `gh` authorization supersedes
the local UI-only delivery rule for consulting, creating and updating PRs.
The isolated review worktree preserves the original checkout's dirty website.

The three component-catalog messages were received and acknowledged. Their
configuration implementation and format rename reached main through #170.
The maintenance configuration argument is retained as a historical snapshot
at `85bec27`; updating its old links/names is queued after this review stack
integrates, together with the existing configuration follow-ups, not mixed
into these cache corrections.

**2026-10-06: named build contexts are built and measured.** Directory
inputs are named contexts read in place, one context root per launcher
cache, archives unpacked once by digest. On the real 3.69 GB PyCharm tree
a rebuild after a launcher change transfers 1.29 MB in 1.1 s instead of
3.69 GB plus a 9 s copy; first build of a tree still sends it once. Gate
green; record updated with the table and what is left for the reuse and
reaping design review. The design as built is written up for the owner in
[image layers, the local cache, and composition](../../implementation-notes/devcapsule/2026-10-06-image-layers-local-cache-and-composition.md). Next on the plate: the universal `network` node,
then that design review.

**2026-10-05, latest: option D is built and proven; the recursive attached
launch runs from a fresh workspace.** `tests/e2e/fresh_workspace.py` is the
fresh-workspace rule as code; the attached-launch test uses it and passed
in this capsule (run `8a543a0613a9c1f22d839102d592c995`, eleven inspection
checks, container removed, workspace removed). The 2026-10-04 record and
the 2026-08-15 record are status fixed, closing on a 0.3.0 candidate.
Next on the plate: named build contexts. Seven older run directories
under the persistent home's E2E workspace predate the cleanup rule; they
are the owner's to remove.

**2026-10-05, later: the in-capsule project-command fix is on the branch,
status fixed, gate green; see the two records.**
The `project` group applies a per-subcommand `CapsuleAccess` after
resolving the subcommand without side effects: the capsule's project is
selected from any directory, read-only commands answer, mutating ones
name the launcher, unknown names are unknown. Proven by unit tests and
by the source CLI from `/opt` in this capsule. Next on the plate: the
fresh-workspace recursive test (option D).

**2026-10-05: the 0.3.0 triage is complete; the plate is set.** The decisions are listed under *Resumed 2026-10-03* and
the records they changed. Two bounded things happened on the branch beyond
records: the packaging version test now runs its check from a temp
directory (component-catalog's patch, three cases green with the editable
egg-info present), and the three component-catalog items are
dispositioned. The branch is ahead of `main` by records and that one test
change; the owner pushes and opens the PR.

### The 0.3.0 maintenance plate

The [work order of 2026-10-18](../../work-orders/2026-10-18-release-0-3-0.md)
fixes the deliverables; the order of the slices within the cycle is the
driver's, the network node and C10 first being the recommendation. Done
before the cut and on `main`: the fresh-workspace recursive test
(2026-10-05), the in-capsule project-command fix (2026-10-05), named build
contexts (2026-10-06), the session logs with in-process rotation and a
budget (#207, #209, #216). Each slice below is a maintenance slice with the
implementor-and-reviewer loop as practiced on the diagnostics slices, lands
on the release branch by the owner's direction, and merges to `main` before
the next candidate tag.

1. The cut and candidate 0: cut, version and records done 2026-10-18; the
   pull request to `main`, the tag and the downloaded-asset proofs follow
   on the owner's word.
2. The agent freshness review's upgrade attempt: done as PR #224 into the
   release branch; merges once the owner regenerates the shared lock on
   the host and the gate passes, or waits for rc1 if rc0 ships the
   current pins.
3. The universal `network` authorization node: run-once and saved
   `network host` on a project without a recommendation, bridge the
   default; closes the [bug of 2026-10-05](../../bugs/devcapsule/2026-10-05-run-once-network-authorization-needs-a-recommendation.md)
   on a candidate.
4. C10: a ready, stopped or error summary instead of streamed desktop
   diagnostics, and Ctrl+C ending with a result, not a traceback; the two
   bug records filed first; closes both on a candidate. Beside it, the
   owner's rc0 finding of 2026-10-18: the console link printed on a base
   without the console, fixed as PR #232, verified on the next candidate.
5. Forced configuration: `project config resolve --force` and `project run
   --force-config`, mandatory needs split from optional ones; the
   requirement below; the capabilities page documents both and a
   fresh-workspace launch proves them.
6. The diagnostics snapshot and export command, requirement 4 of the
   [diagnostics work order](../../work-orders/2026-10-08-persistent-session-diagnostics.md);
   runs from another terminal against a broken session, export reviewed.
7. Cleanup of obsolete images and cached files, the second half of the
   installed-IDE record; design agreed with the owner first.
8. C20, release notes and documentation automation, last: the notes block
   and the manifest promotion need no operator step.
9. Added by the owner on 2026-10-18: the unit gate with coverage on pull
   requests against `main` and `release-*`; done, PRs #225, #226 and #227
   merged into the release branch, the trigger proven on #226 and #227.

Gates before the final tag: the owner's eleven user-docs decisions; the
documentation describing the accepted candidate, the page on building and
selecting a local base now written with PR #232; a published base for the
candidate; the fixed bug records verified against a downloaded candidate;
the release notes under `releases/v0.3.0/notes.md`. Out of 0.3.0, named in
the overview: consent and vendor trust, installed-IDE reuse with an empty
launcher cache, browser evidence for diagnostics, the console's deliverable
6, and ecosystem bootstrap, at 0.9. The owner is consulted before each
candidate tag, before the image-cleanup implementation, when a slice proves
larger than the cycle tolerates, and before the final tag.

### Requirement: configuration validated and changed by commands only

From the owner's correction of 2026-10-04 (component-catalog's item of
2026-10-05, R-CONFIG-001 on its branch) and the owner's addition of
2026-10-05. Schema names and command spellings are chosen in the design
step with the owner; the behaviour is fixed:

- **Read-only validation before launch.** A command that checks the
  working-tree manifest and lock, plus a proposed change, for launch,
  without writing anything. `config list` shows recorded launcher state
  and is not that check.
- **Commands for every configuration change.** This project's
  configuration is written only by DevCapsule commands; `need` adds a
  capability, and removal and mandatory/optional classification need
  commands too, so no hand edits remain.
- **`project config resolve --force`.** Shows the configuration that would
  be produced if errors were skipped: a component the local launcher does
  not know is skipped; a missing IDE surface falls back to the IDE of last
  resort, bash (vim and the SDK are inside). It highlights what is skipped
  and shows the totality that would be in place. It writes no local lock.
- **`project run --force-config`.** Launches with that error-skipping
  configuration and warns the user about every skip. Distinct from
  today's `run --force`, which only accepts a stale resolution once.
- Behind both: mandatory needs are split from optional enhancements;
  optional ones warn and degrade, only a mandatory one refuses. This holds
  for adopter projects whose contributors run a launcher that does not
  know a newer declaration.

### Earlier state

Close-out PR #149 is merged at main `6980b60`. SSH fetch verified its tree
matches the delivered 0f6578d exactly and all three version copies read
0.2.16.dev0. This checkout fast-forwarded to main before this records-only
pause. No build rerun is needed: the integrated tree is the validated tree.
The owner now wants to dogfood the actual released 0.2.15 before judging
its everyday quality. Release verification and prior acceptance stand;
ongoing dogfooding feedback is pending, with no further work requested.


**0.2.15 is published and verified.** The owner merged the promotion; SSH
fetch found PR #148 and PR #146 at main 82a1b5d, with exactly the tested
preparation tree. The final tag is at accepted RC1 source
`a15ff8b58f4af93845c17eaca22f9c9d29c8e000`. Release-0.2.15 remains at 95c7bad;
retain the branch and both candidate tags. No candidate source was changed.

[Final release](https://github.com/ccozianu/devcapsule/releases/tag/v0.2.15)
is public, final and marked Latest. The
[backend](https://github.com/ccozianu/devcapsule/actions/runs/36353476393)
succeeded in 3m 13s. All three downloaded assets agree; final executable
SHA-256 is `0e66b9d9947aa447b53d0466d57de3290bb85ca07309df2d739baf82e4c5e113`.
Version 0.2.15, mnemonic v0.2.15, accepted source and help invocation passed.
Frozen inputs match RC1 and the inspected final executable. Embedded acceptance
matches main's record, captured at 82a1b5d. This is final delivery verification;
RC1's seven Docker proofs and owner-interactive acceptance remain the behavioral
acceptance. No extra GUI/provider or Docker campaign was performed.

A fresh maintenance branch `ws-maintenance/post-0.2.15` starts at fetched main
8243aef (only the coverage badge followed the promotion merge). The supported
bump command sets package and both definition headers to 0.2.16.dev0; the
installed workflow declaration is unchanged. This branch brings the latest
maintenance status/decision log back from the release's records-only exception,
updates only maintenance's registry row, and records final publication.
Reopening full build passed on clean commit 52bb2cf: 1089 source tests,
20 deselected, one existing xfail and one XPASS, mypy 174 files, nine packaged
checks and exact/local PEX builds/smokes. Log: `/tmp/0215-closeout-build.log`.
The subsequent checkpoint changes records only; source inputs are unchanged.
Project-management was notified by `2026-09-27-maintenance-0215-published.md`
at coordination a498133ed199. Mail take before pause returned no items.

No release branch was rebased or synchronized. The post-release branch is
based on current main; workflow prose is unchanged. The original checkout's
unrelated dirty source/website state is untouched. Both temporary RC test
containers are absent; private fixture storage remains. Mail take was empty.
The init bug remains fixed: machine init acceptance does not establish a
separate owner-performed init walk. Broader project-command guard repair and
other deferred work remain outside this completed release.

## Release 0.3.0

Cut 2026-10-18 from `main` at `3c91183ffd2130f6c7b40d2f9e3fd41588f977eb`,
the merge of PR #223, by the owner's decision of the same day; the commit
selected by the driver because every maintenance branch was merged and the
commit carries the decision and the work order. `release-0.3.0`: version
0.3.0 at `6965c5e`, the cut's records after it. The checkout sits on the
release branch from the cut to the final tag; the status file and the
registry row are edited and published from it. Running detail, the
checklist and the evidence: [releases/v0.3.0](../../releases/v0.3.0/README.md).

| Candidate | Source | Outcome |
|---|---|---|
| rc3 | `a22a215` | tagged 2026-10-24 after PR #257; gate `mainline`; backend run 40052369307 passed; published, downloaded and verified; carries software approvals at launch (#250, #251), the saved Docker arguments (#253, #255) and the regenerated lock; the owner tests the saved arguments and the approvals prompt on it |
| rc2 | `e5b5a8b` | tagged 2026-10-22 after PR #249; gate `mainline`; backend run 39803285881 passed; published, downloaded and verified; carries the network node (#240, #242) and C10 (#244, #246); the two C10 records closed 2026-10-23 on the owner's verification; the network node's record verifies on it |
| rc1 | `7016cdd` | tagged 2026-10-19 after PR #233; gate `mainline`; backend run 39265210147 passed; published, downloaded and verified; carries the console-link fix and the local-base guide; the owner verifies the fix on both bases |
| rc0 | `53ebc17` | tagged 2026-10-18; gate `mainline`; backend run 39175482525 passed; published, downloaded and verified; the owner's downloaded copy launched the second checkout the first time; the local Docker proofs follow the owner's session |

## Release 0.2.15

Cut 2026-09-26 from the `v0.2.14` tag (`abb785d`), not from `main`, by the
owner's ruling that 0.2.15 carries the init fix and nothing else and by lines
touched: the fix is 97/15 in two source files; `main` since the tag is 496/60
across seventeen, the rest being the base-contract naming and the images
package move, assigned to 0.2.16. `release-0.2.15`: fix cherry-picked with
origin as `9a0567c` (main `74bc4aa`, PR #143 at `3acc460`), version 0.2.15 at
`c601fb8`, release overview and the candidate gate's exception record at
`4f28a12`, gate recorded at the branch tip. Full gate passed on the branch.
Overview: [releases/v0.2.15](../../releases/v0.2.15/README.md).

Judgment where the definition is silent: *Taking A Release Over* assumes a
cut from `main`, where the working branch's records are already on `main`.
Cut from a tag, the release branch carries 0.2.14-era copies of this file and
the registry, so editing or publishing them from there would regress the live
state. This release therefore keeps the workstream records on
`ws-maintenance/post-0.2.14` and publishes from it; the release branch carries
only source, version and release documents. The row names the release branch
as the rule requires. Handed to workflow-improvements as a gap to close in
the definition.

Owner subsequently agreed to RC0 after the agent slice, with xtras and
project info in the next candidate. See the current evidence and next step
above; the original fix-only gate is historical.

## Resumed 2026-10-03: 0.2.16 Bug Triage

Resumed at owner direction for candidate C9 of project-management's 0.2.16
proposal: triage the untargeted maintenance bugs with the owner so severity
and target mean something before the cut. Synchronized with `main` at
`3038c48` by merge (`b2fc861`); one registry-row conflict resolved by
keeping `main`'s project-management row and this workstream's own row.
Three `.idea/` files that `main` tracks were set aside in the session
scratchpad, not committed; the owner ruled on 2026-10-01 that `.idea/` is
ignored in this repository and 0.2.16 documents the rule.

Decided so far:

- 2026-09-26 init discards answers: closed 2026-10-04 on the owner's
  heuristic confirmation against released 0.2.15, with the RC0 and RC1
  downloaded-candidate proofs; 0.2.15's one blocking record is done.
- 2026-08-03 JetBrains Runtime alpha compositing: retired 2026-10-04, an
  observation with no defect in two months, on a display connection the
  contained desktop has since replaced.
- 2026-08-03 PyCharm native launcher: confirmed, target 0.9, with the
  triage findings in the record (no recorded reason for the script; one
  environment variable couples the runtime to it; the binary honours the
  same); a minimal change plus the IDE smoke test as the end-to-end proof.
- 2026-08-15 detached successors: fixed 2026-10-04, target 0.2.16. The
  detached lifecycle had no reason to exist; `launch-successor` is now the
  ordinary attached launch with a cidfile, and the lifecycle enum is gone.
  Unit suite (1093 passed), typecheck and the gate's test session are green.
  The new recursive end-to-end test is blocked in this capsule by a stale
  capsule-local resolution that the in-capsule guard will not let anyone
  refresh; that is the next item's territory.
- 2026-10-04 recursive successor cannot refresh its capsule-local
  resolution: decided 2026-10-05, option D, by the owner's design. The test
  stops sharing the capsule's record: clean clone of the current branch
  into a fresh host-backed workspace, dirty source refused, resolution under
  isolated XDG roots, launch from the clone, best-effort cleanup. Options A,
  B and C set aside. Same ruling, as a general rule now in the e2e test
  doc: every end-to-end test runs on a fresh workspace, never the live
  checkout. Implementation is on the 0.3.0 plate, not started.
- 2026-09-24 installed IDE not reused by Docker: decided 2026-10-05, in
  the next release, 0.3.0, both halves (reuse across formations and
  reaping), design review with the owner before code, named build contexts
  first.
- Component-catalog's intake item on the host-network run-once launch:
  acknowledged 2026-10-05 as a bug by the owner's ruling, filed as
  `2026-10-05-run-once-network-authorization-needs-a-recommendation.md`,
  minor, target 0.3.0: `network` becomes a universal authorization node
  like docker-daemon, development-sudo and host-browser. The local
  workflow text stands.
- 2026-07-16 multi-line exec rendering: minor, target 0.9, the series the
  owner expects to host V1's betas and candidates; no attention unless it
  recurs in a release campaign.
- 2026-08-03 ecosystem-aware project bootstrap: stays a bug, minor, target
  0.3, by the owner's ruling of 2026-10-05. The feature reclassification
  was rejected: onboarding a developer in minutes is an implicit promise,
  and the 2026-10-03 incident (an agent pair unable to bring `nox` into
  scope) shows how it fails. Sequenced after the larger 0.2.16 items.

The triage is complete as of 2026-10-05. The project group guard
(2026-09-26) and in-capsule configuration inspection (2026-09-24) are owner
maintenance, target 0.3.0, by the owner's decisions of 2026-10-01, restated
on 2026-10-05 without objection; they are the in-capsule project-command
fix on the plate.

Owner's version decision of 2026-10-05, recorded here until project-management
registers it and the version scheme in `WORKFLOW-LOCAL.md` is amended: the
next release, planned as 0.2.16, is **0.3.0**, a marketing decision marking
the jump forward from 0.2.15. `main` stays at 0.2.16.dev0 until the release
branch's first commit sets the version, as the local scheme says. The
maintenance-owned records that targeted 0.2.16 now target 0.3.0; the two
other-owned ones (workflow-improvements' discoverability record,
component-catalog's IntelliJ lock record) are their owners' to retarget and
are named in the mail to project-management. Beyond 0.3.x the project
jumps to 0.9, which hosts V1's betas and release candidates; bug targets
may name 0.9 on that basis.

### Resumed 2026-10-04

Synchronized with `main` at `17532fd` by merge; the five definition changes
since the last read (two files for humans, information model, validation
commands required and printed by the brief, validation vocabulary and its
checkpoint trigger, integration is a merge commit) are read and apply from
now: this branch merges `main` in, never rebases, and its deliverables
land as merge commits. The other checkout has claimed `component-catalog`
for IntelliJ; this one takes the maintenance plate.

### Paused 2026-10-04, second session, mid-triage

Main merged in at `5e9cd94` (`581ffe2`); PR #164 had already integrated
this branch's tip, so the merge brought only component-catalog's IntelliJ
and Playwright work. Component-catalog's mail on the host-network run-once
launch was taken into intake and committed. No source was changed.

### Paused 2026-10-03, mid-triage (historical)

- Last task: the 0.2.16 bug triage with the owner; one record decided
  (multi-line exec rendering, minor, 0.9). Nothing uncommitted.
- Next resumable task: continue the triage from the ecosystem-bootstrap
  record (2026-08-03). The owner's test for the remaining records: a
  record that violates no requirement and breaks no promised behavior is
  a feature, not a bug; it leaves the bug queue for the V1 scope ledger by
  mail to project-management. Ecosystem bootstrap fails that test and is
  the first to move; the information model being written in
  workflow-improvements is what makes the test a rule.
- Owner intent for the release name, recorded for project-management's
  registration: if 0.2.16 delivers its full planned scope, new IDE
  surfaces included, it is released as **0.3.0**, marking how far the
  product is beyond the first 0.2. The release branch's first commit sets
  the version under the local scheme; the owner names it then.

## Planned Next Step

After the owner promotes `website-candidate-51071556817-1`, verify the
production site's revision and digest. After #127 lands, verify the actual
merged development checkout for the remaining repository configuration bug.
No new release branch is open.

Historical plans below are superseded.


After the owner merges `4PR-14-release-0.3.1`, fetch main and verify both
`c73bc3bd` and the evidence commit are ancestors. Confirm the hosted checks
and main's development version. Tag `v0.3.1-rc10` on `c73bc3bd`, monitor
publication, verify the downloaded executable and repeat the clean checkout
check. Keep final acceptance separate.

Continue [0.3.1 acceptance](../../releases/v0.3.1/README.md) on the downloaded candidate. Verify cold Eclipse acquisition and nested-user behavior in a fresh rootless session. Earlier plans below are historical.

Owner review and merge of revised, Claude-reviewed Graphviz PR56 into the
release. Concurrent recursive-test fix PR57 is independently accepted and awaits
owner merge; no fixture question remains.
Release propagation and candidate acceptance remain release-driver work.

Current, 2026-11-17: rc3 publication and download verification are complete.
Resume final 0.3.1 acceptance from the release overview: host project-config
refresh, all-component freshness sweep, outstanding scope rulings, candidate
E2E and bug verification, then documentation and final acceptance. The owner
has not authorized the final tag. Historical steps below do not override this
direction.

1. The network-node slice, on `ws-maintenance/0.3.0-network-node` from
   the release branch, a pull request into it with the reviewer loop;
   then C10 with its two records filed first; rc2 carries both. Then rc3:
   forced configuration and the diagnostics snapshot; rc4: image cleanup
   after the owner's design review, and C20. C17's local half, this
   project's operating instructions in `WORKFLOW-LOCAL.md`, is a slice
   of the cycle too, placed by the owner. The base is published in the
   promotion of the accepted candidate and pinned there. Before the
   final tag: the five fixed records verified on a downloaded candidate,
   two of them from inside a capsule, three with Docker; the eleven
   user-docs decisions; C17's generic half; `notes.md`.
   The lock command on the host is dogfooding at the owner's convenience;
   until it runs, no capsule has exercised the rc1 agent pins.
2. Done: the release branch is merged into `main` by PR #228; ancestry
   holds. The owner may turn `delete_branch_on_merge` off.
3. On the owner's word, tag `v0.3.0-rc0` on the release branch's tip, wait
   for the backend, download and verify the three assets, run the local
   proofs against the download, and record rc0 in the overview.
4. Then the slices in the recommended order: the network node, C10 with its
   two records filed first, forced configuration, the diagnostics snapshot,
   image cleanup after the owner's design review, C20 last.

Superseded 2026-10-18 by the cut (PR #207 and PR #209 are merged; the
recipe-12 base is history since rotation moved into the writers):

1. The owner reviews and merges PR #207, then PR #209. The three review
   rounds on PR2 are used; a further change needs the owner's word.
3. Acceptance: build a recipe-12 base and run a fresh-workspace launch,
   proving the files, the rotation and the budget on a real capsule.
4. Slice 3: the live snapshot and export command; then browser evidence.
5. Then the universal network node and the installed-IDE reuse and reaping
   design review. Configuration snapshot links stay an acknowledged
   follow-up.

Done 2026-10-11: PR1.1 (#208) merged into PR1's branch.

Done 2026-10-11: PR #172 merged by the owner; the plate position was decided
by the owner's "start working on #1".

Superseded on 2026-10-11: await owner review of PR #174; after approval the
owner merges the fix into #172, then the branch synchronizes and #172
integrates. PR #174 is merged and the branch is synchronized.

Historical planned steps (superseded by the current review):

Wait for the owner's real-use feedback on released 0.2.15. Triage any reported
problem against the published executable and route it by ownership; do not
start new implementation or infer 0.2.16 scope. Release publication and main's
0.2.16.dev0 reopening are complete. No further PR or release action is required
for this slice. This records-only pause is published through coordination and
will reach main with the next substantive maintenance integration.

Previous next step, superseded: the base-contract slice is on this branch for the owner's PR. Next after the
merge: the named-build-context fix for the 4.8 GB rebuild transfer if the
owner approves it, and the 0.2.15 sequencing from project-management.

Post-release, on `ws-maintenance/post-0.2.14`: deliver the registry rows,
the version reopening and the close-out records to `main` by PR; then the
cleanup slices the owner approves from the 0.2.15 plan: the named
build-context fix for the 4.8 GB rebuild transfer, the `v0.2.12` mnemonic
(option A recommended), and repository hygiene. 0.2.15 registration and
scope are with project-management.

0.2.14 is published and verified. Remaining for this release: the owner
pastes the notes block from the release overview into the GitHub release
body; the release overview and this status are delivered to `main` through
the ordinary PR; then the branch-name migration deferred through
publication is coordinated by project-management before substantive
next-release work, and `main` reopens with the next development version
per WORKFLOW-LOCAL.md.

The owner said "release 0.2.14" on 2026-09-25. The acceptance record
`engineering-docs/releases/v0.2.14.json` is generated from the verified rc4
download (integration by ancestry, baseline `2137108`); the final gate reads
the record from `main`, so it passes only after the merge. Next: the
owner merges the release branch to `main`; then tag `v0.2.14` on
`abb785d` (`v0.2.14-rc4^{commit}`), push, verify the published final assets
and run the local proofs against them; the owner pastes the notes text
from the release overview into the GitHub release. Then the branch-name
migration deferred through publication becomes due before next-release
work.

All 0.2.14 release-table rows are decided and rc4 is accepted on both host
checkouts. Next: on the owner's word, verify ancestry of the release branch
head on `main`, tag the final `v0.2.14` on the accepted candidate's commit
`abb785d` as the operator guide prescribes, verify the published final
assets and run the local proofs against them; carry the R-COMPAT-001
exception into the release notes.

RC4 accepted 2026-09-24: the owner tested it on `devcapsule-2` and
`devcapsule` and closed the manifest rejection, the runner-gated release,
the listing trailer and the acquisition-decision records. Open and owned
here: the `/opt` discovery fallback (minor, set aside), the installed-IDE
reuse design review, and the thirteen undecided rows in the release bug
table. Next: the owner decides the remaining rows and any further
candidate; then the final `v0.2.14` tag from the accepted candidate's
commit with the release notes carrying the R-COMPAT-001 exception.

RC2's backend run (36023910604) failed at "Verify pinned base availability
and runtime sessions": `docker build` of the disposable runtime image exited
1 after 42 seconds on the hosted runner, where the rc1 run had passed the
same step in 74 seconds with identical test code; the e2e helper discarded
the build's stderr, and the step log needs administrator rights. The local
reproduction against the same digest and PEX source passed. The owner ruled
that no test on hosted infrastructure runs Docker. Filed as a blocking bug
([record](../../bugs/devcapsule/2026-09-24-release-workflow-gated-on-docker-on-hosted-runner.md))
and fixed on this branch: the release workflow runs no Docker (both
clean-machine proofs, component-cache and runtime-session steps removed);
those proofs are local acceptance steps against the downloaded assets; the
e2e helpers now fail with the command's output; the operator guide,
DEVELOPING.md and the source README describe the new split.

Done since: PR #138 merged, `v0.2.14-rc3` tagged and published, assets and
all local proofs verified (see validation below). Next: the owner tests `config list`/`resolve` on this
repository with 0.2.12 and RC3 and the `devcapsule0` exception in a real
capsule. RC2's tag stays, without assets. The RC1 configuration-inspection
bug remains open for the owner's fix-or-defer call.

Owner-directed release steering resumed 2026-09-24 from this checkout. The
owner reported `project config list` and `config resolve` failing on a fresh
DevCapsule checkout with `runtime-effect must be one of: docker.memory-limit`.
Root cause, reproduced with the published executables: commit `658749f`
declared `runtime-effect = "devcapsule.command-name"` in this repository's
own manifest while adding it to the vocabulary; v0.2.12 and rc0 reject any
effect they do not know, so every released client failed on `main` and
`release-0.2.14`; rc1 accepts it. Filed as a blocking bug
([record](../../bugs/devcapsule/2026-09-24-released-launchers-reject-repository-manifest.md)),
then fixed on this branch: the value name `runtime.devcapsule-command` is
reserved and carries the effect without the attribute, unknown effects are
reported with the running version, the manifest drops the attribute, and a
guard test pins the repository manifest to the released vocabulary. Published
0.2.12 now lists and resolves the manifest. Full gate passed.

Next: the owner opens the PR from `release-0.2.14` to `main`. After the
merge, verify the candidate gate by ancestry, tag `v0.2.14-rc2` atomically
with the branch, download and verify the assets, and validate that RC2 applies
`devcapsule0` from the reserved name inside a real capsule. Then decide the
RC1 configuration-inspection bug with the owner: fix both causes on this
branch under maintenance, or defer. The receiving workstream is paused.

RC1 owner feedback: mostly works, except configuration inspection. Both
reported failures are confirmed; the [bug](../../bugs/devcapsule/2026-09-24-runtime-configuration-inspection-fails.md)
belongs to component-upgrades' runtime inspection contract, target 0.2.14.
Evidence delivered to component-upgrades by coordination mail
`2026-09-24-maintenance-rc1-runtime-configuration.md` at `dc91dbc8e484`.
Next: agree the release repair with the owner and receiving workstream.
No source fix or workstream switch was performed. Initial coordination claims
hit SSH authentication errors and a Git push hit a remote internal-server
error; mail delivery subsequently succeeded.


The runtime CLI blocker has a source fix and Docker regression evidence on
`release-0.2.14`. Normal capsules expose the shipped `devcapsule`; the owner
requested a saved configuration exception and this repository recommends
`runtime.devcapsule-command = "devcapsule0"`. That real command leaves the normal
name for development tooling; internal absolute-path calls retain the shipped
PEX. Explicit checkout values/omissions override ordinary recommendations.
Owner accepted the real recursive PyCharm/devcapsule0 session at `9cc0868`.
PR #136 integrated the release fixes; RC1 is tagged at `cec7a0c`.
Published RC1 assets are downloaded and checksum/version/source-verified.
The owner-requested local base is built and smoke-checked. Next: carry the
local PyCharm acceptance into exact-RC1 validation before closing the blocker.

The owner requested the installed-IDE reuse bug be filed first and its design
reviewed together before implementation. No release target or implementation
approach is approved. Review the linked bug when the owner resumes that topic;
do not start cache implementation or the broader composition redesign.
No live capsule or website source was patched. URL opening and non-blocking
workflow onboarding remain with their previously notified owners.

A single entry point now supports existing-project sessions:
`smoke/runner.py launch --project PATH`, followed by `resume`, `report` and
explicit actor `note` records. It verifies exact RC0 and captures process and
container facts without promoting them into a graphical PASS. The original website observation lacked candidate details; the subsequent
runner sessions establish exact RC0 startup and file/IDE resume evidence.
Owner confirmed the website VSCodium session works. Runner attempts 2 and 3
finished with exit 0, container absent and no monitor errors; owner confirmed
the S10 file/IDE resume checklist. `launch` and `resume` now accept a per-session
`--network host|bridge` override using the product authorization grammar. Next:
continue remaining campaign checks using `--network host` per local policy;
agent continuation is still untested. Owner verified host-network attempt 4.

The owner requested an engineering test specification before further campaign
work: enumerate stories, distinguish validation prerequisites from reused data,
state feature promises/preconditions/postconditions, and assign each action to
an agent or program. The [21-story specification](../../releases/v0.2.14/smoke/stories.md)
now does that. Fixed prompt answers are automated both through an actual terminal
and through unattended flags. S02/S03 and S17 (exact preservation of unrelated
coordination blobs) pass against downloaded RC0, with durable JSON evidence.
Fresh and all three public sample configurations complete unattended. Whole
GUI/upgrade/service stories are not yet implemented or passed; continue the
runner implementation from the story table, and establish desktop-control
tooling for the assigned graphical steps. Do not transfer unfinished automation
to the human. Personal provider login/MFA and release judgment remain owner acts.
The retirement is integrated;
publish RC1 when the owner is ready to test that change. RC0 still contains
the old command; do not move its tag. No base rebuild is needed: the existing
local Ubuntu recipe-9 image and published RC0 executable were rechecked on
2026-09-23, and base build inputs are unchanged. Release refs are not rebased;
main has no workflow-definition or devcapsule-src difference from this branch.

The owner requested and received a permanent
[V1-blocking legacy capability work item](../../work-orders/2026-09-22-legacy-launch-capability-disposition.md).
It preserves the full inventory, existing project-run equivalents and the
undecided image-oriented/non-DevCapsule-directory alternative. Project-management
is to register the owner's V1 gate and sequence future-release decisions and
implementation; this is not a new 0.2.14 implementation commitment.
Delivered the complete work item by coordination mail
`2026-09-22-maintenance-v1-legacy-launch-capabilities.md` at `5df12452fba6`;
project-management's acknowledgement/ledger update remains pending. Links,
all 13 inventory rows and the permanent documentation index were checked.

The two owner-approved configuration closures are applied. The networking bug
was marked retired before removal as requested, and its command is now removed.
Thirteen rows remain undecided in the [release bug table](../../releases/v0.2.14/bugs.md),
including eight targeted verifications and five deferrals. Other records still
have independent scope: shared image rendering, modern PyCharm behavior,
project display policy, and resource lifecycle do not disappear with the CLI.

Owner deferred the confirmed multiline execution-rendering bug for 0.2.14
unless it recurs during the release E2E campaign. Watch for that recurrence
during acceptance and reconsider the deferral if observed. After this release,
the accepted follow-up is a clean redesign of component image composition
around documented, unit-testable contracts; the bug and release table record
the scope. The release branch remains unsynchronized as required for release refs;
the command removal, unlike the earlier records-only decisions, needs a new candidate.

Use downloaded RC0 for the release overview's end-user acceptance journeys:
fresh project, predecessor upgrade/recovery, IDE/agent work and resume,
graphical/login behavior, diagnostic command and isolated coordination scenario.
Pick further bugs from the table, fix, verify obsolete, or explicitly defer.
Capture the actual platform/surface/agent and user-visible outcome. Neither
unit coverage nor executable portability alone completes release acceptance.
New source fixes require the next immutable candidate and a main disposition.
Only after owner acceptance of an exact candidate prepare the final JSON/tag.

## Validation And External State

Gate on `ws-maintenance/0.3.0-vscode` after merging review PR #302
(`241e7b10`, 2026-10-28, PR #301): `nox -s build` passed end to end: version
copies agree at `0.3.0`; syntax; mypy clean over 261 files; `2544 passed,
38 deselected, 1 xfailed, 1 xpassed`; CLI smoke; local and clean PEX built
and smoked; packaging integration 17; the documentation contract 190 pages
including 17 aliases; web console mypy clean over 9 files and 357 passed.
Logs `/opt/devcapsule-gate/2026-10-28-vscode-merged-build.log` and
`-docs-contract.log`. The recorded IDE smoke of `vscode` and `codium` from
the temporary clone is under `evidence/2026-10-28-vscode/`.

Gate on `ws-maintenance/e2e_videos-2` after merging review PR #241 (`e17065e`,
2026-10-22, PR #236): `nox -s build` passed end to end: version copies agree at
`0.3.1.dev0`; syntax; `mypy` clean over 216 source files; `1649 passed, 35
deselected, 1 xfailed, 1 xpassed` in the unit suite (`96 passed` across the four
touched test modules, `50` added in PR #241 with a 17-point mutation check); CLI
smoke; local PEX built and smoked (`dist/devcapsule-local.pex`); packaging
integration `17 passed`; documentation contract `187 pages including 17 aliases`
(`devel (0.3.1.dev0)` rendered); web console `mypy` clean over 8 source files
and `293 passed`. Log `/opt/devcapsule-gate/2026-10-22-pr236-merged-build.log`.
The review worktree `/home/devcapsule/worktrees/maintenance-review` and its
branch `ws-maintenance/4PR-e2e_videos-2-review` were removed after merging PR
#241.

Gate on `ws-maintenance/0.3.0-launchable-lock-test` (2026-10-18, PR #230):
`nox -s build` passed end to end: version copies agree; syntax; mypy clean
over 214 files; 1584 unit tests passed, 35 deselected, 1 xfailed, 1
xpassed; CLI smoke; test PEX built and smoked; packaging integration 17
passed; documentation contract 186 pages; web console mypy clean, 293
tests. Hosted run on the pull request: `Python 3.12` passed. Log
`/opt/devcapsule-gate/2026-10-18-locktest-build-2.log`.

Slice gate (2026-10-18, `ws-maintenance/0.3.0-agent-freshness` at
`de9537a`): `nox -s build` passes the distribution version, the syntax
checks and mypy over 214 files and stops at the unit tests: 1583 passed,
1 failed, the dogfood-reconstitution test that needs the owner's lock
step. The suite with that test deselected: 1582 passed; one host-open
broker test failed in that run only and passed alone and in the gate's
run. The local PEX of the slice, `devcapsule-src/dist/devcapsule-local.pex`,
reports 0.3.0 and is the owner's writer for the lock. Logs
`/opt/devcapsule-gate/2026-10-18-agent-freshness-*`. Smoke output under
the session scratchpad, summarized in the overview; the two containers
were removed on exit.

Gate at the cut (2026-10-18, `release-0.3.0` at the version commit
`6965c5e` with the records in the working tree): `nox -s build` passed
every step to the documentation contract: the distribution version agrees
in its three copies; mypy clean over 214 files; 1584 unit tests passed, 35
deselected, 1 xfailed, 1 xpassed; the CLI smoke; the test PEX built and
smoked; packaging integration 17 passed. The documentation contract failed
once on the `devel` entry and passed after the manifest line described
under *Current State*: 186 pages, 17 aliases, devel rendered at 0.3.0,
the three released versions reused. The web console session, which the
gate queues after the contract, ran on its own afterwards and passed:
mypy clean over 8 files, 293 tests. Logs `/opt/devcapsule-gate/2026-10-18-release-0.3.0-build-1.log`
and `-webconsole-1.log`.

Gate after round three (2026-10-11, PR #209 at `c3dd82a`): full `nox -s
build` passed, exit 0: mypy clean over 214 files; 1584 unit tests passed,
35 deselected, 1 xfailed, 1 xpassed; packaging integration 17 passed; PEX
built and smoked; documentation contract 184 pages; web console session
mypy clean, 293 tests. Log
`/opt/devcapsule-gate/2026-10-11-log-rotation-build-4.log`.

Second session (2026-10-11, PEX of `b86b899`, the recommended recipe-9
base, budget 16 MiB): the directory held every component's file present
on that base, the launcher's and the supervisor's, user-owned, and
`session.json` with the 1 MiB segment and the end record; exit 133 as
before. Evidence under `evidence/2026-10-11-session-logs/second-session/`.
The fixture project `e2e-logs-2b5c80eb` was removed after the run.

In-process rotation gate (2026-10-11, PR #209 after the owner's
clarification): full `nox -s build` passed, exit 0: mypy clean over 214
files; 1571 unit tests passed, 35 deselected, 1 xfailed, 1 xpassed;
packaging integration 17 passed; PEX built and smoked; documentation
contract 184 pages; web console session mypy clean, 293 tests. Log
`/opt/devcapsule-gate/2026-10-11-log-rotation-build-3.log`. Rotation is
proven in the unit suite with a real child writing 4000 lines through the
tee at a 100 KB segment, and the handler at a 160-byte segment.

Acceptance (2026-10-11): base `devcapsule-base-e2e:v0.2.16.dev0-local-linux-x86_64-36bef9f1e151`,
id `sha256:5034721d…`, built over host networking from the public PEX of
`174480f` (sha256 `6047ecf0…`) in the fresh workspace
`~/.local/share/devcapsule/e2e-workspaces/logs-accept`; e2e session 9
passed: built base, component cache (5), successor lifecycle, runtime
image, self-contained PEX. Proof session `20261011-085622-321e` on the
materialized codium image, exit 133 (codium's SIGTRAP on stop, as before).
The clone, its venv, the base and the codium image remain on this machine;
the fixture project `e2e-logs-1974aad7` was removed after the run.

Slice 2 gate after the review (2026-10-11, PR #209 at `adfbff7`): full
`nox -s build` passed, exit 0: mypy clean over 214 files; 1571 unit tests
passed, 35 deselected, 1 xfailed, 1 xpassed; packaging integration 17
passed; PEX built and smoked; documentation contract 184 pages; web
console session mypy clean, 293 tests. Log
`/opt/devcapsule-gate/2026-10-11-log-rotation-build-2.log`. The rotation
loop is proven under a real `sh` with a fake logrotate.

Slice 2 gate (2026-10-11, PR #209 at `4820289`): full `nox -s build`
passed, exit 0: mypy clean over 214 files; 1548 unit tests passed, 35
deselected, 1 xfailed, 1 xpassed; packaging integration 17 passed; PEX
built and smoked; documentation contract 184 pages; web console session
mypy clean, 293 tests. Log
`/opt/devcapsule-gate/2026-10-11-log-rotation-build.log`. logrotate is
absent on this capsule's recipe-11 base, so the real binary did not run;
the rotation thread, the stanza, the reopen after a rename and the reaping
race are proven with stand-ins. PR1's merged branch passed the focused
suites and mypy in the review worktree. The second review worktree is
`/home/devcapsule/worktrees/maintenance-review-pr2`.

Slice 1 gate (2026-10-11, PR #207 at `0af89a2`): full `nox -s build`
passed, exit 0, scratch on the overlay: mypy clean over 214 files; 1523
unit tests passed, 35 deselected, 2 xfailed; packaging integration 17
passed; PEX built and smoked; documentation contract 184 pages; web
console session mypy clean, 292 tests. Log
`/opt/devcapsule-gate/2026-10-11-session-logs-build.log`. The supervisor
tee is proven with real child processes in the unit suite; no capsule was
launched. The Codex pair's review worktree is
`/home/devcapsule/worktrees/maintenance-review` with its own venv.

Gate on the merged tree (2026-10-11, commit `e7e441f` plus records): full
`nox -s build` passed with exit 0, scratch on the overlay. Type check clean
over 211 source files; 1498 unit tests passed, 35 deselected, one xfail,
one xpass; packaging integration 17 passed; PEX built and smoked; the
documentation contract rendered 184 pages; the web console session passed
with mypy clean over 8 files and 290 tests. Log
`/opt/devcapsule-gate/2026-10-11-merged-main-build.log`. No Docker or IDE
acceptance was run; nothing in the merge needs one.

2026-09-27 resumption: SSH refs, waiting mail and the current main disposition
were rechecked; no candidate tag exists. Record-only acknowledgement changes
and the release-scope overview pass whitespace checks. The vendor metadata
reads are availability evidence only, not installation or model-access tests. The clean checkout has no developer virtualenv, as
already established during the project-management handoff; no new build pass
is claimed. Set up its developer environment before implementation validation.
No containers or vendor sessions were launched for workstream selection.


Base contract slice (2026-09-26, owner-directed, from the design note): new
`base_contract` module (`BaseContract`, `Provenance`, `BaseImage`), the
recipe declares and labels its contract, matrix pins carry recipe versions
5, 6, 9 and write `contract` into locks, matrix advanced to `embedded-21`,
consent bound to the image, the prompt and `config show` name the base by
contract with provenance and a recipe permalink, and `show` adds a
compatibility report from the matrix's verified edges. The configuration
core reads the contract from the lock and keeps its no-adapter rule. This
repository's lock regenerated to exactly the three expected lines. Golden
locks updated. Tests: 8 new contract tests; 3 tests rewritten from the
lock-digest rule to the image rule; full `nox -s build` passed with 1073
tests, mypy over 166 files, PEX smokes and nine packaged integrations (exit
read directly; log `/opt/devcapsule-gate/base-contract-build.log`). Prompt
and Base block rendered on a scratch copy and read by eye.

Layout (2026-09-26, owner request): the root package was crowded, so the
recipe, the contract, the build plans, the image metadata and the toolchain
pins moved into `devcapsule/images/` as `base`, `contract`, `build`,
`metadata` and `tooling`; 18 files had their imports rewritten, including
the monkeypatch targets in tests. The recipe's path is now provenance: new
images carry `devcapsule.base.recipe-source`, and permalinks for images
built before the move keep the old file. Full `nox -s build` passed again:
1073 tests, mypy over 167 files, PEX smokes and nine packaged integrations
(exit read directly; log `/opt/devcapsule-gate/images-layout-build.log`).

Host Docker cleanup (2026-09-25, owner: "run freely"): 98 DevCapsule-related
images at 288.9 GB total store. Removed the exited recursive-run containers,
then 88 tagged images, keeping the two running capsules' images, the newest
two formations per surface, the published pinned base under both tags, the
two other matrix-pinned bases and the rc2 local twin; ten remain. Store now
80.4 GB. The BuildKit cache held 645.9 GB in 2561 entries; entries unused
for more than seven days were pruned (377.2 GB reclaimed), keeping the
stages behind this week's builds so component stages stay `CACHED`. 268.7 GB
of cache from the last week remains; 21 unused local volumes (15 GB) were
not touched, their owners being unknown.

Post-release close-out (2026-09-25, owner-directed): branch names migrated
to `ws-<name>/<sub>` by creating the new refs at the old tips and pushing
them: `ws-project-management/coordination` (was `project-management/coordination`,
c5a011d), `ws-sample-projects/fastapi-webapp` (was `sample-projects/fastapi-webapp`,
6a9776c), `ws-contained-display/display-transport` (was
`contained-display/display-transport`, fa89c53),
`ws-component-catalog/antigravity-cli` (was `component-catalog/antigravity-cli`,
85a94d6); `ws-website/initial-cut` already existed and contains
`website/initial-cut` (0658207). Maintenance left the release ref for
`ws-maintenance/post-0.2.14`, cut from the release head so the two post-tag
record commits travel with it. `nox -s bump -- 0.2.15.dev0` reopened `main`'s
development version in `pyproject.toml`, `WORKFLOW.md` and the packaged
definition; `.devcapsule/devcapsule.toml`'s `[workflow] version` still reads
`0.2.14.dev0`, as it did before the release, and the bump does not touch it.
The registry rows are updated here under the owner's instruction; each
workstream's own status names its old branch until it next publishes. For a
checkout on an old name: `git branch -m OLD NEW && git branch -u origin/NEW`.
Old-name refs were deleted once their `ws-` successors contained them.
With the owner's confirmation the retired outbox delivery branches and the
superseded triage branch were deleted too, each with one never-merged record
commit, noted here for recovery: `component-catalog/outbox` 986136f,
`component-catalog/outbox-recovered-2026-09-06` 802adaf,
`sample-projects/outbox` e62d910, `ws-project-management/outbox` 09ac366,
`ws-website/outbox` 9383efe, `ws-maintenance/triage` f565689; also the
merged `contained-display/outbox`, `project-management/outbox`,
`project-management/outbox-pending-2026-08-19`, `ws-maintenance/outbox` and
`ws-workflow-improvements/nested-cwd-fix`. Remaining non-`ws-` refs are the
project's own and were not touched. The 0.2.15 plan went to project-management as
`2026-09-25-maintenance-0215-plan.md` at `354d4c7c2aff`.

Final tag (2026-09-25): PR #141 merged the release branch, fetched main
`bb3b0aa` carries `engineering-docs/releases/v0.2.14.json`. In a scratch
worktree at `abb785d`, `scripts/release-protocol.py v0.2.14` passed:
version `0.2.14`, prerelease false, candidate `v0.2.14-rc4`, integration
by ancestry, main revision `bb3b0aa`; record at
`/opt/devcapsule-gate/final-release-protocol.json`. Annotated `v0.2.14`
tagged on `abb785d`, the accepted candidate's commit, and pushed. A
detached chain waits for the final assets, verifies them, and runs the
local proofs with the release version exported. Results: `v0.2.14` public
at 01:55 UTC as a final release and GitHub Latest; checksum verified, the
executable reports `0.2.14` at `abb785d`, SHA-256
`98ff656499208bf2d4bb43adfeeafb34676b91d48adcb8ac6e8ee4e5e5d2c7bf`; the
manifest names main revision `bb3b0aa` for the acceptance record. Local
proofs: packaging integration 9 passed, clean-machine passed, component
cache 5 passed, runtime image on the pinned base passed
(`/opt/devcapsule-gate/final-proofs.log`).

Release table settled (2026-09-25): the owner deferred five rows as minor,
closed the base-image consent, CODEX_HOME, tooling PATH, embedded-browser
preview, X11 credential, formation-lifecycle and Codex installation rows,
and sent the `/opt` discovery fallback to V1 and component-layer reuse
outside the cycle. The last row, nested-directory coordination loss, closed
after the regression test was strengthened to assert blob identity per
command: coordination module 18 passed, mypy clean, full `nox -s build`
passed with 1065 tests, mypy, PEX smokes and nine packaged integrations
(exit code read directly; log `/opt/devcapsule-gate/coord-test-build.log`).

RC4 tag (2026-09-24): the owner merged PR #140; fetched main `d11848f`
contains `abb785d`, zero unintegrated commits. `scripts/release-protocol.py
v0.2.14-rc4` passed, record at `/opt/devcapsule-gate/rc4-release-protocol.json`;
annotated tag pushed atomically with the branch, peeled commit
`abb785d7ad4069606fd3ab84009ca8efeabc22b9`. A detached chain waits for the
assets, verifies them, and runs the local proofs with the release version
exported. Results, 2026-09-24: assets published under the Docker-free
workflow; checksum verified, executable reports `0.2.14rc4` at `abb785d`,
manifest records mainline integration with no unintegrated commits; PEX
SHA-256 `d5387d8a05a278bb0b8b109e9da0ea39c29d5a753e50013d9f09dc9e2a48d16a`,
files in `/opt/devcapsule-gate/0.2.14-rc4-published/`. Local proofs against
the download with `DEVCAPSULE_EXPECTED_RELEASE_VERSION=0.2.14rc4`: packaging
integration 9 passed; clean-machine passed; component-cache 5 passed;
runtime image on the pinned v0.2.12-rc5 digest 1 passed. Log
`/opt/devcapsule-gate/rc4-proofs.log`.

Provenance in the listing (2026-09-24, owner request before tagging RC4):
every configuration row carries a SOURCE column naming the document its
status and value come from (checkout, manifest, lock, resolution, managed,
environment, with a qualifier where it helps), placed before the value
column so it survives narrow terminals; `config show` adds a `Sources:`
block expanding those tokens to the manifest, lock, checkout input and
generated resolution paths, each marked as resolved or changed since the
resolution from the same freshness facts the resolution row uses, plus the
absent workstation configuration. Contract tests cover the column and the
block; the recovery, project-command and contract modules pass (167).
Rendered on a scratch copy of this repository for readability. Correction:
commit `e534d7b` was pushed with this entry claiming a passing gate, but
that gate run had failed one test, `test_config_list_shows_the_recorded_answer_and_names_a_denial`,
which parsed listing columns by position and met the new SOURCE column;
the agent read the background wrapper's exit code instead of the log. The
test now reads the status by position and the value as the last token and
checks the source. Full `nox -s build` then passed with its own exit code
read directly: 1065 tests, 20 deselected, one xfail, one quarantined XPASS,
mypy, PEX smokes and nine packaged integrations; log
`/opt/devcapsule-gate/sources-build-2.log`.

`config list`/`config show` split (2026-09-24): implemented on the release
branch at the owner's direction after the rc3 findings. `list` prints the
checkout identity and the table only; `show` adds the review, rendered from
the generated resolution's real state; newly required acquisition decisions
say they are new in 0.2.14. Contract tests 55 passed, including the new
list/show test across fresh, stale and decisions-required states; the
upgrade-recovery, project-command, release-compatibility, version-set and
configuration modules passed (423) with the recovery test reading remedies
from `show`; mypy clean on the touched modules. Full `nox -s build` passed:
1065 tests, 20 deselected, one xfail, one quarantined XPASS, mypy, PEX smokes
and nine packaged integrations; log `/opt/devcapsule-gate/list-show-build.log`.

RC3 local proofs (2026-09-24), against the verified download
`/opt/devcapsule-gate/rc3-published/devcapsule.pex` (SHA-256
`9a82ae7f91662f448ad180854e2cd43b14b6deca54c598d30440dd4a87ae4d43`), with
`DEVCAPSULE_PEX_UNDER_TEST`, `DEVCAPSULE_EXPECTED_BUILD_MNEMONIC=v0.2.14-rc3`
and `DEVCAPSULE_EXPECTED_RELEASE_VERSION=0.2.14rc3` exported, pytest scratch
on the overlay: packaging integration tests 9 passed; clean-machine proof
(`nox -s pex_clean_machine`, `docker run` without Python or network) passed;
component-cache reuse and launcher delivery 5 passed in 91 s; runtime image
on the manifest's single pinned base, the v0.2.12-rc5 digest, 1 passed in
28 s on a warm builder cache. Log `/opt/devcapsule-gate/rc3-local-proofs.log`;
its first packaging and clean-machine attempts failed only because the
release-version variable was not exported, and passed on rerun with it.
RC2 assets verified the same way: SHA-256
`eddf2cde00e07c8d7874c229283ff1a20f409400b5b7bbdcc9b5cc54dca8d3b1`,
version `0.2.14rc2`, source `a779295`, mainline integration.

RC3 tag (2026-09-24): the owner merged PR #138 (fetched main `7c0b5a2`
contains `997cd67`, zero unintegrated commits) and reported that a rerun of
rc2's failed run succeeded, which confirms the runner failure as flakiness.
`scripts/release-protocol.py v0.2.14-rc3` passed, record at
`/opt/devcapsule-gate/rc3-release-protocol.json`; annotated tag pushed
atomically with the branch, peeled commit `997cd67445b00c78da38f1a77c7f0622eaf5a0b3`.
A watcher downloads and verifies the rc2 and rc3 assets; the three local
Docker proofs against the rc3 download follow.

Docker-free release workflow (2026-09-24): workflow YAML parses; the two
edited e2e modules collect (six e2e tests, deselected as before) and pass
mypy; full `nox -s build` passed: 1064 tests, 20 deselected, one xfail, one
quarantined XPASS, mypy, PEX smokes and nine packaged integrations; log
`/opt/devcapsule-gate/no-docker-workflow-build.log`. Local
reproduction of rc2's failed step, `tests/e2e/test_runtime_image.py` with
`DEVCAPSULE_E2E_BASE_IMAGE` set to the v0.2.12-rc5 digest and the PEX built
from `8d005b3`: one passed in 608 seconds; log
`/opt/devcapsule-gate/rc2-runtime-image-repro.log`. Step timings from the
public jobs API: rc1 runtime-session step 74 s success; rc2 42 s failure;
rc2's component-cache Docker step 71 s success, so Docker itself worked on
that runner.

RC2 tag (2026-09-24): the owner merged the release PR; fetched main
`9e2396d` contains `8d005b3` and `a779295`, zero unintegrated commits.
`scripts/release-protocol.py v0.2.14-rc2` passed; record at
`/opt/devcapsule-gate/rc2-release-protocol.json`. Annotated tag pushed
atomically with the branch; remote tag object `4a02aa31d817`, peeled commit
`a779295d7343158d846df89d2d5da184548bfd1d`. Asset publication is the
workflow's; a watcher downloads and verifies the public assets when they
appear. No matrix or lock change: the default base remains the v0.2.12-rc5
digest pin, which carries no runtime (D-0009) and whose recipe is unchanged.

Local rc2 base (2026-09-24): built `devcapsule-base:0.2.14-rc2-local`, image
`sha256:64c8db54eac0bfbefa019c20777bc486abcad4bc5b0ff420d229f79a5f50718a`,
recipe `ubuntu-24.04@9`, host-network build, root `ubuntu:24.04`, by a
revision-bearing PEX built from the pushed branch head
`8d005b38af9777b7e3314bf3e2910314effef4d2` with `--source-revision` asserted.
The recipe is unchanged since rc1, so the content matches the rc1-local base;
only builder provenance differs. Not pushed to any registry, no lock repin,
no matrix change: the owner's reading of "reference the rc2 base by tag"
(digest pin of a new base named for rc2, or a literal tag reference) and the
merge of the release PR are pending. Log `/opt/devcapsule-gate/rc2-local-base.log`.
A first attempt with the `nox -s pex` local artifact was refused by the
builder for lacking a public source revision, as designed.

Manifest compatibility fix (2026-09-24): focused tests 15 passed; full
`nox -s build` passed with 1064 tests, 20 deselected, one xfail, one
quarantined XPASS, mypy, PEX smokes and nine packaged integrations; log
`/opt/devcapsule-gate/manifest-compat-build.log`. Published v0.2.12 and rc1
executables, checksums verified, exercised against the fixed manifest with
isolated XDG state: 0.2.12 `config list` and `config resolve` exit 0; rc1
`config list` exit 0. Pytest scratch had to move to the overlay: this
capsule's 2 GB `/tmp` overflowed on the first run, and a second run under
the home directory failed only `test_unmountable_staging_fails_loudly`,
which expects an unmounted scratch path; the single test passes in `/tmp`
and on the overlay. No capsule was launched; the effect application from
the reserved name is covered by unit tests until RC2 exists.

RC1 configuration failure intake (2026-09-24): owner could not retain the log.
Original successor inspection showed exit 0 and no launch-context/configuration
mounts. One disposable read-only CLI probe of the exact image reproduced
`config list` and `versions show` failures from /opt and the actual project
mount. Bare `project config` prints help successfully. Evidence lives in the
retained run's `configuration-diagnostics.json`; the bug records exact errors
and producer/reader causes. No IDE restart, host-record edit or source fix.
Earlier recursive inspection PASS did not cover this story. No full source
suite was needed for this documentation-only intake.


Published-RC1 recursive PyCharm launch (2026-09-24): retained run
`0edc6f491291f0d5ffa4e31b0238863b` beneath the persistent-home
`e2e-workspaces/` directory. Clean clone at exact RC1 source `cec7a0c`; launched
with downloaded RC1 bytes, SHA-256
`68c58ec09c1a73e07c3bb1b1f7514341ddddaf645c7fae1ff4ff0763ff6f7689`.
The isolated checkout explicitly selects `devcapsule-base:0.2.14-rc1-local`,
pinned locally to image `sha256:0d9a185ec5a2ac04380e9b5540bae2b212356b8b5d4c0f91c7db320d486a414a`;
the project lock is unchanged. Successor image:
`sha256:bc387eb69b8457f61f016a0a21485302e3fc14bcbbae977e4a1623b8d5544863`.
Container `devcapsule-e2e-0edc6f491291f0d5ffa4e31b0238863b-successor` is running
with host networking; the actual PyCharm JVM is PID 42. Independent
`inspect-successor` passed. As UID 1000, public `devcapsule0` reports published
RC1 and exact runtime bytes, ordinary `devcapsule` is absent, and workflow
installation succeeds in a disposable directory. Evidence in the retained run:
`inspection.json`, `runtime-check.json`, `cli-check.log`, `launch.log`.
Owner received the desktop URL; its token is not committed. Human GUI acceptance
of this exact session is pending; no full recursive Nox suite or final-release
acceptance is inferred. Both this session and the earlier local-source session
remain available. No source changes or new downloads of PyCharm were needed.


Published RC1 and local base (2026-09-24): downloaded the public PEX, checksum
and manifest into `devcapsule-src/dist/rc1-published/`. Verified version
`0.2.14rc1`, mnemonic `v0.2.14-rc1`, source
`cec7a0c2f3467b8cc9d84eca820f35ee869087ec`, and SHA-256
`68c58ec09c1a73e07c3bb1b1f7514341ddddaf645c7fae1ff4ff0763ff6f7689`.
Used those exact bytes to build `devcapsule-base:0.2.14-rc1-local` with
`--network host`, recipe `ubuntu-24.04@9`. Image ID:
`sha256:0d9a185ec5a2ac04380e9b5540bae2b212356b8b5d4c0f91c7db320d486a414a`.
Build reused cached installation layers. Metadata and a disposable offline
container smoke passed: Python/Git/Docker, Node/JDK/Maven, display executables;
no bundled runtime PEX or agent CLI. Base is local only, with no registry push
or project-lock change. Evidence: `dist/rc1-published/local-base-build.json`;
log `/tmp/maintenance-rc1-base-build.log`. No GUI acceptance of this new base
or final-release acceptance is claimed. Source unchanged; no need to rerun
the source gate for this image build. Initial coordination claim hit a transient
SSH rejection; a subsequent claim succeeded. The release branch was not rebased.

RC1 publication trigger (2026-09-24): fetched main is
`c6bea96cfbbb15a428c86bde6924df8ff3db1c15` (PR #136); it contains release
commit `cec7a0c2f3467b8cc9d84eca820f35ee869087ec`, with matching runtime/test
sources. Candidate gate passed: mainline, zero unintegrated commits. Pushed
annotated `v0.2.14-rc1` atomically with the release branch and verified both
remote tag object and peeled commit. Expected package version is `0.2.14rc1`.
The public manifest returned HTTP 404 immediately afterward; publication is
pending, not failed or verified. No GitHub API/UI inspection was attempted.
Existing source/type/packaging and real PyCharm evidence applies; no runtime
code changed since acceptance. The release branch was not rebased.

Owner follow-up (2026-09-24): "Everything works" for the retained recursive
PyCharm session below. The installed-IDE cache gap was confirmed by reading
the acquisition/materialization path; filed with proposed acceptance scenarios,
severity minor, target none. No implementation or new Docker experiment was
performed for that report. Documentation links and whitespace were checked.

Owner-requested recursive PyCharm launch (2026-09-24): clean local clone of
`9cc08686c5f6c9b44a1a132bf81e4befd0ecf641`, retained run
`29fb2abc530735da1ebd625acd991622` beneath
`/home/devcapsule/.local/share/devcapsule/e2e-workspaces/`.
The original checkout's preflight fails on its existing website Git pointer;
the exact-commit clone passes without changing the original or its user edits.
Built a revision-bearing PEX, initialized isolated checkout configuration/state,
and ran `recursive-e2e launch-successor` with the pinned real PyCharm distribution.
Successor `devcapsule-e2e-29fb2abc530735da1ebd625acd991622-successor` remains
running with host networking. Independent `inspect-successor` passed; PyCharm's
JVM is running and the desktop has a `PyCharm User Agreement` window.
As UID 1000, `devcapsule0` reports the exact source revision and identical PEX
SHA-256 `a0e29d237e978d8c6575ccf12541571a1c0f1d9e016e8f3174ae1b1e23efb34b`;
`devcapsule` is absent. Workflow bootstrap by public command created the expected
files in a disposable in-container directory. Owner received the desktop URL;
its session token is deliberately excluded from committed records. Fresh IDE
first-run interaction and owner terminal acceptance remain pending. This was
the actual successor launch/inspection, not a claim that the full recursive
Nox suite or release-candidate campaign passed. No new release tag was published.

Owner-requested enum cleanup (2026-09-24): `RuntimeCommand` now owns the
supported public names. Configuration boundaries construct enum members;
materialization accepts the enum without repeating string-domain checks.
Existing tests pass enum members and assert typed forwarding from the launcher.
Required `nox -s build`: type checks, 1,060 source tests and nine packaged
integrations passed (20 deselected, one xfail and one quarantined XPASS).
The final Git-status step still fails on the existing website Git pointer;
the overall gate remains failed. Log:
`/tmp/maintenance-runtime-command-enum-build.log`. No new Docker/GUI campaign
was needed for this refactor; the prior command-mode evidence remains separate.
The release branch was not synchronized or rebased; its local workflow
difference from main is the already-read dogfooding rule from this repair.

CLI repair and development exception (2026-09-24): 311 focused checks passed;
four real-Docker variants passed for PyCharm/VSCodium and devcapsule/devcapsule0.
Tests invoke the command by name as UID 1000, verify exact runtime identity,
and install workflow files in a disposable project. Development mode permits
an independent development command without a shipped fallback. Three additional
filesystem cases ensure only our inherited shipped link is removed, preserving
a development script or symlink (eight runtime-artifact checks passed).
Full gate log: `/tmp/maintenance-runtime-cli-build-final.log`; final source
checks passed (1,060 tests, 20 deselected, one xfail and one quarantined XPASS),
as did type checks and nine packaged integrations. Final Git status then
failed on the existing `/home/devcapsule/.git-website` pointer; overall gate
remains failed.
No actual IDE-terminal acceptance of the new code or RC1 publication is claimed.
Earlier lowercase-help assertion failure was a harness defect, corrected before
the four Docker passes. The pre-fix Docker test reproduced exit 127 as expected.

Blocker intake (2026-09-24): live read-only Docker inspection and runtime
version/hash checks confirm the missing public CLI; IDE process environment
inspection confirms the URL-opener conditions. Evidence is in the two new bug
records. No runtime or website source was changed. New record links/index and
Git diff whitespace checks passed. Full build source/type/PEX checks and nine
packaged integrations passed, then final Git status failed on the pre-existing
website pointer to `/home/devcapsule/.git-website`; overall gate not passed.
Log: `/tmp/maintenance-rc0-blocker-intake-build.log`.
Mail delivered: `2026-09-24-maintenance-url-opening-triage.md` to
contained-display at `ba6768619aac`; workflow-onboarding item delivered to
workflow-improvements. Both await disposition, not implementation in this checkout.

Host-network validation (2026-09-24): owner confirmed the runner's host-network
session works. Attempt 4 in `dist/rc0-runs/session-7a4dbc068f58/run.json` records
requested `host`, observed Docker network `host`, exit 0, container absent and
PROCESS_CHECKS_PASSED. The owner made host networking the standing local launch
preference; see WORKFLOW-LOCAL.md, Local Launch Networking. Deliberate network
isolation tests retain their declared mode. Release branch was not rebased.

Runner network option: `--network host` or `--network bridge` on launch/resume
maps to `project run --authorize network VALUE` for that invocation only.
Omitting the option uses saved configuration, not the previous override.
Requested override is saved with each attempt; Docker inspection already
records actual network mode. Existing run records remain readable. No new
container was started solely to test argument forwarding. The eight focused
runner tests pass, including both override values and omission behavior.
Full `nox -s build` passed (source tests, type checks, PEX smokes and nine
packaged integrations); log `/tmp/maintenance-rc0-network-runner-build.log`.
The release branch was not rebased; workflow definition is unchanged.

Website run (2026-09-23): published RC0 passed its checksum gate and
launched VSCodium from this capsule through the host Docker daemon. Run directory:
`devcapsule-src/dist/rc0-runs/session-7a4dbc068f58`; container
`rc0-runner-7a4dbc068f58`; tool PTY session `73149` (now finished).
Attempt 1 failed with exit 2 before creating a container: local resolution was
missing. `config resolve` exposed unanswered local choices. Applied the existing
campaign policy to this capsule's website checkout record: pinned base plus
Claude/Antigravity downloads accepted; host network/Docker/sudo/browser/X11
denied. Explicit resolve succeeded; website source/lock were not regenerated.
Attempt 2 reused the canonical Codium image, translated bind sources to host
paths, and reached contained-desktop readiness on host loopback port 52123.
The runner captured a running container, bridge network, read-only root and
non-privileged execution with no monitor errors. Terminal reports VSCodium
startup. Owner subsequently confirmed "This is working"; recorded as an S05
startup observation in run.json, without claiming specific editing/debugging
assertions. Attempt 2 ended at 23:17:56 UTC with launcher exit 0, container
absent and no monitor errors: PROCESS_CHECKS_PASSED. Owner subsequently
confirmed the file/IDE resume checklist; attempt 3 passed
exit/cleanup checks and its S10 human observation is saved. Agent-session
continuation remains untested. Token URL stays in the terminal/chat, not this record.
The launcher warned that this capsule lacks a global Git author identity;
no identity settings were changed. Existing full gate remains applicable:
this slice changed only launch configuration and records, not implementation.

Session runner (2026-09-23): seven focused stdlib tests passed, including
Docker errors versus absence, nonzero launch, no inferred graphical PASS,
configuration preservation, wrong candidate, changed daemon and concurrent
writers. `runner.py cli --run /tmp/rc0-stories-cli-only-20260923` passed S02,
S03 and S17 against downloaded RC0; attempt `evidence/cli-y6r9a2ve`.
No real GUI/container session was launched through the new wrapper.
The full required gate passed (1,046 tests, 18 deselected, one xfail, one
quarantined XPASS, type checks and nine packaged integrations), log
`/tmp/maintenance-rc0-session-runner-build.log`. No runtime code changed.
Fetched main and live coordination were inspected; mail was empty. Workflow
files are unchanged; the release branch was not synchronized or rebased.

Story automation (2026-09-23): `verify-cli.py` passed real terminal base
accept/decline, fixed creator/default-agent/host answers, missing-base refusal
and CLI remedy, prompted/batch semantic equivalence, and nine local-remote
coordination operations checking every path/blob plus exact staged mail bytes.
Saved evidence: [CLI validation](../../releases/v0.2.14/smoke/cli-validation.json).
Every attempt gets its own directory; S17 runs independently of failed init,
while S03 requires S02's choices.json. The first harness expectation incorrectly
rejected explicit denials; its correction and retained failure are documented.
The fixed configuration wrapper passed on fresh/TypeScript/trading/FastAPI
fixtures without stdin or human answers. CLI-only preparation also passed.
The required gate passed: 1,046 tests, 18 deselected, one existing xfail and
one quarantined XPASS, type checks and nine packaged integrations; log
`/tmp/maintenance-rc0-story-contracts-build.log`. No graphical/provider/service
acceptance was inferred. Shell syntax and documentation links were checked. The retained preview/launch
helpers now fail on Docker query errors instead of misreporting absence;
fault checks distinguish daemon error, missing container and present container.

RC0 smoke harness (2026-09-23): shell syntax, complete preparation with the
verified published PEX, exact public sample clones, fresh initialization,
resolution and configuration-wrapper roundtrip passed in isolated XDG state.
Refusal checks covered an existing run directory, invalid case/arguments and
a mismatched candidate checksum before CLI execution. Validation directory:
`/tmp/rc0-smoke-script-validation-20260923` (preparation/configuration only;
not a host-backed launch location). No IDE, service or provider campaign was
run while authoring these scripts; the generated result sheet remains NOT RUN.
The required `nox -s build` passed: 1,046 tests, 18 deselected, one existing
xfail and one quarantined XPASS, mypy and nine packaged checks. Log:
`/tmp/maintenance-rc0-smoke-scripts-build.log`. These are harness/repository
checks, not acceptance of the unrun graphical campaign.

Legacy-command removal: 115 focused checks passed, followed by successful
`nox -s build`: 1,046 tests, 18 deselected, one existing xfail and one
quarantined claim XPASS, mypy over 167 source files, source/PEX smokes and
nine packaged integrations. Log: `/tmp/maintenance-retire-pycharm-run-build.log`.
Direct built-PEX checks reject bare/help/legacy-option invocations, show only
retained utilities in PyCharm help, and create no checkout state. Source tests
also prove no launcher/subprocess call. Validated artifact:
`devcapsule-src/dist/devcapsule-local.pex`. The gate skipped revision-bearing
packaging due to checkout edits; no fresh Docker/GUI run was necessary for
this command removal, and no such acceptance is claimed. Main integration
is verified through PR #133; the next candidate remains pending. The pre-existing local bug-file edit
remains unstaged and is excluded from delivery.

Bug-combing review at `8e7cc21`: fetched main remains `e50b9f1`; PR #117 merge
`d2386bb` is in main and RC0. At that review runtime/test sources matched RC0. A CLI probe with
only the launcher substituted confirms legacy `pycharm run` still passes host
networking without an explicit choice. 243 focused existing checks passed;
the earlier image review passed 45. No Docker or provider acceptance was run
for this review. The release table distinguishes prior evidence from proposed
candidate checks, including the incomplete byte-preservation assertion in the
nested-directory regression. No branch synchronization or runtime change.

RC0's integration gate passed by mainline ancestry with zero missing commits.
Local RC0 PEX and Docker base were built from a disposable exact-tag worktree,
which was removed after the build; this checkout remains on release-0.2.14.
Nine packaged assertions/checks passed: eight in the first run, then the
identity check after using the harness's canonical artifact filename. No code
was changed to satisfy that filename check. Local and downloaded PEX each
passed the networkless/no-Python clean-machine check. The locally built base
retains tag devcapsule-base:0.2.14-rc0-local and is not published to a registry.

Prior full source gate: 1,044 passed, 18 deselected, one existing xfail and one
quarantined XPASS, mypy and packaged checks. RC0 has identical runtime/test
inputs. That gate describes RC0, not the subsequent removal. The old claim-test
xfail remains; the retirement has its own validation below.

GitHub PR/workflow UI operations stay with the owner; neither gh nor SSO is
available here. No credential probes or API operations were attempted. Public
asset downloads verify publication; no credentialed Actions-run inspection is
claimed. No final release or graphical/end-user acceptance is claimed yet.

## Open Threads

December 22 after 0.4.0. The owner reviews the test site and promotes
the verified candidate. The release itself is public. The proposed #127
lock passed the final download checks. Component-catalog owns the three
record conflicts and the test after merging main into its branch.
Keep the launchers for future digest and failure recovery checks. Discard
temporary profiles and session logs. No personal settings were migrated.

Earlier threads follow.

December 22. Awaiting the owner's publication scope and CLI decisions
before final acceptance. The working proposal keeps the Linux x86-64
download, experimental source-built Mac support, existing ARM tool pins
and current CLI syntax. The live feed is unavailable. The notes disclose
it. Verify the linked-cache fix with the next download. A local build is
insufficient. Ignore the minor unknown-command listing for this cycle.

December 21, RC1. The trial UX and release exception are decided.
The owner merges the second propagation into main. Candidate
publication and acceptance remain open. No change to the
development lock, the owner's checkout or earlier tags.

December 21. RC0 published. No licence was accepted or account used.
The owner’s original checkout and PyCharm session stay untouched. Keep
the earlier disposable profile lock intact. The launch probes used
fresh profiles. Keep tokens, launcher logs and personal state out of Git.
The release checklist retains the remaining decisions and checks.
Earlier plans to tag 0.3.1 RC10 are cancelled.

December 17, RC10. Waiting for the owner's integration merge. The tag
must point at the tested release source, one commit before the preflight
record. The clean local launch did not exercise the published executable.
Check the cold Eclipse download and rootless job and IDE with RC10.
The earlier RC9 host validation plan is superseded. The owner's local
IDE changes and untracked files are outside the clean release checkout.

December 16, project setup. The clean launch passed. Host validation remains
open. GitHub CLI is offered by default. Its checkout-specific credentials
remain a developer choice. The running session still uses its older launcher.
The separate Eclipse check must retain the original project lock.

December 16, RC9. Publication and the three-checkout registration check
are complete. Cold Eclipse acquisition and nested-user verification remain
open. The checkout refresh needs launch verification before final publication.
The disposable wrap fixture was removed. The original checkout was untouched.

December 15, RC9. The host-side project configuration refresh blocks final
publication. The selectable Java component remains assigned to component-catalog.
The separate host VS Code PR #65 remains outside this candidate. Temporary
test files and private launcher logs stay local.

December 14, Ubuntu archives. The owner wants a redesign for the release
after 0.3.1. Project management received the work order
`2026-12-14-maintenance-locked-artifact-recovery.md` at coordination
`ee4b437d6f04`. Assignment is pending. Evaluate capturing a snapshot ID
with each pin from signed APT metadata. A single date can miss packages
refreshed separately. Retention and redistribution remain open. Local
download probes, downloaded bytes and preview builds stay out of Git.

December 14, launcher contract. Verified #108 on release-0.3.1 at `2e58ea8f`.
At release acceptance verify a real older base and recursive console and
display behavior. Reconcile the original November 25 bug record with
project management when available here. Follow-ups from Pair Review
are to isolate recursive consent and legacy service recovery for direct
unit tests, tailor recovery text by selection and shorten oversized label
diagnostics. Review logs, scratch and synthetic probe files stay local.

December 14. The [RC8 run](../../releases/v0.3.1/test-runs.json) was diagnostic.
The local launcher restored the original logical path. Tools that resolve
symlinks still see a physical path under `/project-layout`. The owner
accepted that compatibility limit and retired the issue.
No test capsule remains. The existing platform lock edit, `issues.md` and
`spike-test` predate this task and remain untouched.

RC4 publication and the SDK verification are complete. Final acceptance remains open. The unmerged host IDE PR was outside the tested revision. Diagnostic logs remain local. The bug and test-run record preserve the two failure points. The previous requests to merge #56 and #57 below are historical.

Graphviz review follow-ups: consider a public operation for ancillary stages
and environment when another build component needs it; clarify migrated matrix
test docstrings; reconsider the unreachable non-file recipe-input refusal then.
These are optional cleanups, not new delivery requirements. No product choice
is pending for Graphviz. Both merged and native validation passed; owner merge
of PR56 is next.
Review scratch and private event logs are deliberately not committed.

Awaiting the owner: merge accepted PR57; no test-disposition question remains.
Accepting group 0 and integration migration were authorized. Graphviz PR56 is independently
ready for owner review and merge after the Claude review and CI correction. Weighed: supplying a positive fixture group would hide a
real unsupported assumption, so it was rejected. The old dry-run runtime
identity guard remains outside this Docker-group fix; the working successor
launcher has its separate rootless support. Deliberately not preserved: scratch
probes and raw transcripts. Preserve both user configuration edits.



Owner returned this checkout to maintenance on 2026-11-17, explicitly requesting
`ws-maintenance/cli-syntax` from the presentations branch. The work order and all
final decisions are preserved. No questionnaire remains pending; no CLI code
has changed. The three presentations notices are acknowledged, with automatic
setup superseding older installation guidance. RC4 and final acceptance remain
pending; no tag or release operation is implied by the branch setup.

Current, 2026-11-17 (supersedes stale release/PR claims below): rc3 is published
and download-verified; PRs #43, #48 and #49 are merged. The preservation exception was
authorized and main's version/documents verified. Four 0.3.1 bug records
remain unresolved, including the blocking host-side project-configuration
refresh. The release overview owns the tally, two outstanding release rulings
and acceptance/publication tasks. All 18 PM intake answers are recorded; no
questionnaire remains. Scratch logs are reproducible and are not acceptance
of an E2E campaign; no credentials or tokened links are saved.

- Blocking for 0.3.1, filed and closed 2026-11-15 (PR #38 merged into
  `release-0.3.1` at `2a3d6f61`): when `docker info` reports
- Website raw gitlink in GitHub Actions, 2026-11-16 (`ws-maintenance/website-gitlink-actions`
  -> `release-0.3.1`): `.github/workflows/tests.yml` (`docs-build`) and
  `.github/workflows/website.yml` (`build` and `candidate`) now materialize
  `website` at `HEAD:website` over HTTPS without requiring a `.gitmodules`
  entry, initialize nested submodules inside `website` recursively, and update
  any declared sibling submodules in `.gitmodules`. Verified by
  `tests/integration/test_ci_workflow.py` (`70 passed`), `mypy` (`344` files),
  `validate_unittests_follow_conventions.py` (`0` breaches), `nox -s smoke pex
  docs-contract webconsole`, `npm --prefix website test` (`23 passed`), and
  `3,264` passing unit tests (`2` pre-existing `gid=0` legacy failures in
  `test_recursive_orchestrator.py` inside this rootless-Docker `0:0` capsule).
  The local `website` checkout at `c57a50c9` stays untouched in the working
  tree. Awaiting the human: open and merge the pull request into
  `release-0.3.1` (`gh` CLI is absent in this capsule), then re-run or merge
  PR #40 (`release-0.3.1-tmp4gitlink`).
- Intake item `2026-11-10-project-management-console-video-does-not-play-from-files.md`
  is acknowledged on 2026-11-16. Pull request #35 (`6ff6bf18`) committed
  [the bug record](../../bugs/devcapsule/2026-11-10-console-video-opened-from-files-does-not-play.md)
  with `status: fixed` and `target: 0.3.1`. Browser verification closes it.
- Blocking for 0.3.1, fixed on `ws-maintenance/0.3.1-rootless-docker` 2026-11-15
  (host rootless validation pending): when `docker info` reports
  `Security Options: rootless`, entry layers pass `uid=0, gid=0, user="root"`
  to `project_runtime_plan()` and `rootless_docker=True` to `PycharmRunOptions`
  (`--user 0:0`, `IDE_UID=0`, `IDE_GID=0`, `IDE_USER=root`, skipping redundant
  `gosu 0:0` and same-owner `chown` under `--cap-drop ALL`). All changes gate on
  `rootless_docker` so non-rootless behavior stays unchanged. Owner verified
  `devcapsule-local.pex` (`a1a54eba`, SHA-256 `7921e3bb…`) on the rootless
  Docker installation. Record:
  [the 2026-11-15 bug](../../bugs/devcapsule/2026-11-15-in-capsule-devcapsule-fails-on-mounted-settings-and-pex-cache.md).
- Blocking for 0.3.1, owner's rating of 2026-11-13: this repository's own
  `.devcapsule` is committed in its pre-0.3 form, a schema-1 manifest and a
  lock from `embedded-28`. A refreshed pair is committed before the release
  ships; the refresh runs on the host with the release's launcher. Record:
  [the 2026-11-13 bug](../../bugs/devcapsule/2026-11-13-repository-project-configuration-predates-0.3.md).
- Owner ruling, 2026-11-12: compatibility with 0.2.14, 0.2.15 and earlier
  may be dropped. The compatibility promise to users needs a defined story
  and a packaging, targeted for after 0.3.1; not started. Sent to
  project-management the same day as
  `2026-11-12-maintenance-compatibility-promise-story-and-packaging.md`,
  coordination `d615b0a1ff41`; routing is theirs. Until then the pre-0.3 captures and
  their tests stand without being a promise. Recorded in
  [the 2026-10-18 record](../../bugs/devcapsule/2026-10-18-no-test-proves-old-projects-launch-with-new-releases.md).
- Paused for owner travel on 2026-10-31. No work continues during the break.
- On return, confirm the first 0.3.1 slice; release-independent test fixtures
  are proposed. The nine documentation proposals still need item-level
  decisions with project-management; C17 belongs to workflow-improvements.
- No unresolved 0.3.0 release operation remains. Final artifacts, accepted
  source and production website provenance are preserved in release records.
- Scratch caches and raw logs are reproducible and not required to resume.
  Credentials, tokened links and deleted console decision state are deliberately
  not preserved in Git. All consequential decisions are in normal records.


- Final 0.3.0 and its production website are published and independently
  verified. The owner promotion handoff is complete; no release action remains.
- Maintenance now selects ws-maintenance/0.3.1-preparation from main 31d44fa4.
  Scope candidates and outstanding item-level decisions are listed above.
  No implementation slice is underway; the fixture bug is proposed first.
- Final verification/status changes remain on this new branch for the next
  deliverable; coordination carries live routing. No records-only PR.
- Preserve the accepted source, final/candidate tags, final manifest and
  verification facts. Scratch downloads/logs can be reproduced. Credentials,
  tokened links and obsolete console decision state are not durable records.

Earlier threads below are historical and superseded by the current state:

- RC9 is published from release 475427da and integrated through #331 at
  main 4b59b10d. Eight downloaded E2E checks and the shared-browser regression
  pass; the cookie bug is closed. Owner final acceptance remains pending.
- Post-tag evidence/closure records are committed locally on release-0.3.0,
  with live status published on coordination; carry them in the acceptance
  integration. The tag and remote release source remain at 475427da.
- docs-0.3.0 at 7a813b80 matches the release docs tree. Main retains its
  development metadata; do not undo the approved #331 resolution.
- Raw launcher logs, credentials and tokened URLs are deliberately excluded
  from durable evidence. Sanitized facts, screenshots and cleanup survive.
- Downloaded-candidate provider/tool actions, JetBrains editor acceptance and
  the remaining release obligations are not replaced by startup checks.
- The owner must configure ci-gate as required if enforcement is desired;
  main's live rules currently require no status check.
- The approved #317 correction is merged on main at ce08ebad; preserve main's
  0.3.1.dev0 metadata and absence of the release-only docs source override.
- Scratch download/setup attempts are not durable project records. The
  artifact digests, successful probe, screenshots/facts and validation limits
  are retained in the RC9 evidence ledger; caches and built PEX remain local.

- CI Pair Review #314 settled without a revision round. Reviewer proposals
  not implemented: migrate paths-filter v3 to v4 (Node 20 produces a hosted
  deprecation warning), and replace repository-file fixtures in release-doc
  tests so more docs changes can skip Python. These are future maintenance
  choices, not new 0.3.0 requirements or blockers to this approved scope.

- CI slice 2026-10-30: implementation and Pair Review are complete. Next:
  PR #312 is merged at `9eb500da`; the owner adds required `ci-gate` once
  the workflow is available on each intended integration branch; then
  follow normal release propagation to main. No coverage threshold or
  parallelism decision remains open for 0.3.0. Temporary probe PRs must
  remain closed without merge. Scratch logs are not canonical records;
  durable outcomes and GUI evidence are retained in the acceptance record.

- Explicit IDE requirement override, 2026-10-29:
  [PR #304](https://github.com/ccozianu/devcapsule/pull/304)
  (`ws-maintenance/0.3.0-ide-override` -> `release-0.3.0`) is open with
  its judgments and validation. On the owner's word the same day, `main`
  was merged into `release-0.3.0` at `15d8f9df` (34 files, the version
  files kept at 0.3.0, gate passed: mypy 261 files, 2,544 unit tests, 17
  packaging tests, 357 console tests) and the slice branch synchronized
  with it at `db11e8f1`, then again at `2391705c` after the merge had
  dropped the release-only `source-version` line of `docs/versions.yaml`,
  restored on the release branch at `da253875`. The owner then asked for
  the review-partner loop with Codex, `gpt-6-astra` at high effort, run
  detached in `/home/devcapsule/worktrees/ide-override-review` with
  [the brief](evidence/2026-10-29-ide-override/review-brief.md), the first
  loop on Codex's `exec --json` event stream. Its
  [PR #306](https://github.com/ccozianu/devcapsule/pull/306) (PR304.1,
  `6dd56fee`) was accepted without a round and merged at `3bfb3a16`: the
  software-approval offer now follows the IDE request check, a forced
  launch reviews its requested environment instead of the saved one (so
  the advertised override works for a saved IDE that already conflicts
  with a later requirement), the optional-download recovery and the
  local-base minimum guards use the launch policy; 15 tests. One proposal
  not implemented: an old v0.2.11 lock keeps PyCharm beside Codium on an
  ordinary override, the unfiltered legacy-lock path of `usable_lock`,
  which predates this slice; filed as
  [a bug](../../bugs/devcapsule/2026-10-29-legacy-lock-keeps-the-replaced-ide.md).
  The post-merge gate passed on `3bfb3a16` and the owner merged PR #304
  at `cfa45937` on 2026-10-30; the records of the loop, the bug and the
  restored D-0016 sentence follow in a records pull request.
- The review branch rule: [PR #305](https://github.com/ccozianu/devcapsule/pull/305)
  adds to topic 9.11 that the loop runs only on the human's request or as
  the local file's default; merged by the owner at `a1e3b0b2`.
- Settled 2026-10-29: `--save` with `--force` stays refused, by the
  owner's ruling. Awaiting the owner: whether any other policy check gets
  the same explicit escape; the review-partner loop runs only on request
  (PR #305), so no review is pending for PR #304 unless the owner asks.
- Weighed and unresolved: a forced launch's resolution on disk makes
  `images build` and the recursive successor ask for a plain `run` until
  the next launch; accepted as honest. The `config show` listing of the
  checkout never shows a departure, by design.
- Not run: the known-good record path of a successful forced launch on a
  real capsule, since the smoke stops its sessions with `docker stop`; the
  unit test covers it.
- External state preserved: the implementation worktree
  `/home/devcapsule/worktrees/ide-override`; the raw smoke evidence under
  its `devcapsule-src/dist/e2e-evidence/ide-smoke/`, removable; the gate
  scratch `/opt/devcapsule-gate/pytest-ide-override`.

- VS Code slice, 2026-10-28:
  [PR #301](https://github.com/ccozianu/devcapsule/pull/301)
  (`ws-maintenance/0.3.0-vscode` -> `release-0.3.0`) awaits the owner's
  merge; the review [PR #302](https://github.com/ccozianu/devcapsule/pull/302)
  is accepted without a round and merged at `241e7b10`.
- Awaiting the owner: the `vscode-ide` capability beside the provider form
  (judgment 1 of PR #301); whether the generic half of the relay rule goes
  to the definition, topic 9.11, through project-management.
- Weighed and unresolved, from PR #302 (PR301.1): the denial remediation
  text in `configuration/authorization.py` names a raw TOML key instead of
  `project config authorize vscode-download true`; `config recommend
  frontend-ide none` leaves a hand-written `codium = "vscode"` alias in
  place. Both predate the slice.
- Not run: a relaunch or persistence check of VS Code's user data and
  extensions; the recursive dogfood lifecycle session, which exercises the
  PyCharm dogfood lock and not VS Code.
- External state preserved: the implementation worktree
  `/home/devcapsule/worktrees/vscode-ide` on `ws-maintenance/0.3.0-vscode`;
  the temporary clone `/home/devcapsule/worktrees/vscode-e2e-tmp` with the
  raw smoke evidence under `devcapsule-src/dist/e2e-evidence/ide-smoke/`,
  removable; the recording also at `~/e2e-videos/`; the review worktree
  `/home/devcapsule/worktrees/maintenance-review` on
  `ws-maintenance/0.3.0-vscode-review`, reusable by a reset; the primary
  mount `/workspace/301e4208ef81-ChatGPT_Codex` untouched on
  `ws-maintenance/e2e_videos-2`.
- Deliberately not preserved: the session scratchpad with the Antigravity
  log and the gate scratch under `/opt/devcapsule-gate`, on the overlay.

- Diagnostics snapshot and export slice, 2026-10-27:
  [PR #293](https://github.com/ccozianu/devcapsule/pull/293)
  (`ws-maintenance/0.3.0-diagnostics-snapshot` -> `release-0.3.0`) awaits the
  owner's merge. Codex (`gpt-6-astra`) review
  [PR #295](https://github.com/ccozianu/devcapsule/pull/295) (`c190d1cf`) is
  accepted without a round and merged at `5cc52392`.
- Weighed and unresolved, from PR #295 (PR293.1):
  1. Overall runtime-probe deadline budget preserving partial results if
     several 2 s probes time out sequentially inside the 5 s `docker exec` cap.
  2. Separate cgroup v2 schema representation for `"max"` (unlimited) vs.
     unreadable limit files (both currently `null`).
  3. Automatic browser-side DevTools capture (outside this slice per
     Deliverable 5).
- External state preserved: implementation worktree
  `/home/devcapsule/worktrees/diagnostics-snapshot` on
  `ws-maintenance/0.3.0-diagnostics-snapshot`; primary mount
  `/workspace/301e4208ef81-ChatGPT_Codex` left untouched on
  `ws-maintenance/e2e_videos-2` with its pre-existing `.devcapsule/` and
  `.idea/` edits; local `main` fast-forwarded to `origin/main` (`8afa5f6d`).
- Deliberately not preserved: review worktree
  `/home/devcapsule/worktrees/maintenance-review` and local branch
  `ws-maintenance/0.3.0-diagnostics-snapshot-review` (removed after merging
  PR #295); temporary gate/pytest directories under `/opt/devcapsule-gate/`.

- Saved Docker arguments slice, 2026-10-23: PR #253 targets `release-0.3.0`;
  only the human merges it. Reviews #254 and #255 are accepted and merged
  into the slice; #255 took two revision rounds. No real credentials, full
  IDE launch or GPU execution were used. General options persist literally;
  env conveniences and masking have the documented supported-spelling and
  ambiguity boundaries. No unanswered product choice blocks this PR.
  Original e2e_videos checkout IDE changes were deliberately left alone.
  The implementation checkout remains at /home/devcapsule/worktrees/checkout-env;
  the clean review checkout and merged local review branch were removed.
  Resume by verifying PR #253 and the release tip before further work.

- Paused 2026-10-22 evening by the owner. Nothing is uncommitted; the
  checkout sits on `release-0.3.0` at the published tip; the claim is
  released. The other checkout's sessions write their entries on `main`;
  this one's on the release branch; both met in the second synchronization.
- Done 2026-10-22: PR #249 merged; rc2 tagged, published, verified; the
  lock regenerated and proven by the recursive launch.
- Done 2026-10-23: the owner verified the terminal summary and Ctrl+C on
  rc2; both C10 records closed. PR #250 and PR #253 merged by the owner.
- Awaiting the human: the go for the schema-version slice; the network
  node's check on rc2 on a fresh project; the wording of Release Policy 8
  for the one version commit on the throwaway copy; the eleven user-docs
  decisions; the word on the manifest-rewrite finding; provider acceptance
  of the new agent pins on a downloaded candidate, which needs the lock in
  a candidate, rc3.
- On resumption, after the merge: fetch and confirm the release tip
  `e5b5a8b` is an ancestor of `main`; `git tag -a v0.3.0-rc2 e5b5a8b -m
  'DevCapsule 0.3.0 candidate 2'`; from a detached checkout of the tag,
  `scripts/release-protocol.py v0.3.0-rc2 --output
  /opt/devcapsule-gate/rc2-release-protocol.json`, expecting `mainline`;
  `git push --atomic origin release-0.3.0 v0.3.0-rc2`; the backend run;
  download the three assets into `~/.cache/devcapsule-releases/v0.3.0-rc2`,
  verify the checksum and the version; record rc2 in the overview and the
  table above, and the changelog's candidate-2 date. Then the owner's
  dogfooding of the terminal and Ctrl+C on the download, and the three
  records' verification on it.
- Then the slices: C17's local half, this project's operating instructions
  in `WORKFLOW-LOCAL.md`; forced configuration and the diagnostics snapshot
  for rc3; image cleanup after the owner's design review, and C20, for rc4.
- Weighed and unresolved, from PR244.1: the supervisor's blocked SIGINT
  during a readiness wait; the 250 ms absorption of a second Ctrl+C.
- Weighed and unresolved, from PR250.1: a stored consent cannot prove the
  terms it was given for; for the consent slice of D-0011.
- Filed for V1 at the owner's direction: the session logs' Python data
  path, [the record](../../bugs/devcapsule/2026-10-22-child-output-is-processed-in-python-on-the-data-path.md).
- External state that outlives the session: the review worktree
  `~/worktrees/maintenance-review` on
  `ws-maintenance/0.3.0-first-session-summary-review`, reusable for the
  next loop by a reset; the gate scratch under `/opt/devcapsule-gate`, on
  the overlay, gone at the next restart; the e2e evidence under
  `devcapsule-src/dist/e2e-evidence/ide-smoke/`; the local branch
  `4PR-3-release-0.3.0`, deleted by the merge on the remote and to be
  deleted locally.
- Deliberately not preserved: the session scratchpad with the Codex and
  Antigravity logs; the briefs are committed under `evidence/`.
- Paused 2026-10-22 on `ws-maintenance/e2e_videos-2` after completing the
  Claude Fable 5.1 review-partner loop ([PR #241](https://github.com/ccozianu/devcapsule/pull/241))
  for [PR #236](https://github.com/ccozianu/devcapsule/pull/236).
- Awaiting the human: review and merge [PR #236](https://github.com/ccozianu/devcapsule/pull/236)
  (`ws-maintenance/4PR-e2e_videos-2` into `main`).
- Weighed and unresolved, from PR #241 (PR236.1):
  1. Transcoding PNG frames to JPEG with Pillow in the parent process instead of
     an in-page `<canvas>`, reducing browser round-trips and decoupling WebM
     encoding from a live Playwright page.
  2. Passing `-framerate` instead of `-r` before `-i pipe:0` for `ffmpeg`'s
     `image2pipe` input.
  3. Adding a dedicated `nox` session wrapper for `tests.e2e.scenario_recorder`
     (`serve`, `ctl`, `replay`) so operators do not need `PYTHONPATH=src:.`.
- Deliberately not preserved: the review worktree
  `/home/devcapsule/worktrees/maintenance-review` and its branch
  `ws-maintenance/4PR-e2e_videos-2-review` (removed after merging PR #241);
  gate and review logs under `/opt/devcapsule-gate/` and the session scratchpad.
- Resumed 2026-10-21 under rc1; the re-verification of the 2026-10-19
  threads is in Current State. Two checkouts work this workstream; the
  second one's session published this file from `main`'s copy with the
  rc0 state line. Open with the owner: which checkout publishes the
  status file while both are on maintenance; this one, the release
  checkout, is the recommendation.
- Closed 2026-10-21: the console-link record, on the owner's verification.
- Done 2026-10-22: PR #240 merged into `release-0.3.0` at `6ebadf2`, PR #243
  into `main`; the network node is on the release branch for rc2. Next:
  C10, its details to the owner first.
- Awaiting the human: PR #244 into `release-0.3.0`, C10, with its review
  merged after one round; then the word for rc2.
- Weighed and unresolved, from PR244.1: the supervisor's blocked SIGINT
  during a readiness wait; the 250 ms absorption of a second Ctrl+C.
- To record on `main`: the Antigravity invocation form proven on
  2026-10-22, the model flag before `-p` and the brief on standard input
  behind a one-line instruction, in the developer document.
- Done 2026-10-22: PR #237, #238 and #239 merged to `main`; the
  scratch-mount item mailed to `project-management`.
- Weighed: Version Scheme rule 4, `main` reopening at the cut, has no
  companion paragraph in the humane file; left out of PR #237 unless the
  owner adds it.
- On resumption, re-verify before trusting: which launcher started the
  capsule (`devcapsule0 version`), whether the shared lock changed on disk
  (the owner may run the lock command on the host before relaunching; if
  so, commit the written lock on the release branch and rerun the gate),
  and whether this checkout was given the local recipe-11 base.
- Next slices in the recommended order: the universal `network` node,
  then C10 with its two records filed first, forced configuration, the
  diagnostics snapshot, image cleanup after the design review, C20 last.
  The local Docker proofs against the rc1 download when the host daemon
  is free.
- Deliberately not preserved: the rc0 and rc1 downloads under
  `~/.cache/devcapsule-releases/`, regenerable from the public releases;
  the gate logs under `/opt/devcapsule-gate/`; the smoke scratch of the
  agent freshness attempt in the session scratchpad.
- Closed 2026-10-18, twice: PR #228 carried the release version onto
  `main`; the owner then changed the protocol, and PR #229 reopens `main`
  at 0.3.1.dev0 at the cut, ahead of every candidate.
- Closed 2026-10-18 by the owner: delete-on-merge stays; the release
  branch merges into `main` through a throwaway copy, *Release Policy* 8.
- Awaiting the human, with the version question: whether the manifest's
  release-branch line (`source-version` on `devel`) is acceptable until the
  contract or its check gains a release-branch rule, mailed to
  project-management on 2026-10-18.
- At the owner's convenience: the one host command in PR #224 that
  regenerates the shared lock, so this checkout runs the new agents; it no
  longer gates anything.
- The local branch `ws-maintenance/release-0.3.0`, the previous session's
  parking spot at the merge of PR #222, has no commits of its own and is
  not on the remote; left for the owner to delete.
- Weighed: the C10 bug records are not filed; the C10 slice files them
  first, as the work order says.
- External state that outlives the session, all removable now that the
  PRs are merged: review worktrees `~/worktrees/maintenance-review` and
  `~/worktrees/maintenance-review-pr2`; the acceptance clone and venv under
  `~/.local/share/devcapsule/e2e-workspaces/logs-accept`; local images
  `devcapsule-base-e2e:v0.2.16.dev0-local-linux-x86_64-36bef9f1e151` and
  `devcapsule-local-codium:60ed46caf1a3e8897e5d`.

Threads of the 2026-10-12 pause, decided or overtaken on 2026-10-18 where
marked:

- Decided 2026-10-18: two items from project-management taken on
  2026-10-12, `2026-10-11-project-management-bootstrap-target-09.md` and
  `2026-10-11-project-management-pre-rc-sequence.md`, in the intake; decide
  them first on resumption, they are not forwardable.
- Done: PR #207 and PR #209 are merged (2026-10-11, and #216 on 2026-10-15).
- External state that outlives the session: review worktrees
  `~/worktrees/maintenance-review` and `~/worktrees/maintenance-review-pr2`;
  the acceptance clone and venv under
  `~/.local/share/devcapsule/e2e-workspaces/logs-accept`; local images
  `devcapsule-base-e2e:v0.2.16.dev0-local-linux-x86_64-36bef9f1e151` and
  `devcapsule-local-codium:60ed46caf1a3e8897e5d`. All removable once the
  PRs are merged.
- Weighed and unresolved, from PR1.1: the supervisor's `preexec_fn` runs
  with tee threads alive, which Python documents as unsafe; a helper that
  sets the mask and execs would remove it. Not changed, no failure seen.
- Weighed and unresolved, from PR2.3: an atomic replacement of the live
  path for readers that follow it across a rotation; a drain policy for a
  compression that outlasts the supervisor's 0.5 s allowance at shutdown.
  Neither changes the contract; both are candidates for the next slice.
- Weighed and unresolved: the budget knob is an environment variable; a
  configuration node would be durable but touches the guarded vocabulary.
  Xvnc at status level rather than errors only.
- Weighed and unresolved: the C10 first-session bug records are not on
  `main`. The diagnostics slice takes the Ctrl+C result into its scope
  unless project-management files them first.
- Deliberately not preserved: the review worktree of
  `pr172-correctness`; the web console caches under
  `devcapsule-webconsole/`, which `.gitignore` covers.
- The original checkout's website pointer stays untouched. SSH through
  `ssh.github.com:443` worked when port 22 timed out on 2026-10-08.

Earlier threads follow; read against the state above.

- Resumed 2026-10-05; main merged in at `242e13e` (fast-forward). Decisions
  (1) to (3) are taken: ecosystem bootstrap stays a bug, target 0.3.0,
  last on the plate; the recursive successor record goes by option D, the
  fresh-workspace test, with the general rule in the e2e doc; the
  installed-IDE reuse and reaping design is in the next release, which
  the owner named 0.3.0 (mail to project-management sent); (5) the
  host-network run-once item is a bug by the owner's ruling, `network`
  becomes a universal node, filed and dispositioned. (4), the in-capsule
  project-command fix, stands as decided on 2026-10-01; restated on
  2026-10-05 without objection. The triage is complete. The three
  component-catalog items are dispositioned (packaging patch applied and
  green; the conservative-writers correction is the requirement under
  *Current State*, with the owner's `resolve --force` and `run
  --force-config` addition, mailed to project-management). Next: the
  owner confirms the plate's order; no implementation has started.
- Intake item, host-network run-once launch rejected (superseded 2026-10-05
  by the bug record; kept as the trail): component-catalog's
  diagnosis is incomplete. `_RUN_ONCE_AUTHORIZATIONS` includes `network` on
  `main` and here; the node exists only on projects whose manifest
  recommends `host.network.mode` (`authorization_declarations` builds it
  from `CURATED_HOST_RECOMMENDATIONS`, and `WORKSTATION_CAPABILITY_DEFAULTS`
  deliberately omits it because raw `--network` was the run-once form,
  which run help now refuses). This repository recommends it, so the
  WORKFLOW-LOCAL command works here; the smoke's fresh project does not.
  Product choice for the owner: make network a universal authorization node,
  or amend WORKFLOW-LOCAL to say the command presupposes the recommendation
  (recommended). Owner ruled 2026-10-05: universal node; it is a bug.
- The claim on the triage slice was released at this pause.

- Final 0.2.15 publication and download verification are complete.
- PR #149 is merged and verified; main is reopened at 0.2.16.dev0.
  Await owner dogfooding feedback on released 0.2.15; no new scope is inferred.
  User-facing release notes are prepared in the release overview; GitHub's
  final release body currently contains its generated changelog link.
- Project-management receives final identity/acceptance and reopening state;
  0.2.16 scope decisions remain with that workstream and the owner.
- New source and records branch: `ws-maintenance/post-0.2.15`. The release
  records exception has ended; publish from this branch going forward.
- Final downloads: `/home/devcapsule/.cache/devcapsule-releases/v0.2.15`;
  gate `/tmp/0215-final-gate.json`; verifier `/tmp/0215-verify-final.py`.
  RC1 downloaded proofs and private fixtures remain alongside. Scratch
  evidence is regenerable; no credentials/tokens or session transcript in Git.
- Use `TMPDIR=/opt/d215` for gates. Do not infer release identity from local
  mainline dist builds. Retain published release/candidate tags unchanged.

Earlier open-thread history (read against the current scope above):

- Pause of 2026-09-26. Merged to `main` today: the base-contract slice
  (consent bound to the image, bases named by `family@recipe`, compatibility
  report), the `devcapsule.images` package, and the design-experiment work
  order. Awaiting the owner: yes or no on the named-build-context fix for
  the 4.8 GB rebuild transfer; the GitHub release body for `v0.2.14`.
  Awaiting project-management: 0.2.15 registration and scope, the
  release-notes artifact, the mycodespace note and checkout naming. Still
  open from the design note: the base as a version-set member, registry tags
  by contract and date. The `ws-user-docs/first-session` branch carries the
  mycodespace design note and needs its own PR to reach `main`.

- Pause of 2026-09-25, after 0.2.14 shipped and the close-out cleanup.
  Awaiting the owner: the PR from `ws-maintenance/post-0.2.14` (registry
  rows, 0.2.15.dev0, close-out records); the GitHub release body for
  `v0.2.14`, notes text in the release overview; option A or B for the
  `v0.2.12` mnemonic; yes or no on the named-build-context fix. Awaiting
  project-management: registration and scope of 0.2.15 (mail of
  2026-09-25), adoption of the mycodespace note and the checkout-naming
  default (mail of 2026-09-25). Awaiting workflow-improvements: the four
  workflow gaps (mail of 2026-09-25). Deliberately not preserved: the
  scratch builds and downloaded candidates under `/opt/devcapsule-gate`,
  which are regenerable from the public releases.

- Owner's rc3 test, 2026-09-24, produced three findings, all recorded and
  now dispositioned: the trailer is fixed by the list/show split (RC4); the
  acquisition decision stays required with a named release-notes exception;
  the checkout naming is not a bug. Earlier text of this thread follows:
  the launcher change rebuilt the formation with a 4.28 GB context transfer
  and 39 retained images at 266 GB (added to the installed-IDE reuse bug);
  `config list` advises resolve on a fresh resolution (new minor bug, fix
  proposed); and an untouched 0.2.12 checkout now owes a required
  antigravity-download decision (new bug under R-COMPAT-001, disposition
  needed: restore 0.2.12 behavior or name the exception in the notes).
  The rc3 launch worked and the owner confirmed `devcapsule0` on the PATH in
  the capsule: the runtime-CLI blocker is closed as verified on rc3. From
  `/opt` the configuration inspection still fails; from the project mount it
  works, so only the discovery fallback (cause 2) affects ordinary launches.

- RC2 is required: rc1 accepts the fixed manifest but applies the
  `devcapsule0` exception only from the attribute, so dogfood sessions
  launched with rc1 on the fixed manifest get the normal `devcapsule` name
  until RC2. Existing running capsules are unaffected.
- The owner's host executable was not identified; the reported message can
  only come from 0.2.12 or rc0. Ask for `devcapsule version` when closing.
- The guard test pins `docker.memory-limit` as the released vocabulary; move
  it to include `devcapsule.command-name` when 0.2.14 final ships.
- The website checkout in this capsule has an embedded `.git` directory
  since 2026-09-23; the other checkout's pointer repair did not hold, as the
  owner's `git status` failure shows. Not repaired from here.

- RC1 runtime-configuration inspection bug needs component-upgrades triage;
  owner expects read-only inspection from /opt as well as the project root.
  Mail delivered at `dc91dbc8e484`; acknowledgement and repair remain pending.
- Run `0edc6f491291f0d5ffa4e31b0238863b` subsequently exited normally (code 0);
  earlier retained-running notes below are historical. No restart was attempted.

- Published RC1 plus the newly built local base is running in retained recursive
  run `0edc6f491291f0d5ffa4e31b0238863b`; agent checks passed, owner GUI acceptance
  pending. Keep it running for the owner; do not stop the earlier session either.

- Recursive PyCharm successor run `29fb2abc530735da1ebd625acd991622` is deliberately
  retained for the owner; see validation above. Do not stop or remove it merely
  because this agent turn finishes. Owner subsequently confirmed everything works.
- The runtime CLI blocker is fixed in source, awaiting main integration and
  exact-RC1 validation; public assets now verified and PR #136 is merged. Owner accepted
  the local PyCharm/devcapsule0 session; exact-candidate validation remains.
  Existing running capsules retain their original commands until relaunched.
- URL-opening triage and workflow-onboarding work item are handed to their
  owners through coordination mail. Their acknowledgement remains pending.
- The local workflow change reported by brief is our owner-directed host-network
  rule, already read; the release branch was not synchronized or rebased.
- Website Git pointer repaired locally on 2026-09-24 after the owner reported
  plain `git status` failing. Replaced missing `/home/devcapsule/.git-website`
  with relative `../.git/modules/website`; the existing metadata HEAD matches
  the parent's pinned commit `78b7b7f`. Original pointer saved at
  `.git/codex-website-git-pointer.before`. Plain parent/submodule status now
  works; website status and staged/unstaged binary diffs are unchanged.
  No source, index or ref was reset. The earlier policy-only full build passed
  source/type/PEX checks and nine packaged integrations before failing at this
  status operation; log `/tmp/maintenance-host-network-policy-build.log`.
  That historical full gate was not rerun for this local metadata repair.
- Exact RC0 website startup and file/IDE resume now have owner confirmation.
  Do not extend that evidence to unperformed edit/debug or agent tasks.
- Website runner attempts 2/3 are complete: owner confirmed startup and
  file/IDE resume; automatic exit/cleanup checks passed. Agent continuation
  and detailed edit/debug assertions still need execution. Website submodule
  changes belong to the owner and were untouched.
- Owner rejected the earlier manual-heavy campaign. Stories now govern the
  work; do not describe all 21 as automated. Implement remaining machine steps;
  desktop-control tooling is absent here. No provider/GUI acceptance is claimed.
- A pre-existing single `c` insertion in the smoke README remains in the working
  tree and is excluded from the rewritten document's commit, like the earlier
  unrelated bug-file edit. Its intent was not inferred.

- Legacy launch capabilities now have an owner-directed V1 gate: decide what
  is already covered, migrate selected capabilities, design an image-oriented
  mode only if justified, or explicitly drop them. The work order preserves
  the findings; project-management owns scheduling and ledger registration.
- Owner review of the 13 remaining bug dispositions remains; the full rationale
  and grouped acceptance observations are in the release bug table. Review
  project-launch old-base/X11 scope before closure of the display exposure record;
  distinguish repaired formation boot behavior from remaining image cleanup.
- A pre-existing local edit in the legacy-network bug removes one word and
  leaves trailing whitespace. It was preserved verbatim and excluded from
  all agent commits. Agent-authored retirement notes in that same file are
  staged separately from the pre-existing edit.
- Image composition redesign is deferred beyond 0.2.14 unless the confirmed
  multiline-rendering defect recurs during the release E2E campaign; preserve
  its documented-contract and unit-testing scope when scheduling the work.
- RC0 is published; end-user acceptance and selected further bug dispositions remain.
- Project-management coordinates renames after 0.2.14 publication, before
  substantive next-release work. This no longer holds 0.2.14 candidates.
- Workflow-improvements owns the claim-test design repair and generic release
  propagation rule revision; the local owner exception already governs here.
- Preserve retired-outbox follow-up, configuration contracts/coverage limits,
  and historical host/blog acceptance gaps; no unrelated cleanup was done.
- The pre-existing Codium delimiter edit remains saved at
  `.git/codex-preserved-codium-sudo-edit.patch`; its intent was never inferred.
  The canonical bug record now records retirement, so review before applying it.
- No transcript/session record was requested; canonical decisions live in the
  release documents and bug records.

## Workstream Document Index

- [Components: our promise to the developer, and what stands behind it](2026-12-09-decision-components-promise-and-published-information.md): decision of 2026-12-10 in two parts: what a component is and what we tell users about one; the address our feed is served from.

- [The `project config` command line](2026-12-02-project-config-command-line.md): the grammar of 2026-12-02, its mapping, decisions and judgments; the [design consultation brief](evidence/2026-12-02-config-cli/design-consult-brief.md) and [report](evidence/2026-12-02-config-cli/design-consult-report.md). [PR84.1 Codex review brief](evidence/2026-12-02-config-cli/review-brief.md).

- [Graphviz component implementation and validation](2026-11-18-graphviz-component.md): R-TOOLS-001, offline source build, native amd64/arm64 evidence and PR56 delivery.


- [CLI documentation review brief](evidence/2026-11-18-cli-docs/review-brief.md): follow-up after PR52.

- [RC4 presentation rewiring review brief](evidence/2026-11-17-cli-syntax/rc4-review-brief.md) and [round 1](evidence/2026-11-17-cli-syntax/rc4-round-1.md).
- [PR52.1 Antigravity review brief](evidence/2026-11-17-cli-syntax/review-brief.md) and [round 1](evidence/2026-11-17-cli-syntax/round-1.md).

- [CLI implementation boundary and inventory](2026-11-17-cli-syntax-implementation.md).

- [CLI syntax and discovery work order](../../work-orders/2026-11-17-cli-syntax-and-discovery.md): owner-transferred cleanup, with completed author and Claude review linked from the order.

- [PR #16 Pair Review brief (PR16.1)](evidence/2026-11-08-webconsole-delivery/review-brief.md), [D-0017](../../decisions/product/d-0017-launcher-delivers-web-console-package.md), and [0.3.1rc1 web console delivery bug](../../bugs/devcapsule/2026-11-08-webconsole-changes-do-not-ship-without-a-base-rebuild.md): launcher-delivered web console slice (`ws-maintenance/webconsole-delivery`, stacked on PR #18).

- [PR #26 Pair Review brief (PR26.1)](evidence/2026-11-11-host-inputs-at-source/review-brief.md): brief for `Codex + GPT-6 Astra` on the removal of PR #18's test-only parameters and the tests that set the host at its source.
- [PR #18 Pair Review brief (PR18.1)](evidence/2026-11-08-webconsole-legacy-tests/review-brief.md): brief for `Claude Code + Claude Fable 5.1` on whole-file legacy test retirement and 4-file refurbishment (`ws-maintenance/webconsole-legacy-tests`).

- [RC9 preparation and component verification](evidence/2026-10-31-rc9/README.md).

- [User-docs 0.3.0 CLI alignment work order](../../work-orders/2026-10-30-user-docs-0-3-0-cli-alignment.md),
  [Batch 1 verification ledger](evidence/2026-10-30-docs-batch-1/README.md),
  [PR319.1 Pair Review brief](evidence/2026-10-30-docs-batch-1/review-brief.md), and
  [CLI schema-help / migration-hint bug](../../bugs/devcapsule/2026-10-30-config-show-json-help-and-retired-home-command-hints.md): PR #319 / #320, reviewed 0.3.0 documentation alignment slice (`docs/reference/`, `docs/updates/`, `docs/troubleshooting/`).

- [CI Pair Review brief](evidence/2026-10-30-ci-gating/review-brief.md) and
  [acceptance evidence](evidence/2026-10-30-ci-gating/acceptance.md): PR #312,
  active review and hosted validation; owner required-check step outstanding.

- [CI path gating and advisory diff coverage](../../work-orders/2026-10-30-ci-path-gating-and-diff-coverage.md): active 0.3.0 slice.

- [Explicit IDE requirement override evidence](evidence/2026-10-29-ide-override/README.md): the recorded acceptance session of 2026-10-29, forced Codium then plain PyCharm, and the review brief.
- [Batch 2 verification ledger (`docs/configuration/`)](evidence/2026-10-30-docs-batch-2/README.md) and
  [PR321.1 Pair Review brief](evidence/2026-10-30-docs-batch-2/review-brief.md): PR #321, 10-file 0.3.0 documentation alignment and prose slice on `ws-maintenance/0.3.0-docs-batch-2-configuration`.
- [VS Code smoke evidence](evidence/2026-10-28-vscode/README.md): the recorded IDE smoke of the `vscode` surface, 2026-10-28, and the PR301.1 brief for Antigravity, Gemini 4 Argon (High).
- [PR #293 review-partner brief (PR293.1)](evidence/2026-10-27-diagnostics-snapshot/brief-pr293-1.md): brief for Codex (`gpt-6-astra`) on the session diagnostics snapshot and sanitized export slice.
- [PR #236 review-partner brief (PR236.1)](evidence/2026-10-22-pr236-review-brief.md): brief for Claude Fable 5.1 on the E2E scenario video recorder and Eclipse Java debugger demo slice.
- [Landing-page work order (`Why DevCapsule?`)](../../work-orders/2026-10-18-landing-page-why-devcapsule.md): Deliverables 1–4 completed and verified on `ws-maintenance/e2e_videos`.
- [Stretch-goal hero video follow-up work order](../../work-orders/2026-10-19-eclipse-java-1brc-hero-video.md): Eclipse/Java 1BRC hero video stretch goal with reusable pipeline preamble and unblocking options.
- [Batch 3 verification ledger (`README`, `getting-started`, `your-project`, `containment`)](evidence/2026-10-30-docs-batch-3/README.md) and [PR323.1 review brief](evidence/2026-10-30-docs-batch-3/review-brief.md): 10-file 0.3.0 documentation alignment and prose slice ([PR #323](https://github.com/ccozianu/devcapsule/pull/323)) on `ws-maintenance/0.3.0-docs-batch-3-onboarding-project-containment`.
- [0.3.0 release overview](../../releases/v0.3.0/README.md): the cut, the checklist, the freshness review, the candidates; open for any release question.
- [0.3.0 bug table](../../releases/v0.3.0/bugs.md): the records the release carries and their dispositions.
- [0.3.0 changelog](../../releases/v0.3.0/changelog.md): what is new and fixed since 0.2.15, maintained at every candidate; the prerelease body.
- [Diagnostics and logs](../../../docs/troubleshooting/diagnostics-and-logs.md): the user-facing statement of slice 1; open when changing what a session logs.
- [Session logs acceptance](evidence/2026-10-11-session-logs/README.md): the recipe-12 base, the real session, the rotation; open when a reviewer asks what was proven on a capsule.
- [PR #172 review](2026-10-08-pr172-review.md): findings, fixes, regression evidence and remaining limits.
- [Batch 4 verification ledger (`everyday-development`, `working-with-ai`)](evidence/2026-10-30-docs-batch-4/README.md) and [PR325.1 review brief](evidence/2026-10-30-docs-batch-4/review-brief.md): 10-file 0.3.0 documentation alignment and prose slice ([PR #325](https://github.com/ccozianu/devcapsule/pull/325)) on `ws-maintenance/0.3.0-docs-batch-4-everyday-dev-and-ai`.
- [Unpacked cache publication/recovery bug](../../bugs/devcapsule/2026-10-08-unpacked-cache-publication-and-recovery.md): fixed on review branch; close after main integration.

- [Released launchers reject the repository manifest](../../bugs/devcapsule/2026-09-24-released-launchers-reject-repository-manifest.md): blocking, fixed on branch, needs RC2.

- [RC1 runtime configuration inspection](../../bugs/devcapsule/2026-09-24-runtime-configuration-inspection-fails.md): component-upgrades; confirmed, target 0.2.14.

- [Installed IDE Docker reuse](../../bugs/devcapsule/2026-09-24-installed-ide-docker-reuse.md): review design with owner before implementation; no release target.

- [Runtime CLI blocker](../../bugs/devcapsule/2026-09-24-runtime-cli-not-on-path.md): next implementation task; blocks 0.2.14.
- [URL-opening defect](../../bugs/devcapsule/2026-09-24-url-opening-without-browser-handler.md): contained-display triage.
- [Workflow onboarding](../../work-orders/2026-09-24-workflow-installation-onboarding.md): non-blocking follow-up.
- [Web-console port-scoped cookie bug (`0.3.0`)](../../bugs/devcapsule/2026-10-31-webconsole-cookie-collides-across-ports.md): fixed on `ws-maintenance/0.3.0-webconsole-port-cookie`; close after `release-0.3.0` merge, `main` propagation, and published recipe-11 base pin refresh.
- [0.3.0 user docs Batch 5 evidence](evidence/2026-10-30-docs-batch-5/README.md): Batch 5 (`sessions/`, `collaboration/`, `platforms/`) scope, validation, and Pair Review record.
- [PR #327 review-partner brief (PR327.1)](evidence/2026-10-30-docs-batch-5/review-brief.md): brief for `Codex (gpt-6-astra)` on Batch 5 (`#327`/`#328`).

- [Legacy launch capability work item](../../work-orders/2026-09-22-legacy-launch-capability-disposition.md): future-release decisions and delivery, blocking V1.
- [Release overview](../../releases/v0.2.14/README.md): cut, candidates and acceptance checklist.
- [Release bug triage](../../releases/v0.2.14/bugs.md): maintained dispositions and evidence.
- [RC0 validation runner](../../releases/v0.2.14/smoke/README.md): executable coverage and exact candidate inputs.
- [RC0 validation stories](../../releases/v0.2.14/smoke/stories.md): dependency types, actors, contracts and remaining automation.

- [Attribution checkpoint](2026-09-22-record-commit-attribution.md): integrated authorship convention, owner acceptance and build evidence.

- [Run-image replacement checkpoint](2026-09-22-record-run-image-replacement.md): merged implementation, validation and coordination recovery evidence; open only for those details.
- [Prior checkpoint record](2026-09-21-record-maintenance-before-component-upgrades.md): historical implementation, tests and graphical evidence; open only for those details.
- [Proposed bug triage](2026-09-21-note-proposed-bug-triage.md): open on resuming triage; not applied.
- [Pre-V1 assessment](2026-09-21-note-pre-v1-adopter-and-contributor-case.md): positioning input and owner Windows correction.
- [Early-adopter blog](../../blog/2026-09-21-why-try-devcapsule-before-v1.md): merged article and editorial follow-up.
- [Upgrade recovery contract](upgrade-recovery-contract.md): scope of the merged recovery fix.
- [Configuration contract](configuration-contract.md): lifecycle requirements relevant to future changes.
- [Correctness/test map](configuration-correctness.md): implementation evidence and coverage limits.
- [Intake decisions](intake-dispositions.md): outcomes of received mail.
- Persistent session diagnostics work order: expected at `engineering-docs/work-orders/2026-10-08-persistent-session-diagnostics.md` once project-management commits it; until then the text is the intake item at coordination `a535ccf`.
- `intake/`: empty; the three items of 2026-10-09 and 2026-10-11 are decided in the decision log.
