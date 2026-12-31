# Adding and maintaining a component

This document is for a contributor who adds a component to the catalog or
who takes care of one. It says what a component is in the code, what you
decide before you write code, which files you touch, what you must prove,
and what the work is after the first merge.

[Components and channels](../../docs/updates/components-and-channels.md)
gives the user's view. Read it first; the words here have the same meaning.

## The parts of a component

| Part | What it is | Where it lives |
|---|---|---|
| Capability | The name a project asks for, such as `github-cli`. One or more components can provide it. | `Capability(...)` entries in `devcapsule/resolution_matrix.py` |
| Definition | A `ComponentDefinition` subclass. It states how the component is installed, what state it keeps and how it starts. | `devcapsule/components/<name>.py`, registered in `components/catalog.py` |
| Pin | The exact version, download address and checksum for one platform. | `devcapsule/components/<name>_pin.py`, entered in the resolution matrix |
| Verified edge | A dated statement of what was run to prove one version on one base family. | `_VerifiedEdge(...)` entries in `resolution_matrix.py` |
| Discovery adapter | Reads the vendor's feed and reports a newer version. It installs nothing. | `devcapsule/components/<name>_discovery.py` |
| Distribution channel | Optional. Turns a vendor release into an exact pin so that a developer can upgrade without a DevCapsule release. | `devcapsule/components/<name>_channel.py` |

The interface is `ComponentDefinition` in
`devcapsule/components/interface.py`. The channel contract is in
`devcapsule/components/channels.py`. Read both files; they are short.

Three merged components are good models:

- A command-line tool from an archive: `gh.py`, `gh_pin.py`, `gh_discovery.py`,
  with the [design note](../implementation-notes/devcapsule/2026-12-14-gh-component.md).
- A coding agent from one vendor binary: `grok.py`, `grok_pin.py`,
  `grok_discovery.py`.
- An IDE: `grok_build.py`, which uses the `vscode` runtime adapter. The
  [Grok note](../implementation-notes/devcapsule/2026-12-30-grok-components.md)
  covers both Grok components and the corrections a first attempt needed.

## Decide before you write code

Take these questions to the owner first. Each one changes the design.

1. **Capability.** Does the component provide a capability that exists, or
   a new one? A new capability is a product decision.
2. **Licence and redistribution.** May DevCapsule redistribute the software?
   If the licence gives that right to the downloading user only, the
   component declares an `AcquisitionContract`: the developer's machine
   downloads from the vendor after the developer accepts the vendor's
   channel. Write the analysis down. The
   [Antigravity analysis](../wip/2026-08-30-component-catalog/antigravity-cli-license-and-redistribution-analysis.md)
   is the model.
3. **Source and integrity.** Name the fixed HTTPS origin and the checksum
   that the vendor publishes. A component without a vendor checksum needs
   the owner's explicit acceptance.
4. **Platforms.** `linux-amd64` and `linux-arm64` each need a pin. If you
   can prove only one, say so; the other stays unverified.
5. **Role.** An IDE owns the capsule's window and lifetime, and it is
   registered as an interactive surface. Everything else is ancillary.
6. **State.** Where does the tool keep settings, sign-in and caches? Each
   location becomes a state slot with a kind and a sensitivity.
7. **Upgrades.** Does the vendor feed let a launcher build an exact pin by
   itself? If it does, plan a distribution channel. If it does not, state
   the reason; see [Channels](#channels).

## Files you touch

This list comes from the commit that added the two Grok components. Use it
as a checklist. `git show --stat b0044d17` shows the full change.

| Area | File | What you add |
|---|---|---|
| Definition | `devcapsule/components/<name>.py` | The `ComponentDefinition` subclass and its `DEFINITION` |
| Pins | `devcapsule/components/<name>_pin.py` | `PINS` for each platform; keep earlier pins that existing locks replay |
| Discovery | `devcapsule/components/<name>_discovery.py` | The feed adapter, with an injected reader |
| Catalog | `devcapsule/components/catalog.py` | The entry in `COMPONENTS`, and in `INTERACTIVE_SURFACES` for an IDE |
| Matrix | `devcapsule/resolution_matrix.py` | The capability, the pins, the verified edge, the `linux-arm64` branch; advance `_MATRIX_VERSION` |
| Profiles | `devcapsule/profiles.py` | The one-line description of a new capability |
| IDE only | `devcapsule/materialization.py` | A `SURFACE_MATERIALIZATIONS` entry for unpacking and probing the IDE tree |
| IDE only | `devcapsule/commands/project.py`, `configuration/operations.py`, `configuration/storage.py` | The capability name in the help and error texts that list the IDEs |
| IDE only | `tests/e2e/ide_session.py` | An `IdeSurface` entry, so that `nox -s ide-smoke` can launch it |
| Status service | `component-status/policy-v1.json` | The component, platform and version that the scheduled probe watches |
| Golden locks | `tests/integration/test_resolution_matrix.py`, `tests/resources/golden_locks/` | Add a need in `GOLDEN_NEEDS` and a resolution test; regenerate with `scripts/regenerate-golden-locks.py`; update the README table |
| Integration and live capsule | `tests/integration/test_<name>*.py`, `tests/integration/test_all_components_instantiation.py` | Offline recipe or archive checks; the capability, its approval and one command that proves the tool runs |
| Unit tests | `tests/unit/devcapsule/components/test_<name>*.py` | One file for each new module; see [Unit tests](unit-tests.md) |
| User docs | `docs/` | See [User documentation](#user-documentation) |
| Records | `engineering-docs/implementation-notes/devcapsule/`, `index.md` | The implementation note and its index line |

## The definition

`ComponentDefinition` asks for these answers.

- **`id` and `capability`.** The catalog name and the capability it provides.
- **`locked_artifacts(metadata, platform)`.** Validates the lock table of
  the component and returns what to download and where to put it. Refuse a
  table that changes the delivery policy, the approval name or the terms
  URL. Refuse a URL that is not HTTPS and a digest that is not a SHA-256.
  `LockedArtifactDeclaration` documents the artifact formats: a single
  file, one member of a tar archive, a directory from a tar or zip archive,
  a Debian package, a Python wheel and an npm package. An IDE validates its
  lock table here and returns `()` for its main archive, which
  `SURFACE_MATERIALIZATIONS` unpacks; return declarations only for extra
  pinned native packages.
- **`build_recipe(version, platform)`.** Optional. Trusted commands that run
  offline in the component's own build stage. Only the exported paths enter
  the image.
- **`acquisition()`.** The approval a developer gives before the download,
  for software that DevCapsule may not redistribute.
- **`runtime_template()`.** The state slots, the environment and, for an
  IDE, the adapter and the launch arguments.
- **`state_environment()`, `state_seeds(version)`, `secret_inputs()`.** The
  environment variables that point a tool at its slots, the default files a
  new checkout gets, and the secrets a developer can bind.
- **`required_components()`.** Other catalog components that this one needs.

Rules that reviews have enforced:

- **Nothing is executed from a download before it is verified.** The
  launcher runs no vendor installer and no maintainer script, except for the
  `deb-package` format, whose packages are pinned one by one.
- **No setuid file enters the image.** Chromium-based IDEs start with
  `--no-sandbox` for this reason.
- **Install files and cache files stay apart.** An unpacked archive goes to
  its own `installation` directory, so that no DevCapsule marker file
  appears in the installed tree.
- **State slots are honest about sensitivity.** Use `credentials` for a slot
  that holds a sign-in, `personal` for settings and history, `ordinary` for
  the rest. Use the kind `cache` only for data that can be rebuilt.
- **A seed is verified against the tool, not assumed.** Find the setting in
  the vendor's own reference for the pinned version. A tool that accepts an
  unknown value without an error proves nothing.
- **Turn the vendor's updater off** when the tool has a documented switch.
  The lock file is the only record of what runs.

## Pins and evidence

A pin is a promise that these exact bytes were checked. Before you commit
one:

1. Download each artifact from the pinned URL and compare its SHA-256 with
   the pin and with the vendor's published checksum.
2. Build an image that contains the component and run the tool as the
   capsule user, not as root.
3. For an IDE, run `nox -s ide-smoke -- --display --surface <name>` and look
   at the captured screen. A window that exists is not a usable editor.
4. Write the verified edge from what you ran: the platform, the base recipe,
   the date, the commands and their results. State what you did not
   exercise, such as a sign-in.

A platform that you did not run gets no verified edge. Its users then need
`--unverified`, which is the correct outcome.

Advance `_MATRIX_VERSION` when the matrix changes, and regenerate the golden
locks in the same change.

## Channels

Every component answers the question "can a launcher find and install a
newer version by itself?" in one of three ways.

| Answer | What you implement | What the user gets |
|---|---|---|
| Check only | `discovery_channel()` returns an adapter with `check`; `channel_omission_reason()` states why installation is absent | `versions check` reports a newer release; the upgrade waits for a project lock change or a DevCapsule release |
| Vendor-direct | `distribution_channel()` returns an adapter with `check` and `select` (`discovery_channel()` defaults to it) | `project run --upgrade <name>` installs a vendor release with no project work |
| IDE or base catalog | An IDE still implements `discovery_channel()` and `channel_omission_reason()`; `upgrade_catalog.py` builds the pin from JetBrains' feed (`pycharm`, `intellij`, `rider`) or from the latest DevCapsule `release-manifest.json` (`base` and the other IDEs) | `project run --upgrade <name>` installs a fresh JetBrains release, or the version that the latest DevCapsule release publishes |

A catalog test fails when a component has neither a distribution channel
nor an omission reason. Write a reason that is true of the vendor or of the
installer, for example "Python wheels and browser revisions are updated
together through a reviewed catalog pin." Do not write "not implemented":
it tells the next reader nothing, and it stayed on Claude Code for three
months after the feed was already sufficient
([issue #145](https://github.com/mycodespace-ai/devcapsule/issues/145)).

Rules for an adapter, from the
[channels note](../implementation-notes/devcapsule/2026-09-21-component-distribution-channels.md):

- Read metadata only, over HTTPS, from a fixed origin, with a size limit and
  no cross-origin redirect. `grok_discovery.read_https_utf8` does this.
- Take the reader as a constructor argument. A unit test then passes the
  documents and needs no network and no patch.
- The definition owns the installer fields of a pin: delivery policy,
  approval, licence, terms and distribution. A release document supplies
  the version and the checksum only. Compose the artifact URL from a fixed
  root when the vendor's layout allows it; otherwise check the supplied URL
  against the fixed origin and path.
- `select` returns an exact version. A label such as `latest` or `stable`
  is resolved before the pin is built.
- Refuse a release document that departs from what the installer expects,
  with a message that says what differed. The current selection stays.
- `check` never offers a downgrade and never invents a security notice.

`claude_channel.py` is the model for a single binary with a manifest.
`npm_channel.py` is the model for an npm package.

## User documentation

A component is not finished until a user can find it. Update these pages in
the same change:

- `docs/configuration/capabilities.md` and `docs/reference/configuration-nodes.md`
  for a new capability or approval name.
- `docs/configuration/software-approvals.md` when the component needs a
  vendor approval.
- `docs/working-with-ai/choose-an-agent.md` and `sign-in-and-defaults.md`
  for an agent; `docs/everyday-development/ides-and-terminals.md` and
  `docs/reference/cli.md` for an IDE.
- `docs/sessions/what-persists.md` when the component keeps state the user
  should know about.
- `docs/updates/component-freshness.md` for the feed the adapter reads, and
  `docs/updates/components-and-channels.md` for the upgrade table.

Run `nox -s docs-contract` to check the pages against the website's rules.

## What you must prove before the pull request

- `nox -s build` passes. Report the counts.
- The new unit tests follow [Unit tests](unit-tests.md): one file for each
  module, one action in each test, no patching.
- `pytest -m docker tests/integration/test_all_components_instantiation.py`
  passes with the component in the capsule.
- For an IDE, the smoke run passes and you have read its screenshot.
- The implementation note states the origin of the work, the validation with
  its commands and results, and a list titled "Not verified".

Tests that pass on a machine without Docker do not prove a component. Say
plainly which suites you could not run.

## After the merge: maintaining a component

- **A new vendor version.** With a distribution channel, users move by
  themselves, and you add a pin only to change the default for new projects
  or to record validation. Without one, each version is a pin, a verified
  edge, regenerated golden locks and a release.
- **A release that changes behaviour.** Read the vendor's release notes
  before you move the default. A new default model, a changed setting name
  or a state migration needs a line in the user documentation.
- **A feed that changes or fails.** The scheduled probe of the
  [status service](../../component-status/README.md) reports it. Fix the
  adapter, advance `discovery_adapter_id()` when its contract changes, and
  publish guidance for the launchers that still carry the old adapter.
- **A seed or a launch argument that the vendor retires.** Check each seed
  against the new version's reference before the pin moves.
- **A second platform.** Add its verified edge when someone runs it. Until
  then leave it unverified.
- **Removal.** Existing locks must stay readable. Keep the pins that
  published locks name, and ask the owner before a component leaves the
  catalog.
