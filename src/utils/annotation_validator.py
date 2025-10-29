"""
Annotation validator to prevent report-annotation divergence.
Ensures all evidence claims are validated against source annotation data.
"""

import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import json
import logging

logger = logging.getLogger(__name__)

class AnnotationValidator:
    """Validates evidence claims against source annotation data."""

    def __init__(self, annotation_file_path: str):
        """
        Initialize validator with source annotation file.

        Args:
            annotation_file_path: Path to annotation Excel/CSV file
        """
        self.annotation_file_path = annotation_file_path
        self.annotation_data = self._load_annotation_data()

    def _load_annotation_data(self) -> pd.DataFrame:
        """Load annotation data from file."""
        try:
            if self.annotation_file_path.endswith('.xlsx'):
                df = pd.read_excel(self.annotation_file_path)
            elif self.annotation_file_path.endswith('.csv'):
                df = pd.read_csv(self.annotation_file_path)
            else:
                raise ValueError(f"Unsupported file format: {self.annotation_file_path}")

            logger.info(f"Loaded annotation data with {len(df)} rows from {self.annotation_file_path}")
            return df

        except Exception as e:
            logger.error(f"Failed to load annotation data: {e}")
            raise

    def get_cell_type_annotation(self, cell_type_name: str) -> Optional[Dict[str, Any]]:
        """
        Get complete annotation data for a specific cell type.

        Args:
            cell_type_name: Name of the transcriptomic cell type

        Returns:
            Dictionary with complete annotation data or None if not found
        """
        # Try exact match first
        matches = self.annotation_data[
            self.annotation_data['cell_set_label'] == cell_type_name
        ]

        if matches.empty:
            logger.warning(f"No exact match found for cell type: {cell_type_name}")
            return None

        if len(matches) > 1:
            logger.warning(f"Multiple matches found for cell type: {cell_type_name}")

        row = matches.iloc[0]

        # Extract marker genes (assuming they're in comma-separated columns)
        markers = []
        for col in self.annotation_data.columns:
            if 'marker' in col.lower() or 'gene' in col.lower():
                if pd.notna(row[col]) and str(row[col]).strip():
                    # Handle comma-separated markers
                    marker_values = str(row[col]).split(',')
                    markers.extend([m.strip() for m in marker_values if m.strip()])

        # Extract anatomical regions with percentages
        anatomical_regions = []
        for col in self.annotation_data.columns:
            if 'region' in col.lower() or 'location' in col.lower():
                if pd.notna(row[col]) and str(row[col]).strip():
                    region_info = str(row[col]).strip()
                    # Parse percentage if present (e.g., "Midbrain (56%)")
                    if '(' in region_info and ')' in region_info:
                        region_name = region_info.split('(')[0].strip()
                        percentage_str = region_info.split('(')[1].split(')')[0]
                        try:
                            percentage = float(percentage_str.replace('%', ''))
                            anatomical_regions.append({
                                'region_name': region_name,
                                'percentage': percentage
                            })
                        except ValueError:
                            anatomical_regions.append({
                                'region_name': region_info,
                                'percentage': None
                            })
                    else:
                        anatomical_regions.append({
                            'region_name': region_info,
                            'percentage': None
                        })

        return {
            'cluster_id': row.get('cluster_id', row.get('id', None)),
            'markers': markers,
            'neurotransmitter': row.get('neurotransmitter_x', None),
            'neuropeptides': self._extract_neuropeptides(row),
            'anatomical_regions': anatomical_regions,
            'annotation_source': self.annotation_file_path.split('/')[-1],
            'validation_timestamp': datetime.now().isoformat() + 'Z'
        }

    def _extract_neuropeptides(self, row: pd.Series) -> List[str]:
        """Extract neuropeptide genes from annotation row."""
        neuropeptides = []
        for col in self.annotation_data.columns:
            if 'neuropeptide' in col.lower():
                if pd.notna(row[col]) and str(row[col]).strip():
                    peptide_values = str(row[col]).split(',')
                    neuropeptides.extend([p.strip() for p in peptide_values if p.strip()])
        return neuropeptides

    def validate_marker_evidence(self, cell_type_name: str, marker_gene: str) -> Dict[str, Any]:
        """
        Validate that a marker gene is present in source annotation.

        Args:
            cell_type_name: Name of the transcriptomic cell type
            marker_gene: Gene symbol to validate

        Returns:
            SourceValidation dictionary
        """
        annotation = self.get_cell_type_annotation(cell_type_name)

        if annotation is None:
            return {
                'validated': False,
                'validation_method': 'not_found',
                'source_field': None,
                'validation_notes': f'Cell type {cell_type_name} not found in annotation data'
            }

        markers = annotation['markers']

        # Exact match
        if marker_gene in markers:
            return {
                'validated': True,
                'validation_method': 'exact_match',
                'source_field': 'markers',
                'validation_notes': None
            }

        # Fuzzy match (case insensitive)
        marker_lower = marker_gene.lower()
        fuzzy_matches = [m for m in markers if m.lower() == marker_lower]
        if fuzzy_matches:
            return {
                'validated': True,
                'validation_method': 'fuzzy_match',
                'source_field': 'markers',
                'validation_notes': f'Case-insensitive match: {fuzzy_matches[0]}'
            }

        return {
            'validated': False,
            'validation_method': 'not_found',
            'source_field': 'markers',
            'validation_notes': f'Marker {marker_gene} not found in source annotation markers: {markers}'
        }

    def validate_location_evidence(self, cell_type_name: str, region_name: str) -> Dict[str, Any]:
        """
        Validate that an anatomical region is present in source annotation.

        Args:
            cell_type_name: Name of the transcriptomic cell type
            region_name: Anatomical region to validate

        Returns:
            SourceValidation dictionary
        """
        annotation = self.get_cell_type_annotation(cell_type_name)

        if annotation is None:
            return {
                'validated': False,
                'validation_method': 'not_found',
                'source_field': None,
                'validation_notes': f'Cell type {cell_type_name} not found in annotation data'
            }

        regions = [r['region_name'] for r in annotation['anatomical_regions']]

        # Exact match
        if region_name in regions:
            return {
                'validated': True,
                'validation_method': 'exact_match',
                'source_field': 'anatomical_regions',
                'validation_notes': None
            }

        # Fuzzy match (case insensitive, partial match)
        region_lower = region_name.lower()
        for region in regions:
            if region_lower in region.lower() or region.lower() in region_lower:
                return {
                    'validated': True,
                    'validation_method': 'fuzzy_match',
                    'source_field': 'anatomical_regions',
                    'validation_notes': f'Partial match with: {region}'
                }

        return {
            'validated': False,
            'validation_method': 'not_found',
            'source_field': 'anatomical_regions',
            'validation_notes': f'Region {region_name} not found in source annotation regions: {regions}'
        }

    def validate_neurotransmitter_evidence(self, cell_type_name: str, neurotransmitter: str) -> Dict[str, Any]:
        """
        Validate neurotransmitter prediction against source annotation.

        Args:
            cell_type_name: Name of the transcriptomic cell type
            neurotransmitter: Neurotransmitter to validate

        Returns:
            SourceValidation dictionary
        """
        annotation = self.get_cell_type_annotation(cell_type_name)

        if annotation is None:
            return {
                'validated': False,
                'validation_method': 'not_found',
                'source_field': None,
                'validation_notes': f'Cell type {cell_type_name} not found in annotation data'
            }

        source_nt = annotation.get('neurotransmitter')

        if source_nt is None:
            return {
                'validated': False,
                'validation_method': 'not_found',
                'source_field': 'neurotransmitter',
                'validation_notes': 'No neurotransmitter prediction in source annotation'
            }

        if str(source_nt).lower() == neurotransmitter.lower():
            return {
                'validated': True,
                'validation_method': 'exact_match',
                'source_field': 'neurotransmitter',
                'validation_notes': None
            }

        return {
            'validated': False,
            'validation_method': 'not_found',
            'source_field': 'neurotransmitter',
            'validation_notes': f'Neurotransmitter {neurotransmitter} does not match source annotation: {source_nt}'
        }

    def generate_source_annotation_block(self, cell_type_name: str) -> Optional[Dict[str, Any]]:
        """
        Generate complete source annotation block for schema compliance.

        Args:
            cell_type_name: Name of the transcriptomic cell type

        Returns:
            Complete source annotation dictionary or None if not found
        """
        return self.get_cell_type_annotation(cell_type_name)

    def validate_report_against_source(self, report_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Validate an entire mapping report against source annotation.

        Args:
            report_data: Complete mapping report data

        Returns:
            List of validation errors found
        """
        errors = []

        for mapping in report_data.get('mappings', []):
            cell_type_name = mapping.get('t_type_name')

            # Check if source annotation exists
            source_annotation = mapping.get('source_annotation')
            if not source_annotation:
                errors.append({
                    'cell_type': cell_type_name,
                    'error_type': 'missing_source_annotation',
                    'message': 'No source_annotation block found'
                })
                continue

            # Validate each evidence claim
            for classical_mapping in mapping.get('mappings', []):
                for evidence in classical_mapping.get('evidence', []):
                    if evidence['type'] == 'marker':
                        validation = self.validate_marker_evidence(cell_type_name, evidence['value'])
                        if not validation['validated']:
                            errors.append({
                                'cell_type': cell_type_name,
                                'error_type': 'invalid_marker_evidence',
                                'evidence_value': evidence['value'],
                                'message': validation['validation_notes']
                            })
                    elif evidence['type'] == 'location':
                        validation = self.validate_location_evidence(cell_type_name, evidence['value'])
                        if not validation['validated']:
                            errors.append({
                                'cell_type': cell_type_name,
                                'error_type': 'invalid_location_evidence',
                                'evidence_value': evidence['value'],
                                'message': validation['validation_notes']
                            })

        return errors


def create_validated_evidence(validator: AnnotationValidator,
                            cell_type_name: str,
                            evidence_type: str,
                            evidence_value: str,
                            supporting_references: List[Dict] = None) -> Dict[str, Any]:
    """
    Create an evidence entry with automatic validation.

    Args:
        validator: AnnotationValidator instance
        cell_type_name: Name of the transcriptomic cell type
        evidence_type: Type of evidence (marker, location, neurotransmitter, etc.)
        evidence_value: Value of the evidence
        supporting_references: Optional supporting references

    Returns:
        Complete evidence dictionary with validation
    """
    # Validate based on evidence type
    if evidence_type == 'marker':
        validation = validator.validate_marker_evidence(cell_type_name, evidence_value)
    elif evidence_type == 'location':
        validation = validator.validate_location_evidence(cell_type_name, evidence_value)
    elif evidence_type == 'neurotransmitter':
        validation = validator.validate_neurotransmitter_evidence(cell_type_name, evidence_value)
    else:
        # For other types, assume valid but mark as inferred
        validation = {
            'validated': True,
            'validation_method': 'inferred',
            'source_field': evidence_type,
            'validation_notes': f'Evidence type {evidence_type} assumed valid'
        }

    return {
        'type': evidence_type,
        'value': evidence_value,
        'source_validation': validation,
        'supporting_references': supporting_references or []
    }