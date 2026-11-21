import pytest
import json
from pathlib import Path

@pytest.fixture
def sample_tool_registry():
    return {
        "tools": [{
            "name": "ngspice",
            "display_name": "Ngspice",
            "version": "41",
            "platforms": {
                "linux": {"package_manager": "apt", "package_name": "ngspice", "fallback_url": None},
                "windows": {"package_manager": "chocolatey", "package_name": "ngspice", "fallback_url": None}
            },
            "dependencies": ["libxaw7-dev"],
            "min_dep_versions": {"libxaw7-dev": "2:1.0.13"},
            "verify_command": "ngspice --version",
            "config_paths": {"linux": "~/.ngspice/", "windows": "%APPDATA%\\ngspice\\"},
            "env_vars": {"NGSPICE_HOME": "/usr/share/ngspice"}
        }]
    }