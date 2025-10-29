"""
Centralized path management for SCELLECTOR

Eliminates the need for complex parent.parent navigation throughout the codebase.
Uses environment variables and package structure for reliable path resolution.
"""

import os
from pathlib import Path
from typing import Optional


class SCELLECTORPaths:
    """Centralized path management for SCELLECTOR package"""

    _root_cache: Optional[Path] = None

    @classmethod
    def get_root(cls) -> Path:
        """
        Get the SCELLECTOR root directory

        Uses environment variable SCELLECTOR_ROOT if set,
        otherwise determines from package location.
        """
        if cls._root_cache is not None:
            return cls._root_cache

        # Check environment variable first
        env_root = os.environ.get('SCELLECTOR_ROOT')
        if env_root:
            cls._root_cache = Path(env_root).resolve()
            return cls._root_cache

        # Determine from package location
        # This file is in scellector/config/paths.py
        # So root is two levels up from this file
        current_file = Path(__file__).resolve()
        package_root = current_file.parent.parent  # scellector/
        project_root = package_root.parent  # project root

        cls._root_cache = project_root
        return cls._root_cache

    @classmethod
    def get_data_dir(cls) -> Path:
        """Get the data directory"""
        return cls.get_root() / "data"

    @classmethod
    def get_projects_dir(cls) -> Path:
        """Get the projects directory (maintains exact structure from init_project.py)"""
        return cls.get_data_dir() / "projects"

    @classmethod
    def get_schemas_dir(cls) -> Path:
        """Get the schemas directory"""
        return Path(__file__).parent / "schemas"

    @classmethod
    def get_project_path(cls, project_name: str) -> Path:
        """Get path to specific project directory"""
        return cls.get_projects_dir() / project_name

    @classmethod
    def get_project_workspace(cls, project_name: str) -> Path:
        """Get path to project's Agent_Workspace"""
        return cls.get_project_path(project_name) / "Agent_Workspace"

    @classmethod
    def get_project_annotations(cls, project_name: str) -> Path:
        """Get path to project's Annotations directory"""
        return cls.get_project_path(project_name) / "Annotations"

    @classmethod
    def get_project_deepsearch(cls, project_name: str) -> Path:
        """Get path to project's DeepSearch_results directory"""
        return cls.get_project_path(project_name) / "DeepSearch_results"

    @classmethod
    def get_project_references(cls, project_name: str) -> Path:
        """Get path to project's References directory"""
        return cls.get_project_path(project_name) / "References"

    @classmethod
    def get_project_reports(cls, project_name: str) -> Path:
        """Get path to project's Reports directory"""
        return cls.get_project_path(project_name) / "Reports"

    @classmethod
    def get_project_data(cls, project_name: str) -> Path:
        """Get path to project's Data directory"""
        return cls.get_project_path(project_name) / "Data"

    @classmethod
    def set_root(cls, root_path: Path) -> None:
        """Set the root directory (useful for testing)"""
        cls._root_cache = Path(root_path).resolve()

    @classmethod
    def clear_cache(cls) -> None:
        """Clear the cached root path"""
        cls._root_cache = None


def setup_environment(root_path: Optional[str] = None) -> None:
    """
    Set up the SCELLECTOR environment

    Args:
        root_path: Optional path to set as SCELLECTOR_ROOT
    """
    if root_path:
        os.environ['SCELLECTOR_ROOT'] = str(Path(root_path).resolve())
        SCELLECTORPaths.clear_cache()