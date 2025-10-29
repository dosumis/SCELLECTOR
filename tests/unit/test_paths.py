"""
Unit tests for SCELLECTORPaths

Tests the centralized path management functionality.
"""

import pytest
import os
from pathlib import Path
from scellector.config.paths import SCELLECTORPaths, setup_environment

class TestSCELLECTORPaths:
    """Test suite for SCELLECTORPaths class"""

    def test_get_root_with_environment_variable(self, tmp_path):
        """Test that environment variable is respected"""
        test_root = tmp_path / "test_scellector"
        test_root.mkdir()

        # Set environment variable
        os.environ['SCELLECTOR_ROOT'] = str(test_root)
        SCELLECTORPaths.clear_cache()

        assert SCELLECTORPaths.get_root() == test_root

        # Clean up
        del os.environ['SCELLECTOR_ROOT']
        SCELLECTORPaths.clear_cache()

    def test_get_root_from_package_location(self):
        """Test root determination from package location"""
        # Clear any environment override
        if 'SCELLECTOR_ROOT' in os.environ:
            del os.environ['SCELLECTOR_ROOT']
        SCELLECTORPaths.clear_cache()

        root = SCELLECTORPaths.get_root()
        assert isinstance(root, Path)
        assert root.exists()

    def test_get_data_dir(self, temp_project_dir):
        """Test data directory path"""
        data_dir = SCELLECTORPaths.get_data_dir()
        expected = temp_project_dir / "data"
        assert data_dir == expected

    def test_get_projects_dir(self, temp_project_dir):
        """Test projects directory path"""
        projects_dir = SCELLECTORPaths.get_projects_dir()
        expected = temp_project_dir / "data" / "projects"
        assert projects_dir == expected

    def test_get_schemas_dir(self, temp_project_dir):
        """Test schemas directory path"""
        schemas_dir = SCELLECTORPaths.get_schemas_dir()
        # Should be relative to the config package
        assert schemas_dir.name == "schemas"
        assert "config" in str(schemas_dir)

    def test_get_project_path(self, temp_project_dir):
        """Test specific project path"""
        project_path = SCELLECTORPaths.get_project_path("TestProject")
        expected = temp_project_dir / "data" / "projects" / "TestProject"
        assert project_path == expected

    def test_project_subdirectories(self, temp_project_dir):
        """Test project subdirectory paths"""
        project_name = "TestProject"
        base_path = temp_project_dir / "data" / "projects" / "TestProject"

        assert SCELLECTORPaths.get_project_workspace(project_name) == base_path / "Agent_Workspace"
        assert SCELLECTORPaths.get_project_annotations(project_name) == base_path / "Annotations"
        assert SCELLECTORPaths.get_project_deepsearch(project_name) == base_path / "DeepSearch_results"
        assert SCELLECTORPaths.get_project_references(project_name) == base_path / "References"
        assert SCELLECTORPaths.get_project_reports(project_name) == base_path / "Reports"
        assert SCELLECTORPaths.get_project_data(project_name) == base_path / "Data"

    def test_set_root(self, tmp_path):
        """Test manual root setting"""
        test_root = tmp_path / "custom_root"
        test_root.mkdir()

        SCELLECTORPaths.set_root(test_root)
        assert SCELLECTORPaths.get_root() == test_root

        SCELLECTORPaths.clear_cache()

    def test_setup_environment(self, tmp_path):
        """Test environment setup function"""
        test_root = tmp_path / "env_test"
        test_root.mkdir()

        setup_environment(str(test_root))
        assert os.environ.get('SCELLECTOR_ROOT') == str(test_root)
        assert SCELLECTORPaths.get_root() == test_root

        # Clean up
        del os.environ['SCELLECTOR_ROOT']
        SCELLECTORPaths.clear_cache()