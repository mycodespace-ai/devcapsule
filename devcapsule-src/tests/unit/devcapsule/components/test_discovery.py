"""Vendor discovery from supplied metadata."""

import pytest

from devcapsule.compat import CliError
from devcapsule.components.discovery import EclipseDiscovery, VscodeDiscovery


LISTING = b"""
    eclipse-jee-2099-12-R-linux-gtk-x86_64.tar.gz
    eclipse-java-2099-12-M1-linux-gtk-x86_64.tar.gz
    eclipse-java-2030-09-R-linux-gtk-x86_64.tar.gz
    eclipse-java-2099-12-R-linux-gtk-aarch64.tar.gz
"""


@pytest.mark.parametrize("current,expected", [("2030-06-R", ["2030-09-R"]), ("2030-09-R", [])])
def test_eclipse_java_updates(current: str, expected: list[str]) -> None:
    """Only newer stable Java packages for the requested platform qualify."""
    channel = EclipseDiscovery(lambda: LISTING)
    report = channel.check(current, "linux-amd64")
    assert [candidate.version for candidate in report.candidates] == expected


def test_missing_java_package_is_inconclusive() -> None:
    """Missing metadata must not be reported as an up-to-date installation."""
    channel = EclipseDiscovery(lambda: b"missing package")
    with pytest.raises(CliError, match="expected one stable"):
        channel.check("2030-09-R", "linux-amd64")


VSCODE_ARCHIVE = "https://vscode.download.prss.microsoft.com/dbazure/download/stable/abc/code-stable-x64-1.tar.gz"


def vscode_release(**changed: object) -> dict[str, object]:
    """A well-formed stable release answer, with the given fields replaced."""
    return {"url": VSCODE_ARCHIVE, "productVersion": "1.144.0", "sha256hash": "a" * 64, **changed}


@pytest.mark.parametrize("current,expected", [("1.143.1", ["1.144.0"]), ("1.144.0", [])])
def test_vscode_offers_only_a_newer_stable_release(current: str, expected: list[str]) -> None:
    """A stable release newer than the current version is the one candidate; the current one is none."""
    channel = VscodeDiscovery(lambda _url: vscode_release())

    report = channel.check(current, "linux-amd64")

    assert [candidate.version for candidate in report.candidates] == expected


@pytest.mark.parametrize("platform,arch", [("linux-amd64", "linux-x64"), ("linux-arm64", "linux-arm64")])
def test_vscode_reads_the_stable_feed_of_the_capsule_platform(platform: str, arch: str) -> None:
    """The one read is Microsoft's stable update feed for the platform's architecture."""
    seen: list[str] = []

    def read(url: str) -> object:
        seen.append(url)
        return vscode_release()

    VscodeDiscovery(read).check("1.143.1", platform)

    assert seen == [f"https://update.code.visualstudio.com/api/update/{arch}/stable/latest"]


def test_vscode_refuses_an_unsupported_platform_without_reading() -> None:
    """A platform with no adapter is refused before the feed is read."""
    seen: list[str] = []
    channel = VscodeDiscovery(lambda url: seen.append(url))

    with pytest.raises(CliError, match="No discovery adapter for darwin-arm64"):
        channel.check("1.143.1", "darwin-arm64")

    assert seen == []


@pytest.mark.parametrize("release", [
    vscode_release(url="http://vscode.download.prss.microsoft.com/code.tar.gz"),
    vscode_release(url="https:///code.tar.gz"),
    vscode_release(url="https://user@vscode.download.prss.microsoft.com/code.tar.gz"),
    vscode_release(url="https://vscode.download.prss.microsoft.com/code.tar.gz?sig=1"),
    vscode_release(url="https://vscode.download.prss.microsoft.com/code.deb"),
    vscode_release(url=None),
    vscode_release(sha256hash="short"),
    vscode_release(sha256hash=None),
    vscode_release(productVersion="1.144.0-insider"),
    vscode_release(productVersion="insiders"),
    [],
], ids=["http", "no-host", "credentials", "query", "not-a-tarball", "missing-url", "short-digest", "missing-digest", "prerelease", "no-version", "not-an-object"])
def test_vscode_malformed_release_is_inconclusive(release: object) -> None:
    """An answer without an HTTPS tarball, a SHA-256 and a dotted stable version is reported as unavailable."""
    channel = VscodeDiscovery(lambda _url: release)

    with pytest.raises(CliError, match="unavailable"):
        channel.check("1.143.1", "linux-amd64")
