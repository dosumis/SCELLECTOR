# SCELLECTOR Pipeline Flow: Complete Technical Analysis

## Overview

This document provides a comprehensive analysis of the `run_llm_pipeline.py` execution flow, detailing every step, class, method, agent, and configuration involved in the process.

## Pipeline Entry Point

**Script**: `scripts/run_llm_pipeline.py`
**Main Function**: `main()`
**Purpose**: Orchestrates cell type mapping pipeline with LLM integration

## 1. Initialization & Configuration Phase

### 1.1 Argument Parsing
```python
parser = argparse.ArgumentParser(
    description="Run SCELLECTOR cell type mapping pipeline with LLM integration"
)
```

**Key Arguments**:
- `project`: Project name (default: "Astrocytes")
- `--config`: LLM configuration preset
- `--test-mode`: Test execution mode
- `--generator-model`: Override generator model
- `--validator-model`: Override validator model
- `--report-interval`: Token reporting frequency

### 1.2 Configuration Resolution
**Module**: `llm_config.py`
**Function**: `get_model_config(args.config)`

**Available Configurations**:
```python
CONFIGS = {
    "high_quality": {
        "generator_model": "claude-3-5-sonnet",
        "validator_model": "claude-3-5-haiku"
    },
    "balanced": {
        "generator_model": "claude-3-5-sonnet",
        "validator_model": "claude-3-5-haiku"
    },
    "cost_effective": {
        "generator_model": "claude-3-5-haiku",
        "validator_model": "claude-3-5-haiku"
    },
    "openai": {
        "generator_model": "gpt-4",
        "validator_model": "gpt-3.5-turbo"
    },
    "gpt5": {
        "generator_model": "gpt-5",
        "validator_model": "claude-3-5-haiku"
    }
}
```

### 1.3 API Key Validation
**Function**: `check_api_keys()`
**Checks**:
- `ANTHROPIC_API_KEY`
- `OPENAI_API_KEY`
- `GOOGLE_API_KEY`

## 2. Execution Mode Decision Tree

```python
if args.test_mode:
    # Execute test mode functions
    if args.test_mode == "generator":
        run_test_mode_generator()
    elif args.test_mode == "gen-val":
        run_test_mode_gen_val()
    elif args.test_mode == "gen-val-gen":
        run_test_mode_gen_val_gen()
else:
    # Execute full pipeline
    run_mapping_pipeline()
```

## 3. Test Mode Execution Flows

### 3.1 Test Mode: Generator Only

**Function**: `run_test_mode_generator(project: str, generator_model: str)`

#### Step 1: Pipeline Initialization
```python
pipeline = IterativeValidationPipeline(
    project,
    generator_model=generator_model
)
```

**Internal Initialization**:
```python
class IterativeValidationPipeline:
    def __init__(self, project_name: str, generator_model: str, validator_model: str):
        self.project_name = project_name
        self.project_path = SCELLECTORPaths.get_project_path(project_name)
        self.workspace = SCELLECTORPaths.get_project_workspace(project_name)

        # Create agents with specified models
        self.generator_agent = GeneratorAgent(project_name, model=generator_model)
        self.validator_agent = ValidatorAgent(project_name, model=validator_model)
```

#### Step 2: Path Resolution
**Class**: `SCELLECTORPaths`
```python
@classmethod
def get_project_path(cls, project_name: str) -> Path:
    return cls.get_root() / "data" / "projects" / project_name

@classmethod
def get_project_workspace(cls, project_name: str) -> Path:
    return cls.get_project_path(project_name) / "Agent_Workspace"
```

**Resulting Paths**:
- Project Path: `/data/projects/Astrocytes/`
- Workspace: `/data/projects/Astrocytes/Agent_Workspace/`

#### Step 3: Generation Execution
```python
mappings = pipeline.generator_agent.generate_mappings()
```

**GeneratorAgent Internal Flow**:
```python
class GeneratorAgent:
    def generate_mappings(self, previous_feedback: Optional[str] = None) -> Dict:
        # Build comprehensive prompt with all context
        prompt = self.prompt_builder.build_generation_prompt(
            deepsearch_files=self._get_processed_sources(),
            annotation_files=self._read_annotation_data(),
            previous_feedback=previous_feedback
        )

        # Execute LLM generation
        return self._execute_generation_task(prompt)

    def _execute_generation_task(self, prompt: str) -> Dict:
        return self.llm_client.generate_structured_response(
            prompt=prompt,
            response_model=CellTypeMappingSchema,
            system_prompt=self._get_system_prompt()
        )
```

#### Step 4: Enhanced Token Reporting
```python
print(TokenReporter.format_periodic_report(
    pipeline.generator_agent.llm_client,
    "Generation Complete"
))
```

**TokenReporter Output**:
```
📊 Generation Complete Token Usage Report
==================================================
Model: gpt-5
Session Calls: 1

💰 COST BREAKDOWN:
  Fresh Input:  $  0.0002 (174 tokens)
  Cached Input: $  0.0002 (1,536 tokens)
  Output:       $  0.0131 (1,306 tokens)
  ────────────────────────────────────────
  Total Cost:   $  0.0135 (3,016 tokens)

🔄 CACHE EFFICIENCY:
  Hit Rate:  89.8%
  Savings:  $  0.0017
```

### 3.2 Test Mode: Generator + Validator

**Function**: `run_test_mode_gen_val(project: str, generator_model: str, validator_model: str)`

#### Steps 1-4: Same as Generator Only

#### Step 5: Validation Execution
```python
validation_result = pipeline.validator_agent.validate_mappings(mappings)
```

**ValidatorAgent Internal Flow**:
```python
class ValidatorAgent:
    def validate_mappings(self, mappings: Dict) -> ValidationResult:
        # Comprehensive validation checks
        completeness = self._check_completeness(mappings)
        accuracy = self._check_accuracy(mappings)
        schema_compliance = self._check_schema_compliance(mappings)

        # Generate improvement requests
        improvement_requests = []
        improvement_requests.extend(completeness.get("missing_types", []))
        improvement_requests.extend(accuracy.get("invalid_evidence", []))
        improvement_requests.extend(schema_compliance.get("schema_errors", []))

        return ValidationResult(
            is_complete=completeness["all_present"],
            is_accurate=accuracy["all_valid"],
            is_schema_compliant=schema_compliance["valid"],
            improvement_requests=improvement_requests,
            validation_details={
                "completeness": completeness,
                "accuracy": accuracy,
                "schema_compliance": schema_compliance
            }
        )
```

#### Step 6: Multi-Agent Reporting
```python
# Generation report
print(TokenReporter.format_periodic_report(
    pipeline.generator_agent.llm_client,
    "Generation Complete"
))

# Validation report
print(TokenReporter.format_periodic_report(
    pipeline.validator_agent.llm_client,
    "Validation Complete"
))

# Combined summary
print(TokenReporter.format_final_summary(
    pipeline.generator_agent.llm_client,
    pipeline.validator_agent.llm_client,
    mappings_count
))
```

### 3.3 Test Mode: Full Cycle

**Function**: `run_test_mode_gen_val_gen(project: str, generator_model: str, validator_model: str)`

**Delegates to**: `run_mapping_pipeline(project, generator_model, validator_model, max_cycles=1)`

## 4. Full Pipeline Execution

### 4.1 Pipeline Initialization
```python
def run_mapping_pipeline(project_name: str,
                        generator_model: str,
                        validator_model: str,
                        max_cycles: int = 3) -> Tuple[Dict, ValidationResult, Dict]:

    pipeline = IterativeValidationPipeline(
        project_name,
        max_cycles=max_cycles,
        generator_model=generator_model,
        validator_model=validator_model
    )
```

### 4.2 Iterative Improvement Cycles
```python
previous_feedback = None
final_mappings = None
final_validation = None

for cycle in range(max_cycles):
    print(f"\n🔄 Starting cycle {cycle + 1}/{max_cycles}")

    # Execute one complete cycle
    mappings, validation_result = pipeline.run_iterative_cycle(previous_feedback)

    final_mappings = mappings
    final_validation = validation_result

    # Check if we've achieved completion
    if validation_result.is_complete_and_valid():
        print(f"✅ Validation complete after {cycle + 1} cycles!")
        break

    # Prepare feedback for next cycle
    previous_feedback = validation_result.get_feedback_summary()
    print(f"📝 Feedback for next cycle: {len(validation_result.improvement_requests)} improvements needed")
```

### 4.3 Single Cycle Execution
```python
class IterativeValidationPipeline:
    def run_iterative_cycle(self, previous_feedback: Optional[str] = None) -> Tuple[Dict, ValidationResult]:
        """Execute one complete generation-validation cycle"""

        # Generation phase
        print("🔧 Generating mappings...")
        mappings = self.generator_agent.generate_mappings(previous_feedback)

        # Save intermediate results
        self._save_intermediate_mappings(mappings)

        # Validation phase
        print("🔍 Validating mappings...")
        validation_result = self.validator_agent.validate_mappings(mappings)

        # Save validation report
        self._save_validation_report(validation_result)

        return mappings, validation_result
```

## 5. Core Agent Classes Deep Dive

### 5.1 AgentLLMClient (Enhanced with Cache Tracking)

```python
class AgentLLMClient:
    def __init__(self, model: str, provider: str = "auto", api_key: Optional[str] = None):
        self.model = model or LLMConfig.DEFAULT_GENERATION_MODEL
        self.full_model_name = LLMConfig.MODELS.get(self.model, self.model)

        # Enhanced session tracking
        self.session_tokens = {
            "total_input_tokens": 0,
            "total_fresh_input_tokens": 0,    # NEW!
            "total_cached_input_tokens": 0,   # NEW!
            "total_output_tokens": 0,
            "total_tokens": 0,
            "call_count": 0,
            "call_history": []               # NEW!
        }

        # Initialize instructor client
        self.client = instructor.from_litellm(litellm.completion)

    def _track_token_usage(self, response: Any):
        """Enhanced tracking with cache detection"""
        # Extract cached token information (provider-specific)
        cached_tokens = 0
        fresh_input_tokens = input_tokens

        # OpenAI format: cached_tokens in prompt_tokens_details
        if hasattr(usage_data, 'prompt_tokens_details'):
            prompt_details = usage_data.prompt_tokens_details
            if hasattr(prompt_details, 'cached_tokens'):
                cached_tokens = prompt_details.cached_tokens or 0
                fresh_input_tokens = input_tokens - cached_tokens

        # Anthropic format: cache_creation/read_input_tokens
        elif hasattr(usage_data, 'cache_read_input_tokens'):
            cached_tokens = getattr(usage_data, 'cache_read_input_tokens', 0)
            fresh_input_tokens = input_tokens - cached_tokens

        # Update session totals with cache breakdown
        self.session_tokens["total_fresh_input_tokens"] += fresh_input_tokens
        self.session_tokens["total_cached_input_tokens"] += cached_tokens
        # ... other updates
```

### 5.2 GeneratorAgent Workflow

```python
class GeneratorAgent:
    def __init__(self, project_name: str, model: str = "claude-3-5-sonnet"):
        self.project_path = SCELLECTORPaths.get_project_path(project_name)
        self.workspace = SCELLECTORPaths.get_project_workspace(project_name)
        self.prompt_builder = PromptBuilder(str(self.project_path))
        self.llm_client = AgentLLMClient(model=model)

    def generate_mappings(self, previous_feedback: Optional[str] = None) -> Dict:
        """Main generation orchestration"""

        # 1. Gather all data sources
        deepsearch_content = self._read_all_deepsearch_files()
        annotation_data = self._read_annotation_data()

        # 2. Build comprehensive prompt
        prompt = self._build_generation_prompt(
            deepsearch_content,
            annotation_data,
            previous_feedback
        )

        # 3. Execute LLM generation with schema validation
        return self._execute_generation_task(prompt)

    def _read_all_deepsearch_files(self) -> Dict[str, str]:
        """Read all DeepSearch markdown files"""
        deepsearch_dir = self.project_path / "DeepSearch_results"
        content = {}

        for md_file in deepsearch_dir.glob("*.md"):
            with open(md_file, 'r', encoding='utf-8') as f:
                content[md_file.name] = f.read()

        return content

    def _read_annotation_data(self) -> Dict[str, Dict]:
        """Read processed annotation JSON files"""
        annotation_dir = self.project_path / "Annotations"
        annotation_data = {}

        for json_file in annotation_dir.glob("source_annotation_*.json"):
            with open(json_file, 'r') as f:
                data = json.load(f)
                cluster_id = str(data.get('cluster_id', ''))
                annotation_data[cluster_id] = data

        return annotation_data
```

### 5.3 ValidatorAgent Logic

```python
class ValidatorAgent:
    def __init__(self, project_name: str, model: str = "claude-3-5-haiku"):
        self.project_path = SCELLECTORPaths.get_project_path(project_name)
        self.annotation_file = self._find_annotation_file()
        self.llm_client = AgentLLMClient(model=model)

    def validate_mappings(self, mappings: Dict) -> ValidationResult:
        """Comprehensive validation of generated mappings"""

        # 1. Check completeness (all cell types mapped)
        completeness = self._check_completeness(mappings)

        # 2. Check accuracy (evidence matches source annotation)
        accuracy = self._check_accuracy(mappings)

        # 3. Check schema compliance (valid JSON structure)
        schema_compliance = self._check_schema_compliance(mappings)

        # 4. Compile improvement requests
        improvement_requests = []
        if not completeness["all_present"]:
            improvement_requests.extend(self._generate_completeness_requests(completeness))
        if not accuracy["all_valid"]:
            improvement_requests.extend(self._generate_accuracy_requests(accuracy))
        if not schema_compliance["valid"]:
            improvement_requests.extend(self._generate_schema_requests(schema_compliance))

        return ValidationResult(
            is_complete=completeness["all_present"],
            is_accurate=accuracy["all_valid"],
            is_schema_compliant=schema_compliance["valid"],
            improvement_requests=improvement_requests,
            validation_details={
                "completeness": completeness,
                "accuracy": accuracy,
                "schema_compliance": schema_compliance
            }
        )

    def _check_completeness(self, mappings: Dict) -> Dict:
        """Check if all annotated cell types are mapped"""
        expected_cell_types = set(self._get_annotated_cell_types())
        mapped_cell_types = set()

        for mapping in mappings.get('mappings', []):
            if 't_type_name' in mapping:
                mapped_cell_types.add(mapping['t_type_name'])

        missing_types = expected_cell_types - mapped_cell_types

        return {
            "all_present": len(missing_types) == 0,
            "expected_count": len(expected_cell_types),
            "mapped_count": len(mapped_cell_types),
            "missing_types": list(missing_types)
        }
```

## 6. Configuration Classes & Models

### 6.1 LLMConfig

```python
class LLMConfig:
    # Model mappings for different providers
    MODELS = {
        "claude-3-5-sonnet": "claude-3-5-sonnet-20241022",
        "claude-3-5-haiku": "claude-3-5-haiku-20241022",
        "gpt-4": "gpt-4-0125-preview",
        "gpt-5": "gpt-5",
        # ...
    }

    # Default models for quick switching
    DEFAULT_GENERATION_MODEL = "gpt-5"
    DEFAULT_VALIDATION_MODEL = "claude-3-5-haiku"

    # Model-specific parameters with enhanced handling
    MODEL_PARAMS = {
        "gpt-5": {"max_completion_tokens": 32000},  # Special handling
        "claude-3-5-sonnet": {"max_tokens": 100000, "temperature": 0.1},
        "gpt-4": {"max_tokens": 64000, "temperature": 0.1},
        # ...
    }
```

### 6.2 SCELLECTORPaths

```python
class SCELLECTORPaths:
    _root_cache: Optional[Path] = None

    @classmethod
    def get_root(cls) -> Path:
        if cls._root_cache is None:
            cls._root_cache = Path(__file__).parent.parent.parent
        return cls._root_cache

    @classmethod
    def get_project_path(cls, project_name: str) -> Path:
        return cls.get_root() / "data" / "projects" / project_name

    @classmethod
    def get_project_workspace(cls, project_name: str) -> Path:
        return cls.get_project_path(project_name) / "Agent_Workspace"
```

## 7. Enhanced Token Reporting System

### 7.1 TokenReporter Class

```python
class TokenReporter:
    @staticmethod
    def format_periodic_report(client: AgentLLMClient, operation_name: str) -> str:
        """Generate formatted periodic report for display during execution"""
        breakdown = client.get_detailed_cost_breakdown()

        # Extract components
        tokens = breakdown["tokens"]
        costs = breakdown["costs_usd"]
        cache_eff = breakdown["cache_efficiency"]

        # Format comprehensive report with cost breakdown
        return f"""
📊 {operation_name} Token Usage Report
{'=' * 50}
Model: {breakdown['model']}
Session Calls: {breakdown['call_count']}

💰 COST BREAKDOWN:
  Fresh Input:  ${costs['fresh_input']:>8.4f} ({tokens['fresh_input']:,} tokens)
  Cached Input: ${costs['cached_input']:>8.4f} ({tokens['cached_input']:,} tokens)
  Output:       ${costs['output']:>8.4f} ({tokens['output']:,} tokens)
  ────────────────────────────────────────
  Total Cost:   ${costs['total']:>8.4f} ({tokens['total']:,} tokens)

🔄 CACHE EFFICIENCY:
  Hit Rate: {cache_eff['hit_rate_percent']:>5.1f}%
  Savings:  ${cache_eff['savings_usd']:>8.4f}
"""

    @staticmethod
    def format_final_summary(generator_client: AgentLLMClient,
                           validator_client: Optional[AgentLLMClient] = None,
                           mappings_count: int = 0) -> str:
        """Generate comprehensive final summary report"""
        # Combines data from both agents
        # Provides optimization suggestions
        # Shows performance metrics
```

## 8. Data Flow & File Operations

### 8.1 File Structure Created During Execution

```
data/projects/Astrocytes/
├── Agent_Workspace/
│   ├── generated_mappings_2025-10-29T16:25:43.json
│   ├── validation_report_2025-10-29T16:26:15.json
│   ├── task_execution_context.json
│   └── current_generation.json
├── Reports/
│   ├── Astrocytes_mappings_validated_TIMESTAMP.json
│   └── Astrocytes_summary_TIMESTAMP.txt
└── ...
```

### 8.2 Data Flow Sequence

1. **Input Sources**:
   - `DeepSearch_results/*.md` → Literature synthesis
   - `Annotations/*.xlsx` → Source annotation data
   - `Annotations/source_annotation_*.json` → Processed annotations

2. **Processing Pipeline**:
   - Generator reads all sources → Creates comprehensive prompt
   - LLM generates structured mappings → Saves to Agent_Workspace
   - Validator checks completeness/accuracy → Creates validation report
   - If incomplete → Generates feedback for next cycle

3. **Output Products**:
   - Final validated mappings → Reports directory
   - Token usage summaries → Console output
   - Intermediate files → Agent_Workspace (for debugging)

## 9. Error Handling & Recovery

### 9.1 Common Failure Points & Handling

```python
# API Rate Limiting
try:
    response = self.llm_client.generate_structured_response(...)
except RateLimitError:
    logger.warning("Rate limit hit, retrying with backoff...")
    time.sleep(exponential_backoff)
    # Retry logic

# Invalid JSON Schema
try:
    validated_response = response_model.model_validate(response)
except ValidationError as e:
    logger.error(f"Schema validation failed: {e}")
    # Return error response with details

# Missing Annotation Files
if not self.annotation_file:
    logger.warning("No annotation file found, proceeding with limited validation")
    # Continue with reduced functionality
```

### 9.2 Graceful Degradation

- **Missing API Keys**: Continues with available providers
- **File Access Issues**: Logs errors but continues processing
- **Schema Violations**: Flags issues but completes cycle
- **Network Issues**: Implements retry with exponential backoff

## 10. Example Complete Execution

**Command**:
```bash
python scripts/run_llm_pipeline.py Astrocytes --test-mode gen-val --generator-model gpt-5 --validator-model claude-3-5-haiku
```

**Execution Sequence**:

1. **Initialization** (0.1s)
   - Parse arguments → `gpt-5`, `claude-3-5-haiku`, `gen-val`
   - Load configuration → Resolve model names
   - Check API keys → Validate access

2. **Pipeline Setup** (0.2s)
   - Create `IterativeValidationPipeline`
   - Initialize `GeneratorAgent` with GPT-5
   - Initialize `ValidatorAgent` with Claude-3.5-Haiku
   - Set up workspace directories

3. **Generation Phase** (15-30s)
   - Read DeepSearch files (4 markdown files)
   - Read annotation data (30 cell types)
   - Build comprehensive prompt (25,000+ tokens)
   - Call GPT-5 API → Generate structured mappings
   - Track tokens: 1,710 input (1,536 cached), 1,882 output

4. **Validation Phase** (5-10s)
   - Load generated mappings
   - Check completeness → Find missing cell types
   - Check accuracy → Validate against source annotations
   - Generate improvement requests

5. **Reporting Phase** (0.1s)
   - Format periodic reports for each agent
   - Calculate cost breakdown with cache efficiency
   - Display final summary with optimization suggestions

**Total Cost**: ~$0.0192 with 89.8% cache efficiency

This pipeline provides comprehensive cell type mapping with real-time cost tracking, cache optimization, and detailed validation reporting.