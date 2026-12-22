# The 0.4.0 project lock is on main

The owner merged [#127](https://github.com/mycodespace-ai/devcapsule/pull/127)
at `e62acb4cf7d2160cc6f5561ff658f89a38a8eccf`. The main tree matches the
tested PR tip `1836aeed`. [Main verification](https://github.com/mycodespace-ai/devcapsule/actions/runs/51077093298)
passed. The lock SHA-256 is
`5184e7fde097e225da534289b32096de563445f286ce5ebf949e2f47257f5389`.

The downloaded 0.4.0 executable and the running RC2 passed
`project config check --lock .devcapsule/devcapsule.linux-amd64.lock`
again at the merge commit. The final launcher reproduced this lock from
the previous project configuration. The [live retest](https://github.com/mycodespace-ai/devcapsule/blob/e62acb4c/engineering-docs/wip/2026-08-30-component-catalog/2026-12-21-note-040-base-refresh.md#retest-after-merging-main)
ran the merged project with Codex 0.179.0, Docker Engine 29.9.3 and
PyCharm at the agreement. The local unit and full build checks passed.

Maintenance owns the repository configuration bug opened November 13.
Acceptance means reviewing this evidence against its closure criteria,
checking any remaining host-specific behavior and recording the outcome.
