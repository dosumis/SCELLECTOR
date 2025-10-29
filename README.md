# SCELLECTOR

A bioinformatics toolkit for mapping transcriptomic cell types (defined by reference single cell and spatial transcriptomics data) onto classical cell types (defined by structural and functional properties, connectivity and location).

## 2-Agent Iterative Validation System

SCELLECTOR implements a pragmatic 2-agent iterative validation pipeline that addresses real-world problems in cell type mapping:

- **Generator Agent**: Comprehensive mapping generation from DeepSearch literature and source annotations
- **Validator Agent**: Systematic completeness, accuracy, and schema validation
- **Iterative Cycles**: Early error detection and correction through multiple validation cycles
- **Generic Framework**: Works with any cell type mapping project under `Projects/`

## Overview

CELLECTOR provides structured workflows for:

1. **Cell Type Mapping**: Map transcriptomic types to classical cell types with evidence-based validation
2. **Evidence Validation**: Support transcriptomic evidence only (markers, location, neurotransmitters, neuropeptides, annotation transfer)
3. **Analysis Suggestions**: Generate hypotheses for further computational validation
4. **Standardized Output**: JSON schema-based structured results for reproducible research

## Project Structure

```
SCELLECTOR/
├── src/                    # Source code
│   ├── agents/            # 2-Agent iterative pipeline
│   │   ├── iterative_pipeline.py    # Main pipeline implementation
│   │   ├── agent_prompts.py         # Structured agent prompts
│   │   └── __init__.py
│   └── utils/             # Utility modules
│       ├── schema_validator.py      # Schema validation tools
│       ├── annotation_validator.py  # Source annotation validation
│       └── __init__.py
├── tests/                 # Test suite
│   ├── test_data/        # Test data files
│   └── test_schema_validation.py
├── Schema/               # JSON schema definitions
│   └── celltype_mapping_schema.json
├── Projects/            # Individual mapping projects
│   └── Astrocytes/      # Example project structure
│       ├── README.md   # Project description
│       ├── Annotations/  # Extended annotations (e.g., WMB_Astrocytes.xlsx)
│       ├── Data/        # Raw data (gitignored)
│       ├── DeepSearch_results/  # Literature search results (.md files)
│       ├── References/  # Downloaded papers
│       ├── Reports/     # Schema-compliant mapping outputs
│       └── Agent_Workspace/  # Pipeline execution workspace
├── run_pipeline.py     # Generic pipeline runner
├── test_pipeline.py   # Pipeline integration tests
├── README.md          # This file
├── CLAUDE.md         # Project instructions and context
├── AGENT_INSTRUCTIONS.md  # Detailed validation protocols
├── Planning.md       # Implementation planning and roadmap
├── pyproject.toml   # Project dependencies
└── .gitignore       # Git ignore rules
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
   cd SCELLECTOR
   ```

2. **Set up virtual environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\\Scripts\\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -e .
   ```

## Usage

### Running the 2-Agent Iterative Pipeline

The main way to use SCELLECTOR is through the generic pipeline runner:

```bash
# Activate virtual environment
source .venv/bin/activate

# Run pipeline for any project under Projects/
python run_pipeline.py <project_name> [max_cycles]

# Examples:
python run_llm_pipeline.py Astrocytes
python run_llm_pipeline.py Neurons 5
python run_llm_pipeline.py Microglia 2
```

#### Pipeline Arguments:
- `project_name`: Name of the project directory under `Projects/`
- `max_cycles`: Maximum validation cycles (default: 3)

### Project Requirements

For the pipeline to work, your project directory must contain:

1. **DeepSearch_results/**: Markdown files with literature synthesis
2. **Annotations/**: Excel/CSV files with cell type annotations
3. **Agent_Workspace/**: Created automatically for pipeline execution

### Pipeline Output

The pipeline generates outputs in two locations:

#### Main Results (`Projects/{project_name}/Reports/`):
- **`{project}_mappings_validated_{timestamp}.json`**: Complete validated mappings (when validation passes)
- **`{project}_mappings_draft_{timestamp}.json`**: Draft mappings with remaining issues
- **`{project}_summary_{timestamp}.txt`**: Human-readable summary report with validation status

#### Debug Files (`Projects/{project_name}/Agent_Workspace/`):
- **Generated mappings**: JSON files from each cycle
- **Validation reports**: Detailed validation results and improvement requests
- **Pipeline logs**: Execution metadata and statistics
- **Prompts**: Agent prompts for transparency and debugging
- **Task contexts**: Files for Task tool integration

**Status Indicators**:
- `VALIDATED`: All validation checks passed, ready for publication
- `DRAFT`: Validation incomplete, check summary for remaining issues

### Pipeline Process

1. **Generator Agent**:
   - Reads ALL DeepSearch results and annotation files
   - Generates comprehensive mappings for ALL annotated cell types
   - Validates evidence against source annotations
   - Follows JSON schema requirements exactly

2. **Validator Agent**:
   - Checks completeness (all cell types mapped?)
   - Validates accuracy (evidence matches sources?)
   - Ensures schema compliance (JSON structure correct?)
   - Generates specific improvement requests

3. **Iterative Cycles**:
   - Up to 3 cycles of generation → validation → feedback
   - Early exit when all validation checks pass
   - Clear improvement requests for next cycle

### Manual Schema Validation

For standalone validation without the pipeline:

```python
from src.utils.schema_validator import CellTypeMappingValidator

# Load and validate mapping data
validator = CellTypeMappingValidator("Schema/celltype_mapping_schema.json")
is_valid = validator.is_valid(your_mapping_data)

if not is_valid:
    errors = validator.validate_with_errors(your_mapping_data)
    print("Validation errors:", errors)
```

## Testing

Run the test suite:

```bash
source .venv/bin/activate
python -m pytest tests/ -v
```

Test the 2-agent pipeline integration:

```bash
source .venv/bin/activate
python test_pipeline.py
```

The test suite includes:
- Schema validation tests
- Mock data validation
- Evidence type restriction verification
- Utility function testing
- 2-agent pipeline integration tests

## Project Workflow

### Setting up a New Project

1. **Create Project Directory**:
   ```bash
   mkdir Projects/YourCellType
   cd Projects/YourCellType
   ```

2. **Add Required Directories**:
   ```bash
   mkdir Annotations DeepSearch_results References Reports Data
   ```

3. **Add Data Files**:
   - Place Excel/CSV annotation files in `Annotations/`
   - Place DeepSearch markdown results in `DeepSearch_results/`
   - Add any reference PDFs to `References/`

4. **Run Pipeline**:
   ```bash
   cd ../..  # Back to SCELLECTOR root
   python run_pipeline.py YourCellType
   ```

### Complete Workflow

1. **Literature Search**: Use DeepSearch to gather relevant cell type literature
2. **Data Preparation**: Extract and format transcriptomic annotations
3. **Pipeline Execution**: Run 2-agent iterative validation
4. **Result Review**: Check validation reports and pipeline outputs
5. **Iteration**: Address any validation issues through additional cycles
6. **Analysis**: Use suggested analyses for experimental validation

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
- Dependencies managed in `pyproject.toml`:
  - jsonschema (schema validation)
  - pytest (testing)
  - pyyaml (YAML processing)
  - pandas (data processing)
  - openpyxl (Excel file support)

## License

[Add license information]

## Citation

[Add citation information when published]