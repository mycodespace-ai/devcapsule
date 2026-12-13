# Components: our promise to the developer, and what stands behind it

Date: 2026-12-10
Decision: product owner, in the maintenance session of 2026-12-09 and 2026-12-10.
Status: accepted as the direction for 1.0. Nothing here is implemented.

It began as a draft about where the compatibility feed is hosted. At the owner's direction it grew into what a component is and what we tell users about one, designed backward from what the developer is promised.

Who decided what: the direction is the owner's and is listed under *What the owner ruled*. The details were written by Claude Code (Claude Fable 5.2) from the conversation, on the owner's instruction of 2026-12-10 to finish the specification. They stand until the owner changes them. What neither settled is under *Open*.

Part 1 is the promise and what it takes. Part 2 is the address our own information is served from; it was ruled first and stands on its own.

## Part 1: The promise

### 1. What we promise you

This is the text a user should be able to read. Everything after it exists to make it true.

**A component is a tool that somebody else looks after for you.** You name it. We fetch it, fit it into your capsule, tell you the truth about it, and put things back if you change your mind.

1. **Name it and it is there.** Ask for "a Java IDE" or "Graphviz". You do not look for a download or read an install page.
2. **It works in a capsule, and we tried it.** Before a tool is offered, we started it in a capsule and had it do one small real thing. We tell you where and when.
3. **Your teammate gets the same thing.** The same tools at the same versions.
4. **Nothing changes behind your back.** No tool updates itself. You decide when.
5. **You get honest news about the tools you have**: a newer version exists and whether we tried it; your version has a problem; your version has a security problem; our own checker is broken. Every piece of news says who stands behind it. Old is never called dangerous. When we do not know, we say so.
6. **We take security seriously.** Every tool in our catalog has a known place where its security problems are announced, and we pass them on to you. Every image we give you or build for you comes with a list of what is inside it.
7. **Upgrading is one command, and so is going back.** A failed upgrade leaves you with the capsule that worked.
8. **You can always work.** No check, no outage and no missing network stops a launch.
9. **We learn nothing about you.** News is matched on your machine. You report a problem only when you choose to, and you see what is sent.
10. **Your team can do the same for its own tools**, and keep its own news about them.

What we do not promise:

- **That the tool itself is correct.** We check that it starts and does one small thing inside a capsule. Testing the tool is its maker's job.
- **That silence means safe.** We pass on what is announced. Nobody can pass on what is not.
- **Anything about a machine we did not try on.** A result names the kind of machine it ran on and claims nothing else.
- **Undoing what a tool did to its own settings** after you ran a newer version of it.

### 2. What the owner ruled

In the owner's words or close to them, in the order they were said.

1. A component is a piece of software that helps me develop in my codebase, that DevCapsule already knows how to install, and that works in a capsule. I only need to name it, and several things are done for me.
2. By 1.0, a developer or a team can set up their own information base on their components.
3. Installation is opinionated and simple. A tool unpacks into a directory such as `/opt/XXX` and runs from there without ceremony, the way `ORACLE_HOME` worked, or it is a single file that just works, like the launcher. No `sudo apt install`, no snaps, no installer technology.
4. Size on disk is not a design concern. We do not write a filesystem. The large images are the ones with NVIDIA's stack.
5. Each component definition carries a minimal command that shows the tool "kind of runs" and is "not obviously broken". We run it for our base and each component, in a loop or in parallel, and collect the results.
6. IDEs are special. For those we make a larger effort: an agent drives the IDE through a script in our end-to-end framework.
7. We do not promise a regression suite for anything, not even for a tiny C compiler.
8. Users can signal a problem with a component version in their capsule. A command prepares the report for GitHub. A backend process validates the reports and distributes what is validated.
9. We distribute security advisories.
10. A tool with no identifiable source of security vulnerability data is not a component in our public ecosystem. It may be one in a team's private ecosystem.
11. Our base images, and the images we build on demand in the user's environment, carry a bill of materials in the form the open-source world has standardized, so that security problems are easy to identify and we work well with the rest of the ecosystem.
12. Upgrading an environment is trivial. It has not been our strong point. With this decision we promise to have it right by 1.0.

### 3. What a component is

A component is a piece of software that helps a developer work in their codebase, that DevCapsule knows how to deliver, and that is known to work inside a capsule.

The definition holds two promises. *Delivery*: we know how to get it and put it in place. *Fit*: it works inside a capsule. Fit is the promise nobody else makes; the tool's maker only promises that it works on a plain machine.

When a developer names a component, this is done for them:

1. It is fetched from its real maker, in the build for their machine.
2. It is checked: it is the exact file that was expected.
3. They are asked once about the maker's terms, if there are any, and not again on that machine.
4. It goes into the capsule, not onto their laptop.
5. What it needs comes with it. Rider brings the .NET SDK.
6. It is wired in: on the path, able to open the project, able to find the other tools.
7. It starts with settings that suit a capsule.
8. It remembers them: login, settings and history are there tomorrow.
9. It gets only the secrets they hand it and reaches only what they allowed.
10. Its exact version is written down, so a teammate gets the same thing.
11. They get honest news about it.
12. They can change their mind: a newer version, the one that worked before, or no tool and no mess.

Items 1 to 5 are delivery, 6 to 9 are fit, 10 to 12 keep both true over time.

A developer sees three kinds, because they matter differently:

- **The thing I work in**: the IDE. If it is broken, the day is over.
- **My helpers**: the coding agents. They hold an account and change every few days.
- **My tools**: compilers, clients, Graphviz. Present and boring.

Something that needs a running service or root, such as a database server to test against, is not a component under this specification.

### 4. The rules a component follows

**The installation rule.**

> A component is one directory or one file. It is unpacked, never installed. It runs from where it was put. It brings what it needs inside its own directory, and otherwise relies only on the base and on the components it names. It keeps its state in the places it declared. It does not change itself.

What follows from it:

- **It brings its own libraries.** The base supplies a small fixed floor: the C library and the graphics stack, which must match the machine. The cost is known and accepted: a fix to a bundled library needs a new version of every tool that carries it. That is why the news in section 6 is a duty.
- **It does not update itself.** Self-update is switched off.
- **Its directory is not written to.** Settings and logins go where the component declared.
- **It does not depend on what was put in before it.** Storage can then share and deduplicate with tools that already exist.
- **It can be described as data**: the file, its checksum, where it unpacks, what points at it, its check command. No code. This is what lets a team add its own.

**To be in our public catalog, a component has all of these:**

1. It follows the installation rule.
2. It has a check command (section 5).
3. It names its source of security vulnerability data: the place where its maker, or a public database, announces security problems by version. No source, no place in the public catalog.
4. It has an entry for the bill of materials (section 8).
5. Its maker's terms are known, and the developer is asked when they apply.

A team's private component needs the first two. Without a security source it is still allowed, and the news about it says that the team, not DevCapsule, stands behind it.

**Three components break the installation rule today.** `xfce4-terminal` and Eclipse's native libraries arrive as pinned system packages; they are rebuilt as directories we serve, as Graphviz is. The PostgreSQL client stays in the base and is reported as part of the base.

### 5. What "we tried it" means

Each component definition carries a check command. Our lab runs it for the base and for each component, every day and for every new version, and records the result. The same command runs on the developer's machine after the tool is unpacked, which is the only test in their real environment.

1. **The check does the smallest thing that uses the parts most likely to be broken, and it compares an answer.** A clean exit is not enough. For Python, not `--version` but:

       python -c "import ssl, sqlite3, zlib, ctypes; print(1+1)"
       python -m venv /tmp/try && /tmp/try/bin/python -c "print('ok')"

   For a compiler, build and run hello-world. For Graphviz, render a two-node diagram. For an agent, start it and read its help; without an account that is as far as a machine can go.
2. **Two levels, named plainly**: *it starts*, and *it did one real thing*. A result says which.
3. **Three outcomes**: worked, failed, could not try. A maker's server being down is "could not try" and is never counted as either of the others.
4. **Every result says where it ran**: the base, the kind of machine, the launcher version, the day.
5. **A failure is published loudly and a pass modestly.** A failure is a fact. A pass means "not obviously broken". There is no green badge.
6. **Each component is tried with the components it names.** Trouble between unrelated components is a bug in the installation rule.
7. **For IDEs an agent drives the IDE through a script.** The checkpoints are fixed and the agent only finds its way: a window appeared, the project tree shows the file, running the program printed hello. Each run keeps a screenshot or a recording. An agent that gets lost is "could not try", not "failed".
8. **No regression suites**, for anything.

### 6. The news we publish

A developer is shown only what matches the tools they have. The first two rows are one piece of news with two voices:

| News | Who stands behind it |
|---|---|
| There is a newer version | the tool's maker |
| ...and it worked, or failed, in our lab | our lab, with where and when |
| Your version misbehaves in a capsule, and what to do | a maintainer who reproduced it |
| Your version has a security problem, or its maker stopped supporting it | the maker or the public database named as the component's source |
| Our own checker is broken, and which launcher fixes it | a maintainer |

Rules for all of it:

- **Matching happens on the developer's machine.** Each item names what it is about: a component and version, a base, or a launcher version. Nothing about the developer is sent.
- **Every item names who stands behind it and when it was said.**
- **Age is never a warning.** Not knowing is said as not knowing.
- **Every warning expires** unless a person reviews it, as advisories do now within 90 days.
- **The file is a public contract**: documented, versioned, stable, readable by old launchers. Other people will write such files.
- **The launcher reads a list of information bases**, ours first, then any the project names.
- **Our file is fresh within 48 hours**, measured from outside, as `R-UPGRADE-002` already requires for 1.0.
- **News that names software to fetch is signed.** See section 9.

Today we publish only the last kind of news, an advisory must link to an issue in the DevCapsule repository, and the launcher reads one address.

### 7. Reports from users

1. A command prepares a report for GitHub. The developer sees exactly what it contains and sends it themselves. Nothing is ever reported automatically.
2. The core of a report is the check's result on their machine: which tool, which version, which base, which kind of machine, what happened.
3. A report is visible at once as an issue. A backend process validates reports, and a report becomes published news only when the problem has been reproduced. Reports nobody reproduced are not published, not even as a count.
4. A problem that is the maker's own bug is still published when it bites people in capsules, with the maker's link and a plain statement of whose bug it is.
5. A problem the check missed improves the check. That is how checks grow where the real problems are.
6. A team points the same command at its own tracker.

### 8. Security and the bill of materials

1. **Every public component names its security source** (section 4). Our lab reads those sources daily and publishes what applies, by component and exact version.
2. **We pass on; we do not judge.** The promise is to relay what the named source says about the version the developer has, within 48 hours of our lab seeing it. Silence does not mean safe.
3. **Every image has a bill of materials.** The base images we publish carry one. An image built on the developer's machine gets one made from the base's list and the entry of each component in it. It is put together from what we already know, not by scanning afterward, so the same inputs give the same list.
4. **The bill of materials uses an open standard** and names each part the way public vulnerability databases do, so that the developer's own scanners and their company's can read it.
5. **For what we build, we are the maker.** The base image, Graphviz and every tool we repack carry libraries we chose. Their bills of materials list those libraries, and their advisories are ours to publish.
6. **A security notice arrives with a way to act on it**: the upgrade of section 9.

### 9. Upgrading

1. One command takes a newer version of a tool. One command goes back to the set that worked.
2. The new version is unpacked beside the old one, its check runs, and only then is it used. A failed upgrade leaves the working capsule as it was.
3. Three things upgrade, the same way: the launcher, the base, a component.
4. Upgrading is our own product, so here we test in earnest: the lab upgrades from each recent release to the current one.
5. Not promised: undoing what a tool did to its own settings when the newer version ran. `R-UPGRADE-001` already says so.

What this requires: to upgrade a tool on the day of a security notice, the launcher needs the new version's address and checksum without waiting for a launcher release. The published file then names software to fetch. Such a file is signed, and the launcher refuses one it cannot verify. Today only Codex can be upgraded without a new launcher. The signed file is the largest piece of work this decision creates, and it is not designed here.

### 10. Teams

By 1.0 a developer or a team can:

1. Describe their own tool as data, under the installation rule, with a check command.
2. Publish their own news about their tools, in the same format as ours, at their own address.
3. Name that address in the project's shared configuration. Each developer agrees once to listen to it.
4. Send reports to their own tracker.

Their news is always shown as theirs.

### 11. Where we stand today

| Promise | Today |
|---|---|
| Name it and it is there | Holds for the 14 components of the catalog. |
| Unpacked, never installed | Holds for most. Three use system packages. |
| We tried it | IDEs have a smoke harness; the catalog is checked by hand at each sweep. No check command in the definition, no daily lab, no published results, no ARM machine. |
| Same for your teammate | Holds, through the lock. |
| Nothing changes behind your back | Holds. |
| News: newer version | Shown by the developer's own launcher. Not published. |
| News: misbehaves in a capsule | Cannot be expressed. |
| News: security | Only what the developer's own launcher reads from the maker. Nothing is relayed. No component names a security source. |
| News: our checker is broken | Designed and built. The address has never answered a 0.3.1 launcher (Part 2). |
| Bill of materials | None. |
| Upgrade in one command | Codex only. Every other new version arrives inside a new launcher. |
| Always able to work | Holds. |
| We learn nothing about you | Holds. No report command exists. |
| Teams | Not started. A component is code inside the launcher. |

### 12. What happens next

Nothing in Part 1 enters 0.3.1. Two things must not get in its way: the published file's format does not assume DevCapsule is its only author, and the launcher's wording does not assume one source.

1. A decision record under `engineering-docs/decisions/product/`, since this crosses subprojects and changes accepted requirements (topic 12.7 of `WORKFLOW.md`). It changes `R-UPGRADE-001` and `R-UPGRADE-002` and creates requirements for the installation rule, the check, the security source and the bill of materials.
2. An audit of the 14 components against section 4: which follow the installation rule, and what each one's security source is. A component with no source leaves the public catalog before 1.0.
3. The promise of section 1 goes into the user documentation when the first piece of it ships, not before.
4. `project-management` sequences the work; this decision is sent there by mail.

### 13. Open

1. **The signed file that names software to fetch**: who signs, where the key lives, how a launcher learns to trust a team's key.
2. **Whether our lab may fetch and run, every day, the tools whose terms are accepted by the person who downloads them**: VS Code, Claude Code, Antigravity. To be read in each maker's terms, not assumed.
3. **Which open standard the bill of materials uses.** SPDX and CycloneDX are the two. Docker's build tooling can attach one to an image; check which it emits before choosing.
4. **An ARM machine for the lab.** Without one, no result can be published for half the machines we support.
5. **Who validates reports.** The backend can sort and reproduce; a person decides what is published. With one maintainer this is the bottleneck.

## Part 2: The address our own information is served from

Status: the four rulings under *Decision on the address* are the owner's, of 2026-12-09 and 2026-12-10. The mechanism is the author's proposal and waits for the owner's confirmation, because it needs the owner's hands. This part closes the ruling "compatibility-feed hosting" that the release record of 0.3.1 has listed as open since the cut of 2026-11-07, and keeps the ruling of 2026-11-05 that the feed is read from the website's domain (*The compatibility feed* in [`CURRENT-STATUS.md`](CURRENT-STATUS.md)). "The feed" below is the file we publish today, which carries only the last kind of news in section 6.

### The problem

Every 0.3.1 candidate reads its compatibility feed from

    https://devcapsule.mycodespace.ai/status/compatibility-v1.json

The path has never existed. It returned HTTP 404 on 2026-11-17, on 2026-12-05 and on 2026-12-09. With the path missing, a 0.3.1 launcher fails the fetch and answers from its cache, then from its built-in snapshot. No launch is blocked. The cost: an advisory written after a release does not reach the users of that release, which is the purpose of the feed.

The production website is a promoted candidate that `deploy-pages` deploys whole, by the owner's dispatch only. A file refreshed daily cannot ride on it without a change to how the site is published.

### What the feed is, and what a launcher does

- A JSON file of maintainer advisories, contract `v1`, at most one megabyte. `devcapsule-src/devcapsule/component_status.py` owns the contract. It is advisory text only: it cannot change an endpoint, install code, alter a selection or certify a component. The launcher sends no project data to fetch it.
- `.github/workflows/component-status.yml` generates it from `component-status/policy-v1.json` and pushes it, with a `README.md` status page, to the branch `component-status` of this repository.
- Three sources answer in turn, and the report names the one that did: the published feed (one fetch per check, eight-second timeout); the cached feed in `~/.cache/devcapsule/`, valid three days from its generation; the snapshot built into the launcher, whose advisories apply within their own review windows.
- `DEVCAPSULE_STATUS_URL` replaces the address for every check, and `project versions check --status-url URL` for one.

### Facts checked on 2026-12-09

1. **The address.** `https://devcapsule.mycodespace.ai/status/compatibility-v1.json` returns 404 from GitHub Pages. The site root returns 200 with `cache-control: max-age=600`.
2. **DNS.** `devcapsule.mycodespace.ai` and `test-devcapsule.mycodespace.ai` are CNAMEs to `mycodespace-ai.github.io`. `status.devcapsule.mycodespace.ai` has no record.
3. **The website's publication.** `mycodespace-ai/devcapsule-website` deploys production from `.github/workflows/publish.yml`: manual dispatch on `main`, with a candidate tag, through `scripts/candidate.mjs download` and `deploy-pages`. Nothing there runs on a schedule or on a push. The website publishes no `/status/` path of its own.
4. **This repository's feed branch is current, at irregular hours.** Its last commit is of 2026-12-08 18:47 UTC. The twelve commits before it fall between 03:04 and 23:40 UTC, about one a day, with none on 2026-12-01. The workflow's schedule says 06:23 UTC. The Actions runs were not readable from the session, so the cause is not known.
5. **Shipped launchers.** 0.3.0 reads `https://raw.githubusercontent.com/ccozianu/devcapsule/component-status/compatibility-v1.json`. That file returns 200 and was generated on 2026-12-09 at 06:43 UTC: the earlier repository's own schedule still runs, from the policy file on its `main` (revision `8edd3967`), which no longer changes.
6. **Redirects.** The launcher fetches with `urlopen`, which follows an HTTP redirect. Neither host lets the project configure one. The raw-file host serves file bytes only. GitHub's documentation of Pages describes no redirect that a site's author sets, only the ones GitHub creates between an apex domain and `www`. GitHub's redirect of a moved repository applies to a rename or a transfer; `ccozianu/devcapsule` was migrated branch by branch and still exists beside `mycodespace-ai/devcapsule`, so it has none. The 0.3.1 address has never served a feed, so no launcher depends on anything there.
7. **Pages, from GitHub's documentation.** An organization site must be stored in the repository named `<organization>.github.io`, one per account. Its custom domain is used for every project site of the same account that has no custom domain of its own, at `/<repository>/`. A deploy key is an SSH key that grants access to a single repository and can be given write access. The limit of ten builds an hour is soft and does not apply to a site published by a custom Actions workflow. On a rename, Git operations on the earlier name keep working, and project site URLs are not redirected.

### Options weighed

1. **Same domain, pulled.** A scheduled workflow in the website repository re-prepares the last promoted candidate, adds the feed read from the public `component-status` branch, and deploys. `FEED_URL` stays. No credential crosses repositories. Cost: a machine redeploys production every day, which needs a recorded exception to the rule that production is an owner-promoted candidate, and the work lands in the website repository. This was the author's recommendation.
2. **Same domain, pushed.** The first way named on 2026-11-05: `component-status.yml` pushes the feed into the website repository and the push triggers the redeploy. `FEED_URL` stays. Costs: those of option 1, and a credential held in this repository.
3. **Subdomain.** `status.devcapsule.mycodespace.ai`, served by a small Pages repository. Production's deployment is untouched. Costs: a new repository and a DNS record; `FEED_URL` changes, so 0.3.1 needs another candidate; every launcher built with the present address never finds the feed.
4. **Organization site.** The website becomes the organization's Pages site, and a repository named `status` is served under the same domain at `/status/`. `FEED_URL` stays and production is not redeployed by a machine. Costs: the website repository is renamed; the organization's one site is spent on DevCapsule; every later Pages project of the organization without its own domain appears under `devcapsule.mycodespace.ai`.
5. **A redirect from the present path.** Not available on this host: fact 6.

### Decision on the address

The owner's rulings, 2026-12-09 and 2026-12-10.

1. **The feed's home is the organization site (option 4).** The website repository becomes `mycodespace-ai/mycodespace-ai.github.io` and keeps the custom domain `devcapsule.mycodespace.ai`. A repository `mycodespace-ai/status`, with Pages enabled and no custom domain, serves the feed at the address the launchers already ask. `FEED_URL` does not change, and neither does the executable.
2. **0.3.1 does not wait for the live feed.** The final ships answering from its snapshot when the address is not yet served. Its notes say that the live feed is not yet published and that the launcher reads it, without an update, once it is.
3. **0.3.0 keeps a feed at the address it asks.** A `compatibility-v1.json` stays served at `raw.githubusercontent.com/ccozianu/devcapsule/component-status/`. The owner's answer of 2026-12-09, to stop that feed and archive the earlier repository, is replaced by this one of 2026-12-10. The earlier repository is therefore not archived.
4. **No exception to the website's promotion rule is needed.** Production is still deployed only by the owner's promotion of a candidate. The feed is a second Pages site.

### Rationale

- The address is already built into every 0.3.1 candidate and written in `docs/updates/component-freshness.md`. Keeping it means rc7 needs no rebuild for this, and no launcher is left asking a path that will never answer.
- The website's candidate-and-promotion rule stays whole. Options 1 and 2 would have had a machine deploy production daily.
- A feed that 0.3.0 can still read costs nothing new: the earlier repository already produces it each day (fact 5). Stopping it would have left 0.3.0 reporting a stale feed within three days.
- The costs accepted with option 4 are the rename and the side effect on later Pages projects, stated under *Consequences*.

### Proposed mechanism

The author's proposal, for the owner to confirm or change. Items 2 and 3 need the owner's hands.

1. **Publication is a push from `component-status.yml`.** After the existing push to this repository's `component-status` branch, the same commit is pushed to `main` of `mycodespace-ai/status`. The published tree gains an empty `.nojekyll` so that Pages serves the files as they are. Pages of `status` publishes from the branch `main`, at the root. The `component-status` branch stays: `STATUS_PAGE` links to it.
   - Weighed and not proposed: a scheduled workflow in `status` that pulls the public feed. It needs no credential, but it adds a second schedule that can drift from the generator, and GitHub's documentation says a public repository's scheduled workflows are disabled after 60 days without repository activity. That sentence was read from a summary of the page, not from the page; confirm it before relying on it.
2. **The credential is a deploy key of `mycodespace-ai/status` with write access**, the narrowest GitHub offers: one repository, nothing else. Its private half is the Actions secret `STATUS_DEPLOY_KEY` of `mycodespace-ai/devcapsule`. The owner creates both halves and holds them. Record the key's existence, not its value, as external state (topic 12.9 of `WORKFLOW.md`).
3. **The rename is the owner's, in this order,** so that production is dark for as short a time as possible:
   1. Create `mycodespace-ai/status`, add the deploy key, enable Pages from `main`. Until the rename it answers at `mycodespace-ai.github.io/status/`, which shows the feed is served before anything else moves.
   2. Rename `devcapsule-website` to `mycodespace-ai.github.io`.
   3. At once, open its Pages settings and confirm the custom domain and *Enforce HTTPS*. On 2026-11-05 this setting disappeared and production answered 404. GitHub's documentation does not say whether it survives a rename.
   4. Check `https://devcapsule.mycodespace.ai/` and `https://devcapsule.mycodespace.ai/status/compatibility-v1.json`.
4. **Verification after each publication.** The last step of the job asks the public address, with a query string that defeats the edge cache, until `generated_at` equals the feed just generated, for at most fifteen minutes. If it never does, the job fails and GitHub mails the owner. Launchers lose nothing in the meantime: they answer from the cache or the snapshot.
5. **Caching bound.** Pages sends `max-age=600`. A launcher may read a feed ten minutes old. The feed is valid three days, so this is harmless and needs no setting.
6. **The feed for 0.3.0 stays as it runs today.** The earlier repository's schedule refreshes it from the policy on its own `main`. No advisory is copied there as a routine; one that concerns 0.3.0 is added to that policy file by hand. If the owner wants every advisory mirrored, that is a second push in item 1 and a second deploy key.
7. **The path `/status/` belongs to the feed.** The website publishes nothing under it. GitHub's documentation does not say which site wins when both have the path, so a test in the website repository refuses a build that produces `_site/status/`.

### Consequences

- **Changes in this repository** (`maintenance`): the push, the `.nojekyll` and the verification step in `component-status.yml`; the website's repository name in `tests.yml` and twice in `website.yml`; `docs/updates/component-freshness.md`, whose last table row says no watchdog exists, gains the verification; the notes of 0.3.1 gain the sentence of ruling 2.
- **Changes in the website repository** (`website` workstream, by mail under topic 8.1 of `WORKFLOW.md`): its name in `README.md`, `PUBLISHING.md`, `WORKFLOW-LOCAL.md` and its status file; the test of item 7. `scripts/candidate.mjs` names this repository, not the website, and does not change for the rename.
- **Every checkout of the website** repoints its remote by hand. Git follows the earlier name, but the records should not rely on it.
- **Later Pages projects** of the organization without a custom domain appear at `devcapsule.mycodespace.ai/<repository>/`. `mycodespace-ai/devcapsule` is not affected: it carries the test domain.
- **An organization-wide site** at another address is no longer possible as a Pages organization site while this arrangement stands.
- **`ccozianu/devcapsule` stays unarchived** and its schedule keeps running. Launchers up to 0.3.0 also look for releases there; 0.3.1 is not published there, so their users update once by hand, as the record of 2026-11-05 already says. That part of the earlier open ruling is not changed by this decision.

### Tests

Nothing changes in the launcher, so its unit tests stand as they are: `tests/unit/devcapsule/test_component_status.py` holds the address, the override, and the order fetched, cached, built in, against constructed feeds and without network.

- **Unit:** none new.
- **Integration**, in `tests/integration/test_ci_workflow.py`, where the workflows are already read as data: `component-status.yml` pushes to `status` only in the job guarded by the repository and `main` condition, and its verification step asks the address that `component_status.FEED_URL` holds.
- **After the rename, by hand and recorded in the 0.3.1 test-run record:** `devcapsule project versions check` from the accepted candidate, on a host with an empty cache home, reports the published feed as its source.

### Open on the address

1. The owner's confirmation of the mechanism: the push with a deploy key (items 1 and 2) and the order of the rename (item 3).
2. Whether advisories are mirrored to the earlier repository (item 6).
3. Why this repository's feed is generated at irregular hours and missed 2026-12-01 (fact 4). Read the workflow's runs before the publication is trusted to be daily.
4. Whether the earlier repository is ever archived, and when 0.3.0 stops being served a feed.

### Reopen the address if

- The custom domain does not survive the rename, or Pages serves the website's 404 at `/status/` in place of the project site.
- The organization needs its Pages site for something other than DevCapsule.
- The feed must change faster than the ten-minute edge cache allows.
