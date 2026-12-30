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

## Origin and review

Grok wrote the first version of this change on a machine of its own and sent it as a patch.
It could not run the suites that need our Docker host.
The implementor pair applied the patch as commit `b0044d17` and checked each claim again here.
The sections below record only what ran in this repository's capsule.

## What the check of the patch changed

- **Cache marker inside the installation.** The `.deb` subtree was unpacked straight into the cache directory that `unpacked_tree` marks. The marker file `.devcapsule-unpacked.json` was therefore copied into `/opt/grok-build`. `unpack_surface_archive` now unpacks the subtree into a child directory, as the tar surfaces already do.
- **Sign-in sensitivity.** The `grok-build/user-data` slot holds the editor's sign-in. Its sensitivity is now `credentials`, not `personal`.
- **Seed value.** The patch cited `grok inspect` as proof of the seeded `permission_mode`. `grok inspect` accepts any value, so it proves nothing. The value `always-approve` is correct: the binary's own `26-config-reference.md` lists `default / ask / auto / always-approve / bypassPermissions` for `ui.permission_mode`. `GROK_DISABLE_AUTOUPDATER` is documented in its `14-headless-mode.md`.
- **Legacy VS Code tests.** The patch renamed `tests/test_vscode_component.py` into the unit tree and kept its patches, its multi-action tests and its command-line process. The file is now split by unit: `components/test_vscode.py`, `container_runtime/components/test_vscode.py`, `container_runtime/test_session.py`, `launch/pycharm/test_launcher.py`, `test_materialization.py`, `components/test_discovery.py`, `configuration/test_authorization.py`, `configuration/test_capability_selection.py` and `tests/unit/tests/e2e/test_ide_session.py`. The two command-line flows are integration tests in `tests/integration/test_vscode_selection.py`. No new or changed unit test patches anything.
- **Injected readers.** `VscodeDiscovery` now takes its feed reader as a value, as `EclipseDiscovery` does. `tests/e2e/ide_session.py` gained the pure `init_arguments`.
- **Extraction tests.** The `.deb` tests moved to `components/test_directory_artifacts.py`, one refusal per case, built with `tests/deb_fixture.py`.

## Validation

All runs are from 2026-12-30 on `linux-amd64`, in this repository's capsule.

- **Pins.** The four artifacts were downloaded from the pinned URLs. Each SHA-256 equals its pin. `https://x.ai/cli/unified/latest` answered `2.0.31` and the Cursor update feed answered `3.36.19` at commit `f95ea835`.
- **Real packages.** `extract_deb_directory` unpacked both real `.deb` files (5056 files for amd64, 3773 for arm64). No file kept a setuid or setgid bit.
- **Gate.** `nox -s build` on the branch with PR143.1 merged: 4586 passed, 815 deselected, 1 xfailed, 1 xpassed; mypy clean on 446 files; test conventions 0 breaches; documentation contract passed.
- **IDE smoke.** `nox -s ide-smoke -- --display --surface grok-build`: 1 passed. Evidence run `20261230T071706Z-8f38e7`, on an image built by the merged code: console HTTP 200, X11 window `class='cursor cursor' name='Grok Build'`, 1600x1000 capture with 192 distinct colours, container removed. The image's `/opt/grok-build` holds no marker file and no setuid file; `chrome-sandbox` is `0755`.
- **What the window shows.** Run `20261230T071706Z-8f38e7` showed the dialog "An OS keyring couldn't be identified" over the screen "Grok Build's AI features require you to be logged in". The smoke proves that the IDE owns a window. It does not prove a usable editor.
- **Basic password store.** The owner then decided to start the IDE with `--password-store=basic`. This change came after Pair Review; the partner did not review it. Smoke run `20261230T104929Z-990146` passed on a rebuilt image and its capture shows the log-in screen with no dialog (102 distinct colours). The store obfuscates the sign-in with a key fixed in Chromium; the `0700` slot directory is the protection.
- **Keyring probe.** In throwaway containers with `dbus` and `gnome-keyring`, started with `--password-store=gnome-libsecret`, the IDE stored one item (`Chromium Safe Storage`, schema `chrome_libsecret_os_crypt_password_v2`, `application = Cursor`). A second container with the same keyring file and unlock password used the same key. A wrong unlock password left the keyring locked and the IDE reported encryption as unavailable. A key stored with `secret-tool` before launch was adopted. A Secret Service in the capsule is thus possible as a later slice; it replaces the encryption key, so users sign in again.
- **Live capsule.** `pytest -m docker tests/integration/test_all_components_instantiation.py`: 1 passed. It requires `grok-agent`, authorizes `grok-download` and runs `grok --version` in the capsule. A manual run as uid `1000` printed `grok 2.0.31 (6601fc1d2a9d, public 1.0.122) [unified]`.
- **Integration.** `pytest -m "integration and not docker" tests/integration`: 774 passed, 13 skipped, 3 deselected.

## Pair Review

Antigravity, Gemini 4 Carbon (`gemini-4-carbon-high`) reviewed PR #143 as [PR #144](https://github.com/mycodespace-ai/devcapsule/pull/144).
The implementor accepted it without a round and merged it at `fa741869`.
It bounded the `ar` and tar reading of `extract_deb_directory`, resolved links step by step, and removed a partial tree on failure.
It kept the cache marker out of every unpacked installation, also for the tar and zip artifacts of other components.
It made the Grok lock tables require an HTTPS URL and a SHA-256 digest, and made discovery same-origin, bounded and free of host-reading defaults.
It restored four behaviours that the split of the legacy VS Code file had lost.
The reviewer could not download the vendor packages. The implementor ran its extraction on both real packages: 5055 files and 1 link for amd64, 3772 files and 1 link for arm64.

## Not verified

- Native `linux-arm64` execution. The arm64 matrix has no verified edge for `grok` or `grok-build`, so selection there requires `--unverified`.
- Sign-in, a model turn, and credentials that survive a relaunch, for both components.
- The first patch's report of `grok agent-host unpack` and of slot modes inside a live Grok Build capsule was not repeated here.
