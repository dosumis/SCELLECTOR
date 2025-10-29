"""
LLM Configuration for SCELLECTOR

Easy configuration for switching between models and providers.
Set your API keys as environment variables or in .env file.
"""

import os
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Key Configuration
# Set these as environment variables or create a .env file
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Model Configurations for Different Use Cases
MODEL_CONFIGS = {
    # High Quality (Best for complex mappings)
    "high_quality": {
        "generator_model": "claude-3-5-sonnet",
        "validator_model": "claude-3-5-sonnet",
        "description": "Best quality mappings using Claude 3.5 Sonnet for both generation and validation"
    },

    # Balanced (Default - good quality, reasonable cost)
    "balanced": {
        "generator_model": "claude-3-5-sonnet",
        "validator_model": "claude-3-5-haiku",
        "description": "Good quality mappings with Sonnet for generation, Haiku for validation"
    },

    # Cost Effective (Lower cost)
    "cost_effective": {
        "generator_model": "claude-3-5-haiku",
        "validator_model": "claude-3-5-haiku",
        "description": "Cost-effective mappings using Claude 3.5 Haiku for both tasks"
    },

    # OpenAI Alternative
    "openai": {
        "generator_model": "gpt-4",
        "validator_model": "gpt-3.5-turbo",
        "description": "OpenAI models - GPT-4 for generation, GPT-3.5-turbo for validation"
    },

    # Mixed Providers
    "mixed": {
        "generator_model": "claude-3-5-sonnet",
        "validator_model": "gpt-3.5-turbo",
        "description": "Claude for generation, OpenAI for validation"
    },

    # GPT-5 (experimental)
    "gpt5": {
        "generator_model": "gpt-5",
        "validator_model": "gpt-5",
        "description": "GPT-5 for both generation and validation (experimental)"
    }
}

# Default configuration
DEFAULT_CONFIG = "balanced"

def get_model_config(config_name: str = None) -> Dict[str, str]:
    """
    Get model configuration by name

    Args:
        config_name: Configuration name (default: uses DEFAULT_CONFIG)

    Returns:
        Dictionary with generator_model and validator_model
    """
    config_name = config_name or DEFAULT_CONFIG

    if config_name not in MODEL_CONFIGS:
        available = ", ".join(MODEL_CONFIGS.keys())
        raise ValueError(f"Unknown config '{config_name}'. Available: {available}")

    return MODEL_CONFIGS[config_name]

def list_configs() -> None:
    """Print all available configurations"""
    print("Available LLM Configurations:")
    print("=" * 50)

    for name, config in MODEL_CONFIGS.items():
        marker = " (DEFAULT)" if name == DEFAULT_CONFIG else ""
        print(f"\n{name.upper()}{marker}:")
        print(f"  Generator: {config['generator_model']}")
        print(f"  Validator: {config['validator_model']}")
        print(f"  Description: {config['description']}")

def check_api_keys() -> Dict[str, bool]:
    """Check which API keys are available"""
    return {
        "anthropic": bool(ANTHROPIC_API_KEY),
        "openai": bool(OPENAI_API_KEY),
        "google": bool(GOOGLE_API_KEY)
    }

def setup_info() -> None:
    """Print setup information"""
    print("SCELLECTOR LLM Configuration")
    print("=" * 40)

    # Check API keys
    keys = check_api_keys()
    print("\nAPI Keys Status:")
    for provider, available in keys.items():
        status = "✅ Available" if available else "❌ Missing"
        print(f"  {provider.title()}: {status}")

    if not any(keys.values()):
        print("\n⚠️  No API keys found!")
        print("Set environment variables or create .env file:")
        print("  export ANTHROPIC_API_KEY='your-key'")
        print("  export OPENAI_API_KEY='your-key'")
        print("  export GOOGLE_API_KEY='your-key'")
        print("Or create .env file with:")
        print("  ANTHROPIC_API_KEY=your-key")
        print("  OPENAI_API_KEY=your-key")
        print("  GOOGLE_API_KEY=your-key")

    print(f"\nDefault Configuration: {DEFAULT_CONFIG}")
    default = MODEL_CONFIGS[DEFAULT_CONFIG]
    print(f"  Generator: {default['generator_model']}")
    print(f"  Validator: {default['validator_model']}")

if __name__ == "__main__":
    setup_info()
    print("\n")
    list_configs()