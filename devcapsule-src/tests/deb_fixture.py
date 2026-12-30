"""Build small Debian binary packages for tests of ``.deb`` extraction.

Public operations: ``write_deb`` writes a package whose data archive holds the
given entries; ``regular``, ``symlink``, ``hardlink``, ``directory``, ``device``
and ``fifo`` make one entry each; ``ar_member`` frames one member of the outer
``ar`` archive.
"""

from __future__ import annotations

import io
from pathlib import Path
import tarfile

__all__ = [
    "Entry",
    "ar_member",
    "device",
    "directory",
    "fifo",
    "hardlink",
    "regular",
    "symlink",
    "write_deb",
]

Entry = tuple[tarfile.TarInfo, bytes | None]

_TAR_MODES = {"data.tar": "w:", "data.tar.gz": "w:gz", "data.tar.xz": "w:xz", "data.tar.bz2": "w:bz2"}


def regular(name: str, data: bytes = b"x", mode: int = 0o644) -> Entry:
    info = tarfile.TarInfo(name)
    info.size = len(data)
    info.mode = mode
    return info, data


def symlink(name: str, target: str) -> Entry:
    info = tarfile.TarInfo(name)
    info.type = tarfile.SYMTYPE
    info.linkname = target
    return info, None


def hardlink(name: str, target: str) -> Entry:
    info = tarfile.TarInfo(name)
    info.type = tarfile.LNKTYPE
    info.linkname = target
    return info, None


def directory(name: str, mode: int = 0o755) -> Entry:
    info = tarfile.TarInfo(name)
    info.type = tarfile.DIRTYPE
    info.mode = mode
    return info, None


def device(name: str, *, block: bool = False) -> Entry:
    info = tarfile.TarInfo(name)
    info.type = tarfile.BLKTYPE if block else tarfile.CHRTYPE
    info.devmajor = 1
    info.devminor = 3
    return info, None


def fifo(name: str) -> Entry:
    info = tarfile.TarInfo(name)
    info.type = tarfile.FIFOTYPE
    return info, None


def ar_member(name: str, payload: bytes) -> bytes:
    """One ``ar`` member: the 60-byte header, the payload, and the pad byte of an odd length."""
    header = f"{name:<16}{'0':<12}{'0':<6}{'0':<6}{'100644':<8}{len(payload):<10}`\n".encode("ascii")
    return header + payload + (b"\n" if len(payload) % 2 else b"")


def write_deb(
    path: Path,
    entries: list[Entry],
    *,
    data_member: str = "data.tar.xz",
    tar_format: int = tarfile.GNU_FORMAT,
) -> Path:
    """Write a package at ``path`` whose ``data_member`` archive holds ``entries`` in order."""
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode=_TAR_MODES[data_member], format=tar_format) as archive:  # type: ignore[call-overload]
        for info, payload in entries:
            archive.addfile(info, None if payload is None else io.BytesIO(payload))
    path.write_bytes(
        b"!<arch>\n" + ar_member("debian-binary", b"2.0\n") + ar_member("control.tar.xz", b"control")
        + ar_member(data_member, data.getvalue())
    )
    return path
