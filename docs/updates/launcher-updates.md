---
description: Where to find a newer DevCapsule launcher, how to install it, and what stays untouched when you upgrade.
weight: 2
updated: 2026-12-21
---
# Launcher updates

Check the [DevCapsule releases page](https://github.com/mycodespace-ai/devcapsule/releases)
for launcher updates. Install a newer release with the steps in
[Install DevCapsule](../getting-started/install.md), using that release's
download URL. This replaces the single-file executable.

The daily interactive check in `devcapsule project run` checks component
channels, not the launcher's release list. `--no-update-check` skips that live
check. Cached component notices can still ask for a decision in an interactive
terminal; non-interactive launches report them and continue. See
[Component freshness](component-freshness.md).

Upgrading the launcher preserves every project's lock, every checkout's
recorded choices, and your [configuration home](../configuration/home.md)
(`settings.toml` defaults and accepted channels). It grants no new host
access. Existing per-checkout approvals and home channel acceptances stay
valid while they still match the selected software.

If a project updated its manifest or lock in the meantime, or a newly selected
component requires a channel acceptance or checkout approval, the next launch
stops and asks, as
[Project versus personal](../configuration/project-versus-personal.md#when-the-project-changes)
describes. When the launcher creates `settings.toml`, it records its release in
`minimum-devcapsule`. Later writes preserve an existing minimum. A launcher
older than that minimum refuses commands that load the home, including reads.


## Can I keep my launcher when the project updates its base?

Starting in 0.4.0, yes, when the new digest is in the DevCapsule base
repository and the project declares a supported contract. A compatible
rebuild or additive recipe can be newer than your installed catalog.
The offline check tells you when inspection is pending. At launch the
selected image must match its declared contract and supply the required
services. A different family, unsupported installer or unknown required
SDK version can still require a newer launcher. [Preview an upgrade on
your own checkout](component-upgrades.md).

## Will my existing base image work?

**Keep your current base when you upgrade the launcher.** Their release
numbers can differ. For example, an updated launcher can still use a
base built by an earlier release. DevCapsule checks the image before it downloads
project tools or reuses a saved environment.

Run `devcapsule images list` to see local images. In `ubuntu-24.04@11`,
the name identifies the operating system family and 11 is the recipe
number. This launcher understands the Ubuntu 24.04 family and the
experimental NVIDIA CUDA family from recipe 5 onward. The base must also
supply the tools your project needs. For example, installing Codex needs
Node and npm.

| What you see | What to do |
| --- | --- |
| Your IDE opens without a web console | Keep working. The console needs recipe 11 or later with the console installed. [Select a newer base](../configuration/local-base.md) if you need it. |
| The desktop opens without a panel | Middle-click or right-click the desktop for the window list. |
| DevCapsule asks about host X11 | The base lacks a private desktop. Choose a base with a contained display to keep your host session private. Approve X11 only if you intend to share that session. |
| A warning says an optional tool is unavailable | Keep working. The project offers that tool and your base does not include it. [Select a base](../configuration/local-base.md) that includes it if you need it. To stop the warning, omit the offer on this checkout as [capabilities](../configuration/capabilities.md) describes. |
| DevCapsule refuses the base | Read the missing requirement and the image it found. Check your selection with `devcapsule project config show`. |

If you chose a local image, you can return to the project's published
base from the project directory. The first command approves the exact
image pinned by the project for this checkout.

```sh
devcapsule project config authorize base-image default
devcapsule project run
```

If the project pin itself is incompatible, [select a compatible local
base](../configuration/local-base.md) or [install the previous launcher](../getting-started/install.md)
from its release page. Tell the maintainer which requirement failed.
These steps leave your team's shared lock untouched.
