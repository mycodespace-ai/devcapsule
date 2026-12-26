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
The phases and central promise are agreed. The specific examples, visual
design and presentation order remain open.

| Phase | Lead and partners | Completion check |
| --- | --- | --- |
| 1. Positioning | Project-management | Agree the audience, promise and first visible result. Check the wording against the released product. |
| 2. Scenarios | Project-management with user-docs and presentations | Choose the lead scenario, IDE and agent. For every selected scenario identify prerequisites, a first task, an observable result and how to repeat it. |
| 3. Homepage | Website with project-management | Review the desktop and mobile layouts. Visitors can see the benefit, choose a task, watch it or find the right download before reading configuration details. |
| 4. Content contract | Project-management with website and user-docs | Prove the existing contract works or agree the smallest compatible change. Check scenario links, release selection and older content together. |
| 5. Guides and recordings | User-docs with presentations | Run the released commands in a fresh checkout. Pair each guide with a captioned demonstration of the same outcome. Verify sign-in separately. |
| 6. Website implementation | Website with user-docs | On the test site, verify downloads, guide links, recordings and fallbacks with a keyboard and on mobile. Check the current release and the no-account route. |
| 7. Newcomer trials | Project-management with website and user-docs | Observe independent attempts, fix the points of confusion and repeat the failed steps. Record actual times and remaining limits for owner review. |

The December 25 handoff to user-docs and website (`b761a81a36bb`) connects
this plan to UD-001. A new launcher, Easy mode and public recruitment are
separate efforts. The owner retains publication decisions.

## Phase 1 — agreed promise, proposed first result

On December 26 the owner chose a shared promise for people building
software with AI. It comes first, above the rotating examples. The
audience includes people who want to start quickly and experienced
developers who want control over their environment and choice of agent.

### Proposed opening

> **Portable, safe engineering excellence for the AI era.**
>
> **Available in minutes. Batteries included.**
>
> Bring your project and your AI account. DevCapsule brings your IDE,
> coding agent and tools together in one local workspace. Switch agents,
> pick up where you left off and turn a test run into a video walkthrough.
>
> **Download DevCapsule** · **Take the tour**
>
> Free and open source. Already have Docker? Start with a sample project.

The two headline lines reflect the owner's positioning. Supporting copy
and the first result remain drafts. The owner reports that Docker builds
typically take minutes. Verify the claim separately for a first visit.
Show prerequisites and distinguish build time, downloads, sign-in and
time to the first result. Report uncached and repeat timings separately.

### Show what each promise means

| What we say | What the visitor should see |
| --- | --- |
| Portable | Open the same project with its pinned tools on another supported machine. Change the agent without rebuilding the project's instructions from memory. |
| Safe | Show a test editing the sample project. Explain that the project is writable, the rest of the host home stays outside by default and extra permissions change the boundary. |
| Engineering excellence | Show a failing test, an inspectable change, a passing rerun and a handoff another person or agent can follow. |
| Batteries included | Show the IDE, runtime, browser checks and agent tools available from a project profile. Explain downloads, required accounts and the no-account path. |

### Three reasons to explore further

- **Pick up where you left off.** Use the [project workflow](../../../docs/collaboration/working-in-workstreams.md)
  to hand a task to a teammate with its current state, decisions and
  next step. Show the next session finding that step.
- **Turn a test into a demo.** Use the [recording kit](../../../docs/working-with-ai/instructions-for-agents.md#record-a-scenario)
  to run a browser scenario and open its captioned presentation. Show the
  test result alongside the video. The kit needs a test driver and browser.
- **Switch AI providers. Keep your project.** Show Codex recording the
  next step and Claude Code taking it up using the same checkout and
  shared instructions. Antigravity is another [supported agent](../../../docs/working-with-ai/choose-an-agent.md).
  Each provider has its own sign-in. Continuity comes from project files
  and records. Private conversations stay with the original provider.

**Proposed first result.** A visitor sees a starter website change and a
browser check pass, then opens the recording of that check. The same
example can support a deeper chapter about switching agents. Keep the
first exercise possible with one account.

### A rolling carousel with a way to go deeper

The owner suggested rotating the advantages on the homepage. Keep the
product promise and download action still. Rotate one benefit, a visual
from a real scenario and a link to the corresponding chapter. For example:

> **The agent says the test passes. See for yourself.**
>
> Open the changed function in your IDE. Stop at a breakpoint and
> inspect the value that used to break the test.
>
> **Watch the fix in the debugger →**

Keep the scenario names visible so visitors can jump straight to one.
Provide pause, previous and next controls. Stop rotation on focus, hover
or interaction and let the visitor restart it. Respect reduced motion.
Keep video playback user-initiated. Without JavaScript, expose the same
chapter links as a list.

### One presentation with several starting points

A click opens the relevant chapter of a shareable product tour. Someone
following a link about a cleanup script can land on the boundary example.
A teacher can send the class straight to the website starter. Both see
the chapter list and can explore the full presentation in any order.

For example, the debugger chapter could open on the breakpoint itself.

1. **See the result.** Show the variable in the IDE and explain why it
   matters. Let the visitor play the recorded sequence from test failure
   to fix, inspection and successful rerun.
2. **Understand the benefit.** Explain that the IDE and agent use the
   same files, tools and runtime. Show the difference this made here.
3. **Try this example.** Link the matching short guide and download.
   State account requirements, platform limits and what the project shares.
4. **Discover more.** Offer the next related chapter, such as what happens
   when the workspace closes. Keep the full contents accessible.

The longer tour can also cover returning to work, changing a tool and
rolling back, collaborating on a shared setup and recording a test.
Each chapter needs a concrete example. Keep the most compelling few in
the rotation and make the rest available through the contents.

The containment and debugging journeys could share a sample project.
A visitor concerned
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

1. **Why try this?** Lead with the shared promise. Show a useful result
   a visitor can reproduce and inspect in the IDE.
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
| Continue work across sessions | Open the workflow record and have a teammate find and complete the next step. |
| Turn an end-to-end test into a demo | Run the browser check, show its result and play the recorded presentation. |
| Switch AI providers | Hand a task from one agent to another and rerun the same check in the same project. |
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

## When a visitor chooses to try the example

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
Check that a visitor can reach the same chapter from a direct link and
from the carousel, pause the rotation, find a second benefit and start
the matching guide without watching the entire presentation.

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

The [player](../../../website/src/assets/presentation.js) can open a numbered
slide within a recording. The [walkthrough page](../../../website/src/_includes/presentation.njk)
presents one recording. The proposed tour needs a way to bring several
recordings together and give each benefit a stable address. Keep the
visitor-facing link valid when slides are reordered. Check whether each
chapter can point to an existing recording and guide while leaving
`presentation.json` unchanged. Keep existing walkthrough URLs working.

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
