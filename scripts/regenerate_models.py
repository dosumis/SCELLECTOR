#!/usr/bin/env python3
"""
Pydantic Model Regeneration Script for SCELLECTOR

Automatically regenerates Pydantic models from JSON schemas using datamodel-code-generator.
This ensures models stay in sync with schema changes.
"""

import subprocess
import sys
from pathlib import Path
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

# Configuration
SCHEMA_DIR = Path("scellector/config/schemas")
AGENTS_DIR = Path("scellector/agents")

# Schema to model mappings
SCHEMA_MAPPINGS = [
    {
        "schema": SCHEMA_DIR / "celltype_mapping_schema.json",
        "output": AGENTS_DIR / "biology_models.py",
        "description": "Biology/cell type mapping models (T-type first)"
    },
    {
        "schema": SCHEMA_DIR / "classical_first_mapping_schema.json",
        "output": AGENTS_DIR / "classical_first_models.py",
        "description": "Classical-first cell type mapping models"
    },
    {
        "schema": SCHEMA_DIR / "agent_workspace_schema.json",
        "output": AGENTS_DIR / "workspace_models.py",
        "description": "Agent workspace and communication models"
    },
    {
        "schema": SCHEMA_DIR / "pipeline_report_schema.json",
        "output": AGENTS_DIR / "report_models.py",
        "description": "Pipeline reporting models"
    }
]


def check_prerequisites():
    """Check that required tools and files exist"""
    logger.info("Checking prerequisites...")

    # Check if datamodel-codegen is available
    try:
        result = subprocess.run(["datamodel-codegen", "--version"],
                               capture_output=True, text=True, check=True)
        logger.info(f"datamodel-codegen version: {result.stdout.strip()}")
    except (subprocess.CalledProcessError, FileNotFoundError):
        logger.error("datamodel-codegen not found. Install with: pip install datamodel-code-generator")
        return False

    # Check schema directory exists
    if not SCHEMA_DIR.exists():
        logger.error(f"Schema directory not found: {SCHEMA_DIR}")
        return False

    # Check output directory exists
    if not AGENTS_DIR.exists():
        logger.error(f"Agents directory not found: {AGENTS_DIR}")
        return False

    return True


def validate_schemas():
    """Validate that all required schema files exist"""
    logger.info("Validating schema files...")

    missing_schemas = []
    for mapping in SCHEMA_MAPPINGS:
        if not mapping["schema"].exists():
            missing_schemas.append(mapping["schema"])

    if missing_schemas:
        logger.error("Missing schema files:")
        for schema in missing_schemas:
            logger.error(f"  - {schema}")
        return False

    logger.info("All schema files found")
    return True


def regenerate_model(schema_path: Path, output_path: Path, description: str):
    """Regenerate a single Pydantic model from schema"""
    logger.info(f"Regenerating {description}: {output_path.name}")

    try:
        # Run datamodel-codegen command
        cmd = [
            "datamodel-codegen",
            "--input", str(schema_path),
            "--output", str(output_path),
            "--target-python-version", "3.12"
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        logger.info(f"✅ Successfully generated {output_path.name}")

        # Log any warnings from the generator
        if result.stderr:
            logger.warning(f"Generator warnings for {output_path.name}:")
            logger.warning(result.stderr)

        return True

    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Failed to generate {output_path.name}")
        logger.error(f"Command: {' '.join(cmd)}")
        logger.error(f"Exit code: {e.returncode}")
        logger.error(f"Stdout: {e.stdout}")
        logger.error(f"Stderr: {e.stderr}")
        return False


def validate_generated_models():
    """Validate that generated models can be imported"""
    logger.info("Validating generated models...")

    # Add scellector to path for imports
    scellector_path = Path("scellector").resolve()
    if str(scellector_path) not in sys.path:
        sys.path.insert(0, str(scellector_path))

    validation_results = []

    for mapping in SCHEMA_MAPPINGS:
        model_name = mapping["output"].stem
        try:
            # Try to import the generated module
            if model_name == "biology_models":
                from agents import biology_models
                logger.info(f"✅ {model_name}: Import successful")
            elif model_name == "classical_first_models":
                from agents import classical_first_models
                logger.info(f"✅ {model_name}: Import successful")
            elif model_name == "workspace_models":
                from agents import workspace_models
                logger.info(f"✅ {model_name}: Import successful")
            elif model_name == "report_models":
                from agents import report_models
                logger.info(f"✅ {model_name}: Import successful")

            validation_results.append(True)

        except Exception as e:
            logger.error(f"❌ {model_name}: Import failed - {e}")
            validation_results.append(False)

    return all(validation_results)


def main():
    """Main regeneration workflow"""
    logger.info("🔧 SCELLECTOR Pydantic Model Regeneration")
    logger.info("=" * 50)

    # Check prerequisites
    if not check_prerequisites():
        return 1

    # Validate schemas exist
    if not validate_schemas():
        return 1

    # Regenerate each model
    logger.info("Regenerating Pydantic models...")
    success_count = 0

    for mapping in SCHEMA_MAPPINGS:
        success = regenerate_model(
            mapping["schema"],
            mapping["output"],
            mapping["description"]
        )
        if success:
            success_count += 1

    # Report results
    total_count = len(SCHEMA_MAPPINGS)
    logger.info("=" * 50)
    logger.info(f"Regeneration complete: {success_count}/{total_count} successful")

    if success_count == total_count:
        # Validate imports
        if validate_generated_models():
            logger.info("🎉 All models regenerated and validated successfully!")
            return 0
        else:
            logger.error("⚠️  Models generated but validation failed")
            return 1
    else:
        logger.error(f"❌ {total_count - success_count} models failed to generate")
        return 1


if __name__ == "__main__":
    sys.exit(main())