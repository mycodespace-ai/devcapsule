"""Version-set journeys through the CLI with controlled release, Docker and desktop services."""
from __future__ import annotations

from dataclasses import replace
import hashlib

import pytest

from devcapsule.configuration.file_formats import render_toml
from devcapsule.configuration.storage import load_toml
from devcapsule.configuration.trust import BASE_REPOSITORY, HomeTrust, base_channel
from devcapsule.materialization import cache_root
from devcapsule.upgrade_catalog import publication
from tests.test_version_sets import archive, invoke, journey

pytestmark = pytest.mark.integration
NEXT = BASE_REPOSITORY + "@sha256:" + "1" * 64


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
    assert invoke(s.root, "versions", "rollback") == 0
    assert load_toml(s.record)["authorization"]["base-image"]["reference"] == s.base.reference
    assert s.lock.read_bytes() == s.original


@pytest.mark.parametrize("journey", ["codex"], indirect=True)
def test_trusted_shared_refresh_shows_change_then_rechecks_cached_base(journey, monkeypatch, capsys):
    """A team update can start without another approval, but losing Python invalidates even a cache hit."""
    s = journey
    trust = HomeTrust().with_channel(base_channel())
    from devcapsule.configuration.storage import write_settings
    monkeypatch.setenv("DEVCAPSULE_CONFIG_HOME", str(s.record.parents[3]))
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
    archive_path = archive(tmp_path / "next.tgz", {"ide/bin/pycharm.sh": b"#!/bin/sh\nexit 1\n"})
    sha = hashlib.sha256(archive_path.read_bytes()).hexdigest()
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
    target.write_bytes(archive_path.read_bytes())
    assert invoke(s.root, "versions", "select", identity, "--unvalidated") == 0
    assert invoke(s.root, "run") == 0
    assert "2099.1" in capsys.readouterr().out
    assert invoke(s.root, "versions", "rollback") == 0
    assert invoke(s.root, "run") == 0
    assert s.lock.read_bytes() == s.original
