# Workstream Current Status: Wrapped Projects

Mnemonic: `wrapped-projects`

Start date: 2026-11-02

State: paused 2026-12-14. Git diagnostic review complete. Owner to merge #111 into release-0.3.1.

Definition read: WORKFLOW.md@196d3760f99e, WORKFLOW-LOCAL.md@5787d0e0395f

Branch association: `ws-wrapped-projects/wrap-sources` from `origin/release-0.3.1` at bfdcee12.

Integration target: `release-0.3.1` then propagation by maintenance.

Delivery method: Pair Review with Claude Fable 5.2. The owner merges the release PR.

Requirements: R-CONFIG-001, R-SCOPE-001, R-WRAP-001 and R-PRODUCT-002.

Work order: [wrapped projects](../../work-orders/2026-11-02-wrapped-projects.md), issued 2026-11-02 by the owner and accepted as this workstream's goal

## Goal And Scope

Let a developer wrap a foreign repository, one that is not theirs and carries no DevCapsule
configuration, in a small wrapper repository of their own, as a submodule, and work on it in a
capsule with three commands. The showcase is an FRC learning project around Mechanical-Advantage's
public robot code. The work order holds the owner's rulings; this file holds the state.

## Current State

**2026-12-14.** The owner assigned multi-source wrap, removal of the Java
switch and a [Java component order](../../work-orders/2026-12-14-java-component.md)
for component-catalog. The new order supersedes the Temurin assignment
below. No open bugs owned here. #103 and #104 merged at 4a52d1b6, present
on main with the website mapping. RC8 acceptance is in maintenance.
Use the current release tip under topic 11.2. Main's workflow differs
only in the development version stamp.

After wrap, design guided submodule absorption with the owner. Choose the
entry point together. Preview the whole subtree, check linked and stale
worktrees, parent metadata and running capsules, require explicit consent,
never prune, and support partial progress and retry. Preserve pins, work,
index and remotes. Verify relaunch and the existing workspace symlink.
Maintenance owns candidate verification. Physical path preservation was
closed by the owner at 5835dfa2. The three original handoffs and their
experiment details are preserved at f37d0043.


**2026-11-02, opened.** The owner described the feature and ruled on its shape in conversation.
The work order records the rulings. Preparation evidence from inside the 0.3.0 capsule:

- A shallow clone of RobotCode2025Public, Gradle 8.11 through its wrapper, under the capsule's
  Temurin 25.0.4+7: `BUILD FAILED`, `Unsupported class file major version 69` during the
  build script's semantic analysis, before any Java compiled. Exit 1 after 2m 5s, most of it
  the Gradle download.
- The same build under Temurin 17.0.21+9, downloaded into the session scratch and selected
  with `JAVA_HOME` and `PATH` only: `BUILD SUCCESSFUL in 10m 55s`, 25 tasks executed,
  `compileJava`, `test` and `check` among them, exit 0. The foreign tree was clean afterwards
  even though the project's own build runs `spotlessApply` before compiling. The Gradle cache
  under the capsule home grew to 1.4 GB; the design's section 7 is why that is paid once.
  Both runs were made in this capsule's shell, not in a child capsule: no base with a second
  JDK exists yet, and the question needed one build each. Conclusion: the JDK line is the
  whole difference, and `JAVA_HOME` plus `PATH` is a sufficient selection mechanism.

**2026-11-02, the sample repository.** The owner created
`git@github.com:ccozianu/devcapsule-sample-frc-learning.git` for the showcase wrapper. The
wrapper the three commands produce is pushed there; the work order records it.

**2026-11-02, the owner's ruling and slice 1.** The owner read the design and said to run
with it in this capsule; the recommendations of the design note are taken as decided, and
the release target is the next minor after 0.3.0 until the owner names it. Slice 1 is
PR1, [#333](https://github.com/ccozianu/devcapsule/pull/333), against `main`: the
`[sources]` declaration, `declare_source`, `project wrap` with its detection and guidance
files, the `config show` rows, the user page, the CLI reference, R-WRAP-001 and the
R-CONFIG-001 section. The Codex + gpt-6-astra pair reviews it as PR1.1 from
`ws-wrapped-projects/wrap-review` in `~/worktrees/wrapped-projects-review`; the brief is
[evidence/2026-11-02-pr1-brief-codex.md](evidence/2026-11-02-pr1-brief-codex.md).

### Slice 1, judgments

1. The manifest holds only what DevCapsule adds to a source: `upstream` and `java`. The
   origin URL stays in `.gitmodules`.
2. `upstream` present means a fork to change; absent means the upstream to learn from.
3. The toolchain key is per source and named after the capability (`java = "17"`).
4. `wrap` writes nothing inside the submodule and does not install the workflow.
5. Guidance files with the wrap marker are regenerated on every wrap; the owner's own are
   kept and named in the report.
6. The IDE recommendation is added only when the manifest recommends none.
7. Detection covers the showcase only: Gradle, with or without GradleRIO.
8. The submodule's Git directory is embedded by moving `.git/modules/<path>` and editing
   `core.worktree` out of the file, not through repository discovery, which fails on the
   moved directory.

Validation of PR1 in this capsule: `nox -s typecheck` passes over 271 files; the new
tests, 100 in `test_sources.py`, `test_wrap_detection.py`, `test_wrap.py` and
`test_owner_commands.py`, pass; the full `nox -s tests` run is recorded on the PR when it
completes. Three pre-existing failures in `test_capability_commands_v2.py`
(`test_resolution_grants_no_consent_and_no_partial_save`) fail in this capsule with the
slice stashed as well as applied; disclosed on the PR, not fixed here.

**2026-11-02 late, PR1.1 and the owner's two rulings.** The Codex + gpt-6-astra pair's review,
[#334](https://github.com/ccozianu/devcapsule/pull/334), was accepted without a round and merged
at 5a18a5c9: inputs validated before Git writes, submodules found by path (a section name is not
a path), missing registered directories initialized, the embedding asking the submodule for its
own Git directory, recovery messages, the exact first-line marker. Its entity escaping of the
guidance was replaced afterwards by code spans, since agents read the file raw. Then the owner,
in chat, ruled twice: the launcher infers nothing from a foreign tree, so the Gradle detection
is deleted and `wrap` takes `--require` and `--java` (work order amendment 6); and the next
design is higher-level project capabilities, browse, build, test, debug and manage, each settled
or unsettled, with the unsettled ones surfaced by the status as the standing task of the agent
with the user (amendment 7). The four questions put to the owner for that note: one word or two
for the two kinds of capability; whether `browse` is the project's or the IDE's; whether `manage`
is these records or the workflow definition; whether the proving run's evidence is kept.

**2026-11-03, integrated.** The owner merged PR1 (#333) into `main` at b3f10b7d. `main` now carries
the `[sources]` declaration, `project wrap`, the user page, the CLI reference, R-WRAP-001 and the
R-CONFIG-001 section. The branch was fast-forwarded to the merge; CI's *Tests and coverage* on the
merge commit succeeded (run 41555871687), the clean-environment evidence the capsule's own gate
could not give.

**2026-11-03, the JDK is a component.** The owner withdrew the second JDK in the base: the base
would grow with every project's toolchain. A JDK line is a provider of the `java` capability, a
component from the Adoptium channel, pinned in the lock, materialized per checkout, its
environment from its runtime template, chosen with `config require 'java>=17'` and
`config recommend java temurin-17`. Work order amendment 8. The `--java` option and the
`[sources]` `java` key go in slice 2; the guidance then needs no export line, since the
capsule's session already carries the right Java.
The owner added Gradle as a component the same day (amendment 10): a `gradle` capability and a
`gradle` component from the Gradle distribution channel, for projects without a wrapper, the IDE's
Gradle and the terminal.

## Next Resumable Task

Check for host evidence on the third checkout. The incorrect ignore
advice is fixed. The host cause is open. Do not infer a format mismatch
from Git's wording alone.

Verify whether the owner merged [#111](https://github.com/mycodespace-ai/devcapsule/pull/111)
into release-0.3.1 and whether component-catalog delivered the JDK. After
integration, check mixed-source wrap on the downloaded release candidate.
Verify the showcase when the provider is available. Confirm the guided
migration entry point with the owner before changing it.

## 2026-12-14 — Git registration diagnostics

The owner reported a valid checkout that the wrapper's Git could not
stage. Mixed object formats reproduced the refusal on Git 2.43.0.
The owner requested the full command and error output. Wrap prints
the quoted command, retains multiline output, withholds credentials
and only recommends checking ignore rules when Git confirms an exclusion.
The reporting [bug](../../bugs/devcapsule/2026-12-14-wrap-git-add-diagnostics.md)
is closed.

Claude Fable 5.2 in Claude Code separated the decision from Git output
and added missing clone-destination tests at d8654b11. Round 1 reconciled
that work with full diagnostics at a5c720a2. Both pairs passed 96 focused
unit and 109 integration cases. Accepted [#114](https://github.com/mycodespace-ai/devcapsule/pull/114)
and merged it into #111 at b81e7bf9. Covered additional credential
prefixes at 209613b7. The final run passed 100 focused tests and 109
integration cases. Full build passed with 4100 Python passes, one expected
failure, one unexpected pass and 511 web console passes. Replayed a quoted
command with a space and apostrophe in the path and recovered every line.
Removed the temporary review checkout and branch.

## 2026-12-14 — CLI grammar and wrap

The owner reproduced a missing DIR_OR_URL with two authorizations and
three checkouts. Wrap now uses the shared grammar and generated drawing.
The owner requires unordered EBNF. The parser rejects a second complete
reading. Both diagram checks validate their grammars, including advanced
config, and report a concrete witness and both readings on overlap.
Validation expands finite choices and walks positional suffix pairs
until they repeat, so it has no list length cutoff. The multiword
`env` prefix is reserved in require, offer and drop. The maintenance
bug record remains in the owner's separate release checkout.

Claude Fable 5.2 reproduced a lost directory between grants on #113 at
5d10bb05. The owner's named `--justify` supersedes the proposed refusal
of bare words after a reason. Keep all source words. The implementor
reconciled #113 at aba089d3, retaining terminal isolation and coverage
for help and diagrams. The implementor passed 282 focused tests, 193
integration tests and the full local gate at 5a2b6e44. A disposable
wrapper with java, Eclipse, both grants and an explicit reason recorded
all three sources with the packaged CLI. The catalog rejects jdk before
registration.

Round 1 at 1215a39b separated catalog checks from the entry layer and
covered grants between sources. Fable compared 4,594 lines. All 112
differences were the intended early refusal of --unverified on environment
declarations. The implementor reproduced a misleading missing-answer
remedy and late failure on mixed or versioned none. Round 2 at fbd0faca corrected both. Initialization takes the reason
syntax from the wrap grammar for its remedy. Direct init retains its own
spelling. Only a sole unversioned none on first initialization bypasses
the catalog. The implementor passed 297 focused tests and 104 integration
tests before merging [#113](https://github.com/mycodespace-ai/devcapsule/pull/113)
at b636fd4c. Both assessments and acceptance are on that PR.

After aligning a continuation at ceb89d99 the full local gate passed with
4083 Python passes, one expected failure, one unexpected pass and 511
console passes. Both diagram checks, type checks, conventions, 250 content
pages and the executable smoke passed. Repeated the 297 focused and 202
integration tests on the combined branch. The PEX recorded the three
sources, both grants, Eclipse and the browser reason in disposable
fixtures. Confirmed the missing-answer remedy and no registrations for
jdk, mixed none and versioned none. Sent the verification request to
maintenance on coordination at c6b097805435. The temporary review checkout
and branch are gone.

## 2026-12-14 — Multi-source wrap

GPT-6.3 Astra Codex opened #111. Register checkouts inside the wrapper in
place. Keep absolute external repositories and bare repositories as clone
sources for existing users. Never relocate work. Scope fork and destination
options to one source. Preserve existing fork intent on rerun. New wrappers
use project capabilities. The Java option and generated exports are gone.
Old annotations survive as inert metadata. The owner ruled out migration
guidance in user docs. The order and clarification reached component-catalog,
project-management and maintenance at e07e031d and d1631c9d.

Claude Code with Claude Fable 5.2 delivered [#112](https://github.com/mycodespace-ai/devcapsule/pull/112)
at 8735df5e. Accepted eight findings after 137 focused and 87 integration
passes. Changes include ignore and leftover checks, symlinked root handling,
the highest minimum regardless of order, SSH origins and missing mappings.
Round 1 at e1bf2372 protected typed and recorded addresses in wrap. Accepted
after 163 focused and 92 integration passes. The reviewer gate passed with
4,020 unit passes, one expected failure, one unexpected pass and 511 console
passes. Merged the review at fd44fd0e and repeated both focused suites on
the combined branch. The full post-merge build passed with the same counts,
250 content pages and local executable smoke. Assessments are on #112.
The packaged executable
wrapped two existing checkouts and one URL in a disposable fixture and
preserved local edits. A recursive clone checked out all three pins.

## 2026-12-13 — Implementation Pair Review

Round 1, Gemini 4 Carbon Antigravity reviewed GPT-6.3 Astra Codex's
b0baf35f on #104. The [review PR](https://github.com/mycodespace-ai/devcapsule/pull/105)
at ffc9fa9a proved additional cases with real Git. It rejects sibling
detours, duplicate databases, quoted alternates and extra Docker mount
collisions. It verifies the root before reading an origin, reloads the
manifest after migration, keeps other items available on refusal and
handles an incomplete website mapping in CI. The reviewer reported 180
focused unit and 143 integration passes, a clean build with 3,853 unit
passes, one expected failure, one unexpected pass and 511 web console
passes. The implementor assessed the diff on #105 and merged it as
b4da861d. No further round. See #104 for final build and integration counts.

A clean recursive clone of b0baf35f without SSH credentials fetched the
original website pin. A built launcher with a pseudo-terminal and a Docker
stand-in exercised preview, batch warning, cancellation, confirmation,
unchanged index and suppressed repeat warning. These checks complement the
rootless fixture below. Neither release PR was merged by the agent.

## 2026-12-13 — Implementation

The owner directed us to proceed while #103 awaits merge. Keep its reviewed
head as the comparison base. The release still excludes development main.
Native wrap, two-leaf launch, runtime coordinates, launch-time repair and
private or shared rawlinks exceptions are implemented. The public website
mapping keeps the original pin. CI also supports the historical unmapped pin.
The original wrap tests moved to integration and unit suites.

52 wrap and nested Git integration tests passed. A disposable rootless Docker
fixture ran twice at UID 1000 with a built local PEX, the planned working
and Git binds, nested user files and host daemon translation. At L3 and L4
Git worked, an L4 commit reached ancestor status, and parent work and Git
files were absent. Project info and config show found the nested root.
This used a terminal image and a fixture harness. Full GUI, rootful Docker,
downloaded candidate and merged GitHub link acceptance remain outstanding.
Website tests passed (23) and the site built (254 pages, 21,029 links).

## 2026-12-13 — Nested Git support

Design at 1b18b1d6. GPT-6.3 Astra Codex opened #103 against release-0.3.1.
The full gate passed with 3,790 unit passes, one expected failure, one
unexpected pass, 250 content pages, PEX smoke and 511 web console passes.
Clear inherited DEVCAPSULE_NESTED_USER, DEVCAPSULE_CONTAINER_NAME,
DEVCAPSULE_RECURSIVE_E2E and DOCKER_HOST only for the test process.
The first run inherited rootless launch state and had 233 failures.
One remained when the home path for pytest matched a simulated bind.
The brief gives the passing invocation. The measured scratch fit in /tmp.
The usual /opt/devcapsule-gate directory is unavailable in this capsule.

The owner selected wrapped-projects, native Git layout, the two mounts,
website repair and a transitional interactive prompt without new CLI syntax.
Preserve the wrapper CLI's recorded-E2E skill installation for both agent
directories and existing customizations (presentations notice of 2026-11-17).

Use the current release tip for these PRs. Main at 74f17355 carries
development changes outside the release. The definition differs only by
the version stamp. The release direction in topic 11.2 controls over routine
main synchronization. No merging development changes into this release.
The live record supplied the missing November handoff in this checkout.

Design and brief pushed at d99149c9 after 3,790 unit passes. Antigravity
reported `gemini-4-carbon-high` and completed source reads. It exited 3
after step 34 with HTTP 404, “Requested entity was not found”,
`retryable: false`, error ID `27757037-0ca2-46b3-8f8b-cb6cde549f4c-34`.
That attempt delivered no report or changes. The owner then ran Gemini
independently and supplied the read-only review of cac875a9. No partner
commit existed. Under topic 9.11.4 there was no empty review PR. The
implementor assessed F1–F7 on #103 and applied the corrections there.
The owner chose disclosure of verified metadata and preservation of custom
paths on 2026-12-13. See the assessment below. Use a separate clone at the
website pin in the reviewer checkout until the mapping ships.

## Previous work and queued showcase

1. Done: PR1 (#333) merged into `main` at b3f10b7d on 2026-11-03. The showcase wrapper is
   regenerated with the final `wrap` and pushed (58d9219).
2. Done: the owner accepted PR1 as it stands on 2026-11-03 and ruled that the project-capabilities
   design is an AI-workflow issue; it went to `workflow-improvements` by mail the same day
   (`2026-11-03-wrapped-projects-project-capabilities.md`). No operations slice here until the
   definition speaks and a work order comes back.
3. The December 14 Java order replaces the November plan to implement
   Temurin here. Once delivered, run `./gradlew build -x spotlessCheck`
   in the showcase from an IDE terminal and via an agent asked to build.
   The separate Gradle component remains queued without a new target.

## Open Threads

- Awaiting the owner on #111. No automatic release merge.
- #114 left the actual host refusal open. Check Git versions, object
  formats, ref storage and the unabridged error. Host data was unavailable
  in this capsule. No remote format probe for URLs or automatic conversion.
  The three directory names deliberately replay the owner's report.
- #113 follow-ups for consideration include validating answer names and
  values before registration, including an empty justification, and
  improving the layout of help for long options. The owner chose named
  reasons in wrap. Bare words, including URL-shaped ones, are sources.
  Direct init retains its own syntax. No automatic change to other commands.
- #112 follow-ups to consider separately include clearing a saved fork
  upstream, distinguishing colon-bearing directory names, moving remaining
  Git probes out of the planner and adding uniform retry advice to existing
  project configuration errors. Review whether the older Python
  `declare_source` helper should also withhold caller-supplied upstreams.
- Resolved for #111. Relative paths start at the wrapper. Keep registered
  submodule pins. Require shareable network addresses. Leave existing
  records intact. No automatic repair of old credentials.
- No review scratch, temporary Git fixtures or console links belong in Git.

- Awaiting the Java provider for the showcase. Gradle remains separate.
- Review proposals left open — consider custom HTTPS ports and leading-dot
  repository names if needed. Manual .gitmodules edits remain available.
  Retire the legacy host-daemon test file when working on that suite.
  Translation of both binds is covered by the new integration fixture.
- Weighed and resolved — disclose verified writable metadata without a
  separate grant. Preserve or refuse custom paths. No new CLI surface.
- Deliberately not preserved — the owner's review file stays outside Git.
  The assessment preserves the findings. The original checkout retains
  its unrelated lock change and spike-test.

## Document Index

- [Reconcile Git diagnostic review with full command reporting](evidence/2026-12-14-wrap-git-add-round-1.md).
- [Git refusal diagnostics review](evidence/2026-12-14-wrap-git-add-review.md).
- [Review round 2 on missing answers and first initialization](evidence/2026-12-14-wrap-grammar-round-2.md).
- [Review round 1 on unordered alternatives and named reasons](evidence/2026-12-14-wrap-grammar-round-1.md).
- [Wrap grammar review](evidence/2026-12-14-wrap-grammar-review.md).

- [Review round 1 on URL credentials](evidence/2026-12-14-wrap-sources-round-1.md).
- [Multi-source wrap review brief](evidence/2026-12-14-wrap-sources-review.md).

- [Java component order](../../work-orders/2026-12-14-java-component.md).

- [Implementation review brief](evidence/2026-12-13-nested-git-implementation-review.md).
- [Assessment of Gemini’s seven findings](evidence/2026-12-13-nested-git-design-assessment.md).
- [Design review brief for #103](evidence/2026-12-13-nested-git-design-review.md).

- [Nested Git submodules and raw gitlink migration](../../work-orders/2026-12-13-nested-git-submodules.md), the 0.3.1 design and work order.
- [the work order](../../work-orders/2026-11-02-wrapped-projects.md): read first.
- [the wrapped-source design](2026-11-02-design-wrapped-source.md): the manifest shape, the JDK mechanism, the IDE rule, the detection rules; ruled 2026-11-02.
- [evidence/2026-11-02-pr1-brief-codex.md](evidence/2026-11-02-pr1-brief-codex.md): the review brief of PR1; open when reading PR1.1.
- [the project-capabilities design](2026-11-03-design-project-capabilities.md): operations, settled and unsettled, the record, the commands, the discovery dialogue; handed to `workflow-improvements` 2026-11-03, kept here for reference.
- `intake/` and `intake-dispositions.md`: the queue and its log; empty at opening.
