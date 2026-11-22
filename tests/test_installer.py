import pytest
import subprocess
from unittest.mock import MagicMock, patch
from tool_manager.installer import install_tool, verify_installation, get_installed_version, _resolve_version, _get_verify_command

def test_resolve_version(sample_tool_registry):
    tool = sample_tool_registry["tools"][0]
    assert _resolve_version(tool, None) == "41"
    assert _resolve_version(tool, "40") == "40"

@patch("tool_manager.installer.subprocess.run")
def test_verify_installation(mock_run, sample_tool_registry):
    # Success case
    mock_run.return_value = MagicMock(returncode=0)
    success, _ = verify_installation("ngspice", sample_tool_registry)
    assert success is True
    
    # Failure case
    mock_run.return_value = MagicMock(returncode=1)
    success, _ = verify_installation("ngspice", sample_tool_registry)
    assert success is False

@patch("tool_manager.installer.subprocess.run")
def test_get_installed_version(mock_run, sample_tool_registry):
    # Successful match
    mock_run.return_value = MagicMock(returncode=0, stdout="ngspice-41", stderr="")
    assert get_installed_version("ngspice", sample_tool_registry) == "41"
    
    # Another format
    mock_run.return_value = MagicMock(returncode=0, stdout="Version: 1.2.3-alpha", stderr="")
    assert get_installed_version("ngspice", sample_tool_registry) == "1.2.3"
    
    # No version found
    mock_run.return_value = MagicMock(returncode=0, stdout="No version info", stderr="")
    assert get_installed_version("ngspice", sample_tool_registry) is None

@patch("tool_manager.installer.verify_installation")
@patch("tool_manager.installer.get_installed_version")
@patch("tool_manager.installer.run_package_manager_install")
@patch("tool_manager.installer.detect_package_manager")
@patch("tool_manager.installer.check_dependencies")
def test_install_tool_success(mock_check_deps, mock_detect_pm, mock_pm_install,
                              mock_get_version, mock_verify, sample_tool_registry):
    mock_check_deps.return_value = {"libxaw7-dev": {"status": "ok"}}
    mock_detect_pm.return_value = "apt"
    mock_pm_install.return_value = MagicMock(returncode=0)
    mock_get_version.return_value = None          # not installed yet
    mock_verify.return_value = (True, "ngspice-41")
    with patch("platform.system", return_value="Linux"):
        assert install_tool("ngspice", sample_tool_registry) is True
        mock_pm_install.assert_called_once()
        mock_verify.assert_called_once()

@patch("tool_manager.installer.run_package_manager_install")
@patch("tool_manager.installer.get_installed_version", return_value="45.2")
@patch("tool_manager.installer.detect_package_manager", return_value="apt")
@patch("tool_manager.installer.check_dependencies", return_value={})
def test_install_skips_when_already_satisfied(mock_deps, mock_pm, mock_ver, mock_install, sample_tool_registry):
    with patch("platform.system", return_value="Linux"):
        assert install_tool("ngspice", sample_tool_registry) is True
    mock_install.assert_not_called()

def test_platform_verify_command_overrides_default(sample_tool_registry):
    tool = sample_tool_registry["tools"][0]
    tool["platforms"]["windows"]["verify_command"] = "ngspice_con --version"
    with patch("platform.system", return_value="Windows"):
        assert _get_verify_command(tool) == "ngspice_con --version"
    with patch("platform.system", return_value="Linux"):
        assert _get_verify_command(tool) == "ngspice --version"

@patch("tool_manager.installer.check_dependencies")
@patch("tool_manager.installer.detect_package_manager", return_value=None)
def test_install_fails_clearly_when_no_method(mock_pm, mock_deps, sample_tool_registry):
    tool = sample_tool_registry["tools"][0]
    tool["platforms"]["linux"] = {"package_manager": None, "package_name": None, "fallback_url": None}
    with patch("platform.system", return_value="Linux"):
        assert install_tool("ngspice", sample_tool_registry) is False
    mock_deps.assert_not_called()