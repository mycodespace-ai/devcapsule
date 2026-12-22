---
id: D-0020
title: One upgrade trial per checkout
status: accepted
date-proposed: 2026-12-21
date-decided: 2026-12-21
decided-by: Costin Cozianu
requirements: [R-UPGRADE-001]
supersedes:
superseded-by:
---

# D-0020. One upgrade trial per checkout

## Context

After testing RC0 the owner wanted to try a specific or latest PyCharm,
then keep or undo it without managing preview identifiers or history.
A developer might be away when a desktop session ends.

## Options considered

A decision at session exit can leave an unattended process waiting.
Requiring a decision before each subsequent upgrade prevents testing
several changes together. Accumulating changes makes the rollback point
older, so the launcher must tell developers how to protect earlier gains.

## Decision

The owner reopened [0.4.0](../../releases/v0.4.0/README.md) for this change
in RC1. Maintenance owns it on `release-0.4.0`.
[Compatible software updates](d-0019-forward-compatible-software-updates.md)
retain their compatibility, integrity and consent checks.

Keep one committed set and at most one trial per checkout. Further
upgrades extend the same trial. Show both with `devcapsule project versions`.
Expose two ordinary verbs, `commit-trial` and `discard-trial`. Keep older
inspection and recovery commands in advanced help.

Every ordinary run uses the open trial and warns the developer to commit
as soon as satisfied. Show the command and explain that discard or a
failed session restores the entire original set, even weeks later. Never
prompt for the trial decision. A clean exit keeps the trial open unless
a new upgrade requested `--save`. A nonzero container exit discards it.
A stale session cannot decide a replacement trial.

## Rationale

The launcher can try a change in one command. A developer who likes the
new PyCharm can commit it before testing Codex, so discarding Codex keeps
PyCharm. Leaving both in the trial lets the developer undo them together.

## Consequences

The [requirement](../../requirements/product/r-upgrade-001-component-version-sets.md)
distinguishes a recovery point from a successful session. Neither outcome
edits the shared lock or reverses vendor migrations. RC0 stays published.

## Reopen if

Reconsider if developers need independent concurrent component trials
on one checkout or if ordinary failures make cumulative discard unsafe.
