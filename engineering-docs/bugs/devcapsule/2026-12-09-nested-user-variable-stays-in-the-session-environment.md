---
status: confirmed
severity: untriaged
target: none
owner: maintenance
opened: 2026-12-09
requirements: [R-PRODUCT-001]
---

# The launcher's nested-user request stays in the environment of the capsule's session

## Symptom

Found by the maintenance session on 2026-12-09, in the capsule the owner
launched with `v0.3.1-rc7` on the rootless host. Every process of the
session has `DEVCAPSULE_NESTED_USER=1000:1000` in its environment.

In that session the unit suite fails where it passed before:

```text
FAILED tests/test_eclipse_component.py::test_entrypoint_supervises_eclipse_as_the_unprivileged_foreground_child
SupervisorError: cannot run the session as the host user in a nested user namespace: [Errno 1] Operation not permitted.
```

With the variable removed, `env -u DEVCAPSULE_NESTED_USER`, the suite passes.

## Cause

`DEVCAPSULE_NESTED_USER` is the launcher's message to the entrypoint. It is
given with `docker run --env`. `run` in
`devcapsule/container_runtime/entrypoint.py` reads it, enters the user
namespace, and leaves it in `os.environ`. The supervisor's children
inherit it.

The legacy test calls `entrypoint.run` with a copy of the environment of
the process that runs the test. It therefore asks for a namespace inside
a namespace, which this session's process may not create.

## Why it is a bug and not a wish

The variable has one reader and one moment. A session process that starts
a program of this project that reads the variable gets a request that was
never addressed to it. The project's own gate is the first such program:
`nox -s build` fails in a capsule of the release it gates.

## What a fix should settle

- The entrypoint removes the variable from its environment once it has
  read it, before it starts a child. A test of the supervisor's child
  environment is the proof; the entry layer itself has no unit test.
- Whether the legacy test should read the environment at all is a
  separate matter of the *Host Inputs* rules.

## Workaround

Run the gate with the variable removed:
`env -u DEVCAPSULE_NESTED_USER .venv/bin/python -m nox -s build`.

## Disposition

Filed by `maintenance` on the slice branch `ws-maintenance/config-grammar`,
where it was met. Not fixed there: that slice changes the command line of
`project config` and nothing else. Severity and target are the owner's to
set.
