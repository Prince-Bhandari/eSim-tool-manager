import re
import shutil
import subprocess
import platform
from packaging.version import parse
from .logger import get_logger
from .package_bridge import detect_package_manager

logger = get_logger(__name__)

# Marker returned when a dependency does not exist on the current platform
# (for example Debian "-dev" packages on Windows).
NOT_APPLICABLE = "not-applicable"

# On Windows only command-line tools can be checked, by running their version command.
WINDOWS_TOOL_COMMANDS = {
    "python3": ["python", "--version"],
    "cmake": ["cmake", "--version"],
    "gcc": ["gcc", "--version"],
    "g++": ["g++", "--version"],
}


def check_dependencies(tool_name: str, registry: dict) -> dict[str, dict]:
    """
    Returns per-dependency status dict:
    {
      "libxaw7-dev": {
        "installed": True,
        "installed_version": "2:1.0.14",
        "required_min_version": "2:1.0.13",
        "compatible": True,
        "status": "ok"           # "ok" | "missing" | "incompatible"
      }
    }

    A dependency that does not exist on this platform (for example a Debian
    "-dev" package on Windows) is reported with installed_version "n/a" and
    status "ok", because nothing needs to be installed for it.
    """
    tool_entry = next((t for t in registry["tools"] if t["name"] == tool_name), None)
    if not tool_entry:
        logger.error(f"Tool {tool_name} not found in registry")
        return {}

    dependencies = tool_entry.get("dependencies", [])
    min_dep_versions = tool_entry.get("min_dep_versions", {})
    pm = detect_package_manager()

    results = {}
    for dep in dependencies:
        installed_version = _get_dep_installed_version(dep, platform.system(), pm)
        required_min_version = min_dep_versions.get(dep)

        if installed_version == NOT_APPLICABLE:
            results[dep] = {
                "installed": False,
                "installed_version": "n/a",
                "required_min_version": required_min_version,
                "compatible": True,
                "status": "ok",
            }
            continue

        installed = installed_version is not None
        compatible = True
        status = "ok"

        if not installed:
            status = "missing"
            compatible = False
        elif required_min_version and not _is_version_compatible(installed_version, required_min_version):
            status = "incompatible"
            compatible = False

        results[dep] = {
            "installed": installed,
            "installed_version": installed_version,
            "required_min_version": required_min_version,
            "compatible": compatible,
            "status": status,
        }

    return results


def _check_windows_tool_version(tool_name: str) -> str | None:
    """Returns the version of a command-line tool on Windows, or None if it is not available."""
    command = WINDOWS_TOOL_COMMANDS.get(tool_name)
    if not command or shutil.which(command[0]) is None:
        return None

    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=15)
    except Exception as e:
        logger.debug(f"Could not run {' '.join(command)}: {e}")
        return None

    if result.returncode != 0:
        return None

    match = re.search(r"(\d+\.\d+(?:\.\d+)?)", result.stdout + result.stderr)
    return match.group(1) if match else None


def _get_dep_installed_version(dep_name: str, system: str, pm: str | None) -> str | None:
    """
    Linux: dpkg-query; macOS: brew list; Windows: the tool's own version command.
    Returns None when the dependency is missing, or NOT_APPLICABLE when it does
    not exist on this platform.
    """
    if system == "Windows":
        if dep_name not in WINDOWS_TOOL_COMMANDS:
            return NOT_APPLICABLE
        return _check_windows_tool_version(dep_name)

    if not pm:
        return None

    try:
        if system == "Linux":
            result = subprocess.run(["dpkg-query", "-W", "-f=${Version}", dep_name], capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout.strip()
        elif system == "Darwin":
            result = subprocess.run(["brew", "list", "--versions", dep_name], capture_output=True, text=True)
            if result.stdout:
                parts = result.stdout.split()
                if len(parts) >= 2:
                    return parts[1]
    except Exception as e:
        logger.error(f"Error getting version for dependency {dep_name}: {e}")

    return None


def _normalize_version(version: str) -> str:
    """Strip Debian epoch and revision: '2:1.8.13-1ubuntu0.1' -> '1.8.13'."""
    match = re.match(r"^(?:\d+:)?(\d+(?:\.\d+)*)", version.strip())
    if not match:
        raise ValueError(f"Unparseable version: {version}")
    return match.group(1)


def _is_version_compatible(installed_ver: str, required_min_ver: str) -> bool:
    """Compares versions after stripping Debian epoch/revision suffixes."""
    try:
        return parse(_normalize_version(installed_ver)) >= parse(_normalize_version(required_min_ver))
    except Exception as e:
        logger.error(f"Error comparing versions {installed_ver} and {required_min_ver}: {e}")
        return False


def check_all_dependencies(registry: dict) -> dict[str, dict]:
    """Runs check_dependencies() for every tool in the registry."""
    all_results = {}
    for tool in registry["tools"]:
        all_results[tool["name"]] = check_dependencies(tool["name"], registry)
    return all_results


def get_problem_dependencies(tool_name: str, registry: dict) -> list[dict]:
    """Returns only deps where status is "missing" OR "incompatible"."""
    results = check_dependencies(tool_name, registry)
    problems = []
    for dep, status in results.items():
        if status["status"] != "ok":
            problems.append({"name": dep, **status})
    return problems