# Design consultation · `devcapsule project config`

Keep verbs first. Use `set` and `unset` for values, `add` and `remove` for software membership, and `allow` and `deny` for consent. Put discovery under `show --choices`. A newcomer should be able to run `show --choices network` and learn the permitted values, what sharing the host network exposes, and the exact commands to grant, refuse or forget access.

## 1. Where version 0 breaks down

**`show` is an inspection report, not a list of writable keys.** Its IDE row is named after the selected IDE, a capability row can describe software supplied by the base, and an access row can report home trust. It also reports environment declarations, wrapped sources, pending console requests and obsolete answers. `unset` cannot withdraw home trust. The registry guarantees uniqueness among declared values, bindings and authorizations. It does not include every catalog capability, the IDE selector, or the launcher-owned `memory` and `cpus` settings. [Listing](./devcapsule-src/devcapsule/configuration/listing.py) · [Node registry](./devcapsule-src/devcapsule/configuration/nodes.py)

**The four commands do not have three interchangeable scopes.** The owner writer supports recommendations for IDE, CPU, memory, four curated host accesses and capability providers. It cannot author arbitrary declared-value recommendations, require a setting, recommend host X11, or write a shared secret binding. A host recommendation requires `--because`. A provider recommendation rejects it. Preview exists for owner edits and capability selection, but a general preview of every checkout mutation is a new promise. Version 0 also loses `--unverified`, interactive bulk authorization and the name-only environment declaration. [Owner operations](./devcapsule-src/devcapsule/configuration/owner_commands.py) · [Config adapters](./devcapsule-src/devcapsule/commands/project.py)

**An offer, a provider preference and a grant have different effects.** Offered software is included by default where available. A provider recommendation can exist independently of a membership declaration. `use` changes only the provider of an eligible capability. `add frontend-ide --provider webstorm` obscures whether it selects an IDE, restores omitted software or merely changes a provider. `COMPONENT... --provider X` also leaves the target ambiguous. The project declares a *capability* such as `frontend-ide`. WebStorm is a *component* that can supply it. [Agreed model, Part 1](./engineering-docs/work-orders/2026-10-24-capabilities-and-components.md) · [Selection.use](./devcapsule-src/devcapsule/configuration/derivation.py)

**Consolidating verbs changes the console boundary unless the caller changes with them.** Today the classifier permits `set` and `add` immediately, defers `bind` and `forget`, and refuses owner edits. Under version 0, the same leading word could set memory, expose a directory, grant host access or edit shared files. Printing an exposure after dispatch cannot repair an incorrect authorization decision. [Console classification](./devcapsule-src/devcapsule/configuration/console_channel.py)

**Positional discovery can consume real input.** `init` reserves `help`, `list` and `?` in catalog choice slots. A declared string can legitimately contain `help` or `list`. Bare `?` is also a shell glob. The framework currently sorts one visible command list. Grouped and advanced help require actual renderer support, including on nested pages. [Slot queries](./devcapsule-src/devcapsule/profiles.py) · [Command framework](./devcapsule-src/devcapsule/commands/framework.py)

These are source findings at `16e70234`. The command tree, predicted mistakes and diagnostics below are design recommendations. I inspected source only and changed nothing.

## 2. Decisions

- **Verb first.** A user who knows “change memory” can start at `set`. A `value|access|component` hierarchy makes the user classify the object before discovering the operation. Keep `bind` because its operand explicitly identifies a host resource being exposed. Keep `ide` because it replaces the single launch IDE and avoids claiming `ide` as a new reserved manifest value name.
- **Scope by option.** Omit a scope flag for checkout choices. Use `--required` and `--offered` for membership, and `--recommended` for preferences. Help should gloss *offered* as “included unless a developer leaves it out.” This gives the owner’s “nice to have” a precise effect. `--project DIR` remains exclusively the project selector. Separate `require` and `recommend` verbs would make the user relearn removal by scope.
- **Positive consent gets a verb.** `allow network host`, `deny network` and `unset network` express three decisions. A recorded denial can override a home grant. Forgetting it may expose that grant again. Show the effective result and source. Present DevCapsule’s exposure description separately from the owner’s reason. Keep exact-image inspection, acquisition terms, and the existing TTY preview plus affirmative `y` for bulk grants. [Authorization rules](./devcapsule-src/devcapsule/configuration/authorization.py)
- **Discover through `show`.** `show` answers “what will run?” and `show --choices [NAME]` answers “what can I choose?” A separate catalog verb buys little. List settings and software available for the selected platform, including unselected capabilities. For each match give kind, valid operations/scopes, accepted literals or value grammar, and a copyable example. Show effective value/source where available, mask secrets, and list every matching kind. Static `--help` works outside a project. Dynamic discovery uses available project/lock metadata without registration, recovery or writes. Preserve plain `show --json` and its host/running-capsule distinction.
- **Use `set --provider CAPABILITY COMPONENT`.** The option selects provider choice explicitly. `unset --provider` restores provider inheritance without changing membership. The verb and option disambiguate a capability and a setting with the same name.
- **Remove generic magic values from the new commands.** `unset` forgets an answer. `allow NAME --as-recommended` positively accepts the current declared grant value, including a built-in value where applicable. Keep `default` as the real `ssh-proxy` single-key selector. Retain `set NAME none` for explicit omission of an optional declared value. It differs from inheritance and remains invalid for mandatory values, memory and CPUs. Docker’s denial still stores `none`. Existing records and `init`/`run` carriers retain their meanings.

## 3. Recommended command tree

Exact ordinary group help, including the primary command synopses and summaries:

```text
Usage: devcapsule project config COMMAND [ARGS]...

Inspect
  show [--json]                 Show effective choices, their sources and pending decisions.
  show --choices [NAME]         Find settings, software, permitted values and commands.
  check                         Validate the project and checkout. Exit 3 for pending decisions.

Change values and software
  set NAME VALUE                Save a checkout value.
  unset NAME                    Forget a checkout answer and show what takes effect.
  ide IDE | --unset             Choose the launch IDE or clear your choice.
  add CAPABILITY...             Include software here, restoring an offer if omitted.
  remove CAPABILITY...          Leave out offered software or remove a checkout addition.

Control access
  allow NAME VALUE              Grant this checkout the named access or consent.
  deny NAME                     Record a refusal for this checkout.
  bind SLOT PROVIDER:VALUE      Expose a host directory or named host variable to a slot.

Change the project for everyone
  add/remove --required         Change software every checkout must have.
  add/remove --offered          Change software included unless a developer leaves it out.
  set/unset/ide --recommended   Change a project preference. Access still needs consent.

Examples
  devcapsule project config show --choices network
  devcapsule project config add graphviz --offered

Additional commands or options are available with --help --advanced.
```

Full leaf syntax below. `S` means `--required | --offered`, `D` means `--required | --offered | --declared`, `P` means `--preview`, `U` means `--unverified`, and `B` means `--because TEXT`. These abbreviations are report notation only.

| Synopsis beneath `project config` | One-line help |
|---|---|
| `show [--json]` · `show --choices [NAME]` | Inspect effective state or discover valid inputs. |
| `check [--manifest FILE] [--lock FILE] [--json]` | Validate a candidate contract or assess this checkout. |
| `set NAME VALUE [--recommended [B] [P]]` | Save a value, or author a supported project preference. |
| `unset NAME [--recommended [P]]` | Clear the checkout answer, binding or consent, or remove the named project preference. |
| `set --provider CAP COMPONENT [U]` · `set --provider CAP COMPONENT --recommended [P]` | Choose a checkout provider or recommend a project provider. |
| `unset --provider CAP [U]` · `unset --provider CAP --recommended [P]` | Clear only the provider preference at that scope. |
| `ide (IDE \| --unset) [U]` · `ide (IDE [B] \| --unset) --recommended [P]` | Choose or clear the launch IDE at the selected scope. |
| `add CAP... [S [B]] [P] [U]` | Include capabilities or declare their shared membership. |
| `remove CAP... [D] [P] [U]` | Remove membership at the indicated scope. `--declared` accepts either shared membership. |
| `allow NAME (VALUE \| --as-recommended)` · `allow --all-recommended` | Grant one reviewed choice or interactively confirm the listed project/lock recommendations. |
| `deny NAME` | Record the node’s denial value where one exists. |
| `bind SLOT PROVIDER:VALUE` | Bind `host-directory:PATH` or `host-environment:VARIABLE`, with the existing exposure warning. |
| `env set NAME [VALUE \| --from-host]` · `env unset NAME` · `env list [--json]` | Save privately or prompt with hidden input, remove, or list names only. |
| `env add NAME... S [B] [P]` · `env remove NAME... D [P]` | Declare or remove environment names in the project. |
| `docker-args set -- TOKEN...` · `docker-args list [--json]` · `docker-args clear` | Replace literal Docker arguments, list them masked, or clear all, including saved environment arguments. |
| `approve [NAME... \| --all]` | List or approve eligible vendor software updates under previously accepted terms. |
| `trust list [--json]` | Show this home’s trust for the project’s channels. |
| `console list [--json]` · `console apply ID` · `console discard ID` | Inspect pending requests, confirm one on the host, or discard one. |
| `recover` | Recover an interrupted shared configuration transaction. |

Keep `env`, `docker-args`, `approve`, `trust`, `console` and `recover` in advanced help. Preserve their distinct privacy, authority and argument rules. Every page withholding options prints the stipulated advanced-help sentence.

## 4. Complete migration

| Current command | Replacement |
|---|---|
| `show`, `check` | Same commands, options, report contracts and exit behavior. |
| `set N V`, `set N default`, `ide I` | `set N V`, `unset N`, `ide I`. |
| `authorize N V`, `authorize N default`, `authorize --all-recommended` | `allow N V` for grants, `deny N` for denial values, `allow N --as-recommended` for accepting the current grant, `allow --all-recommended` for bulk review. |
| `deny N`, `forget N`, `bind N P:V`, `unbind N` | `deny N`, `unset N`, `bind N P:V`, `unset N`. |
| `add C`, `omit C`, `restore C` | `add C`, `remove C`, `add C`. |
| `use C X`, `use C default` | `set --provider C X`, `unset --provider C`. |
| `require C...`, `offer C...`, `drop C...` | `add C... --required`, `add C... --offered`, `remove C... --declared`. The last preserves mixed-scope batch removal. |
| `require env`, `offer env`, `drop env` followed by names | `env add` with `--required` or `--offered`, or `env remove` with `--declared`. |
| `recommend N V` / `recommend N none` | `set` / `unset` with `--recommended` for resources and curated host access. For IDE use `ide I` / `ide --unset`. For providers use `set --provider` / `unset --provider`. Both take `--recommended` at project scope. |
| `env set/unset/list`, `docker-args set/list/clear`, `approve`, `trust list`, `console list/apply/discard` | Same paths and options. |

Move hidden `capabilities --recover` to `recover`. Remove retired dispatch entries, including the old `unset` error stub. Update generated remedies, console callers, scripts and current documentation together. Removed public paths have no callable aliases.

## 5. Five likely mistakes · exact diagnostics

| Input or circumstance | Message |
|---|---|
| `set network host` | `Sharing the host network requires your consent. Run 'devcapsule project config allow network host'.` |
| `allow network true` | `For 'network', use 'allow network host' to share the host network or 'deny network' to record bridge networking.` |
| `set host-x11 true --recommended` | `'host-x11' is a checkout-only choice. Inspect its exposure with 'devcapsule project config show --choices host-x11'.` |
| `remove graphviz` when required | `This project requires 'graphviz'. Project reason: <recorded reason>. The checkout cannot omit it.` Omit the reason sentence when absent. |
| `remove graphviz --required` when offered | `'graphviz' is offered by this project. To remove the offer, run 'devcapsule project config remove graphviz --offered'. Nothing changed.` |

## 6. Implementation edges

- `add python-ide` should direct the user to `ide python-ide`. A project owner can use `ide python-ide --recommended`. Preserve legacy required-IDE enforcement. Clearing a local IDE may leave an IDE decision pending.
- Accept `add 'python>=3.14' --required`. The quotes protect `>` from the shell. Validate the minimum against providers and locks. Reject minimums for offers and checkout additions. Preserve existing promotion/demotion semantics and validate whole batches before writing.
- A known `unset` target with no checkout answer should return 0 and say `No checkout answer for 'network'. Nothing changed.` An unknown name is an error. Allow cleanup of recorded obsolete answers. Never create a checkout record for a no-op.
- `deny` stores `bridge`, `none` or `false` according to the node. Declining a vendor acquisition leaves the software unavailable. `base-image` has no denial value. Preserve reviewed digest or inspected local-image identity checks. Discovery must also describe SSH key names, paths, `default` and `true`.
- Keep saved console argument vectors readable. Decode old operations internally, validate scope and exposure, and show the exact translated action before host confirmation. Preserve the request on failure or ambiguous translation. Apply the same rule during launch-time confirmation. Classify new requests by parsed operation, scope and value. Shared edits are host-only, and forgetting a denial still requires host confirmation.

## 7. Sequence

Ship this `project config` surface and its callers together. Align **`project init` next**, reusing its choice discovery and distinguishing project authoring from checkout consent. Align **`project run` after that**, preserving per-launch choices, explicit `--save`, and literal Docker arguments after `--`. Schedule the top-level `config` move and global settings separately. Storage, manifest design and consent policy require no redesign for this consultation.

DESIGN CONSULT COMPLETE