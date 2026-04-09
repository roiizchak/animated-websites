# Skill Platform Reference

Complete reference for all Claude Code skill platform features. Consult this when configuring frontmatter, implementing argument handling, controlling permissions, or using advanced execution patterns.

## Table of Contents

- [Frontmatter Fields](#frontmatter-fields)
- [Invocation Control Matrix](#invocation-control-matrix)
- [Argument Substitution](#argument-substitution)
- [Permission Controls](#permission-controls)
- [Dynamic Context Injection](#dynamic-context-injection)
- [Subagent Execution](#subagent-execution)
- [Hooks in Skills](#hooks-in-skills)
- [Extended Thinking](#extended-thinking)
- [Skill File Location Hierarchy](#skill-file-location-hierarchy)

---

## Frontmatter Fields

### Required Fields

| Field | Type | Purpose |
|-------|------|---------|
| `name` | string | Display name, `/slash-command` name, and directory name. Must match the skill folder name. Lowercase hyphen-case, max 64 characters. |
| `description` | string | What the skill does and when to use it. This is the primary triggering mechanism — Claude matches user requests against descriptions to decide which skill to load. Max 1024 characters. Use natural keywords someone would actually say. |

### Optional Fields

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `argument-hint` | string | none | Autocomplete hint shown in the `/` menu. Tells users what arguments the skill accepts. Example: `[file-path]` or `[component] [from-framework] [to-framework]` |
| `disable-model-invocation` | boolean | `false` | When `true`, only the user can invoke via `/name`. Claude cannot auto-invoke. Use for skills with destructive side effects. |
| `user-invocable` | boolean | `true` | When `false`, hidden from the user's `/` menu. Only Claude can invoke. Use for internal/helper skills. |
| `allowed-tools` | string | all tools | Comma-separated list of tools the skill can use without permission prompts. See [Permission Controls](#permission-controls). |
| `model` | string | inherited | Force a specific model: `sonnet`, `opus`, or `haiku`. Only set when a specific model capability is needed (e.g., `haiku` for fast simple tasks, `opus` for complex reasoning). |
| `context` | string | none | Set to `fork` to run in an isolated subagent. See [Subagent Execution](#subagent-execution). |
| `agent` | string | `general-purpose` | Subagent type when `context: fork` is set. Options: `Explore`, `Plan`, `general-purpose`, or any custom agent name. |
| `hooks` | object | none | Lifecycle hooks scoped to this skill. See [Hooks in Skills](#hooks-in-skills). |
| `license` | string | none | License identifier (e.g., `MIT`, `Apache-2.0`). Informational only, for open-source distribution. |
| `compatibility` | string (1-500 chars) | none | Environment requirements: intended product, required system packages, network access needs. Example: `"Requires Claude Code with Bash access and Python 3.10+"` |
| `metadata` | object | none | Custom key-value pairs. Suggested fields: `author`, `version`, `mcp-server`, `category`, `tags`, `documentation`, `support`. Not used by the platform. |
| `category` | string | none | Category for organizing skills (e.g., `development`, `documentation`, `testing`). Used for grouping in skill listings. |

### Minimal vs Full Frontmatter Examples

**Minimal (most skills):**
```yaml
---
name: code-review
description: Review code for bugs, security issues, and best practices. Use when asked to review, audit, or check code quality.
---
```

**Full-featured:**
```yaml
---
name: migrate-component
description: Migrate UI components between frameworks. Use when asked to convert, migrate, or port components from one framework to another.
argument-hint: [component] [from-framework] [to-framework]
disable-model-invocation: true
allowed-tools: Read, Grep, Glob, Edit, Write
model: opus
---
```

---

## Invocation Control Matrix

How `disable-model-invocation` and `user-invocable` interact:

| Configuration | User can invoke? | Claude can auto-invoke? |
|---------------|------------------|------------------------|
| Default (both omitted) | Yes | Yes |
| `disable-model-invocation: true` | Yes | No |
| `user-invocable: false` | No | Yes |

- **Default** is appropriate for most skills.
- **`disable-model-invocation: true`** is for skills with destructive side effects (file deletion, API calls, deployments) where the user should explicitly opt in.
- **`user-invocable: false`** is for internal/helper skills that other skills or Claude invoke programmatically, but users should not see in their `/` menu.

---

## Argument Substitution

Skills can accept arguments when invoked via `/name arg1 arg2`.

| Variable | Description | Example |
|----------|-------------|---------|
| `$ARGUMENTS` | All arguments as a single string | `/fix-issue 123 urgent` → `$ARGUMENTS` = `123 urgent` |
| `$ARGUMENTS[N]` | Specific argument by 0-based index | `$ARGUMENTS[0]` = `123`, `$ARGUMENTS[1]` = `urgent` |
| `$N` | Shorthand for `$ARGUMENTS[N]` | `$0` = `123`, `$1` = `urgent` |
| `${CLAUDE_SESSION_ID}` | Current session ID | Useful for session-specific logs or file paths |

**Automatic fallback:** If `$ARGUMENTS` and `$N` are not present anywhere in the skill content, arguments are appended as `ARGUMENTS: <value>` at the end of the skill text.

**Example skill using arguments:**

```yaml
---
name: migrate-component
argument-hint: [component] [from-framework] [to-framework]
description: Migrate a UI component between frameworks.
---
Migrate the `$0` component from $1 to $2.

1. Read the source component at $0
2. Analyze the $1-specific patterns used
3. Rewrite using $2 idioms and best practices
4. Preserve all existing behavior and tests
```

Running `/migrate-component SearchBar React Vue` replaces `$0` → `SearchBar`, `$1` → `React`, `$2` → `Vue`.

---

## Permission Controls

The `allowed-tools` field controls which tools the skill can use without triggering permission prompts. It **adds** auto-approvals on top of existing permission settings — it does not restrict globally granted permissions.

### Syntax

Comma-separated tool names, optionally with argument patterns:

```yaml
# Read-only skill
allowed-tools: Read, Grep, Glob

# Specific git commands only
allowed-tools: Bash(git status), Bash(git diff), Bash(git log *), Read

# Specific script execution
allowed-tools: Read, Glob, Bash(python scripts/analyze.py *)
```

### Pattern Matching

- `Bash(git *)` — matches any Bash command starting with `git `
- `Bash(python scripts/*.py *)` — matches Python scripts in the scripts directory
- Tool names without parentheses match the tool unconditionally: `Read` allows all Read calls

### Common Configurations

| Use Case | `allowed-tools` Value |
|----------|----------------------|
| Read-only analysis | `Read, Grep, Glob` |
| Git operations only | `Bash(git *), Read, Grep, Glob` |
| Specific script | `Read, Glob, Bash(python scripts/process.py *)` |
| Web research | `Read, Grep, Glob, WebSearch, WebFetch` |

---

## Dynamic Context Injection

The `` !`command` `` syntax runs shell commands **before** skill content is sent to Claude. The command output replaces the placeholder inline.

### Syntax

```markdown
Current branch: !`git branch --show-current`
Recent changes: !`git log --oneline -5`
```

When the skill loads, Claude receives:
```markdown
Current branch: main
Recent changes:
a1b2c3d Fix login validation
e4f5g6h Add user settings page
...
```

### Complete Example

```yaml
---
name: pr-summary
description: Summarize changes in the current pull request.
context: fork
agent: Explore
---
## Pull Request Context

- PR diff: !`gh pr diff`
- PR metadata: !`gh pr view --json title,body,labels`
- PR comments: !`gh pr view --comments`

## Task

Summarize this pull request:
1. One-sentence overview of the change
2. List of files changed with brief descriptions
3. Potential risks or concerns
4. Suggested reviewers based on file ownership
```

### Use Cases

- Injecting git status, branch info, diffs
- Live API responses or environment variables
- File listings or directory structures
- Build output or test results

---

## Subagent Execution

Setting `context: fork` runs the skill in an isolated subagent context. The subagent does **not** have access to the main conversation history.

### When to Use

| Use `context: fork` | Do NOT use `context: fork` |
|---------------------|---------------------------|
| Self-contained tasks with clear inputs/outputs | Skills that need conversation history |
| Verbose output you want out of the main context | Skills requiring back-and-forth with the user |
| Enforcing tool restrictions via `allowed-tools` | Skills containing only guidelines (no concrete task) |
| Using a cheaper/faster model for simple work | Skills that reference earlier user messages |

### Agent Options

| Agent | Model | Tools | Best For |
|-------|-------|-------|----------|
| `Explore` | Haiku | Read-only (Glob, Grep, Read, etc.) | Codebase exploration, search, analysis |
| `Plan` | Inherited | Read-only | Architecture design, planning |
| `general-purpose` | Inherited | All tools | Full implementation tasks |
| Custom agent name | Varies | Varies | Specialized agents defined in `.claude/agents/` |

### Example

```yaml
---
name: codebase-stats
description: Generate statistics about the current codebase.
context: fork
agent: Explore
model: haiku
---
Analyze the codebase and produce a summary:
1. Total files by language
2. Lines of code per directory
3. Dependency count from package files
4. Test coverage file locations

Output as a markdown table.
```

**Important:** Subagent skills must include a concrete task — not just guidelines. A subagent that receives only "follow these guidelines" with no actionable prompt will return nothing useful.

---

## Hooks in Skills

Skills can define lifecycle hooks that run shell commands at specific events during skill execution. Hooks are scoped to the skill — they only activate when the skill is loaded.

### Events

| Event | When It Fires | Use Case |
|-------|--------------|----------|
| `PreToolUse` | Before a tool is called | Validate commands, block dangerous operations |
| `PostToolUse` | After a tool completes | Run linters, format code, validate output |
| `Stop` | When the skill finishes | Clean up temp files, send notifications |

### Exit Codes

- `0` — Allow the operation to proceed
- `2` — Block the operation (PreToolUse only)

### Example

```yaml
---
name: safe-deploy
description: Deploy application with safety checks.
hooks:
  PreToolUse:
    - matcher: "Bash"
      hooks:
        - type: command
          command: "./scripts/validate-deploy-command.sh"
  PostToolUse:
    - matcher: "Edit|Write"
      hooks:
        - type: command
          command: "./scripts/run-linter.sh"
  Stop:
    - hooks:
        - type: command
          command: "./scripts/cleanup-temp.sh"
---
```

The `matcher` field accepts tool names separated by `|` for matching multiple tools.

---

## Extended Thinking

Include the word `ultrathink` anywhere in skill content to activate deeper reasoning. Claude will use extended thinking for more thorough analysis.

**When to use:** Complex architecture decisions, multi-step debugging, nuanced code review, tasks requiring weighing many trade-offs.

**Usage:** Simply include the word naturally in the skill instructions:

```markdown
## Analysis

Use ultrathink to deeply analyze the codebase architecture before proposing changes.
```

---

## Skill File Location Hierarchy

Skills can be defined at multiple levels. Higher-priority locations win when names conflict.

| Location | Path | Scope | Priority |
|----------|------|-------|----------|
| Enterprise | Managed settings | All org users | Highest |
| Personal | `~/.claude/skills/<name>/SKILL.md` | All your projects | High |
| Project | `.claude/skills/<name>/SKILL.md` | This project only | Medium |
| Plugin | `<plugin>/skills/<name>/SKILL.md` | Where plugin is enabled | Lowest |

### Key Points

- Same-name skills: higher-priority location wins entirely (no merging)
- Plugin skills use namespaced names: `plugin-name:skill-name`
- Monorepos can have nested `.claude/skills/` directories in subdirectories
- Personal skills (`~/.claude/skills/`) are available across all projects without installation
