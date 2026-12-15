"""Plan Git binds without rewriting metadata or exposing a superproject.

The launcher invokes inspect_project on a real checkout. translate is the
pure layout calculation. A gitfile is evidence to check, never authority to
select an arbitrary directory on the host.
"""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import re
from typing import NoReturn

from .configuration.file_formats import ProjectConfigurationError
from .git_metadata import check_path, config_values, gitlinks, mappings
from .project import ProjectMountError, normalize_project_mount

__all__ = ["GitMount", "inspect_project", "translate", "check_bind_path"]


@dataclass(frozen=True)
class GitMount:
    workspace: str
    source: Path
    destination: str
    alias: str | None = None

    @property
    def project_path(self) -> str:
        """The path tools open, even when the working tree binds elsewhere."""
        return self.alias or self.workspace


def check_bind_path(path: str) -> None:
    if not path.isprintable() or ',' in path or '"' in path:
        raise ProjectConfigurationError(f"Cannot represent {path!r} safely in a Docker bind. Use a simple path.")


def translate(root: Path, database: Path, configured: str, slug: str) -> GitMount:
    """Map two disjoint leaves, preserving both relative paths."""
    common = Path(os.path.commonpath((root, database)))
    if common in (root, database):
        raise ProjectConfigurationError("Git metadata must be disjoint from the project for a second bind.")
    suffix = root.relative_to(common)
    anchor = Path(configured)
    alias = None
    if configured == f"/workspace/{slug}" or re.fullmatch(r"/workspace/[a-f0-9]{12}-[A-Za-z0-9._-]+", configured):
        # Keep the original name free for a symlink, including historical
        # project IDs whose digest cannot be recomputed from another clone.
        if anchor.parent != Path("/workspace") or anchor.name == "..":
            raise ProjectConfigurationError(f"Invalid workspace alias {configured!r}.")
        alias = configured
        anchor = Path("/project-layout") / anchor.name
    else:
        anchor = anchor.parents[len(suffix.parts) - 1] if len(anchor.parents) >= len(suffix.parts) else Path("/")
        if anchor == Path("/") or anchor / suffix != Path(configured):
            raise ProjectConfigurationError(
                f"Cannot preserve custom mount {configured!r}. Use /workspace/{slug} or a safe path ending in /{suffix}."
            )
    workspace, destination = anchor / suffix, anchor / database.relative_to(common)
    for path in (root, database, anchor, workspace, destination):
        check_bind_path(str(path))
    try:
        for path in (anchor, workspace, destination):
            normalize_project_mount(str(path), slug)
    except ProjectMountError as exc:
        raise ProjectConfigurationError(f"Cannot preserve {configured!r}: {exc}. Use /workspace/{slug}.") from exc
    return GitMount(str(workspace), database, str(destination), alias)


def _reject(path: Path, reason: str) -> NoReturn:
    raise ProjectConfigurationError(
        f"Cannot mount Git data for {path}: {reason}. Preserve local work and use an independent recursive clone."
    )


def _inside(root: Path, name: str) -> Path:
    check_path(name)
    current = root
    for part in name.split("/"):
        current /= part
        if current.is_symlink():
            _reject(current, "symlink in repository path")
    return current


def _relative(start: Path, raw: str, boundary: Path, leaves: tuple[Path, ...] = ()) -> Path:
    """Resolve lexically without crossing the common ancestor or unmounted siblings."""
    if not raw or raw.startswith("/") or not raw.isprintable():
        _reject(start, "expected a relative Git path")
    current = start
    for part in Path(raw).parts:
        if part == "..":
            if current == boundary:
                _reject(start, "path escapes the mount layout")
            current = current.parent
        else:
            current /= part
            if current.is_symlink():
                _reject(current, "symlink in Git metadata")
        if leaves and not any(current.is_relative_to(leaf) or leaf.is_relative_to(current) for leaf in leaves):
            _reject(start, "path traverses an unmounted sibling directory")
    return current


def _pointer(root: Path) -> str:
    marker = root / ".git"
    if marker.is_symlink() or not marker.is_file():
        _reject(root, "expected a regular .git file")
    line = marker.read_text(encoding="utf-8").rstrip("\r\n")
    if not line.startswith("gitdir: "):
        _reject(root, "invalid .git file")
    return line.removeprefix("gitdir: ")


def _database(root: Path) -> Path:
    """Prove an external leaf from its parents, independently of the pointer."""
    chain: list[Path] = []
    current = root
    while True:
        marker = current / ".git"
        if marker.is_symlink():
            _reject(current, "symlinked .git")
        if marker.is_dir():
            database = marker
            break
        raw = _pointer(current)
        # A self-contained separate Git directory needs no external bind.
        if ".." not in Path(raw).parts:
            database = _relative(current, raw, current)
            _check_pair(current, database)
            break
        chain.append(current)
        parent = next((p for p in current.parents if (p / ".git").exists() or (p / ".git").is_symlink()), None)
        if parent is None:
            _reject(current, "no enclosing superproject proves this pointer (linked worktrees are unsupported)")
        current = parent
    for child in reversed(chain):
        name = child.relative_to(current).as_posix()
        links = gitlinks(current, name)
        entry = mappings(current).get(name)
        if entry is None or not entry.url or len(links) != 1 or links[0].stage:
            _reject(child, "no unique registered gitlink in the parent index")
        expected = _inside(database, "modules/" + entry.name)
        _check_pair(child, expected)
        database, current = expected, child
    return database


def _check_pair(root: Path, database: Path, leaves: tuple[Path, ...] | None = None) -> None:
    common = Path(os.path.commonpath((root, database)))
    allowed = (root, database) if leaves is None else leaves
    if _relative(root, _pointer(root), common, allowed) != database or not database.is_dir():
        _reject(root, "gitdir does not name this submodule's database")
    paths = config_values(database / "config", "core.worktree")
    if len(paths) != 1 or _relative(database, paths[0], common, allowed) != root:
        _reject(root, "core.worktree does not point back to this checkout")


def _check_database(root: Path, database: Path) -> None:
    if not database.is_dir() or database == root or not _inside(database, "HEAD").is_file():
        _reject(root, "missing or incomplete Git directory")
    if _inside(database, "commondir").exists():
        _reject(root, "linked worktrees require a shared commondir")
    objects = _inside(database, "objects")
    if not objects.is_dir():
        _reject(root, "missing Git object store")
    alternates = _inside(objects, "info/alternates")
    if alternates.exists():
        if not alternates.is_file():
            _reject(root, "invalid object alternates")
        for line in alternates.read_text(encoding="utf-8").split("\n"):
            raw = line.removesuffix("\r")
            if raw and not raw.startswith("#"):
                if raw.startswith('"'):
                    _reject(root, "quoted object alternates are unsupported")
                other = _relative(objects, raw, database)
                if not other.is_dir() or (other / "info/alternates").exists() or (other / "info/alternates").is_symlink():
                    _reject(root, "missing or chained object alternates")


def _inspect(root: Path, configured: str, slug: str) -> GitMount | None:
    marker = root / ".git"
    if not marker.exists() and not marker.is_symlink():
        return None
    database = _database(root)
    plan = None if database.is_relative_to(root) else translate(root, database, configured, slug)
    if marker.is_file():
        _check_pair(root, database)
    seen: set[Path] = set()
    leaves = (root, database)
    pending = [(root, database)]
    while pending:
        work, store = pending.pop()
        if store in seen:
            _reject(work, "shared or cyclic Git database")
        seen.add(store)
        _check_database(work, store)
        for link in gitlinks(work):
            if link.stage:
                _reject(work / link.path, "resolve the submodule index conflict")
            child = _inside(work, link.path)
            gitfile = child / ".git"
            if gitfile.is_symlink():
                _reject(child, "symlinked .git")
            if gitfile.is_dir():
                pending.append((child, gitfile))
            elif gitfile.exists():
                raw = _pointer(child)
                target = _relative(child, raw, Path(os.path.commonpath(leaves)), leaves)
                if not (target.is_relative_to(root) or target.is_relative_to(database)):
                    _reject(child, "child Git database needs a third bind")
                _check_pair(child, target, leaves)
                pending.append((child, target))
    return plan


def inspect_project(root: Path, configured: str, slug: str) -> GitMount | None:
    """Inspect an initialized Git tree. Plain projects and contained trees need no extra bind."""
    try:
        return _inspect(root, configured, slug)
    except (OSError, UnicodeError) as exc:
        raise ProjectConfigurationError(f"Cannot inspect Git metadata under {root}: {exc}") from exc
