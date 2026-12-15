# GitHub CLI (`gh`) Component Design and Validation Note

Date: 2026-12-14
Workstream: `component-catalog` (`ws-component-catalog/gh`, targeting `release-0.3.1`)
Requirements: `R-PRODUCT-001`, `R-PRODUCT-002`, `R-SCOPE-001`, `R-DOCS-002`

## Shape

```dot
digraph gh_component {
  rankdir=LR; node [shape=box];
  cap [label="Capability: github-cli\n(alias: gh)"];
  comp [label="Component: gh\n(2.107.0, MIT)"];
  stage [label="Offline build stage\ngh-archive-v1\n/opt/gh/bin/gh + LICENSE"];
  slot [label="Checkout slot: gh/config\nGH_CONFIG_DIR=/home/devcapsule/.gh\nmode 0700, durable"];
  secret [label="Optional secret: gh/token\nhost-environment:GH_TOKEN\n(not mounted by default)"];
  cap -> comp;
  comp -> stage;
  comp -> slot;
  comp -> secret;
}
```

- **Capability and component:** Capability `github-cli` maps to component `gh`. `ResolutionMatrix.canonical_name` accepts both `github-cli` and `gh`.
- **License and artifacts:** `gh` is MIT licensed (`Copyright (c) 2019 GitHub Inc.`), so it needs no vendor acquisition consent. Release `2.107.0` tarballs for `linux-amd64` (`3ff57ee1…`) and `linux-arm64` (`2aa49071…`) match `gh_2.107.0_checksums.txt`. The offline recipe `gh-archive-v1` unpacks into `/opt/gh`, keeps `/opt/gh/LICENSE` beside `/opt/gh/bin/gh`, puts `/opt/gh/bin` on `PATH`, and sets `GH_NO_UPDATE_NOTIFIER=1`.
- **Authentication and persistence:** Host `~/.config/gh` is never mounted by default. File-backed credentials and `gh` configuration persist across restarts in checkout-scoped state slot `gh/config` at `/home/devcapsule/.gh` (mode `0700`, exposed via `GH_CONFIG_DIR`). Using a top-level dotdir avoids Docker creating a root-owned `~/.config` parent. Developers may alternatively bind a host token explicitly with `devcapsule project config bind gh/token host-environment:GH_TOKEN`, which never writes token bytes into configuration or repository records.
- **Discovery:** `GhDiscovery` reads `https://api.github.com/repos/cli/cli/releases/latest` through a caller-supplied reader, refuses drafts and prereleases, and verifies that both the platform tarball and `checksums.txt` assets exist before reporting a newer version.

## Validation

The post-merge `linux-amd64` Docker smoke (`tests/integration/test_gh_component.py::test_gh_materializes_offline_and_runs_isolated_as_non_root`) built the revised `gh-archive-v1` Python offline installer against the pinned `gh_2.107.0_linux_amd64.tar.gz` archive on the pinned `recipe-11` base with `network=none`. It ran as `uid/gid 1000:1000`, verified the first-line `gh version 2.107.0 ` banner, `/opt/gh/LICENSE`, removal of `/opt/gh/.build`, isolated config writes under `GH_CONFIG_DIR` without creating `~/.config/gh`, unauthenticated `gh auth status` refusal, and `GH_TOKEN` resolution via `gh auth token`. It exercised one container lifetime with a temporary smoke home.

Offline integration tests also execute the rendered Dockerfile instruction against synthetic archives (checking file modes, license, manuals, exit code, exact first-line version banner, and rejection of `../outside`, `.build/extra`, and symlinks), exercise real CLI declaration and `gh/token` binding without persisting token bytes, and verify `linux-arm64` resolution requires `--unverified`. Live upstream discovery against `https://api.github.com/repos/cli/cli/releases/latest` passed for both `linux-amd64` and `linux-arm64`. Native `linux-arm64` execution, interactive `gh auth login`, cross-restart credential persistence, and an authenticated GitHub API call remain unverified here.
