# Quality Checklists

Use these checklists after completing a skill (before packaging) and during iteration after real usage. Also use when auditing an existing skill for improvements.

## Table of Contents

- [Frontmatter Audit](#frontmatter-audit)
- [Content Audit](#content-audit)
- [Integration Audit](#integration-audit)
- [Quality Audit](#quality-audit)
- [Testing Protocol](#testing-protocol)
- [Troubleshooting](#troubleshooting)

---

## Frontmatter Audit

12 checks for correct frontmatter configuration.

- [ ] `name` matches the directory name exactly
- [ ] `name` is lowercase hyphen-case, max 64 characters
- [ ] `name` does not contain "claude" or "anthropic" (reserved prefixes)
- [ ] `description` uses natural keywords users would actually say
- [ ] `description` follows the formula: `[What it does] + [When to use it] + [Key capabilities]`
- [ ] `description` is specific enough to avoid false triggers but broad enough to catch real requests
- [ ] `description` contains no angle brackets (`<` or `>`)
- [ ] `disable-model-invocation: true` is set if the skill has destructive side effects
- [ ] `argument-hint` is set if the skill accepts arguments
- [ ] `allowed-tools` is set if the skill should have restricted tool access
- [ ] `context: fork` is used if the skill is self-contained and produces verbose output
- [ ] `model` is set only if a specific model capability is needed
- [ ] No unnecessary or unknown fields are present

---

## Content Audit

8 checks for SKILL.md body quality.

- [ ] Total SKILL.md is under 500 lines
- [ ] Clear step-by-step workflow with numbered steps
- [ ] Output format is specified with templates or examples
- [ ] All file paths and output locations are documented explicitly
- [ ] Agent delegation instructions include actual prompt text (not just "delegate to an agent")
- [ ] Notes section covers edge cases and what the skill should NOT do
- [ ] No vague instructions — every step tells Claude exactly what to do
- [ ] String substitutions (`$ARGUMENTS`, `$N`) are used where the skill takes input

---

## Integration Audit

4 checks for proper integration with the workspace.

- [ ] Skill is documented in the project's CLAUDE.md (name, `/slash-command`, trigger phrases, description, output location)
- [ ] All supporting files are referenced from SKILL.md (no orphaned files in scripts/, references/, assets/)
- [ ] Scripts have correct file paths and are executable
- [ ] API keys are in environment variables, never hardcoded in skill files

---

## Quality Audit

5 checks for overall skill quality.

- [ ] A beginner could follow the instructions without prior context about the skill
- [ ] Instructions are actionable and concrete, not abstract or aspirational
- [ ] Delegates to subagents when appropriate for self-contained subtasks
- [ ] Does not duplicate information already in CLAUDE.md or other skills
- [ ] Output paths follow a predictable convention (e.g., `outputs/[skill-name]/`)

---

## Testing Protocol

Run all 4 tests before considering a skill complete.

### 1. Natural Language Trigger Test

Say something matching the description without using the skill name or `/slash-command`. Try 2-3 different phrasings. Verify the skill loads each time.

**Example:** For a `code-review` skill, try:
- "Can you review this function for bugs?"
- "Check this code for security issues"
- "Audit the authentication module"

### 2. Direct Invocation Test

Run `/skill-name` with test arguments. Verify:
- `$ARGUMENTS` and `$N` substitute correctly
- Outputs go to expected locations
- All workflow steps execute in order

### 3. Edge Case Test

Invoke with unusual inputs:
- Missing arguments (when arguments are expected)
- Empty input
- Unexpected file types or formats
- Very large or very small inputs

Verify graceful handling or clear error messages — not silent failures.

### 4. Context Budget Check

Run `/context` to confirm the skill's description appears in loaded metadata. If the skill is absent, the total of all skill descriptions may exceed the character budget (2% of context window, ~16,000 character fallback).

**Fix:** Shorten the skill's description or other skill descriptions to fit within the budget.

### 5. Performance Comparison (optional but recommended)

Compare the same task with and without the skill enabled. Documents the baseline value the skill adds.

| Metric | Without Skill | With Skill |
|--------|--------------|------------|
| Messages back-and-forth | X | X |
| Tool calls to complete | X | X |
| Tokens consumed (approx) | X | X |
| Failed API calls / retries | X | X |
| User corrections needed | X | X |

Run the same task 2-3 times with and without the skill. A well-designed skill typically reduces tool calls by 30-50% and eliminates back-and-forth messages. Record your baseline in the skill's references for future iteration comparison.

---

## Troubleshooting

Common problems and their solutions.

| Problem | Cause | Fix |
|---------|-------|-----|
| Skill not triggering | Description missing natural keywords users would say | Revise description with words matching real user requests |
| Skill triggers too often | Description is too broad or uses common words | Narrow description; add `disable-model-invocation: true` for safety |
| Claude doesn't see all skills | Too many skill descriptions exceed the character budget | Keep descriptions concise; check with `/context` |
| Subagent skill returns nothing | Skill contains guidelines but no concrete task | Add explicit instructions: "Do X, then return Y" |
| Arguments not substituted | No `$ARGUMENTS` or `$N` placeholders in skill content | Add placeholders; without them, arguments are appended as `ARGUMENTS: <value>` |
| Skill loads but performs poorly | Instructions are too vague or assume prior context | Rewrite with explicit steps; test with a fresh session |
| Skill name rejected | Contains "claude" or "anthropic" (reserved) | Choose a different name |
| Frontmatter parse error | Angle brackets in description or invalid YAML | Remove `<` `>` from all frontmatter values |

---

## Quick Checklist (Fast-Track)

Use this condensed checklist for rapid validation when you need a quick pass/fail before packaging. For the full audit, use the sections above.

- [ ] SKILL.md exists with valid YAML frontmatter
- [ ] `name` is lowercase hyphen-case, matches directory, no reserved prefixes
- [ ] `description` answers WHAT + WHEN, under 200 chars ideally (max 1024)
- [ ] No angle brackets in frontmatter
- [ ] Body has clear numbered steps
- [ ] Output format and location specified
- [ ] All referenced files exist (no broken paths)
- [ ] No orphaned files in scripts/references/assets
- [ ] Tested with 2-3 natural language trigger phrases
- [ ] `allowed-tools` set if tool access should be restricted
