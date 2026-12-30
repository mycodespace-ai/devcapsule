---
description: Try DevCapsule on a codebase you already have with project wrap, and choose the toolchain, IDE and coding agent that fit a Java, .NET, Python or web project.
weight: 2
updated: 2026-12-30
---
# Try it on an existing codebase: `project wrap`

`devcapsule project wrap` is the fastest way to open code you already have
in a capsule. You make a new, empty directory, point `wrap` at the Git URL
of the code, and run. The DevCapsule configuration lives in the new
directory. Nothing is written to the existing repository.

Complete [Install DevCapsule](../getting-started/install.md) first. Then, on
your host:

```bash
mkdir try-my-project && cd try-my-project && git init
devcapsule project wrap --require python --ide pycharm --with claude-code-agent \
  https://github.com/you/your-project.git
devcapsule project run
```

The new directory is the **wrapper**: a small Git repository of your own.
`wrap` clones your code into it as a Git submodule, writes `.devcapsule/`
with the manifest and lock, and writes an `AGENTS.md` and a `README.md` that
tell a coding agent where the code is. `project run` builds the capsule and
opens the IDE on the wrapper. Your code is in the directory named after the
repository.

At a terminal, `wrap` asks for what it still needs: who the project's
creator is, and whether you accept the base image and any vendor download.
The first `project run` downloads several gigabytes of images; later runs
reuse them.

Only wrap code that you trust to run. The wrapper is mounted read-write in
the capsule, the clone included. See [The boundary](../containment/the-boundary.md).

## Choose the pieces for your project

`wrap` infers nothing from the files in your repository. You tell it three
things:

- `--require CAPABILITY` names a toolchain that the project needs.
- `--ide IDE` selects the IDE for your checkout.
- `--with CAPABILITY` adds something for your checkout only, such as your
  coding agent.

| Your project is | Toolchain | IDE | Options |
|---|---|---|---|
| Java or another JVM language | JDK | IntelliJ IDEA or Eclipse | `--require java --ide intellij` or `--require java --ide eclipse` |
| .NET | .NET SDK | Rider or Visual Studio Code | `--require dotnet --ide rider` or `--require dotnet --ide vscode` |
| Python | Python | PyCharm | `--require python --ide pycharm` |
| Front end or full stack | Node.js | VSCodium or Visual Studio Code | `--require node --ide codium` or `--require node --ide vscode` |
| Anything else | none yet | VSCodium or Visual Studio Code | `--ide codium` or `--ide vscode` |

Repeat `--require` when a project needs more than one toolchain. A full
stack project with a Python back end takes `--require node --require python`.
Add `--require maven` for a Maven build, and `--require 'java>=21'` when the
build needs a minimum JDK. `devcapsule project init --require help` and
`devcapsule project init --ide help` list every name this release accepts;
`wrap` takes the same names.

The combinations in the table are verified on Linux x86-64 in release
0.4.0. If `wrap` reports that a combination is unverified on your platform,
it names the `--unverified` option that accepts it.

Visual Studio Code is Microsoft's build and asks you to accept its
download. VSCodium is the open-source build and needs no approval. See
[Vendor software and trust](../configuration/software-approvals.md).

## Choose a coding agent

Add the agent you already have a subscription for. DevCapsule supplies the
agent program, not the AI plan.

| You subscribe to | Add |
|---|---|
| Claude | `--with claude-code-agent` |
| ChatGPT or the OpenAI API | `--with codex-agent` |
| Google Antigravity | `--with antigravity-agent` |

Repeat `--with` for more than one. You sign in inside the capsule the first
time you start the agent, and the sign-in is kept for later sessions. See
[Choose an agent](../working-with-ai/choose-an-agent.md) and
[Sign in and defaults](../working-with-ai/sign-in-and-defaults.md).

Complete examples:

```bash
# A Java service, IntelliJ IDEA, Codex
devcapsule project wrap --require java --ide intellij --with codex-agent \
  https://github.com/you/your-service.git

# A .NET application, Rider, Claude Code
devcapsule project wrap --require dotnet --ide rider --with claude-code-agent \
  https://github.com/you/your-app.git

# A React front end with a Python API, VSCodium, Antigravity
devcapsule project wrap --require node --require python --ide codium --with antigravity-agent \
  https://github.com/you/your-site.git
```

## A language that is not on the list

Start with a general IDE and let the agent install the rest:

```bash
devcapsule project wrap --ide codium --with claude-code-agent \
  https://github.com/you/your-rust-project.git
devcapsule project run
```

In the capsule, ask the agent to install the toolchain under `/opt/xtras`.
For example: *"Install the Rust toolchain under /opt/xtras and link its
commands into /opt/xtras/bin, then build the project."*

`/opt/xtras` is writable without `sudo`, `/opt/xtras/bin` is on `PATH` for
the IDE, the terminals and the agents, and DevCapsule keeps the directory
when it replaces or upgrades the container. What you install there belongs
to your checkout. It is not recorded in the project lock and does not
travel to another machine. See [Extra tools](../configuration/extra-tools.md).

## Change your mind later

Nothing you choose at `wrap` is final. From the wrapper directory on your
host:

```bash
devcapsule project config ide java-ide          # another IDE
devcapsule project config add codex-agent       # another agent
devcapsule project config add maven --required --because "the build uses Maven"
```

A change applies at the next `devcapsule project run`. See
[Capabilities and components](../configuration/capabilities.md).

## Your code, a fork, or someone else's code

`wrap URL` alone means you intend to read and run the code. The generated
`AGENTS.md` tells the agent that nothing is pushed.

When you intend to change the code and it is your repository or your fork,
say so, so that the agent knows where changes go:

```bash
devcapsule project wrap --require java --ide intellij \
  --upstream https://github.com/original/project.git \
  https://github.com/you/project.git
```

Give every address without a password or a token. `wrap` writes it to files
that you commit, and refuses an address that carries a secret. A Git
credential helper or an SSH key authenticates instead. To push over SSH
from inside the capsule, see the `ssh-proxy` authorization in
[The boundary](../containment/the-boundary.md#what-you-can-grant).

To use a clone that is already on your disk, move or clone it into the
wrapper and give `wrap` its directory in place of the URL. `wrap` keeps
your branch, your uncommitted edits and your untracked files.

## Wrap, or initialize in place

| | `project wrap` | `project init` in the repository |
|---|---|---|
| Where `.devcapsule/` goes | In the wrapper, outside your repository | In your repository |
| Changes to your repository | None | New files to commit |
| Several repositories in one capsule | Yes | No |
| Best when | You are trying DevCapsule, or the repository is not yours to change | The team has decided to share one configuration |

Start with `wrap`. When the team adopts DevCapsule, see
[An existing repository](existing-repository.md).

## Keep the wrapper

Commit the wrapper when the trial works. It records the configuration and
the exact commit of your code:

```bash
git add -A && git commit -m "Wrap your-project for DevCapsule"
```

On another machine, clone it with `git clone --recurse-submodules`.

[Someone else's repository](someone-elses-repository.md) covers the rest:
several repositories in one wrapper, custom destinations, repeating a wrap
that stopped, repairing a submodule without a URL, and what `wrap` does not
do. The [wrap syntax diagram](../reference/cli.md#wrap) lists every option.

**Next: [stop and come back](../getting-started/stop-and-come-back.md) or
[choose a coding agent](../working-with-ai/choose-an-agent.md).**
