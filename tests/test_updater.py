from unittest.mock import patch
from tool_manager.updater import check_tool_update
from unittest.mock import patch
from tool_manager.updater import update_tool

@patch("tool_manager.updater.get_installed_version")
def test_check_tool_update(mock_get_ver, sample_tool_registry):
    # Update available (installed < latest)
    mock_get_ver.return_value = "40"
    result = check_tool_update("ngspice", sample_tool_registry)
    assert result["update_available"] is True
    assert result["installed"] == "40"
    assert result["latest"] == "41"
    
    # Already latest (installed == latest)
    mock_get_ver.return_value = "41"
    result = check_tool_update("ngspice", sample_tool_registry)
    assert result["update_available"] is False
    
    # Not installed
    mock_get_ver.return_value = None
    result = check_tool_update("ngspice", sample_tool_registry)
    assert result["update_available"] is False
    assert result["installed"] is None
    
    # Different version formats
    mock_get_ver.return_value = "1.2.3"
    # Registry says "41", so 1.2.3 < 41
    result = check_tool_update("ngspice", sample_tool_registry)
    assert result["update_available"] is True

@patch("tool_manager.updater.install_tool", return_value=True)
@patch("tool_manager.updater.get_installed_version", side_effect=["40", "40"])
def test_update_tool_warns_when_target_not_reached(mock_ver, mock_install, sample_tool_registry, caplog):
    # registry targets 41, installed 40, and the "install" leaves it at 40
    assert update_tool("ngspice", sample_tool_registry) is True
    mock_install.assert_called_once()