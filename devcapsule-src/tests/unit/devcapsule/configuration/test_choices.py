"""Unit tests of ``devcapsule/configuration/choices.py``: what ``config show --choices`` answers.

Every test builds its manifest as a value and derives its lock from the
embedded catalog of linux-amd64; no file, no checkout record and no
environment is read. The catalog supplies the capability names used here:
``node``, a tool with one provider; ``frontend-ide``, an IDE that two
components provide; ``codex-agent``, whose component has a state directory
and a secret input.
"""
from __future__ import annotations

import re
import shlex
import tomllib
from typing import Any

import pytest

from devcapsule.cli_grammar import parse
from devcapsule.configuration.capabilities import CapabilityPolicy
from devcapsule.configuration.capability_selection import generate_lock
from devcapsule.configuration.choices import (
    KINDS, Choice, collect_choices, find_choices, other_commands, render_choice, render_choices,
)
from devcapsule.configuration.config_grammar import CONFIG
from devcapsule.configuration.file_formats import ProjectConfigurationError
from devcapsule.platforms import Platform
from devcapsule.resolution_matrix import MATRICES

AMD64 = MATRICES[Platform.LINUX_AMD64]
DESCRIPTIONS = {"node": "Node.js and npm.", "frontend-ide": "Web and frontend IDE."}


def project(**tables: Any) -> dict[str, Any]:
    """A schema-2 manifest that requires Node, with ``tables`` added or replaced."""
    manifest: dict[str, Any] = {
        "devcapsule-schema-version": 2,
        "project": {"name": "order", "slug": "order", "creator": "mailto:owner@example.test", "mount": "/workspace/order"},
        "capabilities": {"required": ["node"]},
    }
    manifest.update(tables)
    return manifest


def shared_lock(manifest: dict[str, Any]) -> dict[str, Any]:
    """The project's lock as ``project init`` generates it: no IDE, so no component of a checkout."""
    return generate_lock(CapabilityPolicy.read(manifest), AMD64)


def checkout_lock() -> dict[str, Any]:
    """A lock as a checkout with VSCodium and Codex composes it: an IDE and an agent with state and a secret."""
    return tomllib.loads(AMD64.resolve(["node", "frontend-ide", "codex-agent"]).render_lock())


def choices_of(manifest: dict[str, Any], lock: dict[str, Any] | None = None) -> dict[tuple[str, str], Choice]:
    """The choices of ``manifest``, by kind and name."""
    collected = collect_choices(manifest, shared_lock(manifest) if lock is None else lock, AMD64, DESCRIPTIONS)
    return {(choice.kind, choice.name): choice for choice in collected}


def test_memory_and_cpus_are_settings_of_every_project_with_their_commands_at_both_scopes() -> None:
    """A project that declares no value still offers ``memory`` and ``cpus``: each is set and forgotten for
    the checkout, and recommended and unrecommended for the project."""
    choices = choices_of(project())
    assert choices["setting", "memory"].commands == ("set memory SIZE", "forget memory")
    assert choices["setting", "memory"].project_commands == (
        'set memory SIZE --recommended [--because "REASON"]', "forget memory --recommended")
    assert choices["setting", "cpus"].commands == ("set cpus N", "forget cpus")


def test_a_recommended_memory_limit_is_reported_with_the_owners_reason() -> None:
    """The project's recommendation of a setting is stated on the setting, with the reason the owner gave."""
    manifest = project(recommendations={"memory": "6GiB", "reasons": {"memory": "the index is 4 GB"}})
    assert choices_of(manifest)["setting", "memory"].project == "recommends 6GiB: the index is 4 GB"


def test_a_declared_value_is_a_setting_that_says_its_type_and_that_none_leaves_it_out() -> None:
    """An optional value the project declares is listed with the words of its type and the ``none`` that omits it."""
    manifest = project(configuration={"values": {"build.jobs": {"type": "integer", "description": "Parallel jobs."}}})
    choice = choices_of(manifest)["setting", "build.jobs"]
    assert (choice.values, choice.summary) == ("a whole number, or none to leave it out", "Parallel jobs.")
    assert choice.commands == ("set build.jobs VALUE", "forget build.jobs")


def test_a_mandatory_declared_value_cannot_be_left_out_and_says_the_project_requires_it() -> None:
    """A value the project marks required permits no ``none``, and the choice says a value is required."""
    manifest = project(configuration={"values": {"api.url": {"type": "string", "required": True}}})
    choice = choices_of(manifest)["setting", "api.url"]
    assert (choice.values, choice.project) == ("text", "requires a value")


def test_a_declared_value_names_the_projects_recommendation() -> None:
    """A declared value with a recommendation reports the recommended value."""
    manifest = project(configuration={"values": {"api.url": {"type": "string", "recommended": "http://localhost"}}})
    assert choices_of(manifest)["setting", "api.url"].project == "recommends 'http://localhost'"


def test_the_projects_old_name_for_the_memory_limit_is_not_a_second_setting() -> None:
    """A declared value that carries the memory-limit effect is the old name of ``memory``: only ``memory`` is listed."""
    manifest = project(configuration={"values": {"runtime.memory-limit": {
        "type": "memory-size", "runtime-effect": "docker.memory-limit"}}})
    assert ("setting", "runtime.memory-limit") not in choices_of(manifest)


def test_software_the_project_does_not_declare_can_still_be_added_to_a_checkout() -> None:
    """A capability of the catalog that the project is silent about is a choice: added and removed for the
    checkout, required or offered for the project, with the catalog's description."""
    manifest = project(capabilities={"required": ["python"]})
    choice = choices_of(manifest)["software", "node"]
    assert (choice.summary, choice.project) == ("Node.js and npm.", "")
    assert choice.commands == ("add node", "remove node")
    assert choice.project_commands == (
        'add node --required [--because "REASON"]', 'add node --offered [--because "REASON"]',
        "remove node --required", "remove node --offered")


def test_a_requirement_reports_its_minimum_and_the_owners_reason() -> None:
    """Required software says so, with the minimum version and the reason the owner recorded."""
    manifest = project(capabilities={"required": ["node>=20"], "reasons": {"node": "the build"}})
    assert choices_of(manifest)["software", "node"].project == "requires it, 20 or newer: the build"


def test_an_offer_reports_that_the_project_offers_it() -> None:
    """Software the project offers says so; a developer may leave it out."""
    manifest = project(capabilities={"required": ["node"], "optional": ["codex-agent"]})
    assert choices_of(manifest)["software", "codex-agent"].project == "offers it"


def test_an_offer_this_catalog_does_not_know_is_not_a_choice() -> None:
    """A name the project offers and the catalog lacks cannot be chosen here: it is left out, and nothing is
    refused. The lock is the one a launcher that knows the catalog generated before the offer was added."""
    manifest = project(capabilities={"required": ["node"], "optional": ["tool-of-a-later-release"]})
    assert all(name != "tool-of-a-later-release" for _kind, name in choices_of(manifest, shared_lock(project())))


def test_an_ide_is_chosen_with_ide_and_lists_the_components_that_provide_it() -> None:
    """An IDE capability is its own kind: chosen with ``ide``, never added. One that two components provide
    lists them and the ``use`` commands, for the checkout and for the project."""
    choice = choices_of(project())["ide", "frontend-ide"]
    assert choice.values == " | ".join(AMD64.providers("frontend-ide"))
    assert choice.commands == ("ide frontend-ide", "use frontend-ide COMPONENT", "use frontend-ide default")
    assert choice.project_commands == (
        "ide frontend-ide --recommended", "forget ide --recommended",
        "use frontend-ide COMPONENT --recommended", "use frontend-ide default --recommended")


def test_the_recommended_ide_and_a_recommended_provider_are_reported() -> None:
    """The IDE the project recommends says so, and so does the provider the project recommends for it."""
    manifest = project(recommendations={"ide": "frontend-ide"})
    manifest["capabilities"]["resolution"] = {"frontend-ide": "vscode"}
    assert choices_of(manifest)["ide", "frontend-ide"].project == "recommends the provider vscode; recommends this IDE"


def test_a_host_access_lists_its_grant_and_its_refusal_and_what_the_grant_exposes() -> None:
    """Host networking permits ``host`` and ``bridge``; its summary is DevCapsule's statement of the exposure;
    it is authorized, denied and forgotten, and an owner may recommend it with a reason."""
    choice = choices_of(project())["access", "network"]
    assert choice.values == "host | bridge"
    assert choice.summary.startswith("Share the host network namespace with the capsule")
    assert choice.commands == ("authorize network host", "deny network", "forget network")
    assert choice.project_commands == (
        'authorize network host --recommended --because "REASON"', "forget network --recommended")


def test_a_recommended_host_access_keeps_the_exposure_and_adds_the_owners_reason() -> None:
    """When the project recommends an access, the summary still says what it exposes, and the project's
    statement carries the owner's justification."""
    manifest = project(host={"network": {"mode": {"recommended": {"value": "host", "justification": "host-bound services"}}}})
    choice = choices_of(manifest)["access", "network"]
    assert choice.summary.startswith("Share the host network namespace with the capsule")
    assert choice.project == "recommends host: host-bound services"


def test_host_x11_is_each_developers_alone_and_has_no_project_command() -> None:
    """An access outside the curated recommendations is granted per checkout only: no project command is offered."""
    choice = choices_of(project())["access", "host-x11"]
    assert (choice.values, choice.project_commands) == ("true | false", ())


def test_the_base_image_has_no_refusal() -> None:
    """The base image is mandatory: it is authorized or forgotten, and no ``deny`` command is offered."""
    assert choices_of(project())["access", "base-image"].commands == ("authorize base-image default", "forget base-image")


def test_a_lock_without_an_ide_has_no_binding_to_choose() -> None:
    """State directories and secret inputs belong to a checkout's components. A project lock without an IDE
    yields none, and nothing is refused."""
    assert all(kind != "binding" for kind, _name in choices_of(project()))


def test_a_checkouts_components_bring_their_state_directories_and_secret_inputs() -> None:
    """With an IDE and an agent in the lock, each state slot is bound to a host directory and the agent's
    secret input to the host variable its component names."""
    choices = choices_of(project(), checkout_lock())
    assert choices["binding", "home"].commands == ("bind home host-directory:PATH", "forget home")
    assert "Mounted read-write at /home/devcapsule" in choices["binding", "home"].summary
    assert choices["binding", "codex/openai-api-key"].commands == (
        "bind codex/openai-api-key host-environment:OPENAI_API_KEY", "forget codex/openai-api-key")


def test_environment_the_project_asks_for_is_listed_with_its_scope_and_reason() -> None:
    """An environment variable the project requires or offers is a choice whose value the developer supplies."""
    manifest = project(environment={"required": {"POSTGRES_HOST": {"reason": "the owner supplies the database"}},
                                    "optional": {"SMTP_HOST": {}}})
    choices = choices_of(manifest)
    assert choices["environment", "POSTGRES_HOST"].project == "requires it: the owner supplies the database"
    assert choices["environment", "SMTP_HOST"].project == "offers it"
    assert choices["environment", "POSTGRES_HOST"].commands[0] == "env set POSTGRES_HOST VALUE"


def test_choices_come_in_the_order_of_the_kinds() -> None:
    """The choices are ordered as :data:`KINDS` orders their kinds, the order the help presents them in."""
    manifest = project(environment={"required": {"POSTGRES_HOST": {}}})
    kinds = [choice.kind for choice in collect_choices(manifest, checkout_lock(), AMD64, DESCRIPTIONS)]
    assert kinds == sorted(kinds, key=KINDS.index) and set(kinds) == set(KINDS)


def test_find_choices_returns_every_kind_a_name_has() -> None:
    """A name that is both a setting and an environment variable the project asks for yields both choices."""
    setting = Choice("setting", "TOKEN", "text", "", ("set TOKEN VALUE",))
    variable = Choice("environment", "TOKEN", "a value", "", ("env set TOKEN VALUE",))
    assert find_choices((setting, variable, Choice("setting", "memory", "", "", ())), "TOKEN") == (setting, variable)


def test_find_choices_refuses_an_unknown_name_with_the_nearest_names() -> None:
    """A name nothing has is refused; the message offers the close names and the command that lists all."""
    known = (Choice("access", "docker-daemon", "", "", ()), Choice("access", "network", "", "", ()))
    with pytest.raises(ProjectConfigurationError, match="Nothing named 'docker' can be chosen.*Did you mean 'docker-daemon'.*show --choices"):
        find_choices(known, "docker")


def test_other_commands_names_the_kind_and_the_commands_that_do_change_the_name() -> None:
    """A host access given to ``set`` is answered with what it is and each command that changes it."""
    access = Choice("access", "network", "host | bridge", "", ("authorize network host", "deny network"))
    assert other_commands((access,), "network", ("setting",), "set") == (
        "'network' is a host access, with security implications; 'config set' does not change it. "
        "Use 'devcapsule project config authorize network host' or 'devcapsule project config deny network'.")


def test_other_commands_is_silent_when_the_command_takes_the_names_kind() -> None:
    """A name of a kind the command takes earns no pointer, even when another kind shares the name."""
    setting = Choice("setting", "TOKEN", "text", "", ("set TOKEN VALUE",))
    variable = Choice("environment", "TOKEN", "a value", "", ("env set TOKEN VALUE",))
    assert other_commands((variable, setting), "TOKEN", ("setting",), "set") is None


def test_other_commands_is_silent_for_an_unknown_name() -> None:
    """A name nothing has earns no pointer: the command's own refusal says more."""
    assert other_commands((Choice("setting", "memory", "", "", ()),), "nonsense", ("setting",), "set") is None


def test_render_choices_prints_a_block_per_kind_with_the_commands_of_the_kind() -> None:
    """Each kind that has choices is a block headed by its commands; a kind without choices has no block;
    the columns hold the name, the values, the project's statement and the first sentence of the summary."""
    rendered = render_choices((
        Choice("setting", "memory", "a size", "Hard limit. More words.", ("set memory SIZE",), (), "recommends 6GiB"),
        Choice("access", "network", "host | bridge", "Share the host network.", ("authorize network host",)),
    ))
    assert rendered.splitlines()[:3] == [
        "Settings: set NAME VALUE, forget NAME",
        "  NAME    VALUES  THE PROJECT      ABOUT",
        "  memory  a size  recommends 6GiB  Hard limit",
    ]
    assert "Host access, with security implications: authorize NAME VALUE, deny NAME, forget NAME" in rendered
    assert "Software:" not in rendered
    assert rendered.endswith("What the next launch uses now: devcapsule project config show")


def test_render_choice_prints_one_name_in_full_with_its_commands_at_both_scopes() -> None:
    """One access in full: its values, what the listing reports now, what a grant exposes, the project's
    statement, and each command with the command line that precedes it."""
    access = Choice("access", "network", "host | bridge", "Share the host network.",
                    ("authorize network host", "deny network"), ("forget network --recommended",), "recommends host: services")
    assert render_choice(access, now="bridge (secure default)").splitlines() == [
        "network: host access, with security implications",
        "  Values: host | bridge",
        "  Now: bridge (secure default)",
        "  Grants: Share the host network.",
        "  The project: recommends host: services",
        "  For this checkout:",
        "    devcapsule project config authorize network host",
        "    devcapsule project config deny network",
        "  For everyone on the project:",
        "    devcapsule project config forget network --recommended",
    ]


def test_render_choice_leaves_out_what_a_choice_does_not_have() -> None:
    """Software with one provider, unknown to the listing and to the project, prints its description and its
    checkout commands only."""
    assert render_choice(Choice("software", "node", "", "Node.js and npm.", ("add node", "remove node"))).splitlines() == [
        "node: software",
        "  About: Node.js and npm.",
        "  For this checkout:",
        "    devcapsule project config add node",
        "    devcapsule project config remove node",
    ]

def test_discovery_only_offers_deny_for_access_that_accepts_it() -> None:
    """A download requires an acquisition decision. Its choices omit the checkout host-access denial command."""
    manifest = project()
    lock = tomllib.loads(AMD64.resolve(["node", "vscode-ide"]).render_lock())
    assert "deny vscode-download" not in choices_of(manifest, lock)["access", "vscode-download"].commands


def test_every_command_a_choice_offers_is_a_line_of_the_grammar_in_the_scope_it_is_listed_under() -> None:
    """Each command of a choice, with or without its bracketed options, is derived by the grammar of
    ``project config``: a checkout command in the checkout's scope, a project command in the project's.
    The ``env`` commands are outside that grammar and are not read here."""
    manifest = project(
        capabilities={"required": ["node"], "optional": ["frontend-ide"]},
        configuration={"values": {"build.jobs": {"type": "integer", "description": "Parallel jobs."}}},
    )
    collected = collect_choices(manifest, checkout_lock(), AMD64, DESCRIPTIONS)

    offered = [(command, shared) for choice in collected
               for shared, commands in ((False, choice.commands), (True, choice.project_commands))
               for command in commands if not command.startswith("env ")]
    assert {command.split()[0] for command, _shared in offered} >= {"set", "forget", "ide", "add", "remove", "use",
                                                                    "authorize", "deny", "bind"}
    for command, shared in offered:
        for text in (re.sub(r"\[[^\]]*\]", "", command), command.replace("[", "").replace("]", "")):
            verb, *words = shlex.split(text)
            match = parse(CONFIG, CONFIG.command(verb), words)
            assert match.project is shared and not match.outside, command

