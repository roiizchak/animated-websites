# Skill Architectural Patterns

Common skill archetypes with recommended frontmatter, directory structure, and minimal skeletons. Use this to identify "what kind of skill am I building?" before starting implementation.

## Choosing Your Approach: Problem-First vs Tool-First

Before picking an architectural pattern, decide which framing fits your use case:

**Problem-first:** The user describes an outcome. The skill orchestrates the right tools in the right order. Users don't need to know which MCP calls to make or what sequence to follow.
- Example: "I need to set up a project workspace" → skill creates folders, pages, and tasks automatically
- Best for: Workflow Automation, MCP Enhancement categories

**Tool-first:** The user already has access (e.g., an MCP server connected). The skill teaches the optimal workflows and best practices. Users have the tools; the skill provides expertise.
- Example: "I have Notion MCP" → skill teaches sprint planning workflow, naming conventions, database structure
- Best for: Reference/Guidelines, MCP Enhancement categories

Most skills lean one direction. Knowing which framing fits your case helps you choose the right pattern below and decide how much decision logic to embed in the instructions.

## Table of Contents

- [File Processor](#file-processor)
- [Code Generator](#code-generator)
- [Research / Analysis](#research--analysis)
- [Workflow Orchestrator](#workflow-orchestrator)
- [Reference / Guidelines](#reference--guidelines)
- [External Integration](#external-integration)
- [Structural Patterns](#structural-patterns)

---

## File Processor

**When to use:** Skill takes a file as input, transforms it, and produces an output file.

**Examples:** pdf-editor, meeting-notes, image-converter, data-transformer

**Recommended frontmatter:**
```yaml
name: [skill-name]
description: [Process/transform X files into Y. Use when working with X format...]
argument-hint: [input-file]
allowed-tools: Read, Grep, Glob, Bash(python scripts/*)
```

**Typical structure:**
```
skill-name/
├── SKILL.md
└── scripts/
    ├── process.py       # Main processing script
    └── helpers.py       # Shared utilities
```

**Skeleton workflow:**
```markdown
1. Read input file at `$0`
   - If no argument, ask user for file path
   - Validate format: [supported formats]
2. Process: [describe transformation]
3. Save to `outputs/[skill-name]/[descriptive-name].[ext]`
```

**Key traits:** Uses `$0` for input, `allowed-tools` restricts access, scripts handle heavy processing, predictable output path.

---

## Code Generator

**When to use:** Skill generates code, projects, or files from requirements or templates.

**Examples:** frontend-design, web-artifacts-builder, scaffold-component

**Recommended frontmatter:**
```yaml
name: [skill-name]
description: [Create/build/generate X. Use when asked to build, create, or scaffold...]
```

**Typical structure:**
```
skill-name/
├── SKILL.md
└── assets/
    └── template/        # Boilerplate project or file templates
        ├── index.html
        └── styles.css
```

**Skeleton workflow:**
```markdown
1. Understand requirements from user request
2. Copy template from `assets/template/` to output location
3. Customize generated code based on requirements
4. Validate output: [build/lint/test]
```

**Key traits:** Uses `assets/` for templates, focuses on code output, may include build/validation steps.

---

## Research / Analysis

**When to use:** Skill analyzes code, files, or data and produces a structured report. Read-only — doesn't modify anything.

**Examples:** code-review, seo-audit, security-scan, dependency-check

**Recommended frontmatter:**
```yaml
name: [skill-name]
description: [Analyze/review/audit X for Y. Use when asked to review, check, or audit...]
context: fork
agent: Explore
allowed-tools: Read, Grep, Glob
```

**Typical structure:**
```
skill-name/
├── SKILL.md
└── references/
    └── criteria.md      # What to check, scoring rubric
```

**Skeleton workflow:**
```markdown
1. Identify scope: [what to analyze]
2. Analyze against criteria in references/criteria.md
3. Produce report:
   - Summary (1-3 sentences)
   - Findings (categorized by severity)
   - Recommendations (specific, actionable)
4. Save to `outputs/[skill-name]/[date]-[subject].md`
```

**Key traits:** Uses `context: fork` for isolation, `agent: Explore` for read-only access, structured report output, references for criteria.

---

## Workflow Orchestrator

**When to use:** Skill coordinates a multi-step process, potentially delegating to subagents or other skills.

**Examples:** feature-dev, pr-review-toolkit, release-manager

**Recommended frontmatter:**
```yaml
name: [skill-name]
description: [Guided process for X. Use when building, implementing, or managing...]
argument-hint: [primary-input]
```

**Typical structure:**
```
skill-name/
├── SKILL.md
└── references/
    ├── phase-1.md       # Detailed instructions per phase
    └── phase-2.md
```

**Skeleton workflow:**
```markdown
## Phase 1: [Discovery/Planning]
1. [Gather context]
2. [Present plan to user for approval]

## Phase 2: [Implementation]
3. [Execute steps]
4. [Delegate subtasks if needed — include actual prompt text]

## Phase 3: [Verification]
5. [Run tests/checks]
6. [Present results]
```

**Key traits:** Multiple phases, user checkpoints between phases, may delegate to agents, uses `ultrathink` for complex decisions.

---

## Reference / Guidelines

**When to use:** Skill provides domain knowledge that guides Claude's behavior. No concrete task — it shapes how Claude approaches work.

**Examples:** brand-guidelines, coding-standards, n8n-workflow-patterns

**Recommended frontmatter:**
```yaml
name: [skill-name]
description: [Apply/follow X standards/guidelines. Use when working on Y to ensure consistency...]
```

**Typical structure:**
```
skill-name/
├── SKILL.md
└── references/
    ├── rules.md         # Detailed rules and specifications
    └── examples.md      # Good/bad examples
```

**Skeleton body:**
```markdown
## When These Guidelines Apply
[Specific conditions — e.g., "when creating any user-facing content"]

## Core Rules
1. [Rule with rationale]
2. [Rule with rationale]

## Quick Reference
[Summary table or decision tree for common cases]

## Examples
For detailed examples, see references/examples.md.
```

**Key traits:** No `context: fork` (needs conversation context), instruction-focused, extensive examples, may include assets (logos, templates).

**Important:** Do NOT use `context: fork` for guidelines skills. A subagent receiving only guidelines without a concrete task from the conversation will return nothing useful.

---

## External Integration

**When to use:** Skill calls external APIs, CLI tools, or MCP servers.

**Examples:** mcp-builder, firecrawl, deploy-to-vercel

**Recommended frontmatter:**
```yaml
name: [skill-name]
description: [Interact with X service/API. Use when asked to deploy, sync, or connect to...]
disable-model-invocation: true
allowed-tools: Read, Grep, Glob, Bash(curl *), Bash(gh *)
```

**Typical structure:**
```
skill-name/
├── SKILL.md
├── scripts/
│   └── api_client.py    # API interaction logic
└── references/
    └── api_docs.md      # API documentation
```

**Skeleton workflow:**
```markdown
1. Validate prerequisites:
   - Check environment variable: `$ENV_VAR_NAME` is set
   - Verify connectivity: [health check command]
2. [Prepare request/payload]
3. [Execute API call via script or CLI]
4. [Handle response — include error handling for common failures]
5. [Report results to user]

## Error Handling
| Error | Cause | Recovery |
|-------|-------|----------|
| 401 Unauthorized | Bad API key | Check $ENV_VAR_NAME |
| 429 Rate limited | Too many requests | Wait and retry |
| Timeout | Service unavailable | Verify connectivity |
```

**Key traits:** `disable-model-invocation: true` (prevents accidental API calls), explicit error handling, environment variables for credentials, health checks.

---

## Structural Patterns

Beyond the archetypes above, skills use these organizational patterns for their SKILL.md body:

**Workflow-Based** — Sequential steps for a process.
```
## Overview → ## Step 1 → ## Step 2 → ## Output
```
Best for: File processors, orchestrators, integrations.

**Task-Based** — Different operations/capabilities.
```
## Overview → ## Quick Start → ## Task 1 → ## Task 2
```
Best for: Tool collections (PDF: merge, split, extract, rotate).

**Reference/Guidelines** — Standards or specifications.
```
## When to Apply → ## Core Rules → ## Quick Reference → ## Examples
```
Best for: Brand guidelines, coding standards, design systems.

**Capabilities-Based** — Interrelated features.
```
## Overview → ## Core Capabilities → ### 1. Feature → ### 2. Feature
```
Best for: Integrated systems, product management tools.

Patterns can be combined -- e.g., a workflow-based skill with a task-based quick-reference section. Choose the pattern that best matches how users will navigate the skill's instructions.

---

## Category Mapping

The 6 architectural patterns above map to these 3 skill categories from the official guide:

| Category | Patterns | Focus |
|----------|----------|-------|
| **Document & Asset Creation** | File Processor, Code Generator | Consistent output: docs, designs, code, presentations |
| **Workflow Automation** | Workflow Orchestrator, Research/Analysis | Multi-step processes with consistent methodology |
| **MCP Enhancement** | External Integration, Reference/Guidelines | Workflow guidance on top of MCP tool access |

Identify the category early -- it shapes frontmatter choices, tool restrictions, and testing approach.

---

## Execution Patterns (from Anthropic's Official Guide)

These 5 patterns describe how skills execute at runtime. They complement the structural archetypes above.

### Sequential Workflow Orchestration
Steps execute in a fixed order. Each step's output feeds the next. Best for predictable, repeatable processes.

**When to use:** File processing pipelines, build-test-deploy flows, data transformation chains.

### Multi-MCP Coordination
Skill orchestrates calls across multiple MCP servers in a single workflow. Requires careful sequencing and error handling between services.

**When to use:** Skills that bridge services (e.g., read from Notion, process with Gemini, post to Slack).

### Iterative Refinement
Skill produces an initial output, evaluates it against criteria, and iterates until quality thresholds are met. May involve user feedback loops.

**When to use:** Content generation, code review with fixes, design iteration.

### Context-Aware Tool Selection
Skill dynamically chooses which tools or approaches to use based on the input type, environment, or user context. Decision logic is embedded in the instructions.

**When to use:** Skills that handle multiple input formats, adapt to different project structures, or need different strategies for different scenarios.

### Domain-Specific Intelligence
Skill encodes deep domain knowledge (rules, heuristics, best practices) that guides Claude's decisions. The skill's value comes from the knowledge, not the tools.

**When to use:** Brand guidelines, coding standards, compliance checks, specialized workflows where domain expertise is critical.
