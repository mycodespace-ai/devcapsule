# Skip unaffected work in the local build

The owner scheduled this item on 2026-12-13 for the first release after
0.3.1. Keep it out of 0.3.1 and record it in the successor backlog.
The release number is still open.

Maintenance leads the local gate work. Coordinate with workflow-improvements
on the matching validation and PR rules. Compare local inputs with hosted
routing and prove that relevant checks still run, including for mixed changes.
The owner moved this work to the successor. Apply the existing local rules
until the change is adopted.

Maintenance should reconcile the still-open local criterion 2 in
`engineering-docs/bugs/devcapsule/2026-11-10-markdown-only-changes-run-the-python-unit-suite.md`
with this decision during 0.3.1 triage. The record currently targets 0.3.1.
Preserve the hosted fix and its evidence. Track the successor obligation even
while its numeric target is undecided.

[Original request and acceptance details](https://github.com/mycodespace-ai/devcapsule/blob/e4ece4aa3eb8aab59bc43184ec46fd2badddda6d/engineering-docs/wip/2026-08-09-project-management/intake/2026-11-24-maintenance-optimize-no-change-builds.md).
