# TestNewProject Cell Type Mapping Project

## Overview

Neuronal cell type mapping project for the TestNewProject dataset.

**Created**: 2025-10-29
**Cell Type Category**: neuronal

## Project Structure

- **Annotations/**: Cell type annotation files (Excel/CSV)
- **DeepSearch_results/**: Literature synthesis results (Markdown files)
- **References/**: Downloaded reference papers (PDF files)
- **Reports/**: Generated mapping reports (JSON/YAML)
- **Data/**: Source transcriptomic data (gitignored)
- **Agent_Workspace/**: Pipeline execution workspace

## Data Requirements

### Annotation Files

Place your cell type annotation files in the `Annotations/` directory. Supported formats:

- **Excel**: `.xlsx` files with cell type annotations
- **CSV**: `.csv` files with standardized column headers

Required columns for annotation files:
- `cell_type_name` or `cluster_id`: Unique identifier for each cell type
- `markers`: Gene markers (comma-separated)
- `anatomical_location`: Brain region or anatomical location
- `neurotransmitter`: Predicted neurotransmitter (optional)

### Suggested Markers for Neuronal Types

Slc17a7, Gad1, Gad2, Chat, Th, Tph2

### Common Anatomical Regions

cortex, hippocampus, striatum, midbrain, brainstem

### Expected Classical Types

Excitatory neurons, Inhibitory neurons, Dopaminergic neurons, Cholinergic neurons

## Running the Pipeline

1. **Add annotation files** to `Annotations/`
2. **Run DeepSearch** to gather literature evidence
3. **Execute mapping pipeline**:
   ```bash
   # From project root
   python scripts/run_llm_pipeline.py --project TestNewProject
   ```

## Generated Outputs

- `Reports/`: Final mapping reports in JSON/YAML format
- `Agent_Workspace/`: Intermediate generation and validation files
- Pipeline logs and execution context

## Next Steps

1. Add your transcriptomic data annotation files to `Annotations/`
2. Review and customize the prompts in `DeepSearch_results/`
3. Run the iterative mapping pipeline
4. Review generated mappings in `Reports/`

