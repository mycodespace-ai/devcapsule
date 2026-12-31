# Run a capsule in a virtual machine, starting with Virtax at its hackathon

From: Costin Cozianu, 2026-12-30, after an experiment showed what a
container cannot hide. Research and proposal drafted by Claude Fable 5.2 the
same day.

Give DevCapsule a second way to run a capsule: in a virtual machine with its
own kernel, instead of in a container on the developer's Docker daemon. The
first target is [Virtax](https://virtax.dev), because its hackathon ends on
2027-01-02 and asks for exactly this kind of entry.

## Why

On 2026-12-30 we ran a fingerprint collector in a default capsule. The
capsule hid the host's home, keys, processes and network identity. It did
not hide the laptop model, the BIOS version, the disk's serial number, the
PCI device list, the kernel build, the boot ID or the host paths of its
mounts. Some of these can be covered path by path. The rest follow from
sharing the host kernel, and only a virtual machine changes them.

A virtual machine also answers the Docker socket question. Today a project
that builds images is granted the host's daemon. In a machine it can have a
daemon of its own.

## The hackathon

| | |
|---|---|
| Build window | 2026-12-21 to 2027-01-02, 23:59 CET. Registration and submission close at the same moment. |
| Team | One to four people, each 18 or older. |
| Entry | "Built during the hackathon and running on virtax." An existing project may enter if its README says what was built during the hackathon. |
| Deliverables | A public repository with a README (what it does, how to run it, what is new) and a video of at most three minutes, through the form at `virtax.dev/hackathon/submit/`. The last submission counts. |
| Judging | By the Virtax team: "what an entry does with virtax, how hard the problem is and how well it is built." Presentation and business idea do not count. |
| Prizes | 10,000, 3,000 and 2,000 US dollars. Taxes are the winners'. |
| Server | Each team runs its own. There is no hosted cluster. |
| Support | Every member joins `#virtax-hackathon` on the Virtax Discord. |

The page suggests "AI sandboxes that a team installs in a cluster" as one
kind of entry. A capsule in a machine is that, with an IDE.

## What Virtax is

These facts come from the Virtax site, documentation and repository as read
on 2026-12-30 through a summarizing reader. Check each command against the
live documentation before relying on it.

- **A virtual machine platform on KVM**, with its own monitor written in
  Rust, storage, networking and one API. Version 0.1.x, first released on
  2026-12-15.
- **Self-hosted only.** A worker is a Linux server, x86-64 or arm64, with
  `/dev/kvm` and kernel 6.17 or later: Ubuntu 24.04 or later, Debian 13,
  Fedora 43 or later. The installer builds a kernel module with DKMS. Secure
  Boot is not supported. The host address must be on an Ethernet card. The
  documentation gives no uninstall: "reinstall the OS".
- **macOS and Windows run the client only**: the installer and the `vx`
  command. They cannot be workers.
- **Two kinds of machine.** `oci` boots Virtax's own kernel and runs the
  command of an OCI image; a cold boot is under a second by the vendor's
  figures. `efi` boots any operating system through UEFI, on x86-64 only.
- **Images come from a registry.** `vx disk from-image IMAGE` converts an
  OCI image to a boot disk. We found no import from a local Docker daemon.
- **Disks are persistent block devices** with instant copies. We found no
  way to share a host directory with a machine.
- **Points.** `vx machine capture` snapshots a running machine. A machine
  can start from a point, so a machine can be forked, hibernated and woken.
- **Networking.** Each machine has a private address. Egress rules match
  addresses, protocols and ports, not domain names. A machine cannot open a
  connection to a cluster node. `vx machine tunnel MACHINE 6080 --listen
  PORT` forwards a machine port to localhost; `vx host create` publishes one
  with TLS and WebSockets.
- **Control.** gRPC, a `vx` command, and SDKs for TypeScript, Rust and
  Python. `vx machine exec` runs a command; `vx machine fs` reads and writes
  files; a gateway gives SSH.
- **Extension points that exist today**: host services and guest services,
  declared in `cluster.toml`. A guest service is a gRPC server inside `oci`
  machines with hooks before a capture and after a start from a point.
- **Licence.** The core is PolyForm Noncommercial with an exception for
  small companies. The command, SDKs and API are Apache-2.0. A hackathon
  entry needs no licence. DevCapsule would call the command or an SDK and
  include no Virtax core code.
- **Not there yet**: GPU, sandboxing of the monitor itself, role-based
  access. All three are on the Virtax roadmap.

## Two designs

### A. The capsule image is the machine

Convert the capsule's image to a boot disk and run the capsule's own entry
process as the command of an `oci` machine.

| Today, with Docker | With Virtax |
|---|---|
| `docker buildx` builds `devcapsule-local-<ide>:<digest>` | The same build, pushed to a registry the worker can reach, then `vx disk from-image` |
| The project directory is a bind mount | A data disk holds a clone. The host pushes to it and fetches from it with Git over the SSH gateway |
| The persistent home is a host directory | A data disk mounted at `/home/devcapsule` |
| Generated user files, the runtime plan and tokens are bind mounts | Written with `vx machine fs write` before the entry process reads them, or baked into a small layer |
| Desktop and web console are published on host loopback | `vx machine tunnel` for ports 6080 and 6081 |
| `project stop` and `project run` | `hibernate` and `wake` |
| No equivalent | `capture`, then a fork of the whole session |
| `network host`, `docker-daemon host-socket`, `host-x11` | Refused in this mode |
| `--cap-drop ALL`, `no-new-privileges`, read-only root | The machine boundary; keep the in-guest user unprivileged |

The project never mounts the host's working tree. The agent's work comes
back as commits that the developer fetches and reads. This is a stronger
boundary than the one a capsule has today, and it is the reason a host
directory share is not missed.

### B. A stock Linux machine that runs Docker and the launcher

Boot Ubuntu in an `efi` machine, install Docker and DevCapsule in it, and
run `devcapsule project run` there unchanged.

This needs almost no change to the launcher, and Docker inside the machine
replaces the host socket grant. It uses little of Virtax: no fast boot, no
guest service, x86-64 only. Judged on "what an entry does with virtax", it
is the weaker entry.

### Recommendation

Build A. Keep B as the fallback, and decide by the end of the first working
day: if the capsule image does not come up as an `oci` machine by then,
switch.

## What to verify first, in this order

1. **A server.** Do not install Virtax on a laptop in daily use: it adds a
   kernel module, wants Secure Boot off, and has no uninstall. Use a spare
   machine, or a cloud instance with nested virtualization or bare metal.
   The capsule this proposal was written in has no `/dev/kvm`, so Virtax
   cannot run inside a capsule.
2. **The image boots.** Capsule images are 4 to 13 GB and expect a
   read-only root, three tmpfs mounts and a supervisor as process 1. Does
   `vx disk from-image` accept one, how long does the conversion take, and
   does the supervisor start the desktop under Virtax's init and kernel?
3. **A registry.** Workers pull from a registry. A `registry:2` container
   on the worker may not be reachable by the conversion step; if it is not,
   push to a private repository and pass `--credentials`.
4. **The desktop in a browser.** noVNC through `vx machine tunnel`.
5. **Git over the gateway.** `git push` to the machine and `git fetch` from
   it, with no host key or token inside the machine.
6. **What the guest sees.** Run the collector. Expect virtual firmware,
   disks and devices, and a different kernel. Expect the host's CPU model
   to remain visible, as it usually is under KVM. The documentation does
   not say; the result goes in the README either way.

## Plan for three days

- **2026-12-30.** Register the team and join the Discord. Get the server
  and install Virtax. Do steps 2 to 4 by hand with `vx`.
- **2026-12-31.** Add the mode to the launcher: a `virtax` backend behind
  one option of `project run`, calling `vx`. Scope: one IDE (VSCodium), one
  agent, a home disk, a project disk, Git in and out, the two tunnels.
- **2027-01-01.** `project stop` as hibernate and `project run` as wake.
  One new verb that forks a running capsule from a point. The collector as
  `project diagnose --exposure`, run in a container and in a machine.
- **2027-01-02.** README and video in the morning. Submit by 18:00 CET and
  resubmit if something improves.

Stretch, only if the rest is done: a DevCapsule guest service that flushes
IDE state before a capture and serves the exposure report through the
Virtax API. It is the Virtax extension point most specific to this entry.

## Roles

The Mac cannot be a worker, and that makes a good demonstration: the
launcher and `vx` run on the Mac, the capsule runs in a machine on the
Linux server, and the IDE opens in the Mac's browser through the tunnel.
One person owns the server, the image and the machine lifecycle. The other
owns the launcher on the Mac, Git in and out, and the recording.

## The three-minute video

1. The collector in a container capsule: laptop model and disk serial on
   screen.
2. `devcapsule project run --backend virtax` on the Mac. The IDE appears in
   the browser.
3. The agent makes a change. `git fetch` on the host brings it back as a
   commit.
4. The collector in the machine: virtual hardware.
5. Fork the running capsule; two IDEs with the same session.
6. Hibernate, wake, and the IDE is where it was.

## Not in scope

GPU, arm64 workers, more than one worker, domain-based egress rules, the
other IDEs, Windows, and any change to how container capsules work.

## Decisions for the owner

1. Which server, today.
2. A or B, by the end of the first working day.
3. Where the code lives. The entry needs a public repository. This one is
   public and Apache-2.0, so a branch here is enough if the README section
   says what is new. A separate repository keeps hackathon-speed code out
   of the release line.
4. Which workstream owns the work after the hackathon. None covers a
   second runtime today.

## Sources

- [Hackathon page](https://virtax.dev/hackathon/) and the
  [announcement](https://startupcafe.ro/inscrieri-hackathon-premii-valoare-totala-15000-dolari-112209)
- [Virtax documentation](https://docs.virtax.dev): quickstart, one-server
  install, services, `vx` reference, machines, points, networks, reaching
  machines, performance
- [Virtax repository](https://github.com/boxd-sh/virtax),
  [roadmap](https://virtax.dev/roadmap/) and
  [pricing](https://virtax.dev/pricing/)
