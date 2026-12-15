"""The grammar of ``devcapsule project config``, by purpose.

This is the one place where the command line of these commands is written.
``CONFIG`` holds the ordinary commands: the launcher parses with it, prints
its help from it and classifies a console request by it, and
``scripts/config_syntax_diagram.py`` draws it. ``ADVANCED`` holds the rest,
which ``config --help --advanced`` lists: the advanced commands, the
earlier spellings that are still accepted, and the recovery command. A
command under a group is named with the group: ``env set``.

A command that was retired has no command line: whatever follows its name,
it answers with its replacement. Those are not here.

A use that edits the project's shared files is marked :class:`Scoped`: the
option that selects the scope, then what may accompany it. Without such an
option a command changes this checkout only.

The words a position takes in the project's scope are written out, or are
a closed kind: ``ACCESS`` is a host access that a project can recommend.
Whether a name exists on a given project is that project's to say, and the
commands answer it when they run.
"""

from __future__ import annotations

from devcapsule.cli_grammar import (
    STABLE_JSON_HELP, Alt, Arg, CommandSyntax, Flag, Grammar, Many1, Opt, Option, Refusal, Rest, Scoped, Section, Seq,
    Track,
)

from .authorization import CURATED_HOST_RECOMMENDATIONS
from .manifest_document import RECOMMENDATION_NAMES
from .values import LAUNCHER_VALUE_NAMES

__all__ = ["ADVANCED", "CONFIG"]

_JSON = Flag("--json", "as_json", STABLE_JSON_HELP)
_UNVERIFIED = Flag("--unverified", "allow_unverified",
                   "Accept a combination the matrix has not validated; the record says so.")
_SUGGESTION = "A suggestion each developer may change."


def _recommended(what: str, effect: str = "Each developer may still choose otherwise.") -> Flag:
    return Flag("--recommended", "recommended",
                f"For everyone on the project: recommend {what} in the project's shared files instead of "
                f"changing this checkout. {effect}")


def _because(scope: str = "--recommended") -> Option:
    return Option("--because", "REASON", "because", f"With {scope}: the reason a developer reads.")


def _preview(scope: str = "--recommended") -> Flag:
    return Flag("--preview", "preview", f"With {scope}: validate and show the result; write nothing.")


def _declared(required: str, offered: str) -> Alt:
    return Alt((Flag("--required", "required", required), Flag("--offered", "offered", offered)))


_DECLARED_ROWS = ("Software every checkout must have.",
                  "Nice to have: every checkout gets it unless its developer removes it.")
_BOTH_SCOPES = Refusal("Give --required or --offered, not both.", given=frozenset({"--required", "--offered"}))
_NOT_FOR_A_RECOMMENDATION = Refusal(
    "--unverified applies to a checkout selection. Leave it out with --recommended.",
    given=frozenset({"--recommended", "--unverified"}))

_SHOW = CommandSyntax("show", (
    Track(Seq((Opt(_JSON),)), "What the next launch uses, where each choice comes from, and what is pending."),
    Track(Seq((
        Flag("--choices", "choices",
             "Instead of the listing, show what can be chosen: every name, the values it permits and the "
             "commands that change it. With NAME, one name in full, with what a host access exposes."),
        Opt(Arg("choice_name", ("NAME",))),
    )), "What you can choose: every name, its permitted values, its commands."),
), refusals=(
    Refusal("--choices prints text; --json belongs to the listing.", given=frozenset({"--choices", "--json"})),
))

_CHECK = CommandSyntax("check", (
    Track(Seq((
        Opt(_JSON),
        Opt(Option("--manifest", "MANIFEST", "manifest", "Candidate manifest; defaults to the project's manifest.")),
        Opt(Option("--lock", "LOCK", "lock", "Candidate platform lock; defaults to this platform's lock.")),
    )), "Validate without writing or launching; exit 3 names each pending decision."),
))

_SET = CommandSyntax("set", (
    Track(Seq((
        Arg("node_name", ("NAME",), help="memory, cpus, or a declared value's name."),
        Arg("value", ("VALUE",), help="The value; 'none' leaves an optional declared value out of the capsule."),
    )), "Set memory, cpus, or a value the project declares."),
    Track(Seq((
        Arg("node_name", LAUNCHER_VALUE_NAMES, "NAME"), Arg("value", ("VALUE",)),
        Scoped(_recommended("this memory limit or CPU count"), Seq((Opt(_because()), Opt(_preview()))), (_SUGGESTION,)),
    ))),
))

_FORGET = CommandSyntax("forget", (
    Track(Seq((
        Arg("node_name", ("NAME",),
            help="A name 'config show' lists; with --recommended: ide, memory, cpus or a host access."),
    )), "Forget your answer for a setting, a host access or a binding: back to the default."),
    Track(Seq((
        Arg("node_name", (*RECOMMENDATION_NAMES, "ACCESS"), "NAME"),
        Scoped(Flag("--recommended", "recommended",
                    "For everyone on the project: remove the project's recommendation of NAME from "
                    "its shared files. Each developer's own answer stays."),
               Seq((Opt(_preview()),)), ("Clear an IDE, resource or host access recommendation.",)),
    ))),
))

_IDE = CommandSyntax("ide", (
    Track(Seq((Arg("ide", ("IDE",)), Opt(_UNVERIFIED))), "Choose the IDE the capsule starts."),
    Track(Seq((
        Arg("ide", ("IDE",)),
        Scoped(_recommended("this IDE"), Seq((Opt(_because()), Opt(_preview()))), (_SUGGESTION,)),
    ))),
), refusals=(_NOT_FOR_A_RECOMMENDATION,))

_CAPABILITIES = Many1(Arg("capabilities", ("CAPABILITY",)))

_ADD = CommandSyntax("add", (
    Track(Seq((_CAPABILITIES, Opt(_UNVERIFIED))), "Add software to this checkout."),
    Track(Seq((
        _CAPABILITIES,
        Scoped(_declared("Require this software on every checkout.",
                         "Include this software unless a developer leaves it out."),
               Seq((Opt(_because("--required or --offered")), Opt(_UNVERIFIED), Opt(_preview("--required or --offered")))),
               _DECLARED_ROWS),
    ))),
), refusals=(_BOTH_SCOPES,))

_REMOVE = CommandSyntax("remove", (
    Track(Seq((_CAPABILITIES, Opt(_UNVERIFIED))), "Leave software out of this checkout."),
    Track(Seq((
        _CAPABILITIES,
        Scoped(_declared("Remove a project requirement.", "Remove a project offer."),
               Seq((Opt(_UNVERIFIED), Opt(_preview("--required or --offered")))), _DECLARED_ROWS),
    ))),
), refusals=(_BOTH_SCOPES,))

_PROVIDER = (Arg("capability", ("CAPABILITY",)), Arg("component", ("COMPONENT", "default"), "COMPONENT"))

_USE = CommandSyntax("use", (
    Track(Seq((*_PROVIDER, Opt(_UNVERIFIED))), "Choose which component provides a capability; 'default' goes back."),
    Track(Seq((*_PROVIDER, Scoped(_recommended("this provider"), Seq((Opt(_preview()),)), (_SUGGESTION,))))),
), refusals=(_NOT_FOR_A_RECOMMENDATION,))

_ACCESS_RECOMMENDED = _recommended(
    "this host access", "It needs --because, grants nothing, and has every developer asked with your reason.")

_AUTHORIZE = CommandSyntax("authorize", (
    Track(Seq((
        Arg("node_name", ("NAME",), help="network, docker-daemon, development-sudo, host-browser, host-x11, "
                                         "ssh-proxy, base-image or a vendor download."),
        Arg("value", ("VALUE",), help="The value to grant, such as host or true."),
    )), "Grant: network host, docker-daemon host-socket, host-x11 true, ..."),
    Track(Seq((
        Arg("node_name", ("ACCESS",), "NAME"), Arg("value", ("VALUE",)),
        Scoped(_ACCESS_RECOMMENDED, Seq((_because(), Opt(_preview()))),
               ("A suggested host access; it still needs each developer's consent.",)),
    ))),
    Track(Seq((Flag("--all-recommended", "all_recommended",
                    "Preview every recommendation and authorize all only after the y key is pressed."),))),
), refusals=(
    Refusal("A host access recommendation needs the reason the developer will read: "
            "'config authorize {words} --recommended --because \"...\"'. "
            "Remove a recommendation with 'config forget NAME --recommended'.",
            given=frozenset({"--recommended"}), absent=frozenset({"--because", "--all-recommended"}), words=2),
    Refusal("--recommended takes NAME VALUE and --because \"REASON\".", given=frozenset({"--recommended"})),
    Refusal("--all-recommended cannot be combined with an authorization NAME or VALUE.",
            given=frozenset({"--all-recommended"}), absent=frozenset({"--because", "--preview"})),
    Refusal("A justification is recorded when the project owner authors the recommendation "
            "at 'devcapsule project init'; it does not apply to authorizing this checkout.",
            absent=frozenset({"--because", "--preview"}), words=3),
    Refusal("Provide NAME VALUE, or use --all-recommended for interactive bulk authorization.",
            absent=frozenset({"--because", "--preview"}), words=0),
    Refusal("Provide NAME VALUE, or use --all-recommended for interactive bulk authorization.",
            absent=frozenset({"--because", "--preview"}), words=1),
))

_DENY = CommandSyntax("deny", (
    Track(Seq((Arg("node_name", ("NAME",)),)), "Refuse, recorded for this checkout."),
))

_BIND = CommandSyntax("bind", (
    Track(Seq((
        Arg("node_name", ("NAME",)),
        Arg("value", ("PROVIDER:VALUE",),
            help="host-directory:PATH for state, host-environment:VARIABLE for a declared secret."),
    )), "Expose a host directory or a host variable to the capsule."),
))

CONFIG = Grammar(
    root="devcapsule project config",
    sections=(
        Section("See", (_SHOW, _CHECK)),
        Section("Settings", (_SET, _FORGET)),
        Section("Software", (_IDE, _ADD, _REMOVE, _USE)),
        Section("Host access, with security implications", (_AUTHORIZE, _DENY, _BIND), caution=True),
    ),
    kinds={"ACCESS": tuple(CURATED_HOST_RECOMMENDATIONS)},
    project_title="For everyone on the project, written to its shared files",
)
"""The eleven commands of the ordinary help, under its four purposes."""


# The advanced commands.

_VARIABLE = Arg("key", ("NAME",), help="An environment variable name such as POSTGRES_HOST.")
_VARIABLES = Many1(Arg("names", ("NAME",), help="An environment variable name such as POSTGRES_HOST."))
_PLAIN_PREVIEW = Flag("--preview", "preview", "Validate and show the result; write nothing.")

_ENV_SET = CommandSyntax("env set", (
    Track(Seq((_VARIABLE, Opt(Arg("value", ("VALUE",), help="The value; without it, a hidden prompt asks.")))),
          "Save a variable for this checkout, privately; without VALUE, a hidden prompt."),
    Track(Seq((_VARIABLE, Flag("--from-host", "from_host",
                               "Save only the variable name; Docker reads its value from the host at each launch."))),
          "Pass the host's variable through at each launch."),
), refusals=(
    Refusal("Give VALUE or --from-host, not both.", given=frozenset({"--from-host"}), words=2),
))

_ENV_UNSET = CommandSyntax("env unset", (
    Track(Seq((_VARIABLE,)), "Remove a saved or passed-through variable from this checkout."),
))

_ENV_LIST = CommandSyntax("env list", (
    Track(Seq((Opt(_JSON),)), "List this checkout's variables by name, never their values."),
))

_ENV_ADD = CommandSyntax("env add", (
    Track(Seq((
        _VARIABLES,
        Scoped(_declared("Declare a variable each developer must supply.",
                         "Declare a variable each developer may supply."),
               Seq((Opt(_because("--required or --offered")), Opt(_preview("--required or --offered"))))),
    )), "For everyone on the project: declare variables each developer supplies; names only."),
), refusals=(
    _BOTH_SCOPES,
    Refusal("Give --required or --offered: 'env add' declares what the project asks of every "
            "developer. Your own value is 'devcapsule project config env set NAME VALUE'.",
            absent=frozenset({"--required", "--offered"})),
))

_ENV_REMOVE = CommandSyntax("env remove", (
    Track(Seq((_VARIABLES, Opt(_PLAIN_PREVIEW))),
          "For everyone on the project: remove the declaration of variables."),
))

_DOCKER_ARGS_SET = CommandSyntax("docker-args set", (
    Track(Seq((Rest("docker_options", "DOCKER-RUN-OPTIONS"),)),
          "Replace this checkout's saved 'docker run' options."),
), refusals=(
    Refusal("Give the Docker options after '--'; 'docker-args clear' removes the saved ones.", words=0),
))

_DOCKER_ARGS_LIST = CommandSyntax("docker-args list", (
    Track(Seq((Opt(_JSON),)), "List the saved 'docker run' options, environment values masked."),
))

_DOCKER_ARGS_CLEAR = CommandSyntax("docker-args clear", (
    Track(Seq(()), "Remove every saved 'docker run' option."),
))

_APPROVE = CommandSyntax("approve", (
    Track(Seq(()), "List the new versions of vendor software that await your approval."),
    Track(Seq((Many1(Arg("names", ("NAME",), help="An authorization name from the list.")),)),
          "Approve the ones you name."),
    Track(Seq((Flag("--all", "all", "Approve every pending software update."),)), "Approve all of them."),
), refusals=(
    Refusal("--all cannot be combined with NAME.", given=frozenset({"--all"})),
))

_TRUST_LIST = CommandSyntax("trust list", (
    Track(Seq((Opt(_JSON),)), "Whether this home trusts the channels this project's software comes through."),
))

_REQUEST = Arg("request", ("ID",), help="As 'console list' names it.")

_CONSOLE_LIST = CommandSyntax("console list", (
    Track(Seq((Opt(_JSON),)), "Requests from the capsule's console that await your confirmation."),
))
_CONSOLE_APPLY = CommandSyntax("console apply", (
    Track(Seq((_REQUEST,)), "Run a console request as its command and forget it."),
))
_CONSOLE_DISCARD = CommandSyntax("console discard", (
    Track(Seq((_REQUEST,)), "Forget a console request without applying it."),
))

# The earlier spellings.

_ONE_CAPABILITY = Seq((Arg("capability", ("CAPABILITY",)), Opt(Flag("--unverified", "allow_unverified"))))

_OMIT = CommandSyntax("omit", (Track(_ONE_CAPABILITY, "Now 'remove CAPABILITY'."),))
_RESTORE = CommandSyntax("restore", (Track(_ONE_CAPABILITY, "Now 'add CAPABILITY'."),))
_UNBIND = CommandSyntax("unbind", (Track(Seq((Arg("node_name", ("NAME",)),)), "Now 'forget NAME'."),))


def _owner(verb: str, summary: str, reason: bool) -> CommandSyntax:
    """``require``, ``offer`` or ``drop``: environment variables after the word ``env``, else capabilities."""
    options = (
        *((Opt(Option("--because", "REASON", "because", "The reason a developer reads.")),) if reason else ()),
        Opt(_PLAIN_PREVIEW),
    )
    return CommandSyntax(verb, (
        Track(Seq((Arg("family", ("env",)), _VARIABLES, *options))),
        Track(Seq((Many1(Arg("names", ("CAPABILITY",)), reserved_prefixes=frozenset({"env"})),
                   *options, Opt(Flag("--unverified", "allow_unverified")))), summary),
    ), refusals=(
        Refusal(f"--unverified applies to capabilities, not 'config {verb} env'.",
                given=frozenset({"--unverified"}), first_word="env"),
    ))


_REQUIRE = _owner("require", "Now 'add CAPABILITY... --required'.", reason=True)
_OFFER = _owner("offer", "Now 'add CAPABILITY... --offered'.", reason=True)
_DROP = _owner("drop", "Now 'remove CAPABILITY... --required' or '--offered'.", reason=False)

_RECOMMEND = CommandSyntax("recommend", (
    Track(Seq((
        Arg("recommendation", ("NAME",), help="A capability for a provider recommendation, or ide, memory, cpus, "
                                              "network, docker-daemon, development-sudo, host-browser."),
        Arg("value", ("VALUE",), help="The recommended value, or none."),
        Opt(Option("--because", "REASON", "because", "The reason a developer reads; required for a host access.")),
        Opt(_PLAIN_PREVIEW),
    )), "Now 'set', 'ide', 'use' or 'authorize' with --recommended."),
))

# Recovery, which no help lists.

_RECOVER = "devcapsule project config capabilities"
_CAPABILITIES_COMMAND = CommandSyntax("capabilities", (
    Track(Seq((Flag("--recover", "recover", "Finish or undo an interrupted shared configuration edit."),))),
), refusals=(
    *(Refusal(f"{_RECOVER} {flag} is retired; use 'devcapsule project {replacement}'.", given=frozenset({flag}))
      for flag, replacement in (
          ("--local", "config ide IDE or config add CAPABILITY"),
          ("--without", "config omit CAPABILITY or config restore CAPABILITY"),
          ("--required", "config require CAPABILITY"),
          ("--optional", "config offer CAPABILITY"),
          ("--sdk-major", "config require 'NAME>=VERSION'"))),
    Refusal(f"Use '{_RECOVER} --recover' for recovery; use 'config show' to inspect.",
            absent=frozenset({"--recover"})),
))

ADVANCED = Grammar(
    root=CONFIG.root,
    sections=(
        Section("Advanced", (
            _ENV_SET, _ENV_UNSET, _ENV_LIST, _ENV_ADD, _ENV_REMOVE,
            _DOCKER_ARGS_SET, _DOCKER_ARGS_LIST, _DOCKER_ARGS_CLEAR,
            _APPROVE, _TRUST_LIST, _CONSOLE_LIST, _CONSOLE_APPLY, _CONSOLE_DISCARD,
        )),
        Section("Earlier spellings, still accepted", (_OMIT, _RESTORE, _UNBIND, _REQUIRE, _OFFER, _DROP, _RECOMMEND)),
        Section("Recovery", (_CAPABILITIES_COMMAND,)),
    ),
)
"""What ``config --help --advanced`` adds, and the recovery command that no help lists."""
