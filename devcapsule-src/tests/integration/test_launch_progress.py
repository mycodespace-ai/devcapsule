"""The launch progress reporter uses a real waiting thread and diagnostic stream."""

from contextlib import redirect_stderr
from io import StringIO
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
