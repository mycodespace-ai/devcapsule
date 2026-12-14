# Design recovery of locked artifacts for the release after 0.3.1

The owner asked for a narrow repair in 0.3.1 and a redesign for the next
release. Project management, please schedule the design and assign an owner.
The user promise spans catalog generation, launcher behavior, project
upgrades, release acceptance and any decision to operate a mirror.

## Start with the user

I have the project lock and a new machine. Can I run the project, or
roll back to it, after the vendor replaces a package? Tell me what to
retain, for how long, and how to recover if an exact dependency is gone.
Never silently change a selection or accept unverified bytes.

## Evidence

Ubuntu rotated the Eclipse libsoup dependencies in November. On December 14
16 of 20 GStreamer, libsoup, WebKit and JavaScriptCore paths probed across
amd64 and arm64 returned 404. Ubuntu Snapshot supplied all 16 original
SHA-256 matches. October 4 missed the newer libsoup pins and November 18
missed the reported GStreamer package. The 0.3.1 fix on
`ws-maintenance/ubuntu-snapshot` tries known dates for existing locks.
See engineering-docs/bugs/devcapsule/2026-12-14-ubuntu-archive-downloads-return-404.md
and the earlier 2026-11-07-eclipse-amd64-libsoup-urls-return-404.md.
A list of dates in launcher code cannot serve as a retention policy.

## Acceptance

- Write the support promise for clean installs, cache reuse, disconnected
  rollback and loss of all sources. Separate integrity from availability.
  Distinguish replay of a lock from a user-approved update.
- Evaluate resolving against signed APT snapshot indexes and recording
  the archive identity, dated path and digest at pin generation. Account
  for separately refreshed packages, old locks and both Linux architectures.
  Compare this with relying on upstream archives, a user-retained bundle
  and a maintained mirror. Identify retention, licensing, source and notice
  obligations before promising redistribution of any artifact.
- Specify actionable failure and recovery when the exact bytes disappear,
  including the path to review and accept a new lock. Cover security
  updates and revocations separately from ordinary archive rotation.
- Define executable tests for live pool rotation, missing snapshots, cache
  hits, wrong hashes, unchanged old locks and explicit refresh. Include
  clean-cache verification on release candidates and concise user docs.

Return a recommendation and the decisions needed from the owner.
