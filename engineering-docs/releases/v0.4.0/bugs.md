# DevCapsule 0.4.0 bug review

At the [cut](README.md) on 2026-12-21, review of `45b19bcb` found five
unresolved 0.3.1 records and one targeting 0.4.0. Earlier targets record
where the work started. Verify fixes on downloaded artifacts before closure.

| Record | Status and severity | Owner | Release action |
|---|---|---|---|
| [Hard-linked Codex cache](../../bugs/devcapsule/2026-12-22-codex-trial-hardlinked-cache.md) | closed, blocking | maintenance | RC2 passed the linked-cache trial, discard and commit in five launches. |
| [Repository configuration](../../bugs/devcapsule/2026-11-13-repository-project-configuration-predates-0.3.md) | fixed, blocking | maintenance | RC0 and RC2 launched both locks. Keep the existing lock until final and recheck when #127 updates it. |
| [Ubuntu archive](../../bugs/devcapsule/2026-12-14-ubuntu-archive-downloads-return-404.md) | closed, major | maintenance | RC2 opened Eclipse from an empty cache on the original RC9 lock. |
| [Nested user](../../bugs/devcapsule/2026-12-09-nested-user-variable-stays-in-the-session-environment.md) | closed, untriaged | maintenance | RC2 job, terminal and full build passed in a fresh rootless capsule. |
| [Future base digest](../../bugs/devcapsule/2026-12-21-compatible-base-rejected-on-digest-change.md) | fixed, minor | component-catalog | Both locks launched with RC0. Retain the candidate for a later digest and failure recovery. |
| [Release-dependent fixtures](../../bugs/devcapsule/2026-10-31-release-dependent-test-fixtures.md) | confirmed, minor | maintenance | Check the new version against the full suite. Review remaining fixture dependencies. |
| [Workflow brief](../../bugs/devcapsule/2026-12-05-workflow-brief-fails-on-release-branch.md) | confirmed, untriaged | workflow-improvements | Use explicit workstream selection and follow up on automatic routing. |
