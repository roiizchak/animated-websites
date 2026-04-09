# Eval Testing Guide

How to test whether a skill's description triggers correctly using the eval framework.

## Overview

The eval system tests skill descriptions by running `claude -p` with synthetic queries and checking whether Claude invokes the skill. This validates that the description causes the skill to trigger for relevant queries and NOT trigger for irrelevant ones.

## Eval Set Format

Create a JSON file with an array of test queries:

```json
[
  {"query": "Help me write meeting notes from this transcript", "should_trigger": true},
  {"query": "Summarize the key decisions from our standup call", "should_trigger": true},
  {"query": "Convert this CSV to a spreadsheet", "should_trigger": false},
  {"query": "Help me debug this Python error", "should_trigger": false}
]
```

**Guidelines for eval sets:**
- Include 10-20 queries (roughly half should-trigger, half shouldn't)
- **Should-trigger queries**: Natural ways users would ask for this skill's functionality
- **Shouldn't-trigger queries**: Related but distinct tasks that another skill should handle
- Vary phrasing — don't just rephrase the same query 10 ways
- Include edge cases (ambiguous queries, queries that mention related keywords)

## Scripts

### `run_eval.py` — Test a skill's description

Runs each query against `claude -p` and checks if the skill was invoked.

```bash
python scripts/run_eval.py \
  --eval-set evals/my-skill-evals.json \
  --skill-path .claude/skills/my-skill \
  --runs-per-query 3 \
  --num-workers 10 \
  --timeout 30 \
  --verbose
```

| Flag | Default | Purpose |
|------|---------|---------|
| `--eval-set` | required | Path to eval set JSON |
| `--skill-path` | required | Path to skill directory |
| `--description` | from SKILL.md | Override description to test |
| `--runs-per-query` | 3 | Number of runs per query (for reliability) |
| `--num-workers` | 10 | Parallel workers |
| `--timeout` | 30 | Seconds per query |
| `--trigger-threshold` | 0.5 | Fraction of runs that must trigger to count as "triggered" |
| `--model` | user default | Model for `claude -p` |

**Output:** JSON with per-query results and pass/fail summary.

### `run_loop.py` — Optimize a description iteratively

Combines eval + improvement in a loop. Uses a 60/40 train/test split to prevent overfitting.

```bash
python scripts/run_loop.py \
  --eval-set evals/my-skill-evals.json \
  --skill-path .claude/skills/my-skill \
  --model claude-sonnet-4-20250514 \
  --max-iterations 5 \
  --verbose
```

| Flag | Default | Purpose |
|------|---------|---------|
| `--holdout` | 0.4 | Fraction held out for testing (0 to disable) |
| `--max-iterations` | 5 | Maximum improvement iterations |
| `--model` | required | Model for the improvement step (uses Anthropic API) |
| `--report` | auto | HTML report path (`auto` for temp file, `none` to disable) |
| `--results-dir` | none | Save all outputs to a timestamped subdirectory |

**How it works:**
1. Splits eval set into 60% train / 40% test
2. Runs eval on the current description
3. If train score is perfect, stops
4. Otherwise, calls `improve_description.py` with failures to generate a better description
5. Repeats up to `max-iterations`
6. Returns the best description by TEST score (not train) to prevent overfitting
7. Opens a live HTML report in the browser with auto-refresh

**Prerequisites:** `pip install anthropic` (the improvement step uses the Anthropic API directly).

### `improve_description.py` — Single improvement step

Uses Claude with extended thinking (10K token budget) to analyze failures and generate an improved description.

```bash
python scripts/improve_description.py \
  --eval-results results.json \
  --skill-path .claude/skills/my-skill \
  --model claude-sonnet-4-20250514
```

### `generate_report.py` — HTML report from loop output

```bash
python scripts/generate_report.py results.json -o report.html --skill-name my-skill
```

### `aggregate_benchmark.py` — Benchmark aggregation

Aggregates `grading.json` files from benchmark runs into summary statistics.

```bash
python scripts/aggregate_benchmark.py benchmarks/2026-01-15T10-30-00/ \
  --skill-name my-skill
```

Produces `benchmark.json` and `benchmark.md` with mean/stddev/min/max for pass_rate, time, and tokens.

## Agents

### Grader (`agents/grader.md`)

Evaluates expectations against an execution transcript. Grades each expectation as PASS/FAIL with evidence, extracts implicit claims, and critiques the evals themselves.

### Blind Comparator (`agents/comparator.md`)

A/B tests two skill outputs without knowing which skill produced which. Generates an adaptive rubric (content + structure), scores 1-5 per criterion, and determines a winner.

### Post-hoc Analyzer (`agents/analyzer.md`)

After blind comparison, "unblinds" results and analyzes WHY the winner won. Generates actionable improvement suggestions prioritized by impact. Also handles benchmark result analysis across multiple runs.

## Workflow: Testing a New Skill

1. **Create eval set**: Write 10-20 queries in JSON format
2. **Run eval**: `python scripts/run_eval.py --eval-set evals.json --skill-path .claude/skills/my-skill --verbose`
3. **If score < 100%**: Run the optimization loop: `python scripts/run_loop.py --eval-set evals.json --skill-path .claude/skills/my-skill --model claude-sonnet-4-20250514 --verbose`
4. **Apply best description**: Update SKILL.md with the best description from the loop output
5. **Verify**: Re-run eval to confirm the improvement holds

## Workflow: Comparing Two Skill Versions

1. Run both skills against the same eval/prompt
2. Use the Grader agent to grade each output
3. Use the Blind Comparator agent to determine which is better
4. Use the Analyzer agent to understand why and generate improvement suggestions
