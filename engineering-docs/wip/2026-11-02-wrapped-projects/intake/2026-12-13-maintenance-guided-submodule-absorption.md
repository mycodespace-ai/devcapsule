# Offer a guided migration for embedded submodule Git directories

The product owner wants CLI help moving ordinary, already registered
submodules to Git's absorbed layout after a preview and explicit consent.
This belongs with wrapped-projects because it extends the nested checkout
and migration work in D-0018 and R-WRAP-001. A parent need not be a
DevCapsule wrapper. Keep repairing a missing mapping a separate operation.
Preserve existing layouts by default, including in unattended launches.

## Evidence from maintenance on 2026-12-13

Git 2.43.0 on Linux, separate disposable checkouts of a real outer repository,
DevCapsule and website. Both submodules started with embedded .git directories.
Running git submodule absorbgitdirs scoped to the DevCapsule path from
the outer root converted both. The recorded pair 9cb20ed9 and 91309a7a
and a second pair 4217a20b and eb253238 with an unstaged component lock
edit retained HEADs, index entries, remotes and diffs. The latter stayed
ahead of the outer pin. Each layout launched twice from inside a capsule
with the downloaded 0.3.1 RC8 PEX, host networking, rootless Docker 29.9.3
and xfce4-terminal. Docker needed a host-backed copy of the temporary
tree. Only the project and its Git database were bound under /workspace.
Recursive status, both histories, a temporary staged website file seen by
the parent, restoration, project info and config show passed on each run.

With another linked worktree on DevCapsule, Git refused with exit 128
before moving either directory. With one on website alone, Git moved
the parent and then refused the child with exit 128. Both remained usable.
After removing only the disposable linked worktree, retry completed the
remaining move. Repeating the operation left state unchanged.

## What acceptance would mean

Design the interaction for an ordinary parent and a project launched
from below it. Preflight the entire affected subtree before the first
move. Explain linked and stale worktree registrations, unavailable parent
metadata, affected descendants, and any need to stop a running capsule.
Never prune worktrees automatically. Allow deferral. Plan for partial
completion and retry. Verify pins, worktrees, staged and unstaged changes,
nested Git access and relaunch without exposing the ancestor checkout.
Decide the CLI entry point with the owner before implementation.
