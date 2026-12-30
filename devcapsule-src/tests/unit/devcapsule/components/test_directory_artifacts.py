"""Contracts for extracting a verified toolchain into a fresh directory."""

import io
from pathlib import Path
import tarfile

import pytest

from devcapsule.compat import CliError
from devcapsule.components.directory_artifacts import extract_deb_directory, extract_tar_directory
from tests.deb_fixture import Entry, ar_member, directory, hardlink, regular, symlink, write_deb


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


def test_deb_extraction_yields_only_the_named_subtree(tmp_path: Path) -> None:
    """Files under the prefix land relative to it; the package's other files are left out."""
    package = write_deb(tmp_path / "product.deb", [
        directory("./usr/share/product"),
        regular("./usr/share/product/bin/tool", b"tool"),
        regular("./usr/share/applications/product.desktop", b"[Desktop Entry]"),
    ])

    root = extract_deb_directory(package, PREFIX, tmp_path / "out")

    assert root == tmp_path / "out"
    assert sorted(path.relative_to(root).as_posix() for path in root.rglob("*")) == ["bin", "bin/tool"]
    assert (root / "bin/tool").read_bytes() == b"tool"


@pytest.mark.parametrize(("packaged", "installed"), [(0o4755, 0o755), (0o2755, 0o755), (0o755, 0o755), (0o640, 0o644)])
def test_deb_extraction_keeps_only_whether_a_file_is_executable(tmp_path: Path, packaged: int, installed: int) -> None:
    """A file is installed 0755 when any execute bit is set and 0644 otherwise; setuid and setgid bits are dropped."""
    package = write_deb(tmp_path / "product.deb", [regular("./usr/share/product/helper", mode=packaged)])

    root = extract_deb_directory(package, PREFIX, tmp_path / "out")

    assert (root / "helper").stat().st_mode & 0o7777 == installed


def test_deb_extraction_keeps_a_relative_link_to_a_file_of_the_subtree(tmp_path: Path) -> None:
    """A symbolic link to a regular file inside the subtree is recreated as a relative link, also when the link comes first."""
    package = write_deb(tmp_path / "product.deb", [
        symlink("./usr/share/product/bin/alias", "tool"),
        regular("./usr/share/product/bin/tool", b"tool"),
    ])

    root = extract_deb_directory(package, PREFIX, tmp_path / "out")

    assert (root / "bin/alias").is_symlink()
    assert (root / "bin/alias").read_bytes() == b"tool"


@pytest.mark.parametrize("data_member", ["data.tar", "data.tar.gz", "data.tar.xz", "data.tar.bz2"])
def test_deb_extraction_reads_each_supported_data_compression(tmp_path: Path, data_member: str) -> None:
    """The data archive may be plain, gzip, xz or bzip2."""
    package = write_deb(tmp_path / "product.deb", [regular("./usr/share/product/tool", b"tool")],
                        data_member=data_member)

    root = extract_deb_directory(package, PREFIX, tmp_path / "out")

    assert (root / "tool").read_bytes() == b"tool"


@pytest.mark.parametrize(("entries", "message"), [
    ([regular("./usr/share/product/../../etc/evil")], "Unsafe .deb tar entry"),
    ([regular("/usr/share/product/tool")], "Unsafe .deb tar entry"),
    ([regular("./usr/share/product/tool"), hardlink("./usr/share/product/hard", "./usr/share/product/tool")],
     "Unsafe .deb tar entry"),
    ([regular("./usr/share/product/tool"), symlink("./usr/share/product/escape", "../../../etc/passwd")],
     "Unsafe .deb symlink target"),
    ([regular("./usr/share/product/tool"), symlink("./usr/share/product/absolute", "/etc/passwd")],
     "Unsafe .deb tar entry"),
    ([regular("./usr/share/product/tool"), symlink("./usr/share/product/dangling", "absent")],
     "does not link to an archive file"),
    ([regular("./usr/share/product/tool"), symlink("./usr/share/product/outside", "../applications/product.desktop"),
      regular("./usr/share/applications/product.desktop")], "Unsafe .deb symlink target"),
    ([regular("./usr/share/product/tool", b"a"), regular("./usr/share/product/tool", b"b")], "Duplicate .deb tar entry"),
    ([regular("./usr/share/other/tool")], "contains no files under"),
], ids=["traversal", "absolute-path", "hard-link", "link-above-subtree", "absolute-link", "dangling-link",
        "link-to-file-outside-subtree", "duplicate-path", "empty-subtree"])
def test_deb_extraction_refuses_an_unsafe_or_empty_subtree(tmp_path: Path, entries: list[Entry], message: str) -> None:
    """Traversal, absolute names, hard links, links that leave the subtree or name no packaged file, duplicate paths and an empty subtree raise ``CliError`` and install nothing."""
    package = write_deb(tmp_path / "product.deb", entries)

    with pytest.raises(CliError, match=message):
        extract_deb_directory(package, PREFIX, tmp_path / "out")

    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize(("content", "message"), [
    (b"not an ar archive", "missing the standard ar header"),
    (b"!<arch>\n" + ar_member("debian-binary", b"2.0\n"), "no supported data.tar member"),
    (b"!<arch>\n" + ar_member("data.tar.zst", b"zstd"), "no supported data.tar member"),
    (b"!<arch>\n" + b"x" * 60, "Malformed ar member header"),
    (b"!<arch>\n" + ar_member("debian-binary", b"2.0\n")[:30], "Malformed ar member header"),
    (b"!<arch>\n" + ar_member("data.tar.xz", b"not xz data"), "Cannot extract verified .deb archive"),
], ids=["not-ar", "no-data-member", "unsupported-compression", "bad-header-magic", "truncated-header", "corrupt-data"])
def test_deb_extraction_refuses_a_file_that_is_not_a_readable_package(tmp_path: Path, content: bytes, message: str) -> None:
    """A file without the ``ar`` framing, a supported data member or readable data raises ``CliError``."""
    package = tmp_path / "product.deb"
    package.write_bytes(content)

    with pytest.raises(CliError, match=message):
        extract_deb_directory(package, PREFIX, tmp_path / "out")


@pytest.mark.parametrize("prefix", ["", "/", "usr/../etc"])
def test_deb_extraction_refuses_a_prefix_that_names_no_subtree(tmp_path: Path, prefix: str) -> None:
    """An empty prefix or one with a parent step is refused before the package is read."""
    with pytest.raises(CliError, match="Invalid .deb extraction prefix"):
        extract_deb_directory(tmp_path / "absent.deb", prefix, tmp_path / "out")
