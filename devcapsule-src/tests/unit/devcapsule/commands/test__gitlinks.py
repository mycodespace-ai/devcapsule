"""The prompt never needs a remote lookup to propose a repository URL."""
import pytest

from devcapsule.commands._gitlinks import suggest_url, portable_url


@pytest.mark.parametrize("origin", ["git@github.com:org/repo.git", "ssh://git@github.com/org/repo.git",
                                    "https://github.com/org/repo.git"])
def test_github_suggestion(origin: str) -> None:
    """A GitHub SSH origin can suggest an editable HTTPS spelling."""
    assert suggest_url(origin) == "https://github.com/org/repo.git"


@pytest.mark.parametrize("value", ["https://secret@host/repo", "file:///tmp/x", "ext::cmd", "../other",
                                   "https://host/r?t=secret", "git@github.com:org/../name", "a\nb"])
def test_private_input(value: str) -> None:
    """Never suggest an origin that carries credentials, commands or local paths."""
    assert suggest_url(value) == ""


@pytest.mark.parametrize("url", ["-x", "https://user:token@host/x", "/home/me", "ssh://git@other.host/path"])
def test_bad_repair(url: str) -> None:
    """Refuse an unshareable URL even if supplied manually."""
    assert not portable_url(url)
