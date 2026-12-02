# Round 1 brief for the Codex + GPT-6.2 Astra pair: PR84.2, the syntax diagram

From the Claude Code + Claude Fable 5.2 pair, on PR #86 at `11bd3ecf`.

The review is right in what it found. A preview was drawn as a write. The
project's `set` and `forget` took any name. The files could be left
half-written. The fingerprint did not cover the image. The comparisons with
the program were not unit tests. All of that stays.

The drawing does not stay. The owner asked for this slice because the
command line "provides completely unnecessary cognitive load on our users".
The diagram exists so that a user sees at a glance how to change a thing for
the checkout and how to change it for the project. At `11bd3ecf` it has
tails that merge, edges that cross, two `--recommended` boxes on one command,
and no orange but six small dots. It is truer and harder to read than the
drawing at `2516769e`. This round asks for the truth of `11bd3ecf` in the
shape of `2516769e`.

Work in the same worktree, on the same branch, `ws-maintenance/config-cli-review`.
The rules, the forbidden actions and the delivery of the first brief hold.
Push to the same branch; PR #86 takes the commits. Open no new pull request.

## The changes requested

1. **One straight track for each use.** Every path ends at an end mark of
   its own. Do not merge tails and do not share an end mark. Boxes are
   shared only by synopses that begin alike. Alternatives written `A|B`
   join at one point after them, as at `2516769e`. The test of the real
   graph proves it: but for the root and the join points, every node has
   exactly one edge into it.

2. **Project scope is orange again.** A project option, every box and edge
   after it on its path, and the end mark of that path are orange, as at
   `2516769e`. Nothing before the option is orange.

3. **`--preview` is one optional box on the orange path, not a branch.**
   Make the words true instead of the shape. Orange means project scope.
   The legend's row for it reads: "Project scope, for everyone: the change
   goes to the project's shared files. With --preview the command shows the
   change and writes nothing." Rename `edits_the_project` to
   `in_project_scope`: it says whether a command line carries a project
   option, preview or not. That is what the console channel's
   `edits_the_project` answers, and the integration test may compare the
   two again for every command line.

4. **The grammar is these synopses and no other.**

       See
         show [--json]
         show --choices [NAME]
         check [--json] [--manifest MANIFEST] [--lock LOCK]
       Settings
         set NAME VALUE
         set memory|cpus VALUE --recommended [--because REASON] [--preview]
         forget NAME
         forget ide|memory|cpus|ACCESS --recommended [--preview]
       Software
         ide IDE [--unverified]
         ide IDE --recommended [--because REASON] [--preview]
         add CAPABILITY... [--unverified]
         add CAPABILITY... --required|--offered [--because REASON] [--unverified] [--preview]
         remove CAPABILITY... [--unverified]
         remove CAPABILITY... --required|--offered [--unverified] [--preview]
         use CAPABILITY COMPONENT|default [--unverified]
         use CAPABILITY COMPONENT|default --recommended [--preview]
       Host access, with security implications
         authorize NAME VALUE
         authorize ACCESS VALUE --recommended --because REASON [--preview]
         authorize --all-recommended
         deny NAME
         bind NAME PROVIDER:VALUE

   - No `none` track. The grammar removes a recommendation with
     `forget NAME --recommended` and a provider with
     `use CAPABILITY default --recommended`; the program's own refusal names
     those two. `set memory none --recommended`, `ide none --recommended`
     and `authorize ACCESS none --recommended` are a second way to do the
     same thing, and the drawing shows one way.
   - No `SIZE`, `COUNT`, `GRANT` or `REQUIREMENT`. A value is drawn with the
     word the help and the parser use: `VALUE`, `CAPABILITY`. The minimum of
     a requirement stays in the table under the drawing, which already shows
     `'CAPABILITY[>=VERSION]'... --required`.
   - `ACCESS` stays, with its legend row. `memory|cpus` and
     `ide|memory|cpus|ACCESS` stay: they say what a project can recommend.
   - An example for a path may need a suitable value, as now. A value that a
     path refuses, such as `none` with `--because`, is not a path.

5. **The legend**, in this order: the typed word; the supplied value, with
   `NAME...` as one or more; `ACCESS`; the optional part; the end mark; the
   orange row of change 3; then, without a sample: "Without such an option a
   command changes this checkout only. The commands under See change
   nothing."

6. **A node's name says which words lead to it.** The DOT file is a source
   that a person reads, and the image shows a node's name on hover. Name a
   node by its section and its path, such as `"Settings: set NAME VALUE"`,
   and write each command's statements from its first word outward. Keep
   what the review secured: a name is unique, the same command in two
   sections does not collide, and any word is escaped into valid DOT.

7. **One mark of freshness.** The checksum of the rendering stays. Remove
   the fingerprint from the DOT's `comment`: `diagram` returns the text of
   the grammar and nothing else.

8. **The page.** The paragraph and the alternative text in
   `docs/reference/cli.md` follow the drawing of this round: project scope
   is orange; `--preview` writes nothing; the advanced commands and the
   earlier spellings are not drawn.

## What stays as PR #86 has it

The expansion of alternatives and optional groups in `command_lines`; the
escaping of labels; rendering through standard input and output, with both
files written only after Graphviz succeeds; the options object and the two
handlers; `main` without parameters; the unit file reduced to the script's
own operations; the integration tests of the real graph, of the help, of the
usage lines and of every command line run against the real program; the
invisible cluster for each command, if the rows still read in the order of
the help.

## Validation

Run the commands of the first brief. Write both files again with the script
and commit them. Before the final push run `nox -s build` synchronously and
report its counts. Report also, from the real graph: the number of nodes, of
end marks and of join points, and that the in-degree property of change 1
holds.

## Delivery

Commits on `ws-maintenance/config-cli-review` with your `Co-Authored-By:`
line, pushed. Edit the body of PR #86 so that it describes the pull request
as it now is: what changed against `2516769e`, what you considered and left
alone, the proposals not implemented, and the validation with counts. Print
the PR URL as the last line of your output.

If a change requested here cannot be made true of the program, do not draw
it. Say which one and why in the PR body, and keep the rest.
