# How much work would I lose if this machine failed now?

Owner clarification for project management, 14 December 2026. Incorporate
this into the [existing successor work order](https://github.com/mycodespace-ai/devcapsule/blob/dcf48f853918429e2f469ede0f4b7de30707d957/mail/project-management/2026-12-14-maintenance-branches-checkouts-and-local-coordination.md)
when filing and assigning it. This extends deliverables 2 through 4 and
their acceptance evidence. It supersedes no other scope or timing decision.

## Promise

I can work at local speed. If I lose this machine, I should normally lose
at most a few minutes of work and understanding when the remote is available
and publication is authorized. DevCapsule should never let that stretch to
hours simply because I kept working or left a session open.

- Capture recoverable changes and the knowledge needed to use them as work
  progresses. Include decisions and reasons, important findings, verification
  and what to do next, even when no source file changed. Keep the records
  tied to the revision they describe.
- Synchronize in the background. Track the oldest change still exposed to
  local loss. New edits must not keep restarting the wait. Take sensible
  opportunities to sync, especially before long runs, pauses and handoffs.
  Keep unfinished work separate from integration. Respect publication
  permissions and exclude secrets and unrelated local material.
- Show what can be recovered from the authoritative remote, what is still
  local, for how long and why. Distinguish source and knowledge when one
  arrived first. A local save or successful contact alone proves neither.
  Preserve pending work across restarts, surface delays while action helps
  and catch up promptly when connectivity or authorization returns.

## Show that it works

Agree and document a measurable normal target in minutes. Under continuous
editing, a decision-only interval and a long validation run, measure the
largest exposure for both work and knowledge. Simulate losing the original
machine without shutdown. Have a different developer resume from the remote
alone, including nested repositories, explain the last decision and identify
the next action. Compare actual losses with what status reported. Repeat
with a network outage and a partial publication, then demonstrate recovery.

The December 14 inventory found both remaining linked branch tips and their
records on GitHub. Yet the host IDE branch at c8f7f2f2 lacked the website
mapping for its available pin, and its status predated the current conflicts.
Matching tips alone would have overstated the ease of resumption.
