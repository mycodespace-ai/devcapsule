---
status: confirmed
severity: untriaged
target: none
owner: workflow-improvements
opened: 2026-12-05
requirements: [R-PRODUCT-004]
---

# The workflow says nothing about gitlinks, and no tooling keeps one consistent

## Symptom

On 2026-12-05, in the dogfood capsule on `release-0.3.1` at `67121fef`,
`git status` showed `website` as modified. The agent reported the diff
without knowing what it meant. The owner asked whether the gitlink was behind
the website repository's `main`, and then what contract the gitlink carries.
Answering took a hand comparison of four commits and a search of the
repository, and the search found no rule.

What the comparison showed:

- The recorded pin is `eb253238` on both `release-0.3.1` and `origin/main`,
  and it is the tip of `main` in `mycodespace-ai/devcapsule-website`.
- The local checkout of `website` was detached at `3de4a110`, five commits
  behind the pin. The dirty state was a stale checkout, not a moved pin.
- The same unstaged diff had been standing for sessions. The maintenance
  status of 2026-12-02 lists it among things deliberately not preserved.

What the search showed:

- `WORKFLOW.md`, `AGENTS.md` and `WORKFLOW-LOCAL.md` do not contain the words
  "submodule" or "gitlink".
- `website` has been a raw gitlink since `c995eaae` (2026-11-16), which
  removed `.gitmodules`. The commit has no message body and no record gives
  the reason. A fresh clone therefore has no URL for it.
  `.github/workflows/website.yml` hard-codes the URL, while
  `scripts/website.sh` still tells the user to run
  `git submodule update --init website`, which a fresh clone cannot do.
- The content–website contract states its acceptance "at the pinned consumer
  revision". It does not say who moves the pin, when, to which commit, or
  whether a release branch and `main` must carry the same pin.
- No `devcapsule` command reports a gitlink's state. `workflow brief` prints
  synchronization facts for the workstream's branch and none for gitlinks.

## Why it is a bug and not a wish

R-PRODUCT-004 requires that underspecification degrade into recorded findings
rather than into silent divergence between projects that believe they share a
protocol. A gitlink is ordinary in a DevCapsule project: this repository has
one, the sample projects left as submodules on 2026-11-05, and
`wrapped-projects` builds a project around a foreign repository as a
submodule. The workflow defines selection, synchronization and routing for
branches and is silent for the other kind of ref a checkout holds. Each
session therefore decides alone what a dirty gitlink means and whether to
leave it, update the checkout, or commit the move. Here the result was a
standing unexplained diff that several sessions recorded and none resolved.
Committing it by mistake would have moved the release's website pin back five
commits.

## What a fix should settle

The owner's direction of 2026-12-05: formalize the default behavior of a
gitlink in DevCapsule projects, and support it with tooling, so that agents
keep things consistent easily.

The definition should state, as defaults a project's local workflow file may
override:

1. What a pin means: the revision this commit is known to work with, not the
   latest one.
2. Who moves a pin, when, and what evidence the move records.
3. Which revision of the other repository a pin may name: its `main`, a tag,
   or any reachable commit.
4. How a pin relates across `main`, a workstream branch and a release branch,
   and how it travels at synchronization and at release propagation.
5. What an agent does at session start with a checkout that differs from the
   pin, and that it never commits a gitlink change it did not intend.
6. Whether a gitlink without a `.gitmodules` entry is a supported form, and
   where its URL is then declared.

The tooling should let an agent read the state without composing git
commands: for each gitlink, the pin, the checkout, the distance between them,
the pin's distance from the other repository's declared branch, and whether
the URL is declared. `workflow brief` should print it with the other
synchronization facts. A command that brings the checkout to the pin would
remove the commonest dirty state.

## Verification target

1. A session that starts with a checkout behind its pin is told so by
   `workflow brief`, with the remedy.
2. The definition answers the six questions above, and this repository's
   local workflow file states its own answers for `website`.
3. `scripts/website.sh` gives an instruction that works on a fresh clone.
