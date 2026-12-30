"""Unpack a verified archive into a fresh directory, within limits and without following links.

Public operations: ``extract_tar_directory`` unpacks a gzip tar of a toolchain
whose symbolic links name regular files of the archive.
``extract_deb_directory`` unpacks one directory subtree of a Debian binary
package. It runs no maintainer script and installs no setuid or setgid bit.
"""
import bz2
import gzip
import lzma
import os
from pathlib import Path, PurePosixPath
import posixpath
import shutil
import tarfile
from typing import IO, Any, BinaryIO, cast

from devcapsule.compat import CliError

__all__ = ["extract_deb_directory", "extract_tar_directory"]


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
_MAX_AR_MEMBERS = 64
_MAX_DEB_SCAN_ENTRIES = 200_000
_MAX_DEB_SCAN_BYTES = 8 * 1024**3
_MAX_DEB_SUBTREE_ENTRIES = 100_000
_MAX_DEB_SUBTREE_BYTES = 4 * 1024**3
_MAX_TAR_SINGLE_READ = 1024 * 1024
_MAX_TAR_METADATA_BYTES = 16 * 1024**2
_MAX_TAR_TRAILING_BYTES = 1024 * 1024
_COPY_CHUNK_BYTES = 64 * 1024


class _BoundedReader:
    """Seekable read-only file-like slice over one ar archive member."""

    def __init__(self, stream: BinaryIO, start: int, size: int) -> None:
        self._stream = stream
        self._start = start
        self._size = size
        self._pos = 0

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self._pos

    def seek(self, offset: int, whence: int = os.SEEK_SET) -> int:
        assert whence == os.SEEK_SET and offset >= 0
        self._pos = min(offset, self._size)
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


class _BoundedTarStream:
    """Seekable decompressed tar stream enforcing header and trailing-data limits."""

    def __init__(self, stream: Any, *, owns_stream: bool) -> None:
        self._stream = stream
        self._owns_stream = owns_stream
        self._metadata_bytes = 0
        self._scanning = True

    def __enter__(self) -> "_BoundedTarStream":
        return self

    def __exit__(self, *_exc: object) -> None:
        if self._owns_stream:
            self._stream.close()

    def tell(self) -> int:
        return int(self._stream.tell())

    def seek(self, offset: int, whence: int = os.SEEK_SET) -> int:
        assert whence == os.SEEK_SET and offset >= 0
        return int(self._stream.seek(offset))

    def read(self, amount: int = -1) -> bytes:
        if amount < 0 or amount > _MAX_TAR_SINGLE_READ:
            raise CliError(".deb archive exceeds extraction limits.")
        chunk = bytes(self._stream.read(amount))
        if self._scanning:
            self._metadata_bytes += len(chunk)
            if self._metadata_bytes > _MAX_TAR_METADATA_BYTES:
                raise CliError(".deb archive exceeds extraction limits.")
        return chunk

    def finish_scan(self) -> None:
        """Verify the end of the compressed stream and bound any trailing data before writing."""
        self._scanning = False
        trailing = 0
        while chunk := self.read(_COPY_CHUNK_BYTES):
            trailing += len(chunk)
            if trailing > _MAX_TAR_TRAILING_BYTES:
                raise CliError(".deb archive exceeds extraction limits.")


def _open_deb_data_tar(stream: BinaryIO, file_size: int) -> _BoundedTarStream:
    if stream.read(len(_AR_MAGIC)) != _AR_MAGIC:
        raise CliError("Verified .deb archive is missing the standard ar header.")
    members_seen = 0
    while True:
        header = stream.read(_AR_HEADER_SIZE)
        if not header:
            raise CliError("Verified .deb archive contains no supported data.tar member.")
        if len(header) != _AR_HEADER_SIZE or header[58:60] != b"\x60\n":
            raise CliError("Malformed ar member header in verified .deb archive.")
        if members_seen >= _MAX_AR_MEMBERS:
            raise CliError("Verified .deb archive exceeds ar member limit.")
        members_seen += 1
        raw_name = header[0:16].decode("ascii", errors="strict").strip().rstrip("/")
        raw_size = header[48:58].decode("ascii", errors="strict").strip()
        if not raw_size or not raw_size.isascii() or not raw_size.isdigit():
            raise CliError("Malformed ar member size in verified .deb archive.")
        size = int(raw_size)
        start = stream.tell()
        if start + size > file_size:
            raise CliError("Truncated ar member in verified .deb archive.")
        if raw_name == "data.tar":
            return _BoundedTarStream(_BoundedReader(stream, start, size), owns_stream=False)
        if raw_name == "data.tar.gz":
            member = _BoundedReader(stream, start, size)
            return _BoundedTarStream(gzip.GzipFile(fileobj=member, mode="rb"), owns_stream=True)
        if raw_name == "data.tar.xz":
            member = _BoundedReader(stream, start, size)
            return _BoundedTarStream(lzma.LZMAFile(cast(IO[bytes], member), mode="rb"), owns_stream=True)
        if raw_name == "data.tar.bz2":
            member = _BoundedReader(stream, start, size)
            return _BoundedTarStream(bz2.BZ2File(member, mode="rb"), owns_stream=True)
        stream.seek(min(start + size + (size % 2), file_size))


def _resolve_subtree_link(
    member_name: str,
    rel_path: PurePosixPath,
    linkname: str,
    non_directories: set[PurePosixPath],
) -> PurePosixPath:
    """Resolve a relative symlink inside the subtree without traversing non-directories or escaping root."""
    if linkname.endswith("/"):
        raise CliError(f"Unsafe .deb symlink target: {member_name!r}")
    stack = list(rel_path.parent.parts)
    steps = linkname.split("/")
    for index, step in enumerate(steps):
        if step in ("", "."):
            continue
        if step == "..":
            if not stack:
                raise CliError(f"Unsafe .deb symlink target: {member_name!r}")
            stack.pop()
            continue
        stack.append(step)
        if index < len(steps) - 1 and PurePosixPath(*stack) in non_directories:
            raise CliError(f"Unsafe .deb symlink target: {member_name!r}")
    if not stack:
        raise CliError(f"Unsafe .deb symlink target: {member_name!r}")
    return PurePosixPath(*stack)


def extract_deb_directory(archive: Path, prefix: str, destination: Path) -> Path:
    """Extract one directory subtree from a verified .deb archive without setuid or setgid bits."""
    raw_prefix = prefix.strip("/")
    if not raw_prefix or "\\" in prefix or "\x00" in prefix:
        raise CliError(f"Invalid .deb extraction prefix: {prefix!r}")
    prefix_parts = tuple(raw_prefix.split("/"))
    if any(part in ("", ".", "..") for part in prefix_parts):
        raise CliError(f"Invalid .deb extraction prefix: {prefix!r}")

    created_root: Path | None = None
    try:
        with archive.open("rb") as raw:
            file_size = os.fstat(raw.fileno()).st_size
            with _open_deb_data_tar(raw, file_size) as tar_stream:
                with tarfile.TarFile(fileobj=cast(IO[bytes], tar_stream), mode="r") as package:
                    files: list[tuple[tarfile.TarInfo, PurePosixPath]] = []
                    regular_files: set[PurePosixPath] = set()
                    directories: set[PurePosixPath] = set()
                    explicit_directories: set[PurePosixPath] = set()
                    non_directories: set[PurePosixPath] = set()
                    pending_links: list[tuple[str, PurePosixPath, str]] = []
                    scanned_entries = 0
                    scanned_size = 0
                    subtree_entries = 0
                    subtree_size = 0
                    for member in package:
                        scanned_entries += 1
                        scanned_size += member.size
                        if scanned_entries > _MAX_DEB_SCAN_ENTRIES or scanned_size > _MAX_DEB_SCAN_BYTES:
                            raise CliError(".deb archive exceeds extraction limits.")
                        if "\x00" in member.name or "\\" in member.name:
                            raise CliError(f"Unsafe .deb tar entry: {member.name!r}")
                        raw_path = PurePosixPath(member.name)
                        if raw_path.is_absolute() or ".." in raw_path.parts:
                            raise CliError(f"Unsafe .deb tar entry: {member.name!r}")
                        parts = tuple(p for p in raw_path.parts if p != ".")
                        if parts[: len(prefix_parts)] != prefix_parts:
                            continue
                        rel_parts = parts[len(prefix_parts) :]
                        if not rel_parts:
                            if not member.isdir():
                                raise CliError(f"Unsafe .deb tar entry: {member.name!r}")
                            continue
                        if (
                            member.sparse is not None
                            or member.type == tarfile.GNUTYPE_SPARSE
                            or not (member.isfile() or member.isdir() or member.issym())
                        ):
                            raise CliError(f"Unsafe .deb tar entry: {member.name!r}")
                        rel_path = PurePosixPath(*rel_parts)
                        for parent in rel_path.parents:
                            if parent != PurePosixPath("."):
                                if parent in non_directories:
                                    raise CliError(f"Conflicting .deb tar entry: {member.name!r}")
                                directories.add(parent)
                        if member.isdir():
                            if rel_path in non_directories:
                                raise CliError(f"Conflicting .deb tar entry: {member.name!r}")
                            if rel_path in explicit_directories:
                                continue
                            explicit_directories.add(rel_path)
                            directories.add(rel_path)
                        else:
                            if rel_path in non_directories:
                                raise CliError(f"Duplicate .deb tar entry: {member.name!r}")
                            if rel_path in directories:
                                raise CliError(f"Conflicting .deb tar entry: {member.name!r}")
                            non_directories.add(rel_path)
                            if member.issym():
                                if not member.linkname or "\x00" in member.linkname or "\\" in member.linkname:
                                    raise CliError(f"Unsafe .deb tar entry: {member.name!r}")
                                if PurePosixPath(member.linkname).is_absolute():
                                    raise CliError(f"Unsafe .deb tar entry: {member.name!r}")
                                pending_links.append((member.name, rel_path, member.linkname))
                            else:
                                regular_files.add(rel_path)
                                files.append((member, rel_path))
                        subtree_entries += 1
                        subtree_size += member.size
                        if subtree_entries > _MAX_DEB_SUBTREE_ENTRIES or subtree_size > _MAX_DEB_SUBTREE_BYTES:
                            raise CliError(".deb subtree exceeds extraction limits.")
                    if not regular_files:
                        raise CliError(f"Verified .deb archive contains no files under {prefix!r}.")
                    links: list[tuple[PurePosixPath, PurePosixPath]] = []
                    for member_name, path, linkname in pending_links:
                        referent = _resolve_subtree_link(member_name, path, linkname, non_directories)
                        if referent not in regular_files:
                            raise CliError(
                                f"Unsafe .deb tar entry: {str(path)!r} does not link to an archive file"
                            )
                        links.append((path, referent))
                    tar_stream.finish_scan()

                    missing = destination
                    while not missing.exists() and not missing.is_symlink() and missing.parent != missing:
                        if missing.parent.exists() or missing.parent.is_symlink():
                            break
                        missing = missing.parent
                    destination.mkdir(parents=True)
                    created_root = missing
                    destination.chmod(0o755)
                    for directory_rel in sorted(directories):
                        directory_path = destination / directory_rel
                        directory_path.mkdir(parents=True, exist_ok=True)
                        directory_path.chmod(0o755)
                    for member, rel_path in files:
                        target = destination / rel_path
                        source = package.extractfile(member)
                        assert source is not None
                        with source, target.open("xb") as output:
                            shutil.copyfileobj(source, output, length=_COPY_CHUNK_BYTES)
                        # Always strip setuid/setgid bits (e.g. chrome-sandbox 4755 -> 0755).
                        target.chmod(0o755 if member.mode & 0o111 else 0o644)
                    for path, referent in links:
                        (destination / path).symlink_to(
                            posixpath.relpath(referent.as_posix(), path.parent.as_posix())
                        )
    except BaseException as exc:
        if created_root is not None:
            shutil.rmtree(created_root, ignore_errors=True)
        if isinstance(exc, (OSError, ValueError, EOFError, lzma.LZMAError, tarfile.TarError, RecursionError)):
            raise CliError(f"Cannot extract verified .deb archive: {exc}") from exc
        raise
    return destination
