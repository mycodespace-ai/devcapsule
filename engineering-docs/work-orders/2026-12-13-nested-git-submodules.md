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
[first-wrap tests](../../devcapsule-src/tests/integration/test_wrap.py) and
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
Inspect all index stages by exact path before branching on directory
existence. Reject unresolved conflicts and report an unregistered
mode-160000 entry even if its directory is absent. Match registrations
by path even when the subsection name differs. For a new source let
Git add and stage the mapping and gitlink together. For a matching
registration, keep the initialized source. For a missing checkout use
`git submodule update --init -- <path>` at the recorded commit. Retain
that direct-child scope for unattended recovery. Fetching transitive
repositories is a separate, explicit developer action.
Remove the relocation and configuration rewrite.
Do not absorb, de-absorb or rewrite descendants. Keep local changes, detached
heads and existing Git directories intact. Repeating the operation must
leave an initialized clean source clean. Preserve recovery after interruption.

A conflicting URL, unrelated directory or existing unmapped gitlink needs a
specific diagnostic. An unmapped link in a configured wrapper can be reviewed
at the next interactive launch. Otherwise explain how to supply a mapping in
`.gitmodules` before retrying. Never infer a new wrap from an unregistered
directory. Preserve generated guidance, customizations, and the automatic
recorded-E2E skill installation outside foreign trees. Update `ProjectWrapCommand.help` and the wrap module description
to remove the embedding promise. In both `render_agents` and `render_readme`
teach users to review dependency URLs before running
`git submodule update --init --recursive` on an existing clone.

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

Before each Docker launch, resolve the selected real project root W.
Inspection is read-only. Never fetch, initialize missing descendants, run
project scripts or follow arbitrary directory links to discover repositories.
Use Git's tracked gitlinks and exact paths, with NUL-safe parsing. Bound
recursion to initialized descendants, detect cycles and fail closed on
ambiguous external dependencies. Treat an uninitialized child as absent.
Check a directory's own marker before using Git there, so discovery cannot
silently fall through to a parent repository.

| Observed state | Plan |
| --- | --- |
| No root Git marker, or a real self-contained Git directory | Use one project bind after validating initialized descendants. A plain folder needs no Git inspection outside its root. |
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

Treat the entire parent mapping as untrusted. Parse names and paths as
relative components before joining. Reject leading slashes, empty segments,
`.`, `..`, and symlinks on the way to or under `modules/`. A legitimate
name can have several components. Require strict containment beneath
the parent's real modules directory. Never resolve a malicious name
first and then use that result as evidence of ownership. Recheck before
launch. A changed path invalidates the plan.

Inspect only initialized, tracked descendants. Accept legacy embedded
`.git/` directories inside W when self-contained. Their own embedded or
absorbed children must resolve inside the planned binds. A broken pointer
or escaping dependency in an initialized child refuses launch even under
an ordinary root. Report the offending child and how to recover it.
An unmapped pin alone is a migration finding, independent of this check.

Check each admitted database and initialized descendant for `commondir`,
alternate object stores and pointer dependencies. Reject unsupported layouts
rather than adding binds for them. A safe fallback is a fresh independent
recursive clone in a different directory after preserving local work.
Never prescribe deleting alternates or assume `absorbgitdirs` repairs an
already absorbed repository.

### What the developer sees

On 2026-12-13 the owner chose disclosure after proof. The verified Git
directory belongs to the selected repository, as an embedded `.git/` does.
Before launch show its exact source, destination and write access in
the launch summary, including in unattended runs. Writes can change Git
objects, configuration and hooks the host may use later. A preview must
show the same planned bind without launching.

Do not ask a second authorization question or add a new flag, checkout
grant, manifest recommendation or batch status-3 decision. Keep optional
host capabilities under [D-0012](../decisions/product/d-0012-host-access-asked-only-when-recommended.md).
Revalidate every launch. If proof fails, refuse the mount and launch.
A prompt, project setting or prior successful launch cannot override this.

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
through launch, command preview, runtime configuration and IDE startup.
Keep identity, persistent home and IDE state keyed to the original project.
Ordinary projects keep their exact configured destination. For a two-bind
launch, the owner chose to preserve custom paths. Use the following rules.

1. Recognize `/workspace/<project slug>` and the historical form
   `/workspace/<12 lowercase hex digits>-<sanitized name>` as anchors A.
   The historical digest belongs to the original host path. Do not
   recompute it from a collaborator's clone. Match the entire component.
   An explicit value equal to a default is indistinguishable in this schema.
   Show the effective leaf in the launch summary.
2. Otherwise treat the configured path C as the exact requested working
   directory. Require the complete suffix `W.relative_to(H)`. Remove
   that suffix to derive A. For example, `/team/code/L2/L3` yields
   `/team/code`. Check the reverse path and both destinations as above.
3. Refuse an incompatible suffix, a reserved anchor such as `/` for
   `/L2/L3`, or any collision. Name the requested path and the compatible
   default. Never silently relocate a custom path or edit the manifest.

Validate A, the working destination and the metadata destination with
`normalize_project_mount`. Reject commas, double quotes and control characters
in both bind sources and destinations before Docker argument formatting.
The Docker mount parser and the launcher's comma splitting must agree.
When launching from another capsule, use
[`translate_bind_sources`](../../devcapsule-src/devcapsule/host_daemon.py)
for both binds. Check the translated source strings too. Refuse an
untranslatable source before the daemon can create an empty directory.

### The running capsule must find itself

Keep the persistent manifest, resolution, and launcher root in their
original coordinate system. Pass the effective leaf explicitly through
`ProjectRunCommand._run` to each of the following consumers.

- Use the leaf in launch options, Docker `--workdir`, `PROJECT_PATH`,
  terminal and IDE startup, the console project root and `session_manifest`.
- Feed it to [`project_runtime_plan`](../../devcapsule-src/devcapsule/project_runtime_plan.py)
  for both user identities. A template must receive the leaf as its project path.
- Pass it to [`LaunchConfiguration.capture`](../../devcapsule-src/devcapsule/runtime_configuration.py)
  as `runtime-root` in `launch-context.json`. Inside the capsule,
  `discover_project`, `for_project` and `RuntimeConfiguration.current`
  must agree on that exact root. Preserve the host-side `launcher-root`.

The release launcher uses `docker run --rm -i`. Each new invocation plans
both binds from current facts. End a session and rerun `project run` to
check persistence. This work adds no container lifecycle operations.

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
remotes on launch. In `ProjectRunCommand._run`, run the optional dialogue
once after required launch answers and the final post-upgrade selection,
before capturing files for the running session. Keep it outside
`prepare_launch`, which can run twice. Give the dialogue input and output
streams. Read EOF as deferral at every question. The mandatory-answer
path in `Elicitor` treats EOF as missing. Reload affected settings after
an accepted write without repeating questions or losing launch overrides.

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
  parent remote. For `git@github.com:OWNER/REPO.git` or
  `ssh://git@github.com/OWNER/REPO.git`, offer
  `https://github.com/OWNER/REPO.git` after validating exactly those
  host and path components. This offline spelling change proves neither
  visibility nor ownership. Do not query GitHub during discovery.
  Let the user edit or replace the suggestion before preview, including
  when their origin is a fork. Keep the child's own remote unchanged.
  Never print credentials or guess a public URL for another host.
  Reject local paths, secrets, unsafe schemes, remote helpers, options,
  control characters and ambiguous inputs. Leave deferral available.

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

Use a separate TOML file beside the selected checkout input. Append
`.rawlinks.toml` to its full filename, including for named checkouts.
For example, `devcapsule.checkout.toml.rawlinks.toml` belongs to the default
checkout. This file must never match the checkout discovery glob.
The [checkout reader](../../devcapsule-src/devcapsule/configuration/file_formats.py)
rejects extra fields. Keep its file unchanged. Use the same table shape in
tracked `.devcapsule/devcapsule.toml` for a project-wide choice.

```toml
[rawlinks."engineering-docs/archive"]
reason = "The archive is provisioned separately for this project."
```

Require a nonempty shared reason. Offer a default explanation for a private
acknowledgment. Route writes through configuration storage. Preserve
unrelated values and the leading comment block. The
[manifest renderer](../../devcapsule-src/devcapsule/configuration/manifest_document.py)
can reorder fields and drop internal comments. Show the complete diff
and require explicit confirmation. Decline a shared edit on schema 1
with guidance to use a private exception or defer. Never change schema
as a side effect. Refuse malformed, linked or concurrently changed files.
Match exactly one normalized relative path with no traversal, aliases or
patterns. Read either scope as acknowledgment for that path alone. Never
suppress malformed registrations, conflicts or mount errors. A stale
exception for a registered or removed link has no effect. Document removal
of the table to ask again. Keep preferences out of capability locks, runtime identity and access grants.
Verify older readers still load the checkout and preserve unrelated fields.

## 4. Repair this repository

Use [the website repository](https://github.com/mycodespace-ai/devcapsule-website)
as the first real migration. Register `website` in the root `.gitmodules`
with `https://github.com/mycodespace-ai/devcapsule-website.git`. Compare
the mode and full object ID before and after against the actual PR base.
Keep the existing pin, even if the website has advanced. Preserve the local
checkout's remote. Match the contributor instructions and the
[website helper](../../scripts/website.sh). Keep `id: fetch-website` in the
[tests workflow](../../.github/workflows/tests.yml) (`docs-build`) and
[website workflow](../../.github/workflows/website.yml) (`build`, `candidate`).
Use standard recursive initialization for a mapped pin. For historical
refs with no mapping retain the explicit HTTPS fetch of the exact gitlink
SHA and recursive initialization. Inspect the checked-out ref, including
`inputs.checkout_ref`. Never turn a mapped checkout failure into a silent
fallback. Preserve sibling modules, SSH-to-HTTPS handling, documentation
refs, public access and publication restrictions. Do not publish a site.

## 5. Evidence required before shipping

| Exercise | Passing evidence |
| --- | --- |
| Pure planning tests | One project bind for ordinary roots and L1. Exactly two for absorbed L2, L3 and L4. Both path directions, custom destinations, reserved paths, names unlike paths, spaces and sibling collisions covered. |
| Real Git integration | Create L4 first, then L3 and L2, and wrap L2 from L1. Commit and clone recursively in a clean home. Restrict local transport permission to fixtures. Rerun wrap twice on clean and dirty clones. Verify every pointer, pin, staged entry, skill and foreign tree. Test embedded legacy sources too. |
| Isolation and refusal | Include sibling, parent and grandparent marker files and objects. Reject forged pointers, symlinks, shared worktrees, external alternates, absolute or inconsistent reverse paths, missing metadata and substituted targets after inspection. No extra mounts or writes on refusal. |
| Repeated launches | Inspect actual binds, read-only rootfs and working directory. Verify traversal of synthetic parents and writable leaves under rootful and rootless nested-user Docker. Test a containerized launcher. End and relaunch. Check persistent IDE and home state, and replan after metadata changes. |
| Runtime discovery | At L3 verify the terminal, IDE, agent, preview, session log and launch context agree. Run `devcapsule project info` and `devcapsule project config show` inside. Check decision lookup and the console. Probe isolation of ancestor working files and databases. |
| Nested edits | In the L3 capsule run status, log and diff in L3 and L4. Commit in L4. Check L3 reports a new commit and ancestors report nested dirt under default Git settings. Parent pins stay unchanged until explicitly committed. Add a child in a disposable fixture and verify host Git still works. |
| Migration dialogue | Cover every response, missing origin, credentials, malformed or dirty files, multiple paths, cancel, repeated launches, conflicting state, failed writes, interactive reload, batch and preview. Verify exact file diffs, untouched index, settings scope and no prompt after acknowledgment or repair. |
| Collaborator experience | From a fresh clone without SSH credentials initialize website recursively, compare the pinned commit, run website checks and check clean status. Verify the hosting link on the merged ref before claiming that the reported 404 is gone. |

Retire the entire legacy `devcapsule-src/tests/test_wrap.py` when replacing
its embedding assertions. Preserve its coverage. Put pure planning and
rendering cases in `tests/unit/devcapsule/test_wrap.py` and Git and CLI
fixtures in `tests/integration/test_wrap.py`, including linked-worktree wrap
behavior. Keep CLI imports, monkeypatches and real Git out of pure tests.
Extend [the workflow integration test](../../devcapsule-src/tests/integration/test_ci_workflow.py)
for both mapped and historical unmapped pins across all three jobs. Exercise
a pin behind the branch tip with nested SSH dependencies.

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
