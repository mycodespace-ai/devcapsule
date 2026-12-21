---
id: D-0019
title: Release the accumulated work as 0.4.0 and preserve the upgrade commitment
status: accepted
date-proposed: 2026-12-21
date-decided: 2026-12-21
decided-by: Costin Cozianu
requirements: [R-UPGRADE-001, R-PRODUCT-006]
supersedes:
superseded-by:
---

# D-0019. Release the accumulated work as 0.4.0

## Context

The [November 7 cut](../../wip/2026-09-18-maintenance/2026-11-07-decision-release-0-3-1-scope-and-cut.md)
started the 0.3.1 cycle. RC9 is its latest published candidate.
The [November 16 commitment](../../wip/2026-08-09-project-management/2026-11-16-decision-upgrades-next-release.md)
made the upgrade experience mandatory in the release after 0.3.1.
Changing the version requires an explicit scheduling decision.

## Options considered

- Finish 0.3.1. This keeps the current candidate series but understates the scope of the new capabilities.
- Release the accumulated work as 0.4.0. This needs a new cut, build and acceptance cycle.

## Decision

The owner selected 0.4.0 for the accumulated scope. End the 0.3.1
candidate cycle at RC9. Retain the release branch, immutable tags and evidence.
Do not publish 0.3.1 RC10 or a final 0.3.1 from this cycle.
Review [component updates](../../wip/2026-08-09-project-management/2026-12-21-note-0-4-0-component-review.md)
before the cut. Freeze new features. Keep the remaining release checks.

Reserve 0.4.1 for corrective maintenance. Target 0.5.0 for the next feature
release. This decision amends the timing of the November 16 commitment.
The **first feature release after 0.4.0** requires the upgrade experience
and acceptance evidence, even if its number changes. A corrective patch
does not trigger this requirement.

## Rationale

New platform support, project wrapping, SSH access, recorded scenarios
and the revised configuration CLI justify a minor version.
The new number recognizes work already completed. Users still need a
supported way to upgrade tools and keep those choices across launches.

## Consequences

Maintenance carries forward the outstanding acceptance work and prepares
a new release from main under the [release guide](../../implementation-notes/devcapsule/2026-09-01-release-and-validation-process.md).
The first candidate is `v0.4.0-rc0`. Verify its own downloads and record
its own evidence. Do not relabel earlier candidates.
Component-upgrades retains the [upgrade requirement](../../requirements/product/r-upgrade-001-component-version-sets.md)
and the November acceptance criteria. Other successor assignments retain
their existing scope pending scheduling review.

## Reopen if

Reopen if a corrective release would carry new features or the owner
changes the release scope or upgrade acceptance criteria.
