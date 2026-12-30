"""Unpack a verified archive into a fresh directory, within limits and without following links.

Public operations: ``extract_tar_directory`` unpacks a gzip tar of a toolchain
whose symbolic links name regular files of the archive.
``extract_deb_directory`` unpacks one directory subtree of a Debian binary
package. It runs no maintainer script and installs no setuid or setgid bit.
"""
import os
from pathlib import Path, PurePosixPath
import shutil
import tarfile
from typing import Any

from devcapsule.compat import CliError


def extract_tar_directory(archive: Path, destination: Path) -> Path:
    try:
        with tarfile.open(archive, "r:gz") as package:
            members = []
            regular_files: set[PurePosixPath] = set()
            links: list[tuple[PurePosixPath, PurePosixPath]] = []
            size = 0
            for member in package:
                path = PurePosixPath(member.name)
                if (path.is_absolute() or ".." in path.parts or "\\" in member.name
                        or not (member.isfile() or member.isdir() or member.issym())):
                    raise CliError(f"Unsafe component tar entry: {member.name!r}")
                if member.issym():
                    link = PurePosixPath(member.linkname)
                    if not member.linkname or link.is_absolute() or "\\" in member.linkname:
                        raise CliError(f"Unsafe component tar entry: {member.name!r}")
                    referent = PurePosixPath(os.path.normpath(path.parent / link))
                    links.append((path, referent))
                elif member.isfile():
                    regular_files.add(path)
                size += member.size
                members.append(member)
                if len(members) > 100_000 or size > 4 * 1024**3:
                    raise CliError("Component tar exceeds extraction limits.")
            if not members:
                raise CliError("Component tar is empty.")
            for path, referent in links:
                if referent not in regular_files:
                    raise CliError(f"Unsafe component tar entry: {str(path)!r} does not link to an archive file")

            destination.mkdir(parents=True)
            for member in members:
                target = destination / member.name
                if member.isdir():
                    target.mkdir(parents=True, exist_ok=True)
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if member.issym():
                        continue
                    source = package.extractfile(member)
                    assert source is not None
                    with source, target.open("wb") as output:
                        shutil.copyfileobj(source, output)
                    target.chmod(0o755 if member.mode & 0o111 else 0o644)
            # All directories and files now exist. No archive write can follow a link.
            for path, referent in links:
                (destination / path).symlink_to(os.path.relpath(referent, path.parent))
    except (OSError, tarfile.TarError) as exc:
        raise CliError(f"Cannot extract verified component tar: {exc}") from exc
    return destination


_AR_MAGIC = b"!<arch>\n"
_AR_HEADER_SIZE = 60
_DEB_DATA_MODES: dict[str, str] = {
    "data.tar": "r:",
    "data.tar.gz": "r:gz",
    "data.tar.xz": "r:xz",
    "data.tar.bz2": "r:bz2",
}


class _BoundedReader:
    """Seekable read-only file-like slice over one ar archive member."""

    def __init__(self, stream: Any, size: int) -> None:
        self._stream = stream
        self._start = stream.tell()
        self._size = size
        self._pos = 0

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self._pos

    def seek(self, offset: int, whence: int = os.SEEK_SET) -> int:
        if whence == os.SEEK_SET:
            target = offset
        elif whence == os.SEEK_CUR:
            target = self._pos + offset
        elif whence == os.SEEK_END:
            target = self._size + offset
        else:
            raise ValueError(f"Unsupported whence: {whence}")
        if target < 0:
            raise ValueError("Negative seek position")
        self._pos = min(target, self._size)
        self._stream.seek(self._start + self._pos)
        return self._pos

    def read(self, amount: int = -1) -> bytes:
        remaining = self._size - self._pos
        if remaining <= 0:
            return b""
        if amount < 0 or amount > remaining:
            amount = remaining
        chunk = self._stream.read(amount)
        self._pos += len(chunk)
        return chunk


def _open_deb_data_tar(stream: Any) -> tuple[str, _BoundedReader]:
    if stream.read(len(_AR_MAGIC)) != _AR_MAGIC:
        raise CliError("Verified .deb archive is missing the standard ar header.")
    while True:
        header = stream.read(_AR_HEADER_SIZE)
        if not header:
            raise CliError("Verified .deb archive contains no supported data.tar member.")
        if len(header) != _AR_HEADER_SIZE or header[58:60] != b"\x60\n":
            raise CliError("Malformed ar member header in verified .deb archive.")
        raw_name = header[0:16].decode("ascii", errors="strict").strip().rstrip("/")
        raw_size = header[48:58].decode("ascii", errors="strict").strip()
        size = int(raw_size)
        if size < 0:
            raise CliError("Negative ar member size in verified .deb archive.")
        if raw_name in _DEB_DATA_MODES:
            return _DEB_DATA_MODES[raw_name], _BoundedReader(stream, size)
        stream.seek(size + (size % 2), os.SEEK_CUR)


def extract_deb_directory(archive: Path, prefix: str, destination: Path) -> Path:
    """Extract one directory subtree from a verified .deb archive without setuid bits."""
    prefix_parts = PurePosixPath(prefix.strip("/")).parts
    if not prefix_parts or ".." in prefix_parts:
        raise CliError(f"Invalid .deb extraction prefix: {prefix!r}")
    try:
        with archive.open("rb") as raw:
            mode, reader = _open_deb_data_tar(raw)
            with tarfile.open(fileobj=reader, mode=mode) as package:  # type: ignore[call-overload]
                members: list[tuple[tarfile.TarInfo, PurePosixPath]] = []
                regular_files: set[PurePosixPath] = set()
                seen_paths: set[PurePosixPath] = set()
                links: list[tuple[PurePosixPath, PurePosixPath]] = []
                scanned_entries = 0
                scanned_size = 0
                size = 0
                for member in package:
                    scanned_entries += 1
                    if member.size < 0:
                        raise CliError(f"Unsafe .deb tar entry size: {member.name!r}")
                    scanned_size += member.size
                    if scanned_entries > 200_000 or scanned_size > 8 * 1024**3:
                        raise CliError(".deb archive exceeds extraction limits.")
                    raw_path = PurePosixPath(member.name)
                    if raw_path.is_absolute() or ".." in raw_path.parts or "\\" in member.name:
                        raise CliError(f"Unsafe .deb tar entry: {member.name!r}")
                    parts = tuple(p for p in raw_path.parts if p != ".")
                    if parts[: len(prefix_parts)] != prefix_parts:
                        continue
                    rel_parts = parts[len(prefix_parts) :]
                    if not rel_parts:
                        continue
                    rel_path = PurePosixPath(*rel_parts)
                    if rel_path in seen_paths:
                        raise CliError(f"Duplicate .deb tar entry: {member.name!r}")
                    seen_paths.add(rel_path)
                    if not (member.isfile() or member.isdir() or member.issym()):
                        raise CliError(f"Unsafe .deb tar entry: {member.name!r}")
                    if member.issym():
                        link = PurePosixPath(member.linkname)
                        if not member.linkname or link.is_absolute() or "\\" in member.linkname:
                            raise CliError(f"Unsafe .deb tar entry: {member.name!r}")
                        referent = PurePosixPath(os.path.normpath(rel_path.parent / link))
                        if referent.is_absolute() or ".." in referent.parts:
                            raise CliError(f"Unsafe .deb symlink target: {member.name!r}")
                        links.append((rel_path, referent))
                    elif member.isfile():
                        regular_files.add(rel_path)
                    size += member.size
                    members.append((member, rel_path))
                    if len(members) > 100_000 or size > 4 * 1024**3:
                        raise CliError(".deb subtree exceeds extraction limits.")
                if not members:
                    raise CliError(f"Verified .deb archive contains no files under {prefix!r}.")
                for path, referent in links:
                    if referent not in regular_files:
                        raise CliError(
                            f"Unsafe .deb tar entry: {str(path)!r} does not link to an archive file"
                        )

                destination.mkdir(parents=True)
                for member, rel_path in members:
                    target = destination / rel_path
                    if member.isdir():
                        target.mkdir(parents=True, exist_ok=True)
                    elif member.issym():
                        target.parent.mkdir(parents=True, exist_ok=True)
                    else:
                        target.parent.mkdir(parents=True, exist_ok=True)
                        source = package.extractfile(member)
                        assert source is not None
                        with source, target.open("wb") as output:
                            shutil.copyfileobj(source, output)
                        # Always strip setuid/setgid bits (e.g. chrome-sandbox 4755 -> 0755).
                        target.chmod(0o755 if member.mode & 0o111 else 0o644)
                for path, referent in links:
                    (destination / path).symlink_to(os.path.relpath(referent, path.parent))
    except (OSError, ValueError, tarfile.TarError) as exc:
        raise CliError(f"Cannot extract verified .deb archive: {exc}") from exc
    return destination
