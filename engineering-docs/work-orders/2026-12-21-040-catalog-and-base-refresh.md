# Refresh the DevCapsule 0.4.0 catalog and base images

On December 21 the owner selected all 13 catalog updates for testing and
refresh of outdated bases after inspection. The owner selected component-catalog
for implementation. This order supersedes the pending scope question in
the December 21 handoff. [D-0019](../decisions/product/d-0019-release-0-4-0-and-upgrade-scope.md)
keeps the release cut separate. Do not resume the 0.3.1 candidate cycle.

## What a developer should be able to do

A new project can use current tools. An existing project can launch its
locked versions. An update does not discard personal selections, settings,
authorization choices or credentials. Preserve R-UPGRADE-001, R-PRODUCT-002,
R-CONFIG-001 and R-COMPAT-001. Apply D-0007 and D-0010 through D-0013.

## Deliverables and ownership

Component-catalog leads the pins and live component checks. Work from main.
Use the [December 21 survey](../wip/2026-08-09-project-management/2026-12-21-note-0-4-0-component-review.md)
for exact versions, vendor sources, platform gaps and tests. It compares
the matrix at main `0e858612` with upstream. That revision contains the
development lock and catalog from #118 and #119. Preserve their older pins.

- Start with Eclipse Java, PyCharm, Codex, Claude Code and Antigravity.
  Test a fresh installation and the existing PyCharm profile case. Prove a
  Java build and debug session. Verify agent defaults, a tool action and
  retained state across recreation.
- Cover IntelliJ IDEA, Rider, VS Code, .NET SDK, Playwright and its matching
  browser set, Graphviz, GitHub CLI and Google Cloud CLI. Check Rider with
  the SDK. Keep both supported SDK lines. Test offline installation and
  ordinary use where applicable. Keep Xfce Terminal and VSCodium under review.
- Maintenance coordinates the base refresh and release evidence. Inspect
  both published Ubuntu 24.04 bases by digest. Compare installed packages
  and tool versions with the survey. Refresh outdated bases, including
  Temurin 25, Node 22, PostgreSQL client 16 and Python 3.12. Record immutable
  inputs, actual versions and resulting digests. Verify the base contract,
  console, desktop and both existing and new lock journeys. Coordinate
  hardware access with linux-arm64. Use the refreshed base for final checks.
  This adds no optional JDK 17 provider.

## Evidence and stopping points

For each platform record source revision, exact artifact identity, vendor
integrity check, base digest, commands, results and remaining limits.
Keep native results separate. Do not promote an untested combination.
Recheck the vendor channels at acceptance. Follow the
[release checklist](../implementation-notes/devcapsule/2026-09-01-release-and-validation-process.md)
for final outcomes and deferred-update bugs. Include evidence from the
downloaded candidate. No earlier preflight counts as candidate acceptance.

The implementer chooses sequencing within each group and the tests needed
for each recipe. Bring changes of scope, trust, platform support, a missing
native validation route or a proposed holdback to the owner. The owner
controls merges, publication and the cut. The general upgrade experience
remains due for the first feature release after 0.4.0.
