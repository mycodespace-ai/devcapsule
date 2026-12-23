# Launcher and base image contract

A launcher can run a project on an older base when that base supplies the
interfaces needed by the selected environment. The release tag of the tool
that built the base is provenance. It never sets a launch requirement.

## Who owns what

| Owner | Interface | Implementation |
| --- | --- | --- |
| Image builder | [BaseContract and BaseImage](../../../devcapsule-src/devcapsule/images/contract.py) describe what the image provides. | [Base recipe](../../../devcapsule-src/devcapsule/images/base.py) writes OCI labels. |
| Launcher | [LauncherRequirements and check_base](../../../devcapsule-src/devcapsule/images/compatibility.py) take values and return the established contract or raise IncompatibleBase. | [Environment realization](../../../devcapsule-src/devcapsule/environment_realization.py) obtains and inspects the chosen image, checks the contract and reports recovery steps. |
| Project and checkout | The effective lock identifies required and locally selected providers, after applying departures. | [Capability selection](../../../devcapsule-src/devcapsule/configuration/capability_selection.py) resolves them. Base services have an empty provider list. |
| Formation | Installs the launcher runtime, component files and console source. Owns the entrypoint and command. | [Materialization](../../../devcapsule-src/devcapsule/materialization.py) checks cached images against the descriptor and boot configuration. |

## Reading a future project lock

[D-0019](../../decisions/product/d-0019-forward-compatible-software-updates.md)
allows a digest absent from the reader's catalog to defer proof of direct
services until launch. Require an immutable digest on the DevCapsule base
channel and a canonical family and recipe supported on the lock platform.
Reject a digest known only on another platform. Never infer numeric service
versions, component validation or new permissions from this declaration.
An offline check identifies the pending inspection. When using the pin,
require the actual image's contract identity to match and check the actual
services before materialization, even on cache hits. An explicitly chosen
local override is independently checked under its own authorization.

The release manifest carries `upgrade-catalog` format 1 by platform.
The installed launcher interprets data with its own installers. A
release cannot supply code for a new installer or change approval terms.
Candidate and final catalogs must agree.

## Mandatory checks in order

1. Resolve authorization and choose the actual reference. Inspect the base
   before planning a display, acquiring components, or accepting a cached
   formation. A cache-only request has the same checks and cannot fetch.
   Match the lock platform, the authorized image identity when present,
   and the labels below. An explicit image override still needs the interface.
2. Read the actual family and numeric recipe. The oldest retained boot
   interface is recipe 5 for Ubuntu 24.04 and its experimental NVIDIA CUDA
   variant. Both recipes existed at that point. Each family evolves
   additively. A new family requires explicit qualification. A local
   substitution does not transfer component validation between families.
3. Require the appropriate runtime interface and a service declaration
   where the recipe defines one. Check every direct service in the effective
   provider table. An earlier lock has no table, or only the records that
   personal pins added for local choices. For it, also recover direct
   services from the manifest and checkout using the platform matrix.
   Require Node with npm for npm packages and Python with venv for wheels.
   If a missing installer affects only an optional component, project run
   can omit that enhancement with a warning and check the reduced plan again.
   A mandatory dependency always blocks the run.
   An optional name that only the base can supply is a different case. When
   the checked contract lacks it, warn with the name, the image and the
   effect, then continue. Give no warning for a name that a component
   provides, a name this launcher does not know, or a name the checkout
   omitted. A locally selected name is mandatory. See
   [R-CONFIG-001](../../requirements/product/r-config-001-conservative-writers-tolerant-readers.md).
4. Refuse an incompatible selection with its reference, the failed requirement,
   the observed value and a recovery path. Leave the project lock and
   checkout choices unchanged. See [launcher updates](../../../docs/updates/launcher-updates.md).

## Image declarations

| Label | Meaning |
| --- | --- |
| `devcapsule.image.managed`, `devcapsule.metadata.version`, `devcapsule.image.kind` | Require `true`, `1`, `base` respectively. |
| `devcapsule.base.recipe`, `devcapsule.base.recipe-version` | Require `ubuntu-24.04` or `nvidia-cuda-devel` and an ASCII decimal recipe number of at most nine digits, at least 5. A longer number is unreadable. |
| `devcapsule.base.runtime` | Recipe 5 embedded its runtime. Recipe 6 accepted the launcher's. Infer those values when absent. From recipe 7 require `launcher-supplied`. Reject contradictions. |
| `devcapsule.base.services` | Comma-separated names. From 10 require a nonempty declaration. Earlier recipes without the label carry the historical Python, Docker CLI, Node, Java, Maven and PostgreSQL client tools. An explicit list always wins. |
| `devcapsule.base.display` | `contained` offers the private desktop. An absent or unknown declaration cannot authorize access to host X11. |
| `devcapsule.base.webconsole` | Require the recognized path `/opt/devcapsule-webconsole` and recipe 11 or later to offer the console. |
| `org.opencontainers.image.version`, `devcapsule.source.revision`, `devcapsule.base.recipe-source` | Identify the builder and recipe source for diagnosis. |

The recipe is a promise about installed files. The launcher does not run
untrusted image code to probe for binaries. A false declaration is a broken
image. Validate the built image separately.

## Execution and optional features

The family supplies the Linux ABI, shell and standard utilities for offline
image assembly, native package support, IDE libraries and `gosu` for identity
changes that require it. Reserve `/opt/xtras` for the link to
`/home/devcapsule/xtras`. Materialization installs the matching executable at
`/opt/devcapsule/bin/devcapsule.pex` and sets its command to
`runtime /etc/devcapsule/runtime-plan.json`. This replaces even recipe 5's
embedded executable. That executable supplies the supervisor, plan reader
and its own interpreter. The base need not understand new plan fields.
An independently supplied runtime must match the launcher build.

- The contained desktop uses Xvnc, Openbox, websockify and noVNC. Missing
  tint2 on recipe 8 leaves the desktop usable without its panel. Without
  a contained desktop, require explicit host X11 consent before a graphical
  run. Apply the same rule to a recursive successor.
- The console runs the launcher package with the base virtual environment.
  Recipe 10 lacks the process monitor dependency. Without a qualifying
  console, omit its child, port, token and readiness wait. Keep the IDE
  available. A compatible console requires FastAPI, Uvicorn and psutil.

## Changing the contract

First identify the consumer and whether it can do useful work without the
new interface. Add a service or advance the recipe for an additive change.
Start a new family for an incompatible ABI or removal. Test the previous
boundary, the first supported image and the missing capability. For a new
console dependency qualify the package on the oldest accepted virtual
environment or advance both the builder recipe and console threshold.
Record that evidence when updating the dependency check. Document any
required user action under [R-COMPAT-001](../../requirements/devcapsule/r-compat-001-client-upgrades-require-no-user-action.md).

From `devcapsule-src`, run the executable specification with

```sh
.venv/bin/python -m pytest -q tests/unit/devcapsule/images/test_compatibility.py tests/unit/devcapsule/images/test_contract.py
.venv/bin/python -m pytest -q -m integration tests/integration/test_base_image_metadata.py
```

The [built-base test](../../../devcapsule-src/tests/e2e/test_built_base.py)
checks actual installed tools when qualifying a release image.
