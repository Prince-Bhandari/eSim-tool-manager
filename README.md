<div align="center">

# eSim Automated Tool Manager

**eSim Semester Long Internship - Autumn 2026, Submission Task 5**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/Tests-pytest-22C55E?style=for-the-badge&logo=pytest&logoColor=white)](tests/)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20Windows-6366F1?style=for-the-badge&logo=linux&logoColor=white)
[![DockerFile](https://img.shields.io/badge/DockerFile-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](Dockerfile)
[![CLI](https://img.shields.io/badge/CLI-Typer%20%2B%20Rich-F59E0B?style=for-the-badge&logo=gnubash&logoColor=white)](https://typer.tiangolo.com/)

> A command-line tool that installs, version-checks, updates and audits the external tools used with [eSim](https://esim.fossee.in/) (Ngspice, KiCad, Verilator) on Linux and Windows.  
## Demo video : https://youtu.be/U9nJ30l7RLE

</div>

eSim depends on external tools such as Ngspice and KiCad. Installing them by hand, keeping them current and checking that their dependencies are present is tedious and error-prone. This tool handles all of it from one place, driven by a single JSON registry.

<div align="center">

| **Available tools (Linux)** | **Dependency check (Linux)** |
|:---:|:---:|
| <img src="docs/figures/AvailableToolsList.png" width="400" alt="Available tools list"> | <img src="docs/figures/NgspiceDeps.png" width="400" alt="Ngspice dependency check on Linux"> |
| **CLI on Windows** | **Dependency check (Windows)** |
| <img src="docs/figures/WindowsCLI.png" width="400" alt="CLI on Windows"> | <img src="docs/figures/WindowsDepsCheck.png" width="400" alt="Dependency check on Windows"> |
| **Dockerfile generation** | **Clear failure when no install method exists** |
| <img src="docs/figures/DockerFileGenerate.png" width="400" alt="Dockerfile generation"> | <img src="docs/figures/WindowsInstallVerilator.png" width="400" alt="Verilator has no Windows install method"> |

</div>

## Requirements covered

I managed to implement four requirements, plus the optional features and one extra.

| Task requirement | Status | Where |
|---|---|---|
| **1. Tool installation management** (install, OS detection, version handling) | ✅ Implemented | `installer.py`, `package_bridge.py` |
| **2. Update and upgrade system** | ✅ Implemented | `updater.py` |
| **4. Dependency checker** | ✅ Implemented | `dependency_checker.py` |
| **5. User interface** (CLI, tool and version listing, action log) | ✅ Implemented | `ui/cli.py`, `ui/display.py`, `logger.py` |
| **6. Package manager integration and cross-platform support** | ✅ apt (Linux) and Chocolatey (Windows) | `package_bridge.py` |
| **Extra: reproducible environments** | ✅ Dockerfile generated from the registry | `docker_generator.py` |

## Setup

**Requirements:** Python 3.10 or newer, Git, and either Linux with `apt` and `sudo` access or Windows with [Chocolatey](https://chocolatey.org/install) and an Administrator PowerShell for installing tools.

**1. Get the code**
```bash
git clone https://github.com/Prince-Bhandari/eSim-tool-manager.git
cd eSim-tool-manager
```

**2. Create and activate a virtual environment**

Linux / macOS:
```bash
python3 -m venv venv
source venv/bin/activate
```

Windows (PowerShell):
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```
> If PowerShell says "running scripts is disabled", run
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again.

**3. Install and check**
```bash
pip install -r requirements.txt
pip install -e .
esim-tool --help
```

> If `esim-tool` is not found, run `python3 main.py --help` instead (`python main.py --help` on Windows).
> `python3 main.py <command>` runs the same CLI as `esim-tool <command>`.
>
> Installing tools needs permission: run `sudo -v` first on Linux, or use an Administrator PowerShell on Windows.

## Usage

![esim-tool commands](docs/figures/ESimToolSyntax.svg)

<img src="docs/figures/LinuxCLI.png" width="700" alt="esim-tool --help output">

| Command | Description |
|---|---|
| `esim-tool list` | Show every tool with its installed version, target version and status |
| `esim-tool install <tool>` | Install a tool (`--version X` to request a version, `--force` to reinstall) |
| `esim-tool install-all` | Install every tool in the registry |
| `esim-tool uninstall <tool>` | Remove a tool |
| `esim-tool verify <tool>` | Run the tool's version command and show its output |
| `esim-tool check-updates` | Compare installed versions with the registry |
| `esim-tool update [tool]` | Update one tool, or all tools when no name is given |
| `esim-tool check-deps [tool]` | Check dependencies and their minimum versions |
| `esim-tool logs --tail 20` | Show the last N lines of the action log |
| `esim-tool generate-docker` | Write a Dockerfile that installs the registry's Linux tools |

### Quick demo

```bash
esim-tool list                    # three tools, none installed yet
esim-tool check-deps ngspice      # dependency table with status and resolution
sudo -v                           # Linux: cache sudo so the install does not pause at a hidden prompt
esim-tool install ngspice         # installs through the package manager, then verifies
esim-tool list                    # Ngspice now shows its installed version
esim-tool verify ngspice          # prints the real ngspice banner
esim-tool install ngspice         # already installed: does nothing
esim-tool check-updates           # compares installed and registry versions
esim-tool logs --tail 20          # shows what happened
```

To see the update path without waiting for a new release, temporarily raise a tool's `version` in `data/tools_registry.json`. `check-updates` then reports an update, and `update <tool>` runs the install again. Undo the edit with `git checkout data/tools_registry.json`.

### Windows notes

- Run installs from an **Administrator** PowerShell; Chocolatey requires it.
- Verilator has no Windows install method in the registry, so `install verilator` reports that and stops.

## Running the tests

```bash
pytest tests/ -v
```

<img src="docs/figures/LinuxTests.png" width="620" alt="Tests on Linux">  
<img src="docs/figures/WindowsTests.png" width="620" alt="Tests on Windows">

The tests mock subprocess and package-manager calls, so they install nothing and need no sudo. They cover version resolution and parsing, install and skip logic, verification, dependency checks (including Debian version suffixes and Windows tools), update checks and Dockerfile generation.

## See [docs/DESIGN.md](docs/DESIGN.md) for the architecture, module breakdown and design decisions.

## Author

Prince Bhandari  
princebhandari67@gmail.com  
+91 813 585 7196
