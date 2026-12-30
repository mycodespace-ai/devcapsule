"""Contracts for extracting a verified toolchain into a fresh directory."""

import bz2
import gzip
import io
import lzma
from pathlib import Path
import tarfile

import pytest

from devcapsule.compat import CliError
from devcapsule.components.directory_artifacts import extract_deb_directory, extract_tar_directory
from tests.deb_fixture import (
    Entry,
    ar_member,
    device,
    directory,
    fifo,
    hardlink,
    regular,
    symlink,
    write_deb,
)


def write_archive(archive: Path, link_target: str) -> None:
    with tarfile.open(archive, "w:gz") as package:
        link = tarfile.TarInfo("sdk/locale/alias.dll")
        link.type = tarfile.SYMTYPE
        link.linkname = link_target
        package.addfile(link)
        data = b"shared resource"
        regular = tarfile.TarInfo("sdk/shared/resource.dll")
        regular.size = len(data)
        package.addfile(regular, io.BytesIO(data))


def test_relative_link_to_later_archive_file_survives_relocation(tmp_path: Path) -> None:
    """A relative alias resolves to the same SDK file after the extracted tree moves."""
    archive = tmp_path / "sdk.tar.gz"
    write_archive(archive, "../shared/resource.dll")
    output = extract_tar_directory(archive, tmp_path / "staging").rename(tmp_path / "sdk")
    alias = output / "sdk/locale/alias.dll"
    assert alias.is_symlink()
    assert alias.readlink() == Path("../shared/resource.dll")
    assert alias.read_bytes() == b"shared resource"


@pytest.mark.parametrize("target", ["/outside", "../../../outside", "missing", "alias.dll", "../shared"])
def test_link_must_name_a_regular_file_inside_the_archive(tmp_path: Path, target: str) -> None:
    """Reject external, missing, cyclic and directory targets before creating the output tree."""
    archive = tmp_path / "sdk.tar.gz"
    write_archive(archive, target)
    with pytest.raises(CliError, match="Unsafe"):
        extract_tar_directory(archive, tmp_path / "staging")
    assert not (tmp_path / "staging").exists()


PREFIX = "usr/share/product"


def _sparse_entry(name: str) -> Entry:
    info = tarfile.TarInfo(name)
    info.type = tarfile.GNUTYPE_SPARSE
    info.size = 0
    return info, None


def _compress_tar_bytes(raw_tar: bytes, data_member: str) -> bytes:
    if data_member == "data.tar":
        return raw_tar
    if data_member == "data.tar.gz":
        return gzip.compress(raw_tar)
    if data_member == "data.tar.xz":
        return lzma.compress(raw_tar)
    if data_member == "data.tar.bz2":
        return bz2.compress(raw_tar)
    raise AssertionError(f"unexpected data member {data_member!r}")


def _deb_from_raw_tar(path: Path, raw_tar: bytes, data_member: str = "data.tar.xz") -> Path:
    path.write_bytes(
        b"!<arch>\n"
        + ar_member("debian-binary", b"2.0\n")
        + ar_member(data_member, _compress_tar_bytes(raw_tar, data_member))
    )
    return path


def _negative_size_tar_bytes(name: str) -> bytes:
    header = bytearray(tarfile.TarInfo(name).tobuf(tarfile.GNU_FORMAT))
    header[124:136] = b"\xff" * 12
    header[148:156] = b"        "
    checksum = sum(header)
    header[148:156] = f"{checksum:06o}\x00 ".encode("ascii")
    return bytes(header) + b"\x00" * 1024


def _truncated_xz_deb_bytes() -> bytes:
    tar_buf = io.BytesIO()
    with tarfile.open(fileobj=tar_buf, mode="w:xz") as archive:
        info, payload = regular("./usr/share/product/tool", b"tool" * 32)
        assert payload is not None
        archive.addfile(info, io.BytesIO(payload))
    cut = tar_buf.getvalue()[:-8]
    return b"!<arch>\n" + ar_member("debian-binary", b"2.0\n") + ar_member("data.tar.xz", cut)


def _chained_longname_deb_bytes(depth: int = 1200) -> bytes:
    block = bytearray()
    for _ in range(depth):
        info = tarfile.TarInfo("././@LongLink")
        info.type = tarfile.GNUTYPE_LONGNAME
        info.size = 2
        block.extend(info.tobuf(tarfile.GNU_FORMAT))
        block.extend(b"a\x00" + b"\x00" * 510)
    return b"!<arch>\n" + ar_member("data.tar.gz", gzip.compress(bytes(block)))


def test_deb_extraction_yields_only_the_named_subtree_with_traversable_directories(tmp_path: Path) -> None:
    """Files under the prefix land relative to it, repeated directories are merged at mode 0755, and outside files are skipped."""
    package = write_deb(tmp_path / "product.deb", [
        directory("./usr/share/product", mode=0o2700),
        directory("./usr/share/product/bin", mode=0o2700),
        directory("./usr/share/product/bin", mode=0o700),
        regular("./usr/share/product/bin/tool", b"tool"),
        regular("./usr/share/applications/product.desktop", b"[Desktop Entry]"),
    ])

    root = extract_deb_directory(package, PREFIX, tmp_path / "nested/out")

    assert root == tmp_path / "nested/out"
    assert root.stat().st_mode & 0o7777 == 0o755
    assert (root / "bin").stat().st_mode & 0o7777 == 0o755
    assert sorted(path.relative_to(root).as_posix() for path in root.rglob("*")) == ["bin", "bin/tool"]
    assert (root / "bin/tool").read_bytes() == b"tool"


@pytest.mark.parametrize(("packaged", "installed"), [(0o4755, 0o755), (0o2755, 0o755), (0o755, 0o755), (0o640, 0o644)])
def test_deb_extraction_keeps_only_whether_a_file_is_executable(tmp_path: Path, packaged: int, installed: int) -> None:
    """A file is installed 0755 when any execute bit is set and 0644 otherwise; setuid and setgid bits are dropped."""
    package = write_deb(tmp_path / "product.deb", [regular("./usr/share/product/helper", mode=packaged)])

    root = extract_deb_directory(package, PREFIX, tmp_path / "out")

    assert (root / "helper").stat().st_mode & 0o7777 == installed


@pytest.mark.parametrize(("link_name", "target", "rel_alias", "expected_link"), [
    ("./usr/share/product/bin/alias", "tool", "bin/alias", Path("tool")),
    ("./usr/share/product/bin/alias", "./tool", "bin/alias", Path("tool")),
    ("./usr/share/product/lib/alias", "../bin/tool", "lib/alias", Path("../bin/tool")),
], ids=["same-dir", "dot-step", "parent-step"])
def test_deb_extraction_keeps_a_relative_link_to_a_file_of_the_subtree(
    tmp_path: Path, link_name: str, target: str, rel_alias: str, expected_link: Path,
) -> None:
    """A symbolic link to a regular file inside the subtree is recreated as a normalized relative link, even when first."""
    package = write_deb(tmp_path / "product.deb", [
        symlink(link_name, target),
        regular("./usr/share/product/bin/tool", b"tool"),
    ])

    root = extract_deb_directory(package, PREFIX, tmp_path / "out")

    alias = root / rel_alias
    assert alias.is_symlink()
    assert alias.readlink() == expected_link
    assert alias.read_bytes() == b"tool"


@pytest.mark.parametrize("tar_format", [tarfile.GNU_FORMAT, tarfile.PAX_FORMAT], ids=["gnu-long", "pax-long"])
def test_deb_extraction_reads_long_paths_and_link_targets(tmp_path: Path, tar_format: int) -> None:
    """Paths and relative symlink targets longer than 100 bytes extract intact in both GNU and PAX tar formats."""
    deep_dir = "segment-" * 16 + "leaf"
    package = write_deb(
        tmp_path / "product.deb",
        [
            symlink("./usr/share/product/alias", f"{deep_dir}/binary-with-a-very-long-packaged-name"),
            regular(f"./usr/share/product/{deep_dir}/binary-with-a-very-long-packaged-name", b"long-payload"),
        ],
        tar_format=tar_format,
    )

    root = extract_deb_directory(package, PREFIX, tmp_path / "out")

    assert (root / "alias").is_symlink()
    assert (root / "alias").read_bytes() == b"long-payload"


@pytest.mark.parametrize("data_member", ["data.tar", "data.tar.gz", "data.tar.xz", "data.tar.bz2"])
def test_deb_extraction_reads_each_supported_data_compression(tmp_path: Path, data_member: str) -> None:
    """The data archive may be plain, gzip, xz or bzip2."""
    package = write_deb(tmp_path / "product.deb", [regular("./usr/share/product/tool", b"tool")],
                        data_member=data_member)

    root = extract_deb_directory(package, PREFIX, tmp_path / "out")

    assert (root / "tool").read_bytes() == b"tool"


@pytest.mark.parametrize(("entries", "tar_format", "message"), [
    ([regular("./usr/share/product/../../etc/evil")], tarfile.GNU_FORMAT, "Unsafe .deb tar entry"),
    ([regular("./usr/share/product/" + "deep/" * 25 + "../" * 27 + "etc/evil")],
     tarfile.PAX_FORMAT, "Unsafe .deb tar entry"),
    ([regular("/usr/share/product/tool")], tarfile.GNU_FORMAT, "Unsafe .deb tar entry"),
    ([regular("./usr/share/product/bin\\tool")], tarfile.GNU_FORMAT, "Unsafe .deb tar entry"),
    ([regular("./usr/share/product")], tarfile.GNU_FORMAT, "Unsafe .deb tar entry"),
    ([symlink("./usr/share/product", "/etc")], tarfile.GNU_FORMAT, "Unsafe .deb tar entry"),
    ([regular("./usr/share/product/tool"), hardlink("./usr/share/product/hard", "./usr/share/product/tool")],
     tarfile.GNU_FORMAT, "Unsafe .deb tar entry"),
    ([device("./usr/share/product/null")], tarfile.GNU_FORMAT, "Unsafe .deb tar entry"),
    ([device("./usr/share/product/sda", block=True)], tarfile.GNU_FORMAT, "Unsafe .deb tar entry"),
    ([fifo("./usr/share/product/pipe")], tarfile.GNU_FORMAT, "Unsafe .deb tar entry"),
    ([_sparse_entry("./usr/share/product/sparse")], tarfile.GNU_FORMAT, "Unsafe .deb tar entry"),
    ([regular("./usr/share/product/tool"), symlink("./usr/share/product/empty", "")],
     tarfile.GNU_FORMAT, "Unsafe .deb tar entry"),
    ([regular("./usr/share/product/tool"), symlink("./usr/share/product/backslash", "bin\\tool")],
     tarfile.GNU_FORMAT, "Unsafe .deb tar entry"),
    ([regular("./usr/share/product/tool"), symlink("./usr/share/product/escape", "../../../etc/passwd")],
     tarfile.GNU_FORMAT, "Unsafe .deb symlink target"),
    ([regular("./usr/share/product/bin/tool"), symlink("./usr/share/product/bin/reenter", "../../bin/tool")],
     tarfile.GNU_FORMAT, "Unsafe .deb symlink target"),
    ([regular("./usr/share/product/bin/tool"), symlink("./usr/share/product/bin/root", "..")],
     tarfile.GNU_FORMAT, "Unsafe .deb symlink target"),
    ([regular("./usr/share/product/tool"), symlink("./usr/share/product/trailing", "tool/")],
     tarfile.GNU_FORMAT, "Unsafe .deb symlink target"),
    ([regular("./usr/share/product/file"), regular("./usr/share/product/tool"),
      symlink("./usr/share/product/via-file-parent", "file/../tool")],
     tarfile.GNU_FORMAT, "Unsafe .deb symlink target"),
    ([regular("./usr/share/product/file"), symlink("./usr/share/product/via-file-dot", "file/./file")],
     tarfile.GNU_FORMAT, "Unsafe .deb symlink target"),
    ([regular("./usr/share/product/file"), symlink("./usr/share/product/via-file-child", "file/child")],
     tarfile.GNU_FORMAT, "Unsafe .deb symlink target"),
    ([regular("./usr/share/product/tool"), symlink("./usr/share/product/absolute", "/etc/passwd")],
     tarfile.GNU_FORMAT, "Unsafe .deb tar entry"),
    ([regular("./usr/share/product/tool"), symlink("./usr/share/product/dangling", "absent")],
     tarfile.GNU_FORMAT, "does not link to an archive file"),
    ([directory("./usr/share/product/dir"), regular("./usr/share/product/dir/tool"),
      symlink("./usr/share/product/dir-link", "dir")],
     tarfile.GNU_FORMAT, "does not link to an archive file"),
    ([regular("./usr/share/product/tool"), symlink("./usr/share/product/outside", "../applications/product.desktop"),
      regular("./usr/share/applications/product.desktop")],
     tarfile.GNU_FORMAT, "Unsafe .deb symlink target"),
    ([regular("./usr/share/product/tool", b"a"), regular("./usr/share/product/tool", b"b")],
     tarfile.GNU_FORMAT, "Duplicate .deb tar entry"),
    ([regular("./usr/share/product/bin", b"a"), regular("./usr/share/product/bin/tool", b"b")],
     tarfile.GNU_FORMAT, "Conflicting .deb tar entry"),
    ([regular("./usr/share/product/bin", b"a"), directory("./usr/share/product/bin")],
     tarfile.GNU_FORMAT, "Conflicting .deb tar entry"),
    ([regular("./usr/share/product/bin/tool", b"a"), regular("./usr/share/product/bin", b"b")],
     tarfile.GNU_FORMAT, "Conflicting .deb tar entry"),
    ([symlink("./usr/share/product/bin", "real/tool"), regular("./usr/share/product/bin/tool", b"b"),
      regular("./usr/share/product/real/tool", b"a")],
     tarfile.GNU_FORMAT, "Conflicting .deb tar entry"),
    ([directory("./usr/share/product/empty")], tarfile.GNU_FORMAT, "contains no files under"),
    ([regular("./usr/share/other/tool")], tarfile.GNU_FORMAT, "contains no files under"),
], ids=[
    "traversal", "pax-traversal", "absolute-path", "backslash-path", "prefix-is-file", "prefix-is-symlink",
    "hard-link", "char-device", "block-device", "fifo", "sparse", "empty-link", "backslash-link",
    "link-above-subtree", "link-climbs-above-and-reenters", "link-to-subtree-root", "trailing-slash-link",
    "link-via-file-parent", "link-via-file-dot", "link-via-file-child", "absolute-link", "dangling-link",
    "link-to-directory", "link-to-file-outside-subtree", "duplicate-path", "file-then-child", "file-then-dir",
    "child-then-file", "symlink-as-dir-prefix", "directories-only-subtree", "empty-subtree",
])
def test_deb_extraction_refuses_an_unsafe_or_empty_subtree(
    tmp_path: Path, entries: list[Entry], tar_format: int, message: str,
) -> None:
    """Unsafe entry types, paths, links, path collisions, or an empty subtree raise ``CliError`` and install nothing."""
    package = write_deb(tmp_path / "product.deb", entries, tar_format=tar_format)

    with pytest.raises(CliError, match=message):
        extract_deb_directory(package, PREFIX, tmp_path / "out")

    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("data_member", ["data.tar", "data.tar.gz", "data.tar.xz", "data.tar.bz2"])
@pytest.mark.parametrize("violation", ["subtree-bytes", "archive-bytes", "longname-header", "trailing-bytes"])
def test_deb_extraction_enforces_size_and_stream_limits_for_every_compression(
    tmp_path: Path, data_member: str, violation: str,
) -> None:
    """Subtree size, archive size, single-header read, and trailing-stream limits hold across plain, gzip, xz and bzip2."""
    if violation == "subtree-bytes":
        info = tarfile.TarInfo("./usr/share/product/huge")
        info.size = 4 * 1024**3 + 1
        raw_tar = info.tobuf(tarfile.GNU_FORMAT) + b"\x00" * 1024
    elif violation == "archive-bytes":
        info = tarfile.TarInfo("./usr/share/other/huge")
        info.size = 8 * 1024**3 + 1
        raw_tar = info.tobuf(tarfile.GNU_FORMAT) + b"\x00" * 1024
    elif violation == "longname-header":
        info = tarfile.TarInfo("././@LongLink")
        info.type = tarfile.GNUTYPE_LONGNAME
        info.size = 1024 * 1024 + 1
        raw_tar = info.tobuf(tarfile.GNU_FORMAT) + b"\x00" * 1024
    else:
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:") as archive:
            entry, payload = regular("./usr/share/product/tool", b"ok")
            assert payload is not None
            archive.addfile(entry, io.BytesIO(payload))
        raw_tar = buf.getvalue() + b"\x00" * (1024 * 1024 + 65536)
    package = _deb_from_raw_tar(tmp_path / "product.deb", raw_tar, data_member=data_member)

    with pytest.raises(CliError, match="exceeds extraction limits"):
        extract_deb_directory(package, PREFIX, tmp_path / "out")

    assert not (tmp_path / "out").exists()


def test_deb_extraction_refuses_an_archive_whose_headers_exceed_the_metadata_budget(tmp_path: Path) -> None:
    """Cumulative PAX header bytes above the metadata budget fail during the scan before any directory is created."""
    entries: list[Entry] = []
    for index in range(18):
        info = tarfile.TarInfo(f"./usr/share/product/file-{index}")
        info.size = 1
        info.pax_headers = {"comment": "x" * 950_000}
        entries.append((info, b"x"))
    package = write_deb(tmp_path / "product.deb", entries, data_member="data.tar.gz", tar_format=tarfile.PAX_FORMAT)

    with pytest.raises(CliError, match="exceeds extraction limits"):
        extract_deb_directory(package, PREFIX, tmp_path / "out")

    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize(("content", "message"), [
    (b"not an ar archive", "missing the standard ar header"),
    (b"!<arch>\n" + ar_member("debian-binary", b"2.0\n"), "no supported data.tar member"),
    (b"!<arch>\n" + ar_member("data.tar.zst", b"zstd"), "no supported data.tar member"),
    (b"!<arch>\n" + b"x" * 60, "Malformed ar member header"),
    (b"!<arch>\n" + ar_member("debian-binary", b"2.0\n")[:30], "Malformed ar member header"),
    (b"!<arch>\n" + f"{'data.tar':<16}{'0':<12}{'0':<6}{'0':<6}{'100644':<8}{'+10':<10}`\n".encode("ascii") + b"0" * 10,
     "Malformed ar member size"),
    (b"!<arch>\n" + f"{'data.tar':<16}{'0':<12}{'0':<6}{'0':<6}{'100644':<8}{'999':<10}`\n".encode("ascii") + b"short",
     "Truncated ar member"),
    (b"!<arch>\n" + ar_member("extra", b"x") * 65, "exceeds ar member limit"),
    (b"!<arch>\n" + ar_member("data.tar", _negative_size_tar_bytes("./usr/share/product/neg")),
     "Cannot extract verified .deb archive"),
    (b"!<arch>\n" + ar_member("data.tar.xz", b"not xz data"), "Cannot extract verified .deb archive"),
    (_truncated_xz_deb_bytes(), "Cannot extract verified .deb archive"),
    (_chained_longname_deb_bytes(), "Cannot extract verified .deb archive"),
], ids=[
    "not-ar", "no-data-member", "unsupported-compression", "bad-header-magic", "truncated-header",
    "non-digit-size", "truncated-member", "too-many-ar-members", "negative-tar-size",
    "corrupt-data", "truncated-xz-footer", "chained-longname-recursion",
])
def test_deb_extraction_refuses_a_file_that_is_not_a_readable_package(tmp_path: Path, content: bytes, message: str) -> None:
    """Malformed ``ar`` framing, truncated members, negative tar sizes, corrupt streams and deep header chains raise ``CliError``."""
    package = tmp_path / "product.deb"
    package.write_bytes(content)

    with pytest.raises(CliError, match=message):
        extract_deb_directory(package, PREFIX, tmp_path / "out")

    assert not (tmp_path / "out").exists()


def test_deb_extraction_refuses_an_existing_destination_without_removing_it(tmp_path: Path) -> None:
    """When ``destination`` already exists, extraction fails with ``CliError`` and leaves the existing directory intact."""
    package = write_deb(tmp_path / "product.deb", [regular("./usr/share/product/tool", b"new")])
    destination = tmp_path / "out"
    destination.mkdir()
    (destination / "existing.txt").write_bytes(b"keep")

    with pytest.raises(CliError, match="Cannot extract verified .deb archive"):
        extract_deb_directory(package, PREFIX, destination)

    assert (destination / "existing.txt").read_bytes() == b"keep"
    assert not (destination / "tool").exists()


@pytest.mark.parametrize("prefix", ["", "/", ".", "usr/../etc", "usr/./share", "usr//share", "usr\\share", "usr\x00share"])
def test_deb_extraction_refuses_a_prefix_that_names_no_subtree(tmp_path: Path, prefix: str) -> None:
    """An empty prefix or one with dot, parent, empty, backslash or NUL steps is refused before the package is read."""
    with pytest.raises(CliError, match="Invalid .deb extraction prefix"):
        extract_deb_directory(tmp_path / "absent.deb", prefix, tmp_path / "out")
