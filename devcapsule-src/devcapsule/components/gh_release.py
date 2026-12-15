"""GitHub CLI release coordinates shared by lock validation and discovery."""
from __future__ import annotations

import re
from typing import TypeGuard
from urllib.parse import unquote, urlsplit

__all__ = ["PLATFORMS", "is_release_version", "is_download_url"]

PLATFORMS = ("linux-amd64", "linux-arm64")
_LABEL = r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
_AUTHORITY = re.compile(rf"(?:{_LABEL}(?:\.{_LABEL})*\.?|\[[0-9a-fA-F:.]+\])(?::[0-9]+)?")


def is_release_version(value: object) -> TypeGuard[str]:
    """Accept an exact three-part version within the release reader's size limit."""
    return (
        isinstance(value, str) and len(value) < 80
        and re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", value) is not None
    )


def is_download_url(value: object) -> TypeGuard[str]:
    """Accept an absolute HTTPS file URL without credentials or ambiguous path components."""
    if not isinstance(value, str) or "?" in value or "#" in value:
        return False
    decoded = unquote(value)
    if "\\" in decoded or any(c.isspace() or not c.isprintable() for c in decoded):
        return False
    try:
        parts = urlsplit(value)
        return (
            parts.scheme == "https"
            and _AUTHORITY.fullmatch(parts.netloc) is not None
            and parts.port != 0
            and re.fullmatch(r"(?:[a-zA-Z0-9/._~!$&'()*+,;=:@-]|%[0-9a-fA-F]{2})+", parts.path) is not None
            and not parts.path.endswith("/")
            and all(part not in (".", "..") for part in unquote(parts.path).split("/"))
        )
    except ValueError:
        return False
