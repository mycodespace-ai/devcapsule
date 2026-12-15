# Pair Review Assessment: `ws-component-catalog/gh` (`gh` component for 0.3.1)

**Accepted at `8d1dab11` (Antigravity + Gemini 4 Neon, no round needed).**

## Review Context

- **Implementor pair:** Antigravity + Gemini 4 Neon (`ws-component-catalog/gh`, `5f9db740`, brief `861720b2`)
- **Review partner pair:** Codex + GPT-6.2 Astra (`ws-component-catalog/gh-review`, `8d1dab11`, high reasoning effort, thread `01a274b4-0669-73d3-b1dd-ea9e413dfa9a`; model selected by the owner after Codex `0.167.0` refused `gpt-6.3-astra` on this ChatGPT account)
- **Delivery:** Branch-based Pair Review over SSH (owner-approved because `/opt/xtras/miniconda3/envs/gh/bin/gh` is absent in this capsule)

## Finding-By-Finding Assessment

1. **Shared release coordinate validation (`gh_release.py`, `gh.py`, `gh_discovery.py`):** Real defect, minimal fix. Catching `ValueError` on malformed URL ports and validating authority, path traversal, escape sequences, and three-part versions uniformly across lock and discovery prevents uncaught parser exceptions and prefix-only asset checks.
2. **Offline Python archive installer (`_INSTALL_ARCHIVE` in `gh.py`):** Real improvement, well-tested. Replacing `tar ... | grep -F` removes shell pipe exit-code masking, rejects links/traversal/`.build` entries, strips special mode bits (`0o755` on `bin/gh`, `0o644` elsewhere), checks non-empty `/opt/gh/LICENSE`, and verifies exact first-line banner plus zero exit code.
3. **Runtime template construction (`gh.py`):** Clear simplification. Using `dataclasses.replace` removes the duplicate parse and `# pragma: no cover` guard.
4. **CLI token-binding verification & Docker smoke (`test_gh_component.py`, `test_all_components_instantiation.py`):** Real security and fidelity improvements. Checking real checkout records and `config show --json` proves `GH_TOKEN` bytes stay out of all persisted files, passing `-e GH_TOKEN` avoids leaking a real token into `docker run` argv, and checking the banner prefix prevents substring false positives.
5. **Unit-test hygiene (`test_gh.py`, `test_gh_discovery.py`, `test_materialization.py`):** Directly satisfies *Unit Tests* rules 1–4. Moving shipped-pin checks to integration, splitting multi-operation assertions into single-action Hoare triples with synthetic versions, and testing `surface_materialization_spec` directly remove non-bug failure modes.
6. **Docs & validation note precision (`capabilities.md`, `2026-12-14-gh-component.md`):** Accurate wording distinguishing system credential store versus file-backed tokens and exact smoke scope.

## Post-Merge Verification

Merged `ws-component-catalog/gh-review` (`8d1dab11`) into `ws-component-catalog/gh` at `83766899`. Verified on the merged branch:
- `mypy devcapsule tests`: 413 files, 0 issues
- `validate_unittests_follow_conventions.py`: 0 breaches (114 convention files, 89 legacy files / 1,099 legacy tests)
- `bump-version.py --check` (`0.3.1`) and `config_syntax_diagram.py --check`: passed
- Full unit suite: 4,043 passed, 1 skipped, 1 xfailed, 1 xpassed (1 known pre-existing `uid=0` legacy test in `tests/test_recursive_host.py::test_staging_cleans_up_after_preparation_failure` excluded); advisory diff coverage vs. `origin/release-0.3.1`: **99%** (127/128 lines; 100% on `catalog.py`, `gh_discovery.py`, `gh_pin.py`, `gh_release.py`, `resolution_matrix.py`; 100% branch coverage on `gh*.py`, only `gh.py:62` missed)
- `nox -r -s smoke docs-contract webconsole pex`: `smoke` passed, `docs-contract` skipped (uninitialized `website` submodule), `webconsole` 511 passed, `pex` built and smoked
- Offline integration suite (`-m "integration and not docker"`): 678 passed, 28 skipped, 3 deselected
- Focused integration + real `linux-amd64` Docker smoke on the revised `_INSTALL_ARCHIVE` installer (`test_gh_component.py`, `test_resolution_matrix.py`, `test_all_components_instantiation.py`): 43 passed (1 deselected live full-IDE test)
- Live GitHub Releases discovery probe (`GhComponent().discovery_channel().check(...)`): passed for `linux-amd64` and `linux-arm64`

## Proposals Not Implemented (Tracked In Workstream Open Threads)

1. Apply the same URL parser and non-`grep` version verification to sibling components (`gcloud`, `graphviz`) in a separate review.
2. Move discovery network-reader construction to command/publisher entry layers (shared channel interface limitation under *Host Inputs*).
3. Collect native `linux-arm64` runtime smoke evidence, real cross-restart `gh auth login` persistence, and authenticated GitHub API smoke evidence.
