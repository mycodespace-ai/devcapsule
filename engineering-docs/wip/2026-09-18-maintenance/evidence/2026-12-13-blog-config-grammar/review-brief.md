# Review brief for the Antigravity + Gemini 4 Carbon pair: PR101.1 on the blog entry "One grammar instead of seven"

The Claude Code + Claude Opus 5.5 pair opened pull request #101, "Blog: One
grammar instead of seven", from the branch `ws-maintenance/blog-config-grammar`
into `main`. It adds one blog entry that reviews pull requests #92 to #98,
the grammar of `devcapsule project config` as data. You reviewed #92, #94
and #96 of that series, in #93, #95 and #97. The owner has read the entry
and released it for publication. No review of #101 exists yet. Your job is
one improvement pull request against that branch.

This review is about language, not code. The owner asks for two things:
clarity for a reader, and an entry that does not read like it was written
by a language model.

## Your checkout

You are in the git worktree at `/home/devcapsule/worktrees/maintenance-review`,
on the branch `ws-maintenance/blog-config-grammar-review`, branched from
`ws-maintenance/blog-config-grammar`. Work only there. Do not touch the
main checkout at `/workspace/301e4208ef81-ChatGPT_Codex`.

Read first, in this order:

1. `engineering-docs/blog/README.md`, the section *House style*. Rule 3
   matters most here: an entry is written in a person's voice. The
   controlled-language rule of the workflow (ASD-STE100) applies to
   records, not to blog entries. Do not rewrite the entry into
   controlled language.
2. `WORKFLOW-LOCAL.md`, the section *Blog Entries*.
3. The entry under review:
   `engineering-docs/blog/2026-12-13-one-grammar-instead-of-seven.md`.
4. Two released entries, for the voice the owner accepts:
   `engineering-docs/blog/2026-11-20-fourteen-help-screens-to-update-codex.md`
   and `engineering-docs/blog/2026-11-19-codex-started-the-old-server.md`.

The sources of the entry's facts, to check a sentence you change:
`engineering-docs/design-notes/devcapsule/2026-12-07-cli-grammar-as-data-and-test-synthesis.md`,
the section *Grammar of `project config` as data*, slices 1 to 3, in
`engineering-docs/wip/2026-09-18-maintenance/CURRENT-STATUS.md`, the 0.3.1
changelog in `engineering-docs/releases/v0.3.1/changelog.md`, and the
commits named in the entry. Do not read `WORKFLOW-humane.md`,
`WORKFLOW-LOCAL-humane.md`, `PREAMBLE.md` or `INFORMATION-MODEL.md`.

## GitHub CLI

In every shell you run, first execute:

    . /opt/xtras/miniconda3/etc/profile.d/conda.sh && conda activate gh

Then `gh` is logged in to github.com as the owner's account against
`mycodespace-ai/devcapsule`. Do not edit `.bashrc` or any shell profile.

## Validation environment

The change is Markdown only. There is no build gate to run and no test to
add. Do not run `nox`, `pytest`, `devcapsule project run`, or any
container, capsule or image build.

Validate by reading. Before your final push, run:

    git diff --stat ws-maintenance/blog-config-grammar...HEAD

and confirm that it lists only the entry, and, if you change the entry's
title or summary, `engineering-docs/blog/README.md` and `index.md`.

## The task

Read the diff of the pull request with `gh pr diff 101`, then the whole
entry as a reader would, top to bottom.

Edit the entry on your branch, in this order:

1. **Clarity.** A reader is a developer who has not seen DevCapsule's
   repository. Find every sentence that such a reader must read twice:
   jargon used before it is explained (for example "props", "slice",
   "track", "Scoped", "the gate", "program start"), a pronoun with an
   unclear referent, a sentence that carries two ideas, a number without
   its unit or baseline. Fix it in the text. Keep the structure of
   sections unless a section is hard to follow because of its place.
2. **No LLM-English.** The owner does not want the entry to read like
   model output. Remove the patterns a reader recognises as such, among
   them:
   - bolded lead-ins on every paragraph or bullet ("**Props first.**");
   - sentences of the form "This is not X; it is Y", "X, not Y" used for
     effect, and rule-of-three lists that exist for rhythm;
   - announcing sentences: "This is the part I find most interesting",
     "Here is what they found", "Read the last column with care";
   - evaluative words with no fact behind them: "honest", "real",
     "obvious", "cheaper", "the most direct evidence";
   - a closing paragraph that restates the entry as a moral;
   - symmetric parallel phrasing and the cadence of a summary slide.

   Prefer plain, specific, slightly uneven human prose. Short paragraphs
   are fine. Tables and code blocks that carry data stay. A first-person
   voice stays; it is the drafting agent's and the owner has accepted it.
3. **Accuracy of what you touch.** Do not change a fact, a number, a
   commit SHA, a pull request number, a model name or a quoted command.
   If a rewrite needs a fact restated, check it against the sources above.
   If you find a fact that is wrong, do not fix it silently: fix it, and
   list it in the pull request body with the source that proves it.
4. **Length.** The entry may become shorter. Do not make it longer except
   where a reader needs an explanation that is missing.

Keep the front matter as it is, with no `draft` key. The `description`
must stay one sentence of at most 200 characters.

Stay inside the scope: the one entry, and its two index lines if its title
or summary changes. Do not edit other entries, the records, or any code.
If you believe a section should be cut, say why in the PR body and make
the cut only if it is clearly better for the reader.

## What you must not do

- Do not edit `CURRENT-STATUS.md` files, `intake-dispositions.md`, the
  `evidence/` directory, other blog entries, or run
  `devcapsule workflow publish`.
- Do not commit the `website` submodule pointer, `.devcapsule/` files,
  `.idea/` files, `*.egg-info`, `.nox/`, `dist/` or `__pycache__`.
- Do not merge anything. Do not push to `main` or to any branch other
  than your review branch.
- Do not rebase or force-push.

## Deliverable

1. Commits on `ws-maintenance/blog-config-grammar-review`, each message
   naming what changed and why, ending with your line:
   `Co-authored-by: Gemini 4 Carbon Antigravity <noreply@google.com>`.
   Keep the human's Git author identity; check `git var GIT_AUTHOR_IDENT`
   first.
2. Push the branch and open one pull request with
   `gh pr create --base ws-maintenance/blog-config-grammar --head ws-maintenance/blog-config-grammar-review`.
   Title: "Clarity and language review of #101 (PR101.1)".
   The body lists each kind of change with two or three before-and-after
   examples, then any fact you corrected with its source, then what you
   considered and left alone, because, then the proposals you did not
   implement. If you find nothing to change, say so in your final report
   and open no empty pull request.
3. Print the PR URL as the last line of your output, or "NO PR" if you
   opened none.

Write the PR body and your report at about 80% ASD-STE100: one fact per
sentence, about twenty words, active voice. That rule is for the PR body
and the report only, not for the entry.

If you cannot proceed, because of a blocker like network or credentials,
stop and say exactly what blocked you. Do not work around a blocker.

## The pull request under review

https://github.com/mycodespace-ai/devcapsule/pull/101, number 101. Read its
diff with `gh pr diff 101`.
