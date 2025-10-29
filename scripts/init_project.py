#!/usr/bin/env python3
"""
Project Initialization Tool for SCELLECTOR

Creates standardized project directories and templates for new cell type mapping projects.
Uses the new package structure with data/projects/ instead of Projects/.

Usage:
    python scripts/init_project.py <project_name> [cell_type]

Examples:
    python scripts/init_project.py Neurons
    python scripts/init_project.py Microglia glial
    python scripts/init_project.py InterneuronSubtypes neuronal
"""

import sys
import argparse
from pathlib import Path
from datetime import datetime

# Add package to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from scellector.config.paths import SCELLECTORPaths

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
    """Create the main project directory using new structure"""
    project_path = SCELLECTORPaths.get_project_path(project_name)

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
    """Create standard project subdirectories (maintains exact structure)"""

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

Place your cell type annotation files in the `Annotations/` directory. Supported formats:

- **Excel**: `.xlsx` files with cell type annotations
- **CSV**: `.csv` files with standardized column headers

Required columns for annotation files:
- `cell_type_name` or `cluster_id`: Unique identifier for each cell type
- `markers`: Gene markers (comma-separated)
- `anatomical_location`: Brain region or anatomical location
- `neurotransmitter`: Predicted neurotransmitter (optional)

### Suggested Markers for {cell_type.title()} Types

{', '.join(template_info['suggested_markers'])}

### Common Anatomical Regions

{', '.join(template_info['suggested_regions'])}

### Expected Classical Types

{', '.join(template_info['common_types'])}

## Running the Pipeline

1. **Add annotation files** to `Annotations/`
2. **Run DeepSearch** to gather literature evidence
3. **Execute mapping pipeline**:
   ```bash
   # From project root
   python scripts/run_llm_pipeline.py --project {project_name}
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

"""

    readme_path = project_path / "README.md"
    with open(readme_path, 'w') as f:
        f.write(readme_content)
    print(f"📄 Created: README.md")

def create_prompt_template(project_path: Path, project_name: str, cell_type: str) -> None:
    """Create Prompt.md template for DeepSearch"""

    template_info = PROJECT_TEMPLATES.get(cell_type, PROJECT_TEMPLATES["mixed"])

    prompt_content = f"""# {project_name} DeepSearch Prompt

## Project Focus

{template_info['description']} for the {project_name} dataset.

## Cell Type Category: {cell_type.title()}

## Key Research Questions

1. **Marker Expression**: What are the defining molecular markers for {cell_type} cell types in the {project_name} region?

2. **Anatomical Distribution**: How are these cell types distributed across different anatomical regions?

3. **Functional Properties**: What are the key functional characteristics that distinguish these cell types?

4. **Classical Correspondence**: How do transcriptomic clusters map onto classical anatomical/functional cell type definitions?

## Suggested Search Terms

### Molecular Markers
{', '.join(template_info['suggested_markers'])}

### Anatomical Regions
{', '.join(template_info['suggested_regions'])}

### Classical Cell Types
{', '.join(template_info['common_types'])}

## Literature Synthesis Focus

Focus on papers that provide:
- Single-cell RNA sequencing data
- Spatial transcriptomics data
- Classical anatomical/physiological characterization
- Cross-modal validation studies
- Marker validation studies

## Evidence Requirements

For each potential mapping, gather evidence on:
1. **Expression markers**: Genes consistently expressed
2. **Anatomical location**: Spatial distribution patterns
3. **Functional properties**: Physiological characteristics
4. **Connectivity patterns**: Synaptic connections and projections
5. **Development/ontogeny**: Developmental origins

"""

    prompt_path = project_path / "Prompt.md"
    with open(prompt_path, 'w') as f:
        f.write(prompt_content)
    print(f"📄 Created: Prompt.md")

def create_data_readme(project_path: Path, project_name: str) -> None:
    """Create Data directory README and download script"""

    data_dir = project_path / "Data"

    # Create README for data directory
    data_readme = f"""# {project_name} Data Directory

This directory contains the source transcriptomic data for the {project_name} project.

**⚠️ Note**: This directory is gitignored to avoid committing large data files.

## Data Sources

Add information about your data sources here:

- **Dataset name**:
- **Publication**:
- **Download URL**:
- **Access date**: {datetime.now().strftime('%Y-%m-%d')}

## File Structure

Expected files in this directory:
- Raw count matrices
- Cell metadata
- Feature/gene information
- Quality control metrics

## Download Script

Use `download_data.py` to programmatically download data from original sources.

"""

    data_readme_path = data_dir / "README.md"
    with open(data_readme_path, 'w') as f:
        f.write(data_readme)

    # Create download script template
    download_script = f'''#!/usr/bin/env python3
"""
Data download script for {project_name}

Downloads source data from original repositories/databases.
"""

import requests
import pandas as pd
from pathlib import Path

def download_data():
    """Download {project_name} data from source"""

    print("📥 Downloading {project_name} data...")

    # TODO: Add your data download logic here
    # Example:
    # url = "https://example.com/data.zip"
    # response = requests.get(url)
    # with open("raw_data.zip", "wb") as f:
    #     f.write(response.content)

    print("✅ Data download complete!")

if __name__ == "__main__":
    download_data()
'''

    download_script_path = data_dir / "download_data.py"
    with open(download_script_path, 'w') as f:
        f.write(download_script)

    # Make script executable
    download_script_path.chmod(0o755)

    print(f"📂 Created: Data/README.md")
    print(f"📄 Created: Data/download_data.py")

def create_gitignore_entries():
    """Add Data directories to .gitignore"""

    gitignore_path = SCELLECTORPaths.get_root() / ".gitignore"

    # Read existing .gitignore
    existing_content = ""
    if gitignore_path.exists():
        with open(gitignore_path, 'r') as f:
            existing_content = f.read()

    # Add data directory entries if not present
    data_entries = [
        "\n# SCELLECTOR project data directories",
        "data/projects/*/Data/",
        "*.h5",
        "*.h5ad",
        "*.csv.gz",
        "*.txt.gz"
    ]

    needs_update = False
    for entry in data_entries:
        if entry not in existing_content:
            existing_content += entry + "\n"
            needs_update = True

    if needs_update:
        with open(gitignore_path, 'w') as f:
            f.write(existing_content)
        print(f"📝 Updated .gitignore")

def main():
    """Main project initialization function"""
    parser = argparse.ArgumentParser(description="Initialize a new SCELLECTOR project")
    parser.add_argument("project_name", help="Name of the project")
    parser.add_argument("cell_type", nargs='?', default="mixed",
                       choices=["neuronal", "glial", "mixed"],
                       help="Cell type category (default: mixed)")

    args = parser.parse_args()

    print(f"🚀 Initializing SCELLECTOR project: {args.project_name}")
    print(f"📊 Cell type category: {args.cell_type}")
    print()

    # Create project structure
    project_path = create_project_directory(args.project_name)
    create_standard_directories(project_path)

    # Create documentation
    create_readme(project_path, args.project_name, args.cell_type)
    create_prompt_template(project_path, args.project_name, args.cell_type)
    create_data_readme(project_path, args.project_name)

    # Update gitignore
    create_gitignore_entries()

    print()
    print("✅ Project initialization complete!")
    print()
    print("📁 Next steps:")
    print(f"   1. Add annotation files to {project_path}/Annotations/")
    print(f"   2. Review and customize {project_path}/Prompt.md")
    print(f"   3. Add data sources to {project_path}/Data/")
    print(f"   4. Run: python scripts/run_llm_pipeline.py --project {args.project_name}")

if __name__ == "__main__":
    main()