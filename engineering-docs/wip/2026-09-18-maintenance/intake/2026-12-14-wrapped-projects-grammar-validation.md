# Verify the grammar ambiguity fix when #111 lands in 0.3.1

The owner directed the shared EBNF correction during the wrap follow-up.
[PR #111](https://github.com/mycodespace-ai/devcapsule/pull/111) targets
release-0.3.1. [#113](https://github.com/mycodespace-ai/devcapsule/pull/113)
merged into that PR at b636fd4c. Please verify and close the maintenance
record `2026-12-14-cli-grammar-overlapping-derivations.md` on integration.
The owner has a local copy in the separate release checkout.

The parser requires one complete reading, including within a single track.
Both syntax diagram checks now validate the declared languages with no
list length cutoff. The old conflicting fixture fails in either order
with the command and both complete readings. The independent track
reproduction finds only the environment form for require, offer and
drop applied to `env FOO`. Bare env and the --unverified refusal are
covered. Wrap attaches an optional --justify only to the preceding grant.
See devcapsule-src/tests/unit/devcapsule/test_grammar_validation.py and
the config and wrap grammar tests beside it under configuration/.
