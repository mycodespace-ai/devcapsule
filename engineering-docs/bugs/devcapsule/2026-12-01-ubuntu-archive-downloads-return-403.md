---
status: closed
severity: blocking
target: 0.3.1
owner: maintenance
opened: 2026-12-01
requirements: [R-PRODUCT-001, R-TOOLS-001]
---

# Ubuntu archive `.deb` artifact downloads fail with `HTTP Error 403: Forbidden`

## Symptom and expected behavior

On a machine whose local artifact cache does not yet hold the pinned Ubuntu
Noble `.deb` packages, launching a project with `--ide xfce4-terminal` or adding
`graphviz` fails during host-side artifact acquisition with:

```text
devcapsule: Cannot download locked artifact 'https://archive.ubuntu.com/ubuntu/pool/.../*.deb': HTTP Error 403: Forbidden
```

Expected: `acquire_artifact` downloads every checksum-pinned archive artifact
served by `archive.ubuntu.com` and `ports.ubuntu.com` on a clean cache and
verifies its SHA-256 digest.

## Environment and reproduction

Reported by the owner on 2026-12-01 across two machines (`project run --ide xfce4-terminal`
on one host and adding `graphviz` on another). Reproduced immediately on
`release-0.3.1` at `4e837df4`:

1. Calling `urllib.request.urlopen(url, timeout=10)` with a bare string URL sends
   Python's default `User-Agent: Python-urllib/3.12` header.
2. Both `https://archive.ubuntu.com/ubuntu/pool/universe/x/xfce4-terminal/xfce4-terminal_1.1.3-1build1_amd64.deb`,
   `https://archive.ubuntu.com/ubuntu/pool/main/p/pcre2/libpcre2-8-0_10.42-4ubuntu2.2_amd64.deb`,
   and `https://ports.ubuntu.com/ubuntu-ports/pool/universe/x/xfce4-terminal/xfce4-terminal_1.1.3-1build1_arm64.deb`
   return `HTTP Error 403: Forbidden` to `Python-urllib/3.12`.
3. Sending an explicit `User-Agent` header (`DevCapsule-artifact-acquisition`)
   to the exact same URLs returns `HTTP 200 OK` and serves the exact SHA-256-pinned
   bytes.

## Cause

Canonical's CDN in front of `archive.ubuntu.com` and `ports.ubuntu.com` rejects
requests carrying Python's default `Python-urllib/*` `User-Agent` with `403 Forbidden`.
While `devcapsule/components/discovery.py` (`DevCapsule-update-check`) and
`devcapsule/images/base.py` (`DevCapsule source verification`) already wrapped
URLs in `urllib.request.Request(..., headers={"User-Agent": ...})`,
`acquire_artifact` in `devcapsule/materialization.py` passed `spec.url` as a bare
string to `urlopen(spec.url, timeout=60)`. Machines that had cached the `.deb`
files before the CDN rule took effect did not hit the network path.

## Fix and evidence

Fixed on branch `ws-maintenance/ubuntu-archive-403` forked from `origin/release-0.3.1`
(`4e837df4`):

- `devcapsule/materialization.py` defines `ARTIFACT_USER_AGENT = "DevCapsule-artifact-acquisition"`
  and passes `Request(spec.url, headers={"User-Agent": ARTIFACT_USER_AGENT})` to
  `urlopen(..., timeout=60)` in `acquire_artifact`. `file://` URIs and HTTP(S)
  redirects continue to work unchanged.
- `tests/unit/devcapsule/test_materialization.py` adds
  `test_acquire_artifact_sends_explicit_user_agent_over_http`, running a local
  `ThreadingHTTPServer` that returns `403 Forbidden` when `User-Agent` is absent
  or starts with `Python-urllib` (verified red before the fix with
  `ArtifactUnavailable: ... HTTP Error 403: Forbidden`, green after).
- Live network verification from `ws-maintenance/ubuntu-archive-403`:
  - `acquire_artifact` into an empty temporary cache downloaded and SHA-256-verified
    `xfce4-terminal` amd64 (`421,350` bytes), `xfce4-terminal` arm64 from
    `ports.ubuntu.com` (`420,708` bytes), and `graphviz` `libpcre2-8-0` amd64
    (`228,546` bytes).
  - Concurrent `GET` probes with `User-Agent: DevCapsule-artifact-acquisition`
    confirmed all **180** pinned `xfce4-terminal` and `graphviz` URLs across
    `linux-amd64` and `linux-arm64` answer `200 OK`.
  - Incidental finding recorded for separate catalog triage: 14 pinned Ubuntu
    WebKitGTK/GStreamer/libsoup `.deb` URLs in the Eclipse native dependency
    closure (`eclipse_native_pin.py` and `linux_arm64_pins.py`) now answer
    `404 Not Found` due to Ubuntu Noble security package rotation.
- Merged into `release-0.3.1` via [PR #82](https://github.com/mycodespace-ai/devcapsule/pull/82)
  at `b0eeb374a2aadbe3deb0e2fecc6059614d1a31ea` and propagated to `main` via
  [PR #83](https://github.com/mycodespace-ai/devcapsule/pull/83) (`6377f785`).
  Pre-candidate `nox -s integration` passed on `b0eeb374` (`471 passed, 19 skipped`,
  including live Docker all-components instantiation with Xfce Terminal and Graphviz).
- Closed on 2026-12-02 after verifying the downloaded public `v0.3.1-rc5`
  `devcapsule.pex` (SHA-256 `3599117c19be673006f40f3dab7474960665dce0ac460436639977c6112bb34f`)
  with an empty `DEVCAPSULE_CONFIG_HOME`: `project init --ide xfce4-terminal` +
  `images build --type environment --network host` downloaded all 13 `xfce4-terminal`
  Ubuntu archive `.deb` artifacts cleanly and built `devcapsule-local-xfce4-terminal:c6b6f7c74c8439217cd4`.

## Close criteria

Close after the PR merges into `release-0.3.1`, propagates to `main`, and a
candidate executable acquires `xfce4-terminal` or `graphviz` cleanly with an
empty artifact cache. Reopen if any `devcapsule` artifact download path sends a
default `Python-urllib/*` header.
