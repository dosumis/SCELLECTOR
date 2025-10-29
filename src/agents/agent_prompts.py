"""
Agent prompts for the 2-agent iterative validation pipeline.

This module contains the structured prompts for:
1. Generator Agent - Comprehensive mapping generation
2. Validator Agent - Systematic validation and improvement requests
"""

from typing import Dict, List, Optional
from pathlib import Path

class GeneratorAgentPrompts:
    """Prompts for the Generator Agent focused on comprehensive mapping generation"""

    @staticmethod
    def build_generation_prompt(
        project_name: str,
        deepsearch_files: List[str],
        annotation_files: List[str],
        previous_feedback: Optional[str] = None
    ) -> str:
        """
        Build comprehensive prompt for mapping generation

        Args:
            project_name: Name of the project (e.g., "Astrocytes")
            deepsearch_files: List of DeepSearch markdown files to process
            annotation_files: List of annotation files containing cell types
            previous_feedback: Feedback from previous validation cycle

        Returns:
            Structured prompt for comprehensive mapping generation
        """

        base_prompt = f"""
# COMPREHENSIVE CELL TYPE MAPPING GENERATION

**PROJECT**: {project_name}

## CRITICAL MISSION
Generate complete, accurate, and schema-compliant mappings for ALL annotated cell types by synthesizing information from multiple DeepSearch sources and validating against source annotations.

## DATA SOURCES TO PROCESS

### DeepSearch Literature Sources:
{chr(10).join(f"- {file}" for file in deepsearch_files)}

### Source Annotation Files:
{chr(10).join(f"- {file}" for file in annotation_files)}

## OUTPUT REQUIREMENTS

### 1. COMPLETENESS MANDATE
- Map EVERY cell type found in annotation files
- Do not skip or subset - include ALL annotated cell types
- Generate mapping for each classical cell type identified in literature

### 2. SOURCE VALIDATION COMPLIANCE
- Include source_annotation block for EVERY cell type with:
  - Exact cluster_id from annotation file
  - Complete markers list from annotation data
  - Anatomical regions from annotation
  - Validation timestamp
- Validate ALL evidence claims against source annotation
- Use source_validation for every piece of evidence

### 3. SCHEMA COMPLIANCE
- Follow JSON schema in Schema/celltype_mapping_schema.json exactly
- Include all required fields: source_annotation, evidence with source_validation
- Generate actionable suggested analyses with specific protocols

### 4. EVIDENCE QUALITY
- Synthesize across ALL DeepSearch sources (not just one file)
- Provide contradictory evidence where literature conflicts with source data
- Include specific analysis protocols with quantitative thresholds
- Add direct dataset links and access methods

## SYSTEMATIC APPROACH

1. **Read ALL annotation files** to identify every cell type requiring mapping
2. **Process ALL DeepSearch files** to extract comprehensive evidence
3. **Generate source_annotation block** for each cell type from annotation data
4. **Map to classical types** using synthesized literature evidence
5. **Validate every evidence claim** against source annotation
6. **Create actionable analyses** with specific protocols and thresholds

## QUALITY STANDARDS
- Zero fabricated evidence - all claims must be traceable to sources
- Complete coverage - no missing cell types from annotation data
- Schema compliance - valid JSON structure throughout
- Actionable protocols - specific enough for immediate implementation
"""

        if previous_feedback:
            base_prompt += f"""

## PREVIOUS CYCLE FEEDBACK
Address the following issues identified in validation:

{previous_feedback}

### IMPROVEMENT FOCUS
- Fix all completeness issues (missing cell types)
- Resolve accuracy problems (invalid evidence claims)
- Correct schema compliance errors
- Focus on areas specifically flagged for improvement
"""

        base_prompt += """

## OUTPUT FORMAT
Generate valid JSON following the exact schema structure with:
- Root "mappings" array
- Each mapping with t_type_name, source_annotation, and mappings array
- Each classical mapping with evidence including source_validation
- Suggested analyses with specific, actionable protocols

## SUCCESS CRITERIA
- ALL annotated cell types mapped (100% completeness)
- ALL evidence validated against source annotation
- ALL schema requirements met
- Actionable analysis protocols generated
"""

        return base_prompt

    @staticmethod
    def build_comprehensive_analysis_prompt() -> str:
        """Prompt section for generating specific, actionable analysis protocols"""

        return """
## ANALYSIS PROTOCOL REQUIREMENTS

### 1. MARKER VALIDATION PROTOCOLS
Specify exact marker combinations and thresholds:
- Positive markers: "GFAP+ & S100β+ & Aldh1a1+ cells"
- Negative markers: "OLIG2- to exclude oligodendrocytes"
- Quantitative thresholds: "log2FC > 1.5 compared to reference cell types"
- Statistical methods: "Mann-Whitney U test, p < 0.05"

### 2. SPATIAL VALIDATION PROTOCOLS
Provide precise spatial coordinates and methods:
- Allen CCF coordinates: "Within thalamic nuclei VPM, VPL, PO (CCF: 200-400, 150-300, 100-200)"
- Layer-specific: "Enrichment in cortical layers 2/3 vs 5/6 (>2-fold difference)"
- Co-location: "Within 50μm of Purkinje cell soma in cerebellar cortex"
- Spatial methods: "10x Visium spatial transcriptomics validation"

### 3. DATASET INTEGRATION PROTOCOLS
Include direct access information:
- GEO accessions: "GSE114000 from Batiuk et al."
- Direct URLs: "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE114nnn/GSE114000/"
- Analysis tools: "Seurat anchor-based integration for annotation transfer"
- Data formats: "AnnData .h5ad format for scanpy compatibility"

### 4. VALIDATION THRESHOLDS
Define specific success/failure criteria:
- Supporting results: "High correlation (>0.7) between marker expression profiles"
- Contradicting results: "Low correlation (<0.3) or spatial mismatch (>80% non-overlap)"
- Statistical power: "Minimum 50 cells per group for comparative analysis"
"""


class ValidatorAgentPrompts:
    """Prompts for the Validator Agent focused on systematic validation"""

    @staticmethod
    def build_validation_prompt(
        project_name: str,
        mappings_data: Dict,
        annotation_files: List[str]
    ) -> str:
        """
        Build comprehensive validation prompt

        Args:
            project_name: Name of the project
            mappings_data: Generated mappings to validate
            annotation_files: Source annotation files for validation

        Returns:
            Structured prompt for comprehensive validation
        """

        mappings_count = len(mappings_data.get('mappings', []))

        prompt = f"""
# COMPREHENSIVE MAPPING VALIDATION

**PROJECT**: {project_name}
**MAPPINGS TO VALIDATE**: {mappings_count} cell type mappings

## VALIDATION MISSION
Systematically validate generated mappings for completeness, accuracy, and schema compliance. Generate specific improvement requests for any issues found.

## VALIDATION CHECKLIST

### 1. COMPLETENESS VALIDATION
**Source Files**: {', '.join(annotation_files)}

**Check Requirements**:
- Are ALL cell types from annotation files mapped?
- Count expected vs actual mappings
- Identify any missing cell types by name
- Verify no cell types were skipped or omitted

**Report Format**:
- Total expected cell types: [NUMBER]
- Total mapped cell types: [NUMBER]
- Completeness percentage: [PERCENTAGE]%
- Missing cell types: [LIST OF NAMES]

### 2. ACCURACY VALIDATION
**Check Requirements**:
- Does every cell type have source_annotation block?
- Are cluster_ids exactly correct per source annotation?
- Are ALL marker genes present in source annotation markers list?
- Do anatomical regions match source annotation exactly?
- Is every evidence claim validated with source_validation?

**Validation Process**:
- Cross-reference each marker against source annotation
- Verify cluster_ids match precisely
- Check anatomical region consistency
- Validate evidence source_validation blocks

### 3. SCHEMA COMPLIANCE VALIDATION
**Schema Requirements** (Schema/celltype_mapping_schema.json):
- Root "mappings" array present
- Each mapping has required fields: t_type_name, source_annotation, mappings
- Source_annotation has: cluster_id, markers, annotation_source, validation_timestamp
- Evidence has: type, value, source_validation with validated/validation_method
- All required fields present with correct data types

## IMPROVEMENT REQUEST GENERATION

For each issue found, generate specific improvement requests:

**Format**:
```json
{{
  "type": "completeness|accuracy|schema",
  "priority": "high|medium|low",
  "description": "Specific issue description",
  "specific_action": "Exact action needed to fix"
}}
```

**Example Requests**:
- Completeness: "Add mapping for missing cell type: [cluster_id] [cell_type_name]"
- Accuracy: "Fix cluster_id mismatch: found 5215, should be 5214 per annotation"
- Schema: "Add missing source_validation block for evidence: Gja1"

## VALIDATION OUTCOME

Determine overall status:
- **COMPLETE**: All annotated cell types mapped (100%)
- **ACCURATE**: All evidence validated against source annotation
- **SCHEMA_COMPLIANT**: JSON follows schema exactly

**Exit Conditions** (all must be true):
- Completeness: 100% of annotated cell types mapped
- Accuracy: 0 evidence validation errors
- Schema: 0 schema compliance errors
- Improvement requests: 0 critical issues remaining

## OUTPUT REQUIREMENTS

Generate comprehensive validation report with:
1. **Validation Summary**: Overall pass/fail for each category
2. **Detailed Issues**: Specific problems found with evidence
3. **Improvement Requests**: Actionable fixes for next cycle
4. **Statistics**: Counts, percentages, coverage metrics
5. **Recommendation**: Continue cycle or accept mappings
"""

        return prompt

    @staticmethod
    def build_feedback_synthesis_prompt(validation_results: Dict) -> str:
        """Generate feedback synthesis for next generation cycle"""

        issues_count = len(validation_results.get('improvement_requests', []))

        return f"""
# VALIDATION FEEDBACK SYNTHESIS

## CYCLE IMPROVEMENT REQUIREMENTS

**Issues Found**: {issues_count} improvement requests

### PRIORITY FIXES NEEDED:

"""


class PromptBuilder:
    """Utility class for building agent prompts with project-specific context"""

    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.project_name = self.project_path.name

    def get_deepsearch_files(self) -> List[str]:
        """Get list of DeepSearch markdown files"""
        deepsearch_dir = self.project_path / "DeepSearch_results"
        if not deepsearch_dir.exists():
            return []

        markdown_files = list(deepsearch_dir.glob("*.md"))
        return [f.name for f in markdown_files if f.stat().st_size > 0]

    def get_annotation_files(self) -> List[str]:
        """Get list of annotation files"""
        annotation_dir = self.project_path / "Annotations"
        if not annotation_dir.exists():
            return []

        annotation_files = list(annotation_dir.glob("*.xlsx")) + list(annotation_dir.glob("*.csv"))
        return [f.name for f in annotation_files]

    def build_generator_prompt(self, previous_feedback: Optional[str] = None) -> str:
        """Build complete generator agent prompt with project context"""

        deepsearch_files = self.get_deepsearch_files()
        annotation_files = self.get_annotation_files()

        if not deepsearch_files:
            raise ValueError(f"No DeepSearch files found in {self.project_path}/DeepSearch_results/")

        if not annotation_files:
            raise ValueError(f"No annotation files found in {self.project_path}/Annotations/")

        return GeneratorAgentPrompts.build_generation_prompt(
            project_name=self.project_name,
            deepsearch_files=deepsearch_files,
            annotation_files=annotation_files,
            previous_feedback=previous_feedback
        )

    def build_validator_prompt(self, mappings_data: Dict) -> str:
        """Build complete validator agent prompt with project context"""

        annotation_files = self.get_annotation_files()

        return ValidatorAgentPrompts.build_validation_prompt(
            project_name=self.project_name,
            mappings_data=mappings_data,
            annotation_files=annotation_files
        )