# LLM Agent Library Recommendations for SCELLECTOR

## Overview
Recommendations for integrating LLM agent libraries with the existing SCELLECTOR codebase to enable actual Claude API calls and model switching capabilities.

## Current State
The existing agent code (`src/agents/iterative_pipeline.py`) simulates agent behavior with local data processing but doesn't make actual LLM API calls.

## Top Library Recommendations

### 1. **LangChain** (Most Popular)
```python
from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_tool_calling_agent

# Easy provider switching
claude_model = ChatAnthropic(model="claude-3-5-sonnet-20241022")
openai_model = ChatOpenAI(model="gpt-4")
```

**Pros:**
- Extensive ecosystem and tool integrations
- Provider-agnostic agent framework
- Good documentation and community
- Works well with structured outputs (JSON schemas)

**Cons:**
- Can be heavyweight/complex
- Frequent API changes

### 2. **LiteLLM** (Best for Model Switching)
```python
import litellm

# Unified interface across providers
response = litellm.completion(
    model="claude-3-5-sonnet-20241022",  # or "gpt-4", "gemini-pro"
    messages=[{"role": "user", "content": prompt}]
)
```

**Pros:**
- 100+ model support with unified API
- Easy provider switching
- Lightweight and focused
- Great for the use case

**Cons:**
- Less agent-specific features
- Would need to build agent logic yourself

### 3. **CrewAI** (Specialized for Multi-Agent)
```python
from crewai import Agent, Task, Crew

generator_agent = Agent(
    role="Cell Type Mapper",
    goal="Generate comprehensive cell type mappings",
    llm=claude_model  # Easy to swap models
)
```

**Pros:**
- Built specifically for multi-agent workflows
- Matches existing GeneratorAgent/ValidatorAgent pattern
- Good orchestration features

**Cons:**
- Newer/smaller ecosystem
- Less flexible than LangChain

### 4. **Instructor** (For Structured Outputs)
```python
import instructor
from anthropic import Anthropic

client = instructor.from_anthropic(Anthropic())

# Perfect for JSON schema requirements
result = client.chat.completions.create(
    model="claude-3-5-sonnet-20241022",
    response_model=CellTypeMappingSchema,
    messages=[{"role": "user", "content": prompt}]
)
```

**Pros:**
- Excellent for structured JSON outputs
- Type-safe with Pydantic models
- Works with multiple providers

## Recommended Approach: LiteLLM + Instructor

Given the current architecture, the **LiteLLM + Instructor** combination provides the best balance of:
- Model flexibility
- Structured output support
- Minimal refactoring required

### Implementation Example

#### 1. Create LLM Client Wrapper
```python
# src/agents/llm_client.py
import litellm
import instructor
from typing import Dict, Any, Optional

class AgentLLMClient:
    def __init__(self, model: str = "claude-3-5-sonnet-20241022"):
        self.model = model
        self.client = instructor.from_litellm(litellm.completion)

    def generate_mappings(self, prompt: str, schema: Dict) -> Dict:
        return self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            response_model=schema
        )

    def switch_model(self, new_model: str):
        self.model = new_model
```

#### 2. Modify Existing GeneratorAgent
```python
def _execute_task_tool(self, task_prompt: str) -> Optional[Dict]:
    """Execute REAL Task tool using LLM"""

    client = AgentLLMClient(model="claude-3-5-sonnet-20241022")

    try:
        result = client.generate_mappings(
            prompt=task_prompt,
            schema=CellTypeMappingSchema
        )
        return result
    except Exception as e:
        logger.error(f"LLM execution failed: {e}")
        return None
```

## Benefits of This Approach

1. **Easy Model Switching**: Change models with a single parameter
2. **Structured Outputs**: Guaranteed JSON schema compliance
3. **Minimal Refactoring**: Works with existing agent architecture
4. **Provider Flexibility**: Support for Claude, OpenAI, Gemini, etc.
5. **Type Safety**: Pydantic model validation

## Next Steps

1. Add dependencies to `pyproject.toml`:
   ```toml
   dependencies = [
       "litellm",
       "instructor",
       "pydantic"
   ]
   ```

2. Create Pydantic models for JSON schemas
3. Replace local processing with LLM calls in agent methods
4. Add configuration for model selection
5. Test with different providers

## Alternative Approaches

- **Full LangChain**: If you need extensive tool integrations
- **CrewAI**: If you want purpose-built multi-agent framework
- **Direct Provider SDKs**: If you prefer minimal dependencies

The LiteLLM + Instructor approach provides the best foundation for the current codebase while maintaining flexibility for future expansion.