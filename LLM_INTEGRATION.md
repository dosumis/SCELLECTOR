# SCELLECTOR LLM Integration

This document describes the LiteLLM + Instructor integration for SCELLECTOR's cell type mapping pipeline.

## 🎯 Overview

The pipeline now supports real LLM integration with:
- **Multi-provider support**: Claude, GPT-4, Gemini, etc.
- **Structured outputs**: Guaranteed JSON schema compliance
- **Cost optimization**: Easy provider switching for cost comparison
- **Type safety**: Auto-generated Pydantic models from JSON schemas
- **Clean separation**: Biology schema separate from agent infrastructure

## 🏗️ Architecture

### Schema Structure
```
Schema/
├── celltype_mapping_schema.json     # Pure biology (main outputs)
├── agent_workspace_schema.json      # Agent communication
└── pipeline_report_schema.json      # Clean reports

src/agents/
├── biology_models.py               # Auto-generated from biology schema
├── workspace_models.py             # Auto-generated from workspace schema
├── report_models.py                # Auto-generated from report schema
└── llm_client.py                   # LiteLLM + Instructor wrapper
```

### Agent Updates
- **GeneratorAgent**: Uses LLM for mapping generation with structured output validation
- **ValidatorAgent**: Uses LLM for validation with faster models
- **IterativeValidationPipeline**: Configurable models for each agent

## 🚀 Quick Start

### 1. Set Up API Keys
```bash
export ANTHROPIC_API_KEY="your-anthropic-key"
export OPENAI_API_KEY="your-openai-key"
```

### 2. Test Installation
```bash
# Full integration test (requires API keys)
python test_llm_integration.py

# Basic client test (no API keys required)
python test_llm_client_basic.py
```

### 3. Check Configuration
```bash
python run_llm_pipeline.py --check-setup
```

### 4. Run Pipeline
```bash
# Use default balanced configuration (Claude Sonnet + Haiku)
python run_llm_pipeline.py

# Use high-quality configuration (Claude Sonnet for both)
python run_llm_pipeline.py --config high_quality

# Use cost-effective configuration (Claude Haiku for both)
python run_llm_pipeline.py --config cost_effective

# Use OpenAI models
python run_llm_pipeline.py --config openai

# Custom models
python run_llm_pipeline.py --generator-model gpt-4 --validator-model claude-3-5-haiku
```

## 📊 Model Configurations

| Configuration | Generator | Validator | Use Case |
|--------------|-----------|-----------|----------|
| `high_quality` | Claude 3.5 Sonnet | Claude 3.5 Sonnet | Best quality |
| `balanced` (default) | Claude 3.5 Sonnet | Claude 3.5 Haiku | Good quality, reasonable cost |
| `cost_effective` | Claude 3.5 Haiku | Claude 3.5 Haiku | Lower cost |
| `openai` | GPT-4 | GPT-3.5 Turbo | OpenAI alternative |
| `mixed` | Claude 3.5 Sonnet | GPT-3.5 Turbo | Cross-provider |

### Token Limits and Model-Specific Features

| Model | Max Tokens | Special Notes |
|-------|------------|---------------|
| Claude 3.5 Sonnet | 100,000 | Full temperature control (0.0-1.0) |
| Claude 3.5 Haiku | 100,000 | Full temperature control (0.0-1.0) |
| GPT-4 | 64,000 | Full temperature control (0.0-2.0) |
| GPT-3.5 Turbo | 16,000 | Full temperature control (0.0-2.0) |
| GPT-5 | 32,000 | Uses `max_completion_tokens`, no temperature control |

**Note**: GPT-5 has special parameter handling - temperature is not supported and `max_completion_tokens` is used instead of `max_tokens`.

## 💰 Cost Estimation

The system provides cost estimates before running:

```python
from src.agents.llm_client import AgentLLMClient
from src.agents.biology_models import CellTypeMappingSchema

client = AgentLLMClient("claude-3-5-sonnet")
cost = client.estimate_cost(prompt, CellTypeMappingSchema)
print(f"Estimated cost: ${cost['total_cost_usd']:.4f}")
```

## 🔄 Programmatic Usage

```python
from src.agents.iterative_pipeline import IterativeValidationPipeline

# Create pipeline with custom models
pipeline = IterativeValidationPipeline(
    "Astrocytes",
    max_cycles=3,
    generator_model="claude-3-5-sonnet",
    validator_model="claude-3-5-haiku"
)

# Run pipeline
final_mappings, validation_result = pipeline.run_iterative_cycle()

# Check results
if validation_result.is_complete_and_valid():
    print("✅ All validation checks passed!")
else:
    print(f"⚠️ {len(validation_result.improvement_requests)} issues remaining")
```

## 📁 Output Structure

### Agent Workspace (`Projects/<project_name>/Agent_Workspace/`)
- `task_execution_context.json` - LLM execution context
- `generated_mappings_{timestamp}.json` - Raw LLM outputs
- `validation_report_{timestamp}.json` - Validation results
- Debug and transparency files

### Reports (`Projects/<project_name>/Reports/`)
- `Astrocytes_mappings_validated_{timestamp}.json` - Final validated outputs
- `Astrocytes_mappings_draft_{timestamp}.json` - Partial outputs with issues
- `Astrocytes_summary_{timestamp}.txt` - Human-readable summary

## 🔧 Advanced Configuration

### Custom LLM Client
```python
from src.agents.llm_client import AgentLLMClient

# Initialize with specific model
client = AgentLLMClient(
    model="claude-3-5-sonnet",
    provider="anthropic"
)

# Switch models dynamically
client.switch_model("gpt-4")

# Generate with custom parameters
result = client.generate_cell_type_mappings(
    prompt=prompt,
    temperature=0.0,
    max_tokens=32000  # Use realistic token limits
)
```

### Schema Regeneration
When schemas change, regenerate Pydantic models:

```bash
source .venv/bin/activate

# Regenerate all models
datamodel-codegen --input Schema/celltype_mapping_schema.json --output src/agents/biology_models.py
datamodel-codegen --input Schema/agent_workspace_schema.json --output src/agents/workspace_models.py
datamodel-codegen --input Schema/pipeline_report_schema.json --output src/agents/report_models.py
```

## 🐛 Troubleshooting

### Common Issues

**Import Errors**
```bash
# Reinstall dependencies
pip install -e .
```

**API Key Issues**
```bash
# Check API keys
python run_llm_pipeline.py --check-setup

# Set keys
export ANTHROPIC_API_KEY="your-key"
```

**Schema Validation Errors**
- Check that Pydantic models are up-to-date with JSON schemas
- Regenerate models if schemas changed

**LLM Generation Failures**
- Check API key validity and quota
- Try switching to a different model
- Check network connectivity

### Debug Mode

Enable detailed logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🎯 Benefits Achieved

✅ **Single Source of Truth**: All schemas in JSON, Pydantic auto-generated
✅ **Clean Separation**: Biology vs infrastructure completely separated
✅ **Multi-Provider**: Easy switching between Claude, GPT-4, Gemini
✅ **Type Safety**: Pydantic validation for all outputs
✅ **Cost Optimization**: Provider comparison and cost estimation
✅ **Structured Outputs**: Guaranteed schema compliance via Instructor
✅ **Backward Compatibility**: Existing pipeline interface preserved

## 📈 Performance Tips

1. **Use Haiku for validation** - 5x faster and cheaper than Sonnet
2. **Batch operations** - Multiple mappings per generation call
3. **Cache results** - Agent workspace preserves intermediate results
4. **Monitor costs** - Use cost estimation before large runs
5. **Provider switching** - Compare quality/cost across providers

## 🔮 Future Enhancements

- **Tool integration**: File operations, web search via LangChain
- **Memory systems**: Cross-cycle learning and improvement
- **Parallel processing**: Multiple agents working simultaneously
- **Custom models**: Fine-tuned models for cell type classification
- **Real-time validation**: Streaming validation during generation