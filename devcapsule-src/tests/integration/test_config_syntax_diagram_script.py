"""Integration tests of ``scripts/config_syntax_diagram.py``: the script as a process, on a directory the test builds.

The script writes two files and starts Graphviz. Each test gives it an empty
directory of its own with ``--output``, so the files of the repository are
neither read nor written. That directory is one below the test's own: the
suite points the user directories of every test there, and Graphviz keeps a
font cache in them. The test that renders needs the ``dot`` program and is
skipped where Graphviz is not installed.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "config_syntax_diagram.py"
_FILES = ("project-config-syntax.dot", "project-config-syntax.svg")


def _run(*arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(_SCRIPT), *arguments], capture_output=True, text=True, check=False)


@pytest.fixture
def output(tmp_path: Path) -> Path:
    """An empty directory for the two files."""
    directory = tmp_path / "reference"
    directory.mkdir()
    return directory


def test_check_fails_in_a_directory_without_the_files_and_writes_nothing(output: Path) -> None:
    """Precondition: an empty directory. Action: the script with --check on it.
    Postcondition: exit 1, both files named on stderr with the remedy, and the directory still empty."""
    result = _run("--check", "--output", str(output))

    assert result.returncode == 1
    assert all(name in result.stderr for name in _FILES)
    assert "commit both files" in result.stderr
    assert list(output.iterdir()) == []


def test_a_missing_graphviz_is_reported_and_nothing_is_written(output: Path) -> None:
    """Precondition: an empty directory, and a 'dot' program that does not exist. Action: the script.
    Postcondition: exit 1, Graphviz named on stderr, and the directory still empty."""
    result = _run("--output", str(output), "--dot", str(output / "no-such-program"))

    assert result.returncode == 1
    assert "Graphviz" in result.stderr
    assert list(output.iterdir()) == []


def test_a_graphviz_that_fails_is_reported_and_the_check_then_names_the_image(output: Path, tmp_path: Path) -> None:
    """Precondition: an empty directory, and a 'dot' program that exits 3 without writing. Action: the script,
    then the script with --check. Postcondition: exit 1 with the status on stderr, and the check names the image
    and not the source."""
    failing = tmp_path / "failing-dot"
    failing.write_text("#!/bin/sh\nexit 3\n", encoding="utf-8")
    failing.chmod(0o755)

    result = _run("--output", str(output), "--dot", str(failing))

    assert result.returncode == 1
    assert "exit status 3" in result.stderr
    checked = _run("--check", "--output", str(output))
    assert checked.returncode == 1
    assert _FILES[1] in checked.stderr and f"{_FILES[0]} is not" not in checked.stderr


@pytest.mark.skipif(shutil.which("dot") is None, reason="Graphviz is not installed")
def test_the_files_the_script_renders_pass_its_own_check(output: Path) -> None:
    """Precondition: an empty directory and Graphviz. Action: the script, then the script with --check.
    Postcondition: both files exist, the image is SVG, and the check finds them current: Graphviz copied the
    source's fingerprint into the image."""
    rendered = _run("--output", str(output))

    assert rendered.returncode == 0, rendered.stderr
    assert sorted(path.name for path in output.iterdir()) == sorted(_FILES)
    assert "<svg" in (output / _FILES[1]).read_text(encoding="utf-8")
    checked = _run("--check", "--output", str(output))
    assert checked.returncode == 0, checked.stderr
