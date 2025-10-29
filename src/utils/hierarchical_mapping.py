"""
Hierarchical Mapping Framework for SCELLECTOR

This module provides a generic framework for handling hierarchical cell type annotations
and mapping classical cell types at appropriate taxonomic levels.

Key Features:
- Auto-detects annotation hierarchy from column names
- Maps classical types to optimal hierarchical level
- Handles varying level names across datasets
- Supports flexible mapping strategies
"""

import pandas as pd
import json
from typing import Dict, List, Optional, Tuple, Set
from pathlib import Path
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class HierarchyLevel:
    """Represents a level in the taxonomic hierarchy"""
    level_name: str
    id_column: str
    label_column: str
    unique_count: int
    sample_values: List


@dataclass
class MappingCandidate:
    """Represents a potential mapping target at a specific hierarchical level"""
    level: str
    target_id: str
    target_label: str
    markers: List[str]
    anatomical_regions: List[str]
    member_clusters: List[str]


class HierarchicalAnnotationParser:
    """Parses hierarchical cell type annotations generically"""

    def __init__(self, annotation_file_path: str):
        self.annotation_file_path = Path(annotation_file_path)
        self.df = None
        self.hierarchy_levels = []
        self.hierarchy_map = {}

    def load_and_analyze(self) -> Dict:
        """Load annotation file and analyze hierarchical structure"""
        try:
            if self.annotation_file_path.suffix == '.xlsx':
                self.df = pd.read_excel(self.annotation_file_path)
            elif self.annotation_file_path.suffix == '.csv':
                self.df = pd.read_csv(self.annotation_file_path)
            else:
                raise ValueError(f"Unsupported file format: {self.annotation_file_path.suffix}")

            logger.info(f"Loaded {len(self.df)} entries from {self.annotation_file_path.name}")

            # Detect hierarchy levels
            self._detect_hierarchy_levels()

            # Build hierarchy relationships
            self._build_hierarchy_map()

            return self._get_analysis_summary()

        except Exception as e:
            logger.error(f"Failed to load annotation file: {e}")
            raise

    def _detect_hierarchy_levels(self):
        """Auto-detect hierarchical levels from column names"""

        # Common patterns for hierarchical levels
        level_patterns = [
            ('class', ['class_id', 'class_label']),
            ('subclass', ['subclass_id', 'subclass_label']),
            ('supertype', ['supertype_id', 'supertype_label']),
            ('cluster', ['cluster_id', 'cluster_id_label']),
            ('type', ['type_id', 'type_label']),
            ('subtype', ['subtype_id', 'subtype_label'])
        ]

        detected_levels = []

        for level_name, (id_col, label_col) in level_patterns:
            if id_col in self.df.columns and label_col in self.df.columns:
                unique_count = self.df[id_col].nunique()
                sample_values = sorted(self.df[id_col].unique())[:5]

                level = HierarchyLevel(
                    level_name=level_name,
                    id_column=id_col,
                    label_column=label_col,
                    unique_count=unique_count,
                    sample_values=sample_values
                )
                detected_levels.append(level)

        # Sort by granularity (class -> subclass -> supertype -> cluster)
        hierarchy_order = ['class', 'subclass', 'supertype', 'cluster', 'type', 'subtype']
        self.hierarchy_levels = sorted(detected_levels,
                                     key=lambda x: hierarchy_order.index(x.level_name)
                                     if x.level_name in hierarchy_order else 999)

        logger.info(f"Detected {len(self.hierarchy_levels)} hierarchy levels: "
                   f"{[level.level_name for level in self.hierarchy_levels]}")

    def _build_hierarchy_map(self):
        """Build mapping between different hierarchical levels"""
        if len(self.hierarchy_levels) < 2:
            return

        # Build relationships from least granular to most granular
        self.hierarchy_map = {}

        for i, level in enumerate(self.hierarchy_levels):
            self.hierarchy_map[level.level_name] = {}

            for _, row in self.df.iterrows():
                level_id = row[level.id_column]
                level_label = row[level.label_column]

                if level_id not in self.hierarchy_map[level.level_name]:
                    self.hierarchy_map[level.level_name][level_id] = {
                        'label': level_label,
                        'children': set(),
                        'markers': self._extract_markers(row),
                        'anatomical_regions': self._extract_anatomical_regions(row)
                    }

                # Add children from more granular levels
                for j in range(i + 1, len(self.hierarchy_levels)):
                    child_level = self.hierarchy_levels[j]
                    child_id = row[child_level.id_column]
                    self.hierarchy_map[level.level_name][level_id]['children'].add(child_id)

    def _extract_markers(self, row) -> List[str]:
        """Extract marker genes from annotation row"""
        marker_columns = [col for col in self.df.columns if 'marker' in col.lower()]
        markers = []

        for col in marker_columns:
            if col in row and pd.notna(row[col]):
                marker_str = str(row[col])
                if marker_str and marker_str != 'nan':
                    # Split on common separators
                    markers.extend([m.strip() for m in marker_str.replace(',', ';').split(';')])

        return list(set([m for m in markers if m and len(m) > 1]))

    def _extract_anatomical_regions(self, row) -> List[str]:
        """Extract anatomical regions from annotation row"""
        region_columns = ['anatomical_annotation', 'CCF_acronym.freq', 'CCF_broad.freq']
        regions = []

        for col in region_columns:
            if col in row and pd.notna(row[col]):
                region_str = str(row[col])
                if region_str and region_str != 'nan':
                    regions.extend([r.strip() for r in region_str.replace(',', ';').split(';')])

        return list(set([r for r in regions if r and len(r) > 1]))

    def _get_analysis_summary(self) -> Dict:
        """Get summary of hierarchical structure analysis"""
        return {
            'total_entries': len(self.df),
            'hierarchy_levels': [
                {
                    'level_name': level.level_name,
                    'unique_count': level.unique_count,
                    'sample_values': level.sample_values
                }
                for level in self.hierarchy_levels
            ],
            'hierarchy_relationships': {
                level_name: {
                    str(level_id): {
                        'label': info['label'],
                        'children_count': len(info['children']),
                        'marker_count': len(info['markers'])
                    }
                    for level_id, info in level_data.items()
                }
                for level_name, level_data in self.hierarchy_map.items()
            }
        }

    def get_mapping_candidates(self, target_level: Optional[str] = None) -> List[MappingCandidate]:
        """Get potential mapping targets at specified or optimal hierarchical level"""

        if not self.hierarchy_levels:
            logger.warning("No hierarchy levels detected")
            return []

        # If no target level specified, use most appropriate level
        if target_level is None:
            target_level = self._determine_optimal_level()

        if target_level not in self.hierarchy_map:
            logger.warning(f"Target level '{target_level}' not found in hierarchy")
            return []

        candidates = []
        level_data = self.hierarchy_map[target_level]

        for level_id, info in level_data.items():
            candidate = MappingCandidate(
                level=target_level,
                target_id=str(level_id),
                target_label=info['label'],
                markers=info['markers'],
                anatomical_regions=info['anatomical_regions'],
                member_clusters=list(info['children']) if info['children'] else [str(level_id)]
            )
            candidates.append(candidate)

        return candidates

    def _determine_optimal_level(self) -> str:
        """Determine optimal hierarchical level for mapping based on granularity"""

        if not self.hierarchy_levels:
            return 'cluster'

        # Heuristic: choose level with reasonable granularity (5-50 unique values)
        for level in self.hierarchy_levels:
            if 5 <= level.unique_count <= 50:
                return level.level_name

        # Fallback to middle level or cluster level
        if len(self.hierarchy_levels) >= 3:
            return self.hierarchy_levels[1].level_name  # Second level (usually subclass)
        else:
            return self.hierarchy_levels[-1].level_name  # Most granular


class ClassicalTypeMatcher:
    """Matches classical cell types to hierarchical annotation targets"""

    def __init__(self, classical_types_file: str):
        self.classical_types_file = Path(classical_types_file)
        self.classical_types = {}
        self.load_classical_types()

    def load_classical_types(self):
        """Load classical cell type definitions"""
        try:
            with open(self.classical_types_file, 'r') as f:
                data = json.load(f)
                # Support both new generic format and legacy astrocyte format
                if 'classical_cell_types' in data:
                    self.classical_types = data['classical_cell_types']
                elif 'classical_astrocyte_types' in data:
                    # Legacy support
                    self.classical_types = data['classical_astrocyte_types']
                else:
                    self.classical_types = []
            logger.info(f"Loaded {len(self.classical_types)} classical cell types")
        except Exception as e:
            logger.error(f"Failed to load classical types: {e}")
            raise

    def match_candidates_to_classical_types(self,
                                          candidates: List[MappingCandidate],
                                          target_level: str) -> List[Dict]:
        """Match annotation candidates to appropriate classical types"""

        mappings = []

        # Filter classical types appropriate for target level
        appropriate_classical_types = [
            ct for ct in self.classical_types
            if ct.get('type_level') == target_level or ct.get('type_level') == 'functional_state'
        ]

        for candidate in candidates:
            best_matches = self._find_best_classical_matches(candidate, appropriate_classical_types)

            for classical_type in best_matches:
                mapping = {
                    'annotation_target': {
                        'level': candidate.level,
                        'id': candidate.target_id,
                        'label': candidate.target_label,
                        'markers': candidate.markers,
                        'anatomical_regions': candidate.anatomical_regions,
                        'member_clusters': candidate.member_clusters
                    },
                    'classical_type': classical_type,
                    'mapping_confidence': self._calculate_confidence(candidate, classical_type)
                }
                mappings.append(mapping)

        return mappings

    def _find_best_classical_matches(self,
                                   candidate: MappingCandidate,
                                   classical_types: List[Dict]) -> List[Dict]:
        """Find best matching classical types for a candidate"""

        matches = []

        for classical_type in classical_types:
            confidence = self._calculate_confidence(candidate, classical_type)

            # Include matches with reasonable confidence
            if confidence > 0.3:
                matches.append(classical_type)

        # Sort by confidence and return top matches
        matches.sort(key=lambda x: self._calculate_confidence(candidate, x), reverse=True)
        return matches[:3]  # Top 3 matches

    def _calculate_confidence(self,
                            candidate: MappingCandidate,
                            classical_type: Dict) -> float:
        """Calculate mapping confidence based on markers and anatomy"""

        confidence = 0.0

        # Marker overlap
        classical_markers = classical_type.get('key_markers', [])
        if classical_markers and candidate.markers:
            marker_overlap = len(set(classical_markers) & set(candidate.markers))
            marker_score = marker_overlap / len(classical_markers)
            confidence += marker_score * 0.6

        # Anatomical location match
        classical_locations = classical_type.get('anatomical_locations', [])
        if classical_locations and candidate.anatomical_regions:
            location_overlap = any(
                any(loc.lower() in region.lower() for region in candidate.anatomical_regions)
                for loc in classical_locations
            )
            if location_overlap:
                confidence += 0.4

        # Label similarity (basic string matching)
        if 'classical_type_name' in classical_type:
            classical_name = classical_type['classical_type_name'].lower()
            candidate_label = candidate.target_label.lower()

            # Check for key terms overlap (generic approach)
            classical_words = set(classical_name.split())
            candidate_words = set(candidate_label.split())
            word_overlap = len(classical_words & candidate_words)
            if word_overlap > 0:
                confidence += min(0.2, word_overlap * 0.1)

        return min(confidence, 1.0)


def create_hierarchical_mapping_strategy(annotation_file: str,
                                        classical_types_file: str,
                                        output_file: str) -> Dict:
    """
    Create a hierarchical mapping strategy for the given annotation file

    Args:
        annotation_file: Path to hierarchical annotation file
        classical_types_file: Path to classical cell type definitions
        output_file: Path to save mapping strategy

    Returns:
        Dictionary containing the mapping strategy
    """

    # Parse hierarchical annotations
    parser = HierarchicalAnnotationParser(annotation_file)
    analysis = parser.load_and_analyze()

    # Get mapping candidates at different levels
    mapping_strategies = {}

    for level in parser.hierarchy_levels:
        candidates = parser.get_mapping_candidates(level.level_name)

        # Match to classical types
        matcher = ClassicalTypeMatcher(classical_types_file)
        mappings = matcher.match_candidates_to_classical_types(candidates, level.level_name)

        mapping_strategies[level.level_name] = {
            'level_info': {
                'unique_count': level.unique_count,
                'total_candidates': len(candidates)
            },
            'mappings': mappings
        }

    strategy = {
        'annotation_analysis': analysis,
        'mapping_strategies': mapping_strategies,
        'recommended_strategy': _recommend_mapping_strategy(mapping_strategies),
        'generated_timestamp': str(pd.Timestamp.now())
    }

    # Save strategy
    with open(output_file, 'w') as f:
        json.dump(strategy, f, indent=2, default=str)

    logger.info(f"Hierarchical mapping strategy saved to {output_file}")
    return strategy


def _recommend_mapping_strategy(mapping_strategies: Dict) -> Dict:
    """Recommend optimal mapping strategy based on analysis"""

    recommendations = []

    for level_name, strategy in mapping_strategies.items():
        level_info = strategy['level_info']
        mappings = strategy['mappings']

        # Calculate metrics
        total_candidates = level_info['total_candidates']
        mapped_candidates = len([m for m in mappings if m['mapping_confidence'] > 0.5])
        coverage = mapped_candidates / total_candidates if total_candidates > 0 else 0

        avg_confidence = sum(m['mapping_confidence'] for m in mappings) / len(mappings) if mappings else 0

        recommendation_score = coverage * 0.6 + avg_confidence * 0.4

        recommendations.append({
            'level': level_name,
            'total_candidates': total_candidates,
            'mapped_candidates': mapped_candidates,
            'coverage': coverage,
            'avg_confidence': avg_confidence,
            'recommendation_score': recommendation_score
        })

    # Sort by recommendation score
    recommendations.sort(key=lambda x: x['recommendation_score'], reverse=True)

    return {
        'primary_level': recommendations[0]['level'] if recommendations else 'cluster',
        'level_recommendations': recommendations,
        'strategy_notes': "Map at the level with highest coverage and confidence balance"
    }


if __name__ == "__main__":
    # Test the hierarchical mapping framework with command line arguments
    import sys
    if len(sys.argv) >= 4:
        annotation_file = sys.argv[1]
        classical_types_file = sys.argv[2]
        output_file = sys.argv[3]

        strategy = create_hierarchical_mapping_strategy(annotation_file, classical_types_file, output_file)
        print(f"Created hierarchical mapping strategy with {len(strategy['mapping_strategies'])} levels")
    else:
        print("Usage: python hierarchical_mapping.py <annotation_file> <classical_types_file> <output_file>")
        print("Example: python hierarchical_mapping.py Annotations/WMB_data.xlsx classical_types.json mapping_strategy.json")