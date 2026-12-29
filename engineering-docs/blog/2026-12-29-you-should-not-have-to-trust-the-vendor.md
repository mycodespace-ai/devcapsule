---
description: "Anthropic apologized for a hidden device check in its Claude apps. What that says about least privilege for coding agents, and what a capsule does and does not contain."
---
# You should not have to trust the vendor

*December 29, 2026.*

Today Addy Osmani of Anthropic's Claude Code team apologized, for the team
and for the company, for a hidden device check in the Claude apps. I do not want to pile on; I want to say why I never had to
decide whether to believe him, and why you should not have to either.

**TL;DR**

- Anthropic ran an undisclosed, encrypted device-fingerprinting test in its
  Claude apps and has now withdrawn it and apologized.
- The model did not misbehave. Ordinary vendor code, shipped inside an app
  that runs with your full privileges, did. That is the wider lesson: the
  agent, the model and the vendor's own software all deserve the same
  answer, which is least privilege.
- Give a coding agent your project and what the task needs. Add the GPU,
  the Docker socket or the host network when you have a reason, and know
  what each one hands over.
- DevCapsule makes that the default in a few commands. It is a container,
  not a vault, and I say below what it does not stop.

## What happened

Addy Osmani posted an apology on X, in the first person plural: he spoke
for the Claude team at least, and for the company in general. I do not
know whether he is in charge of Claude. His profile
there reads "Claude Code @anthropicai". He spent
more than fourteen years at Google, where he led developer experience for
Chrome, with teams behind Lighthouse, Core Web Vitals and Chrome DevTools,
and was most recently a director in Google Cloud AI. He joined Anthropic in
September to work on Claude Code; his title there, by
[his own biography](https://addyosmani.com/bio/), is Member of Technical
Staff. According to
[CyberScoop](https://cyberscoop.com/anthropic-removes-system-fingerprinting-check-claude-apps-apology/)
and [Techzine](https://www.techzine.com/news/privacy-compliance/146850/anthropic-apologizes-for-claude-apps-spyware-antics/),
the Claude apps had been running an encrypted check that collected more
than 130 data points about the user's device: identifiers, hardware, the
operating system, the runtime environment. Anthropic says it was a
fraud-prevention test that reached fewer than 10% of accounts, that it has
ended the test for everyone, and that it is deleting what it collected.

Osmani wrote: "I want to say that we're sorry. This system fingerprinting
check in the Claude apps is something we should have been way more
transparent about and the code was broader than it needed to be. That
wasn't okay at all, whatever our reasons were." He also wrote "I know some
of you trust us less now" and "an apology won't fix that alone". He was three
months into the job when the test ran, so I doubt the decision was his, and
I take the apology as meant.

I have been a paying Anthropic customer for a long time, and I never had
to trust Anthropic. The apology does not change that, for the same reason
the test did not surprise me: I do not think trust is the right tool for
this job.

## It was not the model

It is tempting to file this under "AI agents misbehave". That is not what
the reports describe. No model went looking around a file system. People
wrote code, encrypted it, and shipped it in a desktop app, and the app did
what any app on your computer can do: read whatever your user account can
read.

That makes the case for containment broader, not narrower. There are three
things running when you start a coding agent on your host:

- a model that follows instructions imperfectly, and can be talked into
  following somebody else's;
- an agent program that turns the model's output into commands, with your
  shell, your SSH keys and your cloud credentials within reach;
- the vendor's own code around both, which updates itself and which you
  have not read.

You cannot audit any of the three. You can decide what all of them are
able to reach.

## Least privilege, again

The principle is fifty years old. A program gets the access its job needs
and no more. If the agent is to work on your code, it gets your code. If
it is to train a model, it also gets the GPU. It does not get your home
directory, your browser profile or your password store because nobody
bothered to say no.

For a long time there was a fair excuse for not doing this. Setting up a
container or a VM with a real editor, a debugger, the agent and its
sign-in was an afternoon for one project, and nobody does it for five.
So most of us ran the agent on the host and hoped.

That excuse is going away, and not only because of us. Agents ship their
own sandboxes, Docker has microVM sandboxes, and JetBrains has Air; I
[compared them in November](2026-11-18-comparing-agent-environments.md).
Pick one. In this day and age, if you run anyone's agent on top of your
operating system with your full privileges, you are, how should I put it
delicately, naive.

## What a capsule does

[DevCapsule](https://devcapsule.mycodespace.ai) is the one I build and the
one I use for every project. It is open source under the Apache 2.0
license, costs nothing, and asks for no account. If you already have
Docker, it is a few commands and a wait for the first image.

By default a capsule mounts your project directory and its own persistent
state, and has outbound network access. Your home directory, your SSH
keys, your cloud profiles, your browser, your clipboard, your display and
your Docker daemon stay outside, because they are not mounted. Anything
more is a named authorization that you grant, can inspect, and can
withdraw. The full list is in
[The boundary](../../docs/containment/the-boundary.md).

A device check running inside a capsule would have described the capsule.
It would still have seen the hardware and the network address, which no
container hides.

## What a capsule does not do

I would rather you hear this from me.

- **It is a container, not a virtual machine.** It shares the host kernel.
  It keeps an agent from wandering; it is not a boundary I would stake a
  secret on against a determined attacker.
- **What you hand over is handed over.** The capsule has outbound
  internet, because the agent has to reach its model. That is not access
  to anything of yours on the host. It does mean that what you put in the
  project directory, including a credential you left there, is in the
  agent's hands.
- **Grants are real grants.** DevCapsule's own development grants the
  agent the host Docker socket, because we build images and our tests
  start other capsules. I gave that willingly and I know what it opens.
  My daemon is rootless, so it is not root on my workstation; on a rootful
  daemon the same grant can be. Docker-in-Docker would have been the
  tighter choice.
- **It does not contain a chat app.** DevCapsule runs IDEs and coding
  agents. It would not have put the Claude desktop app in a box.

It also happens to be a more productive way to work, which is the reason I
would keep using it if every vendor were a saint: the IDE, the debugger,
the agent and their settings come back the way I left them, per project.

## About this entry

I drafted this as a LinkedIn post on 2026-12-29. Claude Fable 5.2,
Anthropic's own AI, collaborated on the final version and checked it for
accuracy and fairness, working as Claude Code inside a DevCapsule capsule
with access to this repository and the network. Yes, that is an Anthropic
model reviewing a post about not having to trust Anthropic. The opinions
are mine; where we disagreed on wording, I decided.

The review changed five things. Osmani spoke for Anthropic and
is a former Google director, but his published title is Member of
Technical Staff on Claude Code; no source puts him in charge of Claude,
so the entry does not say so. The incident was vendor
app code, not a model or agent abusing privileges, so the argument was
rebuilt around that. "Give it your code and nothing else" overstated what
a capsule does, and the limits section replaced it. "Extremely naive"
became "naive". A link to a `.io` address was corrected to
`devcapsule.mycodespace.ai`.

The first quotation is the opening of Osmani's post as I read it on X on
2026-12-29; the two shorter ones are as reported by CyberScoop and
Techzine. Together they are excerpts, not the full statement. The two
outlets differ on whether the mobile apps were included and on which
account types were in the test, so the entry says "the Claude apps" and
"fewer than 10% of accounts" and no more. Neither report says Claude Code
was involved. The claims about DevCapsule follow the containment page as
of mainline commit `30cfe31c`.
