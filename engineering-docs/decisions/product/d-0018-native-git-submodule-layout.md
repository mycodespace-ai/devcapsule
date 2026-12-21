---
id: D-0018
title: Preserve Git's native submodule layout
status: accepted
date-proposed: 2026-12-13
date-decided: 2026-12-13
decided-by: Costin Cozianu
requirements: [R-WRAP-001, R-PRODUCT-002, R-CONFIG-001]
supersedes:
superseded-by:
---

# D-0018. Preserve Git's native submodule layout

## Context

A wrapper can contain repositories which themselves have submodules.
Recursive clones put their Git databases inside the outer repository's
metadata. Moving one database can invalidate relative paths in its children.
A capsule opened below the outer root can lose access to its own Git data.
A separate problem affects collaborators when a committed gitlink has no
URL in `.gitmodules`. The pin identifies a revision but cannot locate it.

## Options considered

### Continue embedding Git directories

A single bind remains sufficient for a self-contained repository. Each
relocation must repair all references in both directions. A fresh recursive
clone recreates the original layout, so the repair has to be repeated.

### Preserve the layout Git creates

Reruns can leave initialized sources alone. A launch inside an absorbed
submodule requires proving which metadata belongs to the project, mapping
a second writable directory and testing both Docker modes.

### Require the outermost checkout

The launcher can use its existing project bind. It would expose unrelated
projects and parent metadata when a developer wanted only one submodule.

## Decision

Keep Git's native layout and existing embedded repositories. Require
wrapping, cloning and repeating the operation to preserve working Git in
initialized descendants. Support a project rooted at an absorbed submodule
by preserving relative paths and mounting only its tree and its own verified
Git directory. Keep host access explicit.

For unregistered gitlinks offer repair or acknowledgment at interactive
launch. Support a private checkout choice and a shared project choice.
Keep the CLI grammar unchanged. Restore the public website mapping at its
existing pin. These changes target 0.3.1.

## Rationale

Git already writes mappings on a normal wrap. The reproduced failure
followed relocation on a clean recursive clone. Keeping Git's layout
eliminates that mutation. A narrow second mount preserves ordinary Git and
IDE discovery without exposing a parent tree. A transitional prompt helps
owners repair old pins at the moment they encounter them. It also lets a
project explain intentional exceptions without adding permanent commands.

## Consequences

On 2026-12-14 the owner refined the default mount rule after a
[checkout conversion broke existing paths](../../bugs/devcapsule/2026-12-14-submodule-changes-project-path.md).
The physical layout uses a separate anchor under `/project-layout`.
The launcher stages a symlink at the configured default name in a
temporary, read-only directory mount at `/workspace`. This keeps the
original path usable without mounting more of the host checkout. The
owner accepts that tools which resolve the link may identify a new
project and require a tool-specific workaround. This amendment
supersedes the default anchor in the original work order. Compatible
custom mounts keep their exact destination.

The [work order](../../work-orders/2026-12-13-nested-git-submodules.md)
defines the design and review sequence. Its implementation changes the
storage clause in [R-WRAP-001](../../requirements/product/r-wrap-001-wrapped-projects.md).
Review writable metadata under
[R-PRODUCT-002](../../requirements/product/r-product-002-explicit-host-boundaries.md).
Acknowledging a gitlink cannot confer access or change a pin.

## Reopen if

Revisit the mount contract if Git introduces another mandatory external
dependency or a supported Docker mode cannot isolate the two leaves.
