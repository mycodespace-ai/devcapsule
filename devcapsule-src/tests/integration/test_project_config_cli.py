"""Integration tests of ``devcapsule project config`` as a developer and a project owner type it.

The command line answers three questions: how to add, change or remove a
setting; the same for a host access, with its security implications; and
the same for software, for this checkout, as the project's requirement,
and as the project's offer. ``show --choices`` names what can be chosen.

Every test starts the real program, ``sys.executable -m devcapsule``, in an
environment it builds: a project made by ``project init`` under the test's
directory and a named home beside it. The project requires Node and offers
browser automation; its checkout has the Xfce terminal as its IDE. No
command here launches a capsule, downloads anything or reaches the network.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import pty
import re
import subprocess
import sys
import termios
import time
from typing import Any

import pytest

from devcapsule.cli_grammar import brief
from devcapsule.configuration.config_grammar import ADVANCED, CONFIG
from devcapsule.configuration.file_formats import render_toml
from devcapsule.configuration.storage import load_toml

pytestmark = pytest.mark.integration


@dataclass(frozen=True)
class Project:
    """One project with its named home, and the ``config`` commands run on it."""

    root: Path
    home: Path
    environment: dict[str, str]

    def devcapsule(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        """``devcapsule project --path ROOT ARGUMENTS``, with standard error kept apart from standard output."""
        return subprocess.run(
            [sys.executable, "-m", "devcapsule", "project", "--path", str(self.root), *arguments],
            cwd=self.root, env=self.environment, capture_output=True, text=True, timeout=300, check=False,
        )

    def config(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return self.devcapsule("config", *arguments)

    def given(self, *arguments: str) -> None:
        """Run a ``config`` command that a test's precondition needs; it must succeed."""
        result = self.config(*arguments)
        assert result.returncode == 0, result.stderr

    @property
    def record(self) -> Path:
        """The checkout's record in the named home."""
        (found,) = self.home.rglob("devcapsule.checkout.toml")
        return found

    def checkout(self) -> dict[str, Any]:
        """The checkout's record as it is on disk."""
        return dict(load_toml(self.record))

    def manifest(self) -> dict[str, Any]:
        """The project's manifest as it is on disk."""
        return dict(load_toml(self.root / ".devcapsule" / "devcapsule.toml"))

    def files(self) -> dict[Path, bytes]:
        """Every file of the project and of the home, with its bytes: what a command may have written."""
        return {path: path.read_bytes() for base in (self.root, self.home) for path in base.rglob("*") if path.is_file()}

    def project_files(self) -> dict[Path, bytes]:
        """Every file of the project, with its bytes: what an unscoped command must leave untouched."""
        return {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}


@pytest.fixture
def project(tmp_path: Path) -> Project:
    """A project that requires Node and offers browser automation, with the Xfce terminal chosen and the
    locked base authorized for its one checkout."""
    root = tmp_path / "project"
    root.mkdir()
    home = tmp_path / "devcapsule-home"
    project = Project(root, home, {"PATH": os.defpath, "HOME": str(tmp_path / "home"),
                                   "DEVCAPSULE_CONFIG_HOME": str(home), "PYTHONDONTWRITEBYTECODE": "1"})
    created = project.devcapsule(
        "init", "--require", "node", "--offer", "browser-automation", "--ide", "xfce4-terminal",
        "--authorize", "base-image", "default", "--creator", "mailto:owner@example.test",
    )
    assert created.returncode == 0, created.stderr
    return project


# The help: the commands by purpose.


def test_the_help_groups_the_commands_by_purpose(project: Project) -> None:
    """``config --help`` prints the commands under what they are for, in the order see, settings, software,
    host access, project. It leaves out the advanced commands and the earlier spellings, and says more exists."""
    result = project.config("--help")
    assert result.returncode == 0
    blocks = [(title, list(dict.fromkeys(row.split()[0] for row in rows.splitlines())))
              for title, rows in re.findall(r"^([^ \n][^\n]*):\n((?:  [^\n]+\n)+)", result.stdout, re.MULTILINE)
              if title != "options"]
    assert [title for title, _commands in blocks] == [
        *(section.title for section in CONFIG.sections), CONFIG.project_title,
    ]
    assert blocks[:-1] == [(section.title, [command.name for command in section.commands])
                           for section in CONFIG.sections]
    assert "docker-args" not in result.stdout and "  omit" not in result.stdout
    assert result.stdout.rstrip().endswith("Additional commands or options are available with --help --advanced.")


def test_advanced_help_adds_the_advanced_commands_and_each_earlier_spelling_with_its_replacement(project: Project) -> None:
    """``config --help --advanced`` lists the environment, Docker-argument, approval, trust and console
    commands, and the earlier spellings that are still accepted, each with the command that replaced it."""
    result = project.config("--help", "--advanced")
    assert result.returncode == 0
    assert "\nAdvanced:\n  env set NAME [VALUE] " in result.stdout
    advanced = result.stdout.split("\nAdvanced:\n")[1].split("\n\n")[0].splitlines()
    assert [line.split("  ")[1] for line in advanced] == [
        brief(command, track) for command in ADVANCED.sections[0].commands for track in command.tracks]
    assert "capabilities" not in result.stdout
    assert "\nEarlier spellings, still accepted:\n  omit CAPABILITY        Now 'remove CAPABILITY'.\n" in result.stdout
    assert "Additional commands or options" not in result.stdout


# Settings: set, forget.


def test_set_given_a_host_access_is_refused_with_the_commands_that_change_it(project: Project) -> None:
    """A host access is not a setting: ``set network host`` records nothing and answers with what ``network``
    is and the three commands that change it."""
    before = project.files()
    result = project.config("set", "network", "host")
    assert result.returncode == 2
    assert ("'network' is a host access, with security implications; 'config set' does not change it. "
            "Use 'devcapsule project config authorize network host' or 'devcapsule project config deny network' "
            "or 'devcapsule project config forget network'.") in result.stderr
    assert project.files() == before


def test_authorize_given_a_setting_is_refused_with_the_commands_that_change_it(project: Project) -> None:
    """A setting is not a host access: ``authorize memory 6g`` records nothing and names ``set`` and ``forget``."""
    before = project.files()
    result = project.config("authorize", "memory", "6g")
    assert result.returncode == 2
    assert ("'memory' is a setting; 'config authorize' does not change it. Use 'devcapsule project config set "
            "memory SIZE' or 'devcapsule project config forget memory'.") in result.stderr
    assert project.files() == before


def test_forget_returns_a_setting_to_its_default(project: Project) -> None:
    """``forget`` removes the checkout's answer for a value; the record no longer holds it and the project's
    files are untouched."""
    shared = project.project_files()
    project.given("set", "memory", "6g")
    assert project.checkout()["configuration"]["values"] == {"memory": "6GiB"}
    result = project.config("forget", "memory")
    assert result.returncode == 0 and result.stdout.startswith("Forgot memory for this checkout")
    assert "memory" not in project.checkout().get("configuration", {}).get("values", {})
    assert project.project_files() == shared


def test_forget_removes_the_answer_for_a_host_access(project: Project) -> None:
    """``forget`` removes a recorded grant; the access returns to its secure default and the project's files
    are untouched."""
    shared = project.project_files()
    project.given("authorize", "network", "host")
    assert project.checkout()["authorization"]["network"]["value"] == "host"
    result = project.config("forget", "network")
    assert result.returncode == 0 and result.stdout.startswith("Forgot network for this checkout.")
    assert "network" not in project.checkout()["authorization"]
    assert project.project_files() == shared


def test_forget_returns_a_bound_host_directory_to_the_managed_default(project: Project, tmp_path: Path) -> None:
    """``forget`` removes a host directory bound to a state slot, as the earlier ``unbind`` did, leaving the
    project's files untouched."""
    state = tmp_path / "state"
    state.mkdir()
    shared = project.project_files()
    project.given("bind", "home", f"host-directory:{state}")
    assert project.checkout()["configuration"]["bindings"]["host-directory"] == {"home": str(state)}
    result = project.config("forget", "home")
    assert result.returncode == 0 and result.stdout.startswith("Unbound home for this checkout; the managed default applies.")
    assert project.checkout().get("configuration", {}).get("bindings", {}).get("host-directory", {}) == {}
    assert project.project_files() == shared


def test_forget_of_a_name_without_an_answer_is_refused_and_writes_nothing(project: Project) -> None:
    """A name with no recorded answer, known or mistyped, is never reported as forgotten."""
    before = project.files()
    result = project.config("forget", "netwrok")
    assert result.returncode == 2 and "'netwrok' has no recorded answer for this checkout." in result.stderr
    assert project.files() == before


def test_interactive_track_applies_the_confirmed_recommendation(project: Project) -> None:
    """The bulk authorization track accepts a real terminal confirmation and saves the checkout grant."""
    project.given("authorize", "network", "host", "--recommended", "--because", "test project")
    master, slave = pty.openpty()
    with os.fdopen(master, "wb", buffering=0) as keyboard, os.fdopen(slave, "rb") as terminal:
        with subprocess.Popen([sys.executable, "-m", "devcapsule", "project", "--path", str(project.root),
                               "config", "authorize", "--all-recommended"], cwd=project.root, env=project.environment, stdin=terminal,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as process:
            try:
                # The command flushes pending input when it switches to single-key input.
                deadline = time.monotonic() + 30
                while process.poll() is None and termios.tcgetattr(terminal)[3] & termios.ICANON:
                    if time.monotonic() >= deadline:
                        pytest.fail("The command did not request a confirmation key.")
                    time.sleep(0.02)
                keyboard.write(b"y")
                _, error = process.communicate(timeout=30)
            finally:
                if process.poll() is None:
                    process.kill()
    assert process.returncode == 0, error
    assert project.checkout()["authorization"]["network"]["value"] == "host"


# Software for this checkout: add, remove.


def test_add_brings_in_software_the_project_did_not_declare(project: Project) -> None:
    """``add`` records a capability of the catalog as this checkout's own; the manifest is unchanged."""
    manifest = project.manifest()
    result = project.config("add", "graphviz")
    assert result.returncode == 0
    assert project.checkout()["capabilities"]["selected"] == ["graphviz", "xfce4-terminal"]
    assert project.manifest() == manifest


def test_add_takes_several_capabilities(project: Project) -> None:
    """``add`` takes more than one capability in one command."""
    result = project.config("add", "graphviz", "maven")
    assert result.returncode == 0
    assert project.checkout()["capabilities"]["selected"] == ["graphviz", "maven", "xfce4-terminal"]


def test_add_of_several_changes_nothing_when_one_is_unknown(project: Project) -> None:
    """The capabilities of one ``add`` are taken all or none: an unknown name refuses the command and the
    known one is not recorded."""
    before = project.files()
    result = project.config("add", "graphviz", "no-such-tool")
    assert result.returncode == 2 and "no-such-tool" in result.stderr
    assert project.files() == before


def test_remove_takes_back_a_checkouts_own_addition(project: Project) -> None:
    """``remove`` of a capability this checkout added removes it from the selection."""
    project.given("add", "graphviz")
    result = project.config("remove", "graphviz")
    assert result.returncode == 0
    assert project.checkout()["capabilities"]["selected"] == ["xfce4-terminal"]


def test_remove_leaves_out_software_the_project_offers(project: Project) -> None:
    """``remove`` of an offer records that this checkout leaves it out; the project still offers it."""
    result = project.config("remove", "browser-automation")
    assert result.returncode == 0
    assert project.checkout()["capabilities"]["without"] == ["browser-automation"]
    assert project.manifest()["capabilities"]["optional"] == ["browser-automation"]


def test_add_brings_back_an_offer_this_checkout_left_out(project: Project) -> None:
    """``add`` of an offer the checkout left out returns it, as the earlier ``restore`` did."""
    project.given("remove", "browser-automation")
    result = project.config("add", "browser-automation")
    assert result.returncode == 0
    assert project.checkout()["capabilities"]["without"] == []


def test_remove_of_a_requirement_is_refused_with_the_projects_reason(project: Project) -> None:
    """A checkout cannot leave out what the project requires; the refusal gives the owner's reason."""
    project.given("add", "graphviz", "--required", "--because", "architecture diagrams")
    before = project.files()
    result = project.config("remove", "graphviz")
    assert result.returncode == 2
    assert "Required capability 'graphviz' cannot be omitted: the project requires it (architecture diagrams)." in result.stderr
    assert project.files() == before


def test_add_of_software_the_project_already_requires_is_refused(project: Project) -> None:
    """Software the project requires is already part of every checkout; adding it changes nothing and says so."""
    before = project.files()
    result = project.config("add", "node")
    assert result.returncode == 2
    assert "'node' is already part of this checkout: the project requires it." in result.stderr
    assert project.files() == before


def test_add_given_an_ide_names_the_ide_command(project: Project) -> None:
    """An IDE is chosen, one for a checkout, never added beside another."""
    result = project.config("add", "python-ide")
    assert result.returncode == 2 and "Choose an IDE with 'config ide python-ide'." in result.stderr


# Software for everyone: --required, --offered.


def test_add_required_declares_a_requirement_with_its_reason(project: Project) -> None:
    """``add --required`` writes the capability and the owner's reason to the project's manifest."""
    result = project.config("add", "graphviz", "--required", "--because", "architecture diagrams")
    assert result.returncode == 0 and result.stdout.startswith("Required graphviz;")
    capabilities = project.manifest()["capabilities"]
    assert capabilities["required"] == ["node", "graphviz"] and capabilities["reasons"] == {"graphviz": "architecture diagrams"}


def test_add_required_takes_a_minimum_version(project: Project) -> None:
    """A requirement may carry a minimum, written as part of the name."""
    result = project.config("add", "python>=3.12", "--required")
    assert result.returncode == 0
    assert project.manifest()["capabilities"]["required"] == ["node", "python>=3.12"]


def test_add_offered_declares_an_offer(project: Project) -> None:
    """``add --offered`` writes the capability among those a developer may leave out."""
    result = project.config("add", "graphviz", "--offered")
    assert result.returncode == 0 and result.stdout.startswith("Offered graphviz;")
    assert project.manifest()["capabilities"]["optional"] == ["browser-automation", "graphviz"]


def test_a_preview_of_a_project_change_writes_nothing(project: Project) -> None:
    """``--preview`` shows the result of a change to the project and leaves every file as it was."""
    before = project.files()
    result = project.config("add", "graphviz", "--required", "--preview")
    assert result.returncode == 0
    assert result.stdout.splitlines()[:2] == ["Preview; nothing written.", "Required: node graphviz"]
    assert project.files() == before


def test_remove_required_removes_the_projects_requirement(project: Project) -> None:
    """``remove --required`` takes the capability out of the project's requirements."""
    project.given("add", "graphviz", "--required")
    result = project.config("remove", "graphviz", "--required")
    assert result.returncode == 0
    assert project.manifest()["capabilities"]["required"] == ["node"]


def test_remove_offered_removes_the_projects_offer(project: Project) -> None:
    """``remove --offered`` takes the capability out of the project's offers."""
    result = project.config("remove", "browser-automation", "--offered")
    assert result.returncode == 0
    assert "optional" not in project.manifest()["capabilities"]


def test_remove_under_the_wrong_scope_is_refused_and_names_the_right_one(project: Project) -> None:
    """A requirement is never removed as an offer: the refusal names the command that removes it, and the
    manifest is unchanged."""
    before = project.files()
    result = project.config("remove", "node", "--offered")
    assert result.returncode == 2
    assert ("node: required by this project, not offered. Remove with 'devcapsule project config remove node "
            "--required'. Nothing changed.") in result.stderr
    assert project.files() == before


# Recommendations: --recommended.


def test_set_recommended_records_the_projects_recommendation_with_its_reason(project: Project) -> None:
    """``set --recommended`` writes a memory recommendation and the owner's reason to the manifest, and
    leaves the checkout's own answer alone."""
    checkout = project.checkout()
    result = project.config("set", "memory", "6g", "--recommended", "--because", "the index is 4 GB")
    assert result.returncode == 0 and result.stdout.startswith("Recommended memory = 6GiB")
    assert project.manifest()["recommendations"] == {"memory": "6GiB", "reasons": {"memory": "the index is 4 GB"}}
    assert project.checkout() == checkout


def test_set_recommended_given_a_host_access_names_the_authorize_command(project: Project) -> None:
    """Only memory and cpus are recommended with ``set``; a host access is recommended with ``authorize``."""
    before = project.files()
    result = project.config("set", "network", "host", "--recommended")
    assert result.returncode == 2
    assert "'network' is a host access, with security implications; 'config set --recommended' does not change it." in result.stderr
    assert project.files() == before


def test_ide_recommended_records_the_projects_ide_and_keeps_the_checkouts_own(project: Project) -> None:
    """``ide --recommended`` writes the project's IDE recommendation; this checkout keeps the IDE it chose."""
    result = project.config("ide", "python-ide", "--recommended")
    assert result.returncode == 0 and result.stdout.startswith("Recommended ide = python-ide")
    assert project.manifest()["recommendations"] == {"ide": "python-ide"}
    assert project.checkout()["capabilities"]["selected"] == ["xfce4-terminal"]


def test_use_recommended_records_the_projects_provider(project: Project) -> None:
    """``use --recommended`` writes the provider the project suggests for a capability several can provide."""
    result = project.config("use", "frontend-ide", "vscode", "--recommended")
    assert result.returncode == 0
    assert project.manifest()["capabilities"]["resolution"] == {"frontend-ide": "vscode"}


def test_use_default_recommended_removes_the_projects_provider(project: Project) -> None:
    """``use CAPABILITY default --recommended`` removes the provider recommendation."""
    project.given("use", "frontend-ide", "vscode", "--recommended")
    result = project.config("use", "frontend-ide", "default", "--recommended")
    assert result.returncode == 0
    assert "resolution" not in project.manifest()["capabilities"]


def test_authorize_recommended_records_a_recommendation_and_grants_nothing(project: Project) -> None:
    """``authorize --recommended`` writes the project's recommendation with its justification. The checkout
    that ran it is granted nothing: its record holds no answer for the access."""
    result = project.config("authorize", "network", "host", "--recommended", "--because", "host-bound services")
    assert result.returncode == 0 and "a recommendation grants nothing" in result.stdout
    assert project.manifest()["host"]["network"]["mode"]["recommended"] == {
        "value": "host", "justification": "host-bound services"}
    assert "network" not in project.checkout()["authorization"]


def test_authorize_recommended_refuses_an_access_that_is_each_developers_alone(project: Project) -> None:
    """Host X11 is never a project recommendation; the refusal lists the accesses a project can recommend."""
    before = project.files()
    result = project.config("authorize", "host-x11", "true", "--recommended", "--because", "x")
    assert result.returncode == 2
    assert ("A project can recommend docker-daemon, network, development-sudo, host-browser; "
            "'host-x11' is each developer's alone to grant.") in result.stderr
    assert project.files() == before


def test_forget_recommended_removes_the_projects_recommendation(project: Project) -> None:
    """``forget --recommended`` removes a recommendation from the manifest."""
    project.given("set", "memory", "6g", "--recommended")
    result = project.config("forget", "memory", "--recommended")
    assert result.returncode == 0 and result.stdout.startswith("Recommendation removed: memory.")
    assert "recommendations" not in project.manifest()


def test_forget_recommended_given_software_names_the_use_command(project: Project) -> None:
    """A provider recommendation is removed with ``use``; ``forget --recommended`` says so and writes nothing."""
    before = project.files()
    result = project.config("forget", "frontend-ide", "--recommended")
    assert result.returncode == 2
    assert "'devcapsule project config use frontend-ide default --recommended'" in result.stderr
    assert project.files() == before


# The environment the project asks for.


def test_env_add_required_declares_a_variable_every_developer_supplies(project: Project) -> None:
    """``env add --required`` writes the variable's name and the owner's reason to the manifest, never a value."""
    result = project.config("env", "add", "POSTGRES_HOST", "--required", "--because", "the owner supplies the database")
    assert result.returncode == 0
    assert project.manifest()["environment"] == {"required": {"POSTGRES_HOST": {"reason": "the owner supplies the database"}}}


def test_env_add_without_a_scope_names_the_command_for_a_developers_own_value(project: Project) -> None:
    """``env add`` declares what the project asks; without a scope it is refused and points to ``env set``."""
    before = project.files()
    result = project.config("env", "add", "POSTGRES_HOST")
    assert result.returncode == 2 and "'devcapsule project config env set NAME VALUE'" in result.stderr
    assert project.files() == before


def test_env_remove_removes_the_declaration(project: Project) -> None:
    """``env remove`` takes the variable out of the project's declarations."""
    project.given("env", "add", "POSTGRES_HOST", "--offered")
    result = project.config("env", "remove", "POSTGRES_HOST")
    assert result.returncode == 0
    assert "environment" not in project.manifest()



def test_docker_args_set_saves_the_tokens_after_the_terminator_as_they_are(project: Project) -> None:
    """``docker-args set -- OPTIONS`` saves Docker's options unread, help flags, a second ``--`` and an option
    the launcher also has among them, and ``docker-args list --json`` gives them back in order."""
    options = ["--label", "team=maintenance", "-h", "sandbox", "--publish", "127.0.0.1:8080:80",
               "--label", "--json", "--", "--help"]
    result = project.config("docker-args", "set", "--", *options)
    assert result.returncode == 0, result.stderr
    listed = project.config("docker-args", "list", "--json")
    assert json.loads(listed.stdout)["arguments"] == options


@pytest.mark.parametrize(("arguments", "sentence"), [
    (("docker-args", "set"), "Give the Docker options after '--'; 'docker-args clear' removes the saved ones."),
    (("docker-args", "set", "--publish", "127.0.0.1:8080:80"), "unrecognized arguments: --publish"),
    (("env", "set", "TOKEN", "secret", "--from-host"), "Give VALUE or --from-host, not both."),
])
def test_an_advanced_command_refuses_a_line_outside_its_grammar_and_writes_nothing(
        project: Project, arguments: tuple[str, ...], sentence: str) -> None:
    """A line that the grammar of an advanced command does not derive exits 2 with the grammar's sentence
    and the usage line, and no file of the project or of the home changes."""
    before = project.files()
    result = project.config(*arguments)
    assert result.returncode == 2 and sentence in result.stderr and "usage: devcapsule project config" in result.stderr
    assert project.files() == before


@pytest.mark.parametrize(("arguments", "sentence"), [
    (("require", "env", "TOKEN", "--unverified"), "--unverified applies to capabilities, not 'config require env'."),
    (("offer", "env", "TOKEN", "--unverified"), "--unverified applies to capabilities, not 'config offer env'."),
    (("drop", "env", "TOKEN", "--unverified"), "--unverified applies to capabilities, not 'config drop env'."),
    (("capabilities", "--local", "python-ide", "--preview"),
     "devcapsule project config capabilities --local is retired; "
     "use 'devcapsule project config ide IDE or config add CAPABILITY'."),
    (("--advanced", "capabilities", "--local", "python-ide"), "--advanced belongs to group help. Give it with --help."),
])
def test_retired_and_owner_environment_refusals_name_the_cause_and_write_nothing(
        project: Project, arguments: tuple[str, ...], sentence: str) -> None:
    """``--unverified`` is refused on ``require|offer|drop env``, a retired ``capabilities`` flag names its
    replacement even beside ``--preview``, and ``--advanced`` on the group is refused before leaf dispatch."""
    before = project.files()
    result = project.config(*arguments)
    assert result.returncode == 2 and sentence in result.stderr
    assert project.files() == before


# What can be chosen: show --choices.


def test_show_choices_lists_every_name_by_kind_and_writes_nothing(project: Project) -> None:
    """``show --choices`` prints a block for each kind, headed by the commands of the kind, with the values a
    name permits and what the project says about it. It writes nothing."""
    before = project.files()
    result = project.config("show", "--choices")
    lines = result.stdout.splitlines()
    assert result.returncode == 0
    assert "Settings: set NAME VALUE, forget NAME" in lines
    assert "Software: add NAME, remove NAME; use NAME COMPONENT where several provide it" in lines
    assert "Host access, with security implications: authorize NAME VALUE, deny NAME, forget NAME" in lines
    assert any(line.split()[:4] == ["network", "host", "|", "bridge"] for line in lines)
    assert any(line.split()[:3] == ["node", "requires", "it"] for line in lines)
    assert project.files() == before


def test_show_choices_of_one_name_says_what_a_grant_exposes_and_each_command(project: Project) -> None:
    """``show --choices NAME`` prints one name in full: its values, what the listing reports now, what a
    grant exposes, and the commands for this checkout and for the project."""
    result = project.config("show", "--choices", "network")
    assert result.returncode == 0
    assert result.stdout.splitlines()[:3] == [
        "network: host access, with security implications", "  Values: host | bridge", "  Now: bridge [secure default]"]
    assert "  Grants: Share the host network namespace with the capsule" in result.stdout
    assert "    devcapsule project config authorize network host\n    devcapsule project config deny network\n" in result.stdout
    assert '    devcapsule project config authorize network host --recommended --because "REASON"' in result.stdout


def test_show_choices_of_an_unknown_name_offers_the_nearest(project: Project) -> None:
    """A name nothing has is refused with the close names and the command that lists every name."""
    result = project.config("show", "--choices", "docker")
    assert result.returncode == 2
    assert ("Nothing named 'docker' can be chosen on this project. Did you mean 'docker-cli' or 'docker-daemon'? "
            "List every name with 'devcapsule project config show --choices'.") in result.stderr


# The listing names the current commands.


def test_an_answer_the_project_no_longer_declares_is_listed_with_forget(project: Project) -> None:
    """A recorded value that the project does not declare is pending in the listing, and the command that
    settles it is ``forget``."""
    record = project.checkout()
    record.setdefault("configuration", {}).setdefault("values", {})["retired.knob"] = "on"
    project.record.write_text(render_toml(record), encoding="utf-8")
    listing = json.loads(project.config("show", "--json").stdout)
    (row,) = [row for row in listing["rows"] if row["name"] == "retired.knob"]
    assert row["pending"] == "not declared by this project"
    assert row["command"].endswith("config forget retired.knob")


def test_forget_removes_an_answer_the_project_no_longer_declares(project: Project) -> None:
    """``forget`` settles what the listing reports: the undeclared value leaves the record."""
    record = project.checkout()
    record.setdefault("configuration", {}).setdefault("values", {})["retired.knob"] = "on"
    project.record.write_text(render_toml(record), encoding="utf-8")
    result = project.config("forget", "retired.knob")
    assert result.returncode == 0 and "Forgot the obsolete value retired.knob" in result.stdout
    assert "retired.knob" not in project.checkout().get("configuration", {}).get("values", {})


# The earlier spellings are still accepted.


@pytest.mark.parametrize("given,earlier", [
    ((), ("omit", "browser-automation")),
    ((("remove", "browser-automation"),), ("restore", "browser-automation")),
    ((), ("require", "graphviz")),
    ((), ("offer", "graphviz")),
    ((), ("drop", "browser-automation")),
    ((), ("recommend", "memory", "6g")),
    ((("set", "memory", "6g"),), ("set", "memory", "default")),
])
def test_an_earlier_spelling_is_still_accepted(project: Project, given: tuple[tuple[str, ...], ...], earlier: tuple[str, ...]) -> None:
    """A command spelled as before this grammar still succeeds, so that a script and a console built into an
    earlier image keep working; the advanced help names its replacement."""
    for arguments in given:
        project.given(*arguments)
    result = project.config(*earlier)
    assert result.returncode == 0, result.stderr


def test_unbind_is_still_accepted_for_a_bound_directory(project: Project, tmp_path: Path) -> None:
    """``unbind``, the earlier spelling of ``forget`` for a binding, still returns a slot to its default."""
    state = tmp_path / "state"
    state.mkdir()
    project.given("bind", "home", f"host-directory:{state}")
    result = project.config("unbind", "home")
    assert result.returncode == 0 and result.stdout.startswith("Unbound home for this checkout")


def test_choices_refuses_an_interrupted_activation_without_repair(project: Project) -> None:
    """Discovery preserves the activation journal and directs the developer to recovery."""
    journal = project.record.with_suffix(".activation.toml")
    journal.write_text("pending = true\n")
    before = project.files()
    result = project.config("show", "--choices")
    assert result.returncode == 2 and "activation needs recovery" in result.stderr
    assert project.files() == before


def test_choices_without_a_record_lists_settings_without_registering(project: Project) -> None:
    """A project without a checkout selection can discover choices without creating a record."""
    project.record.unlink()
    before = project.files()
    result = project.config("show", "--choices", "memory")
    assert result.returncode == 0 and "set memory SIZE" in result.stdout
    assert project.files() == before


def test_choices_distinguishes_two_answers_with_the_same_name(project: Project) -> None:
    """A setting and an environment variable each show their own effective answer."""
    project.given("env", "add", "memory", "--offered")
    project.given("set", "memory", "3g")
    result = project.config("show", "--choices", "memory")
    assert result.returncode == 0, result.stderr
    setting, environment = result.stdout.split("memory: environment variable")
    assert "Now: 3GiB" in setting and "Now: unset" in environment


def test_forgetting_an_unanswered_setting_preserves_the_record(project: Project) -> None:
    """An unanswered setting reports no change and leaves the existing file in place."""
    record = project.record
    with record.open("rb") as original:
        result = project.config("forget", "cpus")
        assert result.returncode == 0 and "nothing changed" in result.stdout
        assert os.path.samestat(os.fstat(original.fileno()), record.stat())


@pytest.mark.parametrize("name,binding", [("home", True), ("github-ssh", False)])
def test_forget_preserves_answers_when_the_name_is_ambiguous(project: Project, name: str, binding: bool) -> None:
    """An obsolete value can share a name with a binding or retired grant. Ambiguity preserves both answers."""
    checkout = project.checkout()
    config = checkout.setdefault("configuration", {})
    config.setdefault("values", {})[name] = "old value"
    if binding:
        config.setdefault("bindings", {})["host-directory"] = {name: str(project.root)}
    else:
        checkout.setdefault("authorization", {})["ssh-proxy"] = {"value": False}
    project.record.write_text(render_toml(checkout))
    before = project.files()
    result = project.config("forget", name)
    assert result.returncode == 2 and "matches several checkout answers" in result.stderr
    assert project.files() == before


def test_forget_uses_the_retired_spelling_only_for_an_access(project: Project) -> None:
    """A value with a retired access name can be forgotten when no access answer shares that name."""
    checkout = project.checkout()
    checkout.setdefault("configuration", {}).setdefault("values", {})["github-ssh"] = "old"
    project.record.write_text(render_toml(checkout))
    result = project.config("forget", "github-ssh")
    assert result.returncode == 0 and "Forgot the obsolete value github-ssh" in result.stdout
    assert "github-ssh" not in project.checkout()["configuration"]["values"]


@pytest.mark.parametrize("arguments", [
    ("use", "memory", "6g", "--recommended"), ("use", "node", "node", "--recommended"),
    ("ide", "frontend-ide", "--recommended", "--unverified"),
    ("set", "memory", "6g", "--because="), ("set", "memory", "6g", "--because", "the index"),
    ("set", "memory", "none", "--recommended", "--because", "unused"),
    ("add", "graphviz", "--required", "--offered"), ("authorize", "network", "host", "--recommended"),
    ("show", "--choices", "--json"), ("forget", "memory", "--preview", "--preview", "--recommended"),
])
def test_an_option_outside_its_purpose_writes_nothing(project: Project, arguments: tuple[str, ...]) -> None:
    """Provider commands require provider choices. Each option must affect the requested operation: a
    reason or a preview needs a project scope, the two scopes of software exclude one another, a host
    recommendation needs its reason, ``--choices`` is not JSON, and an option is given once. The command
    line's grammar refuses each; its sentences are tested with the grammar."""
    project.given("set", "memory", "2g", "--recommended")
    before = project.files()
    result = project.config(*arguments)
    assert result.returncode == 2, result.stdout
    assert project.files() == before


@pytest.mark.parametrize("scope,succeeds", [("--required", True), ("--offered", False)])
def test_remove_matches_a_requirement_by_its_other_name(project: Project, scope: str, succeeds: bool) -> None:
    """A scoped drop finds a requirement with a minimum by its canonical name and checks the scope."""
    project.given("remove", "browser-automation", "--offered")
    project.given("add", "playwright>=1.21", "--required")
    before = project.files()
    result = project.config("remove", "browser-automation", scope)
    if succeeds:
        assert result.returncode == 0, result.stderr
        assert project.manifest()["capabilities"]["required"] == ["node"]
    else:
        assert result.returncode == 2 and "--required" in result.stderr
        assert project.files() == before


@pytest.mark.parametrize("arguments", [
    ("remove", "browser-automation", "node"),
    ("remove", "browser-automation", "node", "--offered"),
    ("add", "graphviz", "missing-tool", "--required"),
])
def test_a_failed_batch_preserves_every_file(project: Project, arguments: tuple[str, ...]) -> None:
    """Failure on a later capability preserves the project and checkout as they were before the command."""
    before = project.files()
    result = project.config(*arguments)
    assert result.returncode == 2
    assert project.files() == before


def test_choices_ignores_an_offer_absent_from_this_catalog(project: Project) -> None:
    """An unfamiliar offer leaves other software discoverable and stays in the manifest."""
    manifest = project.manifest()
    manifest["capabilities"]["optional"].append("future-tool")
    (project.root / ".devcapsule/devcapsule.toml").write_text(render_toml(manifest))
    before = project.files()
    result = project.config("show", "--choices")
    assert result.returncode == 0 and "graphviz" in result.stdout and "future-tool" not in result.stdout
    assert project.files() == before


@pytest.mark.parametrize("arguments", [
    ("use", "frontend-ide", "vscode", "--recommended"),
    ("ide", "frontend-ide", "--recommended"), ("set", "cpus", "4", "--recommended"),
    ("forget", "memory", "--recommended"),
    ("authorize", "network", "host", "--recommended", "--because", "local service"),
    ("env", "add", "VARIABLE", "--offered"), ("remove", "node", "--required"),
    ("add", "graphviz", "--offered"), ("add", "graphviz", "--required", "--because", "architecture diagrams"),
])
def test_preview_preserves_the_project_and_home(project: Project, arguments: tuple[str, ...]) -> None:
    """Each shared command passes preview through to its writer and leaves all files intact."""
    if arguments[0] == "forget":
        project.given("set", "memory", "2g", "--recommended")
    before = project.files()
    result = project.config(*arguments, "--preview")
    assert result.returncode == 0 and "Preview" in result.stdout, result.stderr
    assert project.files() == before


def test_check_validates_a_candidate_manifest_and_lock_without_writing(project: Project) -> None:
    """``check --json --manifest --lock`` validates the candidate pair, reports that context, and writes nothing."""
    config = project.root / ".devcapsule"
    (lock,) = config.glob("*.lock")
    before = project.files()

    result = project.config("check", "--json", "--manifest", str(config / "devcapsule.toml"), "--lock", str(lock))

    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["context"] == "candidate contract"
    assert project.files() == before


def test_use_default_returns_a_checkouts_provider_to_the_default_without_editing_the_project(project: Project) -> None:
    """``use CAPABILITY default`` clears the checkout's provider choice and leaves the project's files untouched."""
    shared = project.project_files()
    project.given("ide", "frontend-ide")
    project.given("use", "frontend-ide", "vscode")
    assert project.checkout()["capabilities"]["providers"] == {"frontend-ide": "vscode"}

    result = project.config("use", "frontend-ide", "default")

    assert result.returncode == 0, result.stderr
    assert "providers" not in project.checkout()["capabilities"]
    assert project.project_files() == shared


def test_deny_records_a_checkouts_refusal_without_editing_the_project(project: Project) -> None:
    """``deny`` records the refusal on the checkout and leaves the project's files untouched."""
    shared = project.project_files()

    result = project.config("deny", "network")

    assert result.returncode == 0, result.stderr
    assert project.checkout()["authorization"]["network"]["value"] == "bridge"
    assert project.project_files() == shared


def test_environment_scope_help_says_who_supplies_the_value(project: Project) -> None:
    """The help distinguishes a required variable from one a developer may supply."""
    result = project.config("env", "add", "--help")
    assert result.returncode == 0
    assert "each developer must supply" in result.stdout
    assert "each developer may supply" in result.stdout
