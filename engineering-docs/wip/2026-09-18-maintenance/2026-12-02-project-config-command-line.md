# The `project config` command line

Owner instruction, 2026-12-02, to maintenance. Implementor: Claude Code,
Claude Fable 5.2. Design partner and review partner: Codex, GPT-6.2 Astra.
Branch: `ws-maintenance/config-cli`, from `release-0.3.1` at `b62ffdeb`.

## The instruction

> fix the devcapsule project config command line options ! It provides
> completely unnecessary cognitive load on our users !!! Our users should be
> able to figure out easily the following: how to change a add/change/remove a
> configuration value and what configuration keys are available and what are
> permitted values, how to add/change/remove a configuration value with
> security implications such as host-networking, host-x11 and so on. how to
> add/change/remove a software component , both locally, both as project
> "requirement" and as project "recommendation" or nice to have.

The owner then directed: do it, and consult GPT-6.2 Astra on the ergonomics
of the options and their syntax tree.

## What a user saw before

`devcapsule project config --help` listed 22 commands in alphabetical order.
Seven of them removed something: `forget`, `unbind`, `omit`, `drop`,
`set NAME default`, `recommend NAME none`, `use NAME default`. Four wrote the
project's shared files under their own verbs: `require`, `offer`, `drop`,
`recommend`. No command listed the names a user could set or the values a
name permitted.

## The grammar

Ordinary help, 11 commands under the purposes the owner named:

```text
See
  show                      What the next launch uses, where each choice comes from, what is pending.
  show --choices [NAME]     What you can choose: every name, its permitted values, its commands.
  check                     Validate without writing or launching; exit 3 names each pending decision.
Settings
  set NAME VALUE            Set memory, cpus, or a value the project declares.
  forget NAME               Forget your answer for a setting, a host access or a binding.
Software
  ide IDE                   Choose the IDE the capsule starts.
  add CAPABILITY...         Add software to this checkout.
  remove CAPABILITY...      Leave software out of this checkout.
  use CAPABILITY COMPONENT  Choose which component provides a capability.
Host access, with security implications
  authorize NAME VALUE      Grant: network host, docker-daemon host-socket, host-x11 true.
  deny NAME                 Refuse, recorded for this checkout.
  bind NAME PROVIDER:VALUE  Expose a host directory or a host variable to the capsule.
For everyone on the project, written to its shared files
  add | remove --required         Software every checkout must have.
  add | remove --offered          Nice to have: every checkout gets it unless its developer removes it.
  set | ide | use --recommended   A suggestion each developer may change.
  authorize --recommended         A suggested host access; it still needs each developer's consent.
  forget NAME --recommended       Remove the project's recommendation.
```

`--help --advanced` adds `env`, `docker-args`, `approve`, `trust` and
`console`, then the earlier spellings with their replacements.

| Earlier spelling | Now |
|---|---|
| `omit CAPABILITY` | `remove CAPABILITY` |
| `restore CAPABILITY` | `add CAPABILITY` |
| `unbind NAME`, `set NAME default` | `forget NAME` |
| `require CAPABILITY...` | `add CAPABILITY... --required` |
| `offer CAPABILITY...` | `add CAPABILITY... --offered` |
| `drop CAPABILITY...` | `remove CAPABILITY... --required` or `--offered` |
| `require env`, `offer env`, `drop env` | `env add --required`, `env add --offered`, `env remove` |
| `recommend ide\|memory\|cpus VALUE` | `ide IDE --recommended`, `set memory\|cpus VALUE --recommended` |
| `recommend ACCESS VALUE --because` | `authorize ACCESS VALUE --recommended --because` |
| `recommend CAPABILITY COMPONENT` | `use CAPABILITY COMPONENT --recommended` |
| `recommend NAME none` | `forget NAME --recommended`, `use CAPABILITY default --recommended` |

A name given to a command for another kind is answered with the kind and
its commands: `set network host` says that `network` is a host access and
names `authorize`, `deny` and `forget`.

## Decisions, and where the design partner changed them

The brief, the partner's report and the implementor's first draft are in
[`evidence/2026-12-02-config-cli/`](evidence/2026-12-02-config-cli/).

1. **Consent keeps its own verb.** The first draft put a host access under
   `set`. The partner showed that the console channel decides by verb what
   is applied at once and what waits for the host. One verb for a memory
   limit and for host networking would move that decision into new code.
   `authorize` and `deny` stay. `authorize` is kept rather than renamed
   `allow`: `init` and `run` take `--authorize`, and 0.3.0 documents it.
2. **Discovery is `show --choices [NAME]`.** The first draft used
   `set help`, after `project init --ide help`. A declared string value may
   be `help` or `list`, so a positional query can consume real input.
3. **`forget` is the one verb that removes an answer.** The partner
   proposed `unset`. `forget` is the product's word: the output already
   said "Forgot memory for this checkout", and 0.3.0 retired `unset`. It
   now takes a setting, a host access and a binding.
4. **Two scope words for software, one for preferences.** `--required` and
   `--offered` declare membership. `--recommended` declares a preference:
   an IDE, a memory limit, a provider, a host access. The owner's "nice to
   have" is the help text of `--offered`. The manifest, the listing and
   `init --offer` already say "offered".
5. **`remove` names the declaration it removes.** `remove NAME --offered`
   refuses a requirement and names `--required`. A requirement is never
   removed by mistake for an offer.
6. **`use` stays a verb.** The partner proposed `set --provider`. `use
   frontend-ide vscode` reads as what it does and has no second meaning.

## Judgments for the owner

1. **The earlier spellings are still accepted.** This departs from the
   ruling of 2026-11-17, no aliases. Seven spellings are listed in
   `--help --advanced` under "Earlier spellings, still accepted", each with
   its replacement, and `set NAME default` still forgets. Fourteen legacy
   test files, holding 365 tests, call them through the command line.
   *Unit Tests* rule 5 forbids editing a legacy test; removing a spelling
   means refurbishing each whole file. A console built into an earlier
   image also asks with `omit`, `restore` and `unbind`, and a request kept
   for confirmation before an upgrade holds them. Removing the spellings
   is a slice of its own, with those fourteen files.
2. **The target is `release-0.3.1`.** The owner positioned the checkout on
   the release branch and then gave the instruction. The ruling of
   2026-11-17 put the broader CLI cleanup after 0.3.1. The branch forks
   from the release tip, so the pull request can be retargeted to `main`
   without a rebase: `main` holds the release up to `b0eeb374`.
3. **The path stays `devcapsule project config`.** The move to a top-level
   `config` is the remaining slice of the work order of 2026-11-17, and
   applies to this vocabulary unchanged.
4. **`init` and `run` keep their flags.** `--offer`, `--with`, `--use` and
   `--authorize` are consistent with this grammar except `--with`, which is
   `add`. Aligning them is the next slice, `init` first.
5. **Three retired-spelling messages still name earlier spellings.**
   `tests/test_retired_spellings.py`, legacy, asserts them. They go with
   that file.
6. **One message keeps the words "recommend ide".** A legacy test asserts
   the substring. The message now reads "to recommend ide NAME, use
   'config ide NAME --recommended'".

## The console channel

The channel takes requests as `config` tokens from inside the capsule.

- `remove` is applied at once, as `omit` was. Every `forget` waits for the
  host, as before: forgetting a denial can restore a wider default.
- A request with `--required`, `--offered` or `--recommended`, in any
  abbreviation, and `env add` and `env remove`, is refused: it would edit
  the project's shared files. Before this change the verbs alone decided,
  and `add` and `set` were applied at once.
- A request kept before the upgrade that carries a scope option is not run
  on confirmation. `console apply` returns 1 and names `console discard`.
- `omit`, `restore` and `unbind` are read as before.

The web console package repeats the vocabulary and the refusal, so a typo
or a project edit is refused on the page.

## What the Pair Review changed

[PR #85](https://github.com/mycodespace-ai/devcapsule/pull/85), Codex
GPT-6.2 Astra, accepted at `f8506fa6` without a round and merged at
`a1a8acba`.

1. The console's readers stop the scan for a scope option at the option
   terminator `--`: what follows is a literal value. Both packages are
   held to the same vectors.
2. A kept request is classified again when the host confirms it, under the
   present policy, at `console apply` and at the launch review.
3. `--advanced` with a command is a usage error. A leaf keeps a literal
   `--advanced` operand.
4. `show --choices` reads the checkout without repairing an interrupted
   activation, and refuses as `show` does. Inside a capsule it reads the
   mounted selection.
5. The answer `show --choices NAME` reports is matched by kind and name.
   `deny` is not offered for a mandatory download.
6. `forget` identifies the one recorded answer before it removes it. A
   name that two tables hold is refused with every file intact. A setting
   without an answer is reported, exit 0, and the record is not rewritten.
7. `add` and `remove` with a scope option find a declaration written
   under another spelling, `playwright>=1.21` for `browser-automation`.
8. `use --recommended` takes a capability with a provider choice only.
   `--unverified` and `--because` are refused where they do nothing.

## The syntax diagram

Owner instruction, 2026-12-02, after the Pair Review settled:

> one thing I would like to add to this PR: use graphviz to generate a
> syntax diagram for the new config options , and also generate a .svg file
> with the rendered dot

[![The syntax of devcapsule project config, drawn by Graphviz](../../../docs/reference/project-config-syntax.svg)](../../../docs/reference/project-config-syntax.svg)

The source is
[`docs/reference/project-config-syntax.dot`](../../../docs/reference/project-config-syntax.dot).
Graphviz 16.1.2 rendered the image beside it. The command reference shows
the image at the head of its `config` section.

1. **One track for each use.** Every path from the root to an end mark is
   one command line. A typed word is in a rounded box, a value the user
   supplies is in a box with square corners, and an optional part is dashed.
2. **Orange is project scope.** `--required`, `--offered` and
   `--recommended`, and all that follows them on a path, are orange: the
   change goes to the project's shared files. `--preview` on that path
   shows the change and writes nothing. A path without a scope option
   changes the checkout only.
3. **The four purposes are the four boxes.** The box of the host accesses
   is red and carries the help's title, "with security implications".
4. **The grammar is written once, as twenty synopses.**
   `devcapsule-src/scripts/config_syntax_diagram.py` holds them in the
   notation of the help and writes both files. Synopses that begin alike
   share their first nodes. The project's tracks name what a project can
   recommend: `set memory|cpus VALUE --recommended`,
   `forget ide|memory|cpus|ACCESS --recommended`,
   `authorize ACCESS VALUE --recommended --because REASON`.
5. **The integration tests hold the grammar to the program.** The grammar
   stands for 78 command lines. Each runs against the real program in a
   project the test builds, and only a line in project scope without
   `--preview` changes the project's files. The commands and their order
   are those of the ordinary help, and the options and values of each
   usage line are the ones drawn. A test reads the graph that Graphviz
   lays out: 93 nodes, 20 end marks, 5 join points, and one edge into
   every node but the root and the joins.
6. **The image carries the checksum of its rendering.** The script appends
   one comment to what Graphviz writes: a checksum of the DOT text and of
   the whole image. `config_syntax_diagram.py --check` compares both files
   with the grammar and needs no Graphviz. The `build` and `tests` sessions
   run it. Both files are written only after Graphviz succeeds.

The Pair Review of the diagram,
[PR #86](https://github.com/mycodespace-ai/devcapsule/pull/86), Codex
GPT-6.2 Astra, accepted at `895e6319` after one round and merged at
`e7b65462`:

1. Round 0 found that a preview was drawn as a write, that the project's
   `set` and `forget` took any name, that a failed Graphviz could leave
   the files half-written, and that the fingerprint did not cover the
   image. It moved the comparisons with the program out of the unit file:
   they call operations of other modules.
2. Round 0 also redrew the diagram with merged tails, shared end marks,
   `none` tracks and no orange but the end marks. The implementor sent it
   back: truer, and harder to read.
3. Round 1 kept the findings and restored the shape: one track for each
   use, orange for project scope, `--preview` as one optional box, the
   words of the help, and a node named by its section and its path.

Judgments for the owner on the diagram:

1. **It shows the 11 commands of the ordinary help.** The advanced commands
   and the earlier spellings are not drawn. A second diagram for the
   advanced commands needs only their synopses.
2. **The grammar of the drawing is written by hand and tested, not derived
   from the parsers.** A parser does not say which options go together:
   `--because` only with a scope option, `--required` or `--offered` but
   not both. Those rules are in each command's `run`.
3. **It draws one way to remove a recommendation.** `forget NAME
   --recommended` and `use CAPABILITY default --recommended` are drawn.
   `set memory none --recommended`, `ide none --recommended` and
   `authorize ACCESS none --recommended` do the same and are not drawn.
4. **The minimum of a requirement is not drawn.** `add 'python>=3.14'
   --required` is in the table under the image.
5. **The files are in `docs/reference/`**, so the website publishes the
   image with the page. Topic 9.6 rule 6 keeps the `dot` source beside a
   committed image.
6. **Neither gate compares the grammar with the program.** That comparison
   runs with the integration suite, which the hosted gate and `nox -s
   build` leave out. The hosted Python job does not start for a change
   under `docs/` alone, so it does not run the freshness check either;
   the local gate does.

## Validation

On the merged branch `a1a8acba`: the gate passed, `3551 passed, 592
deselected, 1 xfailed, 1 xpassed`, 0 convention breaches, `mypy` over 384
files, the executable built and smoked, the documentation contract on 250
pages, the web console session `511 passed`. Seven command-line
integration files, run locally, `317 passed`; 65 of the cases are this
slice's. No Docker-marked or end-to-end test ran and no capsule was
launched. The implementor ran `show --choices` inside a running capsule.

With the syntax diagram, on the merged branch `e7b65462`: the gate passed,
`3562 passed, 694 deselected, 1 xfailed, 1 xpassed`, 0 convention breaches,
`mypy` over 387 files, the documentation contract on 250 pages, the web
console session `511 passed`. The diagram's integration file, run locally
with Graphviz 16.1.2, `102 passed`: it runs the command lines of the
grammar against the real program and reads the graph that Graphviz lays
out. The script's unit file holds 11 cases. The implementor opened the
image of each round in headless Chromium and read it.

## What follows

1. Remove the earlier spellings, with the refurbishment of the fourteen
   legacy test files that call them; `tests/test_retired_spellings.py` is
   one of them.
2. Align `project init`, then `project run`, with `add`, `--offered` and
   `--recommended`.
3. `show --choices --json`, when the web console's configuration page
   offers the choices.
4. A visible `recover` in place of the hidden `capabilities --recover`.
5. When the earlier spellings go, `forget` needs its own way to say which
   answer is meant: its refusal of an ambiguous name points to `set NAME
   default` and `unbind NAME` today.
