---
id: D-0019
title: Compatible software updates on an installed launcher
status: accepted
date-proposed: 2026-12-21
date-decided: 2026-12-21
decided-by: Costin Cozianu
requirements: [R-CONFIG-001, R-UPGRADE-001]
supersedes:
superseded-by:
---

# D-0019. Compatible software updates on an installed launcher

## Context

A [base rebuild](../../bugs/devcapsule/2026-12-21-compatible-base-rejected-on-digest-change.md)
made RC9 reject an unchanged mandatory service. Developers also receive IDE
update prompts inside a read-only installation. Both cases can force an
otherwise unnecessary launcher upgrade.

## Options considered

Following compatible project changes alone keeps the interface small, but a
developer must wait for the team to change its lock. Personal previews and
selection need additional distribution metadata and recovery tests.

Confirming every new pin makes every transition explicit but interrupts
unattended launches and repeats decisions for channels already approved.
Reporting the change and continuing relies on enforcing those approvals.

## Decision

The owner selected both paths from 0.4.0 onward. A developer can pull and
run a compatible project change on the existing launcher. A developer can
also preview and select a compatible published base or IDE for one checkout
and roll back without changing the project's tracked files.

Show changes to software already authorized and proceed on ordinary launch.
Keep existing personal selections and running sessions. Ask for new trust
or host access when required. Warn and continue on optional omissions.
Stop with recovery advice when a mandatory requirement fails.

## Rationale

The project controls its shared pins. Individual developers control their
own version sets. A changed digest identifies different bytes but does not
by itself require a new installer or new host access.

## Consequences

[Configuration](../../requirements/product/r-config-001-conservative-writers-tolerant-readers.md)
and [version sets](../../requirements/product/r-upgrade-001-component-version-sets.md)
retain their integrity, authorization and recovery requirements.
[PR #128](https://github.com/mycodespace-ai/devcapsule/pull/128) implements
the transition. RC9 still needs one launcher upgrade.

## Reopen if

Revisit when a new installer, platform or incompatible base family needs
an interface existing launchers cannot check.
