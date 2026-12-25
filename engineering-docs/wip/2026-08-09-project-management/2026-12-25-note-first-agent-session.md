# Can a visitor try an agent in a few minutes?

**First-visit review · December 25, 2026 · DevCapsule 0.4.0**

A developer saw a story about a test deleting the contents of a laptop's
home directory. They want to try running a coding agent locally and see
what it can change before trusting it with a real project.

The [homepage](https://devcapsule.mycodespace.ai/) explains the value of
keeping the host home outside the capsule. Its main invitation leads to
a working-environment exercise that explicitly declines the agent. A
visitor who finishes it has yet to try the thing they came for.

## Where the visitor loses the thread

1. **Can I try it here?** The [install guide](https://devcapsule.mycodespace.ai/docs/current/getting-started/install/)
   gives useful checks for Linux x86-64, Docker and Buildx, and a verified
   download. On Windows the path goes through [WSL2](https://devcapsule.mycodespace.ai/docs/current/platforms/windows-wsl2/).
   The [Apple Silicon path](https://devcapsule.mycodespace.ai/docs/current/platforms/macos/)
   requires an experimental source build. Intel Macs are untested. Show
   these distinctions at the first invitation. Offer the existing recording
   to visitors who cannot run the Linux download.
2. **Where is the agent?** The [first session](https://devcapsule.mycodespace.ai/docs/current/getting-started/first-session/)
   sends new users to Install and back. The walkthrough explains the
   prompts, runs JavaScript in VSCodium and demonstrates persistence.
   Its recommendation to decline the default agent makes sense for the
   no-account path. Keep that path available.
3. **What do I do next?** [Choose an agent](https://devcapsule.mycodespace.ai/docs/current/working-with-ai/choose-an-agent/)
   adds a host-side command, another launch and a separate
   [sign-in guide](https://devcapsule.mycodespace.ai/docs/current/working-with-ai/sign-in-and-defaults/).
   Its sample request assumes there is a build, a test suite and a diff
   to inspect. The preceding exercise created a single file in a directory
   without Git or a test suite.
4. **What is protected?** The [boundary guide](https://devcapsule.mycodespace.ai/docs/current/containment/the-boundary/)
   is worth linking, but the first exercise itself should make the limits
   visible. The project is writable, including its Git history when present.
   Agent state can persist. The rest of the host home stays outside by
   default. Use a disposable project and leave optional host access off.
   Keep independent backups for real work.

## What we verified

Production reported 0.4.0 at content revision `5ca5e769`. The primary
homepage links led to the first-session page. We used the checksum-verified
release executable (source `8dc7adec`) with an empty temporary home,
`PATH=/usr/bin:/bin` and a new folder. The documented init command
completed with all seven prompts in the order shown. Only `.devcapsule/`
existed in that folder immediately after initialization.

The install guide explains how to add the binary directory to `PATH`.
If that optional step is skipped, the full path in the first exercise
works, then `devcapsule project config add claude-code-agent` fails with
`command not found` (127). The same command with `~/.local/bin/devcapsule`
succeeded. Use that spelling throughout the first visit.

In another empty folder the following command reached Claude Code download
consent directly, without first selecting or declining Antigravity.

```sh
~/.local/bin/devcapsule project init --require node --ide frontend-ide --with claude-code-agent
```

We declined at consent. This check covers the prompts only. It did not
test a cold Docker launch, provider authentication, elapsed time or a
newcomer's ability to complete the exercise.

## Proposed first success for UD-001

Put **Try an agent in a disposable project** on the homepage. Keep the
no-account walkthrough beside it. For review, use Claude Code and VSCodium
as the worked example for someone who already has Claude access. This
pairing and the exercise remain proposals.

1. State prerequisites, expected downloads and account needs before
   installation. Keep one continuous path and label every step **On your
   computer** or **Inside VSCodium**. Explain each consent in context.
2. Provide a tiny local project with a single failing Node test. Use two
   harmless markers, one in the project and one beside it on the host.
   Have the visitor check that the project marker is visible in the
   capsule and the outside marker is absent. This illustrates the default
   mounts. It cannot establish complete isolation.
3. Have the visitor run `node --test` and see the expected failure and
   nonzero exit. Give the agent a precise first request.

   > Fix the greeting so the test passes. Leave the test unchanged.
   > Run it again and show me the result and the line you changed.

4. Let the visitor independently rerun the test, see the edit on the host,
   check the outside marker and stop the capsule. Show how to reopen it.
   No GitHub account or private repository should be necessary.

Before advertising a time, observe a newcomer starting on the public
homepage with Docker ready and an empty cache. Record first useful output,
where they needed help, and how much time went to downloads and sign-in.
Ask which files an agent could still delete. Report a warm restart
separately. Do not extrapolate a Linux result to macOS.
