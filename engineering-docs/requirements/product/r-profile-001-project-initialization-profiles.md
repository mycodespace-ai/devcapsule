---
id: R-PROFILE-001
title: Project Initialization Profiles
type: requirement
kind: concrete-requirement
status: implemented
priority: wanted
source_of_truth: repo
verification: [tests, manual]
external_refs: []
---

# R-PROFILE-001: Project Initialization Profiles

## Statement

Owner direction, 2026-12-01, from the project-profiles work order
([2026-12-01-project-profiles.md](../../work-orders/2026-12-01-project-profiles.md)).
A user can start a common project kind with one `devcapsule project init --profile PROFILE`
command instead of combining capability, IDE, host-access, Git, and workflow
bootstrap commands manually.

### A profile is an initialization preset, not a runtime mode

`devcapsule project init --profile PROFILE` writes an ordinary schema-2
manifest (`devcapsule-schema-version = 2`), platform lock, checkout record,
fresh resolution, workflow files, and starter files. After initialization,
`project run`, `project config`, `project info`, and `workflow` read those
standard files with no profile-specific runtime branches (`R-CONFIG-001`).

### Slot value queries list valid choices without side effects

Passing `help` (with `list` and quoted `'?'` accepted as aliases) to
`--profile`, `--ide`, `--require`, `--offer`, `--with`, or `--platform` on
`devcapsule project init` prints the available values and one-line descriptions
to `stdout` and exits `0` without touching the filesystem or configuration
home. The tokens `help`, `list`, `?`, and `none` are reserved so no profile,
capability, or provider identifier collides with them.

### Git identity is verified before files are written

Profile initialization checks that `git` is on the host `PATH` and rejects
running inside a subdirectory of an existing Git repository. When repository-local
`.git/config` does not yet define both `user.name` and `user.email`, the
command reads the host Git identity and asks once (`Enter` = `yes`) to confirm
it, or elicits `git-user-name` and `git-user-email` when absent or declined.
After DevCapsule configuration and acquisition consents succeed, it initializes
Git on branch `main` (when `.git` is absent) and writes `user.name` and
`user.email` into repository-local `.git/config` so commits inside the capsule
work immediately without mounting host `~/.gitconfig`.

### The `static-web` profile prepares a complete classroom-ready site starter

`devcapsule project init --profile static-web`:

1. Requires `browser-automation` and `node` in `.devcapsule/devcapsule.toml`,
   offers `antigravity-agent`, `claude-code-agent`, and `codex-agent` so all
   three agents are pinned and materialized ready to use (with `--offer`
   replacing the offered list and `--offer none` offering none), recommends
   `ide = "frontend-ide"` resolved to `codium`, and selects `codium` for the
   owner's checkout unless `--ide` overrides it.
2. Recommends and adopts `network = "host"` and `host-browser = true` for local
   preview on `http://localhost:8000`, disclosing both in `--profile help`, the
   initialization report, and user documentation (`R-PRODUCT-002`), and
   honoring explicit `--authorize` overrides on the command line.
3. Places a neutral semantic HTML5, modern CSS, and progressive-enhancement
   vanilla JavaScript starter under `site/` with a self-contained Playwright
   check (`site/checks/check.py`) and a tailored `WORKFLOW-LOCAL.md` recording
   local-first pre-remote startup rules under `## Exceptions`, runs
   `bootstrap_project()` in `multiple-streams` mode (including the
   `devcapsule-recorded-e2e` skill kit), and finishes with a fresh checkout
   resolution. Re-running `project init --profile static-web` preserves
   existing user files while repairing missing starter or workflow files.

### Platform notes are disclosed explicitly

- On native `linux-arm64` capsules, `--unverified` (or `--platform linux-amd64`
  on Apple Silicon) is required until arm64 matrix verification edges are
  recorded for Playwright and the coding agents.
- On macOS Docker Desktop, the launcher substitutes `bridge` networking for
  `network = "host"`, so host preview uses port publishing rather than shared
  host `localhost`.

## Verification

Unit tests in `devcapsule-src/tests/unit/devcapsule/test_profiles.py` and
`devcapsule-src/tests/unit/devcapsule/configuration/test_operations.py`;
subprocess CLI, Git, workflow, idempotency, and Playwright starter checks in
`devcapsule-src/tests/integration/test_project_profiles.py`; PEX smoke and
documentation contract checks in `nox -s build`.
