# Why would I try DevCapsule?

December 26, 2026 · Planning for the 0.4.0 website

A visitor already uses a coding agent. They want to give it room to work
without handing it the rest of their laptop. Before asking them to install
anything, show them a result worth trying and what stays under their control.

The [first-visit review](2026-12-25-note-first-agent-session.md) records
the current path. The priorities below are for agreement with the owner.
Copy, visual design, scenario order and production work are still open.

## What the visitor should see first

1. **Why try this?** Lead with the benefit of running an agent locally
   alongside a real IDE. Show the agent making an edit, the test changing
   from failing to passing, and the developer inspecting the same file.
   Explain in one line that the project is writable and the rest of the
   host home stays outside by default.
2. **Will it work for me?** Make the launcher download, platform and
   prerequisites visible at the first invitation. Distinguish Linux
   x86-64, Windows via WSL2 and the experimental Apple Silicon route.
   Verify the proposed Mac build before offering it. Show visitors that
   they can use their own agent account and IDE.
3. **What can I do with it?** Give each scenario a visual preview and a
   direct route to try the same task. Keep the choices visible even if a
   visitor never advances the carousel. Preserve a no-account route.

## Candidate carousel

| Visitor goal | What the recording should prove |
| --- | --- |
| Give an agent a failing test | Watch it find and fix the bug. Rerun the test and inspect the edit in the IDE. |
| Build my first website with AI | Use `project init --profile static-web`. Ask for a change and see it in the browser. |
| Explore someone else's repository | Use `project wrap`. Show where the DevCapsule setup lives outside the upstream project. |
| Work on a full application | Reuse the [existing recording](https://devcapsule.mycodespace.ai/presentations/todo-fastapi-postgres-react/) to show React, FastAPI and PostgreSQL working together. |

Use recorded end-to-end scenarios for the demonstrations. Each card should
make the outcome clear before playback. Let visitors choose a scenario,
watch it with captions, open the matching guide or download the launcher.
Show other supported tools without making the visitor configure them first.

## What happens after the click

Carry one example through download, startup, agent sign-in, a useful result
and reopening the project. Label host and IDE commands. State account needs
before download. Explain permissions at the point of choice. Keep detailed
configuration guidance one link away. The static website profile already
enables host-browser access by default. Give provider-specific instructions
when a browser link or callback needs another step.

Ask a newcomer to start at the homepage. Can they explain why they would
try DevCapsule, find the right download, choose a task and predict which
files the agent can change? Then observe them completing it unaided.
Measure a cold first run separately from a restart before promising minutes.

## Saved for later — filming sign-in

Show the real terminal prompt and where to click. **Never record or publish
a live device authorization code.** If the prompt displays one immediately,
use an illustrative frame with a dummy code. Keep access tokens, session
credentials and personal data out of footage, screenshots, traces and logs.
Review the specific provider's URL before publishing. Retain harmless
details when the sign-in request has expired or been consumed.

Pause for a short slide, then resume with a separately authenticated
demonstration session. The slide could read as follows.

> Sign in with your own account using the link in your terminal.
> We've skipped the private sign-in steps. The next clip starts with
> the agent already signed in.

Verify the actual sign-in separately. The two recorded clips demonstrate
the prompt and the signed-in result. They do not establish that the
automated test completed sign-in.
