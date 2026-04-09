# Skill Troubleshooting Guide

Structured troubleshooting for common skill issues. Consult this when a skill misbehaves after building or during iteration.

---

## Skill Won't Upload / Parse

**Symptoms:** Skill doesn't appear in `/` menu, parse errors, skill ignored.

| Cause | Fix |
|-------|-----|
| File not named `SKILL.md` exactly | Rename to `SKILL.md` (case-sensitive) |
| YAML frontmatter missing or malformed | Must start with `---`, valid YAML, end with `---` |
| Invalid name format | Lowercase hyphen-case only: `a-z`, `0-9`, `-`. No spaces, underscores, or uppercase. |
| Reserved name prefix | Cannot contain "claude" or "anthropic" |
| Angle brackets in frontmatter | Remove all `<` and `>` from frontmatter values |
| Unknown frontmatter keys | Only use documented fields: name, description, allowed-tools, argument-hint, disable-model-invocation, user-invocable, context, agent, model, hooks, license, compatibility, metadata, category |

---

## Skill Doesn't Trigger

**Symptoms:** You describe the task naturally but Claude doesn't load the skill.

| Cause | Fix |
|-------|-----|
| Description uses jargon users don't say | Rewrite with natural keywords. Users say "make it faster" not "optimize runtime performance characteristics" |
| Description too narrow/specific | Broaden scope. Include synonyms: create/build/make/generate |
| Missing "when to use" context | Add "Use when..." with specific scenarios |
| Too many skills competing | Check `/context` -- descriptions share a ~16K char budget. Shorten others if needed |
| Character budget exceeded | Skill description not loaded at all. Shorten descriptions across all skills |

**Debug technique:** Ask Claude directly: "When would you use the [skill name] skill?" Claude will quote the description back. Adjust based on what's missing.

---

## Skill Triggers Too Often

**Symptoms:** Skill activates on unrelated requests, interfering with other skills or normal work.

| Cause | Fix |
|-------|-----|
| Description too broad | Narrow to specific domain. "Help with code" triggers on everything |
| Common keywords overlap | Add negative triggers: "Do NOT use for [out-of-scope task]" |
| No scope boundary | Specify what the skill is NOT for |
| Missing `disable-model-invocation` | Set `disable-model-invocation: true` for skills that should only run when explicitly requested |

---

## MCP Connection Issues

**Symptoms:** MCP tools fail, timeout, or return errors within a skill.

**Checklist:**
- [ ] MCP server is running and accessible
- [ ] Environment variables (API keys) are set in the shell where Claude Code runs
- [ ] Tool names in `allowed-tools` match the actual MCP tool names
- [ ] MCP server is configured in `.claude.json` (global or project-level)
- [ ] Network connectivity to external APIs is available

---

## Instructions Not Followed

**Symptoms:** Claude loads the skill but doesn't follow the workflow correctly, skips steps, or produces wrong output.

| Cause | Fix |
|-------|-----|
| Instructions too verbose | Trim to essential steps. Claude performs worse with walls of text |
| Key instructions buried in paragraphs | Use numbered lists, headers, and bold for critical steps |
| Ambiguous language | Replace "consider doing X" with "Do X". Be directive. |
| SKILL.md too long | Keep under 500 lines. Move detailed reference material to `references/` files |
| Model laziness on complex tasks | Add `ultrathink` to activate extended thinking for thorough analysis |
| Conflicting instructions | Check for contradictions between SKILL.md body and referenced files |

---

## Large Context Issues

**Symptoms:** Skill works sometimes but fails on large inputs, or Claude seems to "forget" parts of the skill instructions.

| Cause | Fix |
|-------|-----|
| SKILL.md exceeds 500 lines | Split into SKILL.md (core workflow) + references/ (details loaded on demand) |
| Too many skills loaded | Reduce total description character count. Use `/context` to verify |
| Large reference files | Break into smaller, focused files. Only load what's needed per step |
| Skill + input together exceed context | Use `context: fork` to isolate the skill in a subagent with its own context window |
| Dynamic context injection too large | Limit `!` command output -- pipe through `head` or filter before injection |
