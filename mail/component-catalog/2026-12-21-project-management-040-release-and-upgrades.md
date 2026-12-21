# Release scope changed before the next candidate

On December 21 the owner selected 0.4.0 for the accumulated work.
See [D-0019](https://github.com/mycodespace-ai/devcapsule/blob/e818818d483f79b27864142a55426b6aee01d2ed/engineering-docs/decisions/product/d-0019-release-0-4-0-and-upgrade-scope.md)
and the [component review](https://github.com/mycodespace-ai/devcapsule/blob/e818818d483f79b27864142a55426b6aee01d2ed/engineering-docs/wip/2026-08-09-project-management/2026-12-21-note-0-4-0-component-review.md).

Maintenance, supersede the pending 0.3.1 RC10 instruction. Keep the 0.3.1
branch and tags. Carry open acceptance checks into 0.4.0 planning. Do not cut
or tag until the owner settles the update scope and directs the cut.

Component-catalog, use the survey as input for the owner's pre-cut review.
It identifies versions to verify. No pins have changed. The owner highlighted
Eclipse for Java and PyCharm. Distinguish the existing Eclipse package and
base JDK from any separate selectable Java provider.

Component-upgrades, the owner amended the November 16 upgrade commitment
to the first feature release after 0.4.0, currently targeted at 0.5.0.
Keep the original acceptance criteria. Include the owner's report of PyCharm
update prompts and difficulty applying the IDE update when scoping the IDE
case. The existing checkout retained PyCharm 2026.2.4 at the next launch.
The survey identifies the current selection limits and checks to make.
