"""Unit tests of ``devcapsule/materialization.py``: artifact acquisition, lock parsing, formation descriptors, and image materialization."""

from __future__ import annotations

from email.message import Message
import hashlib
import http.server
import io
import json
from pathlib import Path
import re
import tarfile
import threading
from urllib.error import HTTPError, URLError
from zipfile import ZipFile

import pytest

from devcapsule.compat import CliError
from devcapsule.components import LockedArtifactDeclaration
from devcapsule.components.gcloud import GcloudComponent
from devcapsule.components.gh import GhComponent
from devcapsule.components.graphviz import GraphvizComponent
from devcapsule.components.grok_build_pin import GROK_BUILD_AUTHORIZATION, GROK_BUILD_TERMS_URL
from devcapsule.components.grok_pin import GROK_AUTHORIZATION, GROK_TERMS_URL
from devcapsule.images.build import ExecStep, ImageBuildSpec
from devcapsule.materialization import (
    ENTRYPOINT_CONTRACT,
    RUNTIME_PLAN_PATH,
    UNPACKED_DIRECTORY,
    UNPACKED_MARKER,
    ArtifactSpec,
    ArtifactUnavailable,
    ImageDetails,
    acquire_artifact,
    canonical_image_name,
    canonical_json,
    component_runtime_template,
    descriptor_differences,
    NotOnThisMachine,
    ensure_materialized_surface,
    formation_descriptor,
    formation_identity,
    npm_install_step,
    open_artifact,
    parse_locked_environment,
    sha256_file,
    surface_materialization_spec,
    surface_profile,
    unpack_surface_archive,
    unpacked_tree,
    validate_base_image,
    verify_materialized_image,
)
from tests.deb_fixture import regular, write_deb
from devcapsule.webconsole_bundle import BUNDLE_RESOURCE_NAME, LAUNCHER_WEBCONSOLE_PATH, build_webconsole_bundle


def fixture_archive(path: Path) -> bytes:
    content = b"#!/bin/sh\n"
    with tarfile.open(path, "w:gz") as archive:
        info = tarfile.TarInfo("pycharm-test/bin/pycharm.sh")
        info.mode = 0o755
        info.size = len(content)
        archive.addfile(info, io.BytesIO(content))
    return path.read_bytes()


def member_archive(path: Path, member: str) -> bytes:
    content = b"tool-binary-fixture"
    with tarfile.open(path, "w:gz") as archive:
        info = tarfile.TarInfo(member)
        info.mode = 0o755
        info.size = len(content)
        archive.addfile(info, io.BytesIO(content))
    return path.read_bytes()


def codium_fixture_archive(path: Path) -> bytes:
    with tarfile.open(path, "w:gz") as archive:
        for member, content in (
            ("./codium", b"electron-binary-fixture"),
            ("./bin/codium", b"#!/bin/sh\n"),
            ("./chrome-sandbox", b"sandbox-helper-fixture"),
            ("./product.json", b"{}\n"),
        ):
            info = tarfile.TarInfo(member)
            info.mode = 0o755
            info.size = len(content)
            archive.addfile(info, io.BytesIO(content))
    return path.read_bytes()


def vscode_fixture_archive(path: Path) -> bytes:
    """A VS Code archive: one wrapping directory, and the sandbox helper setuid as the vendor ships it."""
    with tarfile.open(path, "w:gz") as archive:
        for member, mode, content in (
            ("VSCode-linux-x64/code", 0o755, b"electron-binary-fixture"),
            ("VSCode-linux-x64/bin/code", 0o755, b"#!/bin/sh\n"),
            ("VSCode-linux-x64/chrome-sandbox", 0o4755, b"sandbox-helper-fixture"),
        ):
            info = tarfile.TarInfo(member)
            info.mode = mode
            info.size = len(content)
            archive.addfile(info, io.BytesIO(content))
    return path.read_bytes()


def grok_build_fixture_package(path: Path, *, omit: str | None = None) -> bytes:
    """A Grok Build package: the installation under ``usr/share/cursor`` and a desktop entry beside it."""
    entries = [
        ("cursor", regular("./usr/share/cursor/cursor", b"electron-binary-fixture", 0o755)),
        ("bin/grok-build", regular("./usr/share/cursor/bin/grok-build", b"#!/bin/sh\n", 0o755)),
        ("chrome-sandbox", regular("./usr/share/cursor/chrome-sandbox", b"sandbox-helper-fixture", 0o4755)),
    ]
    write_deb(path, [
        *(entry for probe, entry in entries if probe != omit),
        regular("./usr/share/applications/cursor.desktop", b"[Desktop Entry]\n"),
    ])
    return path.read_bytes()


def grok_build_lock(
    *, recipe: str = "grok-build-local-materialization", **changed: object,
) -> dict[str, object]:
    """A platform lock whose surface is ``grok-build`` and ancillary agent is ``grok``."""
    return {
        "platform": "linux-amd64",
        "base": {"reference": "docker.io/example/base@sha256:abc"},
        "components": {
            "interactive-surface": "grok-build",
            "grok-build": {
                "version": "9.8.7",
                "delivery-policy": "local-materialization",
                "acquisition-authorization": GROK_BUILD_AUTHORIZATION,
                "terms-url": GROK_BUILD_TERMS_URL,
                "url": "https://downloads.example.test/cursor_9.8.7_amd64.deb",
                "sha256": "c" * 64,
                **changed,
            },
            "grok": {
                "version": "9.8.7",
                "delivery-policy": "local-materialization",
                "acquisition-authorization": GROK_AUTHORIZATION,
                "terms-url": GROK_TERMS_URL,
                "artifacts": {
                    "linux-amd64": {
                        "url": "https://downloads.example.test/agent-host-linux-x86_64",
                        "sha256": "d" * 64,
                    },
                },
            },
        },
        "materialization": {"recipe": recipe, "recipe-version": "1"},
    }


def vscode_lock(**changed: object) -> dict[str, object]:
    """A platform lock whose surface is ``vscode``, with fields of its table replaced."""
    return {
        "platform": "linux-amd64",
        "base": {"reference": "docker.io/example/base@sha256:abc"},
        "components": {
            "interactive-surface": "vscode",
            "vscode": {
                "version": "9.8.7",
                "delivery-policy": "local-materialization",
                "acquisition-authorization": "vscode-download",
                "terms-url": "https://code.visualstudio.com/license",
                "url": "https://downloads.example.test/code-stable-x64.tar.gz",
                "sha256": "c" * 64,
                **changed,
            },
        },
        "materialization": {"recipe": "vscode-local-materialization", "recipe-version": "2"},
    }


def artifact(path: Path, digest: str = "a" * 64) -> ArtifactSpec:
    return ArtifactSpec("2099.1.0", path.as_uri(), digest, "professional")


def codium_artifact(path: Path, digest: str = "b" * 64) -> ArtifactSpec:
    return ArtifactSpec("1.99.0", path.as_uri(), digest, None)


def image_details(reference: str, labels: dict[str, str], identity: str = "sha256:image") -> ImageDetails:
    return ImageDetails(reference, identity, labels, "linux", "amd64")


def expected_labels(base_identity: str, spec: ArtifactSpec) -> tuple[str, dict[str, str]]:
    descriptor = formation_descriptor(platform="linux-amd64", base_identity=base_identity, artifact=spec)
    canonical = canonical_image_name(descriptor)
    labels = {
        "devcapsule.image.managed": "true",
        "devcapsule.metadata.version": "1",
        "devcapsule.image.kind": "materialized",
        "devcapsule.image.canonical-name": canonical,
        "devcapsule.materialization.descriptor": canonical_json(descriptor),
        "devcapsule.materialization.identity": formation_identity(descriptor),
        "devcapsule.materialization.recipe-version": "1",
        "devcapsule.materialization.base-identity": base_identity,
        "devcapsule.component.id": "pycharm",
        "devcapsule.component.version": spec.version,
        "devcapsule.component.sha256": spec.sha256,
    }
    return canonical, labels


def codex_npm_declarations(tmp_path: Path) -> tuple[LockedArtifactDeclaration, LockedArtifactDeclaration]:
    meta_source = tmp_path / "codex-1.0.0.tgz"
    meta_source.write_bytes(b"meta-package-tarball")
    platform_source = tmp_path / "codex-1.0.0-linux-x64.tgz"
    platform_source.write_bytes(b"platform-package-tarball")
    return (
        LockedArtifactDeclaration(
            component_id="codex",
            version="1.0.0",
            url=meta_source.as_uri(),
            sha256=hashlib.sha256(meta_source.read_bytes()).hexdigest(),
            destination="/opt/codex/1.0.0",
            artifact_format="npm-package",
            npm_package="@openai/codex",
            permissions=0o644,
            environment=(("PATH", "/opt/codex/1.0.0/node_modules/.bin:${PATH}"),),
        ),
        LockedArtifactDeclaration(
            component_id="codex",
            version="1.0.0",
            url=platform_source.as_uri(),
            sha256=hashlib.sha256(platform_source.read_bytes()).hexdigest(),
            destination="/opt/codex/1.0.0",
            artifact_format="npm-package",
            npm_package="@openai/codex-linux-x64",
            permissions=0o644,
        ),
    )


def test_acquire_artifact_verifies_digest_and_reuses_cached_copy(tmp_path: Path) -> None:
    """``acquire_artifact`` downloads on cache miss, verifies SHA-256, and reuses the cached file on repeat calls."""
    source = tmp_path / "source.tar.gz"
    payload = fixture_archive(source)
    spec = artifact(source, hashlib.sha256(payload).hexdigest())

    first = acquire_artifact(spec, tmp_path / "cache")
    second = acquire_artifact(spec, tmp_path / "cache")

    assert first.downloaded is True
    assert second.downloaded is False
    assert second.path == first.path
    assert (tmp_path / "cache" / "locks" / "artifacts" / f"{spec.sha256}.lock").is_file()


def test_acquire_artifact_rejects_digest_mismatch(tmp_path: Path) -> None:
    """``acquire_artifact`` raises ``CliError`` when the downloaded payload's SHA-256 differs from ``spec.sha256``."""
    source = tmp_path / "source.tar.gz"
    fixture_archive(source)
    spec = artifact(source, "0" * 64)

    with pytest.raises(CliError, match="digest mismatch"):
        acquire_artifact(spec, tmp_path / "cache")


def test_acquire_artifact_sends_explicit_user_agent_over_http(tmp_path: Path) -> None:
    """``acquire_artifact`` sends a non-default DevCapsule User-Agent so archives rejecting Python-urllib/ answer 200 instead of 403."""
    payload = b"debian-binary-fixture"
    digest = hashlib.sha256(payload).hexdigest()
    seen_agents: list[str] = []

    class StrictArchiveHandler(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            agent = self.headers.get("User-Agent", "")
            seen_agents.append(agent)
            if not agent or agent.startswith("Python-urllib"):
                self.send_error(403, "Forbidden")
                return
            self.send_response(200)
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, format: str, *args: object) -> None:
            return

    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), StrictArchiveHandler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            url = f"http://127.0.0.1:{server.server_address[1]}/pool/xfce4-terminal_1.1.3_amd64.deb"
            result = acquire_artifact(ArtifactSpec("1.1.3", url, digest, None), tmp_path / "cache")
        finally:
            server.shutdown()

    assert result.downloaded is True
    assert result.path.read_bytes() == payload
    assert len(seen_agents) == 1
    assert "DevCapsule" in seen_agents[0]


_ARCHIVE = "https://archive.ubuntu.com/ubuntu/"
_PORTS = "https://ports.ubuntu.com/ubuntu-ports/"
_POOL = "pool/main/g/gst-plugins-base1.0/example_1%2bubuntu_amd64.deb"


def _http_error(url: str, code: int) -> HTTPError:
    return HTTPError(url, code, "test response", Message(), io.BytesIO())


@pytest.mark.parametrize(("archive", "path"), [
    (_ARCHIVE, _POOL),
    (_PORTS, "pool/universe/liba/libaudio/libaudio_1.2~test+1_arm64.deb"),
])
def test_open_artifact_recovers_the_exact_pool_path_after_a_missing_build(archive: str, path: str) -> None:
    """The live URL comes first, then dated Ubuntu snapshots until one has the identical pool path."""
    spec = ArtifactSpec("test", archive + path, hashlib.sha256(b"package").hexdigest())
    requests: list[str] = []

    def store(url: str) -> io.BytesIO:
        requests.append(url)
        if len(requests) <= 2:
            raise _http_error(url, 404)
        return io.BytesIO(b"package")

    reports: list[str] = []
    with open_artifact(spec, store, report=reports.append) as response:
        assert response.read() == b"package"
    assert requests[0] == spec.url and len(set(requests)) == len(requests) == 3
    assert len(reports) == 2
    for url, message in zip(requests[1:], reports, strict=True):
        assert "404" in message and url.split("/")[4] in message
        assert re.fullmatch(r"https://snapshot\.ubuntu\.com/ubuntu/\d{8}T\d{6}Z/" + re.escape(path), url)


@pytest.mark.parametrize("url", [
    "https://example.test/ubuntu/" + _POOL,
    "https://archive.ubuntu.com.example.test/ubuntu/" + _POOL,
    "https://user@archive.ubuntu.com/ubuntu/" + _POOL,
    "https://ports.ubuntu.com/ubuntu/" + _POOL,
    "http://archive.ubuntu.com/ubuntu/" + _POOL,
    _ARCHIVE + _POOL + "?token=private",
    _ARCHIVE + _POOL + "#fragment",
    _ARCHIVE + _POOL + ".tar.gz",
    _ARCHIVE + "pool/main/g/../file.deb",
    _ARCHIVE + "pool/main/g/test/a%2fb.deb",
])
def test_open_artifact_does_not_forward_unrelated_or_private_urls(url: str) -> None:
    """A missing file outside the supported Ubuntu package URLs only contacts the locked location."""
    spec = ArtifactSpec("test", url, hashlib.sha256(b"package").hexdigest())
    requests: list[str] = []

    def missing(location: str) -> io.BytesIO:
        requests.append(location)
        raise _http_error(location, 404)

    with pytest.raises(HTTPError) as failure:
        open_artifact(spec, missing)
    assert failure.value.code == 404 and requests == [url]


@pytest.mark.parametrize("code", [403, 429, 500])
def test_open_artifact_does_not_retry_other_http_errors(code: int) -> None:
    """Refusals, throttling and server errors on the original URL do not select a mirror."""
    spec = ArtifactSpec("test", _ARCHIVE + _POOL, hashlib.sha256(b"package").hexdigest())
    requests: list[str] = []

    def refuse(url: str) -> io.BytesIO:
        requests.append(url)
        raise _http_error(url, code)

    with pytest.raises(HTTPError) as failure:
        open_artifact(spec, refuse)
    assert failure.value.code == code and requests == [spec.url]


def test_open_artifact_stops_on_a_transport_failure() -> None:
    """An unreachable archive gives no evidence that the file has been removed."""
    spec = ArtifactSpec("test", _ARCHIVE + _POOL, hashlib.sha256(b"package").hexdigest())

    def offline(url: str) -> io.BytesIO:
        assert url == spec.url
        raise URLError("offline")

    with pytest.raises(URLError, match="offline"):
        open_artifact(spec, offline)


def test_open_artifact_requires_an_ubuntu_sha256_pin_for_snapshot_lookup() -> None:
    """Other integrity schemes never enable Ubuntu snapshot lookup."""
    spec = ArtifactSpec("test", _ARCHIVE + _POOL, "", integrity="sha512-" + "A" * 86 + "==")

    def missing(url: str) -> io.BytesIO:
        assert url == spec.url
        raise _http_error(url, 404)

    with pytest.raises(HTTPError):
        open_artifact(spec, missing)


@pytest.mark.parametrize("code", [404, 503])
def test_snapshot_failure_reports_every_attempt_and_retains_the_original_identity(code: int) -> None:
    """All misses exhaust the dated views. A different failure stops immediately. The lock URL identifies the component."""
    spec = ArtifactSpec("test", _ARCHIVE + _POOL, hashlib.sha256(b"package").hexdigest())
    requests: list[str] = []

    def unavailable(url: str) -> io.BytesIO:
        requests.append(url)
        raise _http_error(url, 404 if url == spec.url else code)

    with pytest.raises(ArtifactUnavailable) as failure:
        open_artifact(spec, unavailable)
    assert failure.value.url == spec.url
    if code == 404:
        assert len(requests) > 2
    else:
        assert len(requests) == 2
    assert len(set(requests)) == len(requests)
    assert all(url in str(failure.value) for url in requests)
    assert f"HTTP Error {code}" in str(failure.value)


def test_formation_descriptor_is_canonical_and_excludes_checkout_data(tmp_path: Path) -> None:
    """``formation_descriptor`` serializes deterministically and excludes checkout paths, home paths, and UIDs."""
    spec = artifact(tmp_path / "unused.tar.gz")

    descriptor = formation_descriptor(platform="linux-amd64", base_identity="sha256:base", artifact=spec)

    assert descriptor["schema"] == {"name": "devcapsule-formation", "version": 1}
    assert descriptor["base"] == {"identity": "sha256:base"}
    assert descriptor["components"][0]["artifact"]["sha256"] == "a" * 64
    encoded = canonical_json(descriptor)
    assert json.loads(encoded) == descriptor
    assert "/workspace" not in encoded
    assert "/home/devcapsule" not in encoded
    assert "uid" not in encoded
    assert len(formation_identity(descriptor)) == 64


def test_component_runtime_template_declares_persistence_slots() -> None:
    """``component_runtime_template`` places durable ``config``, cache ``system``, and home-overlay ``cache`` under ``persistence``."""
    template = component_runtime_template()
    persistence = template["component"]["persistence"]
    slots = {slot["name"]: slot for slot in persistence["state_slots"]}

    assert persistence["home"] == "required"
    assert persistence["xdg"] == "home-relative"
    assert "state_slots" not in template
    assert slots["config"]["kind"] == "durable"
    assert slots["system"]["kind"] == "cache"
    assert slots["cache"]["home_overlay"] is True


def test_codium_formation_descriptor_omits_variant_and_names_vscode_recipe(tmp_path: Path) -> None:
    """For ``codium``, ``formation_descriptor`` omits ``variant`` and records ``vscode-local-materialization`` at ``/opt/codium``."""
    descriptor = formation_descriptor(
        platform="linux-amd64",
        base_identity="sha256:base",
        artifact=codium_artifact(tmp_path / "unused.tar.gz"),
        recipe_id="vscode-local-materialization",
        component_id="codium",
    )

    assert descriptor["components"][0]["id"] == "codium"
    assert "variant" not in descriptor["components"][0]
    assert descriptor["recipe"]["id"] == "vscode-local-materialization"
    assert descriptor["recipe"]["parameters"] == {"installation-path": "/opt/codium"}


def test_codium_materialization_builds_image_without_setuid_sandbox(tmp_path: Path) -> None:
    """Recipe-2 ``codium`` materialization copies ``/opt/codium`` without ``chmod 4755`` and stamps ``codium`` labels."""
    source = tmp_path / "codium.tar.gz"
    payload = codium_fixture_archive(source)
    spec = codium_artifact(source, hashlib.sha256(payload).hexdigest())
    built: dict[str, ImageDetails] = {}

    def build(build_spec: ImageBuildSpec) -> None:
        plan = build_spec.build_plan()
        assert any(copy.destination == "/opt/codium" for stage in plan.stages for copy in stage.plan.directories)
        assert not any("chmod" in step.args and "4755" in step.args for step in plan.exec_steps)
        labels = dict(plan.labels)
        assert labels["devcapsule.component.id"] == "codium"
        assert labels["devcapsule.component.vscode.version"] == "1.99.0"
        assert labels["devcapsule.materialization.recipe-version"] == "2"
        assert "devcapsule.component.variant" not in labels
        built[plan.image] = image_details(plan.image, labels)

    image, created = ensure_materialized_surface(
        base_reference="base:debug",
        base_identity="sha256:base",
        platform="linux-amd64",
        artifact=spec,
        cache_root=tmp_path / "cache",
        inspect_image=built.get,
        build=build,
        recipe_id="vscode-local-materialization",
        recipe_version="2",
        component_id="codium",
    )

    assert created is True
    assert image.startswith("devcapsule-local-codium:")


def test_codium_materialization_rejects_archive_missing_codium_layout(tmp_path: Path) -> None:
    """``ensure_materialized_surface`` refuses a ``codium`` archive that lacks the expected VSCodium layout."""
    source = tmp_path / "codium.tar.gz"
    payload = fixture_archive(source)
    spec = codium_artifact(source, hashlib.sha256(payload).hexdigest())

    with pytest.raises(CliError, match="does not contain codium"):
        ensure_materialized_surface(
            base_reference="base:debug",
            base_identity="sha256:base",
            platform="linux-amd64",
            artifact=spec,
            cache_root=tmp_path / "cache",
            inspect_image=lambda _reference: None,
            build=lambda _spec: None,
            recipe_id="vscode-local-materialization",
            component_id="codium",
        )


def test_vscode_materialization_installs_the_wrapped_archive_without_a_setuid_sandbox(tmp_path: Path) -> None:
    """``vscode`` materialization copies the archive's one wrapped directory to ``/opt/vscode`` with no setuid file and no ``chmod 4755``."""
    source = tmp_path / "code-stable-x64.tar.gz"
    payload = vscode_fixture_archive(source)
    spec = ArtifactSpec("9.8.7", source.as_uri(), hashlib.sha256(payload).hexdigest(), None)
    installed: list[Path] = []
    built: dict[str, ImageDetails] = {}

    def build(build_spec: ImageBuildSpec) -> None:
        plan = build_spec.build_plan()
        built[plan.image] = image_details(plan.image, dict(plan.labels))
        installed.extend(copy.source for stage in plan.stages for copy in stage.plan.directories
                         if copy.destination == "/opt/vscode")
        assert not any("chmod" in step.args and "4755" in step.args for step in plan.exec_steps)
        assert (installed[0] / "chrome-sandbox").stat().st_mode & 0o7777 == 0o755

    image, created = ensure_materialized_surface(
        base_reference="base:debug", base_identity="sha256:base", platform="linux-amd64", artifact=spec,
        cache_root=tmp_path / "cache", inspect_image=built.get, build=build,
        recipe_id="vscode-local-materialization", recipe_version="2", component_id="vscode",
    )

    assert created is True and image.startswith("devcapsule-local-vscode:")
    assert len(installed) == 1 and installed[0].name == "VSCode-linux-x64"


def test_grok_build_materialization_installs_only_the_package_subtree_without_a_setuid_sandbox(tmp_path: Path) -> None:
    """``grok-build`` materialization copies ``usr/share/cursor`` of the package, and nothing else, to ``/opt/grok-build``."""
    source = tmp_path / "cursor_9.8.7_amd64.deb"
    payload = grok_build_fixture_package(source)
    spec = ArtifactSpec("9.8.7", source.as_uri(), hashlib.sha256(payload).hexdigest(), None)
    installed: dict[str, int] = {}
    built: dict[str, ImageDetails] = {}

    def build(build_spec: ImageBuildSpec) -> None:
        plan = build_spec.build_plan()
        built[plan.image] = image_details(plan.image, dict(plan.labels))
        (root,) = (copy.source for stage in plan.stages for copy in stage.plan.directories
                   if copy.destination == "/opt/grok-build")
        installed.update((path.relative_to(root).as_posix(), path.stat().st_mode & 0o7777)
                         for path in root.rglob("*") if path.is_file())
        assert not any("chmod" in step.args and "4755" in step.args for step in plan.exec_steps)

    image, created = ensure_materialized_surface(
        base_reference="base:debug", base_identity="sha256:base", platform="linux-amd64", artifact=spec,
        cache_root=tmp_path / "cache", inspect_image=built.get, build=build,
        recipe_id="grok-build-local-materialization", recipe_version="1", component_id="grok-build",
    )

    assert created is True and image.startswith("devcapsule-local-grok-build:")
    assert installed == {"cursor": 0o755, "bin/grok-build": 0o755, "chrome-sandbox": 0o755}


@pytest.mark.parametrize("missing_probe", ["cursor", "bin/grok-build", "chrome-sandbox"])
def test_grok_build_materialization_rejects_a_package_missing_a_required_file(
    tmp_path: Path, missing_probe: str,
) -> None:
    """``ensure_materialized_surface`` refuses a ``grok-build`` package whose subtree lacks any required probe."""
    source = tmp_path / "cursor_9.8.7_amd64.deb"
    payload = grok_build_fixture_package(source, omit=missing_probe)
    spec = ArtifactSpec("9.8.7", source.as_uri(), hashlib.sha256(payload).hexdigest(), None)

    with pytest.raises(CliError, match=f"does not contain {re.escape(missing_probe)}"):
        ensure_materialized_surface(
            base_reference="base:debug", base_identity="sha256:base", platform="linux-amd64", artifact=spec,
            cache_root=tmp_path / "cache", inspect_image=lambda _reference: None, build=lambda _spec: None,
            recipe_id="grok-build-local-materialization", recipe_version="1", component_id="grok-build",
        )


def test_unpack_surface_archive_returns_a_package_subtree_inside_its_destination(tmp_path: Path) -> None:
    """For a ``.deb`` surface the installation tree is a child of the destination, so the cache marker stays outside it."""
    source = tmp_path / "cursor_9.8.7_amd64.deb"
    grok_build_fixture_package(source)
    destination = tmp_path / "unpacked"

    root = unpack_surface_archive(surface_profile("grok-build"), source, destination)

    assert root.parent == destination and (root / "cursor").is_file()


def test_unpacked_tree_rebuilds_a_cache_entry_whose_marker_placed_root_at_the_entry_itself(tmp_path: Path) -> None:
    """An earlier cache entry recording ``"root": "."`` is discarded and rebuilt into a marker-free child directory."""
    source = tmp_path / "cursor_9.8.7_amd64.deb"
    payload = grok_build_fixture_package(source)
    digest = hashlib.sha256(payload).hexdigest()
    cache = tmp_path / "cache"
    legacy_entry = cache / UNPACKED_DIRECTORY / digest
    legacy_entry.mkdir(parents=True)
    (legacy_entry / "stale").write_bytes(b"old")
    (legacy_entry / UNPACKED_MARKER).write_text(
        json.dumps({"schema_version": 1, "sha256": digest, "root": "."}) + "\n",
        encoding="utf-8",
    )

    root = unpacked_tree(
        cache,
        digest,
        lambda destination: unpack_surface_archive(surface_profile("grok-build"), source, destination),
    )

    assert root.parent == legacy_entry
    assert (root / "cursor").is_file()
    assert not (root / "stale").exists()
    assert not (root / UNPACKED_MARKER).exists()


def test_tar_gz_directory_ancillary_installs_without_an_unpacked_cache_marker(tmp_path: Path) -> None:
    """A ``tar-gz-directory`` ancillary artifact unpacks into a child directory so no cache marker enters the image."""
    pycharm_source = tmp_path / "pycharm.tar.gz"
    pycharm_spec = artifact(pycharm_source, hashlib.sha256(fixture_archive(pycharm_source)).hexdigest())
    sdk_source = tmp_path / "sdk.tar.gz"
    sdk_payload = member_archive(sdk_source, "sdk/dotnet")
    sdk = LockedArtifactDeclaration(
        component_id="dotnet-sdk",
        version="9.8.7",
        url=sdk_source.as_uri(),
        sha256=hashlib.sha256(sdk_payload).hexdigest(),
        destination="/opt/dotnet",
        artifact_format="tar-gz-directory",
    )
    copied_files: list[str] = []
    built: dict[str, ImageDetails] = {}

    def build(build_spec: ImageBuildSpec) -> None:
        plan = build_spec.build_plan()
        built[plan.image] = image_details(plan.image, dict(plan.labels))
        (sdk_root,) = (
            copy.source for stage in plan.stages for copy in stage.plan.directories if copy.destination == "/opt/dotnet"
        )
        copied_files.extend(
            sorted(path.relative_to(sdk_root).as_posix() for path in sdk_root.rglob("*") if path.is_file())
        )

    image, created = ensure_materialized_surface(
        base_reference="base:debug",
        base_identity="sha256:base",
        platform="linux-amd64",
        artifact=pycharm_spec,
        ancillary_artifacts=(sdk,),
        cache_root=tmp_path / "cache",
        inspect_image=built.get,
        build=build,
    )

    assert created is True and image in built
    assert copied_files == ["sdk/dotnet"]


def test_parse_locked_environment_reads_a_grok_build_and_grok_lock() -> None:
    """``parse_locked_environment`` reads the ``grok-build`` surface, its recipe and the ``grok`` ancillary binary."""
    locked = parse_locked_environment(grok_build_lock())

    assert (locked.component_id, locked.recipe_id, locked.recipe_version) == (
        "grok-build", "grok-build-local-materialization", "1",
    )
    assert (locked.artifact.url, locked.artifact.sha256) == (
        "https://downloads.example.test/cursor_9.8.7_amd64.deb", "c" * 64,
    )
    assert len(locked.ancillary_artifacts) == 1
    assert locked.ancillary_artifacts[0].destination == "/opt/grok/bin/grok"


@pytest.mark.parametrize(("recipe", "field", "value"), [
    ("grok-build-local-materialization", "delivery-policy", "base-image"),
    ("grok-build-local-materialization", "acquisition-authorization", "other-download"),
    ("grok-build-local-materialization", "terms-url", "https://example.invalid/terms"),
    ("grok-build-local-materialization", "version", ""),
    ("grok-build-local-materialization", "url", "http://downloads.example.test/cursor_9.8.7_amd64.deb"),
    ("grok-build-local-materialization", "sha256", "z" * 64),
    ("vscode-local-materialization", "version", "9.8.7"),
])
def test_parse_locked_environment_rejects_a_grok_build_lock_with_a_changed_field(
    recipe: str, field: str, value: str,
) -> None:
    """A ``grok-build`` lock with a changed acquisition field or wrong materialization recipe raises ``CliError``."""
    with pytest.raises(CliError):
        parse_locked_environment(grok_build_lock(recipe=recipe, **{field: value}))


def test_parse_locked_environment_reads_a_vscode_lock() -> None:
    """``parse_locked_environment`` reads the surface, its artifact pin and the reviewed recipe from a ``vscode`` lock."""
    locked = parse_locked_environment(vscode_lock())

    assert (locked.component_id, locked.recipe_id, locked.recipe_version) == ("vscode", "vscode-local-materialization", "2")
    assert (locked.artifact.url, locked.artifact.sha256) == (
        "https://downloads.example.test/code-stable-x64.tar.gz", "c" * 64)


@pytest.mark.parametrize(("field", "value"), [
    ("delivery-policy", "base-image"),
    ("acquisition-authorization", "other-download"),
    ("terms-url", "https://example.invalid/terms"),
    ("version", ""),
    ("url", ""),
    ("sha256", ""),
])
def test_parse_locked_environment_rejects_a_vscode_lock_with_a_changed_acquisition_field(field: str, value: str) -> None:
    """A ``vscode`` lock whose delivery, consent, terms, version, URL or digest was changed raises ``CliError``."""
    with pytest.raises(CliError):
        parse_locked_environment(vscode_lock(**{field: value}))


def test_parse_locked_environment_reads_codium_lock_without_variant() -> None:
    """``parse_locked_environment`` accepts a recipe-2 ``codium`` lock with no ``variant``."""
    locked = parse_locked_environment(
        {
            "platform": "linux-amd64",
            "base": {"reference": "docker.io/example/base@sha256:abc"},
            "components": {
                "interactive-surface": "codium",
                "codium": {
                    "version": "1.99.0",
                    "delivery-policy": "local-materialization",
                    "url": "https://example.invalid/codium.tar.gz",
                    "sha256": "b" * 64,
                },
            },
            "materialization": {
                "recipe": "vscode-local-materialization",
                "recipe-version": "2",
            },
        }
    )

    assert locked.component_id == "codium"
    assert locked.artifact.variant is None
    assert locked.recipe_id == "vscode-local-materialization"


def test_parse_locked_environment_rejects_jetbrains_recipe_for_codium() -> None:
    """``parse_locked_environment`` refuses a ``codium`` lock paired with ``jetbrains-local-materialization``."""
    with pytest.raises(CliError, match="vscode-local-materialization"):
        parse_locked_environment(
            {
                "platform": "linux-amd64",
                "base": {"reference": "docker.io/example/base@sha256:abc"},
                "components": {
                    "interactive-surface": "codium",
                    "codium": {
                        "version": "1.99.0",
                        "delivery-policy": "local-materialization",
                        "url": "https://example.invalid/codium.tar.gz",
                        "sha256": "b" * 64,
                    },
                },
                "materialization": {
                    "recipe": "jetbrains-local-materialization",
                    "recipe-version": "1",
                },
            }
        )


def test_parse_locked_environment_rejects_obsolete_codium_recipe_version() -> None:
    """``parse_locked_environment`` refuses a recipe-1 ``codium`` lock and names ``'vscode-local-materialization'@2``."""
    with pytest.raises(CliError, match="'vscode-local-materialization'@2"):
        parse_locked_environment(
            {
                "platform": "linux-amd64",
                "base": {"reference": "docker.io/example/base@sha256:abc"},
                "components": {
                    "interactive-surface": "codium",
                    "codium": {
                        "version": "1.99.0",
                        "delivery-policy": "local-materialization",
                        "url": "https://example.invalid/codium.tar.gz",
                        "sha256": "b" * 64,
                    },
                },
                "materialization": {
                    "recipe": "vscode-local-materialization",
                    "recipe-version": "1",
                },
            }
        )


def test_materialization_reuses_verified_canonical_image_without_rebuilding(tmp_path: Path) -> None:
    """When the canonical image already carries matching formation labels, ``ensure_materialized_surface`` reuses it."""
    spec = artifact(tmp_path / "missing.tar.gz")
    canonical, labels = expected_labels("sha256:base", spec)
    builds: list[object] = []

    image, created = ensure_materialized_surface(
        base_reference="base:debug",
        base_identity="sha256:base",
        platform="linux-amd64",
        artifact=spec,
        cache_root=tmp_path / "cache",
        inspect_image=lambda reference: image_details(reference, labels) if reference == canonical else None,
        build=builds.append,
    )

    assert image == canonical
    assert created is False
    assert builds == []


def test_materialization_rejects_canonical_tag_with_conflicting_labels(tmp_path: Path) -> None:
    """``ensure_materialized_surface`` raises ``CliError`` when an existing canonical image has mismatched metadata."""
    spec = artifact(tmp_path / "missing.tar.gz")
    canonical, labels = expected_labels("sha256:base", spec)
    labels["devcapsule.component.sha256"] = "b" * 64

    with pytest.raises(CliError, match="conflicting or malformed metadata"):
        ensure_materialized_surface(
            base_reference="base:debug",
            base_identity="sha256:base",
            platform="linux-amd64",
            artifact=spec,
            cache_root=tmp_path / "cache",
            inspect_image=lambda reference: image_details(reference, labels) if reference == canonical else None,
            build=lambda _spec: None,
        )


def test_materialization_builds_from_verified_archive_and_rechecks_built_image(tmp_path: Path) -> None:
    """On cache miss, ``ensure_materialized_surface`` unpacks the verified archive, builds the image, and verifies labels."""
    source = tmp_path / "pycharm.tar.gz"
    payload = fixture_archive(source)
    spec = artifact(source, hashlib.sha256(payload).hexdigest())
    built: dict[str, ImageDetails] = {}

    def build(build_spec: ImageBuildSpec) -> None:
        plan = build_spec.build_plan()
        built[plan.image] = image_details(plan.image, dict(plan.labels))
        assert plan.base_image == "base:debug"
        assert any(copy.destination == "/opt/jetbrains/pycharm" for stage in plan.stages for copy in stage.plan.directories)
        assert any(copy.destination == "/etc/devcapsule/component-runtime-template.json" for copy in plan.files)
        assert not any(copy.destination == "/etc/devcapsule/runtime-plan.json" for copy in plan.files)

    image, created = ensure_materialized_surface(
        base_reference="base:debug",
        base_identity="sha256:base",
        platform="linux-amd64",
        artifact=spec,
        cache_root=tmp_path / "cache",
        inspect_image=built.get,
        build=build,
    )

    assert created is True
    assert image in built
    assert (tmp_path / "cache" / "locks" / "materializations").is_dir()


def test_materialization_extracts_locked_tar_gz_member(tmp_path: Path) -> None:
    """A ``tar-gz-member`` ancillary artifact is extracted on the host and copied executable into its stage."""
    pycharm_source = tmp_path / "pycharm.tar.gz"
    pycharm_spec = artifact(pycharm_source, hashlib.sha256(fixture_archive(pycharm_source)).hexdigest())
    member = "antigravity"
    tool_source = tmp_path / "antigravity.tar.gz"
    tool_payload = member_archive(tool_source, member)
    tool = LockedArtifactDeclaration(
        component_id="antigravity-cli",
        version="1.0.0",
        url=tool_source.as_uri(),
        sha256=hashlib.sha256(tool_payload).hexdigest(),
        archive_member=member,
        destination="/opt/antigravity-cli/bin/antigravity",
    )
    built: dict[str, ImageDetails] = {}

    def build(build_spec: ImageBuildSpec) -> None:
        plan = build_spec.build_plan()
        copied = next(
            copy for stage in plan.stages for copy in stage.plan.files
            if copy.destination == "/opt/antigravity-cli/bin/antigravity"
        )
        assert copied.source.read_bytes() == b"tool-binary-fixture"
        assert copied.permissions == 0o755
        assert not any("tar" in step.args for step in plan.exec_steps)
        built[plan.image] = image_details(plan.image, dict(plan.labels))

    image, created = ensure_materialized_surface(
        base_reference="base:debug",
        base_identity="sha256:base",
        platform="linux-amd64",
        artifact=pycharm_spec,
        ancillary_artifacts=(tool,),
        cache_root=tmp_path / "cache",
        inspect_image=built.get,
        build=build,
    )

    assert created is True
    descriptor = json.loads(built[image].labels["devcapsule.materialization.descriptor"])
    assert descriptor["components"][1]["id"] == "antigravity-cli"
    assert descriptor["components"][1]["artifact"]["sha256"] == tool.sha256
    assert descriptor["components"][1]["installation"] == {
        "archive-member": member,
        "destination": "/opt/antigravity-cli/bin/antigravity",
        "format": "tar-gz-member",
    }


def test_materialization_installs_npm_packages_offline_with_generated_manifest(tmp_path: Path) -> None:
    """``npm-package`` artifacts copy tarballs plus ``package.json`` and run one offline ``npm install`` step."""
    pycharm_source = tmp_path / "pycharm.tar.gz"
    pycharm_spec = artifact(pycharm_source, hashlib.sha256(fixture_archive(pycharm_source)).hexdigest())
    meta, platform = codex_npm_declarations(tmp_path)
    built: dict[str, ImageDetails] = {}

    def build(build_spec: ImageBuildSpec) -> None:
        plan = build_spec.build_plan()
        copies = {copy.destination: copy for stage in plan.stages for copy in stage.plan.files}
        assert copies["/opt/codex/1.0.0/codex-1.0.0.tgz"].source.read_bytes() == b"meta-package-tarball"
        assert copies["/opt/codex/1.0.0/codex-1.0.0-linux-x64.tgz"].source.read_bytes() == b"platform-package-tarball"
        assert copies["/opt/codex/1.0.0/codex-1.0.0.tgz"].permissions == 0o644
        manifest = json.loads(copies["/opt/codex/1.0.0/package.json"].source.read_text())
        assert manifest == {
            "name": "devcapsule-codex",
            "version": "0.0.0",
            "private": True,
            "dependencies": {
                "@openai/codex": "file:./codex-1.0.0.tgz",
                "@openai/codex-linux-x64": "file:./codex-1.0.0-linux-x64.tgz",
            },
        }
        assert next(stage.plan for stage in plan.stages if stage.name == "codex").exec_steps == (
            ExecStep(npm_install_step("/opt/codex/1.0.0")),
        )
        assert npm_install_step("/opt/codex/1.0.0") == (
            "sh",
            "-c",
            "npm_config_cache=/tmp/devcapsule-npm-cache npm --prefix '/opt/codex/1.0.0' "
            "install --offline --ignore-scripts --no-audit --no-fund --no-update-notifier "
            "--loglevel=error --logs-max=0 && rm -rf /tmp/devcapsule-npm-cache",
        )
        assert ("PATH", "/opt/codex/1.0.0/node_modules/.bin:${PATH}") in plan.env
        built[plan.image] = image_details(plan.image, dict(plan.labels))

    image, created = ensure_materialized_surface(
        base_reference="base:debug",
        base_identity="sha256:base",
        platform="linux-amd64",
        artifact=pycharm_spec,
        ancillary_artifacts=(meta, platform),
        cache_root=tmp_path / "cache",
        inspect_image=built.get,
        build=build,
    )

    assert created is True
    descriptor = json.loads(built[image].labels["devcapsule.materialization.descriptor"])
    assert [item["id"] for item in descriptor["components"]] == ["pycharm", "codex", "codex"]
    assert descriptor["components"][1]["installation"] == {
        "destination": "/opt/codex/1.0.0",
        "format": "npm-package",
        "npm-package": "@openai/codex",
    }
    assert descriptor["components"][2]["installation"] == {
        "destination": "/opt/codex/1.0.0",
        "format": "npm-package",
        "npm-package": "@openai/codex-linux-x64",
    }


def _lock_with_codex(**codex_overrides: object) -> dict[str, object]:
    return {
        "platform": "linux-amd64",
        "base": {"reference": "base@sha256:manifest"},
        "components": {
            "interactive-surface": "pycharm",
            "pycharm": {
                "version": "2099.1.0",
                "variant": "professional",
                "delivery-policy": "local-materialization",
                "url": "https://example.test/pycharm.tar.gz",
                "sha256": "a" * 64,
            },
            "codex": {
                "version": "1.0.0",
                "delivery-policy": "local-materialization",
                "npm-package": "@openai/codex",
                "url": "https://example.test/codex-1.0.0.tgz",
                "sha256": "b" * 64,
                "artifacts": {
                    "linux-amd64": {
                        "npm-package": "@openai/codex-linux-x64",
                        "url": "https://example.test/codex-1.0.0-linux-x64.tgz",
                        "sha256": "c" * 64,
                    }
                },
                **codex_overrides,
            },
        },
        "materialization": {"recipe": "jetbrains-local-materialization", "recipe-version": "1"},
    }


def test_parse_locked_environment_reads_npm_package_ancillary_artifacts() -> None:
    """``parse_locked_environment`` collects both meta and platform ``npm-package`` declarations for ``codex``."""
    locked = parse_locked_environment(_lock_with_codex())

    assert [item.npm_package for item in locked.ancillary_artifacts] == [
        "@openai/codex",
        "@openai/codex-linux-x64",
    ]


def test_parse_locked_environment_rejects_npm_url_without_tarball_filename() -> None:
    """``parse_locked_environment`` raises ``CliError`` when an ``npm-package`` URL does not end in a tarball name."""
    with pytest.raises(CliError, match="must end in a tarball file name"):
        parse_locked_environment(_lock_with_codex(url="https://example.test/codex/"))


def test_materialization_refuses_npm_directory_shared_by_two_components(tmp_path: Path) -> None:
    """``ensure_materialized_surface`` refuses two different components targeting the same npm prefix directory."""
    pycharm_source = tmp_path / "pycharm.tar.gz"
    pycharm_spec = artifact(pycharm_source, hashlib.sha256(fixture_archive(pycharm_source)).hexdigest())
    meta, platform = codex_npm_declarations(tmp_path)
    other_source = tmp_path / "other-1.tgz"
    other_source.write_bytes(b"other-package-tarball")
    other = LockedArtifactDeclaration(
        component_id="other-agent",
        version="1",
        url=other_source.as_uri(),
        sha256=hashlib.sha256(other_source.read_bytes()).hexdigest(),
        destination="/opt/codex/1.0.0",
        artifact_format="npm-package",
        npm_package="@example/other",
    )

    with pytest.raises(CliError, match="claimed by several components: codex, other-agent"):
        ensure_materialized_surface(
            base_reference="base:debug",
            base_identity="sha256:base",
            platform="linux-amd64",
            artifact=pycharm_spec,
            ancillary_artifacts=(meta, platform, other),
            cache_root=tmp_path / "cache",
            inspect_image=lambda _reference: None,
            build=lambda _spec: None,
        )


def test_materialization_refuses_duplicate_npm_package_in_one_component(tmp_path: Path) -> None:
    """``ensure_materialized_surface`` refuses a component declaring the same ``npm_package`` twice."""
    pycharm_source = tmp_path / "pycharm.tar.gz"
    pycharm_spec = artifact(pycharm_source, hashlib.sha256(fixture_archive(pycharm_source)).hexdigest())
    meta, _platform = codex_npm_declarations(tmp_path)
    dup_source = tmp_path / "codex-again.tgz"
    dup_source.write_bytes(b"duplicate-package-tarball")
    duplicate = LockedArtifactDeclaration(
        component_id="codex",
        version="1.0.0",
        url=dup_source.as_uri(),
        sha256=hashlib.sha256(dup_source.read_bytes()).hexdigest(),
        destination="/opt/codex/1.0.0",
        artifact_format="npm-package",
        npm_package="@openai/codex",
    )

    with pytest.raises(CliError, match="declares npm package '@openai/codex' twice"):
        ensure_materialized_surface(
            base_reference="base:debug",
            base_identity="sha256:base",
            platform="linux-amd64",
            artifact=pycharm_spec,
            ancillary_artifacts=(meta, duplicate),
            cache_root=tmp_path / "cache",
            inspect_image=lambda _reference: None,
            build=lambda _spec: None,
        )


def test_materialization_installs_locked_raw_executable_and_image_environment(tmp_path: Path) -> None:
    """A ``file`` ancillary artifact is copied ``0o755`` to ``destination`` and its environment entries join the image."""
    pycharm_source = tmp_path / "pycharm.tar.gz"
    pycharm_spec = artifact(pycharm_source, hashlib.sha256(fixture_archive(pycharm_source)).hexdigest())
    claude_source = tmp_path / "claude"
    claude_source.write_bytes(b"claude-code-binary-fixture")
    claude = LockedArtifactDeclaration(
        component_id="claude-code",
        version="2.0.0",
        url=claude_source.as_uri(),
        sha256=hashlib.sha256(claude_source.read_bytes()).hexdigest(),
        destination="/opt/claude/bin/claude",
        artifact_format="file",
        environment=(
            ("PATH", "/opt/claude/bin:${PATH}"),
            ("DISABLE_UPDATES", "1"),
        ),
    )
    built: dict[str, ImageDetails] = {}

    def build(build_spec: ImageBuildSpec) -> None:
        plan = build_spec.build_plan()
        copied = next(
            item for stage in plan.stages for item in stage.plan.files if item.destination == "/opt/claude/bin/claude"
        )
        assert copied.source.read_bytes() == b"claude-code-binary-fixture"
        assert copied.permissions == 0o755
        assert ("PATH", "/opt/claude/bin:${PATH}") in plan.env
        assert ("DISABLE_UPDATES", "1") in plan.env
        built[plan.image] = image_details(plan.image, dict(plan.labels))

    image, created = ensure_materialized_surface(
        base_reference="base:debug",
        base_identity="sha256:base",
        platform="linux-amd64",
        artifact=pycharm_spec,
        ancillary_artifacts=(claude,),
        cache_root=tmp_path / "cache",
        inspect_image=built.get,
        build=build,
    )

    assert created is True
    descriptor = json.loads(built[image].labels["devcapsule.materialization.descriptor"])
    assert descriptor["components"][1]["installation"] == {
        "destination": "/opt/claude/bin/claude",
        "format": "file",
    }


def test_materialization_builds_a_recipe_component_in_its_own_stage_and_exports_only_its_installation(
    tmp_path: Path,
) -> None:
    """A component with a build recipe stages its pinned inputs in one copy, runs the recipe after it,
    exports the recipe's paths rather than the staged inputs, and adds its ``PATH`` prefix once beside another component's."""
    pycharm_source = tmp_path / "pycharm.tar.gz"
    pycharm_spec = artifact(pycharm_source, hashlib.sha256(fixture_archive(pycharm_source)).hexdigest())
    inputs = {"source": b"graphviz-source-fixture", "libexample-dev": b"dependency-fixture"}
    artifacts = {}
    for name, content in inputs.items():
        (tmp_path / name).write_bytes(content)
        artifacts[name] = {"url": (tmp_path / name).as_uri(), "sha256": hashlib.sha256(content).hexdigest()}
    graphviz = GraphvizComponent().locked_artifacts({
        "version": "1.2.3", "platform": "linux-amd64", "delivery-policy": "local-materialization",
        "build-recipe": "graphviz-autotools-v1", "artifacts": artifacts,
    }, "linux-amd64")
    recipe = GraphvizComponent().build_recipe("1.2.3", "linux-amd64")
    claude_source = tmp_path / "claude"
    claude_source.write_bytes(b"claude")
    claude = LockedArtifactDeclaration(
        component_id="claude-code", version="1", url=claude_source.as_uri(),
        sha256=hashlib.sha256(claude_source.read_bytes()).hexdigest(),
        destination="/opt/claude/bin/claude", artifact_format="file",
        environment=(("PATH", "/opt/claude/bin:${PATH}"),),
    )
    plans = []
    staged: dict[str, bytes] = {}
    built: dict[str, ImageDetails] = {}

    def build(build_spec: ImageBuildSpec) -> None:
        # The staged inputs live in a work directory that the materializer removes after the build.
        plan = build_spec.build_plan()
        plans.append(plan)
        for stage in plan.stages:
            for group in stage.plan.file_groups:
                staged.update({item.destination: item.source.read_bytes() for item in group})
        built[plan.image] = image_details(plan.image, dict(plan.labels))

    ensure_materialized_surface(
        base_reference="base:debug",
        base_identity="sha256:base",
        platform="linux-amd64",
        artifact=pycharm_spec,
        ancillary_artifacts=(claude, *graphviz),
        cache_root=tmp_path / "cache",
        inspect_image=built.get,
        build=build,
    )

    plan, = plans
    stage, = (item for item in plan.stages if item.name == "graphviz")
    assert len(stage.plan.file_groups) == 1
    assert staged == {
        "/opt/graphviz/.build/source.tar.gz": inputs["source"],
        "/opt/graphviz/.build/libexample-dev.deb": inputs["libexample-dev"],
    }
    assert stage.plan.files == ()
    assert stage.plan.exec_steps == tuple(ExecStep(command) for command in recipe.commands)
    assert stage.exports == recipe.exports == ("/opt/graphviz",)
    assert [value for name, value in plan.env if name == "PATH"][0] == "/opt/claude/bin:/opt/graphviz/bin:${PATH}"


def test_gcloud_contribution_stages_verified_archive_and_exports_only_opt_gcloud(tmp_path: Path) -> None:
    """Google Cloud CLI stages its pinned archive under /opt/gcloud/.build, runs its unpack recipe, and exports only /opt/gcloud."""
    pycharm_source = tmp_path / "pycharm.tar.gz"
    pycharm_spec = artifact(pycharm_source, hashlib.sha256(fixture_archive(pycharm_source)).hexdigest())
    archive_bytes = b"gcloud-archive-fixture"
    archive_path = tmp_path / "google-cloud-cli.tar.gz"
    archive_path.write_bytes(archive_bytes)
    gcloud = GcloudComponent().locked_artifacts(
        {
            "version": "595.0.0",
            "platform": "linux-amd64",
            "delivery-policy": "local-materialization",
            "build-recipe": "gcloud-archive-v1",
            "url": archive_path.as_uri().replace("file://", "https://example.test/"),
            "sha256": hashlib.sha256(archive_bytes).hexdigest(),
        },
        "linux-amd64",
    )
    # Use local file URI on the declaration so acquire_artifact reads tmp_path with no network.
    gcloud_local = (
        LockedArtifactDeclaration(
            component_id=gcloud[0].component_id,
            version=gcloud[0].version,
            url=archive_path.as_uri(),
            sha256=gcloud[0].sha256,
            destination=gcloud[0].destination,
            artifact_format=gcloud[0].artifact_format,
            permissions=gcloud[0].permissions,
            environment=gcloud[0].environment,
        ),
    )
    recipe = GcloudComponent().build_recipe("595.0.0", "linux-amd64")
    plans = []
    staged: dict[str, bytes] = {}
    built: dict[str, ImageDetails] = {}

    def build(build_spec: ImageBuildSpec) -> None:
        plan = build_spec.build_plan()
        plans.append(plan)
        for stage in plan.stages:
            for group in stage.plan.file_groups:
                staged.update({item.destination: item.source.read_bytes() for item in group})
        built[plan.image] = image_details(plan.image, dict(plan.labels))

    ensure_materialized_surface(
        base_reference="base:debug",
        base_identity="sha256:base",
        platform="linux-amd64",
        artifact=pycharm_spec,
        ancillary_artifacts=gcloud_local,
        cache_root=tmp_path / "cache",
        inspect_image=built.get,
        build=build,
    )

    plan, = plans
    stage, = (item for item in plan.stages if item.name == "gcloud")
    assert staged == {"/opt/gcloud/.build/google-cloud-cli.tar.gz": archive_bytes}
    assert stage.plan.exec_steps == tuple(ExecStep(command) for command in recipe.commands)
    assert stage.exports == ("/opt/gcloud",)
    assert ("PATH", "/opt/gcloud/bin:${PATH}") in plan.env
    assert ("CLOUDSDK_COMPONENT_MANAGER_DISABLE_UPDATE_CHECK", "1") in plan.env


def test_gh_contribution_stages_verified_archive_and_exports_only_opt_gh(tmp_path: Path) -> None:
    """The build plan stages the supplied archive and runs the component recipe before exporting its prefix."""
    version = "3.4.5"
    source = tmp_path / "input.tar.gz"
    archive_bytes = b"synthetic archive"
    source.write_bytes(archive_bytes)
    declaration = LockedArtifactDeclaration(
        component_id="gh", version=version, url="https://example.test/gh.tar.gz",
        sha256=hashlib.sha256(archive_bytes).hexdigest(),
        destination="/opt/gh/.build/gh.tar.gz", artifact_format="file", permissions=0o644,
        environment=(("PATH", "/opt/gh/bin:${PATH}"), ("GH_NO_UPDATE_NOTIFIER", "1")),
    )
    recipe = GhComponent().build_recipe(version, "linux-amd64")

    spec = surface_materialization_spec(
        base_reference="base:fixture", base_identity="sha256:base", image="image:fixture",
        surface_root=tmp_path / "surface", component_template=tmp_path / "template",
        artifact=artifact(tmp_path / "surface.tar.gz"), platform="linux-amd64",
        ancillary_files=((source, declaration),),
    )

    plan = spec.build_plan()
    stage, = (stage for stage in plan.stages if stage.name == "gh")
    group, = stage.plan.file_groups
    entry, = group
    assert (entry.source, entry.destination, entry.permissions) == (source, declaration.destination, 0o644)
    assert stage.plan.exec_steps == tuple(ExecStep(command) for command in recipe.commands)
    assert stage.exports == ("/opt/gh",)
    assert set(declaration.environment) <= set(plan.env)


def test_deb_surface_installs_the_pinned_main_package_and_dependency_together(tmp_path: Path) -> None:
    """A native surface passes both verified package files intact to one offline dpkg installation."""
    terminal, dependency = tmp_path / "terminal.deb", tmp_path / "dependency.deb"
    terminal.write_bytes(b"surface bytes")
    dependency.write_bytes(b"dependency bytes")
    surface = ArtifactSpec("1.0", terminal.as_uri(), sha256_file(terminal), None)
    dep = LockedArtifactDeclaration("xfce4-terminal", "2.0", dependency.as_uri(), sha256_file(dependency),
                                    "/tmp/dependency.deb", artifact_format="deb-package")
    built: dict[str, ImageDetails] = {}

    def build(spec: ImageBuildSpec) -> None:
        plan = spec.build_plan()
        staging, = (item for item in plan.directories if item.destination == "/tmp/devcapsule-native-debs")
        install, = (step.args[-1] for step in plan.exec_steps if "dpkg --install" in step.args[-1])
        for digest, source in ((surface.sha256, terminal), (dep.sha256, dependency)):
            assert (staging.source / f"{digest}.deb").read_bytes() == source.read_bytes()
            assert f"{staging.destination}/{digest}.deb" in install.split(";")[0]
        built[plan.image] = image_details(plan.image, dict(plan.labels))

    _, created = ensure_materialized_surface(
        base_reference="base:test", base_identity="sha256:base", platform="linux-amd64",
        component_id="xfce4-terminal", recipe_id="xfce4-terminal-deb", recipe_version="1",
        artifact=surface, ancillary_artifacts=(dep,), cache_root=tmp_path / "cache",
        inspect_image=built.get, build=build,
    )
    assert created


def test_materialization_logs_each_transfer_cache_check_and_build_phase(tmp_path: Path) -> None:
    """The launcher names each step before blocking and keeps private download locations out of progress."""
    terminal = tmp_path / "private-path.deb"
    terminal.write_bytes(b"terminal")
    surface = ArtifactSpec("1", terminal.as_uri(), sha256_file(terminal), None)
    root = tmp_path / "cache"
    package = b"library"
    digest = hashlib.sha256(package).hexdigest()
    cached = root / "artifacts" / "sha256" / digest
    cached.parent.mkdir(parents=True)
    cached.write_bytes(package)
    dep = LockedArtifactDeclaration("xfce4-terminal", "1", _ARCHIVE + _POOL, digest,
                                    "/tmp/dependency.deb", artifact_format="deb-package")
    messages: list[str] = []
    built: dict[str, ImageDetails] = {}

    def build(spec: ImageBuildSpec) -> None:
        assert messages[-1].startswith("Building Docker image")
        plan = spec.build_plan()
        built[plan.image] = image_details(plan.image, dict(plan.labels))

    ensure_materialized_surface(
        base_reference="base:test", base_identity="sha256:base", platform="linux-amd64",
        component_id="xfce4-terminal", recipe_id="xfce4-terminal-deb", recipe_version="1",
        artifact=surface, ancillary_artifacts=(dep,), cache_root=root,
        inspect_image=built.get, build=build, report=messages.append,
    )
    assert messages[0].startswith("[1/2] Downloading") and "xfce4-terminal" in messages[0]
    assert messages[1].startswith("[2/2] Verifying cached") and messages[1].endswith(_POOL.split("/")[-1])
    assert "1 downloaded, 1 cached" in messages[2]
    assert "Staging" in messages[3]
    assert messages[-2].startswith("Checking Docker image")
    assert messages[-1].endswith("is ready.")
    assert all(terminal.name not in message and "://" not in message for message in messages)


def test_surface_materialization_spec_stamps_complete_formation_labels(tmp_path: Path) -> None:
    """``surface_materialization_spec`` produces labels that satisfy ``verify_materialized_image``."""
    pycharm = tmp_path / "pycharm"
    pycharm.mkdir()
    template = tmp_path / "component-template.json"
    template.write_text(canonical_json(component_runtime_template()), encoding="utf-8")
    spec = artifact(tmp_path / "pycharm.tar.gz")
    descriptor = formation_descriptor(platform="linux-amd64", base_identity="sha256:base", artifact=spec)
    image = canonical_image_name(descriptor)

    plan = surface_materialization_spec(
        base_reference="base:debug",
        base_identity="sha256:base",
        image=image,
        surface_root=pycharm,
        component_template=template,
        artifact=spec,
        platform="linux-amd64",
    ).build_plan()
    labels = dict(plan.labels)

    assert labels["devcapsule.image.kind"] == "materialized"
    assert labels["devcapsule.image.canonical-name"] == image
    assert labels["devcapsule.materialization.descriptor"] == canonical_json(descriptor)
    assert labels["devcapsule.materialization.identity"] == formation_identity(descriptor)
    assert labels["devcapsule.materialization.base-identity"] == "sha256:base"
    assert labels["devcapsule.component.version"] == "2099.1.0"
    verify_materialized_image(image_details(image, labels), descriptor=descriptor, canonical_name=image)


def test_parse_locked_environment_reads_jetbrains_surface_and_base_identity() -> None:
    """``parse_locked_environment`` extracts the JetBrains surface spec, recipe, and optional ``base.identity``."""
    locked = parse_locked_environment(
        {
            "platform": "linux-amd64",
            "base": {"reference": "base@sha256:manifest", "identity": "sha256:base"},
            "components": {
                "interactive-surface": "pycharm",
                "pycharm": {
                    "version": "2099.1.0",
                    "variant": "professional",
                    "delivery-policy": "local-materialization",
                    "url": "https://example.test/pycharm.tar.gz",
                    "sha256": "a" * 64,
                },
            },
            "materialization": {"recipe": "jetbrains-local-materialization", "recipe-version": "1"},
        }
    )

    assert locked.component_id == "pycharm"
    assert locked.artifact.version == "2099.1.0"
    assert locked.base_identity == "sha256:base"


def test_validate_base_image_accepts_matching_managed_base() -> None:
    """``validate_base_image`` succeeds when managed base labels, platform, and ``expected_identity`` match."""
    details = image_details(
        "base@sha256:manifest",
        {
            "devcapsule.image.managed": "true",
            "devcapsule.metadata.version": "1",
            "devcapsule.image.kind": "base",
        },
        identity="sha256:base",
    )

    validate_base_image(details, platform="linux-amd64", expected_identity="sha256:base")


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("devcapsule.image.managed", None),
        ("devcapsule.image.managed", "false"),
        ("devcapsule.metadata.version", None),
        ("devcapsule.metadata.version", "unknown"),
        ("devcapsule.image.kind", None),
        ("devcapsule.image.kind", "materialized"),
    ],
)
def test_validate_base_image_requires_managed_base_metadata(key: str, value: str | None) -> None:
    """Even without a pinned identity, a base must declare management, a known schema and the base kind."""
    labels = {
        "devcapsule.image.managed": "true",
        "devcapsule.metadata.version": "1",
        "devcapsule.image.kind": "base",
    }
    if value is None:
        del labels[key]
    else:
        labels[key] = value
    details = image_details("base:local", labels)

    with pytest.raises(CliError, match="base:local.*metadata-v1 base image"):
        validate_base_image(details, platform="linux-amd64", expected_identity=None)


def test_validate_base_image_rejects_identity_mismatch() -> None:
    """``validate_base_image`` raises ``CliError`` when ``details.identity`` differs from ``expected_identity``."""
    details = image_details(
        "base:debug",
        {
            "devcapsule.image.managed": "true",
            "devcapsule.metadata.version": "1",
            "devcapsule.image.kind": "base",
        },
        identity="sha256:other",
    )

    with pytest.raises(CliError, match="identity mismatch"):
        validate_base_image(details, platform="linux-amd64", expected_identity="sha256:expected")


def test_materialization_chains_ancillary_path_prefixes_in_declaration_order(tmp_path: Path) -> None:
    """Multiple ancillary ``PATH`` prefixes merge in declaration order before ``${PATH}``."""
    pycharm_source = tmp_path / "pycharm.tar.gz"
    pycharm_spec = artifact(pycharm_source, hashlib.sha256(fixture_archive(pycharm_source)).hexdigest())
    first_bin = tmp_path / "claude"
    first_bin.write_bytes(b"claude")
    second_bin = tmp_path / "antigravity"
    second_bin.write_bytes(b"antigravity")
    ancillary = (
        LockedArtifactDeclaration(
            component_id="claude-code",
            version="1",
            url=first_bin.as_uri(),
            sha256=hashlib.sha256(first_bin.read_bytes()).hexdigest(),
            destination="/opt/claude/bin/claude",
            artifact_format="file",
            environment=(("PATH", "/opt/claude/bin:${PATH}"),),
        ),
        LockedArtifactDeclaration(
            component_id="antigravity-cli",
            version="1",
            url=second_bin.as_uri(),
            sha256=hashlib.sha256(second_bin.read_bytes()).hexdigest(),
            destination="/opt/antigravity-cli/bin/antigravity",
            artifact_format="file",
            environment=(("PATH", "/opt/antigravity-cli/bin:${PATH}"),),
        ),
    )
    built: dict[str, ImageDetails] = {}

    def build(build_spec: ImageBuildSpec) -> None:
        plan = build_spec.build_plan()
        assert ("PATH", "/opt/claude/bin:/opt/antigravity-cli/bin:${PATH}") in plan.env
        built[plan.image] = image_details(plan.image, dict(plan.labels))

    _image, created = ensure_materialized_surface(
        base_reference="base:debug",
        base_identity="sha256:base",
        platform="linux-amd64",
        artifact=pycharm_spec,
        ancillary_artifacts=ancillary,
        cache_root=tmp_path / "cache",
        inspect_image=built.get,
        build=build,
    )

    assert created is True


def test_materialization_refuses_conflicting_non_path_ancillary_environment(tmp_path: Path) -> None:
    """``ensure_materialized_surface`` raises ``CliError`` when two ancillary components disagree on one env variable."""
    pycharm_source = tmp_path / "pycharm.tar.gz"
    pycharm_spec = artifact(pycharm_source, hashlib.sha256(fixture_archive(pycharm_source)).hexdigest())
    first_bin = tmp_path / "claude"
    first_bin.write_bytes(b"claude")
    second_bin = tmp_path / "other"
    second_bin.write_bytes(b"other")
    ancillary = (
        LockedArtifactDeclaration(
            component_id="claude-code",
            version="1",
            url=first_bin.as_uri(),
            sha256=hashlib.sha256(first_bin.read_bytes()).hexdigest(),
            destination="/opt/claude/bin/claude",
            artifact_format="file",
            environment=(("DISABLE_UPDATES", "1"),),
        ),
        LockedArtifactDeclaration(
            component_id="other",
            version="1",
            url=second_bin.as_uri(),
            sha256=hashlib.sha256(second_bin.read_bytes()).hexdigest(),
            destination="/opt/other/bin/other",
            artifact_format="file",
            environment=(("DISABLE_UPDATES", "0"),),
        ),
    )

    with pytest.raises(CliError, match="conflicting values for environment DISABLE_UPDATES"):
        ensure_materialized_surface(
            base_reference="base:debug",
            base_identity="sha256:base",
            platform="linux-amd64",
            artifact=pycharm_spec,
            ancillary_artifacts=ancillary,
            cache_root=tmp_path / "cache",
            inspect_image=lambda _reference: None,
            build=lambda _spec: None,
        )


def test_materialization_recipe_enforces_boot_contract(tmp_path: Path) -> None:
    """``ensure_materialized_surface`` sets ``ENTRYPOINT_CONTRACT`` and ``RUNTIME_PLAN_PATH`` on the built image."""
    source = tmp_path / "pycharm.tar.gz"
    spec = artifact(source, hashlib.sha256(fixture_archive(source)).hexdigest())
    built: dict[str, ImageDetails] = {}

    def build(build_spec: ImageBuildSpec) -> None:
        plan = build_spec.build_plan()
        assert plan.entrypoint == ENTRYPOINT_CONTRACT
        assert plan.command == (RUNTIME_PLAN_PATH,)
        built[plan.image] = ImageDetails(
            plan.image,
            "sha256:image",
            dict(plan.labels),
            "linux",
            "amd64",
            entrypoint=plan.entrypoint,
            command=plan.command,
        )

    image, created = ensure_materialized_surface(
        base_reference="base:debug",
        base_identity="sha256:base",
        platform="linux-amd64",
        artifact=spec,
        cache_root=tmp_path / "cache",
        inspect_image=built.get,
        build=build,
    )

    assert created is True
    assert built[image].entrypoint == ENTRYPOINT_CONTRACT


def test_existing_image_with_stale_boot_config_is_repaired_in_place(tmp_path: Path) -> None:
    """An existing canonical image with drifted entrypoint is repaired in place by a configuration-only layer."""
    spec = artifact(tmp_path / "missing.tar.gz")
    canonical, labels = expected_labels("sha256:base", spec)
    stale = ImageDetails(
        canonical,
        "sha256:stale",
        labels,
        "linux",
        "amd64",
        entrypoint=("/usr/bin/tini", "--") + ENTRYPOINT_CONTRACT,
        command=(RUNTIME_PLAN_PATH,),
    )
    state = {"current": stale}
    repairs: list[object] = []
    messages: list[str] = []

    def build(build_spec: ImageBuildSpec) -> None:
        plan = build_spec.build_plan()
        repairs.append(build_spec)
        assert plan.base_image == canonical
        assert plan.directories == () and plan.files == () and plan.labels == ()
        assert plan.entrypoint == ENTRYPOINT_CONTRACT
        assert plan.command == (RUNTIME_PLAN_PATH,)
        state["current"] = ImageDetails(
            canonical,
            "sha256:repaired",
            labels,
            "linux",
            "amd64",
            entrypoint=plan.entrypoint,
            command=plan.command,
        )

    image, created = ensure_materialized_surface(
        base_reference="base:debug",
        base_identity="sha256:base",
        platform="linux-amd64",
        artifact=spec,
        cache_root=tmp_path / "cache",
        inspect_image=lambda reference: state["current"] if reference == canonical else None,
        build=build,
        report=messages.append,
    )

    assert image == canonical
    assert created is False
    assert len(repairs) == 1
    assert any("Enforcing the recorded boot contract" in message for message in messages)


def test_verify_materialized_image_rejects_boot_config_contradicting_descriptor(tmp_path: Path) -> None:
    """``verify_materialized_image`` raises ``CliError`` when the image's entrypoint differs from ``descriptor``."""
    spec = artifact(tmp_path / "missing.tar.gz")
    canonical, labels = expected_labels("sha256:base", spec)
    descriptor = formation_descriptor(platform="linux-amd64", base_identity="sha256:base", artifact=spec)
    lying = ImageDetails(
        canonical,
        "sha256:image",
        labels,
        "linux",
        "amd64",
        entrypoint=("/usr/bin/tini", "--") + ENTRYPOINT_CONTRACT,
        command=(RUNTIME_PLAN_PATH,),
    )

    with pytest.raises(CliError, match="boots differently"):
        verify_materialized_image(lying, descriptor=descriptor, canonical_name=canonical)


def test_materialization_explains_difference_from_nearest_prior_formation(tmp_path: Path) -> None:
    """Before building, ``ensure_materialized_surface`` reports leaf differences and total size of prior formations."""
    source = tmp_path / "pycharm.tar.gz"
    spec = artifact(source, hashlib.sha256(fixture_archive(source)).hexdigest())
    _prior_canonical, prior_labels = expected_labels("sha256:otherbase", spec)
    prior = ImageDetails(
        "devcapsule-local-pycharm:oldtag",
        "sha256:prior",
        prior_labels,
        "linux",
        "amd64",
        size_bytes=7_000_000_000,
    )
    built: dict[str, ImageDetails] = {}
    messages: list[str] = []

    def build(build_spec: ImageBuildSpec) -> None:
        assert any("differs from devcapsule-local-pycharm:oldtag in base.identity" in m for m in messages)
        plan = build_spec.build_plan()
        built[plan.image] = ImageDetails(
            plan.image, "sha256:image", dict(plan.labels), "linux", "amd64",
            entrypoint=plan.entrypoint, command=plan.command,
        )

    ensure_materialized_surface(
        base_reference="base:debug",
        base_identity="sha256:base",
        platform="linux-amd64",
        artifact=spec,
        cache_root=tmp_path / "cache",
        inspect_image=built.get,
        build=build,
        report=messages.append,
        list_formations=lambda: (prior,),
    )

    assert any("Prior pycharm formation images remain (7.0 GB total)" in m for m in messages)


def test_materialization_explains_first_formation_on_host(tmp_path: Path) -> None:
    """With no prior formations on the host, ``ensure_materialized_surface`` announces the first formation before build."""
    source = tmp_path / "pycharm.tar.gz"
    spec = artifact(source, hashlib.sha256(fixture_archive(source)).hexdigest())
    built: dict[str, ImageDetails] = {}
    messages: list[str] = []

    def build(build_spec: ImageBuildSpec) -> None:
        assert any("first pycharm formation on this host" in m for m in messages)
        plan = build_spec.build_plan()
        built[plan.image] = ImageDetails(
            plan.image, "sha256:image", dict(plan.labels), "linux", "amd64",
            entrypoint=plan.entrypoint, command=plan.command,
        )

    ensure_materialized_surface(
        base_reference="base:debug",
        base_identity="sha256:base",
        platform="linux-amd64",
        artifact=spec,
        cache_root=tmp_path / "cache",
        inspect_image=built.get,
        build=build,
        report=messages.append,
        list_formations=lambda: (),
    )

    assert any("first pycharm formation on this host" in m for m in messages)


def test_descriptor_differences_reports_changed_leaf_paths() -> None:
    """``descriptor_differences`` returns dotted paths of leaves that differ between two nested mappings."""
    expected = {"base": {"identity": "a"}, "runtime": {"entrypoint": ["x"], "command": ["c"]}}
    actual = {"base": {"identity": "b"}, "runtime": {"entrypoint": ["y"], "command": ["c"]}}

    assert descriptor_differences(expected, actual) == ("base.identity", "runtime.entrypoint")


def test_materialization_reuses_unpacked_archive_tree_across_formations(tmp_path: Path) -> None:
    """Two formations of the same verified archive read the same digest-keyed unpacked directory under the cache."""
    source = tmp_path / "pycharm.tar.gz"
    digest = hashlib.sha256(fixture_archive(source)).hexdigest()
    spec = artifact(source, digest)
    built: dict[str, ImageDetails] = {}
    surface_roots: list[Path] = []

    def build(build_spec: ImageBuildSpec) -> None:
        plan = build_spec.build_plan()
        built[plan.image] = image_details(plan.image, dict(plan.labels))
        surface_roots.extend(
            copy.source for stage in plan.stages for copy in stage.plan.directories
            if copy.destination == "/opt/jetbrains/pycharm"
        )

    ensure_materialized_surface(
        base_reference="base:debug", base_identity="sha256:one", platform="linux-amd64",
        artifact=spec, cache_root=tmp_path / "cache", inspect_image=built.get, build=build,
    )
    ensure_materialized_surface(
        base_reference="base:debug", base_identity="sha256:two", platform="linux-amd64",
        artifact=spec, cache_root=tmp_path / "cache", inspect_image=built.get, build=build,
    )

    tree = tmp_path / "cache" / UNPACKED_DIRECTORY / digest
    assert len(surface_roots) == 2 and surface_roots[0] == surface_roots[1]
    assert surface_roots[0].is_relative_to(tree) and (surface_roots[0] / "bin" / "pycharm.sh").is_file()
    marker = json.loads((tree / UNPACKED_MARKER).read_text())
    assert marker["sha256"] == digest and surface_roots[0] == tree / marker["root"]
    assert not list(tree.parent.glob("*.partial-*"))


def test_materialization_redoes_unpacked_tree_missing_completion_marker(tmp_path: Path) -> None:
    """An unpacked cache directory lacking ``UNPACKED_MARKER`` is discarded and unpacked cleanly."""
    source = tmp_path / "pycharm.tar.gz"
    digest = hashlib.sha256(fixture_archive(source)).hexdigest()
    spec = artifact(source, digest)
    tree = tmp_path / "cache" / UNPACKED_DIRECTORY / digest
    tree.mkdir(parents=True)
    (tree / "leftover").write_text("partial", encoding="utf-8")
    built: dict[str, ImageDetails] = {}

    def build(build_spec: ImageBuildSpec) -> None:
        plan = build_spec.build_plan()
        built[plan.image] = image_details(plan.image, dict(plan.labels))

    ensure_materialized_surface(
        base_reference="base:debug", base_identity="sha256:one", platform="linux-amd64",
        artifact=spec, cache_root=tmp_path / "cache", inspect_image=built.get, build=build,
    )

    assert not (tree / "leftover").exists()
    assert (tree / UNPACKED_MARKER).is_file()


def runtime_pex_with_console(path: Path, *, files_html: str) -> Path:
    pkg = path.parent / f"pkg-{path.stem}" / "devcapsule_webconsole"
    (pkg / "static").mkdir(parents=True)
    (pkg / "__init__.py").write_text('__version__ = "0.1.0"\n', encoding="utf-8")
    (pkg / "static" / "files.html").write_text(files_html, encoding="utf-8")
    bundle = build_webconsole_bundle(pkg, path.parent / f"{path.stem}-{BUNDLE_RESOURCE_NAME}")
    revision = "b" * 40
    with ZipFile(path, "w") as archive:
        archive.writestr(
            ".deps/devcapsule-0.3.1-py3-none-any.whl/devcapsule/_build_info.json",
            json.dumps(
                {
                    "schema_version": 2,
                    "version": "0.3.1",
                    "build_mnemonic": "v0.3.1-rc2",
                    "source_repository": "https://github.com/example/devcapsule",
                    "source_revision": revision,
                    "source_url": f"https://github.com/example/devcapsule/commit/{revision}",
                }
            ),
        )
        archive.writestr(
            f".deps/devcapsule-0.3.1-py3-none-any.whl/devcapsule/{BUNDLE_RESOURCE_NAME}",
            bundle.read_bytes(),
        )
    return path


def test_surface_materialization_spec_copies_webconsole_root_when_supplied(tmp_path: Path) -> None:
    """When ``webconsole_root`` is supplied, ``surface_materialization_spec`` copies it to ``/opt/devcapsule/webconsole``."""
    surface = tmp_path / "surface"
    surface.mkdir()
    webconsole = tmp_path / "webconsole"
    (webconsole / "devcapsule_webconsole").mkdir(parents=True)
    (webconsole / "devcapsule_webconsole" / "__init__.py").write_text("", encoding="utf-8")
    template = tmp_path / "template.json"
    template.write_text(canonical_json(component_runtime_template("pycharm")), encoding="utf-8")
    spec = ArtifactSpec("2026.2", "https://example.test/pycharm.tar.gz", "a" * 64)

    plan = surface_materialization_spec(
        base_reference="base:test",
        base_identity="sha256:base",
        image="devcapsule-local-pycharm:test",
        surface_root=surface,
        component_template=template,
        artifact=spec,
        platform="linux-amd64",
        webconsole_root=webconsole,
    ).build_plan()

    assert any(
        copy.source == webconsole and copy.destination == LAUNCHER_WEBCONSOLE_PATH
        for copy in plan.directories
    )


def test_ensure_materialized_surface_unpacks_and_stages_the_launcher_webconsole(tmp_path: Path) -> None:
    """Materializing with a ``runtime_pex`` extracts its embedded ``devcapsule_webconsole`` bundle for ``/opt/devcapsule/webconsole``."""
    source = tmp_path / "pycharm.tar.gz"
    spec = artifact(source, hashlib.sha256(fixture_archive(source)).hexdigest())
    pex = runtime_pex_with_console(tmp_path / "devcapsule.pex", files_html="<title>Files v1</title>\n")
    built: dict[str, ImageDetails] = {}
    captured_html: list[str] = []

    def record_build(build_spec: ImageBuildSpec) -> None:
        plan = build_spec.build_plan()
        webconsole_copy = next(copy for copy in plan.directories if copy.destination == LAUNCHER_WEBCONSOLE_PATH)
        captured_html.append(
            (webconsole_copy.source / "devcapsule_webconsole" / "static" / "files.html").read_text(encoding="utf-8")
        )
        built[plan.image] = ImageDetails(
            reference=plan.image,
            identity="sha256:materialized",
            labels=dict(plan.labels),
            operating_system="linux",
            architecture="amd64",
            entrypoint=plan.entrypoint,
            command=plan.command,
        )

    image, created = ensure_materialized_surface(
        base_reference="base:test",
        base_identity="sha256:base",
        platform="linux-amd64",
        artifact=spec,
        cache_root=tmp_path / "cache",
        inspect_image=built.get,
        build=record_build,
        runtime_pex=pex,
    )

    assert created is True
    assert image in built
    assert captured_html == ["<title>Files v1</title>\n"]


def test_changing_bundled_webconsole_changes_pex_digest_and_formation_identity(tmp_path: Path) -> None:
    """Editing a web console file inside ``runtime_pex`` changes ``pex-sha256`` and the formation identity."""
    spec = ArtifactSpec("2026.2", "https://example.test/pycharm.tar.gz", "a" * 64)
    first_pex = runtime_pex_with_console(tmp_path / "first.pex", files_html="<title>v1</title>\n")
    second_pex = runtime_pex_with_console(tmp_path / "second.pex", files_html="<title>v2</title>\n")

    first = formation_descriptor(
        platform="linux-amd64",
        base_identity="sha256:base",
        artifact=spec,
        runtime_sha256=sha256_file(first_pex),
    )
    second = formation_descriptor(
        platform="linux-amd64",
        base_identity="sha256:base",
        artifact=spec,
        runtime_sha256=sha256_file(second_pex),
    )

    assert first["runtime"]["pex-sha256"] != second["runtime"]["pex-sha256"]
    assert formation_identity(first) != formation_identity(second)


def test_ensure_materialized_surface_refuses_runtime_pex_without_webconsole_bundle(tmp_path: Path) -> None:
    """Materializing with a ``runtime_pex`` that lacks the web console bundle raises ``CliError``."""
    source = tmp_path / "pycharm.tar.gz"
    spec = artifact(source, hashlib.sha256(fixture_archive(source)).hexdigest())
    incomplete_pex = tmp_path / "incomplete.pex"
    with ZipFile(incomplete_pex, "w") as archive:
        archive.writestr(
            ".deps/devcapsule-0.3.1-py3-none-any.whl/devcapsule/_build_info.json",
            json.dumps(
                {
                    "schema_version": 2,
                    "version": "0.3.1",
                    "build_mnemonic": "v0.3.1-rc2",
                    "source_repository": "unknown",
                    "source_revision": "unknown",
                    "source_url": "unknown",
                }
            ),
        )

    with pytest.raises(CliError, match="Cannot unpack the launcher web console"):
        ensure_materialized_surface(
            base_reference="base:test",
            base_identity="sha256:base",
            platform="linux-amd64",
            artifact=spec,
            cache_root=tmp_path / "cache",
            inspect_image=lambda _name: None,
            build=lambda _spec: None,
            runtime_pex=incomplete_pex,
        )


# A look without fetching: ``ensure_materialized_surface(fetch=False)``, which ``project run --print-command`` asks for.

def test_a_look_without_fetching_returns_the_environment_that_is_on_this_machine(tmp_path: Path) -> None:
    """With ``fetch`` false and the canonical image present, the image is returned as reused and nothing is built."""
    spec = artifact(tmp_path / "missing.tar.gz")
    canonical, labels = expected_labels("sha256:base", spec)
    builds: list[object] = []

    image, created = ensure_materialized_surface(
        base_reference="base:debug",
        base_identity="sha256:base",
        platform="linux-amd64",
        artifact=spec,
        cache_root=tmp_path / "cache",
        inspect_image=lambda reference: image_details(reference, labels) if reference == canonical else None,
        build=builds.append,
        fetch=False,
    )

    assert (image, created) == (canonical, False)
    assert builds == []


def test_a_look_without_fetching_names_the_environment_it_does_not_find_and_downloads_nothing(tmp_path: Path) -> None:
    """With ``fetch`` false and no canonical image, ``NotOnThisMachine`` names the image and the artifact a launch
    would download. The artifact is not read, although it is there to be read, and nothing is built."""
    archive = tmp_path / "pycharm.tar.gz"
    digest = hashlib.sha256(fixture_archive(archive)).hexdigest()
    spec = artifact(archive, digest)
    canonical, _labels = expected_labels("sha256:base", spec)
    builds: list[object] = []

    with pytest.raises(NotOnThisMachine) as missing:
        ensure_materialized_surface(
            base_reference="base:debug",
            base_identity="sha256:base",
            platform="linux-amd64",
            artifact=spec,
            cache_root=tmp_path / "cache",
            inspect_image=lambda reference: None,
            build=builds.append,
            fetch=False,
        )

    message = str(missing.value)
    assert f"environment {canonical} is not built on this machine" in message
    assert f"A launch downloads 1 artifact ({archive.as_uri()}) and builds it" in message
    assert "nothing was downloaded or built now" in message
    assert builds == []
    assert not (tmp_path / "cache" / "artifacts").exists()


def test_a_look_without_fetching_does_not_rebuild_a_boot_configuration(tmp_path: Path) -> None:
    """With ``fetch`` false, an image whose boot configuration differs from its record is not repaired:
    ``NotOnThisMachine`` says a launch rebuilds it, and nothing is built."""
    spec = artifact(tmp_path / "missing.tar.gz")
    canonical, labels = expected_labels("sha256:base", spec)
    drifted = ImageDetails(canonical, "sha256:image", labels, "linux", "amd64", entrypoint=("/bin/another-entrypoint",))
    builds: list[object] = []

    with pytest.raises(NotOnThisMachine, match="needs its boot configuration rebuilt .*A launch rebuilds it; nothing was rebuilt now"):
        ensure_materialized_surface(
            base_reference="base:debug",
            base_identity="sha256:base",
            platform="linux-amd64",
            artifact=spec,
            cache_root=tmp_path / "cache",
            inspect_image=lambda reference: drifted if reference == canonical else None,
            build=builds.append,
            fetch=False,
        )

    assert builds == []


def test_eclipse_java_lock_preserves_browser_and_native_dependencies() -> None:
    """Parsing an Eclipse lock keeps its Java archive, recipe and both sets of dependencies."""
    import tomllib
    from devcapsule.platforms import Platform
    from devcapsule.resolution_matrix import MATRICES

    formation = MATRICES[Platform.LINUX_AMD64].resolve(["eclipse-ide", "java", "browser-automation"])
    document = tomllib.loads(formation.render_lock())

    environment = parse_locked_environment(document)

    assert environment.component_id == "eclipse"
    assert environment.artifact.variant == "java"
    assert "/eclipse-java-" in environment.artifact.url
    assert environment.artifact.url.endswith("-R-linux-gtk-x86_64.tar.gz")
    assert environment.recipe_id == "eclipse-local-materialization"
    assert {item.component_id for item in environment.ancillary_artifacts} == {"playwright", "eclipse"}
    assert all(item.artifact_format == "deb-package" for item in environment.ancillary_artifacts
               if item.component_id == "eclipse")


def test_eclipse_installs_native_dependencies_offline(tmp_path: Path) -> None:
    """The Eclipse surface exports its installation and installs staged Debian packages offline."""
    package = LockedArtifactDeclaration(
        "eclipse", "1.0", "https://example.test/lib.deb", "b" * 64, "/tmp/lib.deb", artifact_format="deb-package",
    )
    spec = surface_materialization_spec(
        base_reference="fixture", base_identity="sha256:base", image="fixture",
        surface_root=tmp_path, component_template=tmp_path / "template.json",
        ancillary_files=((tmp_path / "lib.deb", package),), native_package_directory=tmp_path / "packages",
        artifact=ArtifactSpec("1.0", "https://example.test/eclipse.tar.gz", "a" * 64, "java"),
        platform="linux-amd64", component_id="eclipse", recipe_id="eclipse-local-materialization",
    )
    build = spec.build_plan()
    assert not build.apt_packages
    install, = (step.args[-1] for step in build.exec_steps if "dpkg --install" in step.args[-1])
    assert package.sha256 + ".deb" in install
    assert "apt-get" not in repr(build)
    assert build.stages[0].exports == ("/opt/eclipse",)
