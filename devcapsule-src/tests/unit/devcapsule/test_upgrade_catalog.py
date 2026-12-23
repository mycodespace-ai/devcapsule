"""Public contracts for publishing and consuming data-only upgrade catalogs."""
from __future__ import annotations

from copy import deepcopy
from typing import Any

import pytest

from devcapsule.compat import CliError
from devcapsule.configuration.trust import BASE_REPOSITORY, HomeTrust, base_channel
from devcapsule.platforms import Platform
from devcapsule.resolution_matrix import MATRICES
from devcapsule.upgrade_catalog import (
    IDES, RELEASE_MANIFEST, base_approval, preview_source, jetbrains_archive, jetbrains_pin, publication, release_pin, software_changes,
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
    _, url = jetbrains_archive(document, "pycharm", "linux-amd64", "latest")
    assert url == document["PY"][0]["downloads"]["linux"]["link"]


@pytest.mark.parametrize("document,request_version", [
    ({}, "latest"), (vendor_document("https://example.test/other"), "latest"), (vendor_document(URL), "other"),
])
def test_wrong_vendor_metadata_is_refused_before_fetching_a_checksum(document: dict[str, Any], request_version: str) -> None:
    """Missing releases, mismatched origins and unavailable versions cannot redirect checksum lookup."""
    with pytest.raises(CliError, match="pycharm"):
        jetbrains_archive(document, "pycharm", "linux-amd64", request_version)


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


@pytest.mark.parametrize("name", ["base", "vscode", "codium", "eclipse"])
def test_reviewed_pins_use_the_release_manifest(name: str) -> None:
    """The release metadata endpoint is fixed by the launcher."""
    assert preview_source(name, name, False) == RELEASE_MANIFEST


@pytest.mark.parametrize("name", ["pycharm", "intellij", "rider"])
def test_vendor_previews_use_the_selected_products_release_feed(name: str) -> None:
    """JetBrains metadata comes from its own service with no project URL."""
    assert preview_source(name, name, False).startswith("https://data.services.jetbrains.com/")


@pytest.mark.parametrize("name", ["base", "rider"])
def test_preview_never_switches_a_local_override_or_another_ide(name: str) -> None:
    """Before reading any metadata the selected override and IDE must be respected."""
    with pytest.raises(CliError, match="override|selected IDE"):
        preview_source(name, "pycharm", True)


@pytest.mark.parametrize("answers", [[], [("base-image", "default")] * 2])
def test_untrusted_base_requires_exactly_one_explicit_answer(answers: list[tuple[str, str]]) -> None:
    """A missing or repeated approval cannot activate a new base."""
    with pytest.raises(CliError, match="--authorize base-image default"):
        base_approval("pin", HomeTrust(), answers)


@pytest.mark.parametrize("trusted", [True, False])
def test_base_consent_leaves_other_decisions_untouched(trusted: bool) -> None:
    """Channel consent and explicit base approval both preserve separate software decisions."""
    from datetime import datetime, timezone
    home = HomeTrust()
    answers = [("other", "false")]
    if trusted:
        home = home.with_channel(base_channel(), accepted_at=datetime(2026, 1, 1, tzinfo=timezone.utc))
    else:
        answers.append(("base-image", "default"))
    assert base_approval("pin", home, answers) == [("other", "false")]


@pytest.mark.parametrize("override", [True, False])
def test_pending_family_only_applies_to_the_published_image(document: dict[str, Any], override: bool) -> None:
    """A local override cannot borrow a pending declaration to qualify an upgrade."""
    from devcapsule.upgrade_catalog import preview_family
    entry = document["upgrade-catalog"]["platforms"][str(AMD.platform)]
    entry["base"]["reference"] = BASE_REPOSITORY + "@sha256:" + "e" * 64
    expected = None if override else entry["base"]["contract"].split("@")[0]
    assert preview_family(AMD, {**entry, "platform": str(AMD.platform)}, override) == expected


def test_rebuilt_local_image_is_reported_even_at_the_same_tag() -> None:
    """The local image identity distinguishes two builds with an identical reference."""
    prior = {"base": {"reference": "local:dev", "image-id": "previous"}}
    current = {"base": {"reference": "local:dev", "image-id": "new"}}
    assert software_changes(prior, current) == ("base local:dev (local image changed)",)


def test_an_invalid_history_entry_gives_a_configuration_error() -> None:
    """Malformed component history raises a handled configuration error instead of breaking a launch."""
    with pytest.raises(CliError, match="table"):
        software_changes({"components": {"ide": "bad"}}, {"components": {"ide": {}}})


def test_base_preview_changes_only_the_reference_table() -> None:
    """The candidate preserves all unrelated pins, including locally omitted tools, and leaves inputs alone."""
    from devcapsule.upgrade_catalog import replace_pin
    original = {"base": {"reference": "old"}, "components": {"hidden": {"version": "private"}}}
    candidate, _ = replace_pin(original, "base", {"reference": "new"})
    assert candidate["base"] != original["base"]
    assert candidate["components"] == original["components"]
    assert candidate["components"] is not original["components"]


@pytest.mark.parametrize("name", ["base", "pycharm"])
def test_same_image_or_ide_does_not_detach_the_checkout(name: str) -> None:
    """A changed builder label alone or an identical IDE table offers no software change."""
    from devcapsule.upgrade_catalog import replace_pin
    original = {"base": {"reference": "same"}, "components": {"pycharm": {"version": "current"}}}
    pin = {"reference": "same", "build-mnemonic": "new"} if name == "base" else {"version": "current"}
    with pytest.raises(CliError, match="already selected"):
        replace_pin(original, name, pin)


def test_same_version_rebuild_is_a_real_ide_change() -> None:
    """Different archive bytes for one IDE version still need a reviewable preview."""
    from devcapsule.upgrade_catalog import replace_pin
    original = {"components": {"ide": {"version": "current", "sha256": "before"}}}
    candidate, change = replace_pin(original, "ide", {"version": "current", "sha256": "after"})
    assert candidate != original and "pin changed" in change
