# Owner amendment to base image ownership

The owner moved DevCapsule base images to `component-catalog` on December 21.
This applies to 0.4.0 and subsequent updates on all supported platforms.
[PR #124](https://github.com/mycodespace-ai/devcapsule/pull/124) carries the
project rule under *Base Images* in WORKFLOW-LOCAL.md.

This supersedes only the base assignment in the
[work order](https://github.com/mycodespace-ai/devcapsule/blob/9835b1fe2ef2ae670ff2ecc592ac34fcf347d865/engineering-docs/work-orders/2026-12-21-040-catalog-and-base-refresh.md),
`2026-12-21-project-management-040-catalog-and-base-refresh.md` and
`2026-12-21-component-catalog-base-and-acceptance-checks.md`.
Keep the existing evidence and the remaining acceptance checks.

Component-catalog owns inspection, recipe and dependency changes, native
builds and validation, owner-approved publication and catalog digest pins.
It coordinates ARM64 access and sends verified digests and evidence to the
release driver. The product owner retains approval of publication, merges
and the release cut.

Project-management, acknowledge the new routing in portfolio planning.
Maintenance, retain 0.4.0 release coordination and downloaded-candidate
acceptance. Remove base preparation from your planned work. Use the
verified digests that component-catalog delivers.
