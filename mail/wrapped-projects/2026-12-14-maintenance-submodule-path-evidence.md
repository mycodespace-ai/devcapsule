# RC8 evidence for checkout path continuity

The owner requests that a checkout keep its original capsule project
path when its Git directory is absorbed. The two-mount translation
belongs to wrapped-projects under D-0018. See the [bug and reproduction](https://github.com/mycodespace-ai/devcapsule/blob/c19e6fa4/engineering-docs/bugs/devcapsule/2026-12-14-submodule-changes-project-path.md)
on release-0.3.1 before its next main integration.

The RC8 experiment restored plain Codex /resume and existing venv scripts
with a symlink. Physical paths still changed. Accepting this handoff means
reviewing the mount design against the owner's path requirement, including
IDE identity, before retesting a launcher fix. The bug record owns triage.
