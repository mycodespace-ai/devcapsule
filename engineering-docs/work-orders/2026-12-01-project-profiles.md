# Work Order: Project Initialization Profiles (`--profile static-web`)

Date: 2026-12-01.
Origin: product-owner direction, 2026-12-01, to eliminate multi-flag CLI friction for adult learners building static websites with AI inside DevCapsule.
Status: accepted 2026-12-01; opens the `project-profiles` workstream. Reviewed by Claude Code (`claude-fable-5-2`, `--effort high`) on 2026-12-01 ([assessment](../wip/2026-12-01-project-profiles/evidence/2026-12-01-work-order-review.md)); verdict `PROCEED TO SLICE 1`.
Implementation owner: `project-profiles`.
Release target: `0.3.1` (`release-0.3.1`, followed by mainline propagation).
Pair Review: Antigravity (`Gemini 4 Carbon`, high effort) implements; Claude Code (`claude-fable-5-2`, `--effort high`) reviews this work order and each implementation slice.
Requirements: [R-PRODUCT-001](../requirements/product/r-product-001-batteries-included-ide-environments.md), [R-PRODUCT-002](../requirements/product/r-product-002-explicit-host-boundaries.md), [R-PRODUCT-004](../requirements/product/r-product-004-reusable-human-agent-workflow.md), [R-CONFIG-001](../requirements/product/r-config-001-conservative-writers-tolerant-readers.md), [R-GIT-001](../requirements/devcapsule/r-git-001-git-identity-and-credentials-without-host-credential-mounts.md), and [R-DOCS-002](../requirements/product/r-docs-002-current-user-docs-show-current-interfaces.md); a new product requirement `R-PROFILE-001` is a deliverable of this order.

## Outcome

```dot
digraph profile_flow {
  rankdir=LR;
  node [shape=box];

  query [label="devcapsule project init\n--profile help | --ide help | ..."];
  list_out [label="Print offered choices\nand exit 0 (no writes)"];
  cmd [label="devcapsule project init\n--profile static-web"];
  git [label="1. Verify host git,\nconfirm/elicit Git author,\ngit init -b main + local config"];
  init [label="2. initialize_project()\nrequire=[browser-automation, node]\noffer=[3 agents], ide=codium\nadopt network=host, host-browser=true"];
  rec [label="3. Manifest recommendations\nide=frontend-ide -> codium\n[workflow] mode=multiple-streams"];
  boot [label="4. bootstrap_project()\nWORKFLOW.md, AGENTS.md,\nproject-management, maintenance,\nrecorded-E2E skill"];
  site [label="5. Starter materializer\ntailored WORKFLOW-LOCAL.md +\nsite/ HTML/CSS/JS + check.py\n+ fresh resolve_checkout()"];

  query -> list_out;
  cmd -> git -> init -> rec -> boot -> site;
}
```

A user or student creates a complete, Git-initialized, workflow-bootstrapped static website project in one command and starts working in VSCodium with all three curated coding agents and Playwright browser checks ready:

```bash
mkdir my-site
cd my-site
devcapsule project init --profile static-web
devcapsule project run
```

Any user can ask what `project init` offers in a catalog-backed option slot without memorizing names or hitting POSIX shell wildcard expansion:

```bash
devcapsule project init --profile help
devcapsule project init --ide help
devcapsule project init --require help
```

## Decisions already taken

The product owner decided these six items on 2026-12-01:

1. **One embedded starter profile (`static-web`) first, behind an extensible materializer seam.**
   - `0.3.1` ships one profile: `static-web`, laying down a neutral plain semantic HTML5 + modern CSS + progressive-enhancement vanilla JavaScript starter under `site/` (`site/index.html`, `site/css/styles.css`, `site/js/main.js`, `site/README.md`, and generic Playwright `site/checks/check.py`), keeping DevCapsule and workflow records cleanly at the repository root.
   - No Astro, Vite, npm bundler, or external templating dependency (`copier`, `cookiecutter`, `degit`) is introduced in `0.3.1`.
   - Profile definitions separate configuration/workflow presets from a starter materializer (`embedded-files` implemented now), so a later template catalog can combine static file sets with ecosystem-delegated scaffolders (`dotnet new`, Maven archetypes, `create-astro`).
   - A profile is strictly an initialization preset. It introduces no new manifest schema field or runtime special case: the written repository is an ordinary schema-2 DevCapsule project.

2. **Slot-level value query (`help` / `list` / `'?'`) instead of a new top-level `profiles` command.**
   - Do not add a top-level `devcapsule profiles` command in `0.3.1`. Global CLI syntax across DevCapsule's non-project object types will be designed separately later.
   - On `devcapsule project init`, passing `help` (with `list` and quoted `'?'` accepted as aliases) to `--profile`, `--ide`, `--require`, `--offer`, `--with`, or `--platform` prints the available values and one-line descriptions for that slot to `stdout` and exits `0` with no side effects.
   - Reserve `help`, `list`, and `?` so no profile or capability can collide with the query tokens. CLI-wide rollout of slot queries beyond `project init` stays with the post-`0.3.1` CLI slice ([2026-11-17-cli-syntax-and-discovery.md](2026-11-17-cli-syntax-and-discovery.md)).

3. **Host Git verification, author confirmation, local `.git/config` seeding, and minimal prompts.**
   - Check that `git` is executable on the host `PATH` before writing files; if absent, stop with a clear `ProjectConfigurationError` instructing the user to install Git first.
   - Read effective host Git `user.name` and `user.email`:
     - When both exist on the host (and repository-local `.git/config` does not already define both), ask once with `Enter` meaning `yes`: `Use host Git identity "<name> <<email>>" for this project? (yes/no)`.
     - When declined or when either value is missing on the host (and not already set in repository-local `.git/config`), elicit `git-user-name` and `git-user-email`.
   - Run `git init -b main` when `.git` is absent (leaving an existing Git repository intact) and write `user.name` and `user.email` into repository-local `.git/config` so commits inside the capsule—where host `~/.gitconfig` is not mounted—have a valid author identity immediately.
   - Default `name`, `slug`, and `mount` (`/workspace/<slug>`) from the directory name, and default `creator` to `mailto:<email>` from the confirmed Git email unless `--creator` was passed explicitly.
   - Suppress the four host-recommendation authoring prompts (`docker-daemon`, `network`, `development-sudo`, `host-browser`); apply the profile's manifest recommendations directly.
   - Keep mandatory `base-image` and untrusted vendor-download acquisition consents explicit via `Elicitor` (`Enter` accepts).

4. **Capabilities, IDE, all three agents, and adopted preview host access.**
   - Shared manifest `[capabilities]`:
     - `required = ["browser-automation", "node"]`, with reason on `browser-automation` naming `site/checks/check.py`.
     - `optional = ["antigravity-agent", "claude-code-agent", "codex-agent"]`, so all three curated agents resolve to their verified catalog versions in `.devcapsule/devcapsule.<platform>.lock`, elicit per-checkout vendor acquisition consent (`claude-code-download` and `antigravity-download`) during `init` (`codex` needs no vendor terms gate), and download into the capsule image ready to use, while still allowing `config omit` after initialization or `--offer` replacement (`--offer none` for no agents) at initialization.
     - `[recommendations] ide = "frontend-ide"` and `[capabilities.resolution] frontend-ide = "codium"`.
     - `graphviz` is not included, keeping first-launch materialization fast.
   - Owner's checkout: `ide = "frontend-ide"` resolved to `codium` (unless `--ide` overrides it).
   - Host preview access (`R-PRODUCT-002`):
     - Manifest recommends `network = "host"` (so `http://localhost:8000` inside the capsule is reachable from the student's host browser) and `host-browser = true` (so links open on the host), each with a clear justification.
     - Profile initialization adopts `network = "host"` and `host-browser = true` in the owner's checkout record unless explicitly overridden on the command line (for example `--authorize network bridge` or `--authorize host-browser false`), and discloses both in `--profile help`, the initialization report, and user documentation.

5. **`multiple-streams` workflow with local-first classroom startup rules.**
   - Set `[workflow] mode = "multiple-streams"` and invoke `bootstrap_project()` during profile initialization, installing `WORKFLOW.md`, `AGENTS.md`, `INFORMATION-MODEL.md`, `PREAMBLE.md`, `CURRENT-STATUS.md`, `REQUIREMENTS.md`, `README.md`, `index.md`, `engineering-docs/` with reserved `project-management` and `maintenance` workstreams, `.gitignore`, and the `devcapsule-recorded-e2e` skill kit (`.agents/skills/` and `.claude/skills/`).
   - Write a profile-specific `WORKFLOW-LOCAL.md` (when `WORKFLOW-LOCAL.md` does not already exist) that states:
     - Local-first classroom startup rules when no GitHub remote or `coordination` branch exists yet: commit the initial baseline on `main`, create and switch to a `ws-<name>/<slice>` workstream branch before editing `site/`, and skip remote `coordination` commands (`workflow mail`, `workflow publish`) until a remote is configured.
     - Static-web stack conventions: keep web source under `site/` with semantic HTML5, modern CSS custom properties and responsive layout, and progressive-enhancement vanilla JS with zero build step.
     - Runnable `Validation Commands`: smoke server (`python3 -m http.server 8000 --bind 0.0.0.0 --directory site`) and end-to-end gate (`/opt/playwright/venv/bin/python site/checks/check.py` plus `git diff --check`).

6. **Pair Review and branch target.**
   - Develop on `ws-project-profiles/...` forked from `origin/release-0.3.1`, targeting `release-0.3.1`.
   - Run Claude Code (`claude-fable-5-2`, `--effort high`) review on this work order first (creating no records-only PR per `WORKFLOW.md` topic 8.6 rule 2), then run full Pair Review (`PRn` / `PRn.1`) on the implementation.

## Deliverables

### 1. Profile model, embedded `static-web` assets, and pure planning (`devcapsule/profiles.py` + `devcapsule/assets/project_profiles/`)

- Define frozen, immutable profile data structures (`ProfileDefinition`, `EmbeddedFilesMaterializer`, `ProfilePlan`, and slot-query formatters) with an explicit `__all__` contract and zero host reads inside the pure module (`WORKFLOW-LOCAL.md`, *Host Inputs* rules 1–4).
- Package the `static-web` starter files under `devcapsule-src/devcapsule/assets/project_profiles/static_web/`:
  - `WORKFLOW-LOCAL.md.template` (`{{PROJECT_NAME}}` substitution, matching `workflow_bootstrap.py`).
  - `site/index.html`, `site/css/styles.css`, `site/js/main.js`, and `site/README.md`: clean, neutral, accessible HTML5/CSS/JS starter (responsive layout, `:root` design tokens, `prefers-color-scheme` and `prefers-reduced-motion` support, zero external network requests or third-party trackers).
  - `site/checks/check.py`: self-contained Python Playwright verification script (compatible with `/opt/playwright/venv/bin/python`) that serves `site/` on `127.0.0.1:0` (or checks a supplied URL) across desktop (`1440×920`) and mobile (`390×844`) viewports, asserting HTTP 200 responses, zero `pageerror` exceptions, zero `console.error` messages, non-empty landmark rendering, and zero horizontal overflow (`scrollWidth <= clientWidth`).

**Done means:** every asset is packaged in wheel and PEX builds, contains no personal/client copy, and `site/checks/check.py` passes against the starter `site/` tree using `/opt/playwright/venv/bin/python` (or the capsule's Playwright Python environment).

### 2. Profile initialization orchestration and CLI integration (`commands/project.py`, `configuration/operations.py`)

- Add `--profile PROFILE` to `ProjectInitCommand` and wire the slot-level query values (`help`, `list`, `?`) for `--profile`, `--ide`, `--require`, `--offer`, `--with`, and `--platform` before any filesystem or configuration side effect occurs.
- Implement profile initialization by composing existing operations in order:
  1. Validate option combinations (reject `--profile` with `--regenerate`, reject running inside a subdirectory of an enclosing Git repository, and reject unknown profile names with the list of valid profiles and `--profile help` hint).
  2. Check host `git` on `PATH` and elicit/confirm Git author identity (`user.name`, `user.email`) in memory before any disk write (`omitted_answer="yes"` when host Git identity exists; actionable `git config --global` remedy when absent without a TTY).
  3. On a fresh directory (no `.devcapsule/devcapsule.toml`): compose `InitializeRequest` with a `ManifestPreset` (authored capability reasons, `frontend-ide = "codium"` resolution, `ide = "frontend-ide"` recommendation, `network = "host"` and `host-browser = true` host recommendations, and `[workflow] mode = "multiple-streams"`), merged by canonical capability name (`--require` refines/adds; explicit `--offer` replaces the profile's offered-agent list, with `--offer none` offering none; `--ide none` leaves no checkout IDE selected), plus checkout answers adopting `network = host` and `host-browser = true` only when not explicitly overridden via `--authorize` on the command line; then run `initialize_project(...)` (which writes nothing if base or vendor acquisition consent is declined).
  4. On a standing project (`.devcapsule/devcapsule.toml` already exists): reject extra profile-override flags with a pointer to `project config` rather than silently overwriting standing checkout authorizations, while still running idempotent Git/starter/`bootstrap_project` repair.
  5. Initialize `.git` (`git init -b main`, falling back to `git init` + `git symbolic-ref HEAD refs/heads/main`) if `.git` does not exist, and write repository-local `user.name` and `user.email` into `.git/config`.
  6. Place the `static-web` starter files (`WORKFLOW-LOCAL.md` with all six standard headings and pre-remote `multiple-streams` local-first rules under `## Exceptions`, plus `site/*` with `check.py` packaged as `check.py.asset`, preserving any already-existing files) before `bootstrap_project(...)` so `index.md` indexes `site/README.md`, run `bootstrap_project(root, today=...)`, and run `resolve_checkout(root)` last (when an IDE is selected) so all four configuration/checkout artifacts stand **fresh**.
  7. Render `ProfileInitializeReport` showing Git setup, configuration/checkout summary (including adopted `network = host` and `host-browser = true`, plus `linux-arm64` `--unverified` and macOS bridge-networking limits where applicable), workflow bootstrap summary, created/preserved `site/` starter files, and `devcapsule project run`.

**Done means:** `devcapsule project init --profile static-web` in an empty temporary directory produces a valid Git repo on `main`, a fresh schema-2 manifest + lock + checkout + resolution (`devcapsule project config check` exits `0` with zero staleness), full `multiple-streams` workflow + `devcapsule-recorded-e2e` skill kit, and a working `site/` tree whose `site/checks/check.py` passes; re-running `init --profile static-web` preserves existing user files without clobbering `site/` or `WORKFLOW-LOCAL.md`.

### 3. Tests, documentation, and requirement record

- **Unit tests** (`devcapsule-src/tests/unit/devcapsule/test_profiles.py` and `devcapsule-src/tests/unit/devcapsule/configuration/test_operations.py`): mirror every new or modified non-entry module under *Unit Tests* rules 1–9 and *Host Inputs* rules 1–6 in `WORKFLOW-LOCAL.md` (Hoare-triple structure, explicit docstrings, zero `monkeypatch` or `unittest.mock`, zero CLI imports outside `tests/unit/devcapsule/test_cli.py`, zero network; entry module `commands/project.py` stays tested through integration tests so legacy `tests/test_project.py` is not triggered).
- **Integration tests** (`devcapsule-src/tests/integration/test_project_profiles.py`): exercise the real CLI subprocess and real `git` against isolated temporary directories and `DEVCAPSULE_CONFIG_HOME`:
  - slot queries (`--profile help`, `--profile list`, `--profile '?'`, `--ide help`, `--require help`, `--offer help`, `--with help`, `--platform help`) exit `0` outside any project and write nothing;
  - `project init --profile static-web` initializes Git (`main` branch + local `user.name`/`user.email`), writes schema-2 manifest/lock/checkout/fresh resolution, installs `multiple-streams` workflow + recording skill kit + `site/` starter, passes `project config check`, and preserves customized `site/index.html` and `WORKFLOW-LOCAL.md` on re-run;
  - explicit CLI overrides (`--ide vscode`, `--authorize network bridge`, `--name`, `--creator`) override profile defaults cleanly;
  - `site/checks/check.py` executes against the generated `site/` directory using Playwright when available in the test environment.
- **Requirement & user documentation**:
  - Add `R-PROFILE-001` (`engineering-docs/requirements/product/r-profile-001-project-initialization-profiles.md`), indexed in `REQUIREMENTS.md` and `index.md`.
  - Update user documentation (`docs/your-project/new-project.md` and/or `docs/getting-started/first-session.md` + `devcapsule-src/README.md` per `R-DOCS-002` and `R-PRODUCT-002`, documenting `--profile static-web`, `--profile help`, and the adopted `network = host` and `host-browser = true` host exposures).

**Done means:** `nox -s build` (including `docs-contract` and `webconsole`) and `tests/integration/test_project_profiles.py` pass cleanly.

## Execution decisions and stopping points

Decisions left to the executing workstream (to verify with `claude-fable-5-2` during review):
- Exact internal decomposition between `devcapsule/profiles.py`, `configuration/operations.py`, and `commands/project.py` so *Host Inputs* rules 1–6 hold strictly without adding test-only parameters.
- Ordering of Git author elicitation relative to `initialize_project` so a declined base/vendor consent never leaves half-written DevCapsule artifacts behind.
- Whether `docs/` updates land directly on the `release-0.3.1`-targeted slice branch (consistent with other `0.3.1` feature PRs such as `#55` and `#60`) so the `0.3.1` release documentation stays accurate under `R-DOCS-002`.

Stopping points where the product owner must be consulted:
1. If the `claude-fable-5-2` work-order review uncovers a contradiction among the six owner decisions or an unavoidable change to manifest/lock/checkout file schemas.
2. Any change to base images, embedded component versions, or top-level command names (all out of scope for this order).
3. Final merge of the reviewed pull request into `release-0.3.1` (human-operated per `WORKFLOW-LOCAL.md`).

## Evidence and starting points

- Release baseline read: `origin/release-0.3.1` at `c226c47d` (after PR #79 `embedded-37` catalog refresh and `v0.3.1-rc4`).
- Mainline reference inspected: `origin/main` (`dac6b9d4` locally, post-cut `0.3.2.dev0` line).
- Reference dogfood websites inspected via `gh`:
  - `ccozianu/anaraceanu` (`main`, `site/` plain HTML/CSS/JS + `/opt/playwright/venv/bin/python site/checks/check.py` + `WORKFLOW-LOCAL.md`).
  - `mycodespace-ai/galati-website` (`HEAD`, root workflow vs `site/` separation, `multiple-streams` workflow, `.devcapsule/devcapsule.toml`).
- Relevant source read: `devcapsule-src/devcapsule/commands/project.py`, `devcapsule-src/devcapsule/configuration/operations.py`, `devcapsule-src/devcapsule/configuration/owner_commands.py`, `devcapsule-src/devcapsule/configuration/authorization.py`, `devcapsule-src/devcapsule/configuration/capability_selection.py`, `devcapsule-src/devcapsule/workflow_bootstrap.py`, `devcapsule-src/devcapsule/wrap.py`, and `engineering-docs/work-orders/2026-11-17-cli-syntax-and-discovery.md`.
