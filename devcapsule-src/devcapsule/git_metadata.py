"""Read Git's index and local metadata without initializing repositories."""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import subprocess

from .configuration.file_formats import ProjectConfigurationError

__all__ = ["Gitlink", "Mapping", "git", "is_worktree_root", "gitlinks", "mappings", "config_values", "check_path"]


@dataclass(frozen=True)
class Gitlink:
    path: str
    pin: str
    stage: int


@dataclass(frozen=True)
class Mapping:
    name: str
    path: str
    url: str | None


def check_path(value: str) -> None:
    if any(part in {"", ".", ".."} for part in value.split("/")) or not value.isprintable():
        raise ProjectConfigurationError(f"Unsafe Git path or submodule name {value!r}.")


def git(root: Path, *args: str, missing: bool = False) -> str:
    """Keep probes local, independent of the calling repository and optional Git helpers."""
    try:
        result = subprocess.run(
            ["git", "--no-optional-locks", "--literal-pathspecs", "-c", "core.fsmonitor=false",
             "-c", "core.hooksPath=/dev/null", "-C", str(root), *args],
            env={**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
                 "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_NO_LAZY_FETCH": "1",
                 "GIT_ALLOW_PROTOCOL": "", "GIT_TERMINAL_PROMPT": "0"},
            capture_output=True, check=False,
        )
    except OSError as exc:
        raise ProjectConfigurationError(f"Cannot inspect Git at {root}: {exc}") from exc
    if missing and result.returncode == 1:
        return ""
    if result.returncode:
        raise ProjectConfigurationError(f"Cannot inspect Git {args[0]} at {root}. Check the repository and its configuration.")
    return os.fsdecode(result.stdout)


def is_worktree_root(root: Path) -> bool:
    marker = root / ".git"
    if marker.is_symlink() or not marker.exists():
        return False
    try:
        return git(root, "rev-parse", "--is-inside-work-tree", "--show-prefix") == "true\n\n"
    except ProjectConfigurationError:
        return False


def gitlinks(root: Path, path: str | None = None) -> tuple[Gitlink, ...]:
    if not is_worktree_root(root):
        raise ProjectConfigurationError(f"Expected a Git working tree root at {root}.")
    args = ("--", path) if path is not None else ()
    entries = git(root, "ls-files", "--stage", "-z", *args)
    result = []
    for record in entries.split("\0"):
        if not record.startswith("160000 "):
            continue
        header, name = record.split("\t", 1)
        _, pin, stage = header.split()
        if path is None or name == path:
            check_path(name)
            result.append(Gitlink(name, pin, int(stage)))
    return tuple(result)


def config_values(file: Path, key: str) -> list[str]:
    if file.is_symlink() or not file.is_file():
        raise ProjectConfigurationError(f"Expected a regular Git configuration at {file}.")
    data = git(file.parent, "config", "--file", str(file), "--no-includes", "--null", "--get-all", key, missing=True)
    return data.split("\0")[:-1]


def mappings(root: Path) -> dict[str, Mapping]:
    file = root / ".gitmodules"
    if not file.exists() and not file.is_symlink():
        return {}
    if file.is_symlink() or not file.is_file():
        raise ProjectConfigurationError(f"Expected a regular file at {file}.")
    data = git(root, "config", "--file", str(file), "--no-includes", "--null", "--list")
    sections: dict[str, dict[str, str]] = {}
    for record in data.split("\0")[:-1]:
        key, _, value = record.partition("\n")
        if not key.startswith("submodule."):
            continue
        name, _, field = key.removeprefix("submodule.").rpartition(".")
        if not name:
            raise ProjectConfigurationError(f"Malformed submodule key {key!r} in {file}.")
        check_path(name)
        section = sections.setdefault(name, {})
        if field not in ("path", "url"):
            continue
        if field in section:
            raise ProjectConfigurationError(f"Duplicate {field} for submodule {name} in {file}.")
        section[field] = value
    result: dict[str, Mapping] = {}
    for name, fields in sections.items():
        path = fields.get("path", "")
        check_path(path)
        if path in result:
            raise ProjectConfigurationError(f"Duplicate submodule path {path} in {file}.")
        result[path] = Mapping(name, path, fields.get("url") or None)
    return result
