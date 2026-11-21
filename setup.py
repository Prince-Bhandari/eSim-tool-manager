from setuptools import setup, find_packages
from pathlib import Path

setup(
    name="esim-tool-manager",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "typer>=0.9.0",
        "rich>=13.0.0",
        "requests>=2.31.0",
        "packaging>=23.0",
    ],
    entry_points={
        "console_scripts": [
            "esim-tool=tool_manager.ui.cli:app",
        ],
    },
    python_requires=">=3.10",
    author="Prince Bhandari",
    description="Automated Tool Manager for eSim EDA Platform",
    long_description=Path("README.md").read_text(encoding="utf-8"),
    long_description_content_type="text/markdown",
)
