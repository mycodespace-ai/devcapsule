# Workstream Current Status: Component Catalog

Mnemonic: `component-catalog`

Start date: 2026-08-30

State: paused for owner review and merge of PR #143 (Grok components, Pair Review complete) and of PR #127.

Definition read: WORKFLOW.md@85b770bdd9e5, WORKFLOW-LOCAL.md@17b8af81f6b9

Branch association: `ws-component-catalog/grok` from main `1984decb` (PR #143). `ws-component-catalog/040-defaults` (PR #127) is synchronized with main `5ca5e769`.

Integration target: `main`

Delivery method: Pull request for owner review and merge.

Requirements: `R-PRODUCT-001`, `R-PRODUCT-002`, `R-SCOPE-001`, `R-DOCKER-001`, `R-DOCS-002`

## Goal And Scope

Own DevCapsule base images on all supported platforms under
[Base Images](../../../WORKFLOW-LOCAL.md#base-images). Maintain the optional
IDE/tool component catalog and shared noVNC smoke harness.
The owner requested Eclipse IDE for Java Developers on 2026-10-04, following
IntelliJ/Rider, with a recorded Playwright smoke. The owner then requested an
update to today’s blog with the latest accomplishments and screenshots/movies.
The owner then reported `project run` rejecting Playwright and requested a
local workflow rule to prevent this. The 2026-10-05 correction establishes
command-only configuration writes, validation by the running `devcapsule0`,
a managed self-hosting exception and mandatory/optional capability handling
for all adopters. Implement the accepted configuration contract at the owner’s explicit request on
2026-10-06: shared required/optional capabilities, SDK-major constraints, local
IDE/agent selection, conservative CLI writers and tolerant readers. No task or
workstream-specific capability profiles. New/changed code coverage must exceed
90%, aiming for complete coverage; document the system ab initio in docs/.
No release or website publishing.

## Current State

### December 30. Grok components from a supplied patch

The owner supplied a patch and a description that Grok wrote on a machine
without our Docker host. The owner asked the Claude Code pair to add it,
correct it, and run Pair Review with Antigravity, Gemini 4 Carbon.
The patch adds `grok` (capability `grok-agent`, xAI binary `2.0.31`) and
`grok-build` (capability `grok-build-ide`, Cursor `.deb` `3.36.19`).
The matrix advances to `embedded-43`.

The patch is commit `b0044d17` on `ws-component-catalog/grok`.
Commit `6572f56f` holds the corrections. [PR #143](https://github.com/mycodespace-ai/devcapsule/pull/143)
lists them, with the judgments for the owner. The
[implementation note](../../implementation-notes/devcapsule/2026-12-30-grok-components.md)
records what was verified here and what was not. The
[review brief](evidence/2026-12-30-grok-components/review-brief.md) is committed.

Pair Review is complete. Antigravity, Gemini 4 Carbon opened
[PR #144](https://github.com/mycodespace-ai/devcapsule/pull/144). The
implementor accepted it at `643b794e` without a round and merged it at
`fa741869`. The gate on the merged branch: 4586 passed, mypy clean, 0
convention breaches. IDE smoke run `20261230T071706Z-8f38e7` passed. The live
all-components capsule test passed. Integration without Docker: 774 passed.
The review also moved the cache marker out of the tar and zip installations
of other components. Their cached trees are rebuilt once.

Judgments taken by the implementor:

- The surface trust properties are tested through `review_authorizations`.
  A new `configuration/test_trust.py` would force the refurbishment of the
  16-test legacy `tests/test_trust.py`.
- The `usable_lock` refusal of a provider absent from the catalog has no
  unit test. Only a patch reached it.
- `--password-store=basic` is a fixed launch argument. The owner decided
  this on December 30, after Pair Review; the partner did not review it. IDE
  smoke run `20261230T104929Z-990146` shows the log-in screen without the
  keyring dialog. A Secret Service in the capsule (`gnome-libsecret`, D-Bus,
  an unlock secret held on the host) is a later slice. That change replaces
  the encryption key, so each user signs in again.
- The root constraint "V1 curates three agent components" and the README
  lists are unchanged. The owner decides if `grok` joins them.

### December 22. Resume the shared lock after 0.4.0

The owner selected component-catalog to finish [#127](https://github.com/mycodespace-ai/devcapsule/pull/127).
[#128](https://github.com/mycodespace-ai/devcapsule/pull/128) merged at
`45b19bcb`. Maintenance published [0.4.0](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.4.0)
from `8dc7adec` after [#134](https://github.com/mycodespace-ai/devcapsule/pull/134)
landed at `5ca5e769`. The held branch was 22 commits behind main.
The workflow version and release records had changed. Merging main
preserved the launcher history and the original generated lock from
`320cae26`. Only three workstream records needed reconciliation.

Maintenance supplied the RC0 and final download checks at receipt
`b8b84f16`. The hold ended when [0.4.0 shipped](../../releases/v0.4.0.json).
The [retest on the merged project](2026-12-21-note-040-base-refresh.md#retest-after-merging-main)
verified the regenerated lock and Codex 0.179.0 with the final executable.
Both the shipped RC2 and final readers validated the old and new locks.

The next agent review follows #127. Maintenance reported Claude Code
2.1.355 and Antigravity 1.6.2 after the freeze. Recheck the stable feeds,
artifact integrity, platform support, defaults, ordinary use and state
on relaunch. Record both decisions separately from this lock update.

### December 21. Adopt the published bases and test dogfood

The owner selected both new defaults and requested a live dogfood test.
PR #126 merged during the test at `4a17988c`. Its tree matches `ba58714c`.
Moved the new commits onto a follow-up branch in this workstream and merged main.
`cae7b8ab` advances the matrix to embedded-42. `6067c0c5` checks ARM64 pin retention.
`320cae26` updates only the tracked AMD64 lock. The
[dogfood results](2026-12-21-note-040-base-refresh.md#default-pins-and-dogfood)
include the RC9 incompatibility and the tested development launcher.
Keep the [restart instructions](../../../engineering-docs/development/developer-environment.md#starting-the-refreshed-dogfood-project)
with this change. An RC9 checkout must keep its earlier lock or use a newer launcher.

### December 21. Compatible upgrades from 0.4.0 onward

[PR #128](https://github.com/mycodespace-ai/devcapsule/pull/128) implements
[D-0019](../../decisions/product/d-0019-forward-compatible-software-updates.md).
Main remains at `4a17988c` with no synchronization needed. The team can
adopt compatible shared pins. Individuals can preview a published base or
their IDE without changing project files. Approval and inspection remain
independent. The owner selected automatic reporting of authorized changes.

GPT-6 Codex accepted the first Claude Fable 5.2 review at `7f91a539`.
[PR #129](https://github.com/mycodespace-ai/devcapsule/pull/129) merged to
#128 at `a952b27b` with no further round. `f24485a4` addresses the three
proposals on Codex preview, local image reporting and catalog promotion.
267 focused integration cases passed with one Docker case deselected.
The pinned website build passed after removing literal versions from two
guides. See #128 for the combined gate results and limits.

### December 21. Ship launcher support before adopting the new lock

The owner directed us to hold [PR #127](https://github.com/mycodespace-ai/devcapsule/pull/127)
until users can download a compatible release. This supersedes the earlier
pre-cut request sent at `27509cdfc87a`. PR #126 landed at `4a17988c`.
Start the launcher branch there and include the shared catalog and test
commits through `6067c0c5`. Main needs no further synchronization at this point.
Both new defaults belong in 0.4.0. Keep the existing self-hosted lock for the cut.
The [compatibility checks](2026-12-21-note-040-base-refresh.md#launcher-compatibility-and-rollout)
explain RC9's rejection and link to the successful AMD64 launch.

### December 21. Refresh the Ubuntu bases

The owner approved publishing source `849088248daa6cc9a24a30d623f3c359fc54a874`
on 2026-12-21 after native revalidation. Use `mycodespaceai/devcapsule-base`
with `linux-amd64-recipe-11-20261221` and `linux-arm64-recipe-11-20261221`.
We rechecked both tags before publishing. Both pushes and registry pulls
passed. The [publication report](2026-12-21-note-040-base-refresh.md#docker-hub-publication)
records the immutable digests and verification of the loaded images.
[PR #126](https://github.com/mycodespace-ai/devcapsule/pull/126) carries the work.
Sent pre-publication evidence to maintenance at `9da4f2f1b895`.

The owner requested both defaults and a dogfood update and launch test on 2026-12-21.
Rechecked both registry digests before preparing the separate catalog change.
Sent the verified publication evidence to maintenance at `6c0af26410e0`.

PR #125 landed at `51e1fe3a`. The branch starts there. No newer mainline
commits required synchronization before review. The [base report](2026-12-21-note-040-base-refresh.md)
records the previous digests, pinned inputs, native evidence and remaining work.
Source `84908824` updates Temurin 25 and Node 22. Ubuntu supplies updated
Python and PostgreSQL packages. Graphviz now unpacks verified development
files in its build stage so newer Ubuntu libraries can coexist with older locks.
The publication PR preserved prior pins, project files and compatibility claims.

### December 21. Refresh the catalog for 0.4.0

Accepted both project-management items at receipt `dee9be1d`.
The [owner's work order](https://github.com/mycodespace-ai/devcapsule/blob/9835b1fe2ef2ae670ff2ecc592ac34fcf347d865/engineering-docs/work-orders/2026-12-21-040-catalog-and-base-refresh.md)
covers all 13 candidates. Existing locks and developer choices must survive.
The owner's December 21 change supersedes the work order's base assignment
for 0.4.0 and establishes ongoing ownership. Component-catalog owns the
refresh. Maintenance retains release acceptance. The owner controls
publication, merges and the cut. Keep the 0.3.1 branch and tags unchanged.
PR #119 reached main through #121.
The new branch starts at main. The old branch differed in workflow version
only. No further synchronization needed. One owned Playwright launcher bug
is fixed pending host confirmation.

The [AMD64 validation report](2026-12-21-note-040-catalog-validation.md)
covers the pins in `e77a0e02` and the harness in `e2675b83`. All 13
updates ran on recipe 11. The earlier 87 pins and 12 compatibility reports
matched main. The development PEX kept a personal PyCharm 2026.2.4 selection.
These first checks preceded the base refresh. See the base report above.
[PR #124](https://github.com/mycodespace-ai/devcapsule/pull/124) merged the catalog into main at `1024148b`.
Its queue entry protected the branch from updates. We kept that entry
and used a separate branch in the same workstream for base ownership.
The [native Graphviz run](https://github.com/mycodespace-ai/devcapsule/actions/runs/50709248972)
passed on both existing digests at `46b81407`. ARM64 used its existing 16.1.1.
Merged main `b327983e` at this boundary. It added two unrelated idea notes.
Local rule `e08d8fe1` assigns the full base lifecycle to component-catalog.
Sent the owner amendment to project-management and maintenance at
`2a145d8b8c3b`. This replaces the earlier base handoff and preserves
release acceptance. No image, digest or release ref changed in this step.

### Earlier release work

- 2026-12-16. Owner requested a draft PR to test the latest development
  setup locally before merging. See the [release review](../../releases/v0.3.1/README.md)
  for sources and dispositions. The catalog keeps prior versions.
  Regenerated the shared Linux amd64 lock and 12 golden locks. No change
  to the shared manifest, ARM pins, checkout decisions or RC9 artifacts.
  The branch follows the release tip. Bringing in main's next development
  version would cross the stabilization boundary.

- 2026-12-15. Paused `component-catalog` at owner direction after both `0.3.1` component PRs merged into `origin/release-0.3.1`:
  - **Integrated deliverables:** PR #110 (`gcloud` `595.0.0`, `embedded-38`, merged at `bfdcee12`) and PR #115 (`gh` `2.107.0`, `embedded-39`, merged at `6b2a8ffa`).
  - **Intake forwarded:** Started `ws-component-catalog/post-0-3-1` from `origin/release-0.3.1` (`1fdd76ce`), took `2026-12-14-wrapped-projects-java-component.md` and `2026-12-14-wrapped-projects-java-docs.md` (`55472c98`), and forwarded both to `project-management` via `2026-12-15-component-catalog-java-temurin-declined.md` (`468788d7512f`) because the owner stated there will not be a great need for Java Temurin. `project-management` owns closing or re-scoping `engineering-docs/work-orders/2026-12-14-java-component.md` and reconciling `0.3.1` acceptance expectations with `wrapped-projects` and `maintenance`.
  - **Records only:** No PR opened for pause records alone (`WORKFLOW.md` topic 8.6); state and decision log published live to `coordination` and branch pushed to `origin`.

- 2026-12-14. PR #110 (`gcloud` `595.0.0`, matrix `embedded-38`) merged into `release-0.3.1` at `bfdcee12`. Implemented `gh` (GitHub CLI `2.107.0`, MIT) as capability `github-cli` (alias `gh`) on `ws-component-catalog/gh` forked from `origin/release-0.3.1` (`bfdcee12`), advancing the embedded matrix to `embedded-39` (`5f9db740`), followed by a branch-based Pair Review with Codex GPT-6.2 Astra (`ws-component-catalog/gh-review`, `8d1dab11`, accepted without a round and merged at `83766899`):
  - **Artifacts and materialization:** Pinned official GitHub Releases tarballs for `linux-amd64` (`3ff57ee1…`) and `linux-arm64` (`2aa49071…`) verified against `gh_2.107.0_checksums.txt` in `devcapsule/components/gh_pin.py`, with shared strict URL/authority/port/version validation in `devcapsule/components/gh_release.py`. Added `GhComponent` (`devcapsule/components/gh.py`) with offline Python archive extraction (`gh-archive-v1`, rejecting symlinks/traversal/`.build`, normalizing modes `0o755`/`0o644`, verifying non-empty `/opt/gh/LICENSE` and exact first-line `gh version 2.107.0 ` banner with exit code 0), exporting `/opt/gh`, adding `/opt/gh/bin` to `PATH`, and setting `GH_NO_UPDATE_NOTIFIER=1`.
  - **Persistence and auth boundary (`R-PRODUCT-002`, `R-SCOPE-001`):** Host `~/.config/gh` is never mounted by default. File-backed credentials and configuration live in checkout-scoped mode `0700` state slot `gh/config` at `/home/devcapsule/.gh`, exposed via `GH_CONFIG_DIR`. Declared optional secret binding `gh/token` (`host-environment:GH_TOKEN`), verified never to persist token bytes into checkout records or `config show --json`.
  - **Freshness probe:** Added `GhDiscovery` (`devcapsule/components/gh_discovery.py`) reading `https://api.github.com/repos/cli/cli/releases/latest` via a caller-supplied reader, refusing drafts and prereleases, and requiring both platform tarball and `checksums.txt` assets, plus the baseline entry in `component-status/policy-v1.json`.
  - **Catalog, locks, tests, and docs:** Wired `gh` into `components/catalog.py`, `profiles.py` (`CAPABILITY_DESCRIPTIONS`), and `resolution_matrix.py` (`embedded-39`, `github-cli` canonical name with `gh` alias, verified `linux-amd64` edge, unverified `linux-arm64` pin until native arm64 smoke runs). Regenerated all 12 golden locks. Added convention-compliant unit tests (`test_gh.py`, `test_gh_discovery.py`, `test_materialization.py`), integration/recipe/Docker smoke tests (`test_gh_component.py`, `test_resolution_matrix.py`, `test_all_components_instantiation.py`), design/validation note (`engineering-docs/implementation-notes/devcapsule/2026-12-14-gh-component.md`), and user docs (`docs/configuration/capabilities.md`, `docs/updates/component-freshness.md`).
  - **Pair Review:** Owner approved substituting `gpt-6.2-astra` (high effort) after Codex `0.167.0` refused `gpt-6.3-astra` on this ChatGPT account, and approved branch-based Pair Review over SSH because `gh` is absent in this capsule. Accepted `8d1dab11` without a round; brief, assessment, and loop log committed.

- 2026-12-14. Implemented `gcloud` (Google Cloud CLI `595.0.0`, Apache-2.0) on `ws-component-catalog/gcloud` forked from `origin/release-0.3.1` (`a1aedaf8`), advancing the embedded matrix to `embedded-38` (commit `e86d48b8`):
  - **Artifacts and materialization:** Pinned official `dl.google.com` archives for `linux-amd64` (`74261a12…`) and `linux-arm64` (`3b18e617…`) in `devcapsule/components/gcloud_pin.py`. Added `GcloudComponent` (`devcapsule/components/gcloud.py`) with offline contribution-stage unpacking (`gcloud-archive-v1`) exporting `/opt/gcloud`, adding `/opt/gcloud/bin` to `PATH`, and setting `CLOUDSDK_COMPONENT_MANAGER_DISABLE_UPDATE_CHECK=1`. Kept `gcloud` strictly separate from the unselected Gemini CLI.
  - **Persistence and auth boundary (`R-PRODUCT-002`, `R-SCOPE-001`):** Host `~/.config/gcloud` and host ADC files are never mounted by default. Configuration and interactive credentials live in checkout-scoped mode `0700` state slot `gcloud/config` at `/home/devcapsule/.gcloud`, exposed through `CLOUDSDK_CONFIG`. Declared optional secret binding `gcloud/access-token` (`CLOUDSDK_AUTH_ACCESS_TOKEN`).
  - **Freshness probe:** Added `GcloudDiscovery` (`devcapsule/components/gcloud_discovery.py`) reading `https://dl.google.com/dl/cloudsdk/channels/rapid/components-2.json` via a caller-supplied reader, plus the baseline entry in `component-status/policy-v1.json`.
  - **Catalog, locks, tests, and docs:** Wired `gcloud` into `components/catalog.py`, `profiles.py` (`CAPABILITY_DESCRIPTIONS`), and `resolution_matrix.py` (`embedded-38`, verified `linux-amd64` edge, unverified `linux-arm64` pin until native arm64 smoke runs). Regenerated all 12 golden locks. Added unit tests (`test_gcloud.py`, `test_gcloud_discovery.py`, `test_materialization.py`), integration and Docker smoke tests (`test_gcloud_component.py`, `test_resolution_matrix.py`, `test_all_components_instantiation.py`), and user docs (`docs/configuration/capabilities.md`, `docs/updates/component-freshness.md`).
  - **Intake acknowledged:** Took and acknowledged `2026-12-13-project-management-localize-ide-additions.md` (make adding a selectable IDE a local change, using PR #62 to identify duplicated lists and wiring). Kept it out of `0.3.1` and placed it in the successor backlog for the first release after `0.3.1`.

- 2026-11-30. Fast-forwarded `ws-component-catalog/version-upgrades` to `origin/release-0.3.1` (`7ba21368`, after PR #78 merged into `release-0.3.1` at `b32ab2fa` / `v0.3.1-rc4` and propagated to `main` via PR #77 at `86008370`). Re-checked all 14 catalog components against live upstream discovery channels for `release-0.3.1` (`embedded-36` → `embedded-37`):
  - **1 component upgraded on `linux-amd64`:**
    - `antigravity-cli`: `1.5.17` → **`1.5.20`** (vendor manifest SHA-512, downloaded `cli_linux_x64.tar.gz` SHA-256 `7a29d559...`, and extracted binary `--version` verified).
  - **13 components confirmed at latest upstream version (`no update needed`):**
    - `codex` (`0.172.0`), `claude-code` (`2.1.332`), `vscode` (`1.148.0`), `codium` (`1.143.17232`), `pycharm` (`2026.3.0.2`), `intellij` (`2026.3.0.1`), `rider` (`2026.3.0.2`), `eclipse` (`2026-09-R`), `xfce4-terminal` (`1.1.3`), `dotnet-sdk` (`11.0.100`), `graphviz` (`16.1.2`), `playwright` (`1.65.2`), and `postgresql-client` (`16`).
  - Regenerated all 12 golden lock files under `devcapsule-src/tests/resources/golden_locks/` for `embedded-37`.

- 2026-11-25. Completed the `release-0.3.1` `linux-amd64` all-component version-upgrades sweep (`embedded-35` → `embedded-36`) on `ws-component-catalog/version-upgrades` off `origin/release-0.3.1` (`82a83b9a`):
  - **10 components upgraded on `linux-amd64` (with `linux-arm64` pins intentionally left untouched per owner direction because no `linux-arm64` test environment is available here):**
    - `codex`: `0.167.0` → **`0.172.0`**
    - `claude-code`: `2.1.321` → **`2.1.332`**
    - `antigravity-cli`: `1.4.12` → **`1.5.17`**
    - `vscode`: `1.144.0` → **`1.148.0`**
    - `pycharm`: `2026.2.4` → **`2026.3.0.2`**
    - `intellij`: `2026.2.4` → **`2026.3.0.1`**
    - `rider`: `2026.2.4` → **`2026.3.0.2`**
    - `dotnet-sdk`: `10.0.401` → **`11.0.100`**
    - `graphviz`: `16.1.1` → **`16.1.2`**
    - `playwright`: `1.63.0` → **`1.65.2`** (Chromium `159.0.8154.6` / revision `1255`, `ffmpeg-1013`)
  - **4 components already at latest upstream version (`no update needed`):**
    - `xfce4-terminal` (`1.1.3`, latest Ubuntu Noble package)
    - `eclipse` (`2026-09-R`, latest Eclipse Java quarterly release)
    - `codium` (`1.143.17232`, latest VSCodium stable release)
    - `postgresql-client` (`16`, base-supplied Ubuntu 24.04 major)
  - Regenerated all 12 golden lock files under `devcapsule-src/tests/resources/golden_locks/`.
  - Retired the 3 legacy test files that hardcoded previous default component versions (`tests/test_capability_minimums.py`, `tests/test_capability_policy.py`, `tests/test_project_init.py`) into convention-compliant unit/integration test files (`tests/unit/devcapsule/configuration/test_capabilities.py` and `tests/integration/test_{capability_minimums,capability_policy,project_init}.py`).
  - Added `devcapsule-src/tests/integration/test_all_components_instantiation.py` with both offline full-catalog initialization/launch-preparation verification across all 12 non-IDE capabilities and 7 IDE surfaces and an opt-in `@pytest.mark.docker` live capsule instantiation smoke test (not executed inside this rootless `uid=0` capsule).

- 2026-11-25. Resumed `component-catalog` on `ws-component-catalog/version-upgrades` off `origin/release-0.3.1` (`82a83b9a`, after Xfce Terminal PR #62 and PR #72 merged). Acknowledged three `project-management` items targeting `release-0.3.1`:
  1. All-component version-upgrades sweep (active first slice).
  2. `gh` (GitHub CLI) optional component (queued next).
  3. `gcloud` (Google Cloud CLI) optional component (queued after `gh`).

- 2026-11-18. At the owner's request, the terminal addition from
  [PR #60](https://github.com/mycodespace-ai/devcapsule/pull/60) now targets
  0.3.1. The release branch at `5c222388` includes Graphviz and its own
  resolution test layout. Matrix `embedded-35` resolves the terminal with
  Graphviz and Codex on amd64. The release driver owns the merge.

- 2026-11-18. The owner selected Xfce Terminal as a tabbed desktop IDE with
  the exact configuration value `xfce4-terminal`. The fresh branch started
  at `deffc8fe`, the accepted mainline, so it needed no synchronization.
- Accepted project-management's GitHub CLI component for the backlog after
  the terminal. Its scope includes pinned acquisition, persistence and secret
  binding for authentication, and a read-only API smoke.
- Accepted the V1 assignments. Support component-upgrades with the bounded
  validation inventory and its init/config review. Maintain the plain-language
  catalogue terminology audit. The release driver owns the per-release component
  sweep. Continue manual evidence curation through the successor to 0.3.1.
  Component-upgrades owns the later evidence submission and automation work.

- 2026-10-08, after the pause: the owner merged
  [PR #171](https://github.com/ccozianu/devcapsule/pull/171) into
  `ws-component-catalog/intellij-idea` at `4575eae` (10:04 UTC) and then
  [PR #170](https://github.com/ccozianu/devcapsule/pull/170) into `main` at
  `6ae1a01` (10:42 UTC). The workstream branch is fast-forwarded to `main`
  (`3dfeece`); the review branch `ws-component-catalog/intellij-idea-correctness`
  is fully contained in `main`. The omission bug record is closed on its stated
  condition; the Playwright record stays `fixed` pending the owner's `project
  run` confirmation. The owner directed the pair to `project-management`; this
  entry records the integration only, no source changed.
- 2026-10-08, Codex re-review at `522f239`: all three original independent
  counterexamples now pass; the revised consent, artifact-pinning and preview
  freshness paths address the findings without discarding hidden pins. The
  retained-consent regression is also covered in the branch's tests. No further
  blocking finding. Accepted for integration through
  [PR #171](https://github.com/ccozianu/devcapsule/pull/171) into
  `ws-component-catalog/intellij-idea`, with a merge commit as authorized by
  the owner. PR #170 is not approved or merged by this acceptance.
- The full-composition fingerprint is an accepted conservative tradeoff for
  ephemeral previews: metadata-only changes can require a fresh preview, while
  execution/known-good identities remain unchanged. Old previews lacking the
  fingerprint safely require regeneration. The note now explicitly excludes
  rollback from the persistence claim. No source changes made in this re-review.
- Entry: zero commits behind main and unchanged workflow; no synchronization
  needed. No waiting mail or undecided intake. Both owned bug records remain
  fixed pending their documented closure conditions; the omission record calls
  for integration of both #171 and #170. The existing IDE edit stays uncommitted.

- 2026-10-08, response to the Codex review of PR #171 (Claude Fable 5.1). All
  three findings were valid and are fixed on the review branch: `babbb96` adds
  four reproducers (the two Codex counterexamples, the retained-consent variant
  and the stale-preview case) that fail at `236fa3c`; `e9be77a` makes `select`
  read consent declarations from the admitted projection, pin artifacts on the
  projection and write only active entries back, and refuse a preview whose
  composition fingerprint no longer matches. Hidden and opaque entries are
  carried unchanged. `set_id` and known-good identities are untouched. The
  follow-up note now states the converse invariant (consumers act on the
  projection) and qualifies the persistence claim to the two command writers,
  rollback excluded. Nothing was pushed back: each counterexample reproduced
  as described.

- 2026-10-08, owner-directed Codex review of PR #171 at `7c8e355`:
  original six defects independently reproduced on test-only commit `3bc9eb6`;
  all 252 capability-policy, version-set and upgrade-recovery cases pass on
  the proposed tree. Composition/projection separation is justified, but
  [changes requested on #171](https://github.com/ccozianu/devcapsule/pull/171#issuecomment-6056998885):
  version selection reads omitted acquisition declarations and crashes for
  absent Antigravity consent; artifact pinning attempts acquisition of an
  unsupported optional provider. Both new counterexamples pass before the
  fix and fail on the PR. A third counterexample shows preview freshness
  ignores changed hidden pins and silently persists their old versions.
- Next reviewer/author should fix those boundaries, add the counterexamples
  as regressions, and qualify the universal persistence claim that excludes
  rollback. Reproducer code and proposed corrections are in the PR comment;
  scratch evidence is under `/opt/devcapsule-gate/pr171-review/`. No source
  or test changes were made by this review. Existing rollback, corrupt-pin
  recovery and proposal-export product threads remain for later discussion.
- The owner explicitly authorized review/acceptance or comments on #171 via
  the newly available `gh`; #170 stays for the human after #171 is resolved.
  Activate with `source /opt/xtras/miniconda3/etc/profile.d/conda.sh` then
  `conda activate gh`, without shell-startup-file edits. Both agents use the
  PR author's GitHub account, so the review is a PR comment, not a formal
  self-review. No PR was merged. Entry synchronization: zero commits behind
  main, unchanged definition/local workflow; nothing to synchronize. No mail
  or undecided intake. Owned bugs remain omission/version-set (fixed pending
  acceptance) and Playwright launcher compatibility (fixed pending host acceptance).

- 2026-10-08, owner-directed correctness review of the configuration slice
  (Claude Fable 5.1), on review branch `ws-component-catalog/intellij-idea-correctness`
  branched from this workstream's branch, proposed as a pull request into
  `ws-component-catalog/intellij-idea` because the reviewing environment has
  no GitHub token to comment on PR #170 directly. The owner asked for failing
  unit tests before each fix; the branch has three commits: showcase tests,
  fix, records.
- Fixed the confirmed omission/version-set defect by separating the checkout's
  persistent selection (`compose_lock`) from its execution projection
  (`usable_lock`); only the projection applies omissions and every version-set
  writer persists the selection. The same review found and fixed three smaller
  defects: locally selecting a project-optional tool re-pinned it from the
  catalog instead of following the shared lock; a corrupt local pins document
  crashed `config capabilities --local` with a traceback; `init --local
  codex-agent` without an IDE was refused while `config capabilities --local`
  accepted it. One message now names an unavailable local selection as such.
  `configure` is split into project and local halves; the version-set
  workspace carries the composition beside the effective lock.
- Argument and limits are in the commit-pinned
  [follow-up note](../../implementation-notes/devcapsule/2026-10-08-configuration-composition-correctness.md);
  the 2026-10-06 argument keeps its snapshot and now points at it. The bug
  record is `fixed`, to be closed by the owner on merge. The user guide states
  that an omission hides a tool without changing the selection.
- Judgment call recorded: the review branch is not a registered workstream
  branch. The owner directed it explicitly as the delivery vehicle for review
  comments on PR #170; the workstream's branch association is unchanged, and
  the records below are edited on the review branch so they travel with the
  change they describe.

- Renamed the configuration format module to `file_formats.py`, with
  `ConfigurationFileKind`, `validate_file_format` and `render_toml` replacing
  vague names. Rewrote its docstrings to describe checks, TOML output and hashes
  directly; updated callers, tests and the source-layout guide. Behavior is
  unchanged. The historical correctness argument keeps its commit-pinned links.

- Owner requested readable contracts at the code definitions. Added docstrings
  for capability values, their fields/methods, selection and command functions,
  and the matrix's provider/SDK queries. Examples explain capability names and
  `sdk_major` pairs; contracts state validation, return values and write effects.
  This changes docstrings only; the omission/version-set defect remains open.

- Completed the owner-requested [commit-pinned correctness argument](../../implementation-notes/devcapsule/2026-10-06-configuration-correctness.md)
  for implementation and tests at `99ff26ac564368427f77773ac0a4c2beaa257eea`.
  Source and tests are unchanged by this documentation review.
- Review reproduced a [local version-set omission defect](../../bugs/devcapsule/2026-10-06-optional-omission-loses-local-version-pin.md):
  clearing an optional omission does not restore its discarded provider/pin.
  Owned here, confirmed, no fix yet; this qualifies the earlier completion claim.
  The passing tests cover the separate behaviors but miss their interaction.
- No new mainline synchronization: the argument concerns the exact entry commit,
  entry brief reported zero commits behind main and the definition was current.
  No waiting mail or intake on entry.

- Owner-assigned configuration implementation is complete in this branch:
  project required/optional capabilities, explicit Python/.NET SDK-major checks,
  developer-local IDE/agent/tool pins and optional omissions; no task/workstream
  profiles. New project creation uses `init --required`; changes use
  `config capabilities`, with preview and interrupted-edit recovery. `config check`
  validates candidate/shared documents and artifact metadata without writes.
- Readers preserve shared bytes while omitting unsupported optional capabilities.
  Optional-only contributions reconcile at launch when the mandatory baseline and
  local answers are unchanged. Optional download failures can reduce one run;
  mandatory dependencies and integrity failures cannot be waived. A reduced run
  does not certify the full stored environment as known-good.
- Local version pins for retained tools and all host decisions survive local
  reselection. Following shared versions retains personal capabilities. SDK
  constraints are checked again on local version-set selection and base overrides.
- The ab-initio [capability guide](../../../docs/configuration/capabilities.md)
  explains ownership, commands, validation, recovery and reader rollout. Legacy
  `need` inputs/commands remain available; shared IDE/agent declarations must be
  deliberately migrated. Fresh policy creation has no implicit IDE or agent.
- No reply arrived to the optional IDE-default question: used the proposed
  developer-choice behavior. Missing IDE selection gives an actionable command.
- Merged origin/main at `1eb8e76` via `710fd04` before implementation. The owner
  explicitly assigned this slice here, superseding the earlier maintenance
  handoff; maintenance/project-management were notified by coordination mail.
  No new intake items; the one previously fixed owned bug still awaits host acceptance.
- Existing self-hosting manifest/lock and running `devcapsule0` are unchanged.
  Current baseline identifies 0.2.16.dev0-local-linux-x86_64, source unknown.
  The new source CLI accepts the existing shared contract via read-only check;
  this is offline validation, not a new container launch. Adopting the new
  representation on this host still needs the baseline/candidate transition
  and independent restart path in R-CONFIG-001. No release/version bump.

### Earlier checkpoints

- Owner correction is canonical in accepted [R-CONFIG-001](../../requirements/product/r-config-001-conservative-writers-tolerant-readers.md)
  and the rewritten local rule. Conservative writers, tolerant readers,
  mandatory/optional needs and graceful local degradation are product direction;
  exact schema/commands remain implementation work. The previous blanket
  released-vocabulary rule is superseded; current guards are interim protection
  for today's required-only configuration.
- Sent `2026-10-05-component-catalog-conservative-writers-tolerant-readers.md`
  to project-management and maintenance, correcting the prior planning handoff
  and identifying missing command-based mutations/candidate validation. No
  configuration, launcher or runtime was changed in this follow-up.
- At the 2026-10-05 checkpoint main was `242e13e`, zero commits behind and no definition change on entry;
  no synchronization needed. One owned bug remains fixed pending host acceptance.

- Owner follow-up: recovered the host launch using an already-built executable
  in the shared `dist` folder, then directed the lessons toward a 0.3 release.
  Exact executable identity remains unknown. This recovery does not validate
  the separate released-launcher rollback path or constitute a blanket decision
  to require development builds for every checkout.
- Sent `2026-10-04-component-catalog-0-3-launcher-bootstrap-lessons.md` to
  `project-management` by coordination mail: owner’s 0.3 direction, evidence,
  and agent-proposed compatibility, safe-transition, independent recovery and
  cold-restart acceptance requirements. Detailed scope, owners, timing and the
  relationship to 0.2.16 are pending release planning. No version was bumped.
- The prior 0.3 direction follow-up changed records only; its content check passed.

- New owned bug: [unreleased Playwright breaks checkout launch](../../bugs/devcapsule/2026-10-04-unreleased-playwright-breaks-checkout-launch.md).
  The original component commit also changed the shared need and lock, making
  the checkout depend on a launcher that has not shipped in a final release.
- Restored `.devcapsule/devcapsule.toml` and the platform lock byte-for-byte
  from `ada153c^`; other pins and the Playwright component/tests are unchanged.
  No generated lock fields were hand-patched, and no host launcher was replaced.
- Added the local shared-checkout compatibility rule and two regression guards
  against final v0.2.15's frozen capability/component vocabulary. The owner
  has since clarified that self-hosting with a development build is an allowed,
  managed exception and optional capabilities need tolerant consumption.
- Entry synchronization fast-forwarded to accepted main `242e13e`; the blog
  update is integrated in PR #167. Definition unchanged; no waiting mail or
  intake and no previously open owned bugs. The new bug is owned here because
  it was introduced by this workstream’s catalog/bootstrap change.

- Today’s existing blog is now **An AI takes our IDEs for a test drive**, with
  the .NET CLI build, Rider’s activation limit, Eclipse’s WebKitGTK fix and
  accepted save. Four screenshots and three original movies are linked.
  Existing media is reused without duplication or alteration; movie/report
  links use verified mainline `ff6fde1`. Filename/URL and draft flag are retained.

- `eclipse-ide` selects Eclipse Java Developers 2026-09 R; `java-ide` remains
  IntelliJ. The whole package and native WebKitGTK dependencies are pinned and
  verified; native packages install offline with build networking disabled.
- Runtime uses the ordinary capsule user, a read-only install, persistent home
  configuration and the separate `eclipse/workspace` state slot. The component
  discovery adapter reads stable Java package availability, without auto-upgrades.
- Accepted smoke `20261004T090121Z-ea0a5b` saved a marker through noVNC/Playwright,
  independently checked it on disk and visually recognized the editor. Original
  movie and final screenshot are committed with the permanent record below.
- Implementation: `370abad`, native-library/harness correction `f926036`.
  The accepted executable identifies `f926036` and matches the child checksum.
- Eclipse is integrated through PR #166; remote main contains `d79b967`.
  The blog follow-up was based on `ff6fde1`; this repair starts at `242e13e`.
  No workflow declaration/version was changed.

## Planned Next Step

The owner reviews and merges #143 and decides its listed judgments.

After the owner merges #127, verify the tracked lock on remote main and
send the result to maintenance for its repository configuration bug.
Then review the two post-freeze agent releases. Retain the launcher for
the [later digest and recovery check](../../bugs/devcapsule/2026-12-21-compatible-base-rejected-on-digest-change.md).

Earlier backlog, pending rescheduling by project-management:

1. First release after `0.3.1`: localize selectable IDE additions (`2026-12-13-project-management-localize-ide-additions.md`, using Xfce Terminal PR #62 to remove duplicated lists and wiring).
2. Optional follow-up slice: port the `gh_release.py` strict URL parser and Python offline archive-installer hardening to sibling components (`gcloud`, `graphviz`), and collect native `linux-arm64` smoke evidence when an arm64 host is available.
3. Reconcile remaining open threads (rollback, pin recovery, proposal export) when resuming after `0.3.1`.

## Validation And External State

- 2026-12-16. The writer was `devcapsule-src/dist/devcapsule-local.pex`
  built from the changed catalog. Both it and `/usr/local/bin/devcapsule0`
  report schema 2, version `0.3.1`, mnemonic `v0.3.1-local-linux-x86_64`,
  source repository `https://github.com/mycodespace-ai/devcapsule`, unknown
  source revision and URL. The third reader was the downloaded
  `v0.3.1-rc9` PEX (`7093544f`).
  - Before regeneration both older readers passed `project config check`
    in the running checkout. In the clean clone they requested host decisions
    (exit 3). The running launcher omits optional gh with a warning.
  - Used `project init --regenerate` first in a fixture and then in the
    clean clone with separate configuration homes. All three readers passed
    `project config check --manifest PATH --lock PATH` on both pairs.
    The written files matched the preview byte for byte.
  - `nox -s build` passed. The focused integration run passed 88 tests covering project init, resolution, golden locks and live component instantiation. The release overview records the PyCharm first-run limit and restart evidence.
  - Rehearsed the saved selection in an isolated configuration home. Following the project restored the three agents and gh. Selecting Xfce Terminal and then Python IDE refreshed PyCharm. All host and acquisition grants and the base reference survived. Only the base authorization lock digest changed.

- `gh` `2.107.0` (`ws-component-catalog/gh`, post-merge `83766899`, 2026-12-14):
  - **Live Docker smoke (`linux-amd64`):** `tests/integration/test_gh_component.py::test_gh_materializes_offline_and_runs_isolated_as_non_root` built the revised Python offline archive installer (`gh-archive-v1`) on the pinned `recipe-11` base with `network=none`, ran as `uid/gid 1000:1000`, verified exact first-line `gh version 2.107.0 ` banner, `/opt/gh/LICENSE`, removal of `/opt/gh/.build`, isolated config writes under `GH_CONFIG_DIR` without creating `~/.config/gh`, unauthenticated `gh auth status` refusal, and `GH_TOKEN` resolution via `gh auth token`.
  - **Live freshness probe:** `GhComponent().discovery_channel().check(...)` queried `https://api.github.com/repos/cli/cli/releases/latest` for `linux-amd64` and `linux-arm64`; reported `2.107.0` current (`available`, no candidates) and offered `2.107.0` for `2.100.0`.
  - **Automated checks:** `mypy` passed (413 files, 0 issues); `validate_unittests_follow_conventions.py` passed (0 breaches; 114 convention files, 89 legacy files / 1,099 legacy tests); `bump-version.py --check` (`0.3.1`) and `config_syntax_diagram.py --check` passed; unit suite passed **4,043** tests (1 skipped, 1 xfailed, 1 xpassed; 1 pre-existing legacy `uid=0` test in `tests/test_recursive_host.py::test_staging_cleans_up_after_preparation_failure` excluded); advisory diff coverage vs. `origin/release-0.3.1` **99%** (127/128 lines; 100% on `catalog.py`, `gh_discovery.py`, `gh_pin.py`, `gh_release.py`, `resolution_matrix.py`; 100% branch coverage across `gh*.py`, only `gh.py:62` missed); `nox -r -s smoke docs-contract webconsole pex` passed (`docs-contract` skipped for uninitialized `website` submodule; `webconsole` 511 passed; `pex` built in 19s); offline `tests/integration/` passed (**678 passed, 28 skipped, 3 deselected**); focused `gh`/matrix/catalog integration + Docker smoke passed (**43 passed**, 1 deselected live full-IDE test).
  - **Not validated (and not caught by the hosted gate):** Native `linux-arm64` runtime smoke (pin stays unverified on `linux-arm64`), interactive `gh auth login`, real cross-restart credential persistence, an authenticated GitHub API call, and full live all-components IDE container launch (`test_all_components_instantiation.py::test_all_supported_components_instantiate_live_capsule`).
  - **External/local state:** Temporary review worktree `/home/devcapsule/worktrees/component-catalog-review` and local `ws-component-catalog/gh-review` removed (`origin/ws-component-catalog/gh-review` retained at `8d1dab11`); verified amd64 archive cached under `/opt/devcapsule-gate/gh-cache`; PyCharm edits to `.idea/modules.xml` and `.idea/project.iml` remain uncommitted and outside Git.

- `gcloud` `595.0.0` (`ws-component-catalog/gcloud`, 2026-12-14):
  - **Live Docker smoke (`linux-amd64`):** `tests/integration/test_gcloud_component.py::test_gcloud_materializes_offline_and_runs_isolated_as_non_root` built the contribution stage offline (`network=none`) on the pinned `recipe-11` base, verified `Google Cloud SDK 595.0.0`, ran as `uid/gid 1000:1000`, verified `gcloud config set project` wrote to `CLOUDSDK_CONFIG` without creating `~/.config/gcloud`, and removed `/opt/gcloud/.build` and scratch image.
  - **Live freshness probe:** `GcloudComponent().discovery_channel().check(...)` queried `https://dl.google.com/dl/cloudsdk/channels/rapid/components-2.json` for `linux-amd64` and `linux-arm64`; reported `595.0.0` current (`available`, no candidates) and offered `595.0.0` for `590.0.0`.
  - **Automated checks:** `mypy` passed (412 files, 0 issues); `validate_unittests_follow_conventions.py` passed (0 breaches; 110 convention files); `config_syntax_diagram.py --check` passed; unit suite passed **3,919** tests (1 pre-existing legacy failure in `tests/test_recursive_host.py::test_staging_cleans_up_after_preparation_failure` caused by running as `uid=0` inside this rootless capsule, where `chmod 0o500` does not raise `PermissionError`); advisory diff coverage **100%** on changed lines and **100%** line/branch coverage on `gcloud.py`, `gcloud_discovery.py`, and `gcloud_pin.py`; `nox -r -s smoke`, `docs-contract` (website submodule uninitialized), `webconsole` (511 passed), `pex` (44s), and offline `tests/integration/` (**643 passed, 28 skipped**) all passed.
  - **Not validated:** Native `linux-arm64` runtime smoke (pin stays unverified on `linux-arm64`), and full live all-components IDE container launch (`test_all_components_instantiation.py::test_all_supported_components_instantiate_live_capsule`).
  - **External/local state:** Temporary `/opt/devcapsule-gate/gcloud-probe` removed; verified amd64 archive cached under `/opt/devcapsule-gate/gcloud-cache`; local `devcapsule-src/.venv` created; PyCharm edits to `.idea/modules.xml` and `.idea/project.iml` remain uncommitted and outside Git.

- The rebased `v0.3.1-local-linux-x86_64` executable passed the amd64 browser
  smoke on the published base: two independent tab shells in the checkout,
  a saved Vim edit, and clean exit after closing the last shell. All 25
  release matrix integration cases passed, including the new terminal lock.

- Xfce Terminal, 2026-11-18. The packaged CLI initialized and ran a fresh
  amd64 checkout against the published recipe-11 base. Playwright opened a
  second tab, checked separate shell PIDs and the project path in both,
  saved a file with Vim and closed both shells. The launcher returned zero.
  The recording and screenshot are under
  `devcapsule-src/tests/e2e/evidence/xfce4-terminal-tabs/`. Switching an
  existing PyCharm checkout to the terminal retained its Codex capability.
  The build and web console suites, docs contract and resolution-loader
  integration check passed. The release owner has the PR for review.

- Codex acceptance recheck at `522f239`: the three independent PR-review
  counterexamples pass. Full `nox -s build` passed with 1,257 passing unit
  cases, one xfail, one pre-existing non-strict xpass, ten packaged integration
  cases, types, syntax/version checks, source/PEX smokes and content contract.
  Log: `/opt/devcapsule-gate/pr171-review/acceptance-build.log`. No containers,
  self-hosting configuration changes or host-launcher replacement were needed.

- Codex-review response: full `nox -s build` passed on the revised tree
  (1,257 unit cases, ten packaged integration cases, mypy, syntax/version
  checks, source/PEX smokes and content contract). Log:
  `.git/correctness-review-build.log`. The four new reproducers fail at
  `236fa3c` and pass at `e9be77a`; the earlier eight still pass.

- Codex review handoff: full `nox -s build` passed (1,253 passing unit cases,
  one xfail and one pre-existing non-strict xpass, ten packaged integration
  cases, types, syntax/version checks,
  source/PEX smokes and documentation contract). Log:
  `/opt/devcapsule-gate/pr171-review/build.log`. This validates the existing
  automated gate; it does not invalidate the three additional counterexamples
  posted on #171. Only workstream/root status records changed in this handoff;
  the pre-existing `.idea/project.iml` edit remains untouched and uncommitted.

- Correctness review fix: full `nox -s build` passed on the review branch
  (1,253 unit cases, ten packaged integration cases, mypy, syntax/version
  checks, source/PEX smokes and content contract). Log:
  `.git/correctness-review-build.log`. The six showcase tests fail at `17289b9`
  and pass at the fix; two deselection guards were added with the fix. Branch
  coverage of the changed modules under the focused suites: selection 99%,
  commands 97%; the uncovered arcs are named in the follow-up note. The
  reviewing environment pushes over SSH and has no GitHub API token; the
  review PR #171 was opened with `gh` once the owner installed it, and the
  findings were posted as a comment on #170.

- Configuration naming cleanup: full build gate passed (1,245 unit cases,
  ten packaged integration cases, types, syntax, source/PEX smokes and content
  contract). Log: `.git/config-file-formats-build.log`. The renamed module has
  92% combined line/branch coverage. AST comparison of all 40 affected Python
  files confirms only the declared renames and docstrings changed; test
  assertions and file formats retain their behavior.
- Sent maintenance `2026-10-06-component-catalog-configuration-format-names.md`
  with a patch for its report's source link and symbol names. The IDE's
  incidental edit to that report was reverted; maintenance owns its disposition.
  No waiting mail on exit. The existing `.idea/project.iml` edit is untouched.

- API documentation correction: full build gate passed, including 1,245 unit
  cases and ten packaged integration cases. Log: `.git/capability-api-docs-build.log`.
  AST comparison confirms all four Python changes are docstrings only; runtime
  behavior and tests are unchanged. Existing xfail/xpass outcomes remain.

- Correctness-review checkpoint: required full `nox -s build` passed again
  (1,245 unit cases, ten packaged integration cases, type/syntax/version checks,
  source/PEX smokes and content contract). Log: `.git/config-correctness-build.log`.
  All 44 commit-pinned source ranges and new relative links were checked against
  Git/the filesystem. Source, tests and `.devcapsule` configuration are unchanged.
  The isolated counterexample is documented; a passing gate does not close it.

- Final full `nox -s build` passed: **1,245 unit tests**, ten packaged-executable
  integration tests, mypy, syntax/version checks, source/PEX smokes and documentation
  contract. Log: `.git/config-policy-build.log`. One pre-existing xfail and one
  pre-existing non-strict xpass remain; no skipped gate or new container launch.
- New policy suite: **87 tests**, covering ownership, malformed/unknown inputs,
  SDK mismatches, mandatory dependency closure, optional-only launch reconciliation,
  download versus integrity failures, no-write preview/check, preservation of
  opaque optional pins, local version pins and consent, crash endpoints and
  conflicting edits. The packaged PEX also authors and validates an isolated
  project and rejects an incompatible SDK major without changing shared bytes.
- Changed production-code coverage against merge `710fd04`: **574/574 executable
  lines (100%)**, **199/204 branches (97.55%)**. Measured from the full unit suite,
  Coverage.py JSON and zero-context Git diff; `.git/measure-config-coverage.py`,
  `.git/config-policy-coverage.json`, `.git/config-policy-diff-coverage.json` retain
  the local calculation. Tests establish these finite cases and invariants;
  coverage is not a proof that every possible environment is defect-free.
- Pure configuration dependency checks were extended for the new modules and
  pass. The initial architecture violation and legacy base-override regression
  were fixed; no existing checks were weakened. The documentation frontmatter
  was corrected to conform to the existing content contract.
- Local artifact: `devcapsule-src/dist/devcapsule-local.pex`, built and exercised.
  The dirty-tree gate intentionally leaves public `dist/devcapsule.pex` alone.


- Revised-rule/requirement full gate passed: 1,152 tests, nine packaging checks,
  type checks, source/PEX smokes and content contract. Log:
  `.git/config-contract-build-20261005.log`. Only rules, requirements, indexes
  and records changed; the project manifest and platform lock are unchanged.

- `devcapsule0 project config list` exit 0: recorded launcher inspection only,
  not launch/candidate validation. CLI identity: `/usr/local/bin/devcapsule0`,
  0.2.16.dev0 local-linux-x86_64, source unknown. `need` adds capabilities;
  `resolve` writes and requires launcher context. Help exposes no removal,
  classification or read-only candidate-validation command. Local log:
  `.git/devcapsule0-config-preflight-20261005.log` (not published).

- Repair full `nox -s build` passed: 1,152 unit tests, nine packaging checks,
  mypy, CLI/PEX smokes and content contract. Log: `.git/launcher-compat-build.log`.
  This resumed environment lacked the documented scratch parent; `/var/tmp`
  also proved too small. Recreated `/opt/devcapsule-gate` on the large overlay,
  removed only this attempt’s alternate scratch, and passed without code fixes.

- New capability/lock guards failed before repair, then all 43 focused
  compatibility/resolution tests passed. Isolated v0.2.15 tagged source
  reproduced the exact error and accepted the restored pair through runtime
  planning. Log: `.git/launcher-compat-tagged-source.log`. This did not execute
  the published release binary or launch a container.

- Blog render check: draft preserved, four images resolved as site assets and
  three distinct movie links. All pinned evidence links exist at the cited
  mainline commit; original movie SHA-256 values match the acceptance records.
  Both added screenshots were visually reviewed. No new GUI run was needed.
- Previous blog follow-up full gate passed; `.git/ide-blog-build.log`.

- Previous Eclipse full gate passed: 1,150 tests and nine packaging checks.
  Logs and original acceptance details remain in the permanent validation record.
- The saved-edit smoke used the child's Playwright component with a deliberately
  unavailable parent browser path. Both model driver and recognizer used the
  existing Codex/GPT-6 Astra harness. Log: `.git/eclipse-accepted-smoke.log`.
- Owned test containers, workspaces and checkout records are removed. Acquired
  artifacts and materialized images remain reusable caches. Scratch and the
  exact accepted executable remain under `/opt/xtras/eclipse-work`.
- Raw evidence stays in `devcapsule-src/dist/e2e-evidence/ide-smoke/`; desktop
  access tokens are not published. The movie is retained as original WebM.
- Two packaging checks transiently read local editable metadata instead of the
  release executable's wheel; maintenance received reproduction, proposed fix
  and the successful final-gate follow-up by mail. No unrelated fix was committed.

## Open Threads

December 30. #143 waits for the owner. The owner
decides the four judgments listed under the December 30 state. Neither Grok
product was signed in to, and no native ARM64 run exists. The review worktree is removed.
Commit `b0044d17` carries no Grok trailer because its model name is unknown.
Refurbishing `tests/test_trust.py` is a candidate slice.

December 22. The owner merges #127. The previous hold for publication
is satisfied. Keep the 0.4.0 pins until the separate agent review.
Maintenance verified a live upgrade and rollback on 0.4.0. A digest
unknown to this launcher and recovery on failure remain to verify.
The Linux ARM64 base has native evidence. The four project tools still
lack native combination checks there. The PyCharm test stopped at the
agreement. Licensed use and authenticated actions remain with the owner.
Keep the verified launchers. Discard disposable checkout state.

Earlier threads follow.

- The Java recording stays in ignored local evidence. No credentials,
  personal files or checkout decisions belong in the PR.

- 2026-12-16. PR #119 subsequently merged. An existing version set
  takes precedence. Preview `project versions follow-project` before
  `--apply`. A personal IDE lock survives. Do not overwrite it silently.
  Keep Java and IDE localization on their existing tracks.

- **Awaiting the human / `project-management`:** Whether `engineering-docs/work-orders/2026-12-14-java-component.md` (Temurin JDK 17) is dropped or deferred after the owner's 2026-12-15 pause direction; turns on whether `wrapped-projects` and `maintenance` still expect a Java component for `0.3.1` candidate acceptance (forwarded via `2026-12-15-component-catalog-java-temurin-declined.md`).
- **Weighed and unresolved:**
  1. Porting the `gh_release.py` strict URL parser and non-`grep` offline Python archive installer to sibling components (`gcloud`, `graphviz`) in a separate slice.
  2. Moving discovery network-reader construction to command/publisher entry layers (shared discovery channel interface limitation under *Host Inputs*).
  3. Collecting native `linux-arm64` smoke evidence for `gcloud`, `gh`, and `xfce4-terminal`, plus interactive `gh auth login` cross-restart persistence and authenticated GitHub API smoke.
  4. Earlier configuration choices (`versions rollback` composition retention, corrupt local pins recovery, `versions proposal` effective-lock export).
- **Deliberately not preserved:** Temporary review worktree `/home/devcapsule/worktrees/component-catalog-review` and local branch `ws-component-catalog/gh-review` were removed after merging `8d1dab11` (`origin/ws-component-catalog/gh-review` remains); no containers are running. Local checkout still holds `devcapsule-src/.venv`, verified download caches under `/opt/devcapsule-gate/{gcloud-cache,gh-cache}`, and uncommitted PyCharm edits to `.idea/modules.xml` and `.idea/project.iml` (outside Git).

The linux-amd64 SDK and all-components live test passed at `b1275f87`. The [release run record](../../releases/v0.3.1/test-runs.json) contains the full integration result. Release merge, candidate-revision validation and RC4 publication remain outstanding. The original component-catalog checkout’s local edits were outside this fix.

- The amd64 graphical smoke covers separate shell tabs, working directory
  and shutdown. ARM64 has pinned packages and awaits a native desktop smoke.

- #171 and #170 are merged, checked on 2026-10-08 after the pause; the GitHub
  merge records are the integration evidence. No request to Fable or Codex is
  outstanding on either PR.
- Full-composition preview fingerprinting is deliberately conservative and
  accepted; a narrower digest is not needed for this slice. Re-review found
  no additional blocking defect. Counterexamples remain in the PR discussion
  and regression suite; no raw session transcript is retained.

- Product decisions surfaced by the review, not taken: (1) `versions rollback`
  re-persists an execution snapshot, so a rollback to a run that omitted an
  optional tool bakes the omission in; fixing it needs the composition recorded
  beside the known-good lock. (2) A corrupt local pins document is refused and
  left intact; there is no command-only recovery. (3) `versions proposal`
  exports the effective lock, so personal IDE or omission state appears as a
  project change; pre-existing and outside the slice's diff.
- The `--local` selection of a tool the project already declares now follows
  the project's pin; the owner may prefer refusing such a selection outright.

- API documentation correction leaves the user's pre-existing `.idea/project.iml`
  edit untouched and uncommitted. No other source changes were present on entry.
  Entry brief again reported zero commits behind main and no definition changes;
  no synchronization was needed for this follow-up.

- The correctness review is complete; the implementation has a confirmed open
  omission/version-set defect. No fix or test modification is hidden in the
  documentation checkpoint. The exact isolated reproduction is in the bug record.
  The follow-up should separate persistent selected pins from runtime filtering;
  detailed implementation alternatives have not yet been investigated.

- Awaiting owner PR integration and release sequencing. The implemented contract
  requires a reader containing it; binaries already shipped cannot learn it
  from configuration. Host rollout and a real next-session launch are not claimed.
- SDK-major knowledge is explicit catalog data (currently Python and .NET).
  Extra providers are not installed by naming an arbitrary model/vendor.
- No additional product decision is needed to review this implementation. The
  IDE-default question was optional; no implicit default was selected.

- Awaiting the human: compatibility-repair PR merge, host launcher identity
  and confirmation of `project run`. Blog editorial release and existing website
  video-publication follow-up remain; Eclipse #166 and blog #167 are on main.
- No new assets or website implementation changes; screenshots render through
  the existing content contract and movie links open/download original WebMs.
- Earlier IDE validation limits: Java build/debug, Maven/Gradle builds,
  Marketplace installation and restart preference acceptance are not claimed.
- Rider licensed-editor acceptance remains unverified as recorded in its report.
- Raw transcripts stay local. No verbatim session record was requested. Existing
  `.git/recovery/` files and the website gitlink remain untouched.

## Workstream Document Index

- [Antigravity, Gemini 4 Carbon review brief for PR #143](evidence/2026-12-30-grok-components/review-brief.md)

- [Grok components design and validation note](../../implementation-notes/devcapsule/2026-12-30-grok-components.md) — `grok` `2.0.31` and `grok-build` `3.36.19` (`ws-component-catalog/grok`)

- [Claude Fable 5.2 review brief for PR #128](evidence/2026-12-21-forward-upgrades/review-brief.md)

- [Ubuntu 24.04 base refresh and platform checks](2026-12-21-note-040-base-refresh.md)

- [0.4.0 catalog validation and limits](2026-12-21-note-040-catalog-validation.md)

- [GitHub CLI (`gh`) component design and validation note](../../implementation-notes/devcapsule/2026-12-14-gh-component.md) — `gh` `2.107.0` slice (`ws-component-catalog/gh`)
- [GitHub CLI (`gh`) Pair Review brief](evidence/2026-12-14-gh-component/review-brief.md) and [assessment](evidence/2026-12-14-gh-component/assessment.md) — Codex GPT-6.2 Astra Pair Review (`ws-component-catalog/gh-review`, `8d1dab11`)
- [Commit-pinned implementation and test correctness](../../implementation-notes/devcapsule/2026-10-06-configuration-correctness.md) — owner-requested review
- [Persistent selection versus execution projection](../../implementation-notes/devcapsule/2026-10-08-configuration-composition-correctness.md) — fix argument, commit-pinned
- [Optional omission loses local version pin](../../bugs/devcapsule/2026-10-06-optional-omission-loses-local-version-pin.md) — closed 2026-10-08 on the merge of #171 and #170

- [Capability system guide](../../../docs/configuration/capabilities.md) — ab-initio user documentation

- [Conservative writers and tolerant readers](../../requirements/product/r-config-001-conservative-writers-tolerant-readers.md) — accepted 0.3 direction

- [Shared-checkout Playwright regression and recovery](../../bugs/devcapsule/2026-10-04-unreleased-playwright-breaks-checkout-launch.md) — current slice

- [Eclipse package, native libraries, movie and validation](../../implementation-notes/devcapsule/2026-10-04-eclipse-validation.md) — current slice acceptance

- [SDK/Rider provenance, commands, evidence and limitations](../../implementation-notes/devcapsule/2026-10-04-dotnet-rider-validation.md) — acceptance and resumption
- [Repeatable E2E commands](../../development/e2e-tests.md#rider-and-net-sdk-smoke) — run the smoke
- [IntelliJ completion snapshot](2026-10-04-record-intellij-completion.md) — previous slice history and retained follow-ups
- [IntelliJ/Playwright validation](../../implementation-notes/devcapsule/2026-10-04-intellij-playwright-validation.md) — earlier accepted GUI runs
- [Accepted IntelliJ work order](../../work-orders/2026-10-03-playwright-intellij-agent-smoke.md) — original scope
- [Blog draft and movies](../../blog/2026-10-04-an-ai-takes-intellij-for-a-test-drive.md) — owner editorial review
- [Intake decisions](intake-dispositions.md) and [intake](intake/README.md) — coordination
- [Historical Antigravity status](2026-10-03-record-antigravity-status.md) — earlier delivery history
- [Antigravity license analysis](antigravity-cli-license-and-redistribution-analysis.md) — licensing reference
- [Historical release-candidates proposal](release-candidates-proposal.md) — retrospection
