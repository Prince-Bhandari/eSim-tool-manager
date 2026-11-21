from tool_manager.docker_generator import DEFAULT_BASE_IMAGE, generate_dockerfile


def _tool(name, package_manager="apt", package_name=None, dependencies=None):
    """Builds a minimal registry entry for the generator tests."""
    return {
        "name": name,
        "platforms": {
            "linux": {
                "package_manager": package_manager,
                "package_name": package_name,
                "fallback_url": None,
            }
        },
        "dependencies": dependencies or [],
    }


def test_generate_dockerfile_contains_tools(tmp_path, sample_tool_registry):
    out = tmp_path / "Dockerfile"
    assert generate_dockerfile(sample_tool_registry, str(out), base_image="ubuntu:26.04") is True

    text = out.read_text()
    assert "FROM ubuntu:26.04" in text
    assert "ngspice" in text
    assert "libxaw7-dev" in text
    assert "--no-install-recommends" in text
    assert "rm -rf /var/lib/apt/lists/*" in text
    assert 'CMD ["/bin/bash"]' in text


def test_default_base_image_is_used(tmp_path, sample_tool_registry):
    out = tmp_path / "Dockerfile"
    assert generate_dockerfile(sample_tool_registry, str(out)) is True
    assert f"FROM {DEFAULT_BASE_IMAGE}" in out.read_text()


def test_duplicate_packages_are_listed_once(tmp_path):
    registry = {
        "tools": [
            _tool("first", package_name="first-pkg", dependencies=["g++"]),
            _tool("second", package_name="second-pkg", dependencies=["g++"]),
        ]
    }
    out = tmp_path / "Dockerfile"
    assert generate_dockerfile(registry, str(out)) is True

    text = out.read_text()
    assert text.count("g++") == 1
    assert "first-pkg" in text
    assert "second-pkg" in text


def test_non_apt_tools_are_not_installed(tmp_path):
    registry = {
        "tools": [
            _tool("aptool", package_name="apt-pkg"),
            _tool("manual", package_manager=None, package_name="manual-pkg"),
        ]
    }
    out = tmp_path / "Dockerfile"
    assert generate_dockerfile(registry, str(out)) is True

    text = out.read_text()
    assert "apt-pkg" in text
    assert "manual-pkg" not in text


def test_empty_registry_has_no_install_step(tmp_path):
    out = tmp_path / "Dockerfile"
    assert generate_dockerfile({"tools": []}, str(out)) is True

    text = out.read_text()
    assert "FROM " in text
    assert "apt-get install" not in text
    assert 'CMD ["/bin/bash"]' in text


def test_returns_false_when_path_is_not_writable(tmp_path, sample_tool_registry):
    bad_path = tmp_path / "missing_folder" / "Dockerfile"
    assert generate_dockerfile(sample_tool_registry, str(bad_path)) is False