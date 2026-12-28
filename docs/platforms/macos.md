---
description: Install the prebuilt DevCapsule launcher on a Mac with Apple silicon, check Docker and Buildx, and open your first project.
weight: 3
updated: 2026-12-28
---
# macOS

On a **Mac with Apple silicon**, start Docker, install the prebuilt launcher
and open your project. Python comes with DevCapsule. Intel Macs are untested.

## Check Docker and Buildx

[Docker Desktop for Mac](https://docs.docker.com/desktop/setup/install/mac-install/)
includes the Buildx plugin. If you already have Docker and Buildx working,
skip the installation. Start Docker and run these checks in Terminal.

```bash
docker info
docker buildx version
```

Look for Docker server details and a Buildx version. If either check fails,
wait for Docker to finish starting and verify that Buildx is installed before
continuing. Allow several gigabytes of free space for images and your IDE.

## Install DevCapsule

If you’re reading the development docs, use the
[current Mac guide](https://devcapsule.mycodespace.ai/docs/current/platforms/macos/)
for a published download.

The [Apple silicon release](https://github.com/mycodespace-ai/devcapsule/releases/tag/macos-arm64-{{tag}})
includes a Mac launcher and two Linux runtimes. You run the launcher.
It selects the runtime your project needs inside Docker. Install all three
from the same release. Apple hasn’t notarized this build.

Paste this block into Terminal to download, verify and install DevCapsule
for your account.

```bash
(
  folder="$(mktemp -d)" || exit 1
  cd "$folder" || exit 1
  base="https://github.com/mycodespace-ai/devcapsule/releases/download/macos-arm64-{{tag}}"
  for file in devcapsule-macos-arm64 devcapsule-linux-arm64 devcapsule-linux-amd64 SHA256SUMS; do
    curl -fL -o "$file" "$base/$file" || exit 1
  done
  shasum -a 256 -c SHA256SUMS &&
  mkdir -p "$HOME/.local/bin" "$HOME/.local/lib/devcapsule" &&
  install -m 755 devcapsule-linux-arm64 devcapsule-linux-amd64 "$HOME/.local/lib/devcapsule/" &&
  install -m 755 devcapsule-macos-arm64 "$HOME/.local/bin/devcapsule"
) && {
  export PATH="$HOME/.local/bin:$PATH"
  export DEVCAPSULE_RUNTIME_PEX="$HOME/.local/lib/devcapsule"
  "$HOME/.local/bin/devcapsule" version
}
```

Expect three `OK` results and `DevCapsule {{tag}}`. If a checksum fails,
stop and check the download against the release. The block above sets up
the current Terminal window. To use DevCapsule in new windows, add these
lines to your shell profile (`~/.zshrc` for interactive zsh).

```bash
export PATH="$HOME/.local/bin:$PATH"
export DEVCAPSULE_RUNTIME_PEX="$HOME/.local/lib/devcapsule"
```

## Open your project

In a trusted project that already has a DevCapsule configuration, run
the following command from the project folder.

```bash
devcapsule project run
```

Review the requested permissions and open the desktop link in your browser.
For a new project, follow [your first session](../getting-started/first-session.md).
Press **Enter** when asked for a platform to use native ARM.

## Choose a capsule platform

A project runs as one of two capsule platforms:

- **`linux-arm64`, natively, the default.** Faster, with a base image of its
  own for ARM.
- **`linux-amd64`, under emulation.** The same environments Linux users get,
  with the same base, run by Docker Desktop under x86-64 emulation.

`devcapsule project init` asks which one a new project is for; Enter takes
`linux-arm64`, and `--platform PLATFORM` answers without the question. A
project runs as `linux-arm64` when it has a `linux-arm64` lock, and otherwise
as `linux-amd64`.

## What differs from Linux

- **Emulation.** Under `linux-amd64`, the first launch of an IDE builds its
  image under emulation: about ten minutes for PyCharm on a 14-core Mac. Later
  launches reuse the image. The IDE runs slower than on a native host.
- **Networking.** Docker Desktop's host network belongs to its virtual machine,
  out of your Mac's reach. A project authorized for `network host` launches on
  bridge networking instead, with a warning. The contained desktop and the
  [web console](../sessions/web-console.md) are published to `127.0.0.1` as on
  Linux, and the capsule reaches services on your Mac as `host.docker.internal`.
- **No host-browser bridge.** Docker Desktop cannot share a Mac socket with a
  container, so links the IDE opens cannot reach your Mac's browser. The launch
  warns and continues. The contained desktop still opens in your browser.
- **Docker inside the capsule.** With `docker-daemon` authorized, the capsule's
  Docker client reaches Docker Desktop's daemon, whose engine is `arm64` on
  either capsule platform: an image you run from inside the capsule is the ARM
  variant unless you pass `--platform linux/amd64`.
- **File sharing.** Keep projects under a directory Docker Desktop shares, by
  default `/Users`, `/Volumes`, `/private`, `/tmp` and `/var/folders`. Files the
  capsule writes there belong to your user.

## Run a project natively as `linux-arm64`

A new project is `linux-arm64` unless you answer otherwise. To run a project
locked for `linux-amd64` natively, add the arm64 lock beside the other:

```bash
devcapsule project init --platform linux-arm64
devcapsule project run
```

The first launch pulls the arm64 base. VSCodium, VS Code, Eclipse, PyCharm,
IntelliJ IDEA and Rider have each started natively on it. A component no arm64
run has validated yet, such as the .NET SDK or Playwright, needs `--unverified`
on `init` or on the `config` command that adds it; the command says so. A
change to the project's requirements made on your Mac updates both locks.

A checkout that selected a locally built arm64 base before this one was
published keeps it until you select the project's base again with
`devcapsule project config authorize base-image default`.

To run the project under emulation again, delete
`.devcapsule/devcapsule.linux-arm64.lock`.

If something fails on your Mac, please [open an issue](https://github.com/mycodespace-ai/devcapsule/issues/new)
with your macOS and Docker Desktop versions and the error output, omitting
private session URLs and tokens.
