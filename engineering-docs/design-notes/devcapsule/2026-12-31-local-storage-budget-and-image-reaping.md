# Local storage budget and the reaping of capsule images

Status: design ruled by the owner on 2026-12-31; see
[The owner's rulings](#the-owners-rulings). Nothing here is implemented.
`component-upgrades` builds it. Written by Claude Code, Claude Fable 5.2,
at the owner's request.

The owner's direction, in two sentences: DevCapsule gets a default maximum
of local storage, after which the launcher removes the least recently used
images to make room for a new build. It never removes an image that is
current for a checkout, and it keeps the rollback promises.

## The decision in one picture

```dot
digraph reap {
  rankdir=TB; node [shape=box];
  build [label="A build is about to start"];
  measure [label="Measure the images that\nthis home recorded"];
  under [label="Under the budget,\nwith room for the build?", shape=diamond];
  roots [label="Compute the protected set:\nin use, current, trial,\nrollback"];
  cand [label="Candidates = recorded images\nnot in the protected set,\noldest use first"];
  any [label="A candidate remains?", shape=diamond];
  rm [label="Remove one image\n(never forced)"];
  warn [label="Warn: the protected images\nalone exceed the budget.\nBuild anyway."];
  go [label="Build"];
  build -> measure -> under;
  under -> go [label="yes"];
  under -> roots [label="no"];
  roots -> cand -> any;
  any -> rm [label="yes"];
  rm -> under;
  any -> warn [label="no"];
  warn -> go;
}
```

## The problem, measured

The numbers are from the dogfood host on 2026-12-31. Its disk holds 2.6 TB.

| Consumer | Count | Size | Who removes it today |
|---|---|---|---|
| Capsule images (`devcapsule-local-<ide>:<hash>`) | 56 | 189 GB unique, 463 GB as listed | Nobody |
| Other images, base images included | 13 | 33 GB | Nobody |
| Docker build cache | 1,986 entries | 251.5 GB | Docker's own collector |
| DevCapsule download cache (`artifacts/`) | | 16 GB | Nobody |
| DevCapsule unpacked trees (`unpacked/`) | | 32 GB | Nobody |

The launcher already knows about the first row. After each build it prints
"Prior pycharm formation images remain (92.9 GB total)" and
"DevCapsule does not reap superseded canonical images yet."
`_report_prior_formations` in `materialization.py` calls the removal "an
open owner decision". The
[image layers note](../../implementation-notes/devcapsule/2026-10-06-image-layers-local-cache-and-composition.md)
lists reaping as work not done.

### Why the images multiply

The name of a capsule image is a digest of its formation descriptor. The
descriptor holds the base image, every component artifact, the recipe and
the SHA-256 of the launcher's runtime executable. A new image thus appears
when any of these changes:

- a component version, for example in an upgrade trial;
- the base image;
- the launcher itself. Each launcher release, and each development build,
  makes a new image for every checkout at its next launch.

The third cause is the largest on a development host. It also matters for
rollback; see [Rollback](#rollback-promises).

## Goals

1. The storage that DevCapsule uses on a host has a stated limit.
2. No image that a checkout needs for its next ordinary launch is removed.
3. A rollback that works before a removal works after it.
4. DevCapsule removes only what it can prove is its own.
5. The user reads what was removed, why, and how to change the limit.

Not goals: the user's other Docker images; state slots and personal data;
the launcher's own installation; a guarantee that an old version can be
downloaded again from its vendor.

## Terms

- **Capsule image.** An image with the labels `devcapsule.image.managed=true`
  and the materialized kind, named `devcapsule-local-<component>:<hash>`.
- **Home.** One DevCapsule configuration home. It holds the checkout
  records under `projects/` and the version-set state under `version-sets/`.
- **Recorded image.** A capsule image that this home built or launched, as
  written in the home's usage record (new, see below).
- **Protected image.** A recorded image that a rule below forbids removing.
- **Candidate.** A recorded image that is not protected.

## Which images are protected

An image is protected when one or more of these rules hold. The collector
computes the rules for every checkout of the home, not only for the one
that is launching.

| Rule | Protected image | Source of the fact |
|---|---|---|
| P1. In use | Any image that a container refers to, running or stopped | `docker ps -a` |
| P2. Current | The image of each checkout's selected version set, the one the next ordinary `project run` uses | The checkout record, its `version-set` table |
| P3. Trial | While a trial is open: the image of the trial and the image of the committed set | The same table (`trial.id`, `trial.committed`) |
| P4. Rollback | The image of each known-good version set that a rollback can still select without `--reacquire`, within the depth of [Rollback](#rollback-promises) | `version-sets/<checkout>/known-good/*.toml` |
| P5. Base | Every base image that a protected capsule image was built from | The base reference in each protected set |
| P6. Unrecorded | Any image that the home's usage record does not list, after the one adoption of [The usage record](#the-usage-record) | The usage record |

P3 protects both sides of a trial because `discard-trial`, and a session
that ends with a nonzero status, return the checkout to the committed set
without a question
([D-0020](../../decisions/product/d-0020-checkout-upgrade-trials.md)).
The next launch must not start with a rebuild that the user did not ask for.

P6 is the safety rule for a shared Docker daemon. Two homes can use one
daemon: two users of one machine, or a capsule that starts peer capsules
through the host socket, as the dogfood capsule does. A collector cannot see
the checkouts of another home. Without a record it cannot know that an image
is not another home's current image. It therefore does not touch such an
image in automatic mode. The owner's ruling makes one exception: the
adoption of the images that exist when the feature first runs.

### Rollback promises

[R-UPGRADE-001](../../requirements/product/r-upgrade-001-component-version-sets.md)
says: "Exact recovery resources are retained; missing resources are
explained without destroying the current choice." The code keeps that
promise in two ways, and the collector must know both.

1. **Retained downloads.** `version_sets._retain` copies the exact artifacts
   of a selected set into the checkout's state directory, "outside
   reclaimable cache". It copies only what the cache still holds
   (`acquire=False`). Its comment says: "A retained canonical environment is
   also a recovery resource."
2. **The image.** When a download is not retained, `rollback` accepts the
   exact capsule image in its place. It computes the image name from the
   known-good lock and from the runtime digest of the launcher that runs
   now, and it verifies that image.

Two consequences follow.

- **An image can be the only recovery resource.** If a download was not in
  the cache when the set was recorded, only the image makes a rollback
  without `--reacquire` possible. Removing that image breaks the promise.
- **An image from another launcher build never serves a rollback.** The
  name that `rollback` looks for contains the runtime digest of the current
  launcher. After a launcher upgrade, the images of older known-good sets
  have other names. A rollback then already needs the retained downloads,
  with or without a collector.

The proposed rule for P4:

- A known-good set is **ready by downloads** when every artifact of its lock
  is present and verified in the checkout's retained directory, and its base
  image is present or can be pulled by digest from the DevCapsule channel.
- A known-good set is **ready by image** when the capsule image with the
  current launcher's runtime digest exists.
- The collector protects the image of a set that is ready by image and not
  ready by downloads. Before it removes the image of any other known-good
  set, it tries to make the set ready by downloads from the cache. If it
  cannot, the image stays protected.
- **Depth.** The promise applies to the newest 3 known-good sets of each
  checkout: the current set and two
  predecessors. Older entries stay in the history. Their images and their
  retained downloads become candidates.
- `devcapsule project versions history` shows the state of each entry:
  ready, ready by downloads, or needs `--reacquire`. The launcher says the
  same when it removes the last resource of an entry beyond the depth.

A bounded depth is a change to the requirement. Today the promise has no
limit, so the storage has none. The owner ruled for the bound of 3; see
[The owner's rulings](#the-owners-rulings).

## The usage record

Docker stores when an image was created. It does not store when an image
was last used. The launcher must record that itself.

- **Where.** One file in the home's state, for example
  `images/usage.toml`, written with the atomic writer and under the lock
  that serializes builds.
- **When.** At the end of each successful build or prepare, and at each
  launch that reuses an image.
- **What.** For each image: the image ID, the canonical name, the component,
  the runtime digest, the time of first record, the time of last use, and
  the identities of the checkouts that used it.
- **Repair.** An entry whose image no longer exists is dropped. An image
  that changed its ID under the same name gets a new entry.

**Adoption, once.** Images that exist before this feature have no entry.
At the first run in a home, the launcher records every capsule image that
the daemon holds, with the creation time of the image as its time of last
use. These images are then ordinary candidates, oldest first. The record
keeps a mark that the adoption is done; it never repeats.

The cost of adoption is on a shared daemon: an adopted image can be the
current image of another home, which then rebuilds it at its next launch.
The loss is time and never data. The first question to the user, below,
names this before any removal. An image that appears later and that this
home did not build or launch stays unrecorded, and P6 protects it.

## The budget

- **What is counted.** The unique size of the recorded capsule images, as
  `docker system df -v` reports it, plus the size of each base image that
  they use, counted once, plus the two cache directories of DevCapsule,
  `artifacts/` and `unpacked/`. The retained downloads in checkout state
  are counted too. Docker's build cache is not counted. The "size" column of `docker images` counts
  shared layers again for every image; on the measured host it gives 463 GB
  where the unique size is 189 GB.
- **Default.** 5 % of the capacity of the filesystem that holds Docker's
  data, and not less than 40 GB. On a 256 GB laptop 5 % is 12.8 GB, which
  is about one PyCharm capsule image; such a limit would remove the image at
  each change of IDE. The floor gives room for about three images.
- **Where the capacity comes from.** `docker info` gives `DockerRootDir`.
  When the daemon is local and the launcher can read that directory, the
  launcher takes the capacity of its filesystem. With Docker Desktop, WSL 2
  or a remote daemon the directory is inside a virtual disk that the
  launcher cannot measure. The budget is then the floor.
- **Setting.** One value for the home, next to the memory and CPU defaults
  that `devcapsule home default` sets today, for example
  `devcapsule home default image-budget 80GB`. It accepts a size, a
  percentage, or `unlimited`. `unlimited` gives today's behaviour.
- **Free space.** The budget is a limit on DevCapsule, not a promise that
  the disk has room. A build that fails because the disk is full keeps its
  present message.

## When the collector runs

- **Before a build**, when the recorded images plus the estimate for the new
  image exceed the budget. The estimate is the size of the nearest existing
  image of the same component. A launch that needs no build removes nothing.
- **On request.** `devcapsule images reap` runs the same algorithm.
  `--dry-run` prints the plan. `--include-unrecorded` also considers capsule
  images that appeared after the adoption without a usage entry, after it
  lists them and asks.

### The question at the first removal

The first time an interactive launch must remove something, the launcher
asks once. It shows the budget, the plan, and the note on a shared daemon.

| Answer | Effect |
|---|---|
| Yes, now and from now on (default, Enter) | Remove now. Later removals happen without a question and are reported. |
| Yes, and ask me every time | Remove now. Each later removal asks in an interactive launch. |
| No | Remove nothing now and build. The question returns at the next launch that is over the budget. |

The answer is a setting of the home, next to the budget, and the user can
change it there.

A launch without a terminal cannot ask. Before any answer exists, and under
"ask me every time", it removes nothing, warns with the numbers, and
builds. This paragraph is the author's reading; the owner ruled on the
interactive case only.

## The algorithm

1. Take the exclusive lock that materialization already uses for a build
   (`_exclusive_lock` in `materialization.py`).
2. Read the usage record and repair it against `docker image ls`.
3. Compute the protected set, rules P1 to P6, for all checkouts of the home.
   A checkout record that cannot be read makes all images of its component
   protected for this run, with a warning.
4. Order the candidates by time of last use, oldest first.
5. Remove candidates one by one with `docker image rm`, without `--force`,
   until the total is under the budget with room for the estimate. A refusal
   by Docker marks the image as in use and the collector goes on.
6. If no candidate remains and the total is over the budget, warn once with
   the numbers and the three ways out: raise the budget, commit or discard
   open trials, remove a checkout that is no longer used. Then build.
7. Print one line for each removed image: its name, its size, when it was
   last used and by which checkout.

A removed image is not a loss of work. The launcher builds it again from
the retained or cached downloads when a checkout selects that version set.

## The other consumers

The owner's direction names images. The measurement shows that images are
less than half of the storage. The treatment of each of the others:

- **Docker build cache (251.5 GB).** Docker removes old entries by itself.
  The measured size is close to 10 % of the disk, which is the default
  limit of the build service as far as this note could establish; confirm
  it before relying on it. The cache belongs to the builder that all Docker
  builds of the user share, so DevCapsule must not prune it without a
  filter. First slice: report its size in `devcapsule images list` and name
  `docker builder prune` in the cleanup guide. A builder of its own for
  DevCapsule, with its own limit, is a later decision because it changes
  how images are loaded.
- **Unpacked trees (`unpacked/`, 32 GB).** Each tree is derived from one
  verified download. All of them are candidates under the same budget and
  in the same order as the images. The usage record holds their last use.
- **Download cache (`artifacts/`, 16 GB).** Under the same budget. A
  download is a candidate unless a protected set needs it and the
  checkout's retained directory does not hold it. The retained copies in checkout state follow the depth rule.
- **Duplicate bytes.** `_retain` copies a download from the cache into the
  checkout state. The same file then exists twice. A hard link would halve
  that, but the
  [hard-linked cache defect](../../bugs/devcapsule/2026-12-22-codex-trial-hardlinked-cache.md)
  shows the risk. Keep the copy until that risk has a test.

## What the user sees

Before a build that removes images:

```text
DevCapsule storage: 96.4 GB used, budget 80.0 GB.
Removed devcapsule-local-pycharm:8f3fc062f4e7 (11.5 GB, last used 10 days ago by /home/you/projects/shop).
Removed devcapsule-local-eclipse:dc56faa004b5 (9.7 GB, last used 10 days ago by /home/you/projects/batch).
Storage is now 75.2 GB. A removed image is rebuilt when a checkout needs it.
Change the budget: devcapsule home default image-budget SIZE
```

When nothing can be removed:

```text
DevCapsule storage: 96.4 GB used, budget 80.0 GB. Every image is in use,
current for a checkout, part of an open trial, or kept for rollback.
Nothing was removed. To make room: raise the budget, commit or discard open
trials (devcapsule project versions), or remove unused checkouts.
```

The user guide for cleanup and the page on what persists describe the
budget, the protected set and the depth of rollback.

## Failure and safety

- **Two launches at once.** The build lock serializes the collector. A
  launch that reuses an image updates the usage record under the same lock,
  so the collector cannot remove an image between a launch's check and its
  `docker run`. The window between that check and the container's creation
  must be covered: the launch holds the lock until the container exists.
- **A crash during removal.** Each removal is one Docker operation. The
  usage record is repaired at the next run.
- **A stale checkout record.** A checkout whose directory no longer exists
  still protects its images. `devcapsule project list` lists the checkout
  records of the home. The warning of step 6 points there. The collector does not
  decide that a checkout is dead.
- **Another home on the same daemon.** P6 covers images that this home did
  not record. An image that both homes recorded, or that this home adopted,
  is protected only by this home's rules. The other home rebuilds it at its next launch. This is a
  cost in time and never in data.
- **A second launcher version in one home.** The images of the other
  version have another runtime digest. They are recorded and can be current
  for a checkout only through P2 as the other launcher wrote it. The
  collector must compute P2 from the image that the checkout last launched,
  as the usage record holds it, and not from the name that its own runtime
  digest gives.

## The owner's rulings

Ruled on 2026-12-31. Each row names the alternative that was not taken.

| # | Question | Ruling | Not taken |
|---|---|---|---|
| 1 | Default budget | 5 % of the filesystem that holds Docker's data, and not less than 40 GB | No floor; 10 %; a fixed size |
| 2 | Rollback depth | The newest 3 known-good sets of each checkout stay ready. Older entries stay in the history and can need `--reacquire`. R-UPGRADE-001 changes with the slice that implements this. | Unbounded; 2 sets; a bound by age |
| 3 | Images that exist before the feature | Adopted at the first run, with the creation time as the time of last use | An explicit command only |
| 4 | Question before removal | Ask at the first removal. The default answer accepts that removal and all later ones. The user can answer "ask me every time" instead. | No question; a question each time by default |
| 5 | Scope of the first work | Images and the two cache directories under one budget | Images only |
| 6 | Docker build cache | Report its size and name `docker builder prune` in the cleanup guide. DevCapsule does not prune it. | A builder of its own; a filtered prune |
| 7 | Workstream | `component-upgrades` | `maintenance`; a new workstream |

Ruling 3 replaced the author's proposal, and ruling 4 and ruling 5 changed
it. The text above is updated to the rulings.

## Slices

Slice 1 is in work for images only; the workstream status file records
what it leaves for a later slice.

1. The usage record for images, unpacked trees and downloads, written at
   build and launch, with the one adoption. `devcapsule images list` shows
   last use, unique size, and the reason an item is protected. It also
   shows the size of Docker's build cache. No removal.
2. `devcapsule images reap`, with `--dry-run`.
3. The rollback depth: `versions history` shows the readiness of each
   entry; R-UPGRADE-001 gets the bound of 3. This comes before any
   automatic removal, because rule P4 depends on it.
4. The budget setting, the question at the first removal, and the
   automatic run before a build.
5. The user guide: cleanup, what persists, and the budget.

## What must be tested

- Each protection rule: an image under P1 to P6 survives a run that is far
  over the budget. One test for each rule, with a fake image store and real
  checkout records.
- A trial: both images survive; after `commit-trial` the old one becomes a
  candidate unless P4 holds it.
- Rollback: an entry that is ready by image only keeps its image; after its
  downloads are retained, the image becomes a candidate and a rollback
  still succeeds.
- The order: candidates leave oldest use first; an image without an entry
  is never removed in automatic mode.
- Adoption: it happens once; an image that appears afterwards without a
  record is protected.
- The question: each of the three answers; the launch without a terminal
  before an answer exists.
- Two homes on one daemon, as an integration test with Docker.
- The message when the protected set alone exceeds the budget.
- The accounting: shared layers are counted once.

## Not verified by this note

- The default limit of Docker's build cache collector. The measured size
  suggests 10 % of the disk; the note did not read Docker's configuration.
- That `docker system df -v` reports unique sizes the same way on Docker
  Desktop and on the containerd image store.
- Whether a stopped container of an earlier session still exists after a
  normal exit. P1 covers both cases.
- The size of the retained downloads in checkout state on a host with many
  checkouts. The capsule that took the measurements holds one.
