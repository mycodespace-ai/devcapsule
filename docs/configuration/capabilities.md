---
description: Require or offer capabilities, set version minimums, recommend providers, and choose what your checkout runs.
weight: 25
updated: 2026-12-14
---
# Capabilities and components

A **capability** names what an environment supplies; a **component** is the
software that provides it. For example, `browser-automation` is a capability
and `playwright` is its component, while `frontend-ide` can be provided by
either `codium` or `vscode`. Every selected capability resolves to one
component provider.

A project requires or offers capabilities and can recommend an IDE and
component providers:

- A **requirement** applies to every checkout and cannot be omitted.
- An **offer** is included by default unless a developer omits it on their
  checkout.
- A **resolution recommendation** names the provider the project prefers when
  several exist; a checkout can still pick another eligible provider.

The **IDE** has a special launch role: its component opens the project, uses
the capsule display, and owns the container's lifetime (the container exits
when the IDE exits). Coding agents (`codex-agent`, `claude-code-agent`,
`antigravity-agent`, `grok-agent`) are ordinary capabilities whose components arrive through
vendor channels; see [Components and channels](../updates/components-and-channels.md).

## Create the shared configuration

From your project directory:

```sh
devcapsule project init --creator mailto:you@example.org \
  --require 'java>=21' --offer browser-automation --ide java-ide \
  --with codex-agent
```

`--require` writes a capability name (and optional minimum) to
`.devcapsule/devcapsule.toml`, `--offer` writes an optional project capability,
`--ide` records your checkout's IDE (accepting either an IDE capability such as
`java-ide` or a component name such as `intellij` or `vscode`), and `--with`
adds a personal capability for this checkout (repeatable). The manifest section
looks like:

```toml
[capabilities]
required = ["java>=21"]
optional = ["browser-automation"]
```

Initialization also writes `.devcapsule/devcapsule.<platform>.lock`, pinning the
resolved components for this platform. Commit the manifest and lock together.
If you omit `--ide`, an interactive `init` can ask for one, or you can choose
it later at the first `project run`. Pass `--unverified` when your chosen
combination is valid in the catalog but outside the embedded verification
matrix; the generated lock records any unverified combination explicitly.

## Require and offer capabilities

### Graphviz diagrams

Require Graphviz for every checkout, or offer it as an optional component:

```sh
devcapsule project config add graphviz --required --because "the project renders DOT diagrams"
# Alternatively:
devcapsule project config add graphviz --offered --because "diagram generation is optional"
```

Commit the updated manifest and platform lock. On the next `project run`,
DevCapsule builds the pinned Graphviz 16.1.1 source offline and supplies
`/opt/graphviz/bin` on `PATH`. The first build takes longer than downloading a
prebuilt tool; subsequent launches reuse its cached image contribution.
Graphviz is additive and does not change the selected IDE.

Inside the capsule:

```sh
dot -V
dot -Tsvg architecture.dot -o architecture.svg
dot -Tpng architecture.dot -o architecture.png
dot -Tpdf architecture.dot -o architecture.pdf
```

The component is separate from personal tools in `/opt/xtras`: its source and
platform dependencies travel in the project lock and are acquired on each
developer's host. The final image contains `/opt/graphviz`; its build headers,
package-manager changes and source stay in the isolated build stage.
Both Linux amd64 and arm64 capsule platforms have recorded build and rendering
acceptance. Linux arm64 capsules launched from macOS use the same component.

### Google Cloud CLI (`gcloud`)

Require Google Cloud CLI for every checkout, or offer it as an optional component:

```sh
devcapsule project config add gcloud --required --because "the project deploys to Google Cloud"
# Alternatively:
devcapsule project config add gcloud --offered --because "cloud administration is optional"
```

Commit the updated manifest and platform lock. On the next `project run`,
DevCapsule verifies the pinned Apache-2.0 Google Cloud CLI archive, unpacks it
offline into `/opt/gcloud`, puts `/opt/gcloud/bin` (`gcloud`, `gsutil`, `bq`)
on `PATH`, and disables automatic update checks
(`CLOUDSDK_COMPONENT_MANAGER_DISABLE_UPDATE_CHECK=1`). `gcloud` is additive
and separate from the unselected Gemini CLI.

Host `~/.config/gcloud` and host Application Default Credentials (ADC) are
never mounted by default. Inside the capsule, `CLOUDSDK_CONFIG` points to a
checkout-scoped, mode `0700` persistent state slot at `/home/devcapsule/.gcloud`,
so interactive logins (`gcloud auth login`, `gcloud auth application-default login`)
and named configurations persist across `stop` and `start` without exposing
your host credentials. To pass an explicit short-lived OAuth2 access token from
the host environment instead, bind the optional secret input:

```sh
devcapsule project config bind gcloud/access-token host-environment:CLOUDSDK_AUTH_ACCESS_TOKEN
```

Linux `amd64` has verified offline materialization and runtime smoke coverage;
Linux `arm64` carries a checksum-pinned archive and requires `--unverified`
until native `arm64` smoke runs.

### GitHub CLI (`github-cli` / `gh`)

Add GitHub CLI to a single checkout, or share it through the project manifest:

```sh
devcapsule project config add github-cli
# Or share with the project:
devcapsule project config add github-cli --offered --because "pull-request tooling is optional"
```

Both `github-cli` and `gh` resolve to the `gh` component. On the next
`project run`, DevCapsule verifies the pinned MIT-licensed release tarball,
unpacks it offline into `/opt/gh` (keeping `/opt/gh/LICENSE` beside
`/opt/gh/bin/gh`), puts `/opt/gh/bin` on `PATH`, and disables automatic update
notifications (`GH_NO_UPDATE_NOTIFIER=1`).

Host `~/.config/gh` is never mounted by default. Inside the capsule,
`GH_CONFIG_DIR` points to a checkout-scoped, mode `0700` persistent state slot
at `/home/devcapsule/.gh`. Settings and file-backed tokens persist across
`stop` and `start`. The `gh auth login` command prefers a system credential
store. If that store is unavailable, `gh` saves the token in a plain text file
in the config directory.
To supply a personal access token from the host environment instead, bind the
optional secret input:

```sh
devcapsule project config bind gh/token host-environment:GH_TOKEN
```

Linux `amd64` has verified offline materialization, isolated config, and
`GH_TOKEN` resolution smoke coverage; Linux `arm64` carries a checksum-pinned
archive and requires `--unverified` until native `arm64` smoke runs.

### Other capability edits

```sh
devcapsule project config add 'java>=21' --required --because "the build targets Java 21"
devcapsule project config add 'playwright>=1.21' --required
devcapsule project config add codex-agent --offered --because "the project uses Codex instructions"
devcapsule project config remove browser-automation --offered
```

Minimums use one operator: `NAME>=VERSION` (that version or newer). Quote the
token in your shell so `>` does not redirect output. Version comparison checks
dotted integers from left to right, stripping a leading `v` and numeric `+` build
metadata (so `v22.23.1` and `25.0.4+7` compare as `22.23.1` and `25.0.4`).
Prerelease minimums, upper bounds, ranges, and exact pins in a requirement are
rejected—the platform lock owns exact version pins.

Running `add 'java>=25' --required` replaces an earlier Java minimum, and
`remove java --required` removes the requirement regardless of its minimum.
`remove` names the declaration it removes: a requirement is never removed with
`--offered`, nor an offer with `--required`. Unsatisfiable minimums fail
before writing any file (for example, `python>=3.14` fails when the catalog's
bases supply Python 3.12).

`add` and `remove` with `--required` or `--offered` update the manifest and
platform lock together and accept `--preview` (validate without writing) and
`--unverified`. If an
older launcher does not know an offered capability, it warns and omits the
offer while keeping required capabilities enforced.

Environment variable declarations use `env add` and `env remove`, and update
only `.devcapsule/devcapsule.toml`:

```sh
devcapsule project config env add POSTGRES_HOST POSTGRES_PASSWORD --required --because "the application connects to the database"
devcapsule project config env add SMTP_HOST --offered --because "email is optional in development"
```

These commands declare variable names, never values. At an interactive
terminal, `project run` prompts with hidden input for missing required values
and saves them privately; without a terminal, a missing required value stops
launch with status `3`. Optional `env` declarations appear in `config show`
without prompting.

## Recommend an IDE or resolution

```sh
devcapsule project config ide frontend-ide --recommended
devcapsule project config use frontend-ide codium --recommended
```

The first command recommends the IDE capability; the second recommends which
component provides `frontend-ide`:

```toml
[recommendations]
ide = "frontend-ide"

[capabilities.resolution]
frontend-ide = "codium"
```

Provider resolution recommendations take no `--because` flag (the capability's
requirement or offer carries the reason), update both the manifest and
platform lock, and do not accept `--unverified`. Use `use frontend-ide default
--recommended` to clear a provider recommendation, and `forget ide
--recommended` to clear the IDE recommendation.
Recommending a provider does not add that capability to the project.

Resource and host-access recommendations update `.devcapsule/devcapsule.toml`:

```sh
devcapsule project config set memory 6G --recommended --because "the test suite builds a large index"
devcapsule project config authorize network host --recommended --because "the dev server uses host ports"
```

Neither grants host access or bypasses vendor trust—each checkout still decides
on its own machine.

## Choose for this checkout

```sh
devcapsule project config ide eclipse-ide
devcapsule project config add claude-code-agent
devcapsule project config remove codex-agent
devcapsule project config add codex-agent
```

`ide` accepts an IDE capability or component name (`pycharm`, `intellij`,
`rider`, `eclipse`, `codium`, `vscode`, `grok-build`). `add` adds a personal capability or
brings back a project offer you left out, and `remove` leaves out a project
offer or removes your personal addition. Required project capabilities cannot
be removed from a checkout. `ide`, `add`, `remove`, and `use` all accept
`--unverified` when your checkout combination steps outside verified matrix
pairs. `devcapsule project config show --choices` lists the software of the
catalog and what the project says about each.
Leaving out an offer keeps its local version pin. A component needed by another
required capability remains installed.

`config use CAPABILITY COMPONENT` picks a provider when alternatives exist (for
example, `config use frontend-ide vscode` or `codium`), and `config use
CAPABILITY default` returns to the project's recommendation or catalog default.
Any chosen provider must still satisfy the project's minimum version.

All checkout choices and local component pins stay in your checkout record; see
[Component upgrades](../updates/component-upgrades.md) for testing newer
component versions. To override choices for a single launch:

```sh
devcapsule project run --ide frontend-ide --with codex-agent
```

`--with` and `--use CAPABILITY=COMPONENT` are repeatable; add `--save` to
persist launch flags to your checkout record once all required checks pass.
Channel trust accepted via `run --trust CHANNEL` belongs to your configuration
home and is saved even without `--save` once launch review completes.

### A required IDE

A project may require an IDE, for example a project that develops a plugin
for it: `init --require python-ide`. Every
checkout of that project then launches it, and `--ide` with another IDE is
refused. The refusal names the one way past it, for one launch:

```sh
devcapsule project run --ide codium --force
```

`--force` accepts a named departure from the project's contract for this
launch. It does not satisfy the requirement. The launcher warns which required
IDE it sets aside and which IDE runs; the launch's plan and its listing inside
the capsule record the departure. The requirement, the shared lock and your
saved IDE stay as they are. The next plain `run` applies the ordinary
requirements to your saved selection. If that selection already conflicted
with the requirement, the plain launch still refuses it. The downloaded IDE
and its own settings remain available for later;
each IDE keeps its separate settings namespace. `--force` cannot be combined
with `--save`, and it is refused when nothing is set aside: without `--ide`,
with the required IDE itself, or on a project that requires no IDE. It grants
no consent and skips no check: a channel to accept, an artifact that fails
verification, or a required tool that needs the replaced IDE still stops the
launch. A forced launch records no known-good configuration.

## Inspect and recover

```sh
devcapsule project config show
devcapsule project config check
```

`show` lists effective choices, their sources, providers and pending decisions.
A requirement row includes its minimum and resolved version. `check` validates
the contract and reports pending host decisions with status 3. Neither command
downloads components or contacts Docker. Inside a capsule, `show` uses the
captured launch view. `check` validates the contract on disk; current host
decisions need the host launcher.

`check --manifest FILE --lock FILE` validates a candidate contract only.
`config capabilities --recover` repairs an interrupted manifest/lock edit.
Recovery refuses to overwrite files changed independently.

A saved version set must still meet new project requirements. An incompatible
set stops `run` with status 3. `devcapsule project versions follow-project
--apply` returns to the shared lock. The launcher waives no requirement on its
own; the one explicit, per-launch exception is `run --ide IDE --force` for a
required IDE, [above](#a-required-ide).

## Existing files and older launchers

{{tag}} reads schema-1 manifests as well as schema-2 manifests, preserving
existing checkout selections, offered capabilities, IDE recommendations,
provider locks, and per-checkout consents. Deprecated SDK-major tables in older
manifests are ignored with a note; the next shared owner edit or `devcapsule
project init --regenerate` upgrades `.devcapsule/devcapsule.toml` to schema `2`
(keeping its leading comment block) and removes the retired table, while an
untouched schema-1 manifest keeps its existing lock valid until the project
owner edits shared capabilities.

Launchers from releases older than {{tag}} cannot read schema-2 manifests
(`devcapsule-schema-version = 2`), capability minimums, provider resolution
tables, or component-name IDE aliases. When contributors share a repository,
ask everyone to upgrade to {{tag}} before committing a schema-2 manifest.
