# Notes based on v1

Aim to integrate all content to KG and build out a library of standard queries (+ let agent experiment)

DeepSearch + Annotations is probably better than pure request for defining cell types?

Claude can go badly astry - mangling biology and the language of biology. Standard JSON output format is badly needed - with clear instructions for each slot. Free reports with Claude are too messy and unpredictable. Markdown or CSV reports should be flattened versions of this.

JSON should have slots for bioinformatic tests suggestions and further slots for results.

For Thalamic neurons there are issues with easy movement between talking about neurons and talking about nuclei.  Perhaps some background docs on the biology would be useful.  Hmmm - having checked that out - this is a pretty complex structure to choose...

## Further experiments:

- Generic repo with Brain Knowledge Graph and flexible queries for slicing etc.
- Tools should include template queries and 

# v2 notes:

## What I tried to build

- [ ] Standard Project structure with template
- [ ] Templated DeepSearch queries (assuming passing file)
   -  Done as far as basic Query but needs integration with template + Prompts for general queries about cell types.
- [ ] 2 agents work in a cycle with each other to synthesize info from DeepSearch Queries and validate those results against input and schema.  Theoretically validation can also pull references although the number of refs rapidly gets very large.
- [ ] Literature agent checks refs against EuroPMC and can download if we ask it to.  Seems to be good.  Is it really an agent?

## What I think Claude actually built for me

Rather too much vibe coding has muddled specific test project (Astrocytes) with general issue.

I'm tempted to revert to basic developer mode and work through without AI aids.

To test:
 Q: Do I really have agents?  Do they really work in a cycle?
 A: No!
> ⏺ Based on examining the code, there is no actual API call to Claude in this implementation. The
  _execute_task_tool() method is misleadingly named - it doesn't actually call the Claude Code Task tool.
  Instead:
>   1. No API calls: The method calls _execute_real_mapping_generation() which processes local files directly sing Python code
>   2. Local processing: The "agent" functionality is implemented through:
>   - Reading DeepSearch markdown files (_read_all_deepsearch_files())
>   - Reading annotation JSON files (_read_real_annotation_data())
 >- Processing data with hardcoded logic (_generate_real_mappings())
 >3. Simulation pattern: The code appears to be designed to simulate what an agent would do, but executes
 deterministic Python functions instead of making actual LLM calls
 >   4. Comments vs reality: While comments mention "Execute via Claude Code Task tool" and "This will execute the
    Task tool with the general-purpose agent", the actual implementation just processes files locally

  > The system implements an agent-like pattern with structured prompts and task orchestration, but doesn't make
  actual API calls to Claude or any LLM service. The "agents" are essentially structured data processing
  pipelines with agent-style naming and documentation.
 
- [ ] TODO - Run in degbug mode to show path through code (Could ask a separate Claide session to doc for me?)

## What results look like

Kinds crappy - weirdly synthesized 'classical' names (I think these even might be baked in!).

Forced mapping to 5 supertypes only rather than considering if they could be split.

## General conclusions 

DeepSearch does a bunch of mysterious LLM stuff under the hood, understanding the source annotations file and coming up with some decent, if variable mappings.  Understanding of source annotations typically includes - extracting and mapping to hierarchy without being asked; understanding anatomical abbreviations.  Mapping - happens by some mysterious fuzzy contextual similarity in the model.

If we then give Claude the DeepSearch results and ask it to synthesize it and rewrite to a standard, it tends to mangle or do a very incomplete job (although maybe we can fix with prompts somewhat with better prompts). 

Vibe coding with Claude - Claude likes to write code that crystallises one set of reasonable solutions to the mapping problem - losing the flexibility that LLMs/Agents/DeepSearch can give us.

Reconceptualising the task:

 - Give a bunch of candidate mappings at any level.  Try to cover all classical types?
 - Ask to map in the other direction - classical to T-types with supporting and contradictory evidence + tests to run.
 - Emphasise that markers and location are a starting point - we can likely do more with further analysis.



