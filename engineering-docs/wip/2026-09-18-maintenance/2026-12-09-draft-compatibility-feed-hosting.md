# Where the compatibility feed is published

**Draft, 2026-12-09.** Not ruled, not reviewed. Written by Claude Code (Claude Fable 5.2) at the owner's direction, as the starting point of a design session in a fresh conversation. It states what the records and the code say today and what is open. Every "Open" item is a question for the owner, not a proposal that was accepted.

A session that continues this note reads first: this file; `devcapsule-src/devcapsule/component_status.py`; `.github/workflows/component-status.yml`; `.github/workflows/website.yml`; `docs/updates/component-freshness.md`; and *Status feed fallbacks* in [`CURRENT-STATUS.md`](CURRENT-STATUS.md) (search `status-feed-fallbacks`).

## The problem

Every launcher since PR #3 reads its compatibility feed from

    https://devcapsule.mycodespace.ai/status/compatibility-v1.json

The path has never existed. It returned HTTP 404 on 2026-11-17 and on 2026-12-05. It was not probed on 2026-12-09. The release record of 0.3.1 lists "compatibility-feed hosting" as an open ruling since the cut of 2026-11-07.

## What the feed is

- A JSON file of maintainer advisories, contract `v1`, at most one megabyte. `component_status.py` owns the contract.
- `devcapsule project versions check` matches it locally against the adapter ID, the launcher version and the platform. A match tells the user that a component's update check is broken in their launcher and names the release that fixes it, or links an issue and a workaround.
- It is advisory text only. It cannot change an endpoint, install code, alter a selection or certify a component. The launcher sends no project data to fetch it.
- The workflow `component-status.yml` generates it daily at 06:23 UTC, and on a push to `main` that touches `component-status/**`. It reads `component-status/policy-v1.json`, probes the vendors, and pushes the result to the branch `component-status` of this repository.

## What a launcher does today

Three sources answer in turn, and the report names the one that did:

1. The published feed: one fetch per check, eight-second timeout, one-megabyte bound. A good fetch is kept in the cache home.
2. The cached feed, `~/.cache/devcapsule/compatibility-v1.json`, valid three days from its generation.
3. The snapshot that `scripts/build-pex.sh` packages as `devcapsule/_compatibility-v1.json`, generated with `--without-probes`. Its advisories apply within their own review windows.

`DEVCAPSULE_STATUS_URL` replaces the address for every check, and `project versions check --status-url URL` for one.

With the path missing, every 0.3.1 launcher fails the fetch and answers from its snapshot. No launch is blocked. The cost: an advisory written after a release does not reach the users of that release, which is the purpose of the feed.

## Why the website does not serve it yet

The production website is a promoted candidate that `deploy-pages` deploys whole. A file refreshed daily cannot ride on it without a change to how the site is published.

## The two ways named on 2026-11-05

1. **Same domain.** `component-status.yml` pushes the feed into the website repository. That repository's publish workflow redeploys production on such a push, daily. `FEED_URL` stays as it is.
2. **Subdomain.** `status.devcapsule.mycodespace.ai`, served by a small Pages repository that the workflow pushes to. The website's publication is untouched. `FEED_URL` changes in the launcher, so launchers released before the change keep asking the old path.

## Open

1. Which of the two ways, or a third. A third that the records do not weigh: the website serves a redirect from the present path to the feed's real home, which would keep `FEED_URL` and leave the daily file outside the site's deployment. Not checked: whether the site's host can serve such a redirect.
2. Whether 0.3.1 ships before the feed is published. The author's view: it can, with the snapshot, if `notes.md` says that the live feed is not yet published. The executable does not change either way under the first way; under the second it does.
3. Launchers already shipped, 0.3.0 included, read the feed from the `component-status` branch of the earlier repository, `ccozianu/devcapsule`. Either that branch is kept current for a time, or 0.3.0 users update once by hand. Open since the repository's move.
4. What credential lets `component-status.yml` push to another repository, and who holds it.
5. Whether a redeploy of production once a day, triggered by a machine, fits the website's candidate-and-promotion rule, or needs an exception recorded in `WORKFLOW-LOCAL.md`.
6. How the publication is verified: a check after each push that the public address returns the feed just generated, and what happens when it does not.
7. Caching at the host: the feed is valid three days, so a stale edge copy of some hours is harmless. State the bound.

## Not checked while writing this draft

- The present state of the address, of the DNS record and of the Pages configuration.
- Where the website repository lives and how `website.yml` promotes a candidate. The earlier records speak of a `website` gitlink in this repository.
- Whether the `component-status` branch of this repository is current today.

## What the finished note should contain

The chosen home and why; the exact change to `component-status.yml` and, if any, to `FEED_URL`; the transition for launchers already released; the verification after each publication; what the 0.3.1 notes say; and the tests, by tier, that prove the launcher's side.
