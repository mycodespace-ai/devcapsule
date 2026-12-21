---
status: closed
severity: minor
target: 0.3.1
owner: maintenance
opened: 2026-12-14
closed: 2026-12-15
requirements: []
---

# CLI grammar tests miss competing parses of the same command

The help for `project config require`, `offer` and `drop` promises that
`env NAME` denotes an environment declaration. The CLI at `5835dfa2` honored
that promise. The grammar accepted a second reading of the same input,
and the tests passed without identifying the competition.

## Reproduction

Verified on `release-0.3.1` at `5835dfa2` in the Linux development
capsule. From `devcapsule-src`, parse the same words against each
alternative independently. This exercises the grammar without changing
any project configuration.

```sh
.venv/bin/python -B - <<'PY'
from devcapsule.cli_grammar import CommandSyntax, Mismatch, parse, synopsis
from devcapsule.configuration.config_grammar import ADVANCED

for verb in ("require", "offer", "drop"):
    command = ADVANCED.command(verb)
    for track in command.tracks:
        try:
            match = parse(ADVANCED, CommandSyntax(verb, (track,)), ["env", "FOO"])
        except Mismatch:
            continue
        if not match.outside:
            print(synopsis(command, track), match.values)
PY
```

For all three verbs the environment form binds `family="env"` and
`names=("FOO",)`. The capability form binds `names=("env", "FOO")`.
Both consume the complete input without a domain error. This is a
syntactic overlap. The capability catalog need not contain either word.

## Cause and impact

At `5835dfa2`, in `configuration/config_grammar.py`, the literal `env` also fits the
open `CAPABILITY` position. In `cli_grammar.py`, `parse` returns the
first complete match. The generated examples in
`tests/unit/devcapsule/configuration/test_config_grammar.py` check that
the expected track wins. They never ask whether another reading succeeds
on the same words. An accidental overlap can therefore pass the gate.
The extent of overlap elsewhere is unknown.

## Owner decision, 2026-12-14

Keep EBNF. Alternative order has no semantic effect. A command line with
two complete valid derivations is a grammar defect. Reject the ambiguity
instead of resolving it by declaration order. This applies even when the
two derivations produce the same values.

The owner proposed naming optional justifications with a keyword,
for example `--authorize host-browser true --justify "Open links" AOC2024`.
The keyword tells the reader what the text means and leaves the first
directory in its own position. With repeated authorizations the grammar
must identify which grant each justification belongs to. Check this
boundary before splitting options from positionals, since an eager
split can discard a possible reading.

## Expected behavior and close criteria

- Fail grammar validation on ambiguity. Report a concrete command line
  and both readings. Include collisions between literal words and open
  positions, and multiple readings within a single track. If an ambiguous
  input reaches the parser, reject it before executing the command.
- Make the forms disjoint.
  Preserve the environment interpretation, the bare `env` diagnostic,
  the refusal of `--unverified` for environment declarations and ordinary
  capability lists. Cover all three verbs.
- Demonstrate that both orderings of an overlapping fixture fail and
  reordering disjoint alternatives preserves the result. Document the
  limits of any bounded search. Confirm the parser, help and generated
  syntax remain consistent.

## Verification on December 15

Closed on release revision `7093544f` after [PR #111](https://github.com/mycodespace-ai/devcapsule/pull/111).
The reproduction now gives exactly one complete reading for each verb.
Only the environment track binds `FOO`. The grammar validation tests
reject both orders of the old overlap and competing readings within one
track. The validator follows repetition loops without a list length limit.
The config and wrap syntax checks pass.
