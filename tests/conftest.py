"""
pytest configuration for SCELLECTOR tests

Sets up test environment and common fixtures.
"""

import pytest
import sys
from pathlib import Path

# Add the package to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Import after path setup
from scellector.config.paths import SCELLECTORPaths

@pytest.fixture
def temp_project_dir(tmp_path):
    """Create a temporary project directory for testing"""

    # Set up temporary SCELLECTOR environment
    test_root = tmp_path / "scellector_test"
    test_root.mkdir()

    # Create test directory structure
    data_dir = test_root / "data" / "projects"
    data_dir.mkdir(parents=True)

    schemas_dir = test_root / "scellector" / "config" / "schemas"
    schemas_dir.mkdir(parents=True)

    # Set the test root
    SCELLECTORPaths.set_root(test_root)

    yield test_root

    # Clean up
    SCELLECTORPaths.clear_cache()

@pytest.fixture
def sample_project(temp_project_dir):
    """Create a sample project for testing"""

    project_name = "TestProject"
    project_path = SCELLECTORPaths.get_project_path(project_name)

    # Create project directories
    for subdir in ["Annotations", "DeepSearch_results", "References", "Reports", "Data", "Agent_Workspace"]:
        (project_path / subdir).mkdir(parents=True, exist_ok=True)

    return project_name, project_path