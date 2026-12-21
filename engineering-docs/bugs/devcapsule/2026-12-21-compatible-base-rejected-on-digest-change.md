---
status: fixed
severity: minor
target: 0.4.0
owner: component-catalog
opened: 2026-12-21
requirements: [R-CONFIG-001]
---

# A refreshed base digest blocks a launcher that understands its contract

## Symptom and impact

A contributor picks up a shared lock with a rebuilt Ubuntu image. The
launcher refuses required Docker CLI during offline configuration checking,
before it can inspect the image. Both bases implement `ubuntu-24.04@11`.
Keeping the earlier lock until a launcher includes the pin works around
this on DevCapsule itself. Every future rebuild can repeat the problem.

[R-CONFIG-001](../../requirements/product/r-config-001-conservative-writers-tolerant-readers.md)
calls for compatible shared inputs without incidental new requirements.
The [base contract](../../specifications/devcapsule/launcher-base-contract.md)
allows additive changes within a family. A supported launcher should be
able to check the selected image on its merits when the digest is newer
than its catalog. It must still refuse unproven mandatory needs.

## Reproduction and evidence

Use Linux AMD64, the manifest at `4a17988c` and launcher 0.3.1rc9
(`7093544f`). Extract the two committed locks as temporary inputs outside
the checkout. Run from the repository root with RC9 as `devcapsule0`.

```sh
fixtures=$(mktemp -d)
git show 4a17988c:.devcapsule/devcapsule.linux-amd64.lock > "$fixtures/before.lock"
git show 3a4ee03d:.devcapsule/devcapsule.linux-amd64.lock > "$fixtures/after.lock"
devcapsule0 project config check --lock "$fixtures/before.lock"
devcapsule0 project config check --lock "$fixtures/after.lock"
```

The first passes. The second exits 2 with “Required capability 'docker-cli'
is unavailable”. The [controlled comparisons](../../wip/2026-08-30-component-catalog/2026-12-21-note-040-base-refresh.md#launcher-compatibility-and-rollout)
isolate the reference. Changing only the catalog number passed. Changing
only the digest failed. Restoring only the old digest also passed with
the newer tools. The development launcher with the new pin launched
the proposed environment and contacted Docker.

## Cause and verification target

RC9's [provider check](https://github.com/mycodespace-ai/devcapsule/blob/7093544f8715db090d741b8a59c298eac953a21b/devcapsule-src/devcapsule/configuration/capability_selection.py#L351-L376)
requires a platform catalog entry to credit a direct base service. That
explains the offline failure. It does not prove that every unfamiliar
digest would work or that a lock's declarations are trustworthy.

## Fix and closure

PR #128 implements the fix on `ws-component-catalog/040-launcher` in
`96871a07`, with [Pair Review #129](https://github.com/mycodespace-ai/devcapsule/pull/129)
and follow-up `f24485a4`. Defer compatible new official pins to image
inspection, preserve exact SDK constraints, and verify the actual contract
and services before accepting a cache hit or fetching npm bytes.

Both matrix readers accepted previously unseen digest fixtures for rebuilds
and additive recipes. The [integration tests](../../../devcapsule-src/tests/integration/test_forward_upgrades.py)
cover checkout and channel consent, a false claim, a missing service on
reuse, IDE and base rollback, Codex preview and catalog promotion.
They use controlled image and desktop services.

Close after checking the published launcher and catalog on a release host.
Confirm both old and new locks, a compatible later pin, recovery on failure
and no change to the project lock. RC9 remains an earlier reader.
