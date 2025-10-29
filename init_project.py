#!/usr/bin/env python3
"""
Project Initialization Tool for SCELLECTOR

Creates standardized project directories and templates for new cell type mapping projects.

Usage:
    python init_project.py <project_name> [cell_type]

Examples:
    python init_project.py Neurons
    python init_project.py Microglia glial
    python init_project.py InterneuronSubtypes neuronal
"""

import sys
import argparse
from pathlib import Path
from datetime import datetime

# Project templates with cell type specific configurations
PROJECT_TEMPLATES = {
    "neuronal": {
        "description": "Neuronal cell type mapping project",
        "suggested_markers": ["Slc17a7", "Gad1", "Gad2", "Chat", "Th", "Tph2"],
        "suggested_regions": ["cortex", "hippocampus", "striatum", "midbrain", "brainstem"],
        "common_types": ["Excitatory neurons", "Inhibitory neurons", "Dopaminergic neurons", "Cholinergic neurons"]
    },
    "glial": {
        "description": "Glial cell type mapping project",
        "suggested_markers": ["Gfap", "S100b", "Olig1", "Olig2", "Cx3cr1", "P2ry12"],
        "suggested_regions": ["cortex", "white_matter", "corpus_callosum", "hippocampus"],
        "common_types": ["Astrocytes", "Oligodendrocytes", "Microglia", "OPCs"]
    },
    "mixed": {
        "description": "Mixed cell type mapping project",
        "suggested_markers": ["Gfap", "Slc17a7", "Gad1", "Olig2", "Cx3cr1"],
        "suggested_regions": ["cortex", "hippocampus", "striatum", "thalamus"],
        "common_types": ["Neurons", "Astrocytes", "Oligodendrocytes", "Microglia"]
    }
}

def create_project_directory(project_name: str) -> Path:
    """Create the main project directory"""
    project_path = Path("Projects") / project_name

    if project_path.exists():
        print(f"⚠️  Project directory '{project_path}' already exists")
        response = input("Do you want to continue and update existing project? (y/n): ")
        if response.lower() != 'y':
            print("Project initialization cancelled")
            sys.exit(1)

    project_path.mkdir(parents=True, exist_ok=True)
    print(f"📁 Created project directory: {project_path}")
    return project_path

def create_standard_directories(project_path: Path) -> None:
    """Create standard project subdirectories"""

    directories = [
        "Annotations",
        "DeepSearch_results",
        "References",
        "Reports",
        "Data",
        "Agent_Workspace"
    ]

    for dir_name in directories:
        dir_path = project_path / dir_name
        dir_path.mkdir(exist_ok=True)
        print(f"  📂 Created: {dir_name}/")

def create_readme(project_path: Path, project_name: str, cell_type: str) -> None:
    """Create project README.md with template"""

    template_info = PROJECT_TEMPLATES.get(cell_type, PROJECT_TEMPLATES["mixed"])

    readme_content = f"""# {project_name} Cell Type Mapping Project

## Overview

{template_info['description']} for the {project_name} dataset.

**Created**: {datetime.now().strftime('%Y-%m-%d')}
**Cell Type Category**: {cell_type}

## Project Structure

- **Annotations/**: Cell type annotation files (Excel/CSV)
- **DeepSearch_results/**: Literature synthesis results (Markdown files)
- **References/**: Downloaded reference papers (PDF files)
- **Reports/**: Generated mapping reports (JSON/YAML)
- **Data/**: Source transcriptomic data (gitignored)
- **Agent_Workspace/**: Pipeline execution workspace

## Data Requirements

### Annotation Files
Place your cell type annotation files in `Annotations/`:
- Excel (.xlsx) or CSV files with cell type metadata
- Required columns: cluster_id, markers, anatomical_regions
- Example: `{project_name}_annotations.xlsx`

### DeepSearch Results
Place literature synthesis files in `DeepSearch_results/`:
- Markdown files from DeepSearch queries
- Focus on {cell_type} cell types and markers
- Include spatial and functional information

## Suggested Analysis Focus

### Key Markers to Investigate
{chr(10).join(f"- {marker}" for marker in template_info['suggested_markers'])}

### Anatomical Regions of Interest
{chr(10).join(f"- {region}" for region in template_info['suggested_regions'])}

### Common Classical Types
{chr(10).join(f"- {cell_type}" for cell_type in template_info['common_types'])}

## Running the Pipeline

Once you have added annotation files and DeepSearch results:

```bash
# From SCELLECTOR root directory
python run_pipeline.py {project_name}

# With custom cycle limit
python run_pipeline.py {project_name} 5
```

## Expected Outputs

The pipeline will generate:
- **Complete mappings**: JSON files with all cell type mappings
- **Validation reports**: Detailed validation results
- **Pipeline summaries**: Execution status and statistics
- **Agent prompts**: For transparency and debugging

All outputs saved in `Agent_Workspace/`

## Data Sources

Document your data sources here:
- **Transcriptomic dataset**: [Add dataset information]
- **Annotation source**: [Add annotation methodology]
- **Literature sources**: [Add key references]

## Notes

Add project-specific notes, hypotheses, and observations here.
"""

    readme_path = project_path / "README.md"
    with open(readme_path, 'w') as f:
        f.write(readme_content)

    print(f"  📄 Created: README.md")

def create_gitignore(project_path: Path) -> None:
    """Create project-specific .gitignore"""

    gitignore_content = """# Data files (large datasets)
Data/
*.h5ad
*.h5
*.loom
*.zarr

# Temporary files
.DS_Store
*~
*.tmp
*.temp

# Agent workspace temporary files
Agent_Workspace/generated_mappings_*.json
Agent_Workspace/validation_report_*.json
Agent_Workspace/*_prompt.txt

# Excel temporary files
~$*.xlsx
~$*.xls

# Python cache
__pycache__/
*.pyc
*.pyo

# IDE files
.vscode/
.idea/
*.swp
*.swo
"""

    gitignore_path = project_path / ".gitignore"
    with open(gitignore_path, 'w') as f:
        f.write(gitignore_content)

    print(f"  📄 Created: .gitignore")

def create_data_readme(project_path: Path, project_name: str) -> None:
    """Create Data directory README with download instructions"""

    data_readme_content = f"""# {project_name} Data Directory

This directory contains the source transcriptomic data for the {project_name} project.

## Data Sources

Document your data sources and access methods here:

### Primary Dataset
- **Source**: [Add data source - GEO, SRA, etc.]
- **Accession**: [Add accession number]
- **Description**: [Brief description of the dataset]
- **Download date**: [Add date]

### Data Files
- `raw_data.h5ad`: Raw count matrix
- `processed_data.h5ad`: Processed and normalized data
- `metadata.csv`: Cell metadata and annotations
- `features.csv`: Gene/feature information

## Download Script

Create a download script to automatically fetch the data:

```python
#!/usr/bin/env python3
\"\"\"
Data download script for {project_name} project
\"\"\"

import requests
import pandas as pd
from pathlib import Path

def download_data():
    \"\"\"Download and prepare {project_name} data\"\"\"

    # Add your data download logic here
    # Example:
    # url = "https://example.com/data.h5ad"
    # response = requests.get(url)
    # with open("raw_data.h5ad", "wb") as f:
    #     f.write(response.content)

    print("Data download completed")

if __name__ == "__main__":
    download_data()
```

## Data Processing

Document any preprocessing steps applied to the raw data:

1. Quality control filtering
2. Normalization methods
3. Dimensionality reduction
4. Clustering parameters
5. Annotation methods

## File Formats

- **AnnData (.h5ad)**: Recommended for single-cell data
- **CSV files**: For metadata and gene lists
- **HDF5 (.h5)**: Alternative format for large datasets

## Data Privacy

This directory is gitignored to prevent accidental commits of large data files.
Always verify data sharing permissions before making repositories public.
"""

    data_readme_path = project_path / "Data" / "README.md"
    with open(data_readme_path, 'w') as f:
        f.write(data_readme_content)

    print(f"  📄 Created: Data/README.md")

def initialize_project(project_name: str, cell_type: str = "mixed") -> bool:
    """Initialize a complete project structure"""

    print(f"🚀 Initializing SCELLECTOR project: {project_name}")
    print(f"📊 Cell type category: {cell_type}")
    print("-" * 60)

    try:
        # Create main project directory
        project_path = create_project_directory(project_name)

        # Create standard subdirectories
        print("\n📁 Creating project structure...")
        create_standard_directories(project_path)

        # Create documentation files
        print("\n📄 Creating documentation...")
        create_readme(project_path, project_name, cell_type)
        create_gitignore(project_path)
        create_data_readme(project_path, project_name)

        # Success message
        print(f"\n✅ Project '{project_name}' initialized successfully!")
        print(f"📂 Location: {project_path.absolute()}")

        print(f"\n🚀 Next steps:")
        print(f"1. Add annotation files to {project_path}/Annotations/")
        print(f"2. Add DeepSearch results to {project_path}/DeepSearch_results/")
        print(f"3. Run: python run_pipeline.py {project_name}")

        return True

    except Exception as e:
        print(f"\n❌ Project initialization failed: {e}")
        return False

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Initialize a new SCELLECTOR cell type mapping project",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Cell type categories:
  neuronal    - For neuron-focused projects (default markers, regions)
  glial       - For glia-focused projects (astrocytes, oligodendrocytes, microglia)
  mixed       - For projects with multiple cell types (default)

Examples:
  python init_project.py Neurons neuronal
  python init_project.py Microglia glial
  python init_project.py BrainAtlas mixed
        """
    )

    parser.add_argument(
        "project_name",
        help="Name of the new project (will create Projects/PROJECT_NAME/)"
    )

    parser.add_argument(
        "cell_type",
        nargs="?",
        default="mixed",
        choices=["neuronal", "glial", "mixed"],
        help="Cell type category for project template (default: mixed)"
    )

    args = parser.parse_args()

    success = initialize_project(args.project_name, args.cell_type)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()