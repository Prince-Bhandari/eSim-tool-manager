# eSim Automated Tool Manager: Design Document

Author: Prince Bhandari
Task: eSim Semester Long Internship, Autumn 2026, Submission Task 5

## 1. Purpose and scope

eSim depends on external tools such as Ngspice and KiCad. Installing them by hand, keeping them current and checking that their dependencies are present is tedious and error-prone. The Automated Tool Manager is a Python command-line program that handles this from one place.

### Requirements covered

The task asks for any two of the listed requirements. This prototype implements four:

| # | Requirement | Status | Module(s) |
|---|-------------|--------|-----------|
| 1 | Tool installation management (install, OS compatibility, version handling) | Implemented | `installer.py`, `package_bridge.py` |
| 2 | Update and upgrade system | Implemented | `updater.py` |
| 4 | Dependency checker | Implemented | `dependency_checker.py` |
| 5 | User interface (CLI, tool and version listing, action log) | Implemented | `ui/cli.py`, `ui/display.py`, `logger.py` |
| 6 | Optional: package manager integration | Implemented (apt tested; Homebrew and Chocolatey paths written but untested) | `package_bridge.py` |
| extra | Dockerfile generation from the registry | Experimental | `docker_generator.py` |

Requirement 3 (configuration and environment variable handling) is deliberately out of scope. The tools used here (ngspice, KiCad) register themselves on the system PATH when installed through a package manager.

## 2. Architecture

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
3. **System layer** (`package_bridge`): the only module that talks to apt, Homebrew or Chocolatey. Everything else is platform-neutral.

All tool knowledge lives in one data file, `data/tools_registry.json`. Adding a tool means adding a JSON entry, with no code change.

## 3. Module breakdown

| Module | Responsibility | Key functions |
|--------|----------------|---------------|
| `ui/cli.py` | Command definitions and routing | `install`, `install_all`, `uninstall`, `update`, `check_updates`, `list`, `verify`, `check_deps`, `logs`, `generate_docker` |
| `ui/display.py` | Rich-formatted tables, status messages, log tail | `print_tools_table`, `print_update_summary`, `print_dependency_table`, `print_log_tail` |
| `installer.py` | Install, uninstall and verify a tool; detect its installed version | `install_tool`, `uninstall_tool`, `verify_installation`, `get_installed_version` |
| `updater.py` | Compare installed and registry versions; update tools | `check_tool_update`, `check_all_updates`, `update_tool`, `update_all_tools` |
| `dependency_checker.py` | Check each dependency's presence and minimum version | `check_dependencies`, `check_all_dependencies`, `_is_version_compatible` |
| `package_bridge.py` | Detect the OS package manager and run its install command | `detect_package_manager`, `run_package_manager_install` |
| `logger.py` | Logging to console and to a file | `get_logger` |
| `docker_generator.py` | Turn the registry into a Dockerfile | `generate_dockerfile` |

## 4. The tool registry

Each tool is one JSON object:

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

- `version` is the target version for the tool.
- `platforms` maps the OS (`linux`, `windows`, `darwin`) to its install method, with an optional direct download URL as a fallback.
- `dependencies` and `min_dep_versions` feed the dependency checker.
- `verify_command` is used both to confirm an installation and to read the installed version.

## 5. Component interaction

### Install flow (`esim-tool install <tool>`)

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
        I->>P: run_package_manager_install("apt", "ngspice")
        P-->>I: result
        I->>I: verify_installation()
        I-->>C: True / False
    end
    C-->>U: success or error message
```

### Update flow (`esim-tool update [tool]`)

`update_tool` calls `check_tool_update`, which compares the registry version with the version read from the installed tool using `packaging.version`. If a newer version is targeted, it calls `install_tool(..., force=True)`. `update_all_tools` repeats this for every tool whose update is available.

### Dependency flow (`esim-tool check-deps [tool]`)

For each dependency the checker queries the system (`dpkg-query` on Linux, `brew list` on macOS), then compares the installed version against `min_dep_versions`. The result is `ok`, `missing` or `incompatible`, shown with a suggested resolution.

## 6. Key design decisions

1. **Registry-driven.** Tool definitions are data, not code. This keeps the logic modules small and makes adding or changing a tool a one-file edit.
2. **Live detection instead of a state file.** The manager never records what it installed. It runs the tool's `verify_command` and parses the version from the output. This cannot go stale if a tool is installed or removed outside the manager, and it removes a whole configuration layer.
3. **Package manager first, direct download as a fallback.** Package managers handle dependencies, signatures and upgrades. A direct URL is used only when no package manager entry applies. Archives are extracted to an install directory and, on Windows, added to the user PATH.
4. **Dependencies are enforced only where they matter.** For a package-manager install, the package manager resolves runtime dependencies itself, so the checker reports them without blocking. For a direct (source or archive) install, missing dependencies abort the install unless `--force` is given. This was found while testing: Ngspice installs correctly through apt even though the `-dev` libraries used to build it from source are absent.
As a result, `check-deps` can still list build-time libraries as missing for a tool that
installed and runs correctly; the report is informational in that case.
5. **Debian-aware version comparison.** Versions such as `2:1.8.13-1ubuntu0.1` are normalised (epoch and revision stripped) before comparison with `packaging`.
6. **Idempotent installs.** If the installed version already meets or exceeds the target, `install` does nothing. An older installed version produces a clear message pointing to `update`.
7. **Separation of concerns.** Only `package_bridge.py` knows about apt, Homebrew and Chocolatey. Supporting another package manager means editing that one module.

## 7. Platform support and limitations

- **Tested:** Ubuntu with apt (install, verify, list, update check, dependency check, logs).
- **Written but untested:** Homebrew (macOS) and Chocolatey (Windows) install paths, the Windows PATH update, and the direct-download installer.
- **Package managers cannot pin versions.** apt installs whatever version the distribution ships. The registry version is therefore a target, and an installed version at or above it counts as satisfied. Exact pinning works only on the direct-download path.
- **Windows dependency checks are a placeholder.** They currently report every dependency as satisfied. Real Windows checking is future work.
- **OpenModelica has no package in Ubuntu's default repositories.** Its Linux entry has no install method, so the manager fails cleanly with a clear message rather than attempting an install. A third-party apt repository would be required.
- **Archive extraction.** `tarfile.extractall` is used on downloaded archives. For untrusted sources this should use the `filter="data"` option available in recent Python versions.

## 8. Testing

Unit tests use `pytest` with mocked subprocess and package-manager calls, so they run without installing anything:

```bash
pytest tests/ -v
```

They cover version resolution, version parsing, install success and skip logic, verification, dependency version comparison (including Debian revisions) and update checks. Manual end-to-end testing was done on Ubuntu by installing Ngspice with `esim-tool install ngspice` and confirming the result with `list`, `verify`, `check-updates` and `logs`.

## 9. Future work

- Real Windows and macOS dependency checks, and testing of the Chocolatey and Homebrew paths.
- Streaming package manager output instead of a download progress bar.
- Checksum verification for downloaded archives.
- Additional eSim tools in the registry (for example GHDL and Verilator).
- A configuration layer for paths and environment variables (requirement 3).
