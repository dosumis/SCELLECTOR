# Schema-Flipped Classical-First Implementation Plan

## Overview

This plan implements a new strategy that flips the current schema structure to organize mappings by **Classical cell types first**, with T-type mappings underneath. This approach better aligns with neurobiological thinking and improves literature synthesis.

## Strategic Changes

### Current Schema (T-type first)
```json
{
  "mappings": [
    {
      "t_type_name": "5207 Astro-CB NN_1",
      "mappings": [
        {
          "mapped_type_name": "Fibrous Astrocyte",
          "evidence": [...]
        }
      ]
    }
  ]
}
```

### New Schema (Classical-first)
```json
{
  "classical_cell_types": [
    {
      "classical_type_name": "Fibrous Astrocyte",
      "classical_type_description": { /* comprehensive literature */ },
      "t_type_mappings": [
        {
          "t_type_name": "5207 Astro-CB NN_1",
          "evidence": [...],
          "source_annotation": { /* validation data */ }
        }
      ]
    }
  ]
}
```

## New Agent Architecture

### 1. DeepSearch Extraction Agent
- **Purpose**: Extract classical cell types and mappings from literature
- **Input**: All DeepSearch markdown files
- **Output**:
  - `classical_cell_types_extracted.json` - classical types with literature details
  - `potential_mappings_extracted.json` - T-type ↔ classical mappings from literature
- **Focus**: Comprehensive literature synthesis, systematic survey

### 2. Synthesis Agent (Enhanced Generator)
- **Purpose**: Generate complete classical-first mappings
- **Input**: Extraction results + source annotations
- **Output**: Final schema-compliant mappings
- **Focus**: Evidence consolidation, additional mapping discovery

### 3. Validator (Enhanced)
- **Purpose**: Validate both extraction and synthesis outputs
- **Validates**: Completeness, accuracy, schema compliance
- **Works**: In rounds with extraction and synthesis phases

## Incremental Implementation Plan

### Phase 1: Schema Redesign with Comprehensive Tests
**Deliverables:**
- [ ] New JSON schema: `classical_first_mapping_schema.json`
- [ ] Updated Pydantic models in `biology_models.py`
- [ ] Comprehensive unit tests for new schema validation
- [ ] Updated validator to work with classical-first structure
- [ ] Schema validation utilities with full test coverage

**Testing Requirements:**
- **Unit Test Coverage**: >90% for all schema validation components
- **Integration Tests**: Schema validation with sample data
- **Edge Case Testing**: Invalid schemas, malformed data, error handling
- **Performance Tests**: Validation speed with large datasets

**🛑 PAUSE POINT 1: Manual Schema Review**
- Review new schema structure for completeness
- Test schema validation with sample data
- Verify Pydantic model functionality and test coverage
- Approve schema before proceeding

---

### Phase 2: DeepSearch Extraction Agent with Comprehensive Tests
**Deliverables:**
- [ ] New `DeepSearchExtractionAgent` class with full test coverage
- [ ] Classical type extraction prompts and logic
- [ ] Potential mapping extraction from literature
- [ ] File management for extraction outputs
- [ ] Comprehensive unit tests for all extraction methods
- [ ] Integration tests with real DeepSearch files
- [ ] Error handling tests for malformed literature

**Testing Requirements:**
- **Unit Test Coverage**: >90% for all extraction agent methods
- **Integration Tests**: Real DeepSearch file processing
- **Edge Case Testing**: Missing files, malformed markdown, empty content
- **Performance Tests**: Extraction speed and memory usage
- **Validation Tests**: Output format compliance

**🛑 PAUSE POINT 2: Manual Extraction Review**
- Inspect `classical_cell_types_extracted.json` output quality
- Review `potential_mappings_extracted.json` completeness
- Validate extraction test coverage and edge case handling
- Check validator feedback on extraction outputs
- Approve extraction quality and test coverage before synthesis

---

### Phase 3: Enhanced Synthesis Agent with Comprehensive Tests
**Deliverables:**
- [ ] Modified `GeneratorAgent` for classical-first approach with full test coverage
- [ ] New prompt strategy starting with classical types
- [ ] Cross-referencing logic between extraction and annotations
- [ ] Evidence consolidation under classical types
- [ ] Comprehensive unit tests for all synthesis methods
- [ ] Integration tests with complete pipeline
- [ ] Mock testing for LLM interactions

**Testing Requirements:**
- **Unit Test Coverage**: >90% for all synthesis agent methods
- **Integration Tests**: End-to-end synthesis with real data
- **Mock Tests**: LLM interaction testing without API calls
- **Edge Case Testing**: Missing extraction data, annotation mismatches
- **Performance Tests**: Synthesis speed and resource usage
- **Validation Tests**: Output schema compliance and evidence quality

**🛑 PAUSE POINT 3: Manual Synthesis Review**
- Review final classical-first mapping outputs quality
- Validate evidence quality and source validation
- Check synthesis agent test coverage and reliability
- Verify validator feedback integration
- Approve synthesis quality and test coverage before pipeline integration

---

### Phase 4: Pipeline Integration with Comprehensive Final Testing
**Deliverables:**
- [ ] Updated `IterativeValidationPipeline` for 2-stage approach with full test coverage
- [ ] Round-based execution (extraction → synthesis → validation)
- [ ] Enhanced validator feedback for both phases
- [ ] Comprehensive integration tests with Astrocytes project
- [ ] Performance testing and optimization
- [ ] End-to-end test suite covering all failure scenarios
- [ ] Documentation updates with testing guidelines

**Testing Requirements:**
- **Integration Test Coverage**: Complete pipeline with all agent combinations
- **Performance Tests**: Memory usage, execution time, scalability
- **Error Recovery Tests**: Network failures, invalid inputs, partial failures
- **Regression Tests**: Ensure new features don't break existing functionality
- **Load Tests**: Multiple projects, large datasets, concurrent execution

## Implementation Details

### New Workflow in Rounds

```
Round 1: DeepSearch Extraction
├── Extract classical types → classical_cell_types_extracted.json
├── Extract potential mappings → potential_mappings_extracted.json
└── Validator: Check extraction completeness and quality

Round 2: Synthesis Generation
├── Load extraction results + source annotations
├── Generate classical-first schema mappings
└── Validator: Check mapping completeness, accuracy, schema compliance

Round 3+: Iterative Improvement (as needed)
├── Validator feedback on missing mappings/evidence
├── Synthesis agent improvements based on feedback
└── Final validation and output generation
```

### Testing Strategy

#### Unit Test Coverage Goals
- **Schema Validation**: 100% coverage of validation logic
- **Agent Logic**: Core extraction and synthesis methods
- **File Operations**: I/O, workspace management
- **Validator Components**: All validation checks

#### Integration Test Coverage
- **End-to-End Pipeline**: Complete workflow with real data
- **Agent Coordination**: Round-based execution
- **Error Scenarios**: Malformed inputs, missing files
- **Performance**: Resource usage and timing

#### Manual Review Checkpoints
- **Schema Design**: Structure, completeness, usability
- **Extraction Quality**: Literature coverage, accuracy
- **Synthesis Quality**: Evidence consolidation, mapping completeness
- **Final Output**: Production-ready mappings

### File Structure Changes

```
scellector/
├── config/
│   └── schemas/
│       ├── classical_first_mapping_schema.json  # NEW
│       └── celltype_mapping_schema.json         # KEEP for compatibility
├── agents/
│   ├── deepsearch_extraction_agent.py           # NEW
│   ├── biology_models.py                        # UPDATED
│   └── iterative_pipeline.py                    # UPDATED
├── utils/
│   └── schema_validator.py                      # UPDATED
└── tests/                                       # ENHANCED
    ├── unit/
    │   ├── test_schema_validation.py            # NEW
    │   ├── test_extraction_agent.py             # NEW
    │   └── test_synthesis_agent.py              # NEW
    └── integration/
        ├── test_extraction_pipeline.py          # NEW
        └── test_complete_pipeline.py            # UPDATED
```

## Benefits of New Approach

### Literature Integration
- **Systematic extraction**: Dedicated agent ensures no missed DeepSearch content
- **Comprehensive synthesis**: All literature sources properly integrated
- **Better organization**: Classical types as primary organizing principle

### Evidence Quality
- **Consolidation**: All T-type evidence grouped under classical types
- **Cross-validation**: Extraction and synthesis validate each other
- **Source validation**: Maintained throughout both phases

### Development Quality
- **Incremental development**: Safe progression with review points
- **Test coverage**: Unit and integration tests at each phase
- **Manual inspection**: Human oversight at critical decision points
- **Maintainability**: Clear separation of extraction and synthesis concerns

## Success Criteria

### Phase 1 Success
- [ ] New schema validates correctly with test data
- [ ] Pydantic models work without errors
- [ ] Unit tests achieve >90% coverage for schema components

### Phase 2 Success
- [ ] Classical types extracted comprehensively from all DeepSearch files
- [ ] Potential mappings identified accurately from literature
- [ ] Validator confirms extraction completeness

### Phase 3 Success
- [ ] Classical-first mappings generated correctly
- [ ] Evidence properly consolidated under classical types
- [ ] Source validation maintained throughout synthesis

### Phase 4 Success
- [ ] Complete pipeline runs without errors
- [ ] Final mappings meet quality standards
- [ ] Performance acceptable for production use

## Timeline Estimate

- **Phase 1**: 2-3 days (schema + tests)
- **Phase 2**: 3-4 days (extraction agent + tests)
- **Phase 3**: 3-4 days (synthesis agent + tests)
- **Phase 4**: 2-3 days (integration + final testing)

**Total**: ~10-14 days with review pauses

This incremental approach ensures quality at each step while building toward the complete classical-first mapping system.