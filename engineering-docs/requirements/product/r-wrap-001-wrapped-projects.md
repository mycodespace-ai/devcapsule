---
id: R-WRAP-001
title: Wrapped Projects
type: requirement
kind: concrete-requirement
status: accepted
priority: wanted
source_of_truth: repo
verification: [tests, manual]
external_refs: []
---

# R-WRAP-001: Wrapped Projects

## Statement

Owner direction, 2026-11-02, from the wrapped-projects work order. A
developer can work in a capsule on a repository that is not theirs and
carries no DevCapsule configuration, without imposing anything on it: the
configuration lives in a small wrapper repository of their own, and the
foreign repository is a Git submodule of it.

### The wrapper is an ordinary project

There is no new project kind. The wrapper's manifest is a schema-2 manifest
that additionally names its wrapped sources under `[sources."<path>"]`
(R-CONFIG-001). Every command that works on a project works on a wrapper.

### One command wraps one or more repositories

Owner direction, 2026-12-14. `devcapsule project wrap [options] DIR_OR_URL ...`
registers checkouts inside the wrapper at their existing paths and clones
URLs. Preserve single-URL use, including absolute external Git repositories
as local clone sources. Never relocate a working tree. A directory operand
uses the checkout's commit and origin without fetching, resetting work or
changing Git layout. A registered submodule keeps its mapping and pin.

The command, help and generated drawing share a single grammar. Each
`--set` and `--bind` takes a name and a value. Each `--authorize NAME VALUE`
may have its own immediately following `--justify JUSTIFICATION`. A bare
word after the value is a source. The grammar must give every valid command
one complete reading regardless of alternative order.

Check path conflicts and single-source options before the first registration.
Keep completed registrations on later failure and support retry. Apply
project settings once, declare the sources together and regenerate the
wrapper's marked guidance files. Preserve user guidance and fork intent.
No tool inference from foreign files.

Source and upstream addresses must be suitable for committing. Before any
registration reject network addresses with a password, HTTP userinfo or a
query string. Do not copy those addresses into diagnostics, wrap reports or
regenerated guidance. Leave existing Git and manifest records intact so the
owner can correct them. Ordinary SSH usernames remain supported.

### The checkout works after a recursive clone

Under [D-0018](../../decisions/product/d-0018-native-git-submodule-layout.md)
the wrapper records both a path and URL with the gitlink. Repeating wrap on
a recursive clone preserves Git access and local changes at every level.
A project rooted inside an absorbed submodule can use its own verified
writable metadata without mounting its parents. Disclose the extra bind,
preserve custom destinations or refuse, and reject unproven dependencies.

Owner direction, 2026-12-14. When a project needs both mounts, keep
`/workspace/<slug>` or the existing hash-prefixed default as a symlink
to the working tree. The IDE, terminal and agent must receive the original
path. That path must resolve to the working tree after each launch.
Tools that follow the link can see a different physical directory.
DevCapsule does not guarantee that they retain project or session identity.
Keep ordinary checkouts and compatible custom mounts at their exact paths.

Interactive launch can offer a previewed repair for an unmapped gitlink or
record the owner's reason for keeping it locally or across the project.
The migration leaves pins and staging intact. Batch launch never answers
a migration prompt or changes a registration.

### The foreign tree stays clean

Nothing is written inside a wrapped source: no DevCapsule files, no IDE
files, no toolchain selection files. The intent recorded for each source, learning
from the upstream or changing a fork, governs where changes and pull requests
go; the upstream is never written to unless its maintainers ask.

### The toolchain reaches the build

Declare tools as project capabilities. Remove the per-source Java option
and generated environment exports. Keep old annotations as metadata.
The [Java component order](../../work-orders/2026-12-14-java-component.md)
defines provider acceptance for 0.3.1.

## Verification

Test the declaration and generated guidance independently. Use disposable
Git repositories for mixed batches, recovery and no-transport adoption.
Verify the showcase with the selected JDK when the provider is available.

For path continuity, convert a populated standalone checkout to an
absorbed submodule. Verify the default path resolves to the same files,
run an existing script through the link, and verify commits in the project
and a child after recreation. See the [regression record](../../bugs/devcapsule/2026-12-14-submodule-changes-project-path.md).
