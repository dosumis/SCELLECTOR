 I'll describe the complete flow of a run_llm_pipeline.py execution, breaking down each step with the classes,
  methods, agents, and configurations involved.

  Complete Pipeline Flow

  1. Initialization & Configuration

  Entry Point: scripts/run_llm_pipeline.py
  - Method: main()
  - Config Classes:
    - argparse.ArgumentParser - Command line argument parsing
    - LLMConfig from llm_config.py - Model configurations

  Configuration Steps:
  # Parse arguments
  args = parser.parse_args()

  # Get model configuration  
  config = get_model_config(args.config)  # from llm_config.py
  generator_model = args.generator_model or config["generator_model"]
  validator_model = args.validator_model or config["validator_model"]

  Available Configs (from llm_config.py):
  - high_quality: Claude-3.5-Sonnet + Claude-3.5-Haiku
  - balanced: Mixed models for cost/quality balance
  - cost_effective: Cheaper models
  - openai: GPT models
  - gpt5: GPT-5 + Claude-3.5-Haiku

  ---
  2. Test Mode vs Full Pipeline Decision

  Branch Logic:
  if args.test_mode:
      # Execute test mode functions
  else:
      # Execute full pipeline

  ---
  Test Mode Flows

  2A. Test Mode: Generator Only

  Function: run_test_mode_generator(project, generator_model)

  Step 1 - Pipeline Initialization:
  - Class: IterativeValidationPipeline
  - Method: __init__(project_name, generator_model=generator_model)
  - Internal Creation:
    - self.generator_agent = GeneratorAgent(project_name, model=generator_model)
    - self.validator_agent = ValidatorAgent(project_name, model=validator_model)

  Step 2 - Path Setup:
  - Class: SCELLECTORPaths (from scellector.config.paths)
  - Methods:
    - get_project_path(project_name) → /data/projects/Astrocytes/
    - get_project_workspace(project_name) → /data/projects/Astrocytes/Agent_Workspace/

  Step 3 - Generation:
  - Agent: pipeline.generator_agent (instance of GeneratorAgent)
  - Method: generate_mappings()
  - Internal Flow:
  GeneratorAgent.generate_mappings()
  └── GeneratorAgent._execute_generation_task(prompt)
      └── GeneratorAgent.llm_client.generate_structured_response(prompt, CellTypeMappingSchema)
          └── AgentLLMClient._track_token_usage(response)  # Enhanced tracking!

  Step 4 - Cost Reporting:
  - Class: TokenReporter
  - Method: format_periodic_report(client, "Generation Complete")
  - Data Source: AgentLLMClient.get_detailed_cost_breakdown()

  ---
  2B. Test Mode: Generator + Validator

  Function: run_test_mode_gen_val(project, generator_model, validator_model)

  Steps 1-4: Same as Generator Only

  Step 5 - Validation:
  - Agent: pipeline.validator_agent (instance of ValidatorAgent)
  - Method: validate_mappings(mappings)
  - Internal Flow:
  ValidatorAgent.validate_mappings(mappings)
  ├── ValidatorAgent._check_completeness(mappings)
  ├── ValidatorAgent._check_accuracy(mappings)
  ├── ValidatorAgent._check_schema_compliance(mappings)
  └── return ValidationResult(is_complete, is_accurate, is_schema_compliant, improvement_requests)

  Step 6 - Multi-Agent Reporting:
  - Class: TokenReporter
  - Methods:
    - format_periodic_report(generator_client, "Generation Complete")
    - format_periodic_report(validator_client, "Validation Complete")
    - format_final_summary(generator_client, validator_client, mappings_count)

  ---
  2C. Test Mode: Full Cycle

  Function: run_test_mode_gen_val_gen(project, generator_model, validator_model)

  Delegates to: run_mapping_pipeline(project, generator_model, validator_model, max_cycles=1)

  ---
  Full Pipeline Flow

  3. Full Pipeline Execution

  Function: run_mapping_pipeline(project_name, generator_model, validator_model, max_cycles)

  Step 1 - Pipeline Creation:
  pipeline = IterativeValidationPipeline(
      project_name,
      max_cycles=max_cycles,
      generator_model=generator_model,
      validator_model=validator_model
  )

  Step 2 - Iterative Cycles:
  for cycle in range(max_cycles):
      mappings, validation_result = pipeline.run_iterative_cycle()
      if validation_result.is_complete_and_valid():
          break

  Each Cycle (IterativeValidationPipeline.run_iterative_cycle()):

  1. Generation Phase:
  mappings = self.generator_agent.generate_mappings(previous_feedback)
  2. Validation Phase:
  validation_result = self.validator_agent.validate_mappings(mappings)
  3. Improvement Decision:
  if not validation_result.is_complete_and_valid():
      previous_feedback = validation_result.get_feedback_summary()
      # Continue to next cycle with feedback

  Step 3 - Token Usage Aggregation:
  token_usage = {
      "generator": self.generator_agent.llm_client.get_session_usage(),
      "validator": self.validator_agent.llm_client.get_session_usage(),
      "total_tokens": combined_total,
      "total_calls": combined_calls
  }

  ---
  Core Classes Deep Dive

  AgentLLMClient (Enhanced with Cache Tracking)

  Key Methods:
  class AgentLLMClient:
      def __init__(model, provider, api_key):
          # Initialize with LiteLLM + Instructor
          self.session_tokens = {
              "total_input_tokens": 0,
              "total_fresh_input_tokens": 0,    # NEW!
              "total_cached_input_tokens": 0,   # NEW!
              "total_output_tokens": 0,
              "call_history": []               # NEW!
          }

      def _track_token_usage(response):
          # Enhanced to detect cached tokens:
          # - OpenAI: cached_tokens from prompt_tokens_details
          # - Anthropic: cache_creation/read_input_tokens

      def get_detailed_cost_breakdown():
          # NEW! Returns comprehensive cost analysis with cache efficiency

      def generate_structured_response(prompt, response_model):
          # Uses Instructor + Pydantic for schema validation

  GeneratorAgent

  Core Workflow:
  class GeneratorAgent:
      def generate_mappings(previous_feedback=None):
          prompt = self.prompt_builder.build_generation_prompt(
              deepsearch_files,
              annotation_files,
              previous_feedback
          )
          return self.llm_client.generate_structured_response(
              prompt,
              CellTypeMappingSchema
          )

  File Processing:
  - Reads DeepSearch markdown files
  - Processes annotation Excel/CSV files
  - Builds comprehensive context prompt

  ValidatorAgent

  Validation Logic:
  class ValidatorAgent:
      def validate_mappings(mappings):
          completeness = self._check_completeness(mappings)
          accuracy = self._check_accuracy(mappings)
          schema_compliance = self._check_schema_compliance(mappings)

          return ValidationResult(
              is_complete=completeness["all_present"],
              is_accurate=accuracy["all_valid"],
              is_schema_compliant=schema_compliance["valid"],
              improvement_requests=combined_issues
          )

  TokenReporter (New!)

  Reporting Methods:
  class TokenReporter:
      @staticmethod
      def format_periodic_report(client, operation_name):
          # Real-time cost breakdown with cache efficiency

      @staticmethod  
      def format_final_summary(gen_client, val_client, mappings_count):
          # Comprehensive session summary with optimization suggestions

  ---
  Configuration Classes

  LLMConfig

  class LLMConfig:
      # Model mappings
      MODELS = {
          "gpt-5": "gpt-5",
          "claude-3-5-sonnet": "claude-3-5-sonnet-20241022",
          # ...
      }

      # Token limits
      MODEL_PARAMS = {
          "gpt-5": {"max_completion_tokens": 32000},  # Special handling
          "claude-3-5-sonnet": {"max_tokens": 100000, "temperature": 0.1},
          # ...
      }

  SCELLECTORPaths

  class SCELLECTORPaths:
      @classmethod
      def get_project_path(cls, project_name):
          return cls.get_root() / "data" / "projects" / project_name

      @classmethod  
      def get_project_workspace(cls, project_name):
          return cls.get_project_path(project_name) / "Agent_Workspace"

  ---
  Example Complete Flow

  For command: python scripts/run_llm_pipeline.py Astrocytes --test-mode gen-val --generator-model gpt-5 
  --validator-model claude-3-5-haiku

  1. Parse args → gpt-5, claude-3-5-haiku, gen-val
  2. Create IterativeValidationPipeline → Sets up both agents
  3. GeneratorAgent.generate_mappings() → Processes all files, calls GPT-5 API
  4. TokenReporter.format_periodic_report() → Shows generation costs with cache stats
  5. ValidatorAgent.validate_mappings() → Analyzes generated mappings locally
  6. TokenReporter.format_periodic_report() → Shows validation costs
  7. TokenReporter.format_final_summary() → Combined session summary with optimization tips

  The entire flow now includes real-time cost tracking, cache efficiency monitoring, and comprehensive reporting
   at each step!