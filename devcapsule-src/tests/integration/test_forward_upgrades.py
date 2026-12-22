"""Version-set journeys through the CLI with controlled release, Docker and desktop services."""
from __future__ import annotations

from dataclasses import replace
import hashlib
from pathlib import Path
from types import SimpleNamespace
import subprocess
import sys

import pytest

from devcapsule.configuration.file_formats import render_toml
from devcapsule.configuration.storage import load_toml
from devcapsule.configuration.trust import BASE_REPOSITORY, HomeTrust, base_channel
from devcapsule.materialization import cache_root
from devcapsule.upgrade_catalog import publication
from devcapsule.configuration.capabilities import CapabilityPolicy
from devcapsule.configuration.capability_selection import generate_lock
from devcapsule.commands._run_flow import prepare_launch, RunFlags
from devcapsule.platforms import Platform
from devcapsule.resolution_matrix import MATRICES
from tests.integration.test_capability_policy import _run_project_command
from tests.test_environment_realization import base_image, completed_image

pytestmark = pytest.mark.integration
NEXT = BASE_REPOSITORY + "@sha256:" + "1" * 64


def invoke(root, *args):
    return _run_project_command(["project", "--path", str(root), *map(str, args)])


@pytest.fixture
def journey(tmp_path: Path, monkeypatch, request):
    """Use a real project and home. Only image storage, desktop and vendor responses are simulated."""
    for name in ("HOME", "XDG_STATE_HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME", "DEVCAPSULE_CONFIG_HOME"):
        monkeypatch.setenv(name, str(tmp_path / name))
    root = tmp_path / "project"
    config = root / ".devcapsule"
    config.mkdir(parents=True)
    policy = CapabilityPolicy(("python", "python-ide", *getattr(request, "param", ())))
    manifest = {"devcapsule-schema-version": 1, "project": {"creator": "mailto:test@example.org",
                "slug": "upgrade", "name": "Upgrade test", "mount": "/workspace/project"},
                "capabilities": {"required": list(policy.required)}}
    (config / "devcapsule.toml").write_text(render_toml(manifest))
    lock = generate_lock(policy, MATRICES[Platform.LINUX_AMD64])
    path = config / "devcapsule.linux-amd64.lock"
    path.write_text(render_toml(lock))
    for key, value in (("base-image", "default"), ("host-x11", "false")):
        subprocess.run([sys.executable, "-m", "devcapsule", "project", "--path", str(root),
                        "config", "authorize", key, value], check=True, capture_output=True)
    prepared = prepare_launch(root, RunFlags(), interactive=False, check_display=False)
    base = base_image(lock["base"]["reference"], "sha256:" + "a" * 64)
    base = replace(base, labels={**base.labels, "devcapsule.base.recipe-version": "11",
                                 "devcapsule.base.runtime": "launcher-supplied",
                                 "devcapsule.base.services": "python,node", "devcapsule.base.display": "contained"})
    image = completed_image()
    images = {base.reference: base, image.reference: image}
    state = SimpleNamespace(root=root, lock=path, original=path.read_bytes(), base=base, launched=[],
                            images=images, record=prepared.selected.checkout_path, prepared=[])
    runtime = tmp_path / "runtime"
    runtime.write_bytes(b"test launcher")
    def materialize(**kwargs):
        state.prepared.append(kwargs["artifact"])
        return image.reference, False
    monkeypatch.setattr("devcapsule.environment_realization.ensure_local_image", lambda ref, platform: images[ref])
    monkeypatch.setattr("devcapsule.environment_realization.required_local_image", images.__getitem__)
    monkeypatch.setattr("devcapsule.environment_realization.ensure_materialized_surface", materialize)
    monkeypatch.setattr("devcapsule.environment_realization.runtime_artifact", lambda platform: runtime)
    monkeypatch.setattr("devcapsule.runtime_artifact.runtime_artifact", lambda platform: runtime)
    monkeypatch.setattr("devcapsule.commands.project.run_pycharm", lambda options: state.launched.append(options) or 0)
    return state


def future_release(state, monkeypatch):
    catalog = publication()
    pin = catalog["platforms"]["linux-amd64"]["base"]
    pin.update(reference=NEXT, contract="ubuntu-24.04@12")
    monkeypatch.setattr("devcapsule.version_sets.read_json", lambda url: {"upgrade-catalog": catalog})
    state.images[NEXT] = replace(state.base, reference=NEXT, identity="sha256:" + "2" * 64,
                                 labels={**state.base.labels, "devcapsule.base.recipe-version": "12"})
    return pin


def test_new_base_selection_checks_consent_and_real_image_before_activation(journey, monkeypatch, capsys):
    """A new digest needs user approval, a compatible image and a successful build before activation."""
    s = journey
    assert invoke(s.root, "run") == 0
    before = s.record.read_bytes()
    future_release(s, monkeypatch)
    capsys.readouterr()
    assert invoke(s.root, "versions", "preview", "base", "latest") == 0
    identity = capsys.readouterr().out.split("Preview ", 1)[1].splitlines()[0]
    select = ("versions", "select", identity, "--unvalidated")
    assert invoke(s.root, *select) == 2
    assert "--authorize base-image default" in capsys.readouterr().err
    approve = (*select, "--authorize", "base-image", "default")
    s.images[NEXT] = replace(s.images[NEXT], labels=s.base.labels)
    assert invoke(s.root, *approve) == 2
    assert "lock declares" in capsys.readouterr().err
    assert s.record.read_bytes() == before
    future = s.images[NEXT]
    s.images[NEXT] = replace(future, labels={**future.labels, "devcapsule.base.recipe-version": "12"})
    assert invoke(s.root, *approve) == 0
    assert invoke(s.root, "run") == 0
    assert NEXT in capsys.readouterr().out
    assert invoke(s.root, "versions", "rollback", "--reacquire") == 0
    assert load_toml(s.record)["authorization"]["base-image"]["reference"] == s.base.reference
    assert s.lock.read_bytes() == s.original


def test_trusted_shared_refresh_shows_change_then_rechecks_cached_base(journey, monkeypatch, capsys):
    """A team update can start without another approval, but losing Python invalidates even a cache hit."""
    s = journey
    trust = HomeTrust().with_channel(base_channel())
    from devcapsule.configuration.storage import write_settings
    write_settings({"trust": trust.document()}, current={})
    assert invoke(s.root, "run") == 0
    pin = future_release(s, monkeypatch)
    lock = load_toml(s.lock)
    lock.update(base=pin)
    lock["capability-providers"] = {"python": []}
    lock["resolution-matrix-version"] = "embedded-999"
    s.lock.write_text(render_toml(lock))
    capsys.readouterr()
    assert invoke(s.root, "config", "check", "--lock", s.lock) == 0
    assert "verify the image" in capsys.readouterr().out
    assert invoke(s.root, "run") == 0
    assert "Software changes" in capsys.readouterr().out
    future = s.images[NEXT]
    s.images[NEXT] = replace(future, labels={**future.labels, "devcapsule.base.services": "node"})
    assert invoke(s.root, "run") == 2
    assert "python" in capsys.readouterr().err
    assert len(s.launched) == 2


def test_personal_ide_preview_pins_vendor_checksum_then_rolls_back(journey, tmp_path, monkeypatch, capsys):
    """An IDE update uses the selected vendor archive without touching the team lock."""
    s = journey
    assert invoke(s.root, "run") == 0
    sha = hashlib.sha256(b"future PyCharm").hexdigest()
    url = "https://download.jetbrains.com/python/pycharm-2099.1.tar.gz"
    metadata = {"PY": [{"version": "2099.1", "type": "release",
                         "downloads": {"linux": {"link": url, "checksumLink": url + ".sha256"}}}]}
    monkeypatch.setattr("devcapsule.version_sets.read_json", lambda source: metadata)
    monkeypatch.setattr("devcapsule.version_sets.read_metadata", lambda source, limit: sha.encode())
    capsys.readouterr()
    assert invoke(s.root, "versions", "preview", "pycharm", "latest") == 0
    identity = capsys.readouterr().out.split("Preview ", 1)[1].splitlines()[0]
    target = cache_root() / "artifacts" / "sha256" / sha
    assert not target.exists()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(b"future PyCharm")
    assert invoke(s.root, "versions", "select", identity, "--unvalidated") == 0
    assert invoke(s.root, "run") == 0
    assert "2099.1" in capsys.readouterr().out
    assert s.prepared[-1].sha256 == sha
    assert invoke(s.root, "versions", "rollback", "--reacquire") == 0
    assert invoke(s.root, "run") == 0
    assert s.lock.read_bytes() == s.original


def test_checkout_consent_for_one_digest_does_not_cover_a_team_update(journey, monkeypatch, capsys):
    """Without channel trust a new project digest waits for approval, and that approval covers no later digest."""
    s = journey
    assert invoke(s.root, "run") == 0
    lock = load_toml(s.lock)
    lock.update(base=future_release(s, monkeypatch))
    s.lock.write_text(render_toml(lock))
    capsys.readouterr()
    assert invoke(s.root, "config", "check", "--lock", s.lock) == 0
    assert NEXT in capsys.readouterr().out
    assert invoke(s.root, "run") != 0
    refusal = capsys.readouterr().err
    assert NEXT in refusal and "config authorize base-image default" in refusal
    assert len(s.launched) == 1
    assert invoke(s.root, "config", "authorize", "base-image", "default") == 0
    capsys.readouterr()
    assert invoke(s.root, "run") == 0
    assert "Software changes" in capsys.readouterr().out and len(s.launched) == 2
    later = BASE_REPOSITORY + "@sha256:" + "3" * 64
    s.images[later] = replace(s.images[NEXT], reference=later)
    lock["base"]["reference"] = later
    s.lock.write_text(render_toml(lock))
    assert invoke(s.root, "run") != 0
    assert later in capsys.readouterr().err and len(s.launched) == 2


def test_preview_of_the_selected_base_or_ide_offers_nothing_to_select(journey, monkeypatch, capsys):
    """A published pin equal to the current one is reported as current and leaves no preview to select."""
    s = journey
    assert invoke(s.root, "run") == 0
    before = s.record.read_bytes()
    pin = MATRICES[Platform.LINUX_AMD64].component_pins()["pycharm"]
    vendor = {"PY": [{"version": pin["version"], "type": "release",
                      "downloads": {"linux": {"link": pin["url"], "checksumLink": pin["url"] + ".sha256"}}}]}
    monkeypatch.setattr("devcapsule.version_sets.read_json",
                        lambda source: {"upgrade-catalog": publication()} if "release-manifest" in source else vendor)
    monkeypatch.setattr("devcapsule.version_sets.read_metadata", lambda source, limit: pin["sha256"].encode())
    for component in ("base", "pycharm"):
        capsys.readouterr()
        assert invoke(s.root, "versions", "preview", component, "latest") == 2
        result = capsys.readouterr()
        assert "already selected" in result.err and "versions select" not in result.out
    assert s.record.read_bytes() == before


@pytest.mark.parametrize("journey", [("codex-agent",)], indirect=True)
def test_codex_preview_accepts_future_family_but_checks_real_image_before_npm(journey, monkeypatch, capsys):
    """Codex can preview a compatible future base. A false recipe blocks even the first npm download."""
    from devcapsule.components.npm_channel import NpmChannel
    from devcapsule.configuration.storage import write_settings
    s = journey
    write_settings({"trust": HomeTrust().with_channel(base_channel()).document()}, current={})
    lock = load_toml(s.lock)
    lock["base"] = future_release(s, monkeypatch)
    s.lock.write_text(render_toml(lock))
    version = "9.8.7"
    binary = version + "-linux-x64"
    common = {"name": "@openai/codex", "dist": {"tarball": "https://registry.npmjs.org/codex/test.tgz",
                                               "integrity": "sha512-" + "A" * 86 + "=="}}
    responses = {"latest": {**common, "version": version, "engines": {"node": ">=16"},
                            "optionalDependencies": {"@openai/codex-linux-x64": "npm:@openai/codex@" + binary}},
                 binary: {**common, "version": binary, "os": ["linux"], "cpu": ["x64"]}}
    monkeypatch.setattr(NpmChannel, "_metadata", lambda self, key: responses[key])
    monkeypatch.setattr("devcapsule.version_sets.acquire_artifact", lambda *args: pytest.fail("unexpected download"))
    capsys.readouterr()
    assert invoke(s.root, "versions", "preview", "codex", "latest") == 0
    identity = capsys.readouterr().out.split("Preview ", 1)[1].splitlines()[0]
    before = s.record.read_bytes()
    s.images[NEXT] = replace(s.images[NEXT], labels=s.base.labels)
    assert invoke(s.root, "versions", "select", identity, "--unvalidated") == 2
    assert "lock declares" in capsys.readouterr().err and s.record.read_bytes() == before


@pytest.mark.parametrize("changed", [True, False])
def test_promotion_rejects_replaced_or_missing_release_catalog(changed):
    """Releasing the accepted executable cannot silently replace or remove the reviewed platform pins."""
    import runpy
    script = Path(__file__).parents[2] / "scripts" / "release-manifest.py"
    check_candidate = runpy.run_path(str(script))["check_candidate"]
    candidate = {"tag": "candidate", "source-revision": "revision", "artifacts": {"devcapsule.pex": "verified"},
                 "upgrade-catalog": publication(), "frozen-inputs": {}, "base-references": []}
    record = {"candidate-tag": "candidate", "candidate-sha256": "verified"}
    final = {**candidate, "tag": "final"}
    if changed:
        final["upgrade-catalog"] = {"format": 1, "platforms": {}}
    else:
        del final["upgrade-catalog"]
    with pytest.raises(ValueError, match="upgrade catalog"):
        check_candidate(final, candidate, record)


def _trial_vendor(monkeypatch, versions):
    """Offer an exact set of historical releases and one latest release."""
    archives = {}
    releases = []
    for version in versions:
        url = f"https://download.jetbrains.com/python/pycharm-{version}.tar.gz"
        digest = hashlib.sha256(version.encode()).hexdigest()
        archives[url + ".sha256"] = digest.encode()
        target = cache_root() / "artifacts" / "sha256" / digest
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(version.encode())
        releases.append({"version": version, "type": "release",
                         "downloads": {"linux": {"link": url, "checksumLink": url + ".sha256"}}})
    monkeypatch.setattr("devcapsule.version_sets.read_json",
                        lambda url: {"PY": releases if "latest=false" in url else releases[-1:]})
    monkeypatch.setattr("devcapsule.version_sets.read_metadata", lambda url, limit: archives[url])


def test_upgrades_accumulate_and_discard_restores_original_following(journey, monkeypatch, capsys):
    """Two upgrades, including a later base, must keep only the original recovery point."""
    s = journey
    assert invoke(s.root, "run") == 0
    original = load_toml(s.record)
    _trial_vendor(monkeypatch, ["2099.1", "2099.2"])
    assert invoke(s.root, "run", "--upgrade", "pycharm@2099.1") == 0
    assert "2099.1" in capsys.readouterr().err
    assert invoke(s.root, "run") == 0
    warning = capsys.readouterr().err
    assert "commit-trial" in warning and "ALL upgrades" in warning
    future_release(s, monkeypatch)
    assert invoke(s.root, "run", "--upgrade", "base") == 2
    assert "authorize base-image default" in capsys.readouterr().err
    assert invoke(s.root, "run", "--upgrade", "base", "--authorize", "base-image", "default") == 0
    capsys.readouterr()
    assert invoke(s.root, "versions") == 0
    output = capsys.readouterr().out
    assert "2099.1" in output and NEXT in output and "discard-trial" in output
    assert invoke(s.root, "versions", "discard-trial") == 0
    restored = load_toml(s.record)
    assert "version-set" not in restored
    assert restored["authorization"] == original["authorization"]
    assert invoke(s.root, "run") == 0
    assert s.lock.read_bytes() == s.original


@pytest.mark.parametrize("automatic", [False, True])
def test_commit_trial_keeps_exact_pins_offline(journey, monkeypatch, capsys, automatic):
    """Manual and on-success commit pin the actual trial even after latest changes."""
    s = journey
    _trial_vendor(monkeypatch, ["2099.1"])
    options = ["--save"] if automatic else []
    assert invoke(s.root, "run", "--upgrade", "pycharm", *options) == 0
    monkeypatch.setattr("devcapsule.version_sets.read_json", lambda url: pytest.fail("unexpected resolution"))
    if not automatic:
        assert invoke(s.root, "versions", "commit-trial") == 0
    pinned = load_toml(s.record)["version-set"]
    assert "trial" not in pinned and "2099.1" in pinned["lock"]
    capsys.readouterr()
    assert invoke(s.root, "run") == 0
    assert "commit-trial" not in capsys.readouterr().err
    assert invoke(s.root, "versions", "discard-trial") == 2
    assert load_toml(s.record)["version-set"] == pinned


def test_nonzero_exit_cancels_the_entire_trial_even_with_save(journey, monkeypatch, capsys):
    """A failed extension restores the committed personal pins rather than the previous trial."""
    s = journey
    _trial_vendor(monkeypatch, ["2099.1", "2099.2", "2099.3"])
    assert invoke(s.root, "run", "--upgrade", "pycharm@2099.1", "--save") == 0
    committed = load_toml(s.record)["version-set"]
    assert invoke(s.root, "run", "--upgrade", "pycharm@2099.2") == 0
    monkeypatch.setattr("devcapsule.commands.project.run_pycharm", lambda options: 17)
    assert invoke(s.root, "run", "--upgrade", "pycharm", "--save") == 17
    assert load_toml(s.record)["version-set"] == committed
    assert "Trial discarded" in capsys.readouterr().err


def test_trial_preparation_is_atomic_across_requested_components(journey, monkeypatch):
    """A bad second request cannot activate a partially upgraded set or launch the desktop."""
    s = journey
    _trial_vendor(monkeypatch, ["2099.1"])
    before = s.record.read_bytes()
    assert invoke(s.root, "run", "--upgrade", "pycharm", "--upgrade", "missing") == 2
    assert not s.launched and s.record.read_bytes() == before


def test_older_trial_exiting_does_not_discard_its_successor(journey, monkeypatch):
    """An old session must not undo newer work even if both have the same baseline."""
    s = journey
    _trial_vendor(monkeypatch, ["2099.1", "2099.2"])
    def extend(options):
        monkeypatch.setattr("devcapsule.commands.project.run_pycharm", lambda options: 0)
        assert invoke(s.root, "run", "--upgrade", "pycharm") == 0
        return 17
    monkeypatch.setattr("devcapsule.commands.project.run_pycharm", extend)
    assert invoke(s.root, "run", "--upgrade", "pycharm@2099.1") == 17
    record = load_toml(s.record)["version-set"]
    assert "trial" in record and "2099.2" in record["lock"]


def test_all_with_legacy_release_keeps_base_and_uses_vendor(journey, monkeypatch, capsys):
    """An older stable release cannot supply a base, but JetBrains can still supply an IDE."""
    s = journey
    from devcapsule import upgrade_catalog, version_sets
    _trial_vendor(monkeypatch, ["2099.1"])
    vendor = version_sets.read_json
    monkeypatch.setattr(version_sets, "read_json",
                        lambda url: {} if url == upgrade_catalog.RELEASE_MANIFEST else vendor(url))
    assert invoke(s.root, "run", "--upgrade", "all") == 0
    assert "Keeping catalog-only pins" in capsys.readouterr().out
    trial = load_toml(s.record)["version-set"]
    assert s.base.reference in trial["lock"] and "2099.1" in trial["lock"]
    assert invoke(s.root, "run", "--upgrade", "pycharm", "--save") == 0
    assert load_toml(s.record)["version-set"] == trial
    monkeypatch.setattr("devcapsule.commands.project.run_pycharm", lambda options: 9)
    assert invoke(s.root, "run") == 9
    assert "version-set" not in load_toml(s.record)


def test_versions_ordinary_help_only_offers_two_verbs(journey, capsys):
    """Everyday help exposes the two decisions about an open trial."""
    assert invoke(journey.root, "versions", "--help") == 0
    help_text = capsys.readouterr().out
    assert "commit-trial" in help_text and "discard-trial" in help_text
    assert "preview" not in help_text and "rollback" not in help_text


def test_versions_upgrade_all_prepares_one_trial_without_launching(journey, monkeypatch, capsys):
    """Preparing a base and IDE requires approval and only the next ordinary run starts them."""
    from devcapsule import upgrade_catalog, version_sets
    s = journey
    future_release(s, monkeypatch)
    catalog = version_sets.read_json
    _trial_vendor(monkeypatch, ["2099.1"])
    vendor = version_sets.read_json
    monkeypatch.setattr(version_sets, "read_json",
                        lambda url: catalog(url) if url == upgrade_catalog.RELEASE_MANIFEST else vendor(url))
    command = ("versions", "--upgrade", "--all")
    before = s.record.read_bytes()
    assert invoke(s.root, *command) == 2
    assert "--authorize base-image default" in capsys.readouterr().err
    assert s.record.read_bytes() == before and not s.launched
    assert invoke(s.root, *command, "--authorize", "base-image", "default") == 0
    assert "devcapsule project run" in capsys.readouterr().out
    selection = load_toml(s.record)["version-set"]
    assert NEXT in selection["lock"] and "2099.1" in selection["lock"]
    assert "trial" in selection and not s.launched
    assert invoke(s.root, *command) == 0
    assert "No changes" in capsys.readouterr().out
    assert load_toml(s.record)["version-set"] == selection and not s.launched
    assert invoke(s.root, "run") == 0
    warning = capsys.readouterr().err
    assert len(s.launched) == 1 and NEXT in warning and "2099.1" in warning
    assert invoke(s.root, "versions", "discard-trial") == 0
    assert "version-set" not in load_toml(s.record) and s.lock.read_bytes() == s.original


def test_versions_upgrade_all_rejects_partial_or_mixed_actions(journey, monkeypatch, capsys):
    """Neither an incomplete request nor a conflicting trial verb may change a selection."""
    s = journey
    _trial_vendor(monkeypatch, ["2099.1"])
    assert invoke(s.root, "run", "--upgrade", "pycharm") == 0
    before = s.record.read_bytes()
    for args in [("--upgrade",), ("--all",), ("--authorize", "base-image", "default"),
                 ("--upgrade", "--all", "commit-trial"), ("--upgrade", "--all", "discard-trial")]:
        assert invoke(s.root, "versions", *args) == 2
        assert "--upgrade --all" in capsys.readouterr().err
    assert s.record.read_bytes() == before


def test_versions_upgrade_all_requires_launcher(journey, monkeypatch, capsys):
    """Inside the capsule, give the matching host command before resolving any channels."""
    from devcapsule import runtime_configuration
    capsule = SimpleNamespace(launcher_command=lambda args: "devcapsule project " + " ".join(args))
    monkeypatch.setattr(runtime_configuration, "for_project", lambda root: capsule)
    assert invoke(journey.root, "versions", "--upgrade", "--all") == 2
    assert "Run outside the capsule: devcapsule project versions --upgrade --all" in capsys.readouterr().err


@pytest.mark.parametrize("journey", [("codex-agent",)], indirect=True)
def test_bulk_upgrade_keeps_matching_project_npm_release(journey, monkeypatch, capsys):
    """Registry SRI metadata alone must not replace the project's SHA-256 pins or open a trial."""
    from devcapsule import upgrade_catalog, version_sets
    from devcapsule.components.channels import ChannelSelection
    from devcapsule.components.npm_channel import NpmChannel
    s = journey
    pins = load_toml(s.lock)["components"]
    codex = pins["codex"]
    binary = codex["artifacts"]["linux-amd64"]
    for entry in (codex, binary):
        del entry["sha256"]
        entry["integrity"] = "sha512-" + "A" * 86 + "=="
    monkeypatch.setattr(NpmChannel, "select", lambda self, version, platform: ChannelSelection(codex, (platform,)))
    _trial_vendor(monkeypatch, [pins["pycharm"]["version"]])
    vendor = version_sets.read_json
    monkeypatch.setattr(version_sets, "read_json",
                        lambda url: {} if url == upgrade_catalog.RELEASE_MANIFEST else vendor(url))
    monkeypatch.setattr(version_sets, "read_metadata", lambda url, limit: pins["pycharm"]["sha256"].encode())
    before = s.record.read_bytes()
    assert invoke(s.root, "versions", "--upgrade", "--all") == 0
    assert "Keeping the existing checksums" in capsys.readouterr().out
    assert not s.prepared and not s.launched and s.record.read_bytes() == before


@pytest.mark.parametrize("journey", [("codex-agent",)], indirect=True)
def test_trial_reuses_hardlinked_npm_artifacts(journey, monkeypatch):
    """The npm and project hashes can already name the same cached wrapper and binary."""
    import base64
    from devcapsule.components.channels import ChannelSelection
    from devcapsule.components.npm_channel import NpmChannel
    s = journey
    pin = load_toml(s.lock)["components"]["codex"]
    pin["version"] = "99.0.1"
    links = []
    for entry in (pin, pin["artifacts"]["linux-amd64"]):
        data = entry["npm-package"].encode()
        digest = hashlib.sha512(data)
        entry["integrity"] = "sha512-" + base64.b64encode(digest.digest()).decode()
        del entry["sha256"]
        root = cache_root() / "artifacts"
        source = root / "sha512" / digest.hexdigest()
        target = root / "sha256" / hashlib.sha256(data).hexdigest()
        for path in (source, target):
            path.parent.mkdir(parents=True, exist_ok=True)
        source.write_bytes(data)
        target.hardlink_to(source)
        links.append((source, target))
    monkeypatch.setattr(NpmChannel, "select", lambda self, version, platform: ChannelSelection(pin, (platform,)))
    monkeypatch.setattr("devcapsule.materialization.urlopen", lambda url: pytest.fail("unexpected download"))
    assert invoke(s.root, "run", "--upgrade", "codex") == 0
    selected = load_toml(s.record)["version-set"]
    assert "trial" in selected and s.lock.read_bytes() == s.original
    for source, target in links:
        assert source.samefile(target) and target.name in selected["lock"]
