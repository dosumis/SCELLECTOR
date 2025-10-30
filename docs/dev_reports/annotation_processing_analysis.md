# SCELLECTOR Annotation Processing: Complete Technical Analysis

## Overview

This document provides a comprehensive analysis of how SCELLECTOR processes cell type annotations, including code structure, configuration assumptions, and data flow.

## 1. File Discovery & Location

### Directory Structure
```
data/projects/{ProjectName}/
├── Annotations/
│   ├── WMB_Astrocytes.xlsx        # Primary annotation file (preferred)
│   ├── WMB_Astrocytes.csv         # Fallback format
│   ├── source_annotation_*.json   # Processed JSON files
│   └── ...
```

### Discovery Logic
**Class**: `IterativeValidationPipeline`
**Method**: `_find_annotation_file() -> Optional[Path]`

```python
def _find_annotation_file(self) -> Optional[Path]:
    annotation_dir = self.project_path / "Annotations"

    # Look for Excel files first (preferred)
    excel_files = list(annotation_dir.glob("*.xlsx"))
    if excel_files:
        return excel_files[0]

    # Fall back to CSV files
    csv_files = list(annotation_dir.glob("*.csv"))
    return csv_files[0] if csv_files else None
```

**Supported Formats**:
- `.xlsx` (preferred - handles complex data better)
- `.csv` (fallback - simpler but may lose formatting)

## 2. Source Data Structure Assumptions

### WMB (Whole Mouse Brain) Format Expectations

SCELLECTOR expects annotation files to follow the Allen Brain Atlas Whole Mouse Brain format with these key columns:

#### Primary Identifiers
- **`cluster_id`**: Unique numeric identifier (e.g., 5207, 5208)
- **`cluster_id_label`**: Human-readable cell type name (e.g., "5207 Astro-CB NN_1")

#### Hierarchical Structure
```
class_label → subclass_label → supertype_label → cluster_id_label
   ↓              ↓                ↓               ↓
"Astro-Epen" → "Astro-CB NN" → "Astro-CB NN_1" → "5207 Astro-CB NN_1"
```

#### Marker Gene Columns
- **`cluster.markers.combo`**: Primary marker genes (comma-separated)
- **`nt.markers`**: Neurotransmitter-related markers
- **`merfish.markers.combo`**: MERFISH-validated markers
- **`cluster.TF.markers.combo`**: Transcription factor markers

#### Anatomical Information
- **`anatomical_annotation`**: Primary anatomical location (e.g., "CB", "MB HB pia")
- **`CCF_broad.freq`**: Region frequencies (e.g., "CB:0.65,NA:0.34")
- **`CCF_acronym.freq`**: Detailed region breakdown with percentages

#### Neurochemical Properties
- **`nt_type_label`**: Neurotransmitter prediction
- **`np.markers`**: Neuropeptide markers (comma-separated)

### Example Data Row
```csv
cluster_id,cluster_id_label,anatomical_annotation,cluster.markers.combo,nt_type_label,CCF_broad.freq
5207,"5207 Astro-CB NN_1","CB","Dao,Efemp1,Aqp4,Cyp26b1,Dach1",,"CB:0.65,NA:0.34"
```

## 3. Processing Pipeline Classes & Methods

### A. File Reading (`IterativeValidationPipeline`)

**Location**: `scellector/agents/iterative_pipeline.py`

```python
class IterativeValidationPipeline:
    def _find_annotation_file(self) -> Optional[Path]:
        """Discovers annotation files in project/Annotations/"""

    def _get_annotated_cell_types(self) -> List[str]:
        """Extracts cell type names from cluster_id_label column"""

    def _read_annotation_data(self) -> Dict[str, Dict]:
        """Reads processed JSON files (source_annotation_*.json)"""
```

### B. Validation (`AnnotationValidator`)

**Location**: `scellector/utils/annotation_validator.py`

```python
class AnnotationValidator:
    def _load_annotation_data(self) -> pd.DataFrame:
        """Loads raw Excel/CSV using pandas"""

    def get_cell_type_annotation(self, cell_type_name: str) -> Optional[Dict]:
        """Extracts complete annotation for one cell type"""

    def validate_marker_evidence(self, cell_type: str, marker: str) -> Dict:
        """Validates marker against source data"""

    def validate_location_evidence(self, cell_type: str, region: str) -> Dict:
        """Validates anatomical region claims"""

    def validate_neurotransmitter_evidence(self, cell_type: str, nt: str) -> Dict:
        """Validates neurotransmitter predictions"""
```

### C. Hierarchical Analysis (`HierarchicalAnnotationParser`)

**Location**: `scellector/utils/hierarchical_mapping.py`

```python
class HierarchicalAnnotationParser:
    def _detect_hierarchy_levels(self):
        """Auto-detects class/subclass/supertype/cluster levels"""

    def _build_hierarchy_map(self):
        """Builds parent-child relationships"""

    def get_hierarchical_groups(self, level: str) -> Dict:
        """Groups cell types by hierarchical level"""
```

## 4. Data Processing Flow

### Step 1: Raw File → Pandas DataFrame

```python
def _load_annotation_data(self) -> pd.DataFrame:
    if self.annotation_file_path.endswith('.xlsx'):
        df = pd.read_excel(self.annotation_file_path)
    elif self.annotation_file_path.endswith('.csv'):
        df = pd.read_csv(self.annotation_file_path)
    else:
        raise ValueError(f"Unsupported file format: {self.annotation_file_path}")
```

### Step 2: Extract Cell Type Data

```python
def get_cell_type_annotation(self, cell_type_name: str) -> Optional[Dict]:
    # Find matching row
    matches = self.annotation_data[
        self.annotation_data['cluster_id_label'] == cell_type_name
    ]

    row = matches.iloc[0]

    # Extract marker genes (comma-separated columns)
    markers = []
    for col in ['cluster.markers.combo', 'nt.markers', 'merfish.markers.combo']:
        if pd.notna(row[col]) and str(row[col]).strip():
            marker_values = str(row[col]).split(',')
            markers.extend([m.strip() for m in marker_values if m.strip()])

    # Parse anatomical regions with percentages
    anatomical_regions = self._parse_ccf_frequencies(row['CCF_broad.freq'])

    return {
        'cluster_id': row['cluster_id'],
        'markers': markers,
        'anatomical_regions': anatomical_regions,
        'neurotransmitter': row.get('nt_type_label'),
        'neuropeptides': self._extract_neuropeptides(row)
    }
```

### Step 3: Generate JSON Annotation Files

**Output Format**: `source_annotation_{cluster_id}_{label}.json`

```json
{
  "cluster_id": 5207,
  "markers": ["Dao", "Efemp1", "Aqp4", "Cyp26b1", "Dach1"],
  "anatomical_regions": [
    {"region_name": "CB", "percentage": 65.0},
    {"region_name": "NA", "percentage": 34.0}
  ],
  "neurotransmitter": null,
  "neuropeptides": ["Agt"],
  "annotation_source": "WMB_Astrocytes.xlsx",
  "validation_timestamp": "2025-10-27T11:08:29.247199Z"
}
```

## 5. Column Mapping & Assumptions

### Required Columns
| Column | Purpose | Example |
|--------|---------|---------|
| `cluster_id` | Unique identifier | 5207 |
| `cluster_id_label` | Cell type name | "5207 Astro-CB NN_1" |

### Expected Columns (Optional but Important)
| Column | Purpose | Format |
|--------|---------|--------|
| `cluster.markers.combo` | Primary markers | "Dao,Efemp1,Aqp4" |
| `anatomical_annotation` | Main location | "CB" |
| `CCF_broad.freq` | Region frequencies | "CB:0.65,NA:0.34" |
| `nt_type_label` | Neurotransmitter | "GABA" |
| `np.markers` | Neuropeptides | "Agt,Sst" |

### Hierarchical Columns (for Multi-level Analysis)
| Level | Column | Example |
|-------|--------|---------|
| 1 | `class_label` | "Astro-Epen" |
| 2 | `subclass_label` | "Astro-CB NN" |
| 3 | `supertype_label` | "Astro-CB NN_1" |
| 4 | `cluster_id_label` | "5207 Astro-CB NN_1" |

## 6. Evidence Validation System

### Validation Methods

```python
def validate_marker_evidence(self, cell_type: str, marker: str) -> Dict:
    """
    Returns validation result:
    - exact_match: Gene found exactly as provided
    - fuzzy_match: Case-insensitive match found
    - not_found: Gene not in source annotation
    """

def validate_location_evidence(self, cell_type: str, region: str) -> Dict:
    """
    Returns validation result:
    - exact_match: Region found exactly
    - partial_match: Substring match found
    - not_found: Region not in source annotation
    """
```

### Source Validation Schema

```json
{
  "validated": true,
  "validation_method": "exact_match",
  "source_field": "markers",
  "validation_notes": null
}
```

**Validation Methods**:
- `exact_match`: Perfect match found
- `fuzzy_match`: Case-insensitive or partial match
- `not_found`: Evidence not supported by source
- `inferred`: Evidence assumed valid but not directly validated

## 7. Configuration & Assumptions

### File Format Assumptions
- **Encoding**: UTF-8 (pandas default)
- **Header**: First row contains column names
- **Multi-value Fields**: Comma-separated values (e.g., "Gfap,Aqp4,S100b")
- **Percentage Format**: Either "Region:0.65" or "Region (65%)"
- **Missing Values**: Empty strings, null, or NaN handled gracefully

### Data Quality Assumptions
- **Unique Cluster IDs**: Each cluster_id appears only once
- **Standard Gene Nomenclature**: Mouse gene symbols following MGI standards
- **Allen Brain Atlas Regions**: Anatomical regions follow ABA nomenclature
- **Single Primary File**: One main annotation file per project
- **Consistent Formatting**: All rows follow same column structure

### Processing Limitations
- **Species Specificity**: Assumes mouse data only
- **Fixed Column Names**: No custom column mapping support
- **No Data Normalization**: Values taken as-is from source
- **Basic Hierarchy Validation**: Simple parent-child relationship checks
- **Memory Constraints**: Entire annotation file loaded into memory

## 8. Integration with Pipeline

### Generator Agent Usage
```python
# In GeneratorAgent._generate_mappings()
annotation_data = self._read_annotation_data()
for cluster_id, annotation in annotation_data.items():
    # Use annotation data for context and validation
    t_type_name = self._extract_cell_type_name(annotation)
    mappings.append(self._synthesize_classical_mappings(
        t_type_name,
        annotation['markers'],
        annotation['anatomical_regions']
    ))
```

### Validator Agent Usage
```python
# In ValidatorAgent.validate_mappings()
validator = AnnotationValidator(self.annotation_file)
for mapping in mappings['mappings']:
    for evidence in mapping['evidence']:
        if evidence['type'] == 'marker':
            validation = validator.validate_marker_evidence(
                mapping['t_type_name'],
                evidence['value']
            )
            if not validation['validated']:
                issues.append(f"Invalid marker: {evidence['value']}")
```

## 9. Error Handling & Diagnostics

### Common Issues
1. **Missing Annotation File**: Pipeline continues but warns about limited validation
2. **Malformed CSV/Excel**: Detailed error logging with file path and line numbers
3. **Missing Expected Columns**: Graceful degradation with warnings
4. **Invalid Gene Symbols**: Flagged during validation phase
5. **Encoding Issues**: Handled by pandas with fallback encodings

### Diagnostic Output
```python
logger.info(f"Loaded annotation data with {len(df)} rows from {file_path}")
logger.warning(f"No exact match found for cell type: {cell_type_name}")
logger.error(f"Failed to read annotation file {annotation_file}: {e}")
```

## 10. Future Improvements

### Potential Enhancements
1. **Multi-species Support**: Configurable gene nomenclature
2. **Custom Column Mapping**: User-defined column name mappings
3. **Data Validation**: Schema validation for input files
4. **Incremental Loading**: Support for large annotation files
5. **Fuzzy Matching**: Advanced string matching for gene symbols
6. **Hierarchy Validation**: Comprehensive parent-child consistency checks

This annotation processing system provides robust validation and integration while maintaining flexibility for different data sources and formats.