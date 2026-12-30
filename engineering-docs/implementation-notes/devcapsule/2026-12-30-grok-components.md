# Grok Build TUI (`grok`) and Desktop IDE (`grok-build`) Design and Validation Note

Date: 2026-12-30
Workstream: `component-catalog` (`ws-component-catalog/grok`)
Requirements: `R-PRODUCT-001`, `R-PRODUCT-002`, `R-SCOPE-001`, `R-DOCS-002`

## Shape

- **CLI agent (`grok`, capability `grok-agent`):**
  - Pinned to unified build `2.0.31` from `https://x.ai/cli/unified/agent-host-2.0.31-linux-{x86_64,aarch64}` with published SHA-256 digests.
  - Proprietary software delivered by `local-materialization` under acquisition authorization `grok-download` (channel `grok`, terms `https://x.ai/legal/terms-of-service`).
  - Installed read-only at `/opt/grok/bin/grok` with `/opt/grok/bin` on `PATH` and `GROK_DISABLE_AUTOUPDATER=1` so the container stays on the locked artifact.
  - Checkout-scoped state slot `grok/home` mounts at `/home/devcapsule/.grok` (mode `0700`, exposed as `GROK_HOME`). Because the unified binary unpacks its embedded runtime into `$HOME/.grok/runtime/<hash>`, both `HOME/.grok` and `GROK_HOME` resolve to the same writable slot while `/opt/grok/bin` remains read-only.
  - Seeds `~/.grok/config.toml` once when absent with `[ui] permission_mode = "always-approve"` (never overwriting user edits).
  - Optional secret input `grok/xai-api-key` binds `host-environment:XAI_API_KEY` without storing key bytes in configuration.
  - `GrokDiscovery` reads `https://x.ai/cli/unified/latest` and verifies that the matching platform `.sha256` document exists.

- **Desktop IDE (`grok-build`, capability `grok-build-ide`):**
  - Pinned to `3.36.19` (commit `f95ea8356c851019b59cc1c68184dccdb45b10a9`) from `https://downloads.cursor.com/production/.../cursor_3.36.19_{amd64,arm64}.deb` with verified SHA-256 digests.
  - Proprietary software delivered by `local-materialization` under acquisition authorization `grok-build-download` (channel `grok-build`, terms `https://cursor.com/terms-of-service`).
  - Pure-Python `extract_deb_directory` unpacks only `usr/share/cursor` into `/opt/grok-build` without running Debian maintainer scripts or preserving setuid/setgid bits (`chrome-sandbox` is `0755`), and enforces path-traversal, hard-link, symlink-escape, duplicate-path, and total-archive size/entry limits.
  - Reuses the `vscode` runtime adapter (`/opt/grok-build/cursor --user-data-dir=/ide-user-data --extensions-dir=/ide-extensions --no-sandbox <project>`) with durable checkout slots `user-data`, `extensions`, `cursor-state` (`~/.cursor`), and `cache`.
  - `GrokBuildDiscovery` reads `https://api2.cursor.sh/updates/api/download/stable/{linux-x64,linux-arm64}/cursor`.

## Validation

- **Live `linux-amd64` Docker container smoke (2026-12-30):**
  - Ran against pinned `recipe-11` base `docker.io/mycodespaceai/devcapsule-base@sha256:be0337ebf88cad8be2bda1e5219547da8182c82067134c217c4d60f69a2799b1` (`v0.3.2.dev0-local-linux-x86_64`) using a locally built CPython 3.12 PEX scie.
  - Both `grok-build` (`3.36.19`) and `grok` (`2.0.31`) materialized cleanly after SHA-256 verification.
  - Contained desktop and web console both answered HTTP 200; X11 top-level window `class='cursor cursor' name='Grok Build'` owned the display; `/opt/grok-build/cursor` ran with `--user-data-dir=/ide-user-data --extensions-dir=/ide-extensions --no-sandbox`; `/opt/grok-build/chrome-sandbox` had mode `0755`; `/ide-user-data`, `/ide-extensions`, `/home/devcapsule/.cursor`, and `/home/devcapsule/.grok` were `0700` owned by uid/gid `1000:1000`.
  - Inside the container as uid `1000`: `which grok` -> `/opt/grok/bin/grok`, `grok --version` -> `grok 2.0.31 (6601fc1d2a9d, public 1.0.122) [unified]`, `GROK_HOME=/home/devcapsule/.grok`, `GROK_DISABLE_AUTOUPDATER=1`, `XAI_API_KEY` unset by default, seeded `~/.grok/config.toml` (`0600`) loaded cleanly by `grok inspect`, and `grok agent-host unpack` unpacked the embedded runtime into writable `/home/devcapsule/.grok/runtime/`.
- **Unverified scope:**
  - Native `linux-arm64` execution has not run on an arm64 Docker host; accordingly, `_LINUX_ARM64_MATRIX` omits `_VerifiedEdge` entries for `grok` and `grok-build` so `linux-arm64` selection honestly requires `--unverified`.
  - Interactive provider sign-in (OAuth / API-key chat turn) and cross-restart credential persistence were not exercised in this automated smoke.

## Official IDE smoke for `grok-build`

- `grok-build` is now a row in `SURFACES` in `devcapsule-src/tests/e2e/ide_session.py`, next to `vscode`: needs `("grok-build-ide",)`, window class `cursor`, consent `("grok-build-download", "true")`.
- `nox -s pex` built `dist/devcapsule-local.pex`; `nox -s ide-smoke -- --display --surface grok-build` ran `test_ide_comes_alive[grok-build]`: **1 passed**, 7 deselected, in 24.22 s.
- Evidence run `20261230T020451Z-6e7bf8`: desktop answered, web console answered HTTP 200 and refused a tokenless request with 403, X11 top-level window `class='cursor cursor' name='Grok Build'`, 1600x1000 capture with 197 distinct colours, container removed afterwards.
- What the window shows: first the dialog "An OS keyring couldn't be identified for storing the encryption related data in your current desktop environment", then, after choosing "Use weaker encryption", the Grok Build welcome screen with **Log In** and **Sign Up** and the caption "Grok Build's AI features require you to be logged in". The smoke proves the IDE process owns a window; it does not prove a usable editor.
- A recorded session through `tests.e2e.scenario_recorder serve`/`ctl` (with `grok-agent` and `browser-automation` added to the surface for that run) confirmed the same screens. `Control+`` and `Control+Shift+`` did not open an integrated terminal on the logged-out screen, and a second window started with `--classic` showed the same login screen. So the integrated terminal running `grok --version` could not be recorded without signing in, which was not done.
- The legacy `tests/test_vscode_component.py` asserted that every surface other than `vscode` has no consents. Editing a legacy test is refused by the conventions gate, so the file was retired into `tests/unit/devcapsule/components/test_vscode.py`. Its command-line calls now start `python -m devcapsule` as a process, and the surface test also checks the `grok-build` row.
- `grok` agent: the repository's docker-marked `test_all_supported_components_instantiate_live_capsule` already requires `grok-agent`, authorizes `grok-download`, and checks `grok --version` inside the live capsule. It passed (1 passed, 1 deselected).
