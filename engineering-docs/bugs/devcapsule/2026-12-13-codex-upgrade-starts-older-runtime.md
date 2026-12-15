---
status: confirmed
severity: untriaged
target: none
owner: maintenance
opened: 2026-12-13
requirements: [R-UPGRADE-001]
---

# An upgraded Codex starts an older runtime in a recreated capsule

On December 13 in a Linux x86-64 capsule, a developer who had used
`gpt-6.3-astra` in the same checkout could no longer select it after
recreating the capsule. The new image carried Codex CLI `0.177.4`.
`codex app-server daemon version` reported `cliVersion: 0.177.4`,
`managedCodexVersion: 0.170.0` and `appServerVersion: 0.170.0`.
The cached catalog identified its client as `0.170.0` and omitted the
model. Earlier sessions recorded `0.177.4` and replies with the requested
model. The version mismatch is confirmed. Its effect on the catalog in
this instance is inferred from those observations.

## Reproduction and expected behavior

Start Codex under the older component, sign in, save a setting and a
conversation, and stop the capsule. Select the newer Codex component and
recreate the capsule using the checkout's existing Codex home. Start plain
`codex` and inspect the runtime serving the session. On November 19 a
controlled run on the preceding upgrade reproduced the same mechanism:
after the old processes had stopped, the new CLI started the old executable
from the saved home. [Previous investigation](https://github.com/mycodespace-ai/devcapsule/blob/275ce65c9cfb64f2dc6b11a2abef2a7824af213e/engineering-docs/blog/2026-11-19-codex-started-the-old-server.md).

The selected component should serve an ordinary launch. A developer should
be able to resume work with the same command, sign-in, preferences and
conversation after an upgrade. DevCapsule owns any version-specific steps
that its supported upgrade path requires. This is a concrete case for the
product's future software-upgrade assurance. [Component upgrade requirement](../../requirements/product/r-upgrade-001-component-version-sets.md).

## Proposed repair and close criteria

Maintenance should handle this transition at cold start, after mounting
the checkout state and before opening a user session. Codex `0.177.4`
advertises `codex app-server daemon update --from-cli --yes` for pinning
the installed package. The command is a candidate for this version.
The parent command is experimental and the December upgrade has yet to
be tested with this repair. [Upstream CLI reference](https://learn.chatgpt.com/docs/developer-commands?surface=cli).

Close after a real upgrade from a populated `0.170.0` checkout to
`0.177.4` demonstrates that plain `codex` uses the selected runtime,
the existing conversation resumes with the saved settings and sign-in,
and a model available to that account on the new version is usable.
Repeat an ordinary launch after stopping and starting the capsule. Both
launches must succeed without a special flag or manual repair. Include
the populated-checkout case when validating later supported Codex upgrades.
