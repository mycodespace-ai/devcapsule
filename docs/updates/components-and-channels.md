---
description: What a component is, what a channel is, how software reaches your capsule, and which components DevCapsule can upgrade for you.
weight: 3
updated: 2026-12-31
---
# Components and channels

A **component** is one piece of software that DevCapsule installs into your
capsule: an IDE, a coding agent or a tool. A **channel** is the place a
component comes from: who publishes it, the address DevCapsule downloads it
from, and how DevCapsule checks the download.

You need these two words to read what the launcher tells you about versions,
approvals and upgrades.

## Components

Your project asks for **capabilities**, such as `python-ide` or
`claude-code-agent`. DevCapsule supplies each one with a component, such as
PyCharm or Claude Code. [Capabilities and components](../configuration/capabilities.md)
explains how a project and a checkout choose them.

Every component in your capsule has an exact version. The project's lock file
records the version, the download address and a checksum for each one.
DevCapsule never follows a moving "newest" version by itself. A version
changes only when the project changes its lock or when you ask for an
upgrade.

To see what your checkout uses, run:

```sh
devcapsule project versions show
```

## Channels

DevCapsule does not ship most components inside its own download. It fetches
each one from its publisher, on your machine, when it builds your capsule.
A channel gives DevCapsule three things.

| A channel lets DevCapsule | What you see |
|---|---|
| Ask for your trust | The first time a vendor's software needs your approval, the launcher names the vendor, the download address, the integrity check and the terms. You accept once for your DevCapsule home. See [Vendor software and trust](../configuration/software-approvals.md). |
| Check for a newer version | `devcapsule project versions check` shows each component, its source and any newer release. See [Component freshness](component-freshness.md). |
| Install a newer version | `devcapsule project run --upgrade NAME` fetches it into a trial that you keep or discard. See [Try a component upgrade](component-upgrades.md). |

Not every channel does all three. The table below shows what each one does
in {{tag}}.

DevCapsule reads only data from a channel: version numbers, addresses and
checksums. It never runs an installer or a script that a channel supplies.
It checks every download against a published checksum before it uses it.

## What DevCapsule can upgrade for you

| Software | Comes from | Check for newer | Upgrade on your checkout |
|---|---|---|---|
| The base image, with Python, Node.js, Java, Maven, the Docker CLI and the PostgreSQL client | DevCapsule's published base images | When you ask for an upgrade | Yes, as `base` |
| PyCharm, IntelliJ IDEA, Rider | JetBrains | Yes | Yes, for the IDE you use |
| Visual Studio Code, VSCodium, Eclipse, Grok Build | Their vendors | Yes | Yes, for the IDE you use, to the version that the latest DevCapsule release publishes for it |
| Codex | The npm registry | Yes | Yes |
| Claude Code | Anthropic | Yes | Yes |
| Antigravity CLI, Grok | Google, xAI | Yes | No |
| Playwright, .NET SDK, Graphviz, Google Cloud CLI, GitHub CLI | Their publishers | Yes | No |
| The Xfce terminal | Ubuntu packages | Yes | No |

Where the last column says "No", a newer version reaches you in one of two
ways: your project updates its lock file, or a new DevCapsule release brings
a newer default.

## A version DevCapsule has not tested

A channel can offer a release that the DevCapsule project has not tried yet.
The launcher then says **Not yet validated** and names the version. This
means that nobody at DevCapsule has run that version in a capsule. It does
not mean that the version is broken. The download is still checked against
the vendor's checksum.

An upgrade always starts as a **trial** on your checkout only. Your
teammates' environments do not change. If the new version does not work for
you, `devcapsule project versions discard-trial` returns the software to the
versions you had before. It does not undo changes that the new version made
to its own settings.

## Vendors with more than one release track

Some vendors publish a fast track and a slow track. Claude Code has `latest`
and `stable`. An upgrade without a version takes `latest`. You can name the
other track or one exact release:

```sh
devcapsule project run --upgrade claude-code
devcapsule project run --upgrade claude-code@stable
devcapsule project run --upgrade claude-code@2.1.358
```

Whichever you name, DevCapsule records the exact version it resolved. Your
checkout stays on that version until you upgrade again.

## The vendor's own updater

Some of these tools can update themselves. DevCapsule turns that updater off
for Claude Code and Grok. The software in a capsule is part of an image that
DevCapsule builds from the lock file. A version that a tool installs by
itself is not recorded in any lock file, so your checkout and your
teammates' checkouts can no longer be compared. Use `--upgrade` where the table
above allows it, or update the project lock.
