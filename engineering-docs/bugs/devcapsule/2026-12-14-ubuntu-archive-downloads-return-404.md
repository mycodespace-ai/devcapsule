---
status: closed
severity: major
target: 0.3.1
owner: maintenance
opened: 2026-12-14
closed: 2026-12-22
requirements: [R-PRODUCT-001]
---

# Eclipse acquisition fails after Ubuntu replaces locked packages

## Reproduction and evidence

Launch a Linux amd64 project requiring Eclipse with an empty artifact cache
and the 0.3.1 catalog. The launcher should acquire the exact locked IDE
dependencies. On December 14 the owner saw HTTP 404 for
[the GStreamer base plugins](https://archive.ubuntu.com/ubuntu/pool/main/g/gst-plugins-base1.0/gstreamer1.0-plugins-base_1.24.2-1ubuntu0.5_amd64.deb).
The launch stops before the offline installation.

Of 20 GStreamer, libsoup, WebKit and JavaScriptCore URLs checked across
amd64 and arm64, six GStreamer and two libsoup URLs per architecture
returned 404. The same paths worked in Ubuntu snapshots. This is consistent
with pool rotation, as in the [November libsoup incident](2026-11-07-eclipse-amd64-libsoup-urls-return-404.md).
The [earlier 403](2026-12-01-ubuntu-archive-downloads-return-403.md) had a different cause.

## Fix and verification

On `ws-maintenance/ubuntu-snapshot`, a 404 for a SHA-256-pinned Ubuntu
archive or ports package triggers lookup of the identical pool path in
[Ubuntu Snapshot](https://snapshot.ubuntu.com/). Only another 404 advances
to the next date. The original lock identifies the artifact and supplies
the digest. A different archive response cannot authorize an upgrade.

All 16 missing packages downloaded into empty caches with the expected
SHA-256 and were reused on a second acquisition. The reported file was
721,012 bytes with SHA-256
`2371d7571762fb78f6ec693d2a33c601521a216144a3be2e24b4e9bec9548ed1`.
A deliberately incorrect digest left no cached or partial download.
These checks cover package acquisition on both architectures.

The owner also reported long silences after the first Eclipse formation
message. A reproduced checkout locked 66 native dependencies. The launcher
now logs each acquisition and snapshot retry before the request. Long
steps repeat with elapsed time every ten seconds during project launch.

The launcher opens its session log before image acquisition. During a
long download, check that `project diagnose` reports `preparing` in another
terminal. Check that the attached session continues in that same log.
Close after a downloaded release candidate acquires Eclipse from an empty
cache with the original project lock. Snapshot retention is external.
If all dates miss, report the attempted locations and fail the download.

## Verified on 2026-12-22

The [published RC2](../../releases/v0.4.0/README.md#rc2-published-on-2026-12-22)
launched Eclipse 2026-09-R from an empty artifact cache on Linux AMD64.
The RC9 project lock remained byte-identical. The launcher reported
progress and retries, and diagnosis showed `preparing` during acquisition.
The old GStreamer 1.24.2-1ubuntu0.5 package matched its pinned SHA-256
(721,012 bytes). The desktop responded and the Eclipse window appeared.

Reopen if the same locked package remains available on a configured
snapshot and acquisition still fails or stores bytes with the wrong digest.
