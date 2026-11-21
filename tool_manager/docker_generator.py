"""Generates a Dockerfile that reproduces the registry's Linux tool set."""
import time

from .logger import get_logger

logger = get_logger(__name__)

DEFAULT_BASE_IMAGE = "ubuntu:26.04"


def generate_dockerfile(registry: dict, output_path: str = "Dockerfile",
                        base_image: str = DEFAULT_BASE_IMAGE) -> bool:
    """Writes a Dockerfile that installs every apt-installable tool in the
    registry together with its listed dependencies. Returns True on success."""
    try:
        packages = []
        for tool in registry.get("tools", []):
            packages.extend(tool.get("dependencies", []))
            linux = tool.get("platforms", {}).get("linux", {})
            if linux.get("package_manager") == "apt" and linux.get("package_name"):
                packages.append(linux["package_name"])
        packages = list(dict.fromkeys(packages))  # de-duplicate, keep order

        lines = [
            "# Auto-generated Dockerfile for eSim Tool Manager",
            f"# Generated on: {time.strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            f"FROM {base_image}",
            "",
            "# Avoid interactive prompts during apt installs",
            "ENV DEBIAN_FRONTEND=noninteractive",
            "",
        ]
        if packages:
            lines.append("RUN apt-get update && apt-get install -y --no-install-recommends \\")
            lines.extend(f"    {pkg} \\" for pkg in packages)
            lines.append("    && rm -rf /var/lib/apt/lists/*")
            lines.append("")
        lines += ["WORKDIR /workspace", "", 'CMD ["/bin/bash"]']

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        logger.info(f"Generated {output_path} with {len(packages)} packages")
        return True
    except Exception as e:
        logger.error(f"Error generating Dockerfile: {e}")
        return False