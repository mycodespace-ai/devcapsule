# DevCapsule — The First Fifteen Minutes

**Adoption plan for 0.4.0 · Agreed December 26, 2026 · Phase 1 in progress**

Help a curious visitor decide whether DevCapsule is worth trying, get a
useful result with a coding agent, and know how to come back. Prioritize
the released product before additional features. “Fifteen minutes” is a
working title. Measure a first visit before promising a time.

The [first-visit review](2026-12-25-note-first-agent-session.md) found
that the current walkthrough teaches an IDE exercise and asks the visitor
to decline the agent. It also reproduces a command lookup failure between
guides. Keep the exercise available to people without an AI account.

## Delivery plan

Project-management tracks progress here. Mark a phase complete with a link
to its evidence and name the next decision in the [workstream status](CURRENT-STATUS.md).
The phases are agreed. The pitch, examples and presentation order below
are proposals until reviewed.

| Phase | Lead and partners | Completion check |
| --- | --- | --- |
| 1. Positioning | Project-management | Agree the primary visitor, the promise and the first visible result. Check the wording against the released product. |
| 2. Scenarios | Project-management with user-docs and presentations | Choose the lead scenario, IDE and agent. For every selected scenario identify prerequisites, a first task, an observable result and how to repeat it. |
| 3. Homepage | Website with project-management | Review the desktop and mobile layouts. Visitors can see the benefit, choose a task, watch it or find the right download before reading configuration details. |
| 4. Content contract | Project-management with website and user-docs | Prove the existing contract works or agree the smallest compatible change. Check scenario links, release selection and older content together. |
| 5. Guides and recordings | User-docs with presentations | Run the released commands in a fresh checkout. Pair each guide with a captioned demonstration of the same outcome. Verify sign-in separately. |
| 6. Website implementation | Website with user-docs | On the test site, verify downloads, guide links, recordings and fallbacks with a keyboard and on mobile. Check the current release and the no-account route. |
| 7. Newcomer trials | Project-management with website and user-docs | Observe independent attempts, fix the points of confusion and repeat the failed steps. Record actual times and remaining limits for owner review. |

The December 25 handoff to user-docs and website (`b761a81a36bb`) connects
this plan to UD-001. A new launcher, Easy mode and public recruitment are
separate efforts. The owner retains publication decisions.

## Phase 1 — proposed positioning

The owner pointed out that different visitors value different things.
The initial pitch gave priority to a developer worried about what an
agent might touch. Test a shared opening with visible paths for different
goals. The wording and layout remain proposals.

### Example first screen

> **Give your coding agent a workspace you can step into.**
>
> DevCapsule runs your agent and IDE together on your computer. Inspect a
> change, rerun a test or set a breakpoint with the same tools the agent used.
> The agent can edit your project. The rest of your home directory stays
> outside by default.
>
> **Download DevCapsule** · **Watch a session**
>
> Free and open source. Bring your own AI account or try the IDE without one.

**What would you like to try?**

| Let an agent run tests | Debug an AI fix | Build a website with AI |
| --- | --- | --- |
| Give the agent a disposable project. See which files it can change. | Pause at a breakpoint in the code your agent just tested. | Ask for a change to the starter site and see it in your browser. |
| **Explore the boundary** | **Step through the fix** | **Create a site** |

Keep those choices visible. Selecting one should update the featured
recording, the expected result and the link to the matching tutorial.
Give each scenario its own URL so a visitor arriving from an article about
lost files can start with the boundary example, while a teacher can link
straight to the website starter. Keep a direct route to the other examples.

The first two journeys could share a sample project. A visitor concerned
about file access needs to see the boundary. A debugger user needs to see
a breakpoint hit. Test whether visitors can find their own goal before
asking which headline they like.

**What earns the claim.** Show the same failing test before the edit and
passing afterward. Let the visitor inspect the change and rerun it in the
IDE. Use a harmless file beside the sample project to illustrate the
default mount boundary. State that the project and its Git history are
writable. A single file check cannot establish complete isolation.

**Claims to keep precise.** The [default boundary](../../../docs/containment/the-boundary.md)
allows outbound connections. Hosted agents may send data to their provider.
DevCapsule is [open source](../../../LICENSE). Visitors use their own
provider access, and running the workspace locally does not remove provider
charges. Distinguish the free download from agent account requirements.

## What the visitor should see first

1. **Why try this?** Lead with the benefit of running an agent locally
   alongside a real IDE. Use the selected example to make that benefit visible.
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
| Debug the change | Stop inside the changed function in the IDE and inspect the failing input. |
| Build my first website with AI | Use `project init --profile static-web`. Ask for a change and see it in the browser. |
| Explore someone else's repository | Use `project wrap`. Show where the DevCapsule setup lives outside the upstream project. |
| Bring my own project | Show an existing checkout opening in a familiar IDE. Explain which changes affect the team and which stay local. |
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

After the first result, let visitors explore other agents and IDEs,
component trials and rollback, project wrapping, persistent workspaces,
team workflows and recorded tests. Keep advanced configuration one
click away. Explain what to do when launch fails and how to clean up
only the example they created.

## How to evaluate the first visit

Ask a newcomer to start at the homepage. Can they explain why they would
try DevCapsule, find the right download, choose a task and predict which
files the agent can change? Then observe them completing it unaided.
Count time from landing on the homepage to a result the visitor can
verify. Record their platform, starting prerequisites, download and
sign-in time, points of confusion, assistance and success or failure.
Measure a cold first run separately from a restart. Ask what they would
try next and whether they would use DevCapsule on their own work.

## Check the website contract before design sign-off

The [producer record](../../specifications/product/content-website-contract.md)
names the website's [contract](../../../website/CONTRACT.md) as authoritative.
Reviewed the pinned website revision `eb253238`, also website main on
December 26. The planning questions span three kinds of change.

| Need | What version 1 provides | Work to plan |
| --- | --- | --- |
| A stronger promise | README hero text, benefit cards, social copy and links into documentation | Rewrite the message and review it against the default access boundary. |
| A visible download | Current release metadata, download URL tokens in versioned guides and README links to current docs | Make verified installation obvious. Prefer a prominent link to the current install guide. Decide whether a direct binary action also needs platform, support status and checksum data. |
| A scenario carousel | A list of selected presentations, each with a poster, video, captions and steps | Reuse the player and recordings. Keep the scenarios discoverable without waiting for rotation. |
| A matching “Try it” guide for each recording | The homepage links the three fixed guide roles to the current docs. There is no per-recording guide mapping. | Agree who owns the order, visitor outcome, prerequisites and guide link. Check that the selected guide works for the advertised release. |

The [website list](../../../website/scripts/presentations.mjs) currently
selects one folder. The [builder](../../../website/scripts/content.mjs)
features the first available presentation, overriding the README demo.
The [homepage](../../../website/src/_includes/home.njk) links the rest.
Changing the README poster alone will not change the featured recording.

**Proposed compatibility check** · First try the existing contract with
one and several recordings. The carousel layout belongs to website.
If DevCapsule should curate the scenarios without a website code change,
consider an optional ordered list pairing presentation folders with
current guides, reusing titles and media from the recordings. Keep the
fallback for older content with no list. Avoid silently linking a stable
visitor to a development-only guide.

Before adopting an extension, test older content, a single recording,
multiple recordings, missing media, broken guide links and switching the
current release. Check the no-JavaScript and keyboard paths on desktop
and mobile. Update both contract records and the shared build checks
together if the data agreement changes. Decide compatibility before
choosing a new contract version. No change to either repository's
contract has been approved.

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
