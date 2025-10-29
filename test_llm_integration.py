#!/usr/bin/env python3
"""
Test script for LiteLLM + Instructor integration with SCELLECTOR

This script tests the LLM integration without requiring API keys by using
a simple validation test first.
"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_imports():
    """Test that all components can be imported successfully"""
    print("🧪 Testing imports...")

    try:
        from agents.llm_client import AgentLLMClient
        from agents.biology_models import CellTypeMappingSchema
        from agents.workspace_models import ValidationReport
        from agents.iterative_pipeline import GeneratorAgent, ValidatorAgent, IterativeValidationPipeline
        print("✅ All imports successful!")
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def test_model_initialization():
    """Test that models can be created and configured"""
    print("\n🧪 Testing model initialization...")

    try:
        from agents.llm_client import AgentLLMClient

        # Test client creation (without API calls)
        client = AgentLLMClient(model="claude-3-5-sonnet")
        print(f"✅ Created LLM client with model: {client.model}")

        # Test model switching
        client.switch_model("gpt-4")
        print(f"✅ Switched to model: {client.model}")

        # Test model info
        info = client.get_model_info()
        print(f"✅ Model info: {info['model']}")

        # Test available models
        models = client.get_available_models()
        print(f"✅ Available models: {len(models)} models")

        return True
    except Exception as e:
        print(f"❌ Model initialization failed: {e}")
        return False

def test_schema_validation():
    """Test that Pydantic models work correctly"""
    print("\n🧪 Testing schema validation...")

    try:
        from agents.biology_models import CellTypeMappingSchema, CellTypeMapping, Reference
        from datetime import datetime

        # Test creating a minimal valid mapping
        minimal_mapping = {
            "mappings": [
                {
                    "t_type_name": "Test Cell Type",
                    "source_annotation": {
                        "markers": ["Gfap", "S100b"],
                        "annotation_source": "test_data.xlsx",
                        "validation_timestamp": datetime.now().isoformat()
                    },
                    "mappings": [
                        {
                            "mapped_type_name": "Test Classical Type",
                            "classical_type_description": {
                                "morphology": "Test morphology description",
                                "anatomical_location": "Test location",
                                "functional_properties": "Test functional properties",
                                "supporting_references": [
                                    {
                                        "miniref": "Test et al. 2024",
                                        "title": "Test Reference",
                                        "authors": "Test Author"
                                    }
                                ]
                            },
                            "evidence": [
                                {
                                    "type": "marker",
                                    "value": "Gfap",
                                    "source_validation": {
                                        "validated": True,
                                        "validation_method": "exact_match"
                                    }
                                }
                            ]
                        }
                    ]
                }
            ]
        }

        # Validate with Pydantic
        validated = CellTypeMappingSchema(**minimal_mapping)
        print(f"✅ Schema validation successful! Generated {len(validated.mappings)} mappings")

        return True
    except Exception as e:
        print(f"❌ Schema validation failed: {e}")
        return False

def test_pipeline_initialization():
    """Test that pipeline can be initialized"""
    print("\n🧪 Testing pipeline initialization...")

    try:
        from agents.iterative_pipeline import IterativeValidationPipeline

        # Create pipeline (without running it)
        test_project = "TestProject"
        pipeline = IterativeValidationPipeline(
            test_project,
            max_cycles=1,
            generator_model="claude-3-5-sonnet",
            validator_model="claude-3-5-haiku"
        )

        print(f"✅ Pipeline created for project: {pipeline.project_name}")
        print(f"✅ Generator model: {pipeline.generator_agent.llm_client.model}")
        print(f"✅ Validator model: {pipeline.validator_agent.llm_client.model}")

        return True
    except Exception as e:
        print(f"❌ Pipeline initialization failed: {e}")
        return False

def test_cost_estimation():
    """Test cost estimation functionality"""
    print("\n🧪 Testing cost estimation...")

    try:
        from agents.llm_client import AgentLLMClient
        from agents.biology_models import CellTypeMappingSchema

        client = AgentLLMClient(model="claude-3-5-sonnet")

        test_prompt = "Generate a cell type mapping for test cell types with markers Gfap and S100b."

        cost_estimate = client.estimate_cost(test_prompt, CellTypeMappingSchema)
        print(f"✅ Cost estimate: ${cost_estimate['total_cost_usd']:.6f}")
        print(f"   Input tokens: {cost_estimate['input_tokens']}")
        print(f"   Output tokens: {cost_estimate['output_tokens']}")

        return True
    except Exception as e:
        print(f"❌ Cost estimation failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Testing SCELLECTOR LiteLLM + Instructor Integration\n")

    tests = [
        test_imports,
        test_model_initialization,
        test_schema_validation,
        test_pipeline_initialization,
        test_cost_estimation
    ]

    results = []
    for test in tests:
        results.append(test())

    print(f"\n📊 Test Results: {sum(results)}/{len(results)} passed")

    if all(results):
        print("🎉 All tests passed! LLM integration is ready to use.")
        print("\n📝 Next steps:")
        print("1. Set up API keys (ANTHROPIC_API_KEY, OPENAI_API_KEY)")
        print("2. Run the pipeline: python -m src.agents.iterative_pipeline")
        print("3. Check Projects/<project_name>/Agent_Workspace/ for outputs")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())