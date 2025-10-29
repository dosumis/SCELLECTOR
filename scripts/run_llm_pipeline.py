#!/usr/bin/env python3
"""
SCELLECTOR LLM Pipeline Runner

Easy way to run the cell type mapping pipeline with different LLM configurations.
"""

import sys
import argparse
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add package to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from llm_config import get_model_config, list_configs, setup_info, check_api_keys
from scellector.agents import IterativeValidationPipeline

def main():
    parser = argparse.ArgumentParser(
        description="Run SCELLECTOR cell type mapping pipeline with LLM integration"
    )
    parser.add_argument(
        "project",
        nargs="?",
        default="Astrocytes",
        help="Project name to run (default: Astrocytes)"
    )
    parser.add_argument(
        "--config",
        choices=["high_quality", "balanced", "cost_effective", "openai", "mixed", "gpt5"],
        default="balanced",
        help="LLM configuration to use (default: balanced)"
    )
    parser.add_argument(
        "--cycles",
        type=int,
        default=3,
        help="Maximum number of iterative cycles (default: 3)"
    )
    parser.add_argument(
        "--list-configs",
        action="store_true",
        help="List available configurations and exit"
    )
    parser.add_argument(
        "--check-setup",
        action="store_true",
        help="Check API key setup and exit"
    )
    parser.add_argument(
        "--generator-model",
        help="Override generator model (e.g., claude-3-5-sonnet)"
    )
    parser.add_argument(
        "--validator-model",
        help="Override validator model (e.g., claude-3-5-haiku)"
    )

    args = parser.parse_args()

    if args.list_configs:
        list_configs()
        return 0

    if args.check_setup:
        setup_info()
        return 0

    # Check API keys
    keys = check_api_keys()
    if not any(keys.values()):
        print("❌ No API keys found! Please set up API keys first.")
        print("Use --check-setup for more information.")
        return 1

    # Get model configuration
    try:
        config = get_model_config(args.config)
        generator_model = args.generator_model or config["generator_model"]
        validator_model = args.validator_model or config["validator_model"]
    except ValueError as e:
        print(f"❌ {e}")
        print("Use --list-configs to see available configurations.")
        return 1

    # Print run information
    print(f"🚀 Running SCELLECTOR LLM Pipeline")
    print(f"Project: {args.project}")
    print(f"Configuration: {args.config}")
    print(f"Generator Model: {generator_model}")
    print(f"Validator Model: {validator_model}")
    print(f"Max Cycles: {args.cycles}")
    print("-" * 50)

    try:
        # Run the pipeline
        final_mappings, validation_result, token_usage = run_mapping_pipeline(
            args.project,
            generator_model=generator_model,
            validator_model=validator_model,
            max_cycles=args.cycles
        )

        # Print results
        print("\n🎉 Pipeline completed!")
        print(f"Final validation status:")
        print(f"  Complete: {'✅' if validation_result.is_complete else '❌'}")
        print(f"  Accurate: {'✅' if validation_result.is_accurate else '❌'}")
        print(f"  Schema compliant: {'✅' if validation_result.is_schema_compliant else '❌'}")
        print(f"  Mappings generated: {len(final_mappings.get('mappings', []))}")
        print(f"  Improvement requests: {len(validation_result.improvement_requests)}")

        if validation_result.is_complete_and_valid():
            print("\n🎯 SUCCESS: All validation checks passed!")
        else:
            print(f"\n⚠️  PARTIAL: {len(validation_result.improvement_requests)} issues remaining")

        # Display token usage information
        print(f"\n📊 TOKEN USAGE:")
        print(f"  Generator ({generator_model}):")
        print(f"    Input tokens: {token_usage['generator']['total_input_tokens']:,}")
        print(f"    Output tokens: {token_usage['generator']['total_output_tokens']:,}")
        print(f"    Total tokens: {token_usage['generator']['total_tokens']:,}")
        print(f"    API calls: {token_usage['generator']['call_count']}")

        print(f"  Validator ({validator_model}):")
        print(f"    Input tokens: {token_usage['validator']['total_input_tokens']:,}")
        print(f"    Output tokens: {token_usage['validator']['total_output_tokens']:,}")
        print(f"    Total tokens: {token_usage['validator']['total_tokens']:,}")
        print(f"    API calls: {token_usage['validator']['call_count']}")

        print(f"  TOTAL SESSION:")
        print(f"    Total tokens: {token_usage['total_tokens']:,}")
        print(f"    Total calls: {token_usage['total_calls']}")

        print(f"\n📁 Check outputs in: Projects/{args.project}/Reports/")

        return 0

    except KeyboardInterrupt:
        print("\n⏹️  Pipeline interrupted by user")
        return 1
    except Exception as e:
        print(f"\n❌ Pipeline failed: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())