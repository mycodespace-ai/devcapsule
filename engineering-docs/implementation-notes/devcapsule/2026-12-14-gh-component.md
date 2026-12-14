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
- **Authentication and persistence:** Host `~/.config/gh` is never mounted by default. Interactive `gh auth login` credentials and `gh` configuration persist across restarts in checkout-scoped state slot `gh/config` at `/home/devcapsule/.gh` (mode `0700`, exposed via `GH_CONFIG_DIR`). Using a top-level dotdir avoids Docker creating a root-owned `~/.config` parent. Developers may alternatively bind a host token explicitly with `devcapsule project config bind gh/token host-environment:GH_TOKEN`, which never writes token bytes into configuration or repository records.
- **Discovery:** `GhDiscovery` reads `https://api.github.com/repos/cli/cli/releases/latest` through a caller-supplied reader, refuses drafts and prereleases, and verifies that both the platform tarball and `checksums.txt` assets exist before reporting a newer version.

## Validation

Recorded in `devcapsule-src/tests/unit/devcapsule/components/test_gh.py`, `test_gh_discovery.py`, `test_materialization.py`, and `devcapsule-src/tests/integration/test_gh_component.py`. Live Docker checks on `linux-amd64` verify offline materialization on the pinned `recipe-11` base, non-root `uid/gid 1000:1000` execution, `/opt/gh/LICENSE`, `GH_CONFIG_DIR` persistence without `~/.config/gh`, unauthenticated `gh auth status` refusal, and `GH_TOKEN` resolution via `gh auth token` (plus an authenticated `gh auth status` + `gh api repos/cli/cli` check when `GH_TOKEN` is supplied on the host). Native `linux-arm64` runtime execution remains unverified until an arm64 runner exercises it.
