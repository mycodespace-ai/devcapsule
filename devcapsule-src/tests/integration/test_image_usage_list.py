"""Run the images list command with a private home and a two-image Docker inventory."""

from pathlib import Path
import subprocess
import sys

import pytest

pytestmark = pytest.mark.integration


@pytest.mark.parametrize("damaged", [False, True])
def test_images_list_dates_use_full_ids_and_survive_damage(tmp_path: Path, damaged: bool) -> None:
    """Only the recorded ID has a date. An unreadable record warns without hiding either row."""
    first = "sha256:" + "a" * 64
    second = first[:-1] + "b"
    docker = tmp_path / "docker"
    docker.write_text(f"""#!/bin/sh
case "$1 $2" in
  'image list'|'image ls') printf '%s\\n' '{first}' '{second}' ;;
  'image inspect')
    printf '[{{"Id":"%s","RepoTags":["%s"],"Config":{{"Labels":{{"devcapsule.image.managed":"true"}}}},"Size":1}}]' "$3" "$3" ;;
  *) exit 1 ;;
esac
""", encoding="utf-8")
    docker.chmod(0o700)
    path = tmp_path / "state/images/usage.toml"
    path.parent.mkdir(parents=True)
    data = b"\xff" if damaged else f'''version = 1
adopted = true
[images."{first}"]
name = "old"
component = "editor"
first-recorded = 0
last-used = 86400
checkouts = []
'''.encode()
    path.write_bytes(data)
    env = {"HOME": str(tmp_path), "PATH": str(tmp_path), "DEVCAPSULE_CONFIG_HOME": str(tmp_path)}

    result = subprocess.run([sys.executable, "-m", "devcapsule", "images", "list"], cwd=tmp_path,
                            env=env, text=True, capture_output=True, check=True)

    header, *rows = result.stdout.splitlines()
    assert "LAST-USED" in header
    assert len(rows) == 2
    assert all("aaaaaaaaaaaa" in row.split() for row in rows)
    assert ("unreadable" in result.stderr) == damaged
    column = header.index("LAST-USED")
    assert [row[column:].split()[0] for row in rows] == ["-" if damaged else "1970-01-02", "-"]
    assert path.read_bytes() == data
