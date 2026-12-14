# Amendment to the branch and checkout proposal

This replaces the design text in `2026-12-14-maintenance-branches-and-checkouts.md`
at `540bdb41`. Treat both items as one request for workflow-improvements.
The owner clarified that a finished effort should give up its branch name.
Make the usual branch listing simple. Let the rare historical investigation
use the merge message and its parents. The draft below includes a verified
example from PR #107. Accepting this means designing the completion rule
and its exceptions alongside branch creation and Pair Review. No existing
checkout or branch is authorized for removal by this note.

---

# When I type `git branch`

**DevCapsule design note · 14 December 2026 · Proposal for discussion**

## The promise

When I type `git branch`, I want to recognize the work I have in progress. I should be able to tell where I am and what I might pick up next. I should never have to reconstruct what a succession of agents did just to find my own branch.

**Branch names are for work I still need. Merge commits are for work I may want to look up someday.**

I open my project once. We work in that checkout, in the IDE and terminal I already have open. A feature or a fix normally needs one branch. When the work is finished, I want my project back as tidy as I found it.

## What success looks like

Here is a project where I maintain one release and have no other work underway. These are ordinary Git listings.

**Monday.** I ask for CSV export. The agent starts one branch here from `main`.

```text
* feature/csv-export
  main
  release-1.4
```

I watch edits arrive in the IDE, change a line and set a breakpoint. I ask a second agent to look over the diff. It gives me an opinion. We revise the same change on the same branch. The branch list still looks like Monday morning.

**Tuesday.** The feature is reviewed, merged and verified on the remote. We finish up. I ask for a crash fix for 1.4. The agent starts from `release-1.4`, and the pull request targets that release.

```text
* fix/export-crash
  main
  release-1.4
```

**Friday.** The fix has landed and the required integration back to main is complete. I return to my starting point.

```text
* main
  release-1.4
```

I can still find the changes, the review and the reason for them in history. I have no review branch, throwaway checkout or cleanup task left over from the week.

The names illustrate an ordinary project. Each project keeps its own branch conventions. A long list makes sense when I really have a lot going on. The test is whether each extra name still serves a purpose I understand.

## Where the simplicity comes from

A **branch** gives a line of work a name. We agree where it should land. A **checkout** is the place where I edit and run it. A **workstream**, if my team uses one, tells us why we are doing it and where to resume. I can work on several branches in succession in the same checkout. A workstream can outlive any one of them.

An agent taking over should resume the existing branch. Looking up an old revision usually needs only a history or diff command. Ask when the answer changes the work. If two releases are open and I say “fix the release”, ask which one. If I named it, get to work.

## Finishing the work includes retiring its name

I look at my branch list every day. I go back through an old effort’s history only occasionally. Make the everyday operation simple, even if the occasional investigation takes an extra step.

Keep the integration branch, retained release lines, work in progress, work deliberately parked and anything still needed for delivery or recovery. A merged task branch has served its purpose. **Delete its name as part of finishing the job.** Do the same for temporary review and integration branches when their job is over. Deleting a remote branch leaves any local branch in place, so account for both.

For a normal two-parent merge, the message records the source branch name and the purpose of the change. The first parent is the previous destination tip. The second parent is the exact source tip. The parent link keeps the history reachable. A SHA written only in prose would let me search for an object but would not keep it alive.

**A real example.** The branch `4PR-12-release-0.3.1` is absent locally and on the remote. I can still find it by name.

```sh
git log origin/main --first-parent --merges --oneline --fixed-strings --grep=4PR-12-release-0.3.1
```

This finds merge `57b127ee` for PR #107. Its second parent is `a068a0c0`. These commands recover the old tip and show the commits the effort brought to the destination.

```sh
git rev-parse 57b127ee^2
git log --oneline 57b127ee^1..57b127ee^2
```

Start on the branch that received the merge. For a review merged into a feature, follow that feature’s history. The integration branch’s first-parent log shows the outer merge. No permanent tag, archive branch or separate history index is needed for each completed effort.

### When the agent can finish

Check the actual merge on the intended remote destination, the required onward integration and the current branch tip. A human may merge after the agent has gone home. In that case the next session should finish the authorized cleanup. A reviewer’s checkout may still need closing first.

If the branch gained a commit after review, work is still in use, or ownership or delivery is unclear, keep it and explain why. Never erase changes to make deletion succeed. Squash and rebase workflows need their own history policy because they can omit the original tip. For an existing backlog, offer one inventory grouped by reason before removing anything outside the agent’s task.

## The interruption that tests the design

I am halfway through the export. Some edits are staged. I have a local sample file and the debugger is stopped at the failing line. Now I need that release fix.

An agent can make its own task easy by starting in a second directory. I am still looking at the export in my IDE. When the agent says “fixed, try it”, I run the wrong program.

A better first response is short.

> Your export has unfinished edits and a live debugging session. Do you want to pause the export and work here, or keep it running while we fix the release separately?

If I pause, agree how to preserve my work first. Respect the project’s rules for saving it and changing workstreams. Tell me what will happen to the running program. Keep the route back to the export clear. Never silently stash, commit, reset, change workstreams or move the work elsewhere to get a clean tree.

If I need both versions live, **now** there is a reason for a second checkout. Use a suitable one I already have when possible. Tell me how to open the second version, which changes it includes and where the result will go. Leave my first session usable.

## The exception has an owner

A simultaneous fix, an independent review that produces commits or a reproducible clean build can justify another checkout. Prefer a suitable existing checkout or independent clone when a separate capsule is needed. A linked Git worktree shares repository state. Treat creating one as an exception.

The creator explains what will be shared, leaves a way back after interruption and accounts for the checkout at the end. Check for local work, including untracked files, nested repositories and unpublished commits. A missing path inside the capsule may exist on the host. Retire a disposable checkout only within the agreed scope. Removing the directory and retiring the branch are separate operations.

## Why this matters here

On 14 December this checkout listed **48 local branches**, including **15 ending in `-review`**. At `origin/main` revision `57b127ee`, 38 tips including local `main` were already reachable from it. Five of those 38 still had linked checkout registrations. Of the other ten, `git cherry` showed only equivalent patches for one and at least one unmatched patch for nine. Those counts describe what to inspect. They cannot establish which branches the owner still needs.

We found eight linked directories and a ninth registration for a missing temporary path. A review checkout contained two untracked documents. One duplicated the release copy. The other differed and needed the owner’s judgment. The cost of the agent’s convenience showed up weeks later, during unrelated maintenance.

In disposable nested repositories with Git 2.43, a linked worktree blocked moving a submodule’s Git directory. When only the grandchild had a linked worktree, Git moved the parent before failing. The copies without linked worktrees converted and reopened successfully under RC8.

Three things in DevCapsule itself need reconciling.

- **Branch origins.** Workflow topic 7.1 rule 6 says every workstream branch starts from and returns to `main`. Maintenance already records release-targeted fixes. Specify the release case explicitly, preserving the one-way release integration rule in topic 11. A task branch from a release need not change how a workstream is first registered.
- **Review.** Topic 9.11 requires a separate checkout for formal Pair Review. Our local rule 3 specifically prescribes a linked worktree. Keep independent review where requested. Make the exception and its end explicit in the review instructions. A plain request to read a diff is much simpler.
- **Launch.** The “Several projects” guide shows registering and launching a linked worktree. The containment guide and the launcher’s refusal test say otherwise. In a read-only check at `4217a20b`, the Git inspector accepted the ordinary checkout and refused an existing linked checkout. Recommend independently launchable clones today. Respect users’ existing Git layouts and explain limitations before setup. Never widen a mount to make an example work.

## How to tell whether we kept the promise

Give a developer an IDE open on a familiar project. Have them build a feature, pause, resume with a different agent, then deliver a release fix. They should be able to point at the code under test and the intended merge destination at every step. Compare the checkout list, Git registrations and working state before and after. After ten completed changes, plain `git branch` should look as it did before the first, plus only work deliberately retained. The ordinary journey adds no directory, checkout registration or cleanup task. Existing personal work survives.

Repeat with a dirty checkout and a live debugger. Then request a genuinely simultaneous fix. Interrupt the second agent before it reports. Can the developer find both versions, keep the wanted work, discard the experiment deliberately and get back to the original session? Run the ordinary journey once without the optional workflow installed.

## Proposed first step

Align the agent instructions, review procedure and user guides around the ordinary branch journey. Test it with people before adding another command or registry. Treat launching arbitrary linked worktrees and migrating existing repositories as separate product decisions. Neither should be a prerequisite for making the common case simple.

As in the upgrade design, the test of recovery is whether I can actually continue. Test both directions. Reopen unfinished work in my IDE. Locate a finished effort from its merge after its branch name is gone.

### References

- `engineering-docs/design-notes/devcapsule/v1-user-experience.md`, D-0010 on developer-owned version sets, D-0018 on native submodule layouts and R-PRODUCT-001 through R-PRODUCT-006.
- `WORKFLOW.md` topics 5, 7, 9 and 11, `WORKFLOW-LOCAL.md` under Pair Review Loop, and `engineering-docs/development/review-partner-loop.md`.
- `docs/sessions/several-projects.md`, `docs/sessions/what-persists.md`, `docs/containment/the-boundary.md`, `devcapsule-src/devcapsule/git_mounts.py` and `test_worktree_refusal` in `devcapsule-src/tests/integration/test_nested_git.py`.
- Git’s [worktree documentation](https://git-scm.com/docs/git-worktree) explains which repository state is shared.
