"""Pure relative-path validation for untrusted Git index paths and submodule names."""
import pytest

from devcapsule.configuration.file_formats import ProjectConfigurationError
from devcapsule.git_metadata import check_path


@pytest.mark.parametrize("path", ["website", "vendor/Robot.Code", "engineering-docs/archive", "with space/sub"])
def test_safe_relative_path_accepted(path: str) -> None:
    """Normalized relative paths and multi-component submodule names are accepted."""
    check_path(path)


@pytest.mark.parametrize("path", ["", "/", "/abs", "trailing/", "a//b", ".", "..", "./a", "a/./b", "../a", "a/../b", "a\nb", "a\x00b"])
def test_unsafe_relative_path_refused(path: str) -> None:
    """Empty segments, leading or trailing slashes, dot segments and control characters are refused."""
    with pytest.raises(ProjectConfigurationError, match="Unsafe Git path"):
        check_path(path)
