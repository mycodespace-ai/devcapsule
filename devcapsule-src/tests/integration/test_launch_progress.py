"""The launch progress reporter uses a real waiting thread and diagnostic stream."""

from contextlib import redirect_stderr
from io import StringIO
import json
from pathlib import Path
import threading

import pytest

from devcapsule.launch.command_output import launch_progress

pytestmark = pytest.mark.integration


def test_progress_repeats_the_current_operation_and_stops_on_failure(capsys: pytest.CaptureFixture[str]) -> None:
    """A blocked operation stays visible on stderr and a failed launch leaves no reporter running."""
    repeated = threading.Event()

    class Diagnostics(StringIO):
        def flush(self) -> None:
            super().flush()
            if "elapsed] Building image" in self.getvalue():
                repeated.set()

    diagnostics = Diagnostics()
    with redirect_stderr(diagnostics), pytest.raises(RuntimeError, match="build failed"):
        with launch_progress(interval=0.01) as report:
            report("Downloading")
            report("Building image")
            assert repeated.wait(timeout=3)
            raise RuntimeError("build failed")
    assert diagnostics.getvalue().startswith("Downloading\nBuilding image\n")
    assert not any(t.name == "devcapsule-launch-progress" for t in threading.enumerate())
    assert capsys.readouterr().out == ""


def test_launcher_reuses_the_preparation_manifest_and_log(tmp_path: Path) -> None:
    """The attached session keeps the original ID, start time and launcher log across the handoff."""
    from devcapsule import logs
    from devcapsule.launch.pycharm import DockerMode, PycharmRunOptions, build_run_config
    from devcapsule.launch.pycharm._launcher import begin_session_logs, end_session_logs
    from devcapsule.launch.session_logs import preparation_log, session_logs_root
    from devcapsule.platforms import Platform

    project = tmp_path / "project"
    project.mkdir()
    env = {"HOME": str(tmp_path / "home"), "DEVCAPSULE_CONFIG_HOME": str(tmp_path / "config"),
           "DISPLAY": ":1", "PYCHARM_GIT_IDENTITY_FROM_HOST": "0"}
    mount = "/workspace/project"
    try:
        with preparation_log(project, mount, "pycharm", env) as attempt:
            assert attempt is not None
            directory = session_logs_root(project, env) / attempt.session_id
            manifest = directory / "session.json"
            initial = json.loads(manifest.read_text())
            with launch_progress() as report:
                report("Downloading package")
            config = build_run_config(PycharmRunOptions(
                project=project, project_mount=mount, capsule_platform=Platform.LINUX_AMD64,
                network_mode="bridge", docker_mode=DockerMode.none, preparation=attempt,
            ), env)
            assert config.session_log_directory == directory
            begin_session_logs(config, env)
            attempt.attached = True
            end_session_logs(config, 0)
        final = json.loads(manifest.read_text())
        assert initial["session"] == final["session"] == config.session_id
        assert initial["started-at"] == final["started-at"]
        assert final["container"] == config.name and final["exit-code"] == 0
        assert "phase" not in final
        record = (directory / "devcapsule-launcher.log").read_text()
        assert record.index("Downloading package") < record.index(f"session {config.session_id} start")
    finally:
        logs.reset()
