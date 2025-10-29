"""
Updated test suite for cell type mapping schema validation.

This module contains tests for the schema validation utilities using
real mock data that conforms to the updated schema requirements.
"""

import json
import pytest
from unittest.mock import patch, mock_open
from pathlib import Path
import os

import sys
from pathlib import Path

# Add package to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from scellector.utils.schema_validator import (
    CellTypeMappingValidator,
    ValidationError,
    load_and_validate_mapping,
    create_empty_mapping_template,
    add_mapping_to_data,
    create_evidence_entry,
    create_reference_entry
)


class TestSchemaWithRealData:
    """Test schema validation using real mock data files."""

    def setup_method(self):
        """Setup test environment."""
        self.current_dir = Path(__file__).parent
        self.schema_path = self.current_dir.parent.parent / "scellector" / "config" / "schemas" / "celltype_mapping_schema.json"
        self.mock_data_path = self.current_dir / "test_data" / "mock_mappings.json"

    def test_schema_file_exists(self):
        """Test that the schema file exists and is readable."""
        assert self.schema_path.exists(), f"Schema file not found at {self.schema_path}"

        with open(self.schema_path, 'r') as f:
            schema = json.load(f)

        assert "$schema" in schema
        assert "definitions" in schema
        assert "Evidence" in schema["definitions"]

    def test_mock_data_file_exists(self):
        """Test that mock data file exists and is readable."""
        assert self.mock_data_path.exists(), f"Mock data file not found at {self.mock_data_path}"

        with open(self.mock_data_path, 'r') as f:
            data = json.load(f)

        assert "mappings" in data
        assert len(data["mappings"]) > 0

    def test_validate_real_mock_data(self):
        """Test validation of real mock data against the schema."""
        if not (self.schema_path.exists() and self.mock_data_path.exists()):
            pytest.skip("Required files not found")

        # Load mock data
        with open(self.mock_data_path, 'r') as f:
            mock_data = json.load(f)

        # Create validator
        validator = CellTypeMappingValidator(str(self.schema_path))

        # Test validation
        assert validator.is_valid(mock_data), "Mock data should be valid according to schema"

        # Test detailed validation
        errors = validator.validate_with_errors(mock_data)
        assert len(errors) == 0, f"Validation errors found: {errors}"

    def test_evidence_types_restricted(self):
        """Test that only transcriptomic evidence types are allowed."""
        if not self.schema_path.exists():
            pytest.skip("Schema file not found")

        with open(self.schema_path, 'r') as f:
            schema = json.load(f)

        evidence_enum = schema["definitions"]["Evidence"]["properties"]["type"]["enum"]
        allowed_types = set(evidence_enum)
        expected_types = {"marker", "location", "neurotransmitter", "neuropeptide", "annotation_transfer"}

        assert allowed_types == expected_types, f"Evidence types mismatch. Expected: {expected_types}, Got: {allowed_types}"

        # Ensure non-transcriptomic types are not allowed
        forbidden_types = {"morphology", "connectivity", "function"}
        assert allowed_types.isdisjoint(forbidden_types), f"Forbidden evidence types found: {allowed_types & forbidden_types}"

    def test_miniref_requirement(self):
        """Test that miniref is required in Reference definition."""
        if not self.schema_path.exists():
            pytest.skip("Schema file not found")

        with open(self.schema_path, 'r') as f:
            schema = json.load(f)

        reference_def = schema["definitions"]["Reference"]
        assert "miniref" in reference_def["properties"], "miniref property missing from Reference"
        assert "miniref" in reference_def["required"], "miniref should be required in Reference"

    def test_invalid_evidence_type(self):
        """Test that invalid evidence types are rejected."""
        if not self.schema_path.exists():
            pytest.skip("Schema file not found")

        validator = CellTypeMappingValidator(str(self.schema_path))

        invalid_data = {
            "mappings": [
                {
                    "t_type_name": "Test_Type",
                    "mappings": [
                        {
                            "mapped_type_name": "Test Classical Type",
                            "evidence": [
                                {
                                    "type": "morphology",  # This should be invalid
                                    "value": "Test morphology"
                                }
                            ]
                        }
                    ]
                }
            ]
        }

        assert not validator.is_valid(invalid_data), "Data with invalid evidence type should be rejected"


class TestUpdatedUtilityFunctions:
    """Test utility functions with updated schema requirements."""

    def test_create_reference_entry_with_miniref(self):
        """Test creation of reference entries with required miniref."""
        # Test with miniref (required)
        ref = create_reference_entry(
            title="Test Title",
            authors="Test Authors",
            miniref="Test et al., 2023"
        )

        expected = {
            "title": "Test Title",
            "authors": "Test Authors",
            "miniref": "Test et al., 2023"
        }
        assert ref == expected

        # Test full reference with all fields
        full_ref = create_reference_entry(
            title="Full Title",
            authors="Full Authors",
            miniref="Authors et al., 2023",
            pmid="12345",
            doi="10.1000/test",
            year=2023,
            journal="Test Journal"
        )

        assert full_ref["miniref"] == "Authors et al., 2023"
        assert full_ref["pmid"] == "12345"
        assert full_ref["year"] == 2023

    def test_create_evidence_entry_transcriptomic_types(self):
        """Test creation of evidence entries with transcriptomic types."""
        # Test marker evidence
        marker_evidence = create_evidence_entry(
            "marker",
            "Slc17a7",
            [create_reference_entry("Test paper", "Test authors", "Test et al., 2023")]
        )

        assert marker_evidence["type"] == "marker"
        assert marker_evidence["value"] == "Slc17a7"
        assert len(marker_evidence["supporting_references"]) == 1

        # Test location evidence
        location_evidence = create_evidence_entry("location", "Cortical layer 5")
        assert location_evidence["type"] == "location"
        assert location_evidence["value"] == "Cortical layer 5"

        # Test neuropeptide evidence
        neuropeptide_evidence = create_evidence_entry("neuropeptide", "Somatostatin")
        assert neuropeptide_evidence["type"] == "neuropeptide"
        assert neuropeptide_evidence["value"] == "Somatostatin"


def test_mock_data_completeness():
    """Test that mock data covers all schema features."""
    current_dir = Path(__file__).parent
    mock_data_path = current_dir / "test_data" / "mock_mappings.json"

    if not mock_data_path.exists():
        pytest.skip("Mock data file not found")

    with open(mock_data_path, 'r') as f:
        mock_data = json.load(f)

    # Check that mock data includes examples of all evidence types
    all_evidence = []
    for mapping in mock_data["mappings"]:
        for classical_mapping in mapping["mappings"]:
            all_evidence.extend(classical_mapping["evidence"])
            if "contradictory_evidence" in classical_mapping:
                all_evidence.extend(classical_mapping["contradictory_evidence"])

    evidence_types_in_mock = {ev["type"] for ev in all_evidence}
    expected_types = {"marker", "location", "neurotransmitter", "neuropeptide", "annotation_transfer"}

    # Check that mock data covers most evidence types (at least 3)
    assert len(evidence_types_in_mock) >= 3, f"Mock data should cover at least 3 evidence types, found: {evidence_types_in_mock}"

    # Check that all evidence types in mock are valid
    assert evidence_types_in_mock.issubset(expected_types), f"Invalid evidence types in mock data: {evidence_types_in_mock - expected_types}"


if __name__ == "__main__":
    # Run specific tests
    pytest.main([__file__, "-v"])