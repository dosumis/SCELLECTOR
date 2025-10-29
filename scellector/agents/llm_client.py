"""
LLM Client using LiteLLM + Instructor for structured outputs

Provides unified interface for multiple LLM providers with guaranteed JSON schema compliance.
"""

import os
import logging
from typing import Dict, Any, Optional, Type, TypeVar, List
from datetime import datetime

try:
    import litellm
    import instructor
    from pydantic import BaseModel

    # Configure LiteLLM to drop unsupported parameters automatically
    litellm.drop_params = True

except ImportError as e:
    raise ImportError(
        f"Required dependencies not installed: {e}. "
        "Run: pip install -e . to install dependencies from pyproject.toml"
    )

from .biology_models import CellTypeMappingSchema
from .workspace_models import ValidationReport

logger = logging.getLogger(__name__)

T = TypeVar('T', bound=BaseModel)


class LLMConfig:
    """Configuration for LLM models and providers"""

    # Model mappings for different providers
    MODELS = {
        # Anthropic Claude models
        "claude-3-5-sonnet": "claude-3-5-sonnet-20241022",
        "claude-3-5-haiku": "claude-3-5-haiku-20241022",
        "claude-3-opus": "claude-3-opus-20240229",

        # OpenAI models
        "gpt-4": "gpt-4-0125-preview",
        "gpt-4-turbo": "gpt-4-turbo-preview",
        "gpt-3.5-turbo": "gpt-3.5-turbo-0125",
        "gpt-5": "gpt-5",

        # Google models (if available)
        "gemini-pro": "gemini-pro",
        "gemini-1.5-pro": "gemini-1.5-pro-latest",
    }

    # Default models for quick switching
    DEFAULT_GENERATION_MODEL = "claude-3-5-sonnet"
    DEFAULT_VALIDATION_MODEL = "claude-3-5-haiku"  # Faster for validation tasks

    # Model-specific parameters
    MODEL_PARAMS = {
        "claude-3-5-sonnet": {"max_tokens": 100000, "temperature": 0.1},
        "claude-3-5-haiku": {"max_tokens": 100000, "temperature": 0.0},
        "gpt-4": {"max_tokens": 64000, "temperature": 0.1},
        "gpt-3.5-turbo": {"max_tokens": 16000, "temperature": 0.1},
        "gpt-5": {"max_completion_tokens": 32000},  # GPT-5 uses max_completion_tokens, no temperature support
    }


class AgentLLMClient:
    """
    Unified LLM client with structured output support for agent tasks

    Features:
    - Multi-provider support via LiteLLM
    - Structured outputs via Instructor + Pydantic
    - Easy model switching
    - Cost optimization through provider flexibility
    - Schema validation for cell type mapping tasks
    """

    def __init__(self,
                 model: str = None,
                 provider: str = "auto",
                 api_key: Optional[str] = None):
        """
        Initialize LLM client

        Args:
            model: Model name (e.g., "claude-3-5-sonnet", "gpt-4")
            provider: Provider hint ("anthropic", "openai", "auto")
            api_key: API key (if not set via environment)
        """

        self.model = model or LLMConfig.DEFAULT_GENERATION_MODEL
        self.provider = provider

        # Resolve model name to full identifier
        self.full_model_name = LLMConfig.MODELS.get(self.model, self.model)

        # Set up API keys if provided
        if api_key:
            self._set_api_key(api_key, provider)

        # Initialize instructor client with LiteLLM
        try:
            self.client = instructor.from_litellm(litellm.completion)
            logger.info(f"Initialized LLM client with model: {self.full_model_name}")
        except Exception as e:
            logger.error(f"Failed to initialize LLM client: {e}")
            raise

        # Get model parameters
        self.model_params = LLMConfig.MODEL_PARAMS.get(self.model, {
            "max_tokens": 16000
        })

        # Initialize token tracking
        self.session_tokens = {
            "total_input_tokens": 0,
            "total_output_tokens": 0,
            "total_tokens": 0,
            "call_count": 0,
            "session_start": datetime.now().isoformat()
        }

    def _set_api_key(self, api_key: str, provider: str):
        """Set API key for the specified provider"""
        if provider == "anthropic" or "claude" in self.model:
            os.environ["ANTHROPIC_API_KEY"] = api_key
        elif provider == "openai" or "gpt" in self.model:
            os.environ["OPENAI_API_KEY"] = api_key
        elif provider == "google" or "gemini" in self.model:
            os.environ["GOOGLE_API_KEY"] = api_key

    def switch_model(self, new_model: str):
        """Switch to a different model"""
        self.model = new_model
        self.full_model_name = LLMConfig.MODELS.get(new_model, new_model)
        self.model_params = LLMConfig.MODEL_PARAMS.get(new_model, {
            "max_tokens": 16000,
            "temperature": 0.1
        })
        logger.info(f"Switched to model: {self.full_model_name}")

    def _prepare_model_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare model parameters based on model-specific requirements"""
        prepared_params = params.copy()

        # Special handling for GPT-5
        if self.model == "gpt-5":
            # GPT-5 doesn't support temperature parameter
            if "temperature" in prepared_params:
                logger.debug("Removing temperature parameter for GPT-5 (not supported)")
                prepared_params.pop("temperature")

            # GPT-5 uses max_completion_tokens instead of max_tokens
            if "max_tokens" in prepared_params:
                max_tokens_value = prepared_params.pop("max_tokens")
                prepared_params["max_completion_tokens"] = max_tokens_value
                logger.debug(f"Converted max_tokens to max_completion_tokens for GPT-5: {max_tokens_value}")

        return prepared_params

    def _track_token_usage(self, response: Any):
        """Track token usage from LLM response"""
        try:
            # Try to access usage data from the response
            # Different response formats possible depending on provider/method
            usage_data = None

            # Check for usage in response object
            if hasattr(response, '_raw_response'):
                raw = response._raw_response
                if hasattr(raw, 'usage'):
                    usage_data = raw.usage
            elif hasattr(response, 'usage'):
                usage_data = response.usage

            if usage_data:
                # Extract token counts
                input_tokens = getattr(usage_data, 'prompt_tokens', 0) or getattr(usage_data, 'input_tokens', 0)
                output_tokens = getattr(usage_data, 'completion_tokens', 0) or getattr(usage_data, 'output_tokens', 0)
                total_tokens = getattr(usage_data, 'total_tokens', input_tokens + output_tokens)

                # Update session totals
                self.session_tokens["total_input_tokens"] += input_tokens
                self.session_tokens["total_output_tokens"] += output_tokens
                self.session_tokens["total_tokens"] += total_tokens
                self.session_tokens["call_count"] += 1

                logger.info(f"Token usage - Input: {input_tokens}, Output: {output_tokens}, Total: {total_tokens}")
                logger.info(f"Session totals - Input: {self.session_tokens['total_input_tokens']}, "
                           f"Output: {self.session_tokens['total_output_tokens']}, "
                           f"Total: {self.session_tokens['total_tokens']}, "
                           f"Calls: {self.session_tokens['call_count']}")
            else:
                logger.debug("No usage data available in response")

        except Exception as e:
            logger.debug(f"Could not extract token usage: {e}")

    def get_session_usage(self) -> Dict[str, Any]:
        """Get current session token usage"""
        return self.session_tokens.copy()

    def reset_session_usage(self):
        """Reset session token counters"""
        self.session_tokens = {
            "total_input_tokens": 0,
            "total_output_tokens": 0,
            "total_tokens": 0,
            "call_count": 0,
            "session_start": datetime.now().isoformat()
        }

    def generate_structured_response(self,
                                   prompt: str,
                                   response_model: Type[T],
                                   system_prompt: Optional[str] = None,
                                   **kwargs) -> T:
        """
        Generate structured response using Pydantic model validation

        Args:
            prompt: User prompt
            response_model: Pydantic model class for response structure
            system_prompt: Optional system prompt
            **kwargs: Additional parameters for the model

        Returns:
            Validated Pydantic model instance
        """

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        # Merge parameters with model-specific handling
        params = self._prepare_model_params({**self.model_params, **kwargs})

        try:
            logger.info(f"Generating structured response with {self.full_model_name}")
            logger.debug(f"Prompt length: {len(prompt)} chars")

            response = self.client.chat.completions.create(
                model=self.full_model_name,
                messages=messages,
                response_model=response_model,
                **params
            )

            # Track token usage if available in response
            self._track_token_usage(response)

            logger.info(f"Successfully generated {response_model.__name__} response")
            return response

        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            logger.error(f"Model: {self.full_model_name}")
            logger.error(f"Response model: {response_model.__name__}")
            raise

    def generate_cell_type_mappings(self,
                                  prompt: str,
                                  system_prompt: Optional[str] = None,
                                  **kwargs) -> CellTypeMappingSchema:
        """
        Generate cell type mappings with schema validation

        Args:
            prompt: Generation prompt with context and requirements
            system_prompt: Optional system prompt for task setup
            **kwargs: Additional model parameters

        Returns:
            Validated CellTypeMappingSchema
        """

        default_system = """You are an expert neurobiologist specializing in cell type classification.
Generate comprehensive cell type mappings following the exact JSON schema provided.
Ensure all evidence is validated against source annotations.
Focus on accuracy, completeness, and actionable analysis protocols."""

        system = system_prompt or default_system

        return self.generate_structured_response(
            prompt=prompt,
            response_model=CellTypeMappingSchema,
            system_prompt=system,
            **kwargs
        )

    def generate_validation_report(self,
                                 prompt: str,
                                 system_prompt: Optional[str] = None,
                                 **kwargs) -> ValidationReport:
        """
        Generate validation report for mappings

        Args:
            prompt: Validation prompt with mappings to check
            system_prompt: Optional system prompt for validation task
            **kwargs: Additional model parameters

        Returns:
            Validated ValidationReport
        """

        default_system = """You are a meticulous scientific validator.
Systematically check mappings for completeness, accuracy, and schema compliance.
Generate specific, actionable improvement requests for any issues found.
Be thorough but fair in your evaluation."""

        system = system_prompt or default_system

        return self.generate_structured_response(
            prompt=prompt,
            response_model=ValidationReport,
            system_prompt=system,
            **kwargs
        )

    def estimate_cost(self, prompt: str, response_model: Type[BaseModel]) -> Dict[str, float]:
        """
        Estimate cost for generation (approximate)

        Args:
            prompt: Input prompt
            response_model: Expected response model

        Returns:
            Cost estimates in USD
        """

        # Rough token estimation (actual usage may vary)
        input_tokens = len(prompt.split()) * 1.3  # Rough approximation

        # Estimate output tokens based on model complexity
        output_tokens = 1000  # Conservative estimate for cell type mappings

        # Rough cost estimates (as of 2024, subject to change)
        cost_per_1k_tokens = {
            "claude-3-5-sonnet": {"input": 0.003, "output": 0.015},
            "claude-3-5-haiku": {"input": 0.00025, "output": 0.00125},
            "gpt-4": {"input": 0.03, "output": 0.06},
            "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015},
        }

        rates = cost_per_1k_tokens.get(self.model, {"input": 0.001, "output": 0.002})

        input_cost = (input_tokens / 1000) * rates["input"]
        output_cost = (output_tokens / 1000) * rates["output"]
        total_cost = input_cost + output_cost

        return {
            "input_tokens": int(input_tokens),
            "output_tokens": int(output_tokens),
            "input_cost_usd": round(input_cost, 6),
            "output_cost_usd": round(output_cost, 6),
            "total_cost_usd": round(total_cost, 6),
            "model": self.model
        }

    def get_available_models(self) -> Dict[str, str]:
        """Get list of available models"""
        return LLMConfig.MODELS.copy()

    def get_model_info(self) -> Dict[str, Any]:
        """Get current model information"""
        return {
            "model": self.model,
            "full_model_name": self.full_model_name,
            "provider": self.provider,
            "parameters": self.model_params.copy()
        }


def create_client(model: str = None, **kwargs) -> AgentLLMClient:
    """
    Convenience function to create LLM client

    Args:
        model: Model name
        **kwargs: Additional client parameters

    Returns:
        Configured AgentLLMClient
    """
    return AgentLLMClient(model=model, **kwargs)


def get_recommended_models() -> Dict[str, str]:
    """
    Get recommended models for different tasks

    Returns:
        Dictionary mapping task types to recommended models
    """
    return {
        "generation": LLMConfig.DEFAULT_GENERATION_MODEL,
        "validation": LLMConfig.DEFAULT_VALIDATION_MODEL,
        "cost_effective": "claude-3-5-haiku",
        "high_quality": "claude-3-5-sonnet",
        "alternative": "gpt-4"
    }


if __name__ == "__main__":
    # Example usage
    client = create_client("claude-3-5-sonnet")

    print("Available models:", client.get_available_models())
    print("Current model info:", client.get_model_info())
    print("Recommended models:", get_recommended_models())