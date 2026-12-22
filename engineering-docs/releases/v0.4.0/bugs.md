# DevCapsule 0.4.0 bug review

At the [cut](README.md) on 2026-12-21, review of `45b19bcb` found five
unresolved 0.3.1 records and one targeting 0.4.0. Earlier targets record
where the work started. Verify fixes on downloaded artifacts before closure.

| Record | Status and severity | Owner | Release action |
|---|---|---|---|
| [Hard-linked Codex cache](../../bugs/devcapsule/2026-12-22-codex-trial-hardlinked-cache.md) | fixed, blocking | maintenance | RC1 stopped before activation. Verify trial, discard and commit on a downloaded successor. |
| [Repository configuration](../../bugs/devcapsule/2026-11-13-repository-project-configuration-predates-0.3.md) | fixed, blocking | maintenance | RC0 launched both locks and passed CI. Recheck after #127 updates the tracked matrix. |
| [Ubuntu archive](../../bugs/devcapsule/2026-12-14-ubuntu-archive-downloads-return-404.md) | fixed, major | maintenance | Test cold Eclipse installation with an existing lock. |
| [Nested user](../../bugs/devcapsule/2026-12-09-nested-user-variable-stays-in-the-session-environment.md) | fixed, untriaged | maintenance | Check the rootless job and IDE environment. |
| [Future base digest](../../bugs/devcapsule/2026-12-21-compatible-base-rejected-on-digest-change.md) | fixed, minor | component-catalog | Both locks launched with RC0. Retain the candidate for a later digest and failure recovery. |
| [Release-dependent fixtures](../../bugs/devcapsule/2026-10-31-release-dependent-test-fixtures.md) | confirmed, minor | maintenance | Check the new version against the full suite. Review remaining fixture dependencies. |
| [Workflow brief](../../bugs/devcapsule/2026-12-05-workflow-brief-fails-on-release-branch.md) | confirmed, untriaged | workflow-improvements | Use explicit workstream selection and follow up on automatic routing. |
