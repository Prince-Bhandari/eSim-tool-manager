__version__ = "1.0.0"
__author__ = "Prince Bhandari"

from .installer import install_tool, verify_installation, get_installed_version
from .updater import check_all_updates, update_tool
from .dependency_checker import check_dependencies, get_problem_dependencies