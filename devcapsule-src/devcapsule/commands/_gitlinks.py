"""Optional, launch-only migration of unregistered pins owned by this project."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from typing import TextIO

from devcapsule.configuration.file_formats import ProjectConfigurationError
from devcapsule.configuration.rawlinks import TextEdit, acknowledged, read_regular, remember, sidecar
from devcapsule.git_metadata import Gitlink, Mapping, git, gitlinks, mappings

__all__ = ["Dialogue", "offer_gitlink_migration", "suggest_url", "portable_url"]


@dataclass(frozen=True)
class Dialogue:
    source: TextIO
    out: TextIO
    interactive: bool

    def ask(self, prompt: str) -> str | None:
        print(prompt, end=" ", file=self.out, flush=True)
        line = self.source.readline()
        return line.strip() if line else None


# A conservative portable subset. No userinfo, local paths, query tokens or helpers.
_HTTPS = re.compile(r"https://[A-Za-z0-9][A-Za-z0-9.-]*(?:/[A-Za-z0-9_~-][A-Za-z0-9._~-]*)+")
_SSH = re.compile(r"(?:git@github\.com:|ssh://git@github\.com/)([A-Za-z0-9_-]+/[A-Za-z0-9_-][A-Za-z0-9_.-]*)")


def portable_url(value: str) -> bool:
    return bool(_HTTPS.fullmatch(value) or _SSH.fullmatch(value))


def suggest_url(origin: str) -> str:
    match = _SSH.fullmatch(origin)
    if match:
        candidate = "https://github.com/" + match[1]
        return candidate if _HTTPS.fullmatch(candidate) else ""
    return origin if _HTTPS.fullmatch(origin) else ""


def _suggestion(root: Path, link: Gitlink) -> str:
    child = root / link.path
    if not (child / ".git").exists() or child.resolve() != child:
        return ""
    # No URL rewrites, inherited parent origin or network probes.
    return suggest_url(git(child, "config", "--local", "--no-includes", "--get",
                           "remote.origin.url", missing=True).removesuffix("\n"))


def _unchanged(root: Path, link: Gitlink) -> None:
    if gitlinks(root, link.path) != (link,) or link.stage or git(
        root, "diff", "--cached", "--no-ext-diff", "--no-textconv", "--name-only",
        "--ignore-submodules=none", "-z", "--", link.path,
    ):
        raise ProjectConfigurationError(f"Resolve staged or changed pin {link.path} before repairing.")


def _mapping_edit(root: Path, link: Gitlink, entry: Mapping | None, url: str, approved: str | None) -> TextEdit:
    if not portable_url(url):
        raise ProjectConfigurationError("Use a portable HTTPS or GitHub SSH URL without credentials.")
    path = root / ".gitmodules"
    before = read_regular(path)
    if git(root, "diff", "--cached", "--no-ext-diff", "--no-textconv", "--name-only", "-z", "--", ".gitmodules"):
        raise ProjectConfigurationError("Review staged changes to .gitmodules before repairing.")
    if approved is None:
        if git(root, "status", "--porcelain", "--untracked-files=all", "--ignored", "--", ".gitmodules"):
            raise ProjectConfigurationError("Review local changes to .gitmodules before repairing.")
    elif approved != before:
        raise ProjectConfigurationError(".gitmodules changed after the previous repair.")
    registrations = mappings(root)
    if registrations.get(link.path) != entry:
        raise ProjectConfigurationError("Registration changed during review.")
    name = entry.name if entry else link.path
    if not entry and any(other.name == name for other in registrations.values()):
        raise ProjectConfigurationError("Submodule name already in use. Review .gitmodules manually.")
    with TemporaryDirectory() as tmp:
        directory = Path(tmp)
        candidate = directory / ".gitmodules"
        candidate.write_bytes(before.encode())
        if not entry:
            git(directory, "config", "--file", str(candidate), f"submodule.{name}.path", link.path)
        git(directory, "config", "--file", str(candidate), f"submodule.{name}.url", url)
        expected = {**registrations, link.path: Mapping(name, link.path, url)}
        if mappings(directory) != expected:
            raise ProjectConfigurationError("Cannot preserve existing registrations.")
        return TextEdit(path, before, read_regular(candidate), 0o644)


def _confirm(dialogue: Dialogue, edit: TextEdit) -> bool:
    # Only new lines are shown. Existing URLs and manifest values may be private.
    import difflib
    print(f"Review changes to {edit.path.name}", file=dialogue.out)
    for line in difflib.unified_diff(edit.before.splitlines(), edit.after.splitlines(), n=0, lineterm=""):
        if line.startswith(("+", "-")) and not line.startswith(("+++", "---")):
            print(line if line.expandtabs().isprintable() else repr(line), file=dialogue.out)
    return (dialogue.ask("Apply this change? [y/N]") or "").lower() in {"y", "yes"}


def _choice(dialogue: Dialogue, link: Gitlink, remaining: int) -> str:
    print(f"{link.path} is pinned at {link.pin[:12]}. Git has no URL to fetch it on a fresh clone.", file=dialogue.out)
    print("1 Review a repair   2 Keep in my checkout   3 Keep for this project\n"
          "4 Decide later      5 Cancel launch", file=dialogue.out)
    if remaining > 1:
        print(f"6 Defer all {remaining} remaining gitlinks", file=dialogue.out)
    while True:
        response = dialogue.ask("Choice [4]:")
        if response is None:
            return "6"
        if response in ("", "1", "2", "3", "4", "5") or (remaining > 1 and response == "6"):
            return response or "4"
        print("Choose a listed number.", file=dialogue.out)


def _offer(root: Path, checkout: Path, dialogue: Dialogue) -> bool:
    if not (root / ".git").exists():
        return True
    links = gitlinks(root)
    if not links:
        return True
    manifest = root / ".devcapsule/devcapsule.toml"
    local = sidecar(checkout)
    known = acknowledged(local) | acknowledged(manifest)
    registered = mappings(root)
    pending = []
    for link in links:
        entry = registered.get(link.path)
        if entry and entry.url:
            continue
        if entry or link.path not in known:
            pending.append((link, entry))
    approved = None
    for index, (link, entry) in enumerate(pending):
        if not dialogue.interactive:
            print(f"Warning: {link.path} has no Git clone URL. Review it in interactive 'devcapsule project run'.",
                  file=dialogue.out)
            continue
        choice = _choice(dialogue, link, len(pending) - index)
        if choice == "5":
            return False
        if choice == "6":
            break
        if choice == "4":
            continue
        if choice == "1":
            candidate = _suggestion(root, link)
            print("Confirm visibility and ownership before sharing a URL. No remote has been contacted.", file=dialogue.out)
            value = dialogue.ask(f"Repository URL [{candidate}]:" if candidate else "Repository URL:")
            if value is None or not (value or candidate):
                continue
            _unchanged(root, link)
            edit = _mapping_edit(root, link, entry, value or candidate, approved)
            if _confirm(dialogue, edit):
                _unchanged(root, link)
                if _mapping_edit(root, link, entry, value or candidate, approved) != edit:
                    raise ProjectConfigurationError(".gitmodules changed during review.")
                edit.apply()
                approved = edit.after
                print(f"Restored the mapping for {link.path}. Review and commit .gitmodules.", file=dialogue.out)
        elif entry:
            print("A registered path lacks its URL. Repair it or defer.", file=dialogue.out)
        else:
            shared = choice == "3"
            reason = dialogue.ask("Reason:" if shared else "Reason [managed separately]:")
            if reason is None:
                continue
            edit = remember(manifest if shared else local, link.path,
                            reason if shared else reason or "managed separately", shared=shared)
            if not shared or _confirm(dialogue, edit):
                edit.apply()
                if link.path not in acknowledged(edit.path):
                    raise ProjectConfigurationError(f"Could not reload the explanation in {edit.path}.")
                print(f"Recorded {link.path} in {edit.path.name}.", file=dialogue.out)
    return True


def offer_gitlink_migration(root: Path, checkout: Path, dialogue: Dialogue) -> bool:
    """Only an explicit cancellation stops a launch. Refused edits remain pending."""
    try:
        return _offer(root, checkout, dialogue)
    except (OSError, ValueError, ProjectConfigurationError) as exc:
        print(f"Gitlink migration deferred: {exc}", file=dialogue.out)
        return True
