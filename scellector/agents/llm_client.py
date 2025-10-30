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


class TokenReporter:
    """
    Utility class for generating formatted token usage and cost reports
    """

    @staticmethod
    def format_periodic_report(client: 'AgentLLMClient', operation_name: str = "Operation") -> str:
        """
        Generate a formatted periodic report for display during pipeline execution

        Args:
            client: LLM client with usage data
            operation_name: Name of the current operation

        Returns:
            Formatted report string
        """
        breakdown = client.get_detailed_cost_breakdown()
        tokens = breakdown["tokens"]
        costs = breakdown["costs_usd"]
        cache_eff = breakdown["cache_efficiency"]

        # Latest call info
        latest_call = breakdown["call_history"][-1] if breakdown["call_history"] else None

        report = f"""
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

        if latest_call:
            report += f"""
📈 LATEST CALL:
  Input: {latest_call['input_tokens']:,} (Fresh: {latest_call['fresh_input_tokens']:,}, Cached: {latest_call['cached_input_tokens']:,})
  Output: {latest_call['output_tokens']:,}
  Cache Hit Rate: {latest_call['cache_hit_rate']:.1f}%
"""

        return report

    @staticmethod
    def format_final_summary(generator_client: 'AgentLLMClient',
                           validator_client: Optional['AgentLLMClient'] = None,
                           mappings_count: int = 0) -> str:
        """
        Generate a comprehensive final summary report

        Args:
            generator_client: Generator LLM client
            validator_client: Optional validator LLM client
            mappings_count: Number of mappings generated

        Returns:
            Formatted final summary
        """
        gen_breakdown = generator_client.get_detailed_cost_breakdown()

        total_cost = gen_breakdown["costs_usd"]["total"]
        total_tokens = gen_breakdown["tokens"]["total"]

        if validator_client:
            val_breakdown = validator_client.get_detailed_cost_breakdown()
            total_cost += val_breakdown["costs_usd"]["total"]
            total_tokens += val_breakdown["tokens"]["total"]

        summary = f"""
🎯 PIPELINE COMPLETION SUMMARY
{'=' * 60}

💰 TOTAL COST BREAKDOWN:
"""

        # Generator summary
        gen_costs = gen_breakdown["costs_usd"]
        gen_tokens = gen_breakdown["tokens"]
        gen_cache = gen_breakdown["cache_efficiency"]

        summary += f"""
🔧 GENERATOR ({gen_breakdown['model']}):
  Fresh Input:  ${gen_costs['fresh_input']:>8.4f} ({gen_tokens['fresh_input']:,} tokens)
  Cached Input: ${gen_costs['cached_input']:>8.4f} ({gen_tokens['cached_input']:,} tokens)
  Output:       ${gen_costs['output']:>8.4f} ({gen_tokens['output']:,} tokens)
  Cache Hit Rate: {gen_cache['hit_rate_percent']:>5.1f}%
  Subtotal:     ${gen_costs['total']:>8.4f}
"""

        # Validator summary (if present)
        if validator_client:
            val_costs = val_breakdown["costs_usd"]
            val_tokens = val_breakdown["tokens"]
            val_cache = val_breakdown["cache_efficiency"]

            summary += f"""
🔍 VALIDATOR ({val_breakdown['model']}):
  Fresh Input:  ${val_costs['fresh_input']:>8.4f} ({val_tokens['fresh_input']:,} tokens)
  Cached Input: ${val_costs['cached_input']:>8.4f} ({val_tokens['cached_input']:,} tokens)
  Output:       ${val_costs['output']:>8.4f} ({val_tokens['output']:,} tokens)
  Cache Hit Rate: {val_cache['hit_rate_percent']:>5.1f}%
  Subtotal:     ${val_costs['total']:>8.4f}
"""

        summary += f"""
──────────────────────────────────────────────────
💵 TOTAL SESSION COST: ${total_cost:>8.4f} ({total_tokens:,} tokens)
"""

        # Performance metrics
        if mappings_count > 0:
            cost_per_mapping = total_cost / mappings_count
            summary += f"""
📊 PERFORMANCE METRICS:
  Mappings Generated: {mappings_count:,}
  Cost per Mapping:   ${cost_per_mapping:>8.4f}
  Total API Calls:    {gen_breakdown['call_count']}{'+ ' + str(val_breakdown['call_count']) if validator_client else ''}
"""

        # Optimization suggestions
        overall_cache_rate = (gen_cache['hit_rate_percent'] + (val_cache['hit_rate_percent'] if validator_client else 0)) / (2 if validator_client else 1)

        summary += f"""
💡 OPTIMIZATION SUGGESTIONS:
"""
        if overall_cache_rate < 20:
            summary += "  • Consider longer contexts to improve cache hit rates\n"
        if overall_cache_rate > 50:
            summary += "  • Excellent cache efficiency! Cost savings achieved.\n"

        total_savings = gen_cache['savings_usd'] + (val_cache['savings_usd'] if validator_client else 0)
        if total_savings > 0:
            summary += f"  • Cache savings: ${total_savings:.4f} (vs no caching)\n"

        return summary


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
    DEFAULT_GENERATION_MODEL = "gpt-5"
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

        # Initialize enhanced token tracking
        self.session_tokens = {
            "total_input_tokens": 0,
            "total_fresh_input_tokens": 0,
            "total_cached_input_tokens": 0,
            "total_output_tokens": 0,
            "total_tokens": 0,
            "call_count": 0,
            "session_start": datetime.now().isoformat(),
            "call_history": []  # Store per-call details for reporting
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
        """Track token usage from LLM response with cached token detection"""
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
                # Extract basic token counts
                input_tokens = getattr(usage_data, 'prompt_tokens', 0) or getattr(usage_data, 'input_tokens', 0)
                output_tokens = getattr(usage_data, 'completion_tokens', 0) or getattr(usage_data, 'output_tokens', 0)
                total_tokens = getattr(usage_data, 'total_tokens', input_tokens + output_tokens)

                # Extract cached token information (provider-specific)
                cached_tokens = 0
                fresh_input_tokens = input_tokens

                # OpenAI format: cached_tokens in prompt_tokens_details
                if hasattr(usage_data, 'prompt_tokens_details'):
                    prompt_details = usage_data.prompt_tokens_details
                    if hasattr(prompt_details, 'cached_tokens'):
                        cached_tokens = prompt_details.cached_tokens or 0
                        fresh_input_tokens = input_tokens - cached_tokens

                # Anthropic format: cache_creation_input_tokens, cache_read_input_tokens
                elif hasattr(usage_data, 'cache_creation_input_tokens') or hasattr(usage_data, 'cache_read_input_tokens'):
                    cache_creation = getattr(usage_data, 'cache_creation_input_tokens', 0) or 0
                    cache_read = getattr(usage_data, 'cache_read_input_tokens', 0) or 0
                    cached_tokens = cache_read
                    # For Anthropic, fresh tokens include cache creation + normal input
                    fresh_input_tokens = input_tokens - cache_read

                # Create call record
                call_record = {
                    "timestamp": datetime.now().isoformat(),
                    "model": self.model,
                    "input_tokens": input_tokens,
                    "fresh_input_tokens": fresh_input_tokens,
                    "cached_input_tokens": cached_tokens,
                    "output_tokens": output_tokens,
                    "total_tokens": total_tokens,
                    "cache_hit_rate": (cached_tokens / input_tokens * 100) if input_tokens > 0 else 0
                }

                # Update session totals
                self.session_tokens["total_input_tokens"] += input_tokens
                self.session_tokens["total_fresh_input_tokens"] += fresh_input_tokens
                self.session_tokens["total_cached_input_tokens"] += cached_tokens
                self.session_tokens["total_output_tokens"] += output_tokens
                self.session_tokens["total_tokens"] += total_tokens
                self.session_tokens["call_count"] += 1
                self.session_tokens["call_history"].append(call_record)

                # Enhanced logging
                cache_rate = (cached_tokens / input_tokens * 100) if input_tokens > 0 else 0
                logger.info(f"Token usage - Input: {input_tokens} (Fresh: {fresh_input_tokens}, Cached: {cached_tokens}), "
                           f"Output: {output_tokens}, Cache hit rate: {cache_rate:.1f}%")
                logger.info(f"Session totals - Input: {self.session_tokens['total_input_tokens']}, "
                           f"Fresh: {self.session_tokens['total_fresh_input_tokens']}, "
                           f"Cached: {self.session_tokens['total_cached_input_tokens']}, "
                           f"Output: {self.session_tokens['total_output_tokens']}, "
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
            "total_fresh_input_tokens": 0,
            "total_cached_input_tokens": 0,
            "total_output_tokens": 0,
            "total_tokens": 0,
            "call_count": 0,
            "session_start": datetime.now().isoformat(),
            "call_history": []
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

    def generate_text(self, prompt: str, **kwargs) -> str:
        """
        Simple text generation for basic testing and simple queries

        Args:
            prompt: Input prompt text
            **kwargs: Additional parameters for the model

        Returns:
            Generated text response
        """
        messages = [{"role": "user", "content": prompt}]

        # Merge parameters with model-specific handling
        params = self._prepare_model_params({**self.model_params, **kwargs})

        try:
            logger.info(f"Generating simple text with {self.full_model_name}")
            logger.debug(f"Prompt: {prompt[:100]}...")

            # Use litellm directly for simple text generation (not instructor)
            import litellm
            response = litellm.completion(
                model=self.full_model_name,
                messages=messages,
                **params
            )

            # Track token usage if available
            self._track_token_usage(response)

            # Extract text content
            text_response = response.choices[0].message.content
            logger.info(f"Generated text response ({len(text_response)} chars)")

            return text_response

        except Exception as e:
            logger.error(f"Text generation failed: {e}")
            logger.error(f"Model: {self.full_model_name}")
            raise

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

        # Updated pricing (per 1M tokens, as of 2024/2025)
        cost_per_1m_tokens = {
            "gpt-5": {
                "input": 1.25,          # $1.250 / 1M tokens
                "cached_input": 0.125,  # $0.125 / 1M tokens (90% discount)
                "output": 10.0          # $10.000 / 1M tokens
            },
            "gpt-4": {
                "input": 30.0,
                "cached_input": 15.0,   # 50% discount (estimated)
                "output": 60.0
            },
            "gpt-3.5-turbo": {
                "input": 0.5,
                "cached_input": 0.25,   # 50% discount (estimated)
                "output": 1.5
            },
            "claude-3-5-sonnet": {
                "input": 3.0,
                "cached_input": 0.3,    # 90% discount (estimated)
                "output": 15.0
            },
            "claude-3-5-haiku": {
                "input": 0.25,
                "cached_input": 0.025,  # 90% discount (estimated)
                "output": 1.25
            }
        }

        rates = cost_per_1m_tokens.get(self.model, {"input": 1.0, "cached_input": 0.5, "output": 2.0})

        # For estimation, assume no caching (conservative estimate)
        input_cost = (input_tokens / 1_000_000) * rates["input"]
        output_cost = (output_tokens / 1_000_000) * rates["output"]
        total_cost = input_cost + output_cost

        return {
            "input_tokens": int(input_tokens),
            "output_tokens": int(output_tokens),
            "input_cost_usd": round(input_cost, 6),
            "output_cost_usd": round(output_cost, 6),
            "total_cost_usd": round(total_cost, 6),
            "model": self.model,
            "note": "Estimate assumes no caching - actual costs may be lower"
        }

    def get_detailed_cost_breakdown(self) -> Dict[str, Any]:
        """
        Calculate detailed cost breakdown based on actual usage with cache information

        Returns:
            Detailed cost analysis including cached vs fresh input costs
        """
        # Updated pricing (per 1M tokens, as of 2024/2025)
        cost_per_1m_tokens = {
            "gpt-5": {
                "input": 1.25,          # $1.250 / 1M tokens
                "cached_input": 0.125,  # $0.125 / 1M tokens (90% discount)
                "output": 10.0          # $10.000 / 1M tokens
            },
            "gpt-4": {
                "input": 30.0,
                "cached_input": 15.0,   # 50% discount (estimated)
                "output": 60.0
            },
            "gpt-3.5-turbo": {
                "input": 0.5,
                "cached_input": 0.25,   # 50% discount (estimated)
                "output": 1.5
            },
            "claude-3-5-sonnet": {
                "input": 3.0,
                "cached_input": 0.3,    # 90% discount (estimated)
                "output": 15.0
            },
            "claude-3-5-haiku": {
                "input": 0.25,
                "cached_input": 0.025,  # 90% discount (estimated)
                "output": 1.25
            }
        }

        rates = cost_per_1m_tokens.get(self.model, {"input": 1.0, "cached_input": 0.5, "output": 2.0})

        # Calculate costs based on actual usage
        fresh_input_cost = (self.session_tokens["total_fresh_input_tokens"] / 1_000_000) * rates["input"]
        cached_input_cost = (self.session_tokens["total_cached_input_tokens"] / 1_000_000) * rates["cached_input"]
        output_cost = (self.session_tokens["total_output_tokens"] / 1_000_000) * rates["output"]
        total_cost = fresh_input_cost + cached_input_cost + output_cost

        # Calculate cache efficiency
        total_input = self.session_tokens["total_input_tokens"]
        cached_input = self.session_tokens["total_cached_input_tokens"]
        cache_hit_rate = (cached_input / total_input * 100) if total_input > 0 else 0

        # Calculate savings from caching
        cost_without_cache = (total_input / 1_000_000) * rates["input"]
        savings = cost_without_cache - (fresh_input_cost + cached_input_cost)

        return {
            "model": self.model,
            "session_start": self.session_tokens["session_start"],
            "call_count": self.session_tokens["call_count"],

            # Token counts
            "tokens": {
                "total_input": self.session_tokens["total_input_tokens"],
                "fresh_input": self.session_tokens["total_fresh_input_tokens"],
                "cached_input": self.session_tokens["total_cached_input_tokens"],
                "output": self.session_tokens["total_output_tokens"],
                "total": self.session_tokens["total_tokens"]
            },

            # Cost breakdown
            "costs_usd": {
                "fresh_input": round(fresh_input_cost, 6),
                "cached_input": round(cached_input_cost, 6),
                "output": round(output_cost, 6),
                "total": round(total_cost, 6)
            },

            # Cache efficiency
            "cache_efficiency": {
                "hit_rate_percent": round(cache_hit_rate, 1),
                "savings_usd": round(savings, 6),
                "cost_without_cache_usd": round(cost_without_cache, 6)
            },

            # Pricing rates used
            "rates_per_1m_tokens": rates,

            # Per-call history
            "call_history": self.session_tokens["call_history"]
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