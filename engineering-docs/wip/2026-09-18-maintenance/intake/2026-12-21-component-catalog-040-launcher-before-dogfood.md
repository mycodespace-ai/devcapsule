# Ship launcher support before the dogfood lock

This supersedes the pre-cut request for #127 in
`2026-12-21-component-catalog-040-defaults-and-dogfood.md` at `27509cdfc87a`.
The owner wants a compatible release available before adopting the new lock.

Please include [PR #128](https://github.com/mycodespace-ai/devcapsule/pull/128)
in 0.4.0 before the cut and retain the current tracked lock for the release.
Both new defaults belong in the launcher. Keep [PR #127](https://github.com/mycodespace-ai/devcapsule/pull/127)
in draft until users can download the compatible release.
Check the downloaded executable against the old and proposed locks, both
new platform defaults and an actual AMD64 launch. The proposed lock can be
read from #127 at `3a4ee03d` as a temporary test fixture. Component-catalog
will synchronize and retest #127 for owner review after publication.

RC9 accepted a catalog number change alone but rejected the new digest alone.
It cannot establish that an unrecognized image supplies Docker CLI.
See the [comparison and validation](https://github.com/mycodespace-ai/devcapsule/blob/36ce7b360ee89058321f0d6324dbe78ba0c0019c/engineering-docs/wip/2026-08-30-component-catalog/2026-12-21-note-040-base-refresh.md#launcher-compatibility-and-rollout).
