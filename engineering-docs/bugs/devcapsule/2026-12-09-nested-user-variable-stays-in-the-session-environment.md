---
status: closed
severity: untriaged
target: 0.3.1
owner: maintenance
opened: 2026-12-09
closed: 2026-12-22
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

## Cause in RC7 and RC8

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

## Original verification target

- The entrypoint removes the variable from its environment once it has
  read it, before it starts a child. A test of the supervisor's child
  environment is the proof; the entry layer itself has no unit test.
- Whether the legacy test should read the environment at all is a
  separate matter of the *Host Inputs* rules.

## Workaround for affected builds

Run the gate with the variable removed:
`env -u DEVCAPSULE_NESTED_USER .venv/bin/python -m nox -s build`.

## Release fix and verification on 2026-12-14

The owner assigned local build reliability to maintenance for 0.3.1
(receipt `0420d950`). Severity remains for the owner to rate.

On release source `350ede38`, the legacy Eclipse test substituted a root
effective UID and called the real entrypoint inside pytest. In this capsule
`unshare` succeeded and the write to `/proc/self/uid_map` failed. The
process then reported unmapped UID 65534. Of 241 failures, 227 were later
account lookups for that UID. The other failures were the Eclipse case,
one mount fixture collision and 12 overlong Unix socket paths under a
long explicit pytest base. The last two causes are independent of identity.

The entrypoint now consumes the launch request before preparing children.
The Eclipse unit test asks `Session.children` for the foreground command
with an explicit caller and capsule identity. It never changes the runner's
identity. Tests for discovery use supplied package listings. Tests of the
actual entrypoint run in a subprocess with an explicit environment.
Both the job and IDE stand-ins inherited the request before the change.
Both now run without it. These tests run as an ordinary user and do not
exercise kernel namespace creation.

Before closure, launch a fresh rootless capsule with the next candidate.
Verify the expected UID and GID, the absence of the request in the IDE and
a job, and an ordinary `nox -s build` without environment workarounds.

## Downloaded 0.4.0 RC2 on 2026-12-22

Six rootless terminal launches across both development locks mapped
the terminal and shell to 1000:1000. Neither inherited the request.
A test wrapper appended a Python job to the launcher's Docker command
while its temporary mounts were live. The actual job log reported UID
and GID 1000 and no request variable. The launcher returned zero.

The same job ran `.venv/bin/python -m nox -s build` on release checkout
`30fdc5d7` in a fresh RC2 capsule without the identity workaround.
It passed 4,273 core tests and 511 web console tests. One expected failure
and one unexpected pass matched the development capsule. The first run
put pytest scratch below the project. Test projects detected the parent
and some socket paths were too long. With a short scratch path outside
the checkout, the 70 focused cases and then the full build passed.

Reopen if the request leaks into a job or IDE again, or if a build with
ordinary scratch space needs an identity workaround.
