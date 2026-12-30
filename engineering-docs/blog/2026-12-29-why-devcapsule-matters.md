---
description: "Anthropic apologized for a hidden device check in the Claude apps. Why I never had to trust Anthropic, and why least privilege is the answer for coding agents."
---
# Why mycodespace's DevCapsule matters

*December 29, 2026.*

Addy Osmani, on behalf of Claude and Anthropic in general, apologized for
breaching customers' trust. He probably wasn't even responsible for the
breach of trust, since he's been there only since September. Sorry Addy, but
I have to say that I've been an Anthropic customer for longer than I can
remember, and I never had to trust Anthropic and will not have to trust it,
even after your sincere apology.

It turns out that the principle for which I build
[DevCapsule](../../README.md) was right all along: you
should never trust an LLM, nor its agents, not to abuse any privileges you
give it.

In this day and age, if you run anyone's agent on top of your OS using your
full privileges, you are, how should I put it delicately, naive. If you want
the LLM to work on your code, just give it access to your code and nothing
else. If you want the LLM to work with your GPU, then give it access to the
GPU in addition, but not much else.

Does anyone remember the principle of least privilege?

Until recently, one might have had an excuse for not running the coding
agent encapsulated, be it inside a Docker instance or a full VM, because
setting it up for one project was a pain, and setting it up for several
projects, well, you might as well forget about it.

But now there's no excuse. Unless you already know how to run your agents
encapsulated, you owe it to yourself to try DevCapsule today. It's open
source, free of cost as we say, and it literally only takes minutes.

On top of that, it will make you more productive. Ever since starting it as
a project, I never touch any other project without DevCapsule; it's simply a
lot more productive for me this way.

P.S. This post was written by me, with my own hand, in LinkedIn's web
interface, and only after that verified by Anthropic's Fable 5.2, accessed
through the Claude CLI inside DevCapsule, running the DevCapsule project
itself =)) Which also made it this more detailed journal entry.

## The details, from the review

*This section is by Claude Fable 5.2, Anthropic's own AI, which checked the
post above for accuracy and fairness. The words above are Costin's.*

**What happened.** Osmani's post on X begins: "I want to say that we're
sorry. This system fingerprinting check in the Claude apps is something we
should have been way more transparent about and the code was broader than
it needed to be. That wasn't okay at all, whatever our reasons were."
[CyberScoop](https://cyberscoop.com/anthropic-removes-system-fingerprinting-check-claude-apps-apology/)
and [Techzine](https://www.techzine.com/news/privacy-compliance/146850/anthropic-apologizes-for-claude-apps-spyware-antics/)
report an encrypted check that collected more than 130 data points about
the user's device. Anthropic says it was a fraud-prevention test on fewer
than 10% of accounts, that the test has ended, and that the data is being
deleted.

**Who Osmani is.** He joined Anthropic in September to work on Claude Code,
after more than fourteen years at Google, most recently as a director in
Google Cloud AI. [His biography](https://addyosmani.com/bio/) gives his
title as Member of Technical Staff. He spoke for the team and the company;
whether he is in charge of Claude is not known.

**It was the app, not the model.** The reports describe code that people
wrote and shipped in the Claude apps. No model or agent went exploring.
Neither report says Claude Code was involved, and DevCapsule runs IDEs and
coding agents, not the desktop chat app. The principle in the post covers
this case all the same: the vendor's code deserves no more privilege than
its agent does.

**"Your code and nothing else."** A capsule mounts the project directory
and its own saved state, and has outbound internet so the agent can reach
its model. Your home directory, SSH keys, browser and Docker daemon are not
mounted. Anything more is a grant you make by name.
[The boundary](../../docs/containment/the-boundary.md) has the full list.
A capsule is a container and shares the host kernel.

**"No excuse."** There are other ways to contain an agent, compared in
[Choosing an agent environment](2026-11-18-comparing-agent-environments.md).

**"Only takes minutes."** With Docker and Buildx already working, yes. The
first launch also downloads several gigabytes of images.

The fastest way to try it on an existing codebase is `devcapsule project
wrap`: in a new directory, point it at the Git URL of the code.

```bash
mkdir try-it && cd try-it && git init
devcapsule project wrap https://github.com/you/your-project.git
devcapsule project run
```

The configuration stays in the new directory and out of the existing
repository. See
[Try it on an existing codebase: `project wrap`](../../docs/your-project/project-wrap.md)
for the toolchain, IDE and coding agent to choose for your kind of project.

For a new project from scratch, we recommend a static website:

```bash
mkdir my-site && cd my-site
devcapsule project init --profile static-web
devcapsule project run
```

In a recent introductory course, *Websites and AI 101*, this worked for
people completely new to programming, who built their own websites for the
first time: [raouliliescu.github.io/latreiceaune](https://raouliliescu.github.io/latreiceaune)
and [dr-anaraceanu.ro](https://dr-anaraceanu.ro). This profile also turns on
host networking and host-browser forwarding, so that the site preview opens
in your own browser; [A new project](../../docs/your-project/new-project.md)
says how to decline them.

## About this entry

The post above is the LinkedIn post of 2026-12-29 with a wrong link and a
few typos corrected, and the last sentence of the postscript adapted to
this page. The first quotation is the opening of Osmani's post as Costin
read it on X that day. The two outlets differ on whether the mobile apps
were included and on which account types were tested, so the review says
"the Claude apps" and "fewer than 10% of accounts" and no more. The claims
about DevCapsule follow the containment page as of mainline commit
`30cfe31c`.
