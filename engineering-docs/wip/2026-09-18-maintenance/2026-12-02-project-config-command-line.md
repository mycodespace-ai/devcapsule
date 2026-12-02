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

## Validation

On the merged branch `a1a8acba`: the gate passed, `3551 passed, 592
deselected, 1 xfailed, 1 xpassed`, 0 convention breaches, `mypy` over 384
files, the executable built and smoked, the documentation contract on 250
pages, the web console session `511 passed`. Seven command-line
integration files, run locally, `317 passed`; 65 of the cases are this
slice's. No Docker-marked or end-to-end test ran and no capsule was
launched. The implementor ran `show --choices` inside a running capsule.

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
