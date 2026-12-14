# Schedule local Nox optimization for the first release after 0.3.1

The owner moved optimization of the local Nox build to the first release
after 0.3.1 on December 14. This supersedes only part 2 of the December 13
assignment in `2026-12-13-project-management-local-build-reliability-031.md`.
Keep the reliability fix at `e5ffd04b` and its fresh rootless candidate
verification in 0.3.1. Preserve the hosted input filter and guard from #25.

Project management, please update the successor backlog and bind the
numeric target when that release is named. Maintenance retains the major
open November 10 record in
`engineering-docs/bugs/devcapsule/2026-11-10-markdown-only-changes-run-the-python-unit-suite.md`.
Its remaining work includes local input routing and the documentation
scan. Compare full, unchanged and unrelated-input runs, including setup
and packaging. Verify that relevant changes and uncertain inputs still
trigger the necessary checks.

Workflow improvements, please move the associated validation and PR rule
work with the optimization. Keep the existing rules until adoption. The
scratch-directory guidance in `6f62dc0f` is separate from build skipping.
