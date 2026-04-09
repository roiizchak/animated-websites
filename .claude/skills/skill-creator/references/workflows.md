# Workflow Patterns

Patterns for structuring multi-step skill workflows. Choose the pattern that best matches your skill's decision complexity.

## Sequential Workflows

For tasks with a clear, linear process. Break operations into numbered steps so Claude follows them in order.

```markdown
Filling a PDF form involves these steps:

1. Analyze the form (run analyze_form.py)
2. Create field mapping (edit fields.json)
3. Validate mapping (run validate_fields.py)
4. Fill the form (run fill_form.py)
5. Verify output (run verify_output.py)
```

**When to use:** Most skills. Works well when each step feeds into the next and there's one clear path through the workflow.

## Conditional Workflows

For tasks with branching logic. Guide Claude through decision points explicitly.

```markdown
1. Determine the modification type:
   **Creating new content?** → Follow "Creation workflow" below
   **Editing existing content?** → Follow "Editing workflow" below

2. Creation workflow: [steps]
3. Editing workflow: [steps]
```

**When to use:** Skills that handle multiple input types or modes of operation (e.g., create vs. edit, single file vs. batch).

## Multi-Phase Workflows

For complex tasks that naturally divide into distinct phases, each with its own validation checkpoint.

```markdown
## Phase 1: Discovery
1. Scan the input directory for files matching [pattern]
2. Classify each file by [criteria]
3. **Checkpoint:** Report what was found and confirm before proceeding

## Phase 2: Processing
4. For each classified file, apply [transformation]
5. Validate each output against [schema/rules]
6. **Checkpoint:** Report any failures and decide whether to continue or fix

## Phase 3: Assembly
7. Combine processed outputs into [final format]
8. Run final validation
9. Save to [output path]
```

**When to use:** Skills where failures in later phases are expensive — the checkpoints let Claude (or the user) catch issues early. Good for data pipelines, multi-file refactoring, and batch operations.

## Error-Recovery Workflows

For skills where specific failures are common and recoverable. Define explicit fallback strategies.

```markdown
## Processing

1. Attempt primary method:
   - Run `tool_a.py` on the input
   - If successful, proceed to step 2

   **If tool_a fails with "format not supported":**
   - Convert input using `convert.py --format compatible`
   - Retry with converted input

   **If tool_a fails with "file too large":**
   - Split input using `split.py --max-size 10MB`
   - Process each chunk separately
   - Merge results with `merge.py`

2. Validate output...
```

**When to use:** Skills that interact with external tools, APIs, or file formats where specific failure modes are known. The explicit fallbacks prevent Claude from getting stuck or improvising poorly.
