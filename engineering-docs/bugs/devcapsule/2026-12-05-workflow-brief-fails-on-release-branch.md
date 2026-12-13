---
status: confirmed
severity: untriaged
target: 0.3.1
owner: workflow-improvements
opened: 2026-12-05
requirements: [R-PRODUCT-006]
---

# `workflow brief` cannot select the workstream on a release branch

`devcapsule workflow brief`, run with no options in a checkout on
`release-0.3.1`, fails instead of printing the brief:

```text
devcapsule: no workstream given and the current branch is not ws-<name>/...; pass --workstream
```

The workflow definition promises otherwise. The checked-out branch is the
persistent workstream selection (`AGENTS.md`, and topic 7 in `WORKFLOW.md`).
A workstream-list row whose branch association names a release branch means
that workstream is driving the release and works on that branch (topic 11).
The `maintenance` row names `release-0.3.1`, so the checkout has exactly one
selected workstream, and session start says to run `devcapsule workflow brief`
first (topics 8.5 and 9). The command a release session must run first is the
one that fails.

The cause is `current_workstream_name` in
`devcapsule-src/devcapsule/workflow_coordination.py`. It infers the workstream
only from the branch name's `ws-<name>/` prefix and never reads the workstream
list's branch associations. `_resolve_name` in
`devcapsule-src/devcapsule/commands/workflow.py` raises the error above when
that inference returns nothing. Every subcommand that defaults the workstream
through `_resolve_name` shares the failure, not only `brief`.

Found on 2026-12-05 in the dogfood capsule at `67121fef`, where the command is
`devcapsule0`. The workaround is `--workstream maintenance`, which prints the
brief correctly.

A fix should resolve the current branch through the workstream list when the
`ws-<name>/` prefix is absent, select the workstream only when exactly one
open row associates the branch, and keep the present error for `main`, a
detached HEAD and unregistered branches, which have no default workstream.
Verification should run `workflow brief` with no options on a release branch
that one row associates, and on an unregistered branch.
