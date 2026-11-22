<div align="center">

# eSim Automated Tool Manager
**eSim Semester Long Internship - Autumn  2026 Submission Task 5**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-22C55E?style=for-the-badge&logo=opensourceinitiative&logoColor=white)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-10%2F10%20Passing-22C55E?style=for-the-badge&logo=pytest&logoColor=white)](tests/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](Dockerfile)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20Windows-6366F1?style=for-the-badge&logo=linux&logoColor=white)
[![CLI](https://img.shields.io/badge/CLI-Typer%20%2B%20Rich-F59E0B?style=for-the-badge&logo=gnubash&logoColor=white)](https://typer.tiangolo.com/)

> A command-line tool for [eSim](https://esim.fossee.in/) EDA platform that automates — installation, version-checking, updates and audits the external tools used with eSim (Ngspice, KiCad, Verilator) across Linux and Windows.

</div>

<div align="center">

### 📸 Interface Previews

| **Windows Dependency Check** | **Available Tools Listing** |
|:---:|:---:|
| <img src="docs/figures/WindowsDepsCheck.png" width="400" alt="Dependencies check on Windows"> | <img src="docs/figures/AvailableToolsList.png" width="400" alt="Available Tools List"> |
| **Windows CLI** | **CLI Tool Help Menu** |
| <img src="docs/figures/WindowsCLI.png" width="400" alt="Windows CLI"> | <img src="docs/figures/LinuxCLI.png" width="400" alt="CLI Help"> |
| **Dockerfile Generation** | **No Verilator on Windows** |
| <img src="docs/figures/DockerFileGenerate.png" width="400" alt="Docker File Generate"> | <img src="docs/figures/WindowsInstallVerilator.png" width="400" alt="Verilator on Windows"> |
| **Linux Dependency Check** | **Image** |
| <img src="docs/figures/NgspiceDeps.png" width="400" alt="Ngspice Dependencies"> | <img src="docs/figures/image.png" width="400" alt="image"> |
</div>


## 🚀 Task Requirements, Additional Features and Creativity

This project successfully implements most of the requirements and the optional features specified in the task description along with my creativity feature:

| Task requirement | Status | Where |
|---|---|---|
| **1. Tool Installation Management** (install, OS detection, version handling) | ✅ Implemented | `installer.py`, `package_bridge.py` (handles zip, tar, exe, and package managers) |
| **2. Update and Upgrade System** (Check for updates and update tools with minimal manual intervention) | ✅ Implemented | `updater.py` (compares registry vs installed versions) |
| **4. Dependency checker** Check/manage dependencies and provide feedback for missing/incompatible ones | ✅ Implemented | `dependency_checker.py` (version-specific checks across OS) |
| **5. User interface** (CLI, tool and version listing, action log) | ✅ Implemented | `ui/cli.py` (Typer/Rich), `ui/display.py`, `logger.py` |
| **6. Package manager integration** | ✅ apt and Chocolatey tested; Homebrew written but untested | `package_bridge.py` |
| **6. Cross-platform Support** | ✅ Additional Feature added| Supports both Linux and Windows |
| **Isolated Environments (Creativity)** Generating reproducible containerized states | ✅ Implemented |`docker_generator.py` converting registry to Docker Infrastructure-as-Code |

> See [docs/DESIGN.md](docs/DESIGN.md) for the architecture, module breakdown and design decisions.

> **Tested on:** Ubuntu (apt) and Windows. MacOS code paths exist but have not been run on those systems.
## Requirements

- Python 3.10 or newer
- Git
- **Linux:** `apt` and `sudo` access
- **Windows:** [Chocolatey](https://chocolatey.org/install), and an Administrator PowerShell for installing tools

## Setup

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
| `esim-tool generate-docker` | Experimental: write a Dockerfile from the registry |

> Installing through apt needs your sudo password. Run `sudo -v` first so the install does not pause at a hidden prompt.

### Quick demo

```bash
esim-tool list                    # three tools, none installed yet
esim-tool check-deps ngspice      # dependency table with status and resolution
sudo -v                           # Root permission needed for Download
esim-tool install ngspice         # installs through apt, then verifies
esim-tool list                    # Ngspice now shows its installed version
esim-tool verify ngspice          # prints the real ngspice banner
esim-tool install ngspice         # already installed: does nothing
esim-tool check-updates           # compares installed and registry versions
esim-tool logs --tail 20
```

## Running the tests

```bash
pytest tests/ -v
```
![Windows Tests](/docs/figures/WindowsTests.png)
![Linux Tests](/docs/figures/LinuxTests.png)

The tests mock subprocess and package-manager calls, so they install nothing and need no sudo. They cover version resolution and parsing, install and skip logic, verification, dependency version comparison (including Debian version suffixes) and update checks.

### update command test
To see the update path without waiting for a new release, temporarily raise a tool's `version` in `data/tools_registry.json`. `check-updates` then reports an update, and `update <tool>` runs the install again. Revert the edit afterwards with `git checkout data/tools_registry.json`.

## The tool registry

All tool knowledge lives in `data/tools_registry.json`. Adding a tool means simply adding one JSON entry:

```json
{
  "name": "ngspice",
  "display_name": "Ngspice",
  "version": "45.2",
  "category": "analog and mixed-signal simulator",
  "platforms": {
    "linux":   {"package_manager": "apt", "package_name": "ngspice", "fallback_url": null},
    "windows": {"package_manager": "chocolatey", "package_name": "ngspice", "fallback_url": null},
    "darwin":  {"package_manager": "homebrew", "package_name": "ngspice", "fallback_url": null}
  },
  "dependencies": ["libxaw7-dev", "libx11-dev", "libreadline-dev"],
  "min_dep_versions": {"libx11-dev": "2:1.7.0"},
  "verify_command": "ngspice --version"
}
```

> **Note on `check-deps`:** `esim-tool check-deps ngspice` keeps reporting `libxaw7-dev` and
> `libreadline-dev` as missing, even after a successful install. These are build-time
> development libraries that the registry lists for source builds. A package-manager install
> (apt) pulls in the runtime libraries it needs by itself, so Ngspice works without them.
> The checker still reports them so that a direct (source or archive) install can be blocked
> when they are absent, and for information when a package manager does the install.

## Project structure

```
.
├── data/tools_registry.json      # tool definitions
├── docs/                         # design document
    ├── DESIGN.md
    └── figures/
├── tool_manager/
│   ├── installer.py              # install, uninstall, verify, version detection
│   ├── updater.py                # update checks and updates
│   ├── dependency_checker.py     # dependency presence and version checks
│   ├── package_bridge.py         # apt / Homebrew / Chocolatey wrapper
│   ├── docker_generator.py       # experimental Dockerfile generation
│   ├── logger.py                 # console and file logging
│   └── ui/
│       ├── cli.py                # Typer commands
│       └── display.py            # Rich tables and messages
├── tests/                        # pytest suite
├── main.py                       # alternative entry point
├── requirements.txt
└── setup.py
```
## 📊 Platform Support

| Platform | Package Manager | Tools Supported | Status |
|----------|-----------------|-----------------|--------|
| **Linux** | apt | Ngspice, KiCad, Verilator | ✅ |
| **Windows** | Chocolatey | Ngspice, KiCad, Verilator | ✅ |

## Known limitations

- **Package managers cannot pin versions.** apt installs whatever the distribution ships, so the registry version is a target. An installed version at or above the target counts as satisfied, and `update` warns when the target cannot be reached.
- **MacOS are untested.** The Homebrew install paths were written but never run.
- **Direct-download installs are minimal.** Archives are extracted without checksum verification.

## Author

Prince Bhandari  
princebhandari67@gmail.com  
+91 813 585 7196