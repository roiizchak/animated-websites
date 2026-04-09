# Complete Example: meeting-notes Skill

A fully-featured example demonstrating argument handling, frontmatter configuration, step-by-step workflow, output templates, and guardrails.

---

## Skill Directory Structure

```
.claude/skills/meeting-notes/
├── SKILL.md
└── scripts/
    └── parse_vtt.py  (optional: VTT/SRT timestamp parser)
```

## SKILL.md

```yaml
---
name: meeting-notes
description: Generate structured meeting notes from raw transcripts or voice memos. Use when processing meeting recordings, transcripts, or rough notes into formatted summaries with action items.
argument-hint: [transcript-file]
allowed-tools: Read, Grep, Glob, Bash(python scripts/*)
---
```

```markdown
# Meeting Notes

## Workflow

1. Read the transcript file at `$0`
   - If no argument provided, ask the user for the file path
   - Supported formats: .txt, .md, .vtt, .srt

2. Extract key information:
   - Participants (from speaker labels or context clues)
   - Main topics discussed (group by theme, not chronology)
   - Decisions made (explicit agreements or conclusions)
   - Action items with owners and deadlines

3. Generate structured output using the template below

4. Save to `outputs/meeting-notes/YYYY-MM-DD-[topic-slug].md`
   - Use the meeting date if identifiable, otherwise today's date
   - Topic slug: lowercase, hyphenated, 3-5 words

## Output Template

# Meeting Notes: [Topic]

**Date:** [YYYY-MM-DD]
**Participants:** [comma-separated list]
**Duration:** [if identifiable]

## Summary

[2-3 sentence overview of the meeting's purpose and outcomes]

## Key Decisions

- [Decision 1]
- [Decision 2]

## Action Items

| Action | Owner | Deadline |
|--------|-------|----------|
| [task] | [name] | [date or "TBD"] |

## Discussion Notes

### [Topic 1]
[Key points discussed]

### [Topic 2]
[Key points discussed]

---
*Generated from: [source filename]*

## Notes

- If the transcript has no speaker labels, note "participants unidentified" and organize entirely by topic
- For transcripts over 50,000 words, summarize in sections rather than processing everything at once
- Do NOT fabricate action items, deadlines, or decisions not present in the transcript
- If the transcript is unclear or ambiguous, flag uncertain items with "[unclear]" rather than guessing
- Preserve direct quotes when they capture important commitments or disagreements
```

---

## Why This Example Works

| Feature | How It's Used |
|---------|---------------|
| `argument-hint` | Shows users the skill expects a file path |
| `allowed-tools` | Restricts to read operations + the parsing script |
| `$0` substitution | First argument becomes the transcript file path |
| Fallback behavior | Step 1 handles the missing-argument case explicitly |
| Output convention | Predictable path: `outputs/meeting-notes/YYYY-MM-DD-[slug].md` |
| Guardrails | Notes section prevents fabrication and handles edge cases |
| Output template | Exact format Claude should produce — no ambiguity |

---

## Example 2: daily-report Skill (Advanced Features)

Demonstrates `argument-hint`, `allowed-tools`, `disable-model-invocation`, dynamic git commands, and guardrails in a single cohesive skill.

### Skill Directory Structure

```
.claude/skills/daily-report/
└── SKILL.md
```

### SKILL.md

```yaml
---
name: daily-report
description: Generate a daily standup report summarizing git activity, open PRs, and blockers. Use when asked for a standup, daily report, or status update.
argument-hint: [days-back]
allowed-tools: Read, Grep, Glob, Bash(git *)
disable-model-invocation: true
---
```

```markdown
# Daily Report Generator

Generate a standup report for the last $0 days (default: 1 if no argument given).

## Process

1. Run `git log --oneline --since="$0 days ago" --author="$(git config user.name)"` to get recent commits
2. Run `gh pr list --author=@me --state=open` to list open PRs
3. Read any TODO or BLOCKERS files in the project root if they exist

## Output

Write the report to `outputs/standup-{date}.md` using this template:

# Standup — {date}

## Completed
- {commit summary 1}
- {commit summary 2}

## In Progress
- {open PR title} — {PR status}

## Blockers
- {blocker or "None"}

## Guardrails

- If no commits found in the time range, note "No commits in the last N days" instead of failing
- Do not include merge commits (use `--no-merges` flag)
- If `gh` CLI is not available, skip the PR section and note it was skipped
- Never include sensitive information (API keys, tokens) that might appear in commit messages
```

### Why This Example Works

| Feature | How It's Used |
|---------|---------------|
| `argument-hint` | Shows users the skill expects a number of days to look back |
| `allowed-tools` | Restricts to read operations + git commands only |
| `disable-model-invocation` | Prevents accidental auto-triggering on casual "status" mentions |
| `$0` substitution | First argument becomes the days-back parameter |
| Guardrails | Explicit handling for empty results, missing tools, and sensitive data |
| Output template | Exact standup format — no ambiguity about structure |

---

## Example 3: code-review Skill (Subagent with Dynamic Context)

Demonstrates `context: fork`, dynamic context injection (`` !`command` ``), `ultrathink`, and read-only tool restrictions.

### Skill Directory Structure

```
.claude/skills/code-review/
└── SKILL.md
```

### SKILL.md

```yaml
---
name: code-review
description: Deep architecture and security review of staged changes or a specific file. Use when asked to review code, audit for security issues, or check code quality before committing.
argument-hint: [file-or-branch]
context: fork
agent: general-purpose
allowed-tools: Read, Grep, Glob
---
```

```markdown
ultrathink

# Code Review

Review the code changes described below for bugs, security issues, and architectural concerns.

## Context

Current branch: !`git branch --show-current`
Staged diff: !`git diff --cached --stat`
Recent commits: !`git log --oneline -5`

## Process

1. If `$0` is provided, focus review on that file or branch diff
   - For a file path: `Read` the file and review it
   - For a branch name: review the diff from that branch to HEAD
   - If no argument: review all staged changes from the context above

2. Analyze for:
   - **Security**: injection, auth bypass, secrets in code, unsafe deserialization
   - **Correctness**: logic errors, off-by-one, null handling, race conditions
   - **Architecture**: coupling, single responsibility, naming, abstractions

3. For each finding, include:
   - File and line reference
   - Severity: critical / warning / suggestion
   - What's wrong and why
   - Suggested fix (code snippet if applicable)

## Output

Write findings to stdout in this format:

## Review: [scope]

### Critical
- [finding with file:line reference]

### Warnings
- [finding]

### Suggestions
- [finding]

### Summary
[1-2 sentence overall assessment]

## Guardrails

- Do NOT modify any files — this is a read-only review
- If the diff is empty or no changes are staged, report "No changes to review" instead of failing
- Focus on substantive issues — skip style nitpicks unless they affect readability significantly
```

### Why This Example Works

| Feature | How It's Used |
|---------|---------------|
| `context: fork` | Runs in isolated subagent — verbose output stays out of main context |
| `allowed-tools` | Read-only tools enforce the "no modifications" guardrail at the platform level |
| `ultrathink` | Activates extended thinking for deeper analysis of complex code |
| Dynamic context | `` !`git ...` `` injects live git state before the skill runs |
| `$0` substitution | Optional argument narrows the review scope |
| Severity levels | Structured output makes findings actionable |
