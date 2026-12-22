"""Publish and read data-only base and IDE pins for installed launchers.

The release job calls publication. A preview uses release_pin for a released
catalog, or jetbrains_archive and jetbrains_pin for a fresh vendor build.
No document supplies an installer, authorization, command or host setting.
preview_source and base_approval decide a preview's endpoint and a new
base's consent. software_changes describes a launch's changes.
"""
from __future__ import annotations

from copy import deepcopy
import re
import tomllib
from typing import Any, Mapping, Sequence
from urllib.parse import urlsplit

from devcapsule.compat import CliError
from devcapsule.components.catalog import INTERACTIVE_SURFACES
from devcapsule.components.discovery import JetBrainsDiscovery, exact_version
from devcapsule.configuration.capability_selection import pending_base_contract
from devcapsule.configuration.file_formats import table
from devcapsule.configuration.trust import BASE_CHANNEL, HomeTrust, base_channel, channels_for
from devcapsule.materialization import surface_profile
from devcapsule.resolution_matrix import MATRICES, ResolutionMatrix

__all__ = [
    "AlreadySelected", "IDES", "JETBRAINS", "RELEASE_MANIFEST", "base_approval", "jetbrains_archive", "jetbrains_pin",
    "preview_source", "preview_family", "replace_pin", "publication", "release_pin", "software_changes",
]

RELEASE_MANIFEST = "https://github.com/mycodespace-ai/devcapsule/releases/latest/download/release-manifest.json"
JETBRAINS = {"pycharm": "python/pycharm", "intellij": "idea/idea", "rider": "rider/JetBrains.Rider"}
IDES = frozenset(INTERACTIVE_SURFACES) - {"xfce4-terminal"}


def preview_family(matrix: ResolutionMatrix, lock: Mapping[str, Any], local_override: bool) -> str | None:
    """A preview may rely on a pending family only when the actual pin will be inspected."""
    known = matrix.base_family(lock)
    if known is not None or local_override:
        return known
    pending = pending_base_contract(lock)
    return pending.split("@")[0] if pending else None


def preview_source(component: str, selected_ide: str, local_image: bool) -> str:
    """Choose the fixed metadata endpoint before any network access."""
    if component == "base":
        if local_image:
            raise CliError("A local image override is active. Restore the project base with "
                           "'devcapsule project config authorize base-image default' before changing the base.")
    elif component not in IDES or component != selected_ide:
        raise CliError("Only the selected IDE can be updated.")
    if component in JETBRAINS:
        vendor = INTERACTIVE_SURFACES[component].discovery_channel()
        assert isinstance(vendor, JetBrainsDiscovery)
        return vendor.source
    return RELEASE_MANIFEST


def base_approval(reference: str, trust: HomeTrust,
                  answers: Sequence[tuple[str, str]]) -> list[tuple[str, str]]:
    """Require channel trust or one explicit digest approval. Return the remaining acquisition decisions."""
    if not trust.covers(base_channel()) and ("base-image", "default") not in answers:
        raise CliError(f"Approve the exact previewed base {reference} with --authorize base-image default. "
                       "Current selection unchanged.")
    remaining = list(answers)
    if ("base-image", "default") in remaining:
        remaining.remove(("base-image", "default"))
    if any(name == "base-image" for name, _ in remaining):
        raise CliError("Use --authorize base-image default once for the exact previewed base.")
    return remaining


def publication() -> dict[str, Any]:
    """The release manifest's versioned catalog, using the same pins as new locks."""
    platforms = {}
    for platform, matrix in MATRICES.items():
        pins = matrix.component_pins()
        platforms[str(platform)] = {
            "base": tomllib.loads(matrix.resolve(["python-ide"]).render_lock())["base"],
            "ides": {name: {"pin": pins[name], "recipe": surface_profile(name).recipe_id,
                            "recipe-version": surface_profile(name).recipe_version}
                     for name in sorted(IDES) if name in pins},
        }
    return {"format": 1, "platforms": platforms}


def _archive(pin: Mapping[str, Any], example: Mapping[str, Any]) -> None:
    url = pin["url"]
    origin = urlsplit(example["url"]).netloc
    if (not isinstance(url, str) or not url.startswith(f"https://{origin}/")
            or any(c.isspace() or not c.isprintable() for c in url)
            or not isinstance(pin["sha256"], str) or not re.fullmatch("[0-9a-f]{64}", pin["sha256"])
            or not isinstance(pin["version"], str) or not re.fullmatch(r"[a-zA-Z0-9.+:~_-]{1,128}", pin["version"])):
        raise CliError("Invalid archive origin, checksum or version in the published catalog.")


def release_pin(document: Any, matrix: ResolutionMatrix, component: str, requested: str) -> dict[str, Any]:
    """Read one platform's release pin. Refuse changes to the installer's contract."""
    try:
        catalog = document["upgrade-catalog"]
        if type(catalog["format"]) is not int or catalog["format"] != 1:
            raise CliError("Unsupported upgrade catalog format. Upgrade the launcher.")
        entries = catalog["platforms"][str(matrix.platform)]
        if component == "base":
            base = entries["base"]
            if (not isinstance(base, dict) or set(base) != {"reference", "contract", "recipe-source", "build-mnemonic"}
                    or not all(isinstance(v, str) and v.isprintable() and v for v in base.values())
                    or BASE_CHANNEL not in channels_for({"base": base})):
                raise CliError("The published base must pin a DevCapsule repository digest and contract.")
            image = matrix.base_image(base["reference"])
            identity = image.contract.identity if image else pending_base_contract(
                {"base": base, "platform": str(matrix.platform)})
            if identity != base["contract"]:
                raise CliError("Published base contract or platform disagrees with the catalog.")
            if requested not in ("latest", base["reference"]):
                raise CliError("That digest is not the published base for this platform.")
            return dict(base)
        entry = entries["ides"][component]
        profile = surface_profile(component)
        if (entry["recipe"], entry["recipe-version"]) != (profile.recipe_id, profile.recipe_version):
            raise CliError(f"The published {component} needs a newer installer. Upgrade the launcher.")
        pin = entry["pin"]
        example = matrix.component_pins()[component]
        variable = {"url", "version", "sha256", "upstream-sha512", "native-packages"}
        if (not isinstance(pin, dict) or set(pin) != set(example)
                or any(pin[key] != example[key] for key in set(example) - variable)):
            raise CliError(f"The published {component} changes the installation or terms. Upgrade the launcher.")
        _archive(pin, example)
        if "native-packages" in example:
            packages = pin["native-packages"]
            if not isinstance(packages, dict) or set(packages) != set(example["native-packages"]):
                raise CliError("The native dependency set changed. Upgrade the launcher.")
            for name, package in packages.items():
                if not isinstance(package, dict) or set(package) != {"version", "url", "sha256"}:
                    raise CliError("Invalid published native dependency.")
                _archive(package, example["native-packages"][name])
        if "upstream-sha512" in pin and not re.fullmatch("[0-9a-f]{128}", pin["upstream-sha512"]):
            raise CliError("Invalid upstream checksum in the published catalog.")
        if requested not in ("latest", pin["version"]):
            raise CliError(f"The published catalog offers {component} {pin['version']}. Preview that version or latest.")
        return deepcopy(pin)
    except (KeyError, TypeError, ValueError) as exc:
        raise CliError(f"Missing or malformed upgrade catalog for {component} on {matrix.platform}. "
                       "Use a release with a compatible catalog or retry later.") from exc


def jetbrains_archive(document: Any, component: str, platform: str,
                      requested: str) -> tuple[str, str]:
    """Return a stable product version and the vendor URL after checking product and architecture."""
    try:
        channel = INTERACTIVE_SURFACES[component].discovery_channel()
        assert isinstance(channel, JetBrainsDiscovery)
        releases = next((document[k] for k in channel.product_keys if k in document), None)
        if not isinstance(releases, list) or not releases:
            raise ValueError("expected stable releases")
        if requested == "latest":
            if len(releases) != 1:
                raise ValueError("expected one latest release")
            release = releases[0]
        else:
            version = exact_version(requested)
            release = next((r for r in releases if isinstance(r, dict) and r.get("version") == version and r.get("type") == "release"), None)
            if release is None:
                raise CliError(f"JetBrains does not offer a stable {component} {version} archive.")
        if release["type"] != "release":
            raise ValueError("expected a stable release")
        version = exact_version(release["version"])
        key, suffix = {"linux-amd64": ("linux", ""), "linux-arm64": ("linuxARM64", "-aarch64")}[platform]
        artifact = release["downloads"][key]
        url = f"https://download.jetbrains.com/{JETBRAINS[component]}-{version}{suffix}.tar.gz"
        if artifact["link"] != url or artifact["checksumLink"] != url + ".sha256":
            raise ValueError("unexpected archive or checksum location")
        return version, url
    except (KeyError, TypeError, ValueError, IndexError) as exc:
        raise CliError(f"Cannot establish a stable {component} archive for {platform}: {exc}") from exc


def jetbrains_pin(template: Mapping[str, Any], version: str, url: str, checksum: bytes) -> dict[str, Any]:
    """Bind the vendor checksum to the exact selected archive, retaining the known installer."""
    parts = checksum.split()
    if (len(parts) not in (1, 2) or not re.fullmatch(b"[a-fA-F0-9]{64}", parts[0])
            or (len(parts) == 2 and parts[1].removeprefix(b"*") != url.rsplit("/", 1)[1].encode())):
        raise CliError("Expected the vendor SHA-256 for the selected IDE archive.")
    return {**template, "version": version, "url": url, "sha256": parts[0].decode().lower()}


class AlreadySelected(CliError):
    """The channel offered the existing pin."""


def _channel_pin(pin: Mapping[str, Any]) -> dict[str, Any]:
    """The npm channel supplies integrity. Ignore only the locally computed SHA-256."""
    return {key: _channel_pin(value) if isinstance(value, dict) else value
            for key, value in pin.items() if key != "sha256" or "integrity" not in pin}


def replace_pin(composition: dict[str, Any], component: str,
                metadata: Mapping[str, Any]) -> tuple[dict[str, Any], str]:
    """Replace one pin in a copy. Identical software must never detach a checkout from its project."""
    candidate = deepcopy(composition)
    if component == "base":
        existing = composition["base"]["reference"]
        offered = metadata["reference"]
        if offered == existing:
            raise AlreadySelected(f"base {offered} is already selected. Nothing to preview. Current selection unchanged.")
        candidate["base"] = deepcopy(dict(metadata))
    else:
        previous = composition["components"][component]
        existing = previous["version"]
        offered = metadata["version"]
        if previous == metadata or (previous.get("integrity") and _channel_pin(previous) == _channel_pin(metadata)):
            raise AlreadySelected(f"{component} {offered} is already selected. Nothing to preview. Current selection unchanged.")
        candidate["components"][component] = deepcopy(dict(metadata))
    return candidate, f"{existing} -> {offered}" if existing != offered else f"{existing} (pin changed)"


def software_changes(previous: Mapping[str, Any], current: Mapping[str, Any]) -> tuple[str, ...]:
    """Describe effective changes since the last successful launch, including rebuilt pins."""
    lines = []
    before, after = table(previous, "base"), table(current, "base")
    if before.get("reference") != after.get("reference"):
        lines.append(f"base {before.get('reference')} -> {after.get('reference')}")
    elif before.get("image-id") != after.get("image-id"):
        lines.append(f"base {after.get('reference')} (local image changed)")
    old, new = table(previous, "components"), table(current, "components")
    for name in sorted(set(old) | set(new)):
        if name == "interactive-surface" or old.get(name) == new.get(name):
            continue
        left = table(old, name).get("version", "base supplied") if name in old else "absent"
        right = table(new, name).get("version", "base supplied") if name in new else "absent"
        lines.append(f"{name} {left} -> {right}" if left != right else f"{name} {right} (pin changed)")
    return tuple(lines)
