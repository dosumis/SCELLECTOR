"""
Enhanced hierarchical agent prompts for multi-level cell type mapping generation.

This module extends the existing agent prompts to support hierarchical annotations
and level-appropriate mapping strategies.
"""

from typing import Dict, List, Optional
from pathlib import Path
import json


class HierarchicalGeneratorPrompts:
    """Enhanced prompts for hierarchical mapping generation"""

    @staticmethod
    def build_hierarchical_generation_prompt(
        project_name: str,
        deepsearch_files: List[str],
        annotation_files: List[str],
        hierarchical_strategy: Dict,
        previous_feedback: Optional[str] = None
    ) -> str:
        """
        Build comprehensive prompt for hierarchical mapping generation

        Args:
            project_name: Name of the project (e.g., "Astrocytes")
            deepsearch_files: List of DeepSearch markdown files to process
            annotation_files: List of annotation files containing cell types
            hierarchical_strategy: Output from hierarchical mapping analysis
            previous_feedback: Feedback from previous validation cycle

        Returns:
            Structured prompt for hierarchical mapping generation
        """

        # Extract key information from hierarchical strategy
        recommended_level = hierarchical_strategy['recommended_strategy']['primary_level']
        level_info = hierarchical_strategy['annotation_analysis']['hierarchy_levels']
        mapping_candidates = hierarchical_strategy['mapping_strategies'][recommended_level]['mappings']

        # Build level overview
        levels_overview = "\\n".join([
            f"- **{level['level_name']}**: {level['unique_count']} unique groups"
            for level in level_info
        ])

        # Build mapping targets for recommended level
        targets_summary = []
        for mapping in mapping_candidates[:5]:  # Top 5 examples
            target = mapping['annotation_target']
            classical = mapping['classical_type']
            confidence = mapping['mapping_confidence']
            targets_summary.append(
                f"- {target['label']} → {classical['classical_type_name']} (confidence: {confidence:.2f})"
            )

        base_prompt = f"""
# HIERARCHICAL CELL TYPE MAPPING GENERATION

**PROJECT**: {project_name}

## CRITICAL MISSION
Generate complete, accurate, and hierarchically-aware mappings by leveraging the optimal taxonomic level identified through systematic analysis.

## HIERARCHICAL ANNOTATION STRUCTURE

### Detected Hierarchy Levels:
{levels_overview}

### Recommended Mapping Level: **{recommended_level.upper()}**
This level provides the optimal balance of:
- Biological meaningfulness
- Mapping coverage ({len(mapping_candidates)} potential mappings identified)
- Literature support

### Example Mapping Targets at {recommended_level} Level:
{chr(10).join(targets_summary)}

## DATA SOURCES TO PROCESS

### DeepSearch Literature Sources:
{chr(10).join(f"- {file}" for file in deepsearch_files)}

### Source Annotation Files:
{chr(10).join(f"- {file}" for file in annotation_files)}

## HIERARCHICAL MAPPING STRATEGY

### 1. LEVEL-APPROPRIATE MAPPING
- **Primary focus**: Map at **{recommended_level}** level for optimal coverage
- **Secondary mapping**: Consider cluster-level mapping only for highly specialized types
- **Avoid forced granularity**: Not every cluster needs individual mapping

### 2. CLASSICAL TYPE SELECTION
Generate mappings for the following classical cell types based on literature evidence and project context:

#### Subclass-Level Types (Broad Categories):
- **Major Cell Type Classes**: Primary morphological and functional categories
- **Anatomical Variants**: Regional specializations based on location

#### Supertype-Level Types (Regional/Functional Specializations):
- **Regional Specializations**: Location-specific populations
- **Functional Subtypes**: Activity or connectivity-based classifications
- **Developmental Variants**: Ontogeny-based classifications

#### Cluster-Level Types (Highly Specialized):
- **Specialized Subtypes**: Highly specific functional or molecular populations
- **Transcriptomic Subtypes**: Molecular classifications based on gene expression
- **Functional States**: Activity-dependent or context-specific states

### 3. ANNOTATION TARGET MATCHING
For each {recommended_level}-level group:
1. **Extract comprehensive markers** from annotation data
2. **Identify anatomical distribution** patterns
3. **Match to appropriate classical type** based on:
   - Marker gene overlap
   - Anatomical location consistency
   - Functional specialization evidence
4. **Include all member clusters** in the mapping

## OUTPUT REQUIREMENTS

### 1. HIERARCHICAL COMPLETENESS
- Map ALL {recommended_level}-level groups (target: {len(mapping_candidates)} mappings)
- Include source_annotation for the appropriate hierarchical level
- List all member clusters/subtypes within each mapping

### 2. SOURCE VALIDATION COMPLIANCE
- Use hierarchical annotation data for validation
- Include level-specific markers and anatomical data
- Validate evidence against appropriate taxonomic level

### 3. SCHEMA COMPLIANCE
- Follow JSON schema exactly
- Include hierarchical level information in mappings
- Generate level-appropriate analysis protocols

### 4. EVIDENCE SYNTHESIS
- Synthesize across ALL DeepSearch sources
- Provide classical type justification based on literature
- Include contradictory evidence where relevant

## SYSTEMATIC APPROACH

1. **Parse annotation hierarchy** to understand {recommended_level}-level groupings
2. **Extract {recommended_level}-level targets** with their markers and anatomy
3. **Process ALL DeepSearch files** for classical cell type evidence
4. **Match targets to classical types** using hierarchical mapping strategy
5. **Generate comprehensive mappings** with source validation
6. **Create actionable protocols** appropriate for mapping level

## QUALITY STANDARDS
- **Hierarchically-aware**: Respect annotation structure and optimal mapping level
- **Complete coverage**: Map all {recommended_level}-level groups systematically
- **Literature-grounded**: Base classical types on comprehensive DeepSearch evidence
- **Biologically meaningful**: Avoid artificial granularity while maintaining specificity

## SUCCESS CRITERIA
- ALL {recommended_level}-level groups mapped to appropriate classical types
- Complete evidence chains with hierarchical source validation
- Schema-compliant JSON output with level information
- Actionable analysis protocols for identified mappings
"""

        if previous_feedback:
            base_prompt += f"""

## PREVIOUS CYCLE FEEDBACK
Address the following issues identified in validation:

{previous_feedback}

**Special attention to hierarchical considerations:**
- Ensure mappings respect the recommended {recommended_level} level
- Avoid forcing cluster-level mappings where supertype-level is more appropriate
- Maintain consistency with hierarchical annotation structure
"""

        base_prompt += f"""

## EXECUTION REQUIREMENTS

1. **Read hierarchical annotation file** to understand {recommended_level}-level structure
2. **Process ALL DeepSearch files** for comprehensive classical type evidence
3. **Generate mappings at {recommended_level} level** with member cluster inclusion
4. **Validate against hierarchical source data** at appropriate level
5. **Save result** to Projects/{project_name}/Agent_Workspace/current_generation.json
6. **Return valid hierarchical JSON** with level-aware structure

Please execute this hierarchical mapping generation task with focus on the **{recommended_level}** level.
        """

        return base_prompt

    @staticmethod
    def build_validation_prompt(
        project_name: str,
        generated_mappings_file: str,
        hierarchical_strategy: Dict,
        schema_file: str
    ) -> str:
        """
        Build validation prompt for hierarchical mappings

        Args:
            project_name: Name of the project
            generated_mappings_file: Path to generated mappings JSON
            hierarchical_strategy: Hierarchical mapping strategy
            schema_file: Path to JSON schema file

        Returns:
            Structured prompt for hierarchical mapping validation
        """

        recommended_level = hierarchical_strategy['recommended_strategy']['primary_level']
        expected_mappings = len(hierarchical_strategy['mapping_strategies'][recommended_level]['mappings'])

        return f"""
# HIERARCHICAL MAPPING VALIDATION

**PROJECT**: {project_name}

## VALIDATION MISSION
Systematically validate the generated hierarchical mappings for completeness, accuracy, and schema compliance with special attention to hierarchical structure.

## HIERARCHICAL VALIDATION CRITERIA

### 1. HIERARCHICAL COMPLETENESS CHECK
- **Expected {recommended_level}-level mappings**: {expected_mappings}
- **Verify all {recommended_level} groups are mapped**
- **Check member cluster inclusion** for each mapping
- **Ensure no artificial over-granularization** at cluster level

### 2. LEVEL-APPROPRIATE MAPPING VALIDATION
- **Confirm mappings respect recommended level**: {recommended_level}
- **Validate classical type selection** appropriate for mapping level
- **Check hierarchical consistency** in annotation references

### 3. SOURCE ANNOTATION VALIDATION
- **Verify hierarchical source data** matches annotation file structure
- **Check marker extraction** from appropriate taxonomic level
- **Validate anatomical region assignments** for {recommended_level} groups

## VALIDATION TASKS

1. **Load and parse** generated mappings from: {generated_mappings_file}
2. **Compare against hierarchical strategy** expectations
3. **Validate schema compliance** using: {schema_file}
4. **Check evidence quality** and source validation completeness
5. **Assess biological meaningfulness** of hierarchical mappings

## VALIDATION OUTPUT

Provide structured feedback on:
- **Hierarchical completeness**: Coverage of {recommended_level}-level groups
- **Level appropriateness**: Consistency with recommended mapping strategy
- **Accuracy**: Evidence quality and source validation
- **Schema compliance**: JSON structure validation
- **Improvement requests**: Specific issues requiring correction

## SUCCESS CRITERIA
- All {recommended_level}-level groups systematically mapped
- Classical type assignments biologically appropriate for mapping level
- Complete source validation at hierarchical level
- Schema-compliant JSON structure with level information

Please execute this hierarchical validation with focus on the **{recommended_level}** level strategy.
        """


def load_hierarchical_strategy(strategy_file: str) -> Dict:
    """Load hierarchical mapping strategy from file"""
    try:
        with open(strategy_file, 'r') as f:
            return json.load(f)
    except Exception as e:
        raise ValueError(f"Failed to load hierarchical strategy: {e}")


def create_hierarchical_prompt_context(project_path: str) -> Dict:
    """Create context for hierarchical mapping prompts"""

    project_dir = Path(project_path)

    # Find required files
    strategy_file = project_dir / "Agent_Workspace" / "hierarchical_mapping_strategy.json"
    if not strategy_file.exists():
        raise FileNotFoundError(f"Hierarchical strategy not found: {strategy_file}")

    # Load strategy
    strategy = load_hierarchical_strategy(str(strategy_file))

    # Find source files
    deepsearch_dir = project_dir / "DeepSearch_results"
    deepsearch_files = [f.name for f in deepsearch_dir.glob("*.md")] if deepsearch_dir.exists() else []

    annotation_dir = project_dir / "Annotations"
    annotation_files = [f.name for f in annotation_dir.glob("*.xlsx")] if annotation_dir.exists() else []

    return {
        'strategy': strategy,
        'deepsearch_files': deepsearch_files,
        'annotation_files': annotation_files,
        'project_name': project_dir.name
    }