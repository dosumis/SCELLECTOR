# CELLECTOR

A bioinformatics toolkit for mapping transcriptomic cell types (defined by reference single cell and spatial transcriptomics data) onto classical cell types (defined by structural and functional properties, connectivity and location).

## Overview

CELLECTOR provides structured workflows for:

1. **Cell Type Mapping**: Map transcriptomic types to classical cell types with evidence-based validation
2. **Evidence Validation**: Support transcriptomic evidence only (markers, location, neurotransmitters, neuropeptides, annotation transfer)
3. **Analysis Suggestions**: Generate hypotheses for further computational validation
4. **Standardized Output**: JSON schema-based structured results for reproducible research

## Project Structure

```
CELLECTOR/
├── src/                    # Source code
│   └── utils/             # Utility modules
│       ├── schema_validator.py  # Schema validation tools
│       └── __init__.py
├── tests/                 # Test suite
│   ├── test_data/        # Test data files
│   └── test_schema_validation.py
├── Schema/               # JSON schema definitions
│   └── celltype_mapping_schema.json
├── Projects/            # Individual mapping projects
│   └── striatum/       # Example project structure
│       ├── README.md   # Project description
│       ├── Annotations/  # Extended annotations
│       ├── Data/        # Raw data (gitignored)
│       ├── DeepSearch_results/  # Literature search results
│       ├── References/  # Downloaded papers
│       └── Reports/     # Analysis outputs
├── README.md           # This file
├── CLAUDE.md          # Project instructions and context
└── .gitignore         # Git ignore rules
```

## Key Features

### Transcriptomic Evidence Types
- **Marker**: Gene expression levels/patterns
- **Location**: Spatial position from spatial transcriptomics
- **Neurotransmitter**: Predicted neurotransmitter from marker expression
- **Neuropeptide**: Neuropeptide gene expression
- **Annotation Transfer**: Mappings from other transcriptomic datasets

### Schema Validation
- Comprehensive JSON schema for structured output
- Built-in validation utilities
- Support for contradictory evidence tracking
- Analysis suggestion framework

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd CELLECTOR
   ```

2. **Set up virtual environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\\Scripts\\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install pytest jsonschema
   ```

## Usage

### Basic Schema Validation

```python
from src.utils.schema_validator import CellTypeMappingValidator

# Load and validate mapping data
validator = CellTypeMappingValidator("Schema/celltype_mapping_schema.json")
is_valid = validator.is_valid(your_mapping_data)

if not is_valid:
    errors = validator.validate_with_errors(your_mapping_data)
    print("Validation errors:", errors)
```

### Creating Mapping Data

```python
from src.utils.schema_validator import (
    create_empty_mapping_template,
    add_mapping_to_data,
    create_evidence_entry,
    create_reference_entry
)

# Create new mapping
data = create_empty_mapping_template()
data = add_mapping_to_data(data, "Neuron_Type_Name", "TYPE_ID_001")

# Add evidence
evidence = create_evidence_entry(
    "marker",
    "Slc17a7",
    [create_reference_entry(
        "Paper title",
        "Authors et al.",
        "Authors et al., 2023"
    )]
)
```

## Testing

Run the test suite:

```bash
source .venv/bin/activate
python -m pytest tests/ -v
```

The test suite includes:
- Schema validation tests
- Mock data validation
- Evidence type restriction verification
- Utility function testing

## Project Workflow

1. **Create Project**: Set up new project folder under `Projects/`
2. **Gather Data**: Add transcriptomic annotations and DeepSearch results
3. **Generate Mappings**: Use schema-compliant tools to create mappings
4. **Validate Results**: Run validation against JSON schema
5. **Analyze**: Generate suggested analyses for hypothesis testing

## Schema Details

The JSON schema enforces:
- Required fields for transcriptomic and classical type names
- Evidence categorization limited to transcriptomic methods
- Reference formatting with miniref requirement
- Structured analysis suggestions

See `Schema/celltype_mapping_schema.json` for complete specification.

## Contributing

1. Follow test-driven development practices
2. All code should live under `src/`
3. Add comprehensive tests for new functionality
4. Validate against schema before submitting
5. Update documentation for API changes

## Requirements

- Python 3.11+
- jsonschema
- pytest (for testing)

## License

[Add license information]

## Citation

[Add citation information when published]