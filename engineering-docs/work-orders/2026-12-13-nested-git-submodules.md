# Nested Git submodules and raw gitlink migration

```dot
digraph work {
  rankdir=LR;
  node [shape=box];
  wrap [label="Wrap or clone"];
  tree [label="Git working tree"];
  launch [label="project run"];
  git [label="Git and IDE at the chosen root"];
  wrap -> tree [label="preserve Git layout"];
  tree -> launch [label="check metadata"];
  launch -> git [label="bind tree and, if required, its Git directory"];
  launch -> review [label="unregistered gitlink", style=dashed];
  review [label="Optional migration prompt"];
}
```

**Work order for wrapped-projects, 2026-12-13.** The owner assigned all three
outcomes to 0.3.1. This document replaces the external draft. It amends the
storage rule in [the original order](2026-11-02-wrapped-projects.md) for this
slice. [D-0018](../decisions/product/d-0018-native-git-submodule-layout.md) records the owner’s decision. This order describes intended behavior. The first PR delivers the design.
The second delivers the software, repository repair, requirements, user
guidance and acceptance evidence. Each gets its own Pair Review.

## What a collaborator should experience

A developer wraps a repository with `devcapsule project wrap URL`. A colleague
clones the wrapper with `git clone --recurse-submodules`. Both can rerun
`wrap` without damaging any initialized child. Each can launch a configured
project at an intermediate submodule. The terminal, coding agent and IDE
open the same directory. Ordinary Git works there and in its initialized
descendants. Nothing requires a manifest inside a foreign source.

A repository owner can also correct an older gitlink from the normal launch
dialogue. The next collaborator can then clone that submodule with Git alone.
Projects that intentionally manage the other checkout themselves can record why.

### Decisions and limits

- Keep Git's own layout. Leave existing embedded repositories in place.
  Replace the physical embedding clause of [R-WRAP-001](../requirements/product/r-wrap-001-wrapped-projects.md)
  in the implementation PR with a behavioral requirement covering clone,
  rerun and Git access. Keep the clean foreign tree and wrapper guidance rules.
- Follow [R-PRODUCT-002](../requirements/product/r-product-002-explicit-host-boundaries.md)
  for host exposure and [R-CONFIG-001](../requirements/product/r-config-001-conservative-writers-tolerant-readers.md)
  for configuration. A migration decision grants no host access.
- Keep the command grammar unchanged. The owner chose a transitional prompt
  in `project run`. No new command, option, background migration or mandatory
  project conversion. Preserve ordinary launches without Git.
- Defer general worktree support, separate object stores, creating a wrapper
  around an arbitrary existing folder, checkout synchronization, changing
  pins, and general workflow policy. The [workflow issue](../bugs/devcapsule/2026-12-05-workflow-is-silent-on-gitlinks.md)
  covers other questions about pin ownership and reporting. Leave it open.
  Archive repositories and a future collection of wrapped projects motivate
  the design. Neither requires new product concepts here.

## Evidence behind the change

Checked against main `74f17355` and release `93ee6c1c`. Both carry the same
[wrap operation](../../devcapsule-src/devcapsule/wrap.py),
[first-wrap tests](../../devcapsule-src/tests/test_wrap.py) and
[launcher](../../devcapsule-src/devcapsule/launch/pycharm/_launcher.py).

1. The operation requires a wrapper repository and a URL. It calls
   `git submodule add`, checks existing registrations by path and rejects
   unrelated existing directories. An isolated Git 2.43 run staged both
   `.gitmodules` and the mode-160000 entry. A recursive clone populated L2,
   L3 and L4. The draft's suggested cause for missing mappings did not reproduce.
2. On that clean clone, repeating the same wrap moved L2's Git directory
   with `_embed_git_directory`. L3's relative pointer still named the old
   directory. Git reported `fatal: not a git repository` there. The move
   also changes the base for paths back from descendant Git directories.
3. Copying only L3 into a temporary layout reproduced the launch failure.
   Copying its Git directory to the corresponding second location restored
   status, log and diff in L3 and L4. A commit in L4 was visible to L3.
   Returning the two trees to the hierarchy made L2 and L1 report dirty
   descendants. This exercise used local files. Docker and IDE acceptance
   remain due.
4. Commit `c995eaae` removed the website mapping. A fixture with the actual
   `website` pin failed initialization with “No url found”. Adding only the
   public HTTPS mapping allowed an anonymous recursive clone. The checkout
   was clean at `eb25323894966a240c2d4391bfb0be1cffc5bccc`.

## 1. Preserve the wrapper and its sources

Keep URL and path validation, including symlink checks, ahead of writes.
Use the registered path even if the subsection name differs. For a new source,
let Git add and stage the mapping and gitlink together. For a matching
registration, keep the initialized source or initialize a missing checkout
at its recorded commit. Remove the relocation and configuration rewrite.
Do not absorb, de-absorb or rewrite descendants. Keep local changes, detached
heads and existing Git directories intact. Repeating the operation must
leave an initialized clean source clean. Preserve recovery after interruption.

A conflicting URL, unrelated directory or existing unmapped gitlink needs a
specific diagnostic. An unmapped link in a configured wrapper can be reviewed
at the next interactive launch. Otherwise explain how to supply a mapping in
`.gitmodules` before retrying. Never infer a new wrap from an unregistered
directory. Preserve generated guidance, customizations, and the automatic
recorded-E2E skill installation outside foreign trees. Teach users to initialize
nested dependencies recursively.

## 2. Plan the smallest sufficient mounts

```dot
digraph mounts {
  rankdir=LR;
  node [shape=box];
  w [label="Host L1/L2/L3\nincludes L4"];
  g [label="Host L1/.git/modules/L2/modules/L3\nincludes modules/L4"];
  cw [label="A/L2/L3"];
  cg [label="A/.git/modules/L2/modules/L3"];
  w -> cw [label="rw"];
  g -> cg [label="rw"];
  cw -> cg [label=".git"];
  cg -> cw [label="core.worktree"];
}
```

Here L1 is the outer checkout. L2 through L4 are initialized submodules.
Git stores an absorbed submodule's database under its parent's Git directory.
The working tree contains a small `.git` file pointing there. The database
contains the index, refs, objects, configuration and usually a relative path
back to the working tree. A linked worktree may instead depend on a shared
database. A pointer alone cannot distinguish the two.

### Admission on the host

Before Docker creation or reuse, resolve the selected real project root W.
Inspection is read-only. Never fetch, initialize missing descendants, run
project scripts or follow arbitrary directory links to discover repositories.
Use Git's tracked gitlinks and exact paths, with NUL-safe parsing. Bound
recursion to initialized descendants, detect cycles and fail closed on
ambiguous external dependencies. Treat an uninitialized child as absent.
Check a directory's own marker before using Git there, so discovery cannot
silently fall through to a parent repository.

| Observed state | Plan |
| --- | --- |
| No root Git marker, or a real self-contained Git directory | Keep the current single project bind. Check known child pointers before promising nested Git access. |
| Relative pointer with all required data inside W | Keep one bind if both directions resolve inside it. |
| Proven absorbed root with an external Git directory G | Bind W and exactly G after the checks below. |
| Child needs a third external location | Refuse that layout. Explain which child needs independent metadata. |
| External common directory, absolute pointer or reverse path, missing target, unsafe indirection or external object alternate | Refuse before launch. Give the path, cause and a safe remedy. |

For an external G, establish membership independently of the child's pointer.
Walk the real enclosing repositories up to a self-contained ancestor.
At each edge verify the parent's stage-zero gitlink, unique submodule name
and path mapping and the expected database under that parent's actual
`modules/` directory. Handle multi-component paths and names that differ
from paths. Compare the proven directory to the resolved target. Check local
`core.worktree` resolves back to the exact child. Reject missing or ambiguous
proof, ancestor databases, siblings, symlink redirection, path overlap,
unexpected nested mounts and escapes. A project-supplied path, matching
basename, arbitrary common ancestor or rawlink exception proves nothing.

Check each admitted database and initialized descendant for `commondir`,
alternate object stores and pointer dependencies. Reject unsupported layouts
rather than adding binds for them. A safe fallback is a fresh independent
recursive clone in a different directory after preserving local work.
Never prescribe deleting alternates or assume `absorbgitdirs` repairs an
already absorbed repository.

The following approval mechanism is a design proposal. [D-0012](../decisions/product/d-0012-host-access-asked-only-when-recommended.md)
continues to govern optional host capabilities. Here a working Git checkout
requires its database. The second bind permits writes to Git objects, configuration and hooks that
the host may later use. Show the exact source, destination and write access
in the launch review. Require checkout-local approval for a newly discovered
external Git directory, tied to the verified checkout and resolved pair.
Revalidate on every launch and invalidate approval on a changed pair.
Use the existing required-answer behavior for missing authorization in
batch mode. Project settings cannot approve host access. If the existing
consent path cannot express this without new CLI syntax, stop for the owner.
Keep this separate from the optional gitlink prompt in section 3.

### Translation and launch

Compute the common host ancestor H of W and G only after admission. Let A
be the existing per-project destination used as an isolated anchor for a
two-bind layout. For each host path P, use `A / P.relative_to(H)`. In the
example, W becomes `A/L2/L3` and G becomes `A/.git/modules/L2/modules/L3`.
The original file contains `gitdir: ../../.git/modules/L2/modules/L3`.
The reverse path is `../../../../../L2/L3`. Resolve both strings lexically
at the translated locations and prove exact equality in both directions.
Apply the same checks to descendants. Refuse paths that require traversal
above the anchor, cross reserved destinations, collide with other mounts
or cannot be represented safely to Docker. Bind neither H nor any ancestor
working tree or parent Git database. Avoid creating mount points within
host-backed directories. Leave Git's environment and stored paths alone.

A single typed plan carries the effective working path and optional metadata
bind from [project planning](../../devcapsule-src/devcapsule/project.py)
through launch, command preview, reuse checks, shell attach and IDE startup.
Keep identity, persistent home and IDE state keyed to the original project.
Ordinary projects keep their exact configured destination. Treat the stored
init default `/workspace/<slug>` as the anchor for absorbed projects. Show
the effective leaf in the review. The schema stores no provenance for an
explicit value equal to this default. For any other custom
destination on an absorbed project, preserve it exactly if both directions
and isolation permit it. Otherwise report the conflict before launch and
explain how to use the default. Never silently reinterpret an explicit path.

Use the effective path for Docker's working directory, `PROJECT_PATH`,
console and IDE arguments. Compare both sources, destinations, permissions
and working directory when deciding reuse. Follow normal recreation rules
on mismatch. Verify parent traversal and writable leaves under both Docker
modes. Do not rely on presumed ownership of Docker-created directories.

## 3. Migrate raw gitlinks at launch

A mode-160000 index entry records a commit, with or without a URL. Git
finds the clone URL through the matching `path` in the owning repository's
`.gitmodules`. Never classify a different subsection name, an uninitialized
tree, or a checkout ahead of its pin as a missing mapping.

### Discovery and interaction

Inspect the selected project's own index once during a normal
[`project run`](../../devcapsule-src/devcapsule/commands/project.py).
Limit repair to the selected repository root. Do not edit a foreign source
or ancestor. If a nested repository owns a problem, identify the owner
and leave the repair there. Do not search the whole filesystem or contact
remotes on every launch. Reuse the [elicitation engine](../../devcapsule-src/devcapsule/elicitation.py)
for terminal input. Avoid a second prompt when launch preparation runs
again after an upgrade. Reload configuration after accepted settings changes.

For each unresolved path in stable order, show the consequence and proposed
action. For several findings, show the count and let the user defer the
remainder. Render paths and URL suggestions safely. A representative dialogue:

```text
website is pinned at eb253238. Git has no URL to fetch it on a fresh clone.
Suggested URL: https://github.com/mycodespace-ai/devcapsule-website.git

1  Review a repair
2  Keep this raw gitlink in my checkout
3  Keep this raw gitlink for this project
4  Decide later and continue
5  Cancel launch
Choice [4]:
```

- Enter or end of input defers outstanding migrations. Re-prompt on invalid
  input. Cancel ends launch before Docker starts. Explicitly confirmed
  earlier changes remain visible. Show their summary even on cancellation.
- A noninteractive run warns on standard error and continues. Keep the
  existing behavior for unrelated required answers. `--print-command` cannot
  prompt, save, fetch or contaminate command output. Neither `--save` nor
  `--force` implies consent. Omit the prompt when nothing needs attention.
- A missing checkout or remote still permits an explicitly supplied URL.
  Use only the child's own origin as a suggestion. Never use an inherited
  parent remote. For known public GitHub projects prefer canonical HTTPS.
  Never print or store embedded credentials. Never silently publish a
  developer's fork, private host, local path or URL rewrite. Accept an
  explicit, reviewed portable URL. Reject unsafe schemes, remote helpers,
  options, control characters, secrets and ambiguous paths. Offer deferral
  when a safe suggestion or a usable URL is unavailable.

### Repair means restoring the mapping

Preview the exact change and require a separate affirmative confirmation,
default no. Show which commit stays pinned. Add a unique section with the
exact path and URL, or complete one unambiguous missing URL. Preserve other
sections, names, comments and values. Use Git-compatible quoting and validate
the result with Git. Handle spaces, unusual names and multi-component paths.
Do not overwrite a differently mapped section, duplicate path or URL.

Refuse automatic edits to a linked, nonregular, conflicted, malformed or
locally modified `.gitmodules`. Refuse an unmerged, staged or changing pin.
Handle a missing file in an otherwise clean tree. Recheck the inspected
state immediately before an atomic write and preserve permissions.
Explain any refusal and allow the user to continue unchanged. Show the
file to review and commit. Leave staging and committing to the developer.
Never initialize, reset, absorb, fetch or update a checkout as part of this
repair. An unverified URL is a suggestion. Only a fresh recursive clone
proves availability to a particular collaborator.

### Remembering intent

Use the existing external checkout settings location for a local exception
and tracked
`.devcapsule/devcapsule.toml` for a shared one. Store a path relative to
the owning project in a quoted TOML key. For example:

```toml
[rawlinks."engineering-docs/archive"]
reason = "The archive is provisioned separately for this project."
```

Require a nonempty shared reason. Offer a default explanation for a private
acknowledgment. Preview a shared edit and confirm before writing. Route
writes through the configuration layer. Preserve unrelated keys and comments.
Match exactly one normalized relative path with no traversal, aliases or
patterns. Read either scope as acknowledgment for that path alone. Never
suppress malformed registrations, conflicts or mount errors. A stale
exception for a registered or removed link has no effect. Document removal
of the table to ask again. Verify older readers can still load the checkout. If they reject unknown
keys, keep the local table in a dedicated adjacent TOML file owned by the
checkout. Keep these preferences out of capability locks,
runtime identity and access grants. Do not add a separate YAML file.

## 4. Repair this repository

Use [the website repository](https://github.com/mycodespace-ai/devcapsule-website)
as the first real migration. Register `website` in the root `.gitmodules`
with `https://github.com/mycodespace-ai/devcapsule-website.git`. Compare
the mode and full object ID before and after against the actual PR base.
Keep the existing pin, even if the website has advanced. Preserve the local
checkout's remote. Match the contributor instructions and the
[website helper](../../scripts/website.sh). Remove duplicated raw checkout
logic in [tests](../../.github/workflows/tests.yml) and
[website CI](../../.github/workflows/website.yml) where standard Git can
fetch the exact revision. Preserve documentation refs, recursive dependencies,
public access and publication restrictions. Check historic refs that still
lack the mapping before removing fallback handling. Do not publish a site.

## 5. Evidence required before shipping

| Exercise | Passing evidence |
| --- | --- |
| Pure planning tests | One project bind for ordinary roots and L1. Exactly two for absorbed L2, L3 and L4. Both path directions, custom destinations, reserved paths, names unlike paths, spaces and sibling collisions covered. |
| Real Git integration | Create L4 first, then L3 and L2, and wrap L2 from L1. Commit and clone recursively in a clean home. Restrict local transport permission to fixtures. Rerun wrap twice on clean and dirty clones. Verify every pointer, pin, staged entry, skill and foreign tree. Test embedded legacy sources too. |
| Isolation and refusal | Include sibling, parent and grandparent marker files and objects. Reject forged pointers, symlinks, shared worktrees, external alternates, absolute or inconsistent reverse paths, missing metadata and changed approvals. No extra mounts or writes on refusal. |
| Launch and reuse | Inspect the actual bind list and working directory. Exercise shell, IDE, agent and command preview. Repeat with rootless Docker, stop/start and recreation. Verify no parent files or parent Git database are reachable through project binds. Verify write ownership from both sides. |
| Nested edits | In the L3 capsule run status, log and diff in L3 and L4. Commit in L4. Check L3 reports a new commit and ancestors report nested dirt under default Git settings. Parent pins stay unchanged until explicitly committed. Add a child in a disposable fixture and verify host Git still works. |
| Migration dialogue | Cover every response, missing origin, credentials, malformed or dirty files, multiple paths, cancel, repeated launches, conflicting state, failed writes, interactive reload, batch and preview. Verify exact file diffs, untouched index, settings scope and no prompt after acknowledgment or repair. |
| Collaborator experience | From a fresh clone without SSH credentials initialize website recursively, compare the pinned commit, run website checks and check clean status. Verify the hosting link on the merged ref before claiming that the reported 404 is gone. |

Follow [local validation](../../WORKFLOW-LOCAL.md#validation-commands).
Use the full build gate for both PRs. Put subprocess cases in integration,
run Docker tests on the candidate source and repeat the user journey with
the downloaded candidate. Include evidence in the
[release record](../releases/v0.3.1/README.md) through maintenance.
Update current wrapping, host boundary and migration guidance, the CLI
reference where behavior changes, and test the website build.
Unit tests alone cannot establish mount isolation or rootless compatibility.

## Review and stopping points

The implementor chooses internal types, test fixtures and wording within
these contracts. Ask the owner before widening host access, changing
existing explicit paths, requiring new command syntax, moving a pin or
dropping an acceptance case. Report any conflict between the migration and
an established project contract. Keep the original file safe until the
adapted work order is committed. Record design review findings before
implementation. Review the implementation separately, including tests and
release evidence. The owner merges each release PR.
