---
description: Start a new project from an empty directory with a curated profile or with explicit IDE, runtime, and coding agent flags, and commit .devcapsule/ with the first commit.
weight: 2
updated: 2026-12-01
---
# A new project

## Start from a profile

For common project layouts, `--profile` initializes Git, `.devcapsule/`, the
project workflow, and starter files in one step. Query `--profile help` to see
the curated profiles this release ships:

```bash
devcapsule project init --profile help
```

To create a static website project with semantic HTML5, modern CSS, vanilla
JavaScript, Playwright checks, VSCodium, and all three coding agents ready to
use:

```bash
mkdir -p ~/projects/my-site
cd ~/projects/my-site
devcapsule project init --profile static-web
devcapsule project run
```

`--profile static-web` performs four setup steps together:

1. Confirms your host Git `user.name` and `user.email` (or asks for them if Git
   has none configured), initializes a Git repository on `main`, and writes the
   author identity into repository-local `.git/config` so commits inside the
   capsule work immediately.
2. Writes `.devcapsule/devcapsule.toml` and the platform lock requiring `node`
   and `browser-automation`, offering `antigravity-agent`, `claude-code-agent`,
   and `codex-agent`, and selecting VSCodium (`frontend-ide` resolved to
   `codium`) for your checkout. Override any default on the same line—for
   example `--ide vscode`, `--offer codex-agent`, or `--offer none`.
3. Recommends and adopts `network = "host"` and `host-browser = true` for your
   checkout so `http://localhost:8000` inside the capsule opens directly in your
   host browser on Linux and WSL2. To keep isolated container networking or
   disable host-browser forwarding on your checkout, pass
   `--authorize network bridge` or `--authorize host-browser false`.
4. Installs the `multiple-streams` workflow (`WORKFLOW.md`, `WORKFLOW-LOCAL.md`,
   `AGENTS.md`, `CURRENT-STATUS.md`, reserved workstreams, and the recorded E2E
   skill kit) plus a starter website under `site/` with a headless Chromium
   check at `site/checks/check.py`.

Platform notes for `static-web`:

- On native `linux-arm64` hosts, add `--unverified` (or `--platform linux-amd64`
  on Apple Silicon) until arm64 verification edges are recorded for Playwright
  and the coding agents.
- On macOS Docker Desktop, the launcher runs capsules on `bridge` networking
  rather than sharing host `localhost`.

## Choose capabilities and an IDE directly

When you want an empty repository with your own stack choices, initialize Git
and pass `--require` and `--ide`:

```bash
mkdir -p ~/projects/my-app
cd ~/projects/my-app
git init
devcapsule project init --require node --ide frontend-ide
devcapsule project run
```

Pass `help` (or `list`) to any catalog-backed `project init` option—`--profile help`,
`--ide help`, `--require help`, `--offer help`, `--with help`, or
`--platform help`—to inspect valid values before initializing.

Change the values of `--require` and `--ide` to match your stack. Examples
include `--require python --ide python-ide`, `--require java --ide java-ide` (or `eclipse-ide`), or
`--require dotnet --ide dotnet-ide` (and `--ide vscode` or `--ide pycharm`
component names also work).

To include a coding agent on your checkout from the first launch, either accept
the default agent (`antigravity-agent`) during interactive `project init`, pass
`--with codex-agent` or `--with claude-code-agent` on `project init`, or add
one later with `devcapsule project config add codex-agent`; see [Choose an
agent](../working-with-ai/choose-an-agent.md).

Commit `.devcapsule/devcapsule.toml` and `.devcapsule/devcapsule.<platform>.lock`
in your initial Git commit. Anyone who clones the repository later starts with
`devcapsule project run`: the shared lock supplies the exact base and component
versions for the shared capabilities. Personal IDE and added-agent pins live
in each checkout's record. The launcher prompts each developer for their
choices and registers their checkout locally.

To add version minimums, environment variable declarations, recommendations, or
companion services as the project grows, read [What a project
declares](declare-needs.md) and [Services and ports](services-and-ports.md).
