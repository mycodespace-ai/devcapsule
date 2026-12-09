"""The grammar of ``devcapsule project config``: its ordinary commands, by purpose.

This is the one place where the command line of these commands is written.
The launcher parses with it, prints its help from it and classifies a
console request by it. ``scripts/config_syntax_diagram.py`` draws it.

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
    STABLE_JSON_HELP, Alt, Arg, CommandSyntax, Flag, Grammar, Many1, Opt, Option, Refusal, Scoped, Section, Seq, Track,
)

from .authorization import CURATED_HOST_RECOMMENDATIONS
from .manifest_document import RECOMMENDATION_NAMES
from .values import LAUNCHER_VALUE_NAMES

__all__ = ["CONFIG"]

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
