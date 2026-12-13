"""Checkout-local and shared explanations for deliberately unregistered gitlinks."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import stat
import tomllib

from .file_formats import ProjectConfigurationError, quote_toml
from .storage import atomic_write

__all__ = ["TextEdit", "remember", "acknowledged", "sidecar", "read_regular"]


def read_regular(path: Path) -> str:
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ProjectConfigurationError(f"Refusing a linked or nonregular file: {path}")
    return path.read_bytes().decode("utf-8") if path.exists() else ""


@dataclass(frozen=True)
class TextEdit:
    path: Path
    before: str
    after: str
    new_mode: int

    def apply(self) -> None:
        if read_regular(self.path) != self.before:
            raise ProjectConfigurationError(f"{self.path} changed during review. No edit applied.")
        mode = stat.S_IMODE(self.path.stat().st_mode) if self.path.exists() else self.new_mode
        atomic_write(self.path, self.after, mode=mode)


def sidecar(checkout: Path) -> Path:
    return checkout.with_name(checkout.name + ".rawlinks.toml")


def acknowledged(file: Path) -> set[str]:
    entries = tomllib.loads(read_regular(file)).get("rawlinks", {})
    if not isinstance(entries, dict):
        raise ProjectConfigurationError(f"Invalid rawlinks table in {file}")
    return {path for path, entry in entries.items() if isinstance(entry, dict)
            and isinstance(entry.get("reason"), str) and entry["reason"].strip()}


def remember(file: Path, path: str, reason: str, *, shared: bool) -> TextEdit:
    """Append just the table so the preview never reveals unrelated settings or secrets."""
    before = read_regular(file)
    document = tomllib.loads(before)
    if shared and document.get("devcapsule-schema-version") != 2:
        raise ProjectConfigurationError("A shared exception needs schema 2. Choose a private exception or defer.")
    if not reason.strip() or not reason.isprintable():
        raise ProjectConfigurationError("Give a non-empty, single-line reason.")
    prefix = "\n\n" if before and not before.endswith("\n") else "\n" if before else ""
    after = before + prefix + f"[rawlinks.{quote_toml(path)}]\nreason = {quote_toml(reason)}\n"
    if tomllib.loads(after)["rawlinks"][path]["reason"] != reason:
        raise ProjectConfigurationError("Cannot preserve this explanation.")
    return TextEdit(file, before, after, 0o644 if shared else 0o600)
