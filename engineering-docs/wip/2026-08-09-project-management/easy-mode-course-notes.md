# DevCapsule Easy mode — ideas from the course

Adult learners are building websites with AI. What did the instructor have
to do for them that `devcapsule --easy` could handle next time?

These are classroom observations and proposed changes. Add each new
example below, starting with what the learner wanted to do.

## 1. Connect Antigravity to Gemini with the key already on the computer

**What happened in class** · December 23, 2026, reported by the instructor

The learner wanted to use Gemini. The instructor already had an API key
on the workstation, but still had to teach DevCapsule where to find it.

```sh
devcapsule project config env set GEMINI_API_KEY --from-host
```

Gemini still did not work. The instructor had to open
`~/.gemini/antigravity-cli/settings.json` in Vim and add the top-level
property `"modelProvider": "gemini"` to the existing settings object.

**Owner direction for both modes**

Before each launch, check the key Antigravity CLI will actually receive.
Apply the same rule to fresh and existing profiles, including keys
supplied through an agent binding or `env set`.

| `GEMINI_API_KEY` for this launch | What DevCapsule should do |
| --- | --- |
| Present and nonempty | Check that the top-level `modelProvider` is exactly `"gemini"`. |
| Missing or empty, with `"modelProvider": "gemini"` | Automatically remove that property so the CLI can return to single sign-on (SSO). |
| Missing or empty, with another provider or none | Leave the file alone. |

Remove the Gemini setting even if it was added manually during a previous
lesson. Preserve other settings and existing sign-in state. Seeing a key in
the host shell alone does not authorize advanced mode to share it.

**Proposed behavior**

- **Easy mode** picks up the exported key for a Gemini session and fills
  in a missing provider in DevCapsule-managed settings. Read the current
  key on each launch. Never write the key into the settings file.
- **Advanced mode** keeps explicit key sharing. If the provider is missing,
  report the file and offer to set `"modelProvider": "gemini"`.
- **Both modes** leave a correct file alone. If a key is supplied and
  another provider is selected, offer a switch. Preserve unrelated
  settings and explicit denials. Leave malformed, linked and externally
  managed files untouched and explain what needs attention without
  printing their contents.

**What the learner should see before sharing**

> Gemini can use the key on this computer. Other programs in this
> workspace can read it too. Using the key may incur charges on its
> owner's account.

**Try it in the next class**

- Start Easy mode with the host key and ask Gemini to change a heading.
  Verify the result in the preview without a configuration command or
  manual JSON edit. Repeat with an existing profile missing the property.
- In advanced mode, supply the key explicitly. Try a missing provider,
  a different provider and the correct provider. Check the guidance and
  verify that existing choices survive a restart.
- In each mode, reuse one profile across three launches. Start with a
  working key, remove it and relaunch, then restore it and relaunch again.
  On the middle launch verify that the Gemini property is gone and the CLI
  can use SSO or offer sign-in. On the last launch verify the provider
  check runs again. Keep the key out of the project, settings and logs.
- Repeat with a saved `GEMINI_API_KEY --from-host` binding. Today a
  [missing host variable](../../../docs/configuration/project-versus-personal.md)
  can block launch. The optional Gemini key should allow SSO in this case
  without relaxing checks on unrelated required variables.

**Why check both?** The [Antigravity component](../../../devcapsule-src/devcapsule/components/antigravity_cli.py)
declares the key and seeds tool permissions. Its defaults omit `modelProvider`.
The [launcher](../../../devcapsule-src/devcapsule/commands/project.py)
already fills missing JSON keys in managed settings.

**Design question.** The current [Gemini connection](../../../docs/working-with-ai/sign-in-and-defaults.md#binding-api-keys-explicitly)
is an optional input to Antigravity CLI. Environment delivery makes the
key visible to other capsule processes and through Docker inspection.
How can the learner see and decline that access before the first launch?
A tool being available in the website starter alone should not expose a key.

---

## 2. Make GitHub work when the learner opens a course repository

**Course idea** · Use the [GitHub SSH proxy](../../../docs/everyday-development/git.md)
by default in Easy mode when it fits the project. A learner who can
already use GitHub from the workstation should be able to pull the next
lesson inside the capsule without learning about SSH forwarding.

**Proposed trigger** · The project has a GitHub SSH remote, the host
supports the proxy and the launcher can identify the intended key.
Respect an explicit denial. If the identity is ambiguous, help the learner
choose an account or continue locally. A local site should open even if
GitHub is unavailable.

**What the learner should see before sharing**

> Programs in this workspace can use your GitHub key to download or push
> changes wherever that key has access. That can include other projects.
> Your private key stays on this computer.

**Try it in class** · Pull the lesson with a single working host identity.
Then open a local-only site, and a project where the learner denied
access. Neither should enable the proxy. The current proxy supports
Linux and WSL with native Docker. Decide whether the default should be
limited to the course repository before rollout.

## 3. Can the GitHub CLI reuse the workstation login?

**Experiment to consider** · A learner is signed in to GitHub CLI (`gh`)
on the workstation. Can they ask the AI to show the course repository's
open issues without signing in again inside the capsule?

The SSH proxy handles Git transfers. The [GitHub CLI](../../../docs/configuration/capabilities.md)
uses separate authentication. Today a learner can sign in inside the
capsule or explicitly supply `GH_TOKEN`.

**First experiment** · Try a read-only issue listing against a designated
course repository using the host login. Keep the token and host credential
files outside the capsule. Check what happens when the host is signed out,
several accounts exist, or the request targets a different repository.
A successful read would leave write access and wider permissions undecided.

---

## 4. Show me what I can do in this capsule

**Course idea** · Give `devcapsule --easy` a home page in the
[web console](../../../docs/sessions/web-console.md). Remind learners what
they can do next and let them talk to the CLI about their own project
without knowing a command name.

**Proposed first screen** · A learner returns to a website project.

> **My bakery website** · Running
>
> **Continue working on your contact page**
>
> [Preview my site]  [Open the editor]
>
> **Something else to try** · Check how the page looks on a phone.
> [Show me how]  [Dismiss]
>
> **Ask DevCapsule** · What would you like to do?

Use the current project, running tools and pending changes to choose useful
suggestions. Show a task only when there is a real one to resume. On a
first visit, offer a first edit. Retire completed reminders and remember
dismissals. Keep the existing console pages available for details.

**A conversation with the CLI** · Suppose the launcher has recorded a
Gemini connection for the next launch.

> **Learner** · Why can't I use Gemini yet?
>
> **DevCapsule** · You connected Gemini after this workspace started.
> The change takes effect when you restart. Save your work first.
>
> [Review the change]  [Show me how to restart]

A follow-up like “Will I lose my page?” should refer to that restart.
Use the CLI to check this checkout's actual state. Show the proposed
action, its effect and when it takes effect. Report the result after the
learner acts. Keep host confirmation for wider access. Never put key
values into the conversation.

**Try it in class** · Ask the learner to find the preview and diagnose a
pending change without opening a terminal. Repeat in a second project
without that change. The answer should change with the evidence.

## 5. Could the same screen help me plan my project?

**Idea to explore** · Let the learner describe a goal in their own words.
Show a small, editable plan alongside the conversation. For example, a
learner says “I want customers to find my bakery and contact me.”

| Done | Working on now | Next |
| --- | --- | --- |
| Add opening hours | Add a contact page | Check the page on a phone |

Select **Add a contact page** and ask “What do I need for this?” The
conversation should know which task and project the learner means.
After a preview, the learner can mark the task done or add a follow-up.
On the next visit, offer to continue where they left off.

**Open question** · How should the view read and update the project's
existing planning records so the learner and their AI share one plan?

---

## 6. Help me fix a blocked launch

**Course idea** · When a configuration problem prevents startup, explain
what went wrong and give the learner a way to fix it from the web console.
Keep the launcher alive while the learner uses the editor.

**Proposed terminal message** · Example for a missing GitHub SSH key

```text
Your workspace couldn't start. The GitHub key you chose is missing.

Open <configuration editor URL> to fix this and try again.
Press Ctrl+C to quit.
```

Open the editor at the setting that failed. In this example, offer
**Continue without GitHub** and explain that local work can continue.
Keep host confirmation for a new grant. **Save and retry** should
recheck the configuration and start the original project if it passes.
If another setting blocks launch, keep the page open and show that issue.
Ctrl+C should stop the repair session and invalidate its link.

**When can we offer the link?** The [launcher](../../../devcapsule-src/devcapsule/commands/project.py)
can reject settings before Docker starts. The [web console](../../../docs/sessions/web-console.md#changing-configuration-for-the-next-launch)
normally runs inside the capsule. Its editor sends requests to the launcher
for the next launch. A printed URL alone does not mean the editor is ready.

- Offer the prompt only when a working editor can address the failure.
  Verify the page and its connection to the launcher before showing the link.
- Explore starting just the console in a temporary container when Docker
  works but the project cannot start. Leave the project, IDE and agents
  stopped until the original checks pass.
- If Docker is down, the editor cannot start or the setting cannot be
  changed there, give a concrete next step in the terminal and exit with
  the failure. For example, “Start Docker, then run `devcapsule --easy` again.”
- Keep unattended launches noninteractive. Preserve their failure status.

**Try it in class** · Remove a configured GitHub key from a test setup.
Check that a learner can reach the project through **Save and retry**.
Repeat with Ctrl+C, then with Docker unavailable. Check that no dead link
is offered and no repair container is left running.

---

## Next classroom example

- What was the learner trying to do?
- Where did they get stuck, and what did the instructor have to do?
- What should `devcapsule --easy` do instead?
