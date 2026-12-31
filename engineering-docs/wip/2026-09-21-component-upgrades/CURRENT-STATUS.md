# Workstream Current Status: Component Upgrades

Mnemonic: `component-upgrades`

Start date: 2026-09-21

State: active 2026-12-31 on the storage budget, slice 1 (the image usage record); the Claude Code channel (issue #145) merged as #146; before that paused 2026-10-02; the consent design is fully ruled (D-0011, D-0012, D-0013, D-0010 and R-UPGRADE-001 refinements) and the 0.2.16 consent slice is the next task; the pair moves to maintenance for the 0.2.16 bug triage; R-UPGRADE-002 follow-up retained

Definition read: WORKFLOW.md@85b770bdd9e5, WORKFLOW-LOCAL.md@17b8af81f6b9

Integration target: `main`

Delivery method: pull request; agent pushes, owner opens and merges on GitHub

Branch association: `ws-component-upgrades/v1`

Branch prefix: `ws-component-upgrades/`

Requirements: `R-UPGRADE-001`, `R-UPGRADE-002`, `R-PRODUCT-001`, `R-PRODUCT-002`, `R-COMPAT-001`

## Goal

Deliver discoverable component upgrades with developer-owned, reproducible
version sets and operational rollback, using Codex as the first generic-channel
consumer. Intended for v0.2.14; project-management owns release sequencing.

## Current State

Owner requested publication of the current slice and a user/developer write-up.
The component freshness guide explains vendor sources, interpretation, user
actions, client/backend responsibilities and today's operational limits.
R-UPGRADE-002 captures accepted V1 follow-up: 48-hour observation freshness,
persistent vendor-failure handling, independent monitoring, verified notification
delivery and failure drills. These are not implemented or newly imposed release
gates. The workstream remains open for this follow-up after checkpoint integration.
Portfolio sequencing request delivered to project-management through coordination
mail as `2026-09-21-component-upgrades-v1-status-reliability.md` at `a0ffbec8cdcf`.

The owner reiterated that all GitHub integration beyond SSH Git operations is
theirs through the UI. WORKFLOW-LOCAL.md now explicitly prohibits probing gh or
using API/connector integration even when available. Before this correction the
agent made read-only GitHub API inquiries; it created no PR or hosted publication.
Subsequent delivery follows SSH branch push and owner UI handoff.

Owner extension implemented: all six curated components have read-only vendor
update discovery. Codex retains installation/selection; discovery-only candidates
are not offered as installable. PostgreSQL major-only base locks report upstream
support/latest minor without inventing an installed minor or missing update.

Failed checks consult a versioned DevCapsule compatibility feed, matching adapter,
CLI version and platform locally. Maintained diagnoses identify released fixes or
known issue/workaround links. Feed and diagnosis expiry, unknown metadata and
unavailable service/cache remain explicit. Last-successful checks and existing
notices survive failure; software selection and offline launch remain intact.

The scheduled/main-change/manual GitHub Action generates the feed and a
GitHub-rendered status page on the dedicated `component-status` branch. The
backend records observations separately from authored diagnoses and never invents
an incident or renews its review date. No website Pages deployment is changed.
Owner merged PR #122 at `fa44a2f`; first hosted publication is commit `c23ed99`
on `component-status`. Public feed and README were fetched and verified against
that commit on 2026-09-21. The source policy currently contains no diagnoses.

The original version-set journey, critical prompts and read-only runtime
introspection remain implemented; earlier evidence is in the validation record.
The full gate exposed three launcher tests reading this restarted dogfood
capsule's ambient context. Their fixtures now use their own temporary working
directory; production runtime dispatch and mounts are unchanged.

Session synchronization: fetched `origin/main` at `9bf2711`, verified it contains
`29fe42a`, and fast-forwarded this workstream through `git rebase origin/main`.
The updated workflow definition adds brief/claim operations; read and applied.
Mail and owned open bug queues were empty. Workflow commands run from the root.

## Resumed 2026-10-01: The Consent Design

The owner resumed this workstream to rule on consent. Under the routing
rule of 2026-10-01, `component-upgrades` owns the code that wires
components (orchestration, upgrades, channels), which is where consent is
asked and stored. The problem statement and candidates are in
project-management's
[consent design issue](../2026-08-09-project-management/2026-10-01-design-consent-and-vendor-trust.md),
on `ws-project-management/coordination` until that branch integrates
(commit `df68bcf`); it reaches `main` with project-management's next pull
request. In one paragraph: four different questions are asked under one
word, with inverted priority; the one real obligation is the user accepting
a vendor's terms before DevCapsule downloads on their behalf; the owner's
preference is a per-workstation record under the launcher's config root
stating "I trust this vendor and agree for DevCapsule to download this
software, in all its versions, on my behalf", given once; trust binds to
a verified channel (vendor, origin, integrity method), not to signatures.

Synchronized with `main` at `3038c48` by merge (`7445f3b`), 265 commits
and the definition's three unread *Changes* entries (misplaced changes
travel as patches; claims and the brief; the session-start synchronization
judgment); no conflicts. Two untracked and one modified IDE project file
under `.idea/` were set aside in the session scratchpad, not committed.
Mail: one item, overtaken, decided in the log.

Ruled the same day, recorded as
[D-0011](../../decisions/product/d-0011-vendor-trust-once-per-workstation.md):
vendor terms once per vendor product per user; trust bound to a verified
channel; the workstation-level record under the launcher's config root.

## Resumed 2026-12-31: Claude Code Upgrade Channel

The owner found that a developer could not upgrade Claude Code on an
installed launcher, and opened
[issue #145](https://github.com/mycodespace-ai/devcapsule/issues/145).
The omission dated from the first slice, which delivered Codex only. No
decision excluded Claude Code. The owner judged that a hand edit of the lock
is not an acceptable path for a user.

Branch `ws-component-upgrades/claude-channel`, from `main` at `a1765f2f`,
adds `ClaudeChannel` and makes it the component's distribution channel.
`project run --upgrade claude-code` takes the vendor `latest` release.
`claude-code@stable` and `claude-code@X.Y.Z` select the other channel or one
release. The [channels note](../../implementation-notes/devcapsule/2026-09-21-component-distribution-channels.md)
describes the adapter and its refusals.

Evidence on `linux-amd64`, with the launcher built from the branch and a
temporary project on the lock of `main` (Claude Code `2.1.321`):

- `versions check` offered `2.1.358`. `versions preview claude-code latest`
  showed the exact pin and "Not yet validated". `preview claude-code stable`
  resolved `2.1.352`.
- `project run --upgrade claude-code` downloaded and verified the binary and
  started the session. In the capsule `claude --version` printed `2.1.358`
  and the SHA-256 of the binary equalled the manifest value.
- The session was then killed. Its nonzero exit discarded the trial, as
  D-0020 specifies.
- `versions --upgrade --all` prepared base, Claude Code and Codex together.
  `discard-trial` restored the committed set.

Judgments taken by the implementor, for the owner's review:

- The default follows `latest`, as R-UPGRADE-001 states for a trial without
  a version. `stable` is available by name only.
- An unvalidated vendor release is installable with the disclosure that the
  requirement already defines. No new prompt was added.
- The channel serves Claude Code only. The general rule for the other
  single-binary agents is still open in issue #145.
- `ClaudeDiscovery` still serves `versions check`. The channel's own `check`
  gives the same report. One adapter for both needs injected readers in
  `discovery.py` and the refurbishment of the legacy file
  `tests/test_component_status.py` (12 tests), which asserts that the
  discovery adapter has no `select`. That is a separate slice.

The same branch adds two pages at the owner's request:
[Components and channels](../../../docs/updates/components-and-channels.md)
for users and
[Adding and maintaining a component](../../development/components.md) for
contributors.

Pair Review, at the owner's request. Antigravity, Gemini 4 Carbon opened
[PR #147](https://github.com/mycodespace-ai/devcapsule/pull/147) after 27
minutes. The implementor accepted it at `c7ad4dd2` without a round and
merged it at `656ecda1`. The
[brief](evidence/2026-12-31-claude-channel/review-brief.md) is committed.
The review found two exception types that escaped `select`:
`http.client.HTTPException` and `RecursionError` from a nested array inside
the size limit. The implementor reproduced both on its own code. The review
also refused versions with leading zeros, checked the feed URL, froze two
mappings, declared `__all__` in `claude_code.py`, raised the channel to full
branch coverage and corrected facts in three documents. The gate on the
merged branch: 4649 passed, mypy clean, 0 convention breaches, 52 `devel`
pages.

Proposals of the review, not implemented:

- Verify `manifest.json.sig` against a pinned public key. Each release has a
  detached OpenPGP signature beside its manifest. The field
  `manifestSignatureEnforcement` is inside the signed document, so a check
  must not depend on it. The key and its rotation need an owner decision.
- Refurbish `tests/test_component_status.py` and retire `ClaudeDiscovery`.
- Add to the contributor page: state-slot paths outside `~/.config`, the
  runtime adapters and the foreground launcher rule, the shared-domain trust
  warning, the tools of an offline build stage, and the two places that hold
  `linux-arm64` pins.

Not done and not verified: a sign-in or a model turn on the upgraded
version; `linux-arm64` beyond the pin that the channel computes; the
manifest signature; a snapshot of component state before a trial. The real
upgrade session ran before the review; after it only the unit suites and a
live read of the feed ran.

## Resumed 2026-12-31: Storage Budget

The owner asked for a limit on local storage with removal of the least
recently used images. The
[design note](../../design-notes/devcapsule/2026-12-31-local-storage-budget-and-image-reaping.md)
holds the design and the owner's seven rulings of 2026-12-31. This
workstream builds it, each slice through a Pair Review Loop with Codex,
GPT-6.3 Astra, at the owner's request.

Slice 1, branch `ws-component-upgrades/image-usage-record`,
[PR #149](https://github.com/mycodespace-ai/devcapsule/pull/149), with
PR149.1 merged at `60d9d1a5`:

- `devcapsule/images/usage.py` holds the record and its three changes:
  adoption, use and repair. It takes the path, the time and the list of
  images as values. A reservation file `usage.toml.adoption` makes the
  adoption happen once, also after a crash.
- `devcapsule/images/usage_host.py` binds the home, the clock and the
  Docker inventory as functions (`usage_inputs`) and records a use
  (`note_image_use`). A failure there never stops a launch.
- The callers record after a successful preparation: `project run`,
  `images build --type environment`, the preparation of a trial, a
  rollback or a followed project, and the recursive successor.
  `--print-command` does not record.
- Only an image that the daemon itself inspected is recorded
  (`InspectedImage`), by its full ID, with the runtime digest.
- `devcapsule images list` shows a LAST-USED column.

Evidence on the merged branch:

- 78 unit cases in the two mirror files; `usage.py` has full branch
  coverage. 2 integration cases for `images list`.
- `nox -s build`: 4727 passed in 105 seconds, mypy clean on 454 files, 0
  convention breaches, 52 `devel` pages, web console 511 passed.
- A real run with a throwaway home and project: `images build --type
  environment` built an image, adopted the 56 capsule images of the store
  and recorded its own with the runtime digest. A second run reused the
  image. `images list` showed the date. The probe image, project and home
  were removed.

Pair Review, at the owner's request, with Codex, GPT-6.3 Astra (high
effort). It opened [PR #150](https://github.com/mycodespace-ai/devcapsule/pull/150).
The implementor accepted it at `4850ed79` without a round. The
[brief](evidence/2026-12-31-storage-budget/review-brief-slice-1.md) is
committed. Its main findings, each confirmed by the implementor:

- The implementor's recording sat in `realize_environment`. About 40
  legacy version-set tests reached it and listed the real Docker store,
  4 seconds each; the gate took 7 minutes. The review moved the recording
  to the callers.
- Adoption could happen twice after a crash between the listing and the
  write, and a damaged home was marked as adopted without evidence.
- A record of another schema was moved away; a newer launcher would lose
  its record. It now stays in place.
- The date in `images list` was joined on 12 characters of the ID.

Proposals of the review, not implemented:

- Define what a home does after an interrupted adoption, if the owner
  wants a new inventory. Today it records explicit uses only.
- The future collector must hold its lock until the container exists. The
  usage lock ends after the recording.
- Test recovery of a second home on the same daemon before any automatic
  removal.
- Refurbish the legacy command tests before their callback interfaces
  change.

Left for later slices: records for unpacked trees and downloads; unique
size, protection reasons and the build cache in `images list`.

Not verified: two launches at the same time through the real commands (the
review ran 8 threads against the module); a full `project run` with a
window; `linux-arm64`.

## Planned Next Step

Scope and build the **0.2.16 consent slice**, named by the owner on
2026-10-01, in this order:

1. [D-0013](../../decisions/product/d-0013-provenance-sidecar-for-local-records.md):
   the provenance sidecar beside each checkout, written on the next write
   of a record, never on read; digest, client version, questions known.
2. [D-0011](../../decisions/product/d-0011-vendor-trust-once-per-workstation.md):
   the workstation trust record under the launcher's config root, one
   statement per vendor product, channels as the provenance test;
   DevCapsule's own base as a channel. Older clients keep reading the
   checkout record.
3. [D-0012](../../decisions/product/d-0012-host-access-asked-only-when-recommended.md):
   host access asked only when the project recommends the less secure
   value; existing checkouts grandfathered, read through the sidecar.

4. The launch-time upgrade prompt rewritten as a scheduling choice, now,
   later or keep, with a one-time validation-gap disclosure and no vendor
   authorization (D-0010 refinement of 2026-10-01).

R-UPGRADE-001 carries the dated refinement of 2026-10-01 that reads its
"acquisition consent remains enforced" as D-0011 defines it. Nothing of
the consent design issue remains with the owner; all five questions are
ruled.

Before code: a short design note here naming the files, the read order
(workstation record, then checkout record, then sidecar), the tests, and
what `config show` and the upgrade prompt print for each source.

Still open from before, unchanged: scope the R-UPGRADE-002 operational slice with the owner: independent monitor
and alert routes, incident ownership, thresholds and supported adapter inventory.
The current checkpoint is on main and its public endpoint passed client acceptance.
Do not archive while accepted follow-up remains, begin external service setup
without those decisions, or resume maintenance automatically.

## Validation And External State

First hosted publication acceptance, 2026-09-21 around 21:50 UTC:
- Owner-supplied artifact URL returned HTTP 403 because its signed access expired
  at 21:36:13 UTC. The ZIP itself could not be inspected or compared; its signed
  URL is deliberately not retained.
- Both public raw files returned HTTP 200 and byte-matched `origin/component-status`
  at `c23ed99`. Feed SHA-256:
  `afe4cb969bf826413ab39fd1f693c5789621058d04cf65d8e8b6fab904da211f`.
- Format 1 parsed with the production `StatusFeed` parser and was current.
  Generated 2026-09-21 20:50:57 UTC; expiry 2026-09-24 20:50:57 UTC.
  Source revision `fa44a2f` is the merged checkpoint and an ancestor of main.
- All six expected Linux amd64 probes were `ok`, had zero consecutive failures
  and matching check/last-success times. PyCharm advertised 2026.2.3; PostgreSQL
  reported supported major 16, latest minor 16.15 and EOL 2028-11-09 without
  inventing an installed minor or upgrade candidate. Maintained diagnoses are empty.
- Production `CompatibilityLookup` fetched, parsed and cached the real public
  feed in a temporary directory and correctly returned no matching diagnosis.
  No simulated incident was published and no installed client configuration changed.
- The generated README was inspected as Markdown. Browser rendering was not
  independently verified. This proves current publication/client consumption,
  not future schedule reliability, alert delivery or the V1 48-hour objective.


Hosted-acceptance record checkpoint: required `nox -s build` passed after main
synchronization (1,035 tests, 18 deselected, one existing xfail, mypy and nine
packaged tests); `/tmp/component-status-hosted-acceptance-build.log`. Only status
records changed. These records travel with the next deliverable; no records-only
PR is needed.

Documentation/rules checkpoint gate: `nox -s build` passed again (1,033 tests,
18 deselected, one existing xfail; mypy 165 files and nine packaged tests).
Log: `/tmp/component-freshness-docs-build.log`. Local documentation links and
whitespace checked; only the previously recorded unrelated missing sample README
in the root index remains. No production code changed in this checkpoint.
The dirty-tree build produced the local validation PEX, not a revision-stamped
release artifact. Mail was empty before handoff.

Latest gate for compatibility service: `nox -s build` passed 1,033 tests,
18 host-sensitive cases deselected, one existing xfail, mypy on 165 files,
source/PEX smoke and nine packaged tests. Focused suite: 115 passed. Six live
metadata probes passed without executable downloads. The workflow publication
shell passed against a local bare remote, including successive fast-forward
updates and unchanged main. Logs: `/tmp/component-status-build.log`,
`/tmp/component-status-focused.log`; generated local metadata/page preview at
`/tmp/devcapsule-component-status-preview/`. No hosted deployment was performed.

Previous checkpoint evidence:

Final gate after runtime introspection: `nox -s build` — 1,009 tests passed, 18 host-sensitive tests deselected,
one existing xfail; mypy, source smoke, PEX construction and nine packaged tests.
The channel/upgrade suite now contains 91 passing cases, including production
terminal elicitation and runtime inspection with controlled external boundaries.
No new real Docker/account acceptance is claimed for the prompting refinement. Earlier released-input fixtures
remain passing. Whitespace and new documentation links passed; the root index's
pre-existing absent five-in-a-row sample README remains unrelated.

Real ordinary-CLI fixture: Codex **0.153.4 → 0.155.1 → 0.153.4**, unchanged
project lock, successful proposal export and `git apply --check`, and explicit
return to following the recommendation. The tiny fixture IDE ran `codex --version`;
no account or interactive IDE acceptance is claimed. Exact PEX identity and the
boundary between that run and final source refinements are in the validation record.

The isolated `devcapsule-src/dist/component-upgrades-smoke/` tree retains about
654 MiB of artifacts/state and sanitized evidence. Its two canonical images are
retained; no fixture container remains running. The pinned existing base and the
owner's everyday checkout, accounts and previous environments were not changed.
A separate real Docker probe verified packaged runtime inspection, live atomic
replacement, mutation refusal and kernel-enforced read-only configuration.
The evidence and exact tested PEX are retained at
`devcapsule-src/dist/runtime-configuration-smoke-2/`; its container was removed.
No everyday configuration was mounted. The initial failed probe directory was
removed after correcting its non-executable tmpfs. No uncommitted work is
intentionally left. Git push is available; owner GitHub
PR creation/merge remains the delivery arrangement.

## Open Threads

### Paused 2026-10-02

- Last task: recording the owner's consent rulings; complete, all five
  questions ruled, records pushed. Nothing uncommitted.
- Next resumable task: the design note for the 0.2.16 consent slice,
  then the sidecar (D-0013) first, because the trust record and the
  host-access rule read through it.
- The in-capsule half of the trust record waits on maintenance's
  in-capsule project-command fix; build the host side first.
- The website owes a page of published base digests for the trust
  channel's anchor; sent to project-management as part of the 0.2.16
  candidate mail, not tracked here.
- The branch is nine commits of documentation ahead of `main`; the owner
  merges on GitHub.


### Awaiting The Human

Older clients predating fallback support need one normal CLI upgrade. Authenticated
agent/interactive IDE acceptance and release sequencing remain with the owner.
The V1 monitor/provider, notification routes, operational owner and alert timing
need owner decisions before external services are configured.

### Weighed And Unresolved

GitHub-rendered branch page avoids coupling status to the existing Pages sites.
Current probes do not certify every old adapter; maintained diagnoses retain
explicit old IDs and review deadlines. No independent vulnerability feed,
additional installation adapter or "upgrade all" command is claimed here.
The current 72-hour metadata expiry is not a 48-hour freshness guarantee.
Probe failures do not fail the action; no independent monitor or verified email
route exists. R-UPGRADE-002 preserves the intended operational work explicitly.
Vendor state migrations and manually deleted recovery resources retain earlier
rollback limitations. No product decision blocks review.

### Deliberately Not Preserved

No chat transcript or accounts were created. Contracts, operator instructions and
validation records retain the decisions. Earlier local previews remain observations; the hosted acceptance above is
separate deployed-service evidence. The expired signed artifact URL is not retained.

## Workstream Document Index

- [Freshness explanation](../../../docs/guides/component-freshness.md): user/developer signals, actions and current limits.
- [R-UPGRADE-002](../../requirements/product/r-upgrade-002-status-operational-reliability.md): accepted V1 operational follow-up.
- [Status service](../../../component-status/README.md): v1 contract, publication and maintenance operations.
- [Work order](../../work-orders/2026-09-21-component-upgrades.md): scope and finish criteria.
- [User guide](../../../docs/guides/component-upgrades.md): ordinary CLI journey and limits.
- [D-0010](../../decisions/product/d-0010-developer-owned-version-sets.md): owner decision and historical refinements.
- [R-UPGRADE-001](../../requirements/product/r-upgrade-001-component-version-sets.md): canonical contract.
- [Channel/implementation contract](../../implementation-notes/devcapsule/2026-09-21-component-distribution-channels.md): contributor interface and ownership/recovery mechanisms.
- [Validation record](../../implementation-notes/devcapsule/2026-09-21-component-upgrades-validation.md): observed real run, tests, limits and reproduction.
- [Intake dispositions](intake-dispositions.md): received-work decisions.
- [Intake instructions](intake/README.md): mail delivery.
