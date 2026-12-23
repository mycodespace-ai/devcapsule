# DevCapsule 0.4.0 catalog checks on Linux AMD64

```dot
digraph catalog {
    rankdir=LR
    "embedded-40" -> "embedded-41" -> "Current base checks" -> "Refreshed base checks" -> "Candidate acceptance"
    "Existing locks" -> "Current base checks"
}
```

On 2026-12-21 we tested the [13 requested updates](https://github.com/mycodespace-ai/devcapsule/blob/9835b1fe2ef2ae670ff2ecc592ac34fcf347d865/engineering-docs/work-orders/2026-12-21-040-catalog-and-base-refresh.md).
The [survey](https://github.com/mycodespace-ai/devcapsule/blob/9835b1fe2ef2ae670ff2ecc592ac34fcf347d865/engineering-docs/wip/2026-08-09-project-management/2026-12-21-note-0-4-0-component-review.md)
records the vendor feeds and the comparison with main at `0e858612`.
[Catalog revision e77a0e02](https://github.com/mycodespace-ai/devcapsule/blob/e77a0e02/devcapsule-src/devcapsule/resolution_matrix.py)
records the exact URLs, SHA-256 values and dependency tables.
[Harness revision e2675b83](https://github.com/mycodespace-ai/devcapsule/commit/e2675b83)
updates the UI checks. We left VSCodium and Xfce Terminal unchanged.

We used the development PEX built from `8df94c7c` with the catalog changes
before final edits to evidence text and pin declarations.
Its SHA-256 was `afb47274aa687ab6bbba8eb76253cd994c59fcf9dce472e16db88f2689307abe`.
These runs used rootless Docker on native Linux AMD64. The Ubuntu 24.04
recipe 11 base was `docker.io/mycodespaceai/devcapsule-base@sha256:d7047ced8556cd35964fcc058a1101cf2b5b202f7a5daa2fdd434dcda5ed82c9`.

## Results

| Component | New pin | Integrity check | Observed result |
|---|---|---|---|
| Eclipse Java | 2026-12-R | Eclipse SHA-512 | JDT compiled HelloTime. The debugger stopped at line 6. Step-over exposed the variables. The console printed the greeting and the process exited with zero. |
| PyCharm | 2026.3.2 | JetBrains SHA-256 | Fresh and reused state reached the agreement window. See the profile check below. |
| IntelliJ IDEA | 2026.3.2 | JetBrains SHA-256 | Agreement window, browser display and in-capsule Chromium passed. |
| Rider | 2026.3.2 | JetBrains SHA-256 | Agreement window and browser checks passed. The checkout selected SDK 11.0.101. Its CLI built and ran Smoke.csproj without NuGet sources. |
| VS Code | 1.151.1 | Microsoft SHA-256 | Saved an edit through noVNC, read it back from disk and listed built-in extensions in restricted mode. |
| Codex | 0.179.0 | npm SHA-512 for wrapper and Linux package | Listed features. The app server ran a local file write and read offline with the seeded configuration. |
| Claude Code | 2.1.353 | Vendor manifest SHA-256 | Verified version and listed MCP servers. |
| Antigravity CLI | 1.6.1 | Vendor manifest SHA-512 | Verified version, help and default mode. |
| .NET SDK | 10.0.405 and 11.0.101 | Microsoft SHA-512 | Each SDK created, built and ran its own console project offline as UID 1000. |
| Playwright | 1.66.1 | PyPI wheel digest and browser manifest | Headless Chromium loaded a page and read its heading. Revision 1260 pins both Chromium archives. FFmpeg 1013 encoded the Eclipse recording. |
| Graphviz | 16.1.3 | Published source SHA-256 | Offline build. UID 1000 rendered dot SVG, PNG and PDF, neato SVG and sfdp SVG. |
| GitHub CLI | 2.108.0 | Release checksum list | Offline non-root install and version checks passed. |
| Google Cloud CLI | 596.0.1 | See archive comparison below | Offline non-root install and version checks passed. |

We computed both Chromium digests from the version-specific downloads.
The Playwright browser manifest names the revision. It supplies no independent digest.
The recorder forced VP8. FFmpeg 1013 provides VP9 only. The WebM muxer now selects the available encoder.

Google publishes a checksum for the rolling archive. Its SHA-256 matched
`77015f376a25d58a628cb6ccffd7f3341a62a09739d1a42689820a9e2c996eec`.
The versioned gzip has different bytes. Both uncompressed tar streams hashed to
`94b38b68c5196bf8ad2666e44a0cd3aed8b159a70ce0711bafbd9e755e20b35c`.
All 37,203 entries matched. The pin uses the versioned download and its own SHA-256.

## Existing projects and personal state

We compared all earlier tables against main. All 51 AMD64 and 36 ARM64
pins matched exactly. All 12 previous golden locks matched their component
tables and produced identical compatibility reports. We regenerated the
fixtures with `python scripts/regenerate-golden-locks.py`. The repository's
shared configuration and development lock did not change.

A disposable project initialized with the CLI from `78f0c0f5` selected
PyCharm 2026.2.4. The new PEX launched that version. A fresh selection of
the same IDE retained the pin. The follow-project preview showed no difference.
The component preview command excludes IDEs.

In that test checkout only, selecting Xfce Terminal and then selecting
PyCharm again resolved 2026.3.2. Stopping the old container left a config
lock. We confirmed the container was gone and moved only that test lock.
The new installation reported 2026.3.2. Markers in the configuration,
plugins and home directories survived. This does not establish a general
migration procedure. No personal profile or credentials were used.

We verified the three agents' default settings and persistent state markers
across a second launch. The optional Codex inner sandbox failed at
`pivot_root`. DevCapsule leaves that sandbox off by design. The normal
local command check passed. Authenticated model actions remain untested.

## Reproduction and limits

From `devcapsule-src`, use the environment in WORKFLOW-LOCAL.md.
Use distinct scratch directories for pytest and set
`DEVCAPSULE_PEX_UNDER_TEST` to the built executable for live tests.

```sh
python -m nox -s build
python -m nox -s tests
python -m pytest -q --no-cov -m 'not docker' tests/test_scenario_recorder.py tests/integration/{test_all_components_instantiation,test_capability_minimums,test_capability_policy,test_resolution_matrix,test_project_init,test_gh_component,test_gcloud_component,test_graphviz_component}.py
python -m pytest -q --no-cov -m docker tests/integration/{test_gh_component,test_gcloud_component}.py
DEVCAPSULE_ALL_COMPONENTS_SURFACE=eclipse python -m pytest -q --no-cov -m docker tests/integration/test_all_components_instantiation.py
python -m nox -s ide-smoke -- --display --surface pycharm --surface vscode --surface intellij --surface rider
python -m nox -s ide-smoke -- --display --surface eclipse --scenario eclipse-hello-time-debug
python scripts/graphviz-component-smoke.py --platform linux-amd64 --cache "$HOME/.cache/devcapsule" --report /tmp/graphviz.json
```

The build passed 4,194 tests with one expected failure and one unexpected pass.
The separate unit session passed. Diff coverage was 23 of 23 measured production lines.
The web console passed 511 tests. The website submodule was absent, so the
gate skipped its contract. The focused run passed 313 tests. Both CLI
install tests and the all-components capsule passed. We reran Rider and
Eclipse separately with the smoke environment after fixing their checks.

The original replay finished inside a file picker. The new one checks for
the compiled class and launch file. We also inspected the debugger and final
console screenshots. The 42-step recording has 350 frames. Its local path is
`devcapsule-src/tests/e2e/evidence/eclipse-hello-time-debug/scenario-video.webm`.
Its SHA-256 is `fdfcd4ffdad4d45d54e5d3bc70475979a9404c331cb8fa06d3217f4accc70c78`.

The owner still needs to check licensed IDE use, real profile migration,
update prompts and authenticated agent actions. We accepted no licence.
Native ARM64 evidence is unavailable here. Keep the existing ARM64 pins.
Component-catalog owns refreshed bases. Maintenance owns release acceptance. Repeat live checks
on the new digests and the downloaded candidate. Recheck vendor channels then.
