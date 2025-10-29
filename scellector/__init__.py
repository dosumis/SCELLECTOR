"""
SCELLECTOR: Single-cell transcriptomic to classical cell type mapping tool

A package for mapping transcriptomic cell types onto classical cell types
using evidence-based validation and structured outputs.
"""

__version__ = "0.1.0"
__author__ = "SCELLECTOR Team"

# Package-level imports
from .config.paths import SCELLECTORPaths
from .core.exceptions import SCELLECTORError

# Make key classes available at package level
def get_data_dir():
    """Get the data directory for the package"""
    return SCELLECTORPaths.get_data_dir()

def get_projects_dir():
    """Get the projects directory"""
    return SCELLECTORPaths.get_projects_dir()

def get_schemas_dir():
    """Get the schemas directory"""
    return SCELLECTORPaths.get_schemas_dir()

__all__ = [
    "SCELLECTORPaths",
    "SCELLECTORError",
    "get_data_dir",
    "get_projects_dir",
    "get_schemas_dir",
]