from unittest.mock import patch

from tool_manager import dependency_checker as dc


def _registry(deps, minimums=None):
    return {"tools": [{"name": "demo", "dependencies": deps, "min_dep_versions": minimums or {}}]}


@patch("tool_manager.dependency_checker.detect_package_manager", return_value=None)
@patch("tool_manager.dependency_checker.platform.system", return_value="Windows")
def test_linux_libraries_are_not_applicable_on_windows(mock_system, mock_pm):
    result = dc.check_dependencies("demo", _registry(["libx11-dev"], {"libx11-dev": "2:1.7.0"}))
    assert result["libx11-dev"]["status"] == "ok"
    assert result["libx11-dev"]["installed_version"] == "n/a"
    assert result["libx11-dev"]["installed"] is False


@patch("tool_manager.dependency_checker._check_windows_tool_version", return_value="3.15.2")
@patch("tool_manager.dependency_checker.detect_package_manager", return_value=None)
@patch("tool_manager.dependency_checker.platform.system", return_value="Windows")
def test_windows_tool_found_and_compatible(mock_system, mock_pm, mock_version):
    result = dc.check_dependencies("demo", _registry(["python3"], {"python3": "3.8.0"}))
    assert result["python3"]["status"] == "ok"
    assert result["python3"]["installed_version"] == "3.15.2"


@patch("tool_manager.dependency_checker._check_windows_tool_version", return_value=None)
@patch("tool_manager.dependency_checker.detect_package_manager", return_value=None)
@patch("tool_manager.dependency_checker.platform.system", return_value="Windows")
def test_windows_tool_missing(mock_system, mock_pm, mock_version):
    result = dc.check_dependencies("demo", _registry(["g++"], {"g++": "9.0.0"}))
    assert result["g++"]["status"] == "missing"
    assert result["g++"]["installed"] is False


@patch("tool_manager.dependency_checker._check_windows_tool_version", return_value="3.7.0")
@patch("tool_manager.dependency_checker.detect_package_manager", return_value=None)
@patch("tool_manager.dependency_checker.platform.system", return_value="Windows")
def test_windows_tool_too_old(mock_system, mock_pm, mock_version):
    result = dc.check_dependencies("demo", _registry(["python3"], {"python3": "3.8.0"}))
    assert result["python3"]["status"] == "incompatible"
