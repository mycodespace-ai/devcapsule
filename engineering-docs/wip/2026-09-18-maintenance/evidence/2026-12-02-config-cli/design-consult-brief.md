# Design consultation for the Codex + GPT-6.2 Astra pair: the `project config` command line

The product owner assigned this item to maintenance on 2026-12-02. The
implementor is the Claude Code + Claude Fable 5.2 pair. The owner asked the
implementor to consult you on the best command-line ergonomics before any
code is written. This is a design consultation. It is not a code review.
You change nothing.

## Your checkout

You are in the git worktree at `/home/devcapsule/worktrees/maintenance-review`,
on the branch `ws-maintenance/config-cli-review`, branched from
`ws-maintenance/config-cli`. Read only. Do not touch the main checkout at
`/workspace/301e4208ef81-ChatGPT_Codex`.

## The owner's instruction, verbatim

> fix the devcapsule project config command line options ! It provides
> completely unnecessary cognitive load on our users !!! Our users should be
> able to figure out easily the following: how to change a add/change/remove a
> configuration value and what configuration keys are available and what are
> permitted values, how to add/change/remove a configuration value with
> security implications such as host-networking, host-x11 and so on. how to
> add/change/remove a software component , both locally, both as project
> "requirement" and as project "recommendation" or nice to have.

Read that as three goals:

- **G1.** Add, change or remove a configuration value. Find out which names
  exist and which values each one permits.
- **G2.** The same for a value with security implications: host networking,
  host X11, the Docker socket, sudo, and so on.
- **G3.** Add, change or remove a software component at three scopes: this
  checkout, the project's requirement, the project's recommendation.

## The command line today

`devcapsule project config --help` prints 22 visible commands, in
alphabetical order, with no grouping:

```text
add          Add a capability the project did not declare to this checkout.
approve      Approve new versions of vendor software you approved before, ...
authorize    Authorize project-recommended host access or select an exact inspected local DevCapsule base.
bind         Bind a declared logical resource to a developer-owned provider (PROVIDER:VALUE).
check        Validate the project's contract and this checkout without writing or launching; exit 3 ...
console      The console's requests that widen the next launch, kept for your confirmation: list, apply, discard.
deny         Deny a host access for this checkout, recorded: network, docker-daemon, development-sudo, host-browser, host-x11, ssh-proxy.
docker-args  Extra 'docker run' options saved for this checkout: set (after '--'), list, clear.
drop         Project owners: remove a requirement or an offer. Use env NAME for environment declarations. ...
env          This checkout's environment variables: set (saved privately, or from the host), unset, list.
forget       Forget your recorded answer for a host access or a consent; ...
ide          Choose this checkout's IDE: python-ide, frontend-ide, vscode-ide, java-ide, eclipse-ide, dotnet-ide or xfce4-terminal.
offer        Project owners: what a developer may take or leave. Use env NAME for environment declarations. ...
omit         Omit an offered capability or remove a checkout addition.
recommend    Project owners: recommend a capability's provider, an IDE, a memory limit, a CPU count, or a host access ...; 'none' removes the recommendation.
require      Project owners: what every checkout must have. Use env NAME for environment declarations. ...
restore      Restore a capability offered by the project.
set          Set a value for this checkout: memory (6GiB, 6g), cpus (4), or a value the project declares. 'default' forgets your answer ...
show         Show every choice of this checkout: the value the next launch uses, its source, and what is pending. Writes nothing.
trust        Whether this home trusts the channels used by this project.
unbind       Return a state directory or a secret input to its managed default.
use          Choose a capability's provider; default follows the project or catalog.
```

How a user does each goal today:

| Goal | Today |
|---|---|
| Set memory | `config set memory 6g` |
| Remove that answer | `config set memory default` |
| Choose the IDE | `config ide python-ide` |
| Grant host networking | `config authorize network host` |
| Refuse it, recorded | `config deny network` |
| Remove the answer | `config forget network` |
| Mount a host directory as a state slot | `config bind home host-directory:/path`, `config unbind home` |
| Add a component to this checkout | `config add graphviz` |
| Leave out a component the project offers | `config omit graphviz`, undone by `config restore graphviz` |
| Choose a provider | `config use frontend-ide webstorm`, `config use frontend-ide default` |
| Project requires a component | `config require graphviz --because "..."` |
| Project offers a component | `config offer graphviz --because "..."` |
| Project stops declaring it | `config drop graphviz` |
| Project recommends an IDE, memory, a host access, a provider | `config recommend NAME VALUE --because "..."`, removed by `config recommend NAME none` |
| List the names and permitted values | no command; the user reads `show`, or an error message |

The keyword `default` means two things. `set memory default` forgets the
answer. `authorize network default` accepts the project's recommendation.

`config show` already prints one table for everything. Every row has a
kind and one name:

```text
KIND        NAME                            EFFECTIVE                            SOURCE                       PROVIDER
ide         xfce4-terminal                  xfce4-terminal 1.1.3                 checkout                     xfce4-terminal (catalog)
capability  graphviz                        graphviz 16.1.2                      project (required)           graphviz (catalog)
capability  python                          supplied by the base                 project (required)
memory      memory                          no limit                             none
cpus        cpus                            no limit                             none
access      network                         host                                 checkout; project recommends host: <reason>
access      docker-daemon                   host-socket                          checkout; project recommends host-socket: <reason>
access      development-sudo                true                                 checkout; project recommends true: <reason>
access      host-browser                    true                                 checkout (kept; the project no longer recommends it)
access      host-x11                        true                                 checkout (kept; the project no longer recommends it)
access      ssh-proxy                       false                                secure default
access      base-image                      devcapsule-base-local:recipe-11      checkout
access      claude-code-download            trusted                              home trust (claude-code)
binding     home                            managed directory                    managed default
binding     codex/home                      managed directory                    managed default
secret      codex/openai-api-key            unbound; sign in inside the capsule  component (optional)
value       runtime.devcapsule-command      "devcapsule0"                        project recommendation
```

## Files to read, in this order

1. `devcapsule-src/devcapsule/commands/framework.py`: the command framework
   and the carrier grammar.
2. `devcapsule-src/devcapsule/commands/project.py`, from `_retired_command`
   to the end of `ConfigGroup`: every `config` adapter.
3. `devcapsule-src/devcapsule/configuration/nodes.py`: the node registry.
   Every node has one name, unique across the `set`, `bind` and `authorize`
   families.
4. `devcapsule-src/devcapsule/configuration/owner_commands.py`: the
   project-level operations behind `require`, `offer`, `drop`, `recommend`.
5. `devcapsule-src/devcapsule/configuration/authorization.py`,
   `normalize_authorization_value` and `CURATED_HOST_RECOMMENDATIONS`: the
   permitted values of a host access.
6. `devcapsule-src/devcapsule/profiles.py`, `init_slot_queries` and
   `render_slot_query`: `project init --ide help` lists the permitted
   values. `help`, `list` and `?` are the query tokens. This convention
   shipped in the 0.3.1 candidates.
7. `engineering-docs/work-orders/2026-11-17-cli-syntax-and-discovery.md`:
   the owner's standing rulings on CLI vocabulary.
8. `engineering-docs/work-orders/2026-10-24-capabilities-and-components.md`,
   Part 1: the capability and component model.

## Rulings that bind the design

1. Remove what can be removed. A concept the user does not need goes
   entirely. It is not replaced by a smaller one. Owner, 2026-10-24.
2. Use options for variations of an operation. Owner, 2026-11-17.
3. Group help by purpose. Do not add a hierarchy for project and personal
   settings that nobody asked for. Owner, 2026-11-17.
4. No old command aliases. A removed or renamed path is not callable, hidden
   or not. Callers are updated. Owner, 2026-11-17.
5. Advanced operations stay discoverable. A help page that hides some says:
   `Additional commands or options are available with --help --advanced.`
6. `--project DIR` is reserved as the project selector, before the command.
   It cannot name a scope.
7. Consent is explicit. The user positively approves every privilege. A
   project recommendation grants nothing.
8. A local choice cannot waive a project requirement.
9. This item changes the command line. Storage layouts, defaults, consent
   rules, validation and the manifest format stay as they are. A domain
   function may gain a read-only query when the new help needs one.
10. The command path stays `devcapsule project config`. The move to a
    top-level `config` is a later slice.
11. `project init` and `project run` keep their flags in this slice. Say
    which of them should follow, and in which order.

## The implementor's draft, version 0

One sentence for the user to learn: *every row that `config show` prints is
changed with `set NAME VALUE` and returned to its default with `unset NAME`;
a component is added with `add` and removed with `remove`; `--recommended`
or `--required` on the same four commands writes the project's declaration
instead of your own choice.*

```text
devcapsule project config show [--json]
devcapsule project config set NAME VALUE [--recommended] [--because TEXT] [--preview]
devcapsule project config unset NAME [--recommended] [--preview]
devcapsule project config add COMPONENT... [--provider NAME] [--required | --recommended] [--because TEXT] [--preview]
devcapsule project config remove COMPONENT... [--required | --recommended] [--preview]
```

- `set` dispatches on the node's family. A value node records a value. An
  `access` node records a grant or a refusal, and prints what the grant
  exposes. A `binding` or `secret` node takes `PROVIDER:VALUE`. `ide` is a
  name that `set` takes: `set ide python-ide`.
- `unset` forgets the checkout's answer for any of them. It replaces
  `set NAME default`, `forget` and `unbind`.
- A refusal is a value: `set network bridge`, `set host-x11 false`. `deny`
  goes.
- `add` means "this checkout has it". It adds a component the project did
  not declare, or restores one the project offers and this checkout left
  out. `remove` leaves out an offered one or removes an addition. A required
  one is refused, and the message names the project's reason.
- `add NAME --provider COMPONENT` replaces `use`. `--provider default`
  returns to the project's or the catalog's choice.
- `--required` replaces `require`. `--recommended` replaces `offer` for a
  component, and `recommend` for a value, an IDE, a host access and a
  provider. `remove NAME --required` and `unset NAME --recommended` replace
  `drop` and `recommend NAME none`.
- Discovery follows the `init` convention. `set help` lists every name with
  its kind, permitted values, current value and, for a host access, what it
  exposes. `set NAME help` lists one. `add help` lists the components.
  The group help says so beside each command.
- Group help is grouped by purpose: *See*, *Change this checkout*, *Change
  the project for everyone*, *Other*. `env`, `docker-args`, `approve`,
  `trust`, `console` and `check` keep their names. Those that a first-day
  user does not need appear only with `--help --advanced`.

## What to give back

One Markdown report, as your final message. Keep it under 2,500 words. Say
what you verified in the source and what you inferred.

1. **Critique of version 0.** Name each place where a newcomer, a project
   owner or a script would still stumble. Name each place where it breaks a
   ruling above or a fact in the source.
2. **The alternatives worth weighing, each decided.** At least these:
   - verb first with one name space, as in version 0, or noun first:
     `config value|access|component VERB`;
   - scope as an option, `--required` and `--recommended`, or as verbs,
     `require` and `recommend`; and the best names for the scope words;
   - a host access under `set`, or under its own pair such as `allow` and
     `deny`; weigh explicit consent against one fewer concept;
   - discovery through `set help`, through its own command, or through
     `show`;
   - a provider chosen with `add NAME --provider X` or with `set NAME X`;
   - `env`, `bind`, `docker-args`, `approve`, `trust`, `console`, `check`:
     fold into the four verbs, keep, or move to advanced help;
   - the fate of the keywords `default` and `none`.
3. **Your recommended command tree.** Every command with its synopsis and
   its one-line help. Then the exact text of `devcapsule project config
   --help` as you would print it, at most 30 lines.
4. **The complete mapping.** Every command and subcommand visible today, to
   its new form or its removal.
5. **The five mistakes a user will make most often,** and the exact error
   or remedy text for each.
6. **Edge cases** the implementation must decide: a name that is both a
   component and a setting; `add` of an IDE; `remove --required` of a
   component that is only recommended; `unset` of a row that has no answer;
   a requirement with a minimum version, `'python>=3.14'`; an environment
   declaration, which has a name and no value; a console request saved
   under the old spelling and applied after an upgrade.
7. **What to leave out of this slice,** and the order of what follows.

## What you must not do

- Do not create, edit or delete any file. Do not commit. Do not push.
- Do not open a pull request. Do not comment on one.
- Do not run `devcapsule project run`, build an image or start a capsule.
- Do not edit status files, the `evidence/` directory or published state.
- You may run read-only commands: `git log`, `git show`, file reads, and
  `devcapsule-src/.venv/bin/devcapsule project config ... --help`.

If you cannot proceed, stop and say exactly what blocked you.

Print `DESIGN CONSULT COMPLETE` as the last line of your output.
