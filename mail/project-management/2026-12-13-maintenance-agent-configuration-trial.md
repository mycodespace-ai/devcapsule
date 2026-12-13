# Let a developer ask an in-capsule agent to change the environment and restart into a trial

Requested by the product owner on 2026-12-13. Please route and sequence implementation across launcher configuration, the capsule supervisor and environment recovery. The starting contract is that in-capsule tooling sees read-only configuration. There is no agent-to-launcher configuration trial or restart protocol today.

## User journey

In a running capsule the developer asks, “Update Codex to 0.177.4 and restart this capsule.” The agent should be able to stage the proposed configuration in the shared Git filesystem, explain the effective change, request a clean session end and let the launcher try it. The developer can tell what actually started and can return to the environment that worked. The same mechanism should carry a supported configuration change involving more than one component or dependency.

## Proposed handoff

The owner's proposed mechanism uses a dedicated local Git branch or worktree holding the candidate configuration and a distinct capsule exit status recognized by the launcher. Bind the request to the originating checkout and running session, the current configuration it was based on, and an immutable candidate revision. Review the existing console request validation, session-end handling, and version-set recovery for reuse. Keep effective configuration read-only inside the capsule. The launcher owns validation, preparation, activation and any existing host-side permission decisions. Only declarative, supported configuration inputs are part of the proposal. Keep secrets and personal host settings outside Git.

## Done when

- From an ordinary running capsule, the developer can ask an agent to make the change and restart, see what will change, and get the trial result without copying commands into a host terminal for an already-authorized configuration. Return the effective result to the next session so the agent can verify it. Make any additional host grant explicit through the existing host decision path.
- Verify the handoff end to end using an isolated candidate based on a checkout containing uncommitted work. Preserve the user's active branch, staged and unstaged changes, and checkout identity. Trying the environment locally does not promote it to the team's lock.
- A normal exit remains normal. The reserved status alone cannot activate anything. Missing, stale, duplicate or interrupted requests cannot activate the wrong revision or loop at restart. A failed preparation or trial startup leaves the previous working environment available, explains what failed and offers a clear recovery action.
- Demonstrate a successful relaunch and a deliberately failed one, including what the developer and the returning agent see. Establish how the supervisor delivers the signal and how the launcher identifies a healthy trial before treating it as successful.

References within the repository: docs/configuration/project-versus-personal.md (console-only precedent), engineering-docs/decisions/product/d-0010-developer-owned-version-sets.md (checkout scope and recovery), and engineering-docs/wip/2026-09-18-maintenance/2026-12-09-decision-components-promise-and-published-information.md (sections 1 and 9).
