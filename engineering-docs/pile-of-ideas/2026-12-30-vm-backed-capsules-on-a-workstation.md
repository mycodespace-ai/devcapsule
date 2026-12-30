# Offer a capsule inside a virtual machine on the developer's own workstation

From: Costin Cozianu, 2026-12-30, after measuring what a capsule reveals
about its host. Experiments and research by Claude Fable 5.2 the same day.

Let a developer choose to run a capsule in a virtual machine with its own
kernel and its own Docker daemon. The launcher would keep driving Docker,
pointed at a daemon inside the machine. Lima is the candidate on Linux and
macOS. Windows needs a separate answer.

A second idea of the same day covers a hosted variant on Virtax for its
hackathon. This one is about the workstation.

## What we measured

We wrote a collector that reads the kinds of facts the press reported for
the December 2026 Claude app device check, and ran it in two capsules on a
Linux laptop with rootless Docker and launcher 0.4.0.

| Fact | Capsule with host network and Docker granted | Default capsule, no grants |
|---|---|---|
| Hostname, network cards, MAC addresses, LAN address | the host's | hidden |
| Listening ports | the host's | the capsule's own two |
| Docker daemon | reachable, names the host | not reachable |
| Laptop vendor, model, board, BIOS | hidden | visible |
| Disk model and serial number | hidden | visible |
| PCI and USB devices, battery | hidden | visible |
| CPU model, memory, kernel build, boot ID | visible | visible |
| Host account name | visible | visible in the generated passwd file |
| Host home, keys, processes, time zone | hidden | hidden |

The default boundary protects the developer's files and network identity.
It still gives a stable fingerprint of the machine. The first capsule hides
hardware only by accident: with host networking under rootless Docker,
`/sys` holds nothing but the cgroup tree.

## What a container cannot hide

Three groups, from the same run.

- **Never, in any container**: the CPU's identity, the kernel release,
  total memory, uptime, the size of the disk behind each mount, the numeric
  owners of project files. These come from the shared kernel and the
  processor.
- **By default, but coverable**: the entries under `/sys` and `/proc` in
  the table above, the kernel command line with the root filesystem's
  UUID, the loaded modules, the input device names, and the host path of
  every bind mount in `/proc/self/mountinfo`. Those paths contain the host
  account name.
- **Only with a grant**: what host networking and the Docker socket add.

Covering paths one by one is slow work with a risk of breaking an IDE each
time. A virtual machine removes the first group and most of the second.

## Lima on Linux and macOS

Read from Lima's documentation and source on 2026-12-30 through a
summarizing reader. Check option names before code depends on them.

What fits:

- Apache-2.0, a CNCF Incubating project, version 2.3.2.
- On Linux it runs QEMU with KVM as an ordinary user. We found no kernel
  module and no system daemon. State lives under `~/.lima`.
- Official templates put rootless or rootful Docker in the machine and
  forward its socket to a file on the host. `DOCKER_HOST` can name it.
- Guest ports are forwarded to host `127.0.0.1` by default.
- `limactl` has a non-interactive mode, JSON output and an event stream.
  Colima, Rancher Desktop and Finch drive it this way.
- Lima passes no firmware identity or disk serial to QEMU.
- On macOS it uses Apple's Virtualization framework, one machine per
  instance.

What needs design:

1. **The CPU.** The default is host passthrough. A generic model can be
   set per instance.
2. **Host loopback and the LAN.** A Linux guest can reach services on the
   host's `127.0.0.1`. The option that blocks it works only on macOS. A
   default capsule on a bridge network cannot do this today, so the machine
   would be weaker here without firewall rules.
3. **File-change notification.** Edits made on the host do not reach
   watchers in the guest. The workaround is experimental, misses nested
   files and deletions, and has an open bug of 2026-12-29.
4. **Defaults to switch off.** The host home is mounted read-only and the
   guest account takes the host account's name.
5. **File sharing on Linux.** The default, 9p, is the slow one. virtiofs is
   experimental there.
6. **Missing.** No GPU on Linux hosts, no memory reclaim, experimental
   snapshots.

Points 2, 3 and 5 argue against sharing the project directory into the
machine. Keep the project on a disk inside it and move work in and out
with Git. The agent's work then comes back as commits the developer
fetches. The developer no longer edits the same files from the host.

## Windows and macOS today

Capsules on these systems already run inside a virtual machine.

- **WSL2.** All distributions share one machine, one kernel and one
  network namespace. A distribution sees the Windows drives under `/mnt`,
  can run Windows programs, and takes the Windows hostname. The switches
  are in `wsl.conf`, and root in the distribution can change them back.
- **Docker Desktop on a Mac.** One machine for all containers, with
  `/Users`, `/Volumes`, `/private`, `/tmp` and `/var/folders` shared into
  it.

A capsule mounts only what the launcher passes, so most of this stays out
of reach. A capsule granted the Docker socket or `sudo` is closer to it.

Options for a machine per project:

| System | Option | Note |
|---|---|---|
| Windows | WSL containers (`wslc`), new in 2026 | Its own machine, ports on loopback, an API for named sessions. No Docker socket found. |
| Windows | Hyper-V, directly or through Podman machine | Needs Pro or Enterprise and administrator rights. |
| macOS | Lima | Mature there. |
| macOS | Apple's `container` | One light machine per container, explicit mounts only. Needs macOS 26. No Docker socket, so a second code path. Untried with a capsule image. |
| All three | Docker Sandboxes | A machine per sandbox with its own Docker Engine. Needs a Docker account. The nearest competitor to this idea. |

No single open tool covers the three systems. Lima's Windows drivers are
experimental.

## A first experiment

On a Linux host, not in a capsule, because a capsule has no `/dev/kvm`:

1. Create a Lima instance from the Docker template with no default mounts
   and a neutral account name.
2. Point the 0.4.0 launcher at its socket and run an existing project.
3. Run the collector in the capsule and compare with the table above.
4. Measure the start time and the memory the machine holds.
5. Check whether the IDE desktop is usable.
6. Run the collector on a Mac and in WSL2 as they are today.

## Two cheap changes that a machine does not replace

- Name the capsule account `devcapsule` instead of the host account name.
- Keep state under host paths that do not contain the account name, or
  the mount table gives it away.

## Open questions

- One machine per developer or one per checkout. One per developer is
  cheap and already hides the host. One per checkout isolates projects
  from each other and costs memory for each.
- Whether to block the guest's access to host loopback on Linux by a rule
  inside the guest.
- What Windows gets, and when.
- GPU, which Lima does not offer on Linux hosts.

## Sources

- [Lima](https://github.com/lima-vm/lima): releases, default and Docker
  templates, QEMU driver source, and the documentation pages for mounts,
  ports, user-mode networking, snapshots, GPU and security at
  [lima-vm.io](https://lima-vm.io/docs/)
- [WSL configuration](https://learn.microsoft.com/en-us/windows/wsl/wsl-config)
  and [WSL containers](https://learn.microsoft.com/en-us/windows/wsl/wsl-container)
- [Docker Desktop settings](https://docs.docker.com/desktop/settings-and-maintenance/settings/)
  and [Docker Sandboxes architecture](https://docs.docker.com/ai/sandboxes/architecture/)
- [Apple container](https://github.com/apple/container)
- [Podman for Windows](https://github.com/containers/podman/blob/main/docs/tutorials/podman-for-windows.md)
