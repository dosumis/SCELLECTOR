"""
Utilities package for CELLECTOR.

This package contains utility functions and classes for working with
cell type mapping data and schema validation.
"""

from .schema_validator import (
    CellTypeMappingValidator,
    ValidationError,
    load_and_validate_mapping,
    create_empty_mapping_template,
    add_mapping_to_data,
    create_evidence_entry,
    create_reference_entry
)

__all__ = [
    'CellTypeMappingValidator',
    'ValidationError',
    'load_and_validate_mapping',
    'create_empty_mapping_template',
    'add_mapping_to_data',
    'create_evidence_entry',
    'create_reference_entry'
]