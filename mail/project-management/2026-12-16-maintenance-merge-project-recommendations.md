# Merge updated project recommendations with local choices

The product owner identified this as required for v1 on December 16.
Project management, please record the requirement, assign ownership and
coordinate the work across component upgrades, checkout configuration and
the user documentation.

## The developer's goal

I pulled the team's changes. Let me adopt the new tools and defaults while
keeping the changes I deliberately made to my checkout. Show me where our
choices conflict and let me decide before anything changes.

## What happened on RC9

After #118 merged at `71e249d1`, the shared lock offered GitHub CLI 2.107.0.
We tested the published `v0.3.1-rc9` against an isolated copy of an existing
checkout's local version set. A fresh checkout got gh. The existing one
omitted it. `project init --regenerate` rebuilt the shared lock and left
the local selection without gh. `project config add github-cli` said it
was already included. The `project versions follow-project` preview added
gh but also replaced local Codex 0.177.4 with 0.172.0. We did not apply it.

In isolated launch preparation, `project run --with github-cli --save`
added only gh, retained every existing component pin and host answer, and
included gh in the next plain launch plan. This works for a known addition.
It leaves the developer to discover and reconcile each change individually.

## Proposed acceptance criteria

- Compare the previous project recommendation, the incoming recommendation
  and the checkout's selection. Preserve enough information to tell an
  inherited value from a deliberate override. For older checkouts where
  the baseline cannot be recovered, disclose the uncertainty and ask
  before replacing a local choice.
- Preview without writing. Show additions, removals, upgrades, downgrades,
  dependency changes and conflicts. Keep local-only choices and explicit
  opt-outs. Offer upstream-only changes. Resolve identical changes once.
  Ask about incompatible changes to the same selection.
- Let the developer accept a subset. Enforce required capabilities and
  compatibility. Keep IDE, resource, binding and host decisions intact.
  Require normal consent for new access. Leave the shared files unchanged.
- Prepare and validate before activation. A cancellation or failure keeps
  the previous usable selection. A subsequent preview recognizes the
  decisions already made. Keep the explicit option to follow the whole
  project recommendation.
- Demonstrate a next launch with gh 2.107.0 and local Codex 0.177.4 together.
  Cover conflicts, an omitted offer, a missing baseline and failed preparation
  in executable tests. Document the workflow and the difference between
  updating shared locks and reconciling one checkout.

## Existing agreements

See `engineering-docs/decisions/product/d-0010-developer-owned-version-sets.md`,
`engineering-docs/requirements/product/r-upgrade-001-component-version-sets.md`
and item 6 of the developer journey in
`engineering-docs/work-orders/2026-09-21-component-upgrades.md`.
The existing promise protects the developer's selection when upstream changes.
The missing operation is an explicit, selective three-way merge. CLI spelling
and storage design remain open.
