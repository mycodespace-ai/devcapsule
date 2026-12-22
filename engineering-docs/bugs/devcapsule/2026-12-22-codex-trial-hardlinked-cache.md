---
status: closed
severity: blocking
target: 0.4.0
owner: maintenance
opened: 2026-12-22
closed: 2026-12-22
requirements: [R-UPGRADE-001]
---

# Cached Codex archives can prevent a checkout trial

## Symptom and reproduction

On rootless Linux AMD64, the downloaded [0.4.0 RC1](https://github.com/mycodespace-ai/devcapsule/releases/tag/v0.4.0-rc1)
failed to prepare Codex 0.179.0 on a copy of the development lock with
Codex 0.178.0. The installed archive cache already had both the npm SHA-512
entry and the SHA-256 entry for the same file. Each had link count two.

1. Give the same verified wrapper and Linux package both digest names
   by hard-linking each file in an isolated cache.
2. On the host run `devcapsule project versions --upgrade --all`.
3. Expect the new pins in a checkout-local trial. RC1 exits with status 2
   and reports that the cache paths are the same file. No trial opens.
   The same failure can occur in `run --upgrade codex`.

## Evidence, fix and close criteria

The [CLI regression](../../../devcapsule-src/tests/integration/test_forward_upgrades.py)
reproduced `SameFileError` in `_pin_artifacts` before the fix. On
`release-0.4.0` the launcher reuses the already verified file when both
names have the same identity. Verification of npm integrity and calculation
of SHA-256 still precede reuse. The test passes and preserves both links.

Close after a downloaded successor prepares, launches, discards and commits
an upgrade on the same cache with an unchanged project lock. Never move
the original tag or require users to delete the cache.

## Verified on 2026-12-22

The [published RC2](../../releases/v0.4.0/README.md#rc2-published-on-2026-12-22)
prepared the upgrade on the same linked cache. Two terminal sessions ran
0.179.0. Discard restored 0.178.0. A new explicit trial and the launch
after commit both ran 0.179.0. All five exited zero, with reminders only
during trials and an unchanged shared lock. No cache cleanup was needed.

Reopen if a verified, hard-linked Codex artifact prevents a trial again
or trial preparation changes the project's shared lock.
