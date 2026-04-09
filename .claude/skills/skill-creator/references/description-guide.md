# Writing Effective Skill Descriptions

The `description` field is the most important field in a skill's frontmatter. It determines whether Claude loads the skill when a user makes a request. A poor description means the skill either never triggers or triggers on the wrong requests.

## How Descriptions Work

Claude reads all skill descriptions at the start of every conversation. When a user makes a request, Claude matches the request against loaded descriptions to decide which skill to activate. The description is **not** a human-readable summary — it's a **matching signal** for an AI agent.

## Anatomy of a Good Description

Every description should answer two questions:

1. **What does it do?** (capability statement)
2. **When should it trigger?** (activation context)

**Formula:** `[What it does] + [When to use it] + [Key capabilities]`

### Negative Triggers

When a skill risks triggering too broadly, add explicit exclusions:

```yaml
# With negative trigger to prevent over-triggering
description: Advanced data analysis for CSV files. Use for statistical modeling, regression, clustering. Do NOT use for simple data exploration (use data-viz skill instead).
```

### Debugging Trigger Issues

Ask Claude directly: "When would you use the [skill name] skill?" Claude will quote the description back. Adjust based on what's missing or what doesn't match user intent.

## Good vs. Bad Examples

### Too Broad — Triggers on Everything

```yaml
# BAD: matches almost any coding request
description: Help with code and programming tasks
```

**Problem:** Claude will consider this skill for every programming question, drowning out other skills.

### Too Narrow — Never Triggers

```yaml
# BAD: no user would phrase a request this way
description: Generate TypeScript async generator utility functions for Node.js readable stream pipelines
```

**Problem:** The keywords are too specific and technical. Users say "help me stream data" not "async generator utility functions."

### Just Right

```yaml
# GOOD: specific capability + natural trigger phrases
description: Review code for bugs, security issues, and best practices. Use when asked to review, audit, or check code quality.
```

**Why it works:** Covers the capability clearly, and includes the words users actually say ("review", "audit", "check").

### More Examples

```yaml
# GOOD: file-processing skill
description: Generate structured meeting notes from raw transcripts or voice memos. Use when processing meeting recordings, transcripts, or rough notes into formatted summaries with action items.

# GOOD: tool-integration skill
description: Comprehensive document creation, editing, and analysis with support for tracked changes, comments, formatting preservation, and text extraction. Use when working with professional documents (.docx files) for creating, modifying, editing, or analyzing content.

# GOOD: workflow skill
description: Guided feature development with codebase analysis, planning, and implementation. Use when building new features, adding functionality, or implementing user stories that require understanding existing code patterns.

# GOOD: MCP enhancement with trigger phrases
description: Manages Linear project workflows including sprint planning, task creation, and status tracking. Use when user mentions "sprint", "Linear tasks", "project planning", or asks to "create tickets".

# GOOD: clear value proposition with scope
description: End-to-end customer onboarding workflow for PayFlow. Handles account creation, payment setup, and subscription management. Use when user says "onboard new customer", "set up subscription", or "create PayFlow account".
```

### Bad Examples (Avoid These)

```yaml
# BAD: too vague
description: Helps with projects.

# BAD: missing triggers
description: Creates sophisticated multi-page documentation systems.

# BAD: too technical, no user triggers
description: Implements the Project entity model with hierarchical relationships.
```

## Keyword Strategy

**Include words users actually say.** Think about how someone would phrase a request:

| User might say | Include in description |
|----------------|----------------------|
| "review this PR" | review, PR, pull request |
| "make a dashboard" | create, build, dashboard |
| "fix this bug" | fix, debug, bug, error |
| "write tests" | test, testing, unit test, coverage |
| "deploy to production" | deploy, deployment, production, release |

**Avoid jargon-only descriptions.** If users say "make it faster" but your description says "optimize runtime performance characteristics," it may not trigger.

**Include synonyms.** Users don't always use the same word: "create" / "build" / "make" / "generate" are often interchangeable. Include the most common variants.

## Anti-Patterns

| Anti-Pattern | Problem | Fix |
|-------------|---------|-----|
| Generic verbs only | "Manage and handle various tasks" | Be specific: what tasks? what domain? |
| Implementation details | "Uses puppeteer to screenshot web pages" | Focus on user intent: "Capture screenshots of web pages" |
| Duplicate of another skill | Two skills trigger on "code review" | Differentiate: one for security, one for style |
| Missing "when" context | "PDF manipulation toolkit" | Add: "Use when working with PDF files for merging, splitting, or extracting text" |
| Too many capabilities | 200-word description covering everything | Focus on the primary use case; let the body handle details |

## Testing Your Description

1. **Natural language test:** Without using the skill name, say something matching the description. Does the skill load? Try 2-3 phrasings.
2. **Negative test:** Say something similar but outside the skill's scope. Does it incorrectly trigger?
3. **Context check:** Run `/context` to verify the skill appears in loaded metadata.

## Character Budget Awareness

All skill descriptions share a budget of approximately 2% of the context window (~16,000 characters as fallback). If total descriptions exceed this, some skills may not be loaded.

**Guidelines:**
- Keep descriptions under 200 characters when possible
- Maximum is 1024 characters (enforced by validator)
- Shorter descriptions leave room for more skills
- Front-load the most important keywords — if truncated, the beginning matters most

## Quick Checklist

- [ ] Answers "what does it do?" clearly
- [ ] Includes "Use when..." with specific scenarios
- [ ] Uses words users would naturally say
- [ ] Under 200 characters (ideally)
- [ ] Doesn't overlap heavily with other skill descriptions
- [ ] Passes natural language trigger test with 2-3 phrasings
