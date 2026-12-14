# Owner work order for the release after 0.3.1

The owner asks project-management to schedule and assign this cross-workstream
order for the first release after 0.3.1. Acknowledge and file the attached
order with its index entry on the owning branch. Route it to the implementing
workstream or workstreams and reconcile the earlier workflow-improvements
proposals. No implementation or policy change belongs on release-0.3.1.

The following self-contained patch against main 57b127ee contains the complete
work order and index entry. Checked with git apply --check against that tree.
Recheck on the receiving branch before filing. Product validation follows
implementation.

```diff
--- a/index.md
+++ b/index.md
@@ -155,6 +155,7 @@
 
 ## Work Orders
 
+- [When I type `git branch` — branches, checkouts and local coordination](engineering-docs/work-orders/2026-12-14-branches-checkouts-and-local-coordination.md)
 - [Nested Git submodules and raw gitlink migration — 0.3.1](engineering-docs/work-orders/2026-12-13-nested-git-submodules.md)
 - [Project initialization profiles (`--profile static-web`) and `project init` slot value queries — 0.3.1](engineering-docs/work-orders/2026-12-01-project-profiles.md)
 - [CLI syntax and help discovery — owner decisions and review](engineering-docs/work-orders/2026-11-17-cli-syntax-and-discovery.md)
--- /dev/null
+++ b/engineering-docs/work-orders/2026-12-14-branches-checkouts-and-local-coordination.md
@@ -0,0 +1,145 @@
+# When I type `git branch`
+
+**Owner work order · 14 December 2026 · First release after 0.3.1**
+
+Project management owns scheduling and assignment across workflow, CLI and
+documentation. The owner requests the complete user promise, implementation
+and evidence in the successor release. No change to 0.3.1 is requested.
+This order consolidates the December 14 discussion and supersedes the earlier
+drafts sent to workflow-improvements at 540bdb41 and 0c1d7c74 where they differ.
+
+## What the developer should be able to count on
+
+I work in the project already open in my IDE. After ten completed changes,
+`git branch` should look as it did before the first, apart from work that
+still has a reason to be there. I can understand every unfinished effort,
+resume it with a different agent and find a finished effort in Git history.
+I can do my ordinary work offline. A user on an old release can find the
+source and start a fix herself.
+
+**If it is worth a branch or worth assigning to a developer, it is worth
+writing down the intent and what “done done” means.** Use the existing issue,
+task or work order when it suffices. The agent drafts the missing detail.
+The owner settles product choices. Keep a small assignment small.
+
+## Deliverables and acceptance
+
+1. **Document the promise and make the rules consistent.** Work backwards
+   from a developer starting a feature from main, a fix for an open release
+   from that release, and an urgent interruption with edits in the IDE.
+   Name the base and delivery target. Preserve release integration direction
+   and workstream selection rules. Ordinary work uses one checkout and one
+   task branch. Another agent, a second opinion or a restart adds neither.
+   Explain simultaneous edits, formal Pair Review and isolated tests as
+   exceptions. Reconcile the reusable rules, local review procedure, agent
+   briefs, packaged templates, user guides and CLI help. Keep basic checkout
+   behavior useful without adopting the optional workflow. Test instructions
+   on an existing installation and a fresh bootstrap.
+
+2. **Make each unfinished branch explain itself.** Before starting, agree on
+   intent, observable completion conditions and how to verify them. Use the
+   workstream’s existing status file for distinct branch entries. Include
+   target, owner, last checkpoint time and SHA, local versus pushed state,
+   checks and limitations, remaining work and next step. Record when and why
+   work paused, who or what can resume it, and any decision needed. Checkpoint
+   incrementally. On unexpected interruption distinguish the last verified
+   state from the time of discovery. Preserve unknowns. An old commit or an
+   expired claim cannot establish a crash. Keep machine paths and secrets
+   out of shared records. Close against the agreed evidence and preserve
+   the reason for the change in the durable handoff and merge.
+
+3. **Implement read-only branch inspection.** From an unrelated dirty
+   checkout, a developer can ask about one branch without switching, claiming,
+   fetching synchronously or altering files. Start with the proposed
+   `devcapsule workflow status <branch>`. Preserve the existing overview and
+   the current meaning of `status --branch` as a coordination ref selector.
+   Show intent, completion conditions, pause, last tested revision, current
+   facts and a link to details. Indicate missing records, divergence, newer
+   tips, stale remote observations and incomplete visibility. Include a
+   human-readable inventory explaining which names remain and why.
+
+4. **Implement local operation with asynchronous coordination.** Use a real
+   local `coordination` branch through Git plumbing. Keep it separate from
+   `ws-project-management/coordination` and never check it out for editing.
+   Brief, status, claims, publication and mail must remain usable locally
+   during a network failure. Make an update immediately visible to another
+   session in the same clone. Preserve pending updates through exit and
+   restart. Retry in the background, provide an explicit way to wait for
+   sync, and distinguish saved locally from accepted by the authoritative
+   remote. An independent clone is a different participant. Handle first
+   contact, concurrent writers, expired claims, idempotent mail delivery,
+   conflicting takes, competing handoffs and connection loss after a push.
+   Preserve both sides on conflict and surface unresolved ownership. Do not
+   silently discard updates, resurrect consumed mail or force-push. Shared
+   delivery and integration still require remote verification.
+
+5. **Account for creation and retirement.** Keep main, standing workflow
+   roles and the message bus. Retain release branches permanently on the
+   authoritative remote, with immutable tags. A local release branch is
+   needed only during use. Distinguish local branches, remote-tracking refs
+   and actual remote branches. Retire completed task, review and transient
+   integration names locally and remotely under project authority. Handle
+   merges that complete after a session ends. Prove the intended merge
+   contains the work, including any required onward integration, and recheck
+   the tip and all dependent checkouts. Preserve post-review commits and
+   all unresolved work. Explain why a name remains.
+
+   Record the source name and purpose in the merge message. Demonstrate
+   recovery of the original tip through the second parent after the name
+   is gone. Text containing a SHA alone cannot retain an object. Document
+   the limit for other merge strategies. Avoid archive refs for finished
+   work. Existing clutter gets an inspectable proposal with reasons before
+   any cleanup. No silent stashes, resets, pruning or deletion of user work.
+
+6. **Make linked worktrees exceptional.** The creator explains the need,
+   sharing, lifetime and return path before making another checkout. Prefer
+   an existing suitable checkout or independent clone for a separate capsule.
+   Detect unsupported layouts before setup. A path missing inside a capsule
+   may still exist on the host. Check the entire affected subtree, active
+   use, locks, ignored and untracked data, nested repositories, staged work
+   and detached commits. Preserve anything uncertain. Verify removing a
+   checkout and retiring its branch separately. Coordinate with the
+   wrapped-projects migration proposal at e41df630. Supporting arbitrary
+   writable shared Git directories or automatic conversion is outside this order.
+
+## Evidence required before closure
+
+- Run two complete ordinary journeys from the same IDE checkout. Repeat
+  through ten changes. Compare actual local and remote refs and Git
+  worktree listings before and after. Recover an old merge by source name
+  and inspect a historical release from another machine.
+- Have a different developer or agent resume two branches from one workstream
+  without the original chat. Pause one deliberately, interrupt the other
+  without a graceful exit. Include a local-only edit and a moved remote tip.
+- Disconnect before reading status, publishing and exchanging mail. Restart
+  offline. Reconnect after two clones have independently changed the same
+  record. Exercise retry after an ambiguous acknowledgment. Show preserved
+  changes, deduplicated mail and an honest report of what remains unresolved.
+- Cover clean, busy, dirty, locked, stale, detached and unobservable checkouts,
+  unmerged review work, a live PR and a nested worktree that blocks Git
+  directory relocation. Prove preservation during refusal and interruption.
+- Run the project gates and relevant Git integration checks. Validate the
+  packaged CLI, rendered guides and workflow bootstrap with the actual
+  user journeys. Report tested revisions, results and remaining limits.
+
+## Decision rights and dependencies
+
+Project management assigns the work and reconciles prior intake. The assignee
+owns implementation detail, compatibility tests and evidence. Consult the
+owner before deciding whether a standing project rule can permit a linked
+worktree, defining destructive cleanup authority, settling competing offline
+ownership, changing public syntax incompatibly or widening host access.
+Submit any required decision records before changing accepted contracts.
+Do not install or refresh an adopter’s workflow without its owner’s instruction.
+
+Baseline reviewed at main `57b127ee` and release `4217a20b`. See R-PRODUCT-001
+through R-PRODUCT-006, R-COMPAT-001, R-WRAP-001, D-0010 and D-0018.
+Read WORKFLOW topics 5, 7 through 9, 10.4, 11.2, 12.4 and 12.11, the local
+Pair Review and Integration Method rules, and the development review guide.
+Compare `docs/sessions/several-projects.md` with the containment guide,
+`git_mounts.py` and `test_worktree_refusal`. Check the current synchronous
+fetch and push paths in `workflow_coordination.py` and the option grammar
+in `commands/workflow.py`. Merge 57b127ee retains PR 107’s source at
+a068a0c0 after branch deletion. The December 14 inventory found 48 local
+branches, 15 review names, eight linked directories and a missing scratch
+checkout. These observations motivate the work and confer no removal rights.
```
