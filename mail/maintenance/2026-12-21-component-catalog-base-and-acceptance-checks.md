# Catalog evidence for the base refresh

[PR #124](https://github.com/mycodespace-ai/devcapsule/pull/124) updates 13 AMD64 components.
[Native results and commands](https://github.com/mycodespace-ai/devcapsule/blob/46b81407/engineering-docs/wip/2026-08-30-component-catalog/2026-12-21-note-040-catalog-validation.md)
cover the current base only. The owner assigned the base refresh and
candidate checks to maintenance in the
[work order](https://github.com/mycodespace-ai/devcapsule/blob/9835b1fe2ef2ae670ff2ecc592ac34fcf347d865/engineering-docs/work-orders/2026-12-21-040-catalog-and-base-refresh.md).

An offline non-root run of the published AMD64 digest
`sha256:d7047ced8556cd35964fcc058a1101cf2b5b202f7a5daa2fdd434dcda5ed82c9`
reported Temurin 25.0.4+7, Node 22.23.1, postgresql-client-16
16.15-0ubuntu0.24.04.1 and python3.12 3.12.3-1ubuntu0.17.
The [survey](https://github.com/mycodespace-ai/devcapsule/blob/9835b1fe2ef2ae670ff2ecc592ac34fcf347d865/engineering-docs/wip/2026-08-09-project-management/2026-12-21-note-0-4-0-component-review.md)
identifies newer revisions. Native ARM64 was unavailable here.
No base image or release ref changed.

Acceptance means including these results in the base comparison, inspecting
ARM64 natively and returning the refreshed digests for catalog checks.
Carry forward the real profile, licence, authenticated agent and downloaded
candidate checks. Keep owner approval separate from smoke results.
