"""Vendor discovery from supplied metadata."""

import pytest

from devcapsule.compat import CliError
from devcapsule.components.discovery import EclipseDiscovery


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
