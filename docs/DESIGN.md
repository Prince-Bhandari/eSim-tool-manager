# eSim Automated Tool Manager: Design Document

Author: Prince Bhandari  
Task: eSim Semester Long Internship, Autumn 2026, Submission Task 5

## 1. Purpose and scope

eSim depends on external tools such as Ngspice and KiCad. Installing them by hand, keeping them current and checking that their dependencies are present is tedious and error-prone. The Automated Tool Manager is a Python command-line program that handles this from one place.

## 2. Project structure

```
.
├── data/tools_registry.json      # tool definitions
├── docs/                        
│    ├──figures/                  # contains screenshots
│    └── DESIGN.md                # Design documentation
├── tests/                        # pytest suite
├── tool_manager/
│   ├── __init__.py
│   ├── dependency_checker.py     # dependency presence and version checks
│   ├── docker_generator.py       # Dockerfile generation
│   ├── installer.py              # install, uninstall, verify, version detection
│   ├── logger.py                 # console and file logging
│   ├── package_bridge.py         # apt / Homebrew / Chocolatey wrapper
│   ├── updater.py                # update checks and updates
│   └── ui/
│       ├── __init__.py           
│       ├── cli.py                # Typer commands
│       └── display.py            # Rich tables and messages
├── main.py                       # alternative entry point
├── README.md                     # Documentation
├── requirements.txt
└── setup.py
```

## 3. Platform support

| Platform | Package manager | Tools in the registry | Status |
|----------|-----------------|-----------------------|--------|
| **Linux** | apt | Ngspice, KiCad, Verilator | ✅ Tested on Ubuntu |
| **Windows** | Chocolatey | Ngspice, KiCad (Verilator has no Windows install method) | ✅ Tested |
| **macOS** | Homebrew | Ngspice, KiCad, Verilator | ⚠️ Implemented, not tested |

## 4. Architecture and design

### Overview

```mermaid
graph TD
    CLI["ui/cli.py (Typer)"] --> DISP["ui/display.py (Rich tables)"]
    CLI --> INS[installer.py]
    CLI --> UPD[updater.py]
    CLI --> DEP[dependency_checker.py]
    CLI --> DCK[docker_generator.py]
    UPD --> INS
    INS --> DEP
    INS --> PKG[package_bridge.py]
    DEP --> PKG
    INS --> LOG[logger.py]
    UPD --> LOG
    DEP --> LOG
    INS --> REG[(data/tools_registry.json)]
    UPD --> REG
    DEP --> REG
    DCK --> REG
    LOG --> LOGFILE[(log file)]
```

The design has three layers:

1. **Interface layer** (`ui/`): parses commands, shows progress and tables. It holds no business logic.
2. **Logic layer** (`installer`, `updater`, `dependency_checker`): decides what to do and in what order.
3. **System layer** (`package_bridge`): the only module that talks to apt or Chocolatey (and Homebrew). Everything else is platform-neutral.

### Modules

| Module | Responsibility | Key functions |
|--------|----------------|---------------|
| `ui/cli.py` | Command definitions and routing | `install`, `install_all`, `uninstall`, `update`, `check_updates`, `list_tools`, `verify`, `check_deps`, `logs`, `generate_docker` |
| `ui/display.py` | Rich tables, status messages, log tail | `print_tools_table`, `print_update_summary`, `print_dependency_table`, `print_log_tail` |
| `installer.py` | Install, uninstall and verify a tool; detect its installed version | `install_tool`, `uninstall_tool`, `verify_installation`, `get_installed_version` |
| `updater.py` | Compare installed and registry versions; update tools | `check_tool_update`, `check_all_updates`, `update_tool`, `update_all_tools` |
| `dependency_checker.py` | Check each dependency's presence and minimum version | `check_dependencies`, `check_all_dependencies` |
| `package_bridge.py` | Detect the OS package manager and run its install command | `detect_package_manager`, `run_package_manager_install` |
| `logger.py` | Logging to console and to a file | `get_logger` |
| `docker_generator.py` | Turn the registry into a Dockerfile | `generate_dockerfile` |

### Install flow

```mermaid
sequenceDiagram
    participant U as User
    participant C as cli.py
    participant I as installer.py
    participant D as dependency_checker.py
    participant P as package_bridge.py
    U->>C: install ngspice
    C->>I: install_tool("ngspice", registry)
    I->>P: detect_package_manager()
    I->>D: check_dependencies()
    D-->>I: per-dependency status
    I->>I: get_installed_version()
    alt already satisfied
        I-->>C: True (nothing to do)
    else needs install
        I->>P: run_package_manager_install(pm, "ngspice")
        P-->>I: result
        I->>I: verify_installation()
        I-->>C: True / False
    end
    C-->>U: success or error message
```

**Update flow.** `update_tool` compares the registry version with the version read from the installed tool, using `packaging.version`. If the registry version is newer it calls `install_tool(..., force=True)`, then re-reads the version and warns if the package manager could not reach the target. `update_all_tools` repeats this for every tool with an update available.

**Dependency flow.** For each dependency the checker queries the system (`dpkg-query` on Linux), compares the installed version with `min_dep_versions`, and reports `ok`, `missing` or `incompatible` with a suggested resolution. On Windows only command-line tools (`python`, `cmake`, `gcc`, `g++`) can be checked, by running their version commands. Linux library packages are shown as `n/a`.

### The tool registry

All tool knowledge lives in `data/tools_registry.json`. Adding a tool means adding one JSON entry:

```json
{
  "name": "ngspice",
  "display_name": "Ngspice",
  "version": "45.2",
  "category": "analog and mixed-signal simulator",
  "platforms": {
    "linux":   {"package_manager": "apt", "package_name": "ngspice", "fallback_url": "https://sourceforge.net/projects/ngspice/files/ng-spice-rework/45.2/ngspice-45.2.tar.gz/download"},
    "windows": {"package_manager": "chocolatey", "package_name": "ngspice", "fallback_url": "https://sourceforge.net/projects/ngspice/files/ng-spice-rework/45.2/ngspice-45.2_64.7z/download",
                "verify_command": "ngspice_con --version"},
    "darwin":  {"package_manager": "homebrew", "package_name": "ngspice", "fallback_url": "https://sourceforge.net/projects/ngspice/files/ng-spice-rework/45.2/ngspice-45.2.tar.gz/download"}
  },
  "dependencies": ["libxaw7-dev", "libx11-dev", "libreadline-dev"],
  "min_dep_versions": {"libx11-dev": "2:1.7.0"},
  "verify_command": "ngspice --version"
}
```

- `version` is the target version for the tool.
- `platforms` maps the OS to its install method, with an optional direct-download URL as a fallback.
- `dependencies` and `min_dep_versions` feed the dependency checker.
- `verify_command` confirms an installation and reads the installed version. A platform entry can override it when the default would open a GUI.

### Key design decisions

1. **Registry-driven.** Tool definitions are data, not code, so adding or changing a tool is a one-file edit.
2. **Live detection instead of a state file.** The manager never records what it installed. It runs the tool's verify command and parses the version from the output, so it cannot go stale if a tool is installed or removed outside the manager.
3. **Package manager first, direct download as a fallback.** Package managers handle dependencies, signatures and upgrades. A direct URL is used only when no package manager entry applies. If neither exists, the install stops with a clear message before anything else runs.
4. **Dependencies are enforced only where they matter.** When a package manager does the install it resolves runtime dependencies itself, so the checker only reports them. For a direct download, missing dependencies stop the install unless `--force` is given.
5. **Debian-aware version comparison.** Versions such as `2:1.8.13-1ubuntu0.1` are normalised (epoch and revision stripped) before they are compared.
6. **Idempotent installs.** If the installed version already meets or exceeds the target, `install` does nothing. An older version produces a message pointing to `update`.

> **Note on `check-deps`:** `esim-tool check-deps ngspice` keeps listing `libxaw7-dev` and `libreadline-dev` as missing on Linux, even after a successful install. They are build-time development libraries that the registry lists for source builds. An apt install pulls in the runtime libraries it needs, so Ngspice works without them.

## 5. Known limitations

- **Package managers cannot pin versions.** apt and Chocolatey install whatever version they ship, so the registry version is a target. An installed version at or above the target counts as satisfied, and `update` warns when the target cannot be reached.
- **macOS is untested.** The Homebrew install path is written but has not been run.
- **Direct-download installs are minimal.** Archives are extracted without checksum verification.

## 6. Future work

- Test and harden the macOS (Homebrew) path.
- Add more eSim tools to the registry, such as GHDL and OpenModelica.
- Stream package manager output while an install runs.

## Author

Prince Bhandari  
princebhandari67@gmail.com  
+91 813 585 7196