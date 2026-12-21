"""Public contracts for publishing and consuming data-only upgrade catalogs."""
from __future__ import annotations

from copy import deepcopy
from typing import Any

import pytest

from devcapsule.compat import CliError
from devcapsule.components.discovery import JetBrainsDiscovery
from devcapsule.configuration.trust import BASE_REPOSITORY
from devcapsule.platforms import Platform
from devcapsule.resolution_matrix import MATRICES
from devcapsule.upgrade_catalog import (
    IDES, jetbrains_archive, jetbrains_pin, publication, release_pin, software_changes,
)

AMD = MATRICES[Platform.LINUX_AMD64]
ARM = MATRICES[Platform.LINUX_ARM64]


def test_catalog_offers_platform_defaults_for_every_known_ide() -> None:
    """Publication includes the current archive on each supported platform."""
    catalog = publication()
    for platform, matrix in MATRICES.items():
        data = catalog["platforms"][str(platform)]
        assert set(data["ides"]) == IDES
        for name in IDES:
            assert data["ides"][name]["pin"] == matrix.component_pins()[name]
        assert matrix.base_image(data["base"]["reference"]) is not None


@pytest.fixture
def document() -> dict[str, Any]:
    return {"upgrade-catalog": deepcopy(publication())}


@pytest.mark.parametrize("platform", list(MATRICES))
@pytest.mark.parametrize("component", sorted(IDES | {"base"}))
def test_release_preview_recovers_exactly_one_published_table(document: dict[str, Any], platform: Platform, component: str) -> None:
    """A reader gets the selected platform's reviewed table, including an IDE's native dependencies."""
    inputs = document["upgrade-catalog"]["platforms"][str(platform)]
    expected = inputs["base"] if component == "base" else inputs["ides"][component]["pin"]
    result = release_pin(document, MATRICES[platform], component, "latest")
    assert result == expected and result is not expected


@pytest.mark.parametrize("field,value", [
    ("reference", ARM.base_images()[-1].reference), ("contract", "wrong@9"),
    ("reference", "example.org/my-base:latest"), ("command", "unexpected"),
])
def test_release_cannot_change_base_source_or_contract(document: dict[str, Any], field: str, value: str) -> None:
    """An invalid, foreign or mismatched base must never reach preparation."""
    document["upgrade-catalog"]["platforms"][str(AMD.platform)]["base"][field] = value
    with pytest.raises(CliError, match="base"):
        release_pin(document, AMD, "base", "latest")


def test_later_base_outside_matrix_is_a_preview_candidate(document: dict[str, Any]) -> None:
    """A release can offer a new immutable pin without updating this reader."""
    entry = document["upgrade-catalog"]["platforms"][str(AMD.platform)]["base"]
    entry["reference"] = BASE_REPOSITORY + "@sha256:" + "f" * 64
    result = release_pin(document, AMD, "base", "latest")
    assert result == entry


@pytest.mark.parametrize("field,value", [
    ("url", "https://download.eclipse.org.invalid/bad"), ("sha256", "bad"), ("version", "bad\nname"),
    ("delivery-policy", "new"), ("terms-url", "https://example.test"), ("upstream-sha512", "invalid"),
    ("native-packages", {}), ("unknown", "entry"),
])
def test_release_pin_cannot_override_trusted_installer_inputs(document: dict[str, Any], field: str, value: Any) -> None:
    """Changed origins, installation terms, dependency sets or malformed integrity fields are refused."""
    document["upgrade-catalog"]["platforms"][str(AMD.platform)]["ides"]["eclipse"]["pin"][field] = value
    with pytest.raises(CliError):
        release_pin(document, AMD, "eclipse", "latest")


@pytest.mark.parametrize("entry", [{}, {"format": True}, {"format": 1, "platforms": []}])
def test_invalid_catalog_does_not_select_an_unrelated_platform(entry: dict[str, Any]) -> None:
    """A reader fails closed when the data format or platform is absent."""
    with pytest.raises(CliError, match="catalog"):
        release_pin({"upgrade-catalog": entry}, AMD, "base", "latest")


@pytest.mark.parametrize("component", ["base", "codium"])
def test_explicit_selection_never_substitutes_latest(document: dict[str, Any], component: str) -> None:
    """An unavailable exact version or digest requires a new decision."""
    with pytest.raises(CliError, match="published"):
        release_pin(document, AMD, component, "different")


def test_unknown_materializer_needs_a_launcher_upgrade(document: dict[str, Any]) -> None:
    """A new release cannot ask this launcher to use an unknown installation recipe."""
    document["upgrade-catalog"]["platforms"][str(AMD.platform)]["ides"]["codium"]["recipe"] = "new"
    with pytest.raises(CliError, match="installer"):
        release_pin(document, AMD, "codium", "latest")


def test_unexpected_native_package_fields_fail_before_download(document: dict[str, Any]) -> None:
    """A native dependency cannot add an installation instruction."""
    packages = document["upgrade-catalog"]["platforms"][str(AMD.platform)]["ides"]["eclipse"]["pin"]["native-packages"]
    next(iter(packages.values()))["action"] = "other"
    with pytest.raises(CliError, match="dependency"):
        release_pin(document, AMD, "eclipse", "latest")


URL = "https://download.jetbrains.com/python/pycharm-2099.1.tar.gz"


def vendor_document(url: str) -> dict[str, Any]:
    return {"PY": [{"version": "2099.1", "type": "release",
                    "downloads": {"linux": {"link": url, "checksumLink": url + ".sha256"}}}]}


def test_vendor_selection_binds_product_version_and_platform() -> None:
    """The selected Linux archive belongs to the advertised stable product."""
    document = vendor_document(URL)
    _, url = jetbrains_archive(JetBrainsDiscovery(), document, "pycharm", "linux-amd64", "latest")
    assert url == document["PY"][0]["downloads"]["linux"]["link"]


@pytest.mark.parametrize("document,request_version", [
    ({}, "latest"), (vendor_document("https://example.test/other"), "latest"), (vendor_document(URL), "other"),
])
def test_wrong_vendor_metadata_is_refused_before_fetching_a_checksum(document: dict[str, Any], request_version: str) -> None:
    """Missing releases, mismatched origins and unavailable versions cannot redirect checksum lookup."""
    with pytest.raises(CliError, match="pycharm"):
        jetbrains_archive(JetBrainsDiscovery(), document, "pycharm", "linux-amd64", request_version)


def test_vendor_pin_preserves_installer_contract() -> None:
    """A verified vendor response replaces archive identity while preserving installation policy."""
    template = {"variant": "professional", "delivery-policy": "local-materialization"}
    result = jetbrains_pin(template, "2099.1", URL, b"f" * 64 + b" *pycharm-2099.1.tar.gz")
    assert template.items() <= result.items()
    assert result["url"] == URL and set(result) == set(template) | {"version", "sha256", "url"}


@pytest.mark.parametrize("checksum", [b"", b"bad", b"e" * 64 + b" other.tar.gz"])
def test_checksum_must_belong_to_selected_archive(checksum: bytes) -> None:
    """A wrong filename or invalid checksum fails before any archive download."""
    with pytest.raises(CliError, match="SHA-256"):
        jetbrains_pin({}, "2099.1", URL, checksum)


def test_report_distinguishes_changed_pins_from_changed_versions() -> None:
    """Report changed base and rebuilt or replaced tools without an unchanged tool or duplicate selector."""
    before = {"base": {"reference": "old"}, "components": {"ide": {"version": "a", "url": "old"},
              "same": {}, "removed": {}, "interactive-surface": "ide"}}
    after = {"base": {"reference": "new"}, "components": {"ide": {"version": "a", "url": "new"},
             "same": {}, "added": {}, "interactive-surface": "ide"}}
    report = software_changes(before, after)
    assert len(report) == 4 and any("pin changed" in line for line in report)
    assert any("removed" in line for line in report) and any("added" in line for line in report)
