"""Unit tests for checkout-local and shared raw-gitlink exception storage."""
from pathlib import Path
import stat
import tomllib

import pytest

from devcapsule.configuration.file_formats import ProjectConfigurationError
from devcapsule.configuration.rawlinks import TextEdit, acknowledged, read_regular, remember, sidecar


@pytest.mark.parametrize("checkout_name", ["devcapsule.checkout.toml", "work.checkout.toml"])
def test_sidecar_appends_rawlinks_suffix_outside_checkout_glob(tmp_path: Path, checkout_name: str) -> None:
    """The sidecar sits beside the checkout file and never matches *.checkout.toml."""
    result = sidecar(tmp_path / checkout_name)
    assert result == tmp_path / f"{checkout_name}.rawlinks.toml"
    assert not result.name.endswith(".checkout.toml")


def test_remember_builds_scoped_preview_without_touching_disk(tmp_path: Path) -> None:
    """Building a shared or private edit leaves the target file unwritten until confirmed."""
    manifest = tmp_path / "devcapsule.toml"
    original = '# Leading comment\ndevcapsule-schema-version = 2\n\n[project]\nname = "Demo"\n'
    manifest.write_text(original, encoding="utf-8")
    edit = remember(manifest, "engineering-docs/archive", "Provisioned separately.", shared=True)
    assert manifest.read_text(encoding="utf-8") == original
    assert edit.new_mode == 0o644
    assert tomllib.loads(edit.after)["rawlinks"]["engineering-docs/archive"]["reason"] == "Provisioned separately."


def test_text_edit_apply_writes_atomically_and_preserves_mode(tmp_path: Path) -> None:
    """Applying an unchanged TextEdit writes the new text and keeps existing file permissions."""
    target = tmp_path / "devcapsule.checkout.toml.rawlinks.toml"
    target.write_text("", encoding="utf-8")
    target.chmod(0o640)
    TextEdit(target, "", '[rawlinks."site"]\nreason = "local"\n', 0o600).apply()
    assert stat.S_IMODE(target.stat().st_mode) == 0o640
    assert target.read_text(encoding="utf-8") == '[rawlinks."site"]\nreason = "local"\n'


def test_text_edit_apply_refuses_concurrent_change(tmp_path: Path) -> None:
    """Applying a TextEdit fails closed when the file changed after preview."""
    target = tmp_path / "devcapsule.toml"
    target.write_text("devcapsule-schema-version = 2\n", encoding="utf-8")
    edit = TextEdit(target, "devcapsule-schema-version = 2\n", "devcapsule-schema-version = 2\n# after\n", 0o644)
    target.write_text("devcapsule-schema-version = 2\n# concurrent\n", encoding="utf-8")
    with pytest.raises(ProjectConfigurationError, match="changed during review"):
        edit.apply()
    assert target.read_text(encoding="utf-8") == "devcapsule-schema-version = 2\n# concurrent\n"


@pytest.mark.parametrize("content,path,reason,shared", [
    ("devcapsule-schema-version = 2\n", "../escape", "bad path", False),
    ("devcapsule-schema-version = 2\n", "site/", "trailing slash", False),
    ("devcapsule-schema-version = 2\n", "site", "   ", False),
    ("devcapsule-schema-version = 2\n", "site", "two\nlines", False),
    ("devcapsule-schema-version = 1\n", "site", "old schema", True),
    ('devcapsule-schema-version = 2\n[rawlinks."site"]\nreason = "already"\n', "site", "again", True),
    ("not = [valid\n", "site", "malformed toml", False),
])
def test_remember_refuses_invalid_inputs(tmp_path: Path, content: str, path: str, reason: str, shared: bool) -> None:
    """Unsafe paths, blank or multiline reasons, schema-1 shared edits, duplicates and bad TOML are refused."""
    target = tmp_path / "target.toml"
    target.write_text(content, encoding="utf-8")
    with pytest.raises(ProjectConfigurationError):
        remember(target, path, reason, shared=shared)


def test_acknowledged_returns_exact_paths(tmp_path: Path) -> None:
    """Valid rawlink tables return only their exact normalized path keys."""
    target = tmp_path / "rawlinks.toml"
    target.write_text('[rawlinks."website"]\nreason = "separate"\n[rawlinks."a/b"]\nreason = "nested"\n', encoding="utf-8")
    assert acknowledged(target) == {"website", "a/b"}


@pytest.mark.parametrize("raw_toml", [
    'rawlinks = "bad"\n',
    '[rawlinks]\nsite = "not-a-table"\n',
    '[rawlinks.vendor.lib]\nreason = "forgot quotes around vendor/lib"\n',
    '[rawlinks."site"]\nreason = "   "\n',
    '[rawlinks."../site"]\nreason = "traversal"\n',
    'broken = [\n',
])
def test_acknowledged_refuses_malformed_tables(tmp_path: Path, raw_toml: str) -> None:
    """Malformed TOML, unquoted nested subtables, empty reasons and traversal keys are refused."""
    target = tmp_path / "bad.toml"
    target.write_text(raw_toml, encoding="utf-8")
    with pytest.raises(ProjectConfigurationError):
        acknowledged(target)


@pytest.mark.parametrize("kind", ["symlink_file", "symlink_parent", "directory", "bad_utf8"])
def test_read_regular_refuses_linked_nonregular_or_non_utf8_files(tmp_path: Path, kind: str) -> None:
    """Symlinked files, symlinked parent directories, directories and non-UTF-8 bytes are refused."""
    real = tmp_path / "real.toml"
    real.write_text("", encoding="utf-8")
    if kind == "symlink_file":
        target = tmp_path / "link.toml"
        target.symlink_to(real)
    elif kind == "symlink_parent":
        parent_real = tmp_path / "dir"
        parent_real.mkdir()
        (parent_real / "f.toml").write_text("", encoding="utf-8")
        parent_link = tmp_path / "linked_dir"
        parent_link.symlink_to(parent_real, target_is_directory=True)
        target = parent_link / "f.toml"
    elif kind == "directory":
        target = tmp_path / "as_dir"
        target.mkdir()
    else:
        target = tmp_path / "binary.toml"
        target.write_bytes(b"\xff\xfe")
    with pytest.raises(ProjectConfigurationError):
        read_regular(target)
