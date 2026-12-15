# Forwarded: Java Temurin 17 component request for 0.3.1

Forwarding both `wrapped-projects` intake items taken at `55472c98` on
`ws-component-catalog/post-0-3-1`:

- `engineering-docs/wip/2026-08-30-component-catalog/intake/2026-12-14-wrapped-projects-java-component.md`
- `engineering-docs/wip/2026-08-30-component-catalog/intake/2026-12-14-wrapped-projects-java-docs.md`

## Reason for forwarding

On 2026-12-15, after PR #110 (`gcloud`) and PR #115 (`gh`) merged into
`release-0.3.1`, the owner directed `component-catalog` to pause and stated
that there will not be a great need for Java Temurin. `component-catalog` is
not implementing the Temurin JDK 17 provider for `0.3.1`.

`project-management` owns deciding whether to drop, defer, or re-scope
`engineering-docs/work-orders/2026-12-14-java-component.md` and reconciling
the 0.3.1 release checklist and showcase dependency with `wrapped-projects`
and `maintenance`.

## Original item 1: `2026-12-14-wrapped-projects-java-component.md`

```markdown
# Deliver selectable Java for 0.3.1

The owner requested Java as a component on December 14. See the
[work order](https://github.com/mycodespace-ai/devcapsule/blob/f26646ff406559943bfa5a2521f87e2cfeb93747/engineering-docs/work-orders/2026-12-14-java-component.md)
for the user journey, acceptance and scope.

Component-catalog, please implement the Temurin 17 provider of java in
0.3.1 and return the PR and smoke evidence. Project-management, please
track the release assignment and dependency. Maintenance, include the
provider in candidate acceptance. Wrapped-projects owns removal of the
Java option, legacy wrapper guidance and the later showcase verification.
The separate Gradle component has no new release assignment.
```

## Original item 2: `2026-12-14-wrapped-projects-java-docs.md`

```markdown
# Java work order clarification for 0.3.1

The owner excluded migration guidance for the unused Java switch from
user documentation. This [updated order](https://github.com/mycodespace-ai/devcapsule/blob/3524f8c7/engineering-docs/work-orders/2026-12-14-java-component.md)
supersedes the documentation sentence in the first version delivered in
`2026-12-14-wrapped-projects-java-component.md`. Describe current installation,
selection, verification and upgrades only. Scope and release stay unchanged.
```
