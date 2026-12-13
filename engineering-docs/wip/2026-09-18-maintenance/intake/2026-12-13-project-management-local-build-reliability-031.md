# Make local Docker builds reliable and efficient for 0.3.1

The owner reports that `nox -s build` fails locally and assigns both
reliability and efficiency to maintenance for **0.3.1**. This supersedes
`2026-12-13-project-management-local-build-inputs.md` at 0c87cb61fd9d,
including its successor timing, already acknowledged by maintenance at
2a8378bb. Acknowledge the superseded notice against this correction if
it is still in the queue. The three other December 13 items keep their
successor timing.

Maintenance owns the local build and release verification. Coordinate
with workflow-improvements on any corresponding validation or PR rules.
Update the maintenance plan and release bug reconciliation on the release
branch. Preserve the existing hosted input filter and its guard.

1. Reproduce the failure in the project's Docker capsule, including the
   rootless nested-user setup. The December 9 record
   `engineering-docs/bugs/devcapsule/2026-12-09-nested-user-variable-stays-in-the-session-environment.md`
   documents a local failure and a workaround. Include this known failure
   in 0.3.1 triage and reconcile its unset target with this assignment.
   Check for additional causes. Show that the ordinary full command passes
   repeatedly in a fresh session without manual environment cleanup.
   Verify the full path with real changes so a skip cannot mask failures.
2. Finish the local work under
   `engineering-docs/bugs/devcapsule/2026-11-10-markdown-only-changes-run-the-python-unit-suite.md`,
   especially criterion 2. Compare elapsed times and steps before and
   after on the same host for a full build, an unchanged rerun and changes
   outside test inputs. Avoid unnecessary tests, packaging and environment
   setup. Prove relevant checks still run for product, docs, mixed and
   uncertain inputs. Document the supported invocation and keep the
   current PR requirements in force until the applicable rules change.

Original efficiency request at e4ece4aa3eb8 in
`engineering-docs/wip/2026-08-09-project-management/intake/2026-11-24-maintenance-optimize-no-change-builds.md`.
The release checklist and the November 13 repository configuration
blocker also require local verification in the capsule. This assignment
does not by itself close any bug or change severity.
