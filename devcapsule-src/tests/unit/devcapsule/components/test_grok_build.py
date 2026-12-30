"""Unit tests for the Grok Build desktop app (Agents Window) IDE component."""

from __future__ import annotations

import inspect
import io
import stat
import tarfile
from pathlib import Path

import pytest

from devcapsule.compat import CliError
from devcapsule.components import ComponentDefinition
from devcapsule.components.directory_artifacts import extract_deb_directory
from devcapsule.components.grok_build import (
    DEFINITION,
    GROK_BUILD_CURSOR_HOME,
    GROK_BUILD_INSTALLATION_PATH,
    GrokBuildComponent,
    logical_state_slots,
    runtime_template,
)
from devcapsule.components.grok_build_pin import (
    GROK_BUILD_AUTHORIZATION,
    GROK_BUILD_TERMS_URL,
    PINS,
)
from devcapsule.configuration.trust import channels_for
from devcapsule.container_runtime.components.vscode import plan as plan_vscode
from devcapsule.container_runtime.contract import Identity, RuntimePlan


def _ar_entry(name: str, payload: bytes) -> bytes:
    header = (
        f"{name:<16}"
        f"{'0':<12}"
        f"{'0':<6}"
        f"{'0':<6}"
        f"{'100644':<8}"
        f"{len(payload):<10}"
        "`\n"
    ).encode("ascii")
    assert len(header) == 60
    pad = b"\n" if len(payload) % 2 == 1 else b""
    return header + payload + pad


def _build_fake_deb(path: Path, *, setuid_sandbox: bool = True) -> Path:
    tar_buf = io.BytesIO()
    with tarfile.open(fileobj=tar_buf, mode="w:xz") as tf:
        for rel, data, mode in [
            ("./usr/share/cursor/cursor", b"#!/bin/sh\necho cursor\n", 0o755),
            ("./usr/share/cursor/bin/grok-build", b"#!/bin/sh\necho grok-build\n", 0o755),
            ("./usr/share/cursor/bin/cursor-tunnel", b"tunnel-bin", 0o755),
            (
                "./usr/share/cursor/chrome-sandbox",
                b"sandbox-bin",
                0o4755 if setuid_sandbox else 0o755,
            ),
            ("./usr/share/applications/cursor.desktop", b"[Desktop Entry]\n", 0o644),
        ]:
            info = tarfile.TarInfo(rel)
            info.size = len(data)
            info.mode = mode
            tf.addfile(info, io.BytesIO(data))
        link = tarfile.TarInfo("./usr/share/cursor/bin/code-tunnel")
        link.type = tarfile.SYMTYPE
        link.linkname = "cursor-tunnel"
        tf.addfile(link)
    deb_bytes = b"!<arch>\n" + _ar_entry("debian-binary", b"2.0\n") + _ar_entry("data.tar.xz", tar_buf.getvalue())
    path.write_bytes(deb_bytes)
    return path


@pytest.mark.parametrize("platform", ["linux-amd64", "linux-arm64"])
def test_grok_build_declares_ide_surface_and_pins(platform: str) -> None:
    """Grok Build desktop IDE validates its lock metadata and declares Cursor acquisition."""
    assert issubclass(GrokBuildComponent, ComponentDefinition)
    assert not inspect.isabstract(GrokBuildComponent)
    assert DEFINITION.id == "grok-build"
    assert DEFINITION.capability == "grok-build-ide"
    assert DEFINITION.channel_omission_reason()
    assert DEFINITION.locked_artifacts(dict(PINS[platform]), platform) == ()

    contract = DEFINITION.acquisition()
    assert contract is not None
    assert contract.authorization == GROK_BUILD_AUTHORIZATION
    assert contract.terms_url == GROK_BUILD_TERMS_URL
    assert contract.vendor == "Cursor"


def test_grok_build_trust_channel_and_vscode_runtime_plan() -> None:
    """Grok Build derives its trust channel and launches cleanly through the vscode adapter."""
    lock = {
        "platform": "linux-amd64",
        "base": {"reference": "docker.io/mycodespaceai/devcapsule-base@sha256:" + "a" * 64},
        "components": {
            "interactive-surface": "grok-build",
            "grok-build": dict(PINS["linux-amd64"]),
        },
    }
    channels = channels_for(lock)
    assert "grok-build" in channels
    assert channels["grok-build"].vendor == "Cursor"
    assert channels["grok-build"].origins == ("https://downloads.cursor.com",)
    assert channels["grok-build"].terms_url == GROK_BUILD_TERMS_URL

    template = runtime_template()
    assert template.component.adapter == "vscode"
    assert template.component.configuration["installation_path"] == GROK_BUILD_INSTALLATION_PATH
    assert template.component.configuration["launcher"] == "cursor"
    assert "--no-sandbox" in template.component.configuration["additional_arguments"]
    assert "grok-build/cursor-state" in logical_state_slots()
    cursor_slot = next(s for s in template.persistence.state_slots if s.name == "cursor-state")
    assert cursor_slot.container_path == GROK_BUILD_CURSOR_HOME
    assert cursor_slot.sensitivity == "credentials"

    runtime = RuntimePlan.for_component(
        template,
        project_path="/workspace/project",
        home="/home/devcapsule",
        identity=Identity(1000, 1000),
    )
    launch = plan_vscode(runtime)
    assert launch.command == (
        "/opt/grok-build/cursor",
        "--user-data-dir=/ide-user-data",
        "--extensions-dir=/ide-extensions",
        "--no-sandbox",
        "/workspace/project",
    )


def test_extract_deb_directory_unpacks_subtree_strips_setuid_and_preserves_symlinks(tmp_path: Path) -> None:
    """Pure-Python .deb extraction unpacks only usr/share/cursor and strips setuid bits."""
    deb = _build_fake_deb(tmp_path / "cursor.deb", setuid_sandbox=True)
    dest = tmp_path / "out"
    extract_deb_directory(deb, "usr/share/cursor", dest)

    assert (dest / "cursor").is_file()
    assert (dest / "bin/grok-build").is_file()
    assert (dest / "bin/code-tunnel").is_symlink()
    assert not (dest / "applications").exists()
    sandbox_mode = stat.S_IMODE((dest / "chrome-sandbox").stat().st_mode)
    assert sandbox_mode == 0o755


def test_extract_deb_directory_rejects_invalid_archive(tmp_path: Path) -> None:
    """Non-ar files are refused cleanly with CliError."""
    bad = tmp_path / "bad.deb"
    bad.write_bytes(b"not an ar archive")
    with pytest.raises(CliError):
        extract_deb_directory(bad, "usr/share/cursor", tmp_path / "out")


@pytest.mark.parametrize(
    "field,value",
    [
        ("delivery-policy", "base-image"),
        ("acquisition-authorization", "wrong-auth"),
        ("terms-url", "https://example.invalid/terms"),
        ("url", ""),
        ("sha256", ""),
    ],
)
def test_grok_build_rejects_malformed_lock_metadata(field: str, value: object) -> None:
    """Malformed grok-build lock tables fail validation loudly."""
    metadata = dict(PINS["linux-amd64"])
    metadata[field] = value
    with pytest.raises(CliError):
        DEFINITION.locked_artifacts(metadata, "linux-amd64")

def _write_ar_with_tar(path: Path, tar_bytes: bytes) -> Path:
    parts = [b"!<arch>\n"]
    for name, data in [(b"debian-binary", b"2.0\n"), (b"data.tar.gz", tar_bytes)]:
        header = (
            name.ljust(16, b" ")
            + b"0".ljust(12, b" ")
            + b"0".ljust(6, b" ")
            + b"0".ljust(6, b" ")
            + b"100644".ljust(8, b" ")
            + str(len(data)).encode("ascii").ljust(10, b" ")
            + b"\x60\n"
        )
        parts.append(header)
        parts.append(data)
        if len(data) % 2:
            parts.append(b"\n")
    path.write_bytes(b"".join(parts))
    return path


def test_extract_deb_directory_rejects_traversal_hardlinks_symlink_escape_and_duplicates(tmp_path: Path) -> None:
    """Unsafe tar entries (traversal, absolute path, hard link, symlink escape, duplicate) are refused."""
    import io
    import tarfile

    def make_deb(name: str, setup) -> Path:
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tf:
            setup(tf)
        return _write_ar_with_tar(tmp_path / name, buf.getvalue())

    def add_file(tf: tarfile.TarFile, member_name: str, payload: bytes = b"x") -> None:
        info = tarfile.TarInfo(member_name)
        info.size = len(payload)
        tf.addfile(info, io.BytesIO(payload))

    # 1. Path traversal
    deb_trav = make_deb("trav.deb", lambda tf: add_file(tf, "./usr/share/cursor/../../etc/evil"))
    with pytest.raises(CliError, match="Unsafe .deb tar entry"):
        extract_deb_directory(deb_trav, "usr/share/cursor", tmp_path / "out-trav")

    # 2. Absolute path
    deb_abs = make_deb("abs.deb", lambda tf: add_file(tf, "/usr/share/cursor/cursor"))
    with pytest.raises(CliError, match="Unsafe .deb tar entry"):
        extract_deb_directory(deb_abs, "usr/share/cursor", tmp_path / "out-abs")

    # 3. Hard link
    def setup_hardlink(tf: tarfile.TarFile) -> None:
        add_file(tf, "./usr/share/cursor/cursor")
        hl = tarfile.TarInfo("./usr/share/cursor/hl")
        hl.type = tarfile.LNKTYPE
        hl.linkname = "./usr/share/cursor/cursor"
        tf.addfile(hl)

    deb_hl = make_deb("hl.deb", setup_hardlink)
    with pytest.raises(CliError, match="Unsafe .deb tar entry"):
        extract_deb_directory(deb_hl, "usr/share/cursor", tmp_path / "out-hl")

    # 4. Symlink escape outside prefix
    def setup_sym_escape(tf: tarfile.TarFile) -> None:
        add_file(tf, "./usr/share/cursor/cursor")
        sym = tarfile.TarInfo("./usr/share/cursor/escape")
        sym.type = tarfile.SYMTYPE
        sym.linkname = "../../../etc/passwd"
        tf.addfile(sym)

    deb_sym = make_deb("sym.deb", setup_sym_escape)
    with pytest.raises(CliError, match="Unsafe .deb symlink target"):
        extract_deb_directory(deb_sym, "usr/share/cursor", tmp_path / "out-sym")

    # 5. Duplicate path collision
    def setup_dup(tf: tarfile.TarFile) -> None:
        add_file(tf, "./usr/share/cursor/cursor", b"a")
        add_file(tf, "./usr/share/cursor/cursor", b"b")

    deb_dup = make_deb("dup.deb", setup_dup)
    with pytest.raises(CliError, match="Duplicate .deb tar entry"):
        extract_deb_directory(deb_dup, "usr/share/cursor", tmp_path / "out-dup")
