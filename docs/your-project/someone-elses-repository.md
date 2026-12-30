---
description: Work on a repository that is not yours, and carries no DevCapsule configuration, by wrapping it as a submodule of a small project of your own.
weight: 4
updated: 2026-12-14
---
# Someone else's repository

Use a small Git repository of your own to hold the DevCapsule configuration.
The projects you want to explore or change live inside it as submodules.
This keeps your setup out of their repositories.

To try DevCapsule on your own codebase, and to choose the toolchain, IDE
and coding agent for it, start with
[Try it on an existing codebase](project-wrap.md). This page has the details.

Here is how to open a project for study.

```bash
mkdir frc-learning && cd frc-learning && git init
devcapsule project wrap --require java https://github.com/Mechanical-Advantage/RobotCode2025Public
devcapsule project run
```

The IDE opens the wrapper. The code is in `RobotCode2025Public`.
Check the project's build requirements before building. This example
requests Java and leaves the JDK version open.

## Several repositories

Suppose you already have a clone in `vendor/library` under the wrapper.
Add it and a second repository in one command.

```bash
devcapsule project wrap --require java vendor/library https://github.com/example/client.git
```

Use a directory to **keep a checkout in place**. Paths are relative to the
wrapper, including when you select it with `project --path`. An absolute
path inside the wrapper also works. A standalone checkout needs a commit
and one fetch URL in `origin` suitable for sharing. Review it with
`git remote -v`. The command registers that URL in `.gitmodules` and
stages your current commit. It keeps your branch, staged and unstaged
edits, untracked files and Git directory. A linked worktree with external
Git data needs Git registration first.

Use a URL to **clone**. Git places the clone under the repository name.
Give the address without a password, a token or a query string. It is
written to files you commit, so `wrap` refuses one that carries a secret.
Let a Git credential helper or an SSH key authenticate. The same holds
for `--upstream`.
An absolute path to a repository outside the wrapper or a bare Git repository
also requests a clone. A local path in `.gitmodules` may be inaccessible to
collaborators. To avoid a clone, put the checkout inside the wrapper first.
The command never moves a checkout.

Git records each checkout's current commit in the wrapper. If Git refuses
to stage a checkout, compare the object formats with
`git rev-parse --show-object-format` in the wrapper and
`git -C DIR rev-parse --show-object-format` for the checkout.
Keep SHA-1 and SHA-256 projects in separate wrappers. In a new, empty
directory, `git init --object-format=sha256` creates a SHA-256 wrapper.

For a custom destination use `wrap --path vendor/client URL`. Use
`--path` and `--upstream` with one source at a time. The sources can follow
`--authorize NAME VALUE` directly. If you also give a reason for a
recommendation, put `--justify "reason"` immediately after the value. See the
[wrap syntax diagram](../reference/cli.md#wrap).

Review and commit the wrapper files and submodule pins. A pin records
only committed work. Check that collaborators can fetch those commits.
Your local edits stay in the source checkout.

## Clone and reopen a wrapper

Git records the submodule URL in `.gitmodules` and the selected commit in
the wrapper. Review the dependency URLs before fetching. On a new machine,
use `git clone --recurse-submodules URL`. In an existing clone, run
`git submodule update --init --recursive` from the wrapper.
Repeating `wrap` leaves initialized Git directories where Git put them.
Recovery of a missing source initializes only the directly wrapped repository.

## Repair a missing submodule URL

A gitlink records a commit in a child repository. Without a matching URL,
another developer cannot fetch that commit with a normal recursive clone.
Run `devcapsule project run` from the repository that owns the link.
An interactive launch offers these choices.

- **Review a repair.** Enter or correct the repository URL. Check that
  collaborators can read it and that it contains the pinned commit.
  A suggested GitHub HTTPS address comes from the local origin. DevCapsule
  has not checked its visibility. Confirm the preview, inspect
  `git diff` and `git status`, then add and commit `.gitmodules` yourself.
  Your pin, child remote and staging area stay unchanged.
- **Keep it private to the checkout.** Record a reason beside the checkout
  settings in a file named after the checkout input with `.rawlinks.toml`
  appended. This leaves the repository untouched.
- **Keep it for the project.** Give a reason and confirm the preview.
  Commit the resulting table in `.devcapsule/devcapsule.toml` to share
  the decision. For schema 1 choose a private exception or defer.
- **Decide later** with Enter, or cancel the launch. Changes you already
  confirmed remain in place.

For example, a project may arrange access to its archive separately.

```toml
[rawlinks."engineering-docs/archive"]
reason = "Our team provisions this archive separately."
```

Remove that path's table to ask again. An exception suppresses the question
for an unmapped pin. It cannot provide a URL, authorize a mount or repair
an invalid registration. Resolve conflicts and local edits before retrying.

## What you tell `wrap`

Each `--require` applies to the whole project. Without one, `wrap` still
registers the sources. It infers no tools from their files. The generated
instructions ask the agent to work out the build with you.

For Java, use `--require java` for any JDK or `--require 'java>=17'` for
a minimum. A newer JDK can satisfy that minimum. Check `java -version`
and `javac -version` if a build requires a particular JDK. See
[capabilities and provider selection](../configuration/capabilities.md).
Select the IDE separately with
`devcapsule project config ide java-ide --recommended`.

## Learning or changing

`wrap URL` with the upstream's URL means you intend to learn: the submodule
is read-only in intent, and nothing is pushed. `wrap URL --upstream UPSTREAM`
means `URL` is your fork of `UPSTREAM`: your changes and pull requests go to
the fork, and the upstream is never written to unless its maintainers ask.
The `AGENTS.md` carries the same rule for the agent.

A rerun without `--upstream` preserves an existing fork declaration.

## Repeating or resuming a wrap

The command checks paths for conflicts before adding any submodule.
If a later clone fails, earlier registrations remain. Correct the problem
and repeat the command. A registered source with a missing directory is initialized again.
A registered path with another URL is refused, even when its directory is
missing. Paths through symlinks are refused.

Git can leave a partial clone before it registers the submodule. In that
case, inspect the path, `.gitmodules`, and Git's modules directory before
retrying. `wrap` reports the failure and removes no files. If initialization
stops at a prompt, the added submodule remains for a rerun.

The generated guidance escapes repository names, paths, and URLs as text.
`wrap` replaces a guidance file only when its entire first line equals the
generated marker. It keeps the owner's other files.

It installs the recording skill kits in the wrapper, preserving any existing
kits. See [recording with an agent](../working-with-ai/instructions-for-agents.md#record-a-scenario).

## What `wrap` does not do

It does not install the project workflow; `devcapsule bootstrap project` remains
available. It does not run the foreign project's build, tests or setup; those
run inside the capsule, from the submodule's directory, with its own tools.
It does not add the project's dependencies to the lock; the Gradle cache
lives in the capsule's persistent home, so the first build's downloads are
paid once per checkout.

**Next: [choose a coding agent](../working-with-ai/choose-an-agent.md) or
[declare project needs](declare-needs.md).**
