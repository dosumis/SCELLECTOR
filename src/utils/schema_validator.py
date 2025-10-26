"""
Schema validation utilities for cell type mapping data.

This module provides functions to validate cell type mapping data against
the JSON schema and utility functions for working with the schema.
"""

import json
import jsonschema
from typing import Dict, List, Any, Optional
from pathlib import Path


class CellTypeMappingValidator:
    """Validator for cell type mapping data against the defined JSON schema."""

    def __init__(self, schema_path: Optional[str] = None):
        """
        Initialize the validator with the schema.

        Args:
            schema_path: Path to the JSON schema file. If None, uses default path.
        """
        if schema_path is None:
            # Default to schema in the Schema directory
            current_dir = Path(__file__).parent.parent.parent
            schema_path = current_dir / "Schema" / "celltype_mapping_schema.json"

        with open(schema_path, 'r') as f:
            self.schema = json.load(f)

        # Create validator instance
        self.validator = jsonschema.Draft7Validator(self.schema)

    def validate(self, data: Dict[str, Any]) -> bool:
        """
        Validate mapping data against the schema.

        Args:
            data: Dictionary containing cell type mapping data

        Returns:
            True if valid, False otherwise

        Raises:
            ValidationError: If data is invalid with detailed error message
        """
        try:
            self.validator.validate(data)
            return True
        except jsonschema.ValidationError as e:
            raise ValidationError(f"Validation failed: {e.message}")

    def validate_with_errors(self, data: Dict[str, Any]) -> List[str]:
        """
        Validate data and return list of all validation errors.

        Args:
            data: Dictionary containing cell type mapping data

        Returns:
            List of error messages. Empty list if valid.
        """
        errors = []
        for error in self.validator.iter_errors(data):
            errors.append(f"Error at {' -> '.join(str(p) for p in error.absolute_path)}: {error.message}")
        return errors

    def is_valid(self, data: Dict[str, Any]) -> bool:
        """
        Check if data is valid without raising exceptions.

        Args:
            data: Dictionary containing cell type mapping data

        Returns:
            True if valid, False otherwise
        """
        try:
            self.validator.validate(data)
            return True
        except jsonschema.ValidationError:
            return False


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


def load_and_validate_mapping(file_path: str) -> Dict[str, Any]:
    """
    Load a mapping file and validate it against the schema.

    Args:
        file_path: Path to the JSON or YAML mapping file

    Returns:
        Validated mapping data

    Raises:
        ValidationError: If the file doesn't conform to schema
        FileNotFoundError: If file doesn't exist
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"Mapping file not found: {file_path}")

    # Load based on file extension
    if file_path.suffix.lower() == '.json':
        with open(file_path, 'r') as f:
            data = json.load(f)
    elif file_path.suffix.lower() in ['.yaml', '.yml']:
        import yaml
        with open(file_path, 'r') as f:
            data = yaml.safe_load(f)
    else:
        raise ValueError(f"Unsupported file format: {file_path.suffix}")

    # Validate
    validator = CellTypeMappingValidator()
    validator.validate(data)

    return data


def create_empty_mapping_template() -> Dict[str, Any]:
    """
    Create an empty mapping template that conforms to the schema.

    Returns:
        Empty mapping structure
    """
    return {
        "mappings": []
    }


def add_mapping_to_data(
    data: Dict[str, Any],
    t_type_name: str,
    t_type_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Add a new T-type mapping structure to existing data.

    Args:
        data: Existing mapping data
        t_type_name: Name of the transcriptomic type
        t_type_id: Optional ID of the transcriptomic type

    Returns:
        Updated data with new mapping entry
    """
    new_mapping = {
        "t_type_name": t_type_name,
        "mappings": []
    }

    if t_type_id is not None:
        new_mapping["t_type_id"] = t_type_id

    data["mappings"].append(new_mapping)
    return data


def create_evidence_entry(
    evidence_type: str,
    value: str,
    references: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """
    Create a properly formatted evidence entry.

    Args:
        evidence_type: Type of evidence (marker, location, etc.)
        value: The evidence value
        references: Optional list of supporting references

    Returns:
        Formatted evidence entry
    """
    evidence = {
        "type": evidence_type,
        "value": value
    }

    if references:
        evidence["supporting_references"] = references

    return evidence


def create_reference_entry(
    title: str,
    authors: str,
    miniref: str,
    pmid: Optional[str] = None,
    doi: Optional[str] = None,
    year: Optional[int] = None,
    journal: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create a properly formatted reference entry.

    Args:
        title: Publication title
        authors: Author list
        miniref: Short reference format (e.g., "Smith et al., 2023")
        pmid: PubMed ID
        doi: Digital Object Identifier
        year: Publication year
        journal: Journal name

    Returns:
        Formatted reference entry
    """
    reference = {
        "title": title,
        "authors": authors,
        "miniref": miniref
    }

    if pmid:
        reference["pmid"] = pmid
    if doi:
        reference["doi"] = doi
    if year:
        reference["year"] = year
    if journal:
        reference["journal"] = journal

    return reference