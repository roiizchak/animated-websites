# Distribution and Sharing Guide

Reference for distributing skills to clients, teams, and the community. Covers the Skills API for programmatic use and GitHub distribution for manual sharing.

## Table of Contents

- [When to Use API vs Claude.ai/Code](#when-to-use-api-vs-claudeaicode)
- [Skills API](#skills-api)
- [GitHub Distribution](#github-distribution)
- [Positioning Your Skill](#positioning-your-skill)

---

## When to Use API vs Claude.ai/Code

| Use Case | Best Surface |
|----------|-------------|
| End users interacting with skills directly | Claude.ai / Claude Code |
| Manual testing and iteration during development | Claude.ai / Claude Code |
| Individual, ad-hoc workflows | Claude.ai / Claude Code |
| Applications using skills programmatically | API |
| Production deployments at scale | API |
| Automated pipelines and agent systems | API |

---

## Skills API

For building applications, agents, or automated workflows that use skills programmatically.

### Key Endpoints and Parameters

- **List/manage skills:** `GET /v1/skills`
- **Add skills to a request:** Include in the `container.skills` parameter of a Messages API request
- **Version control:** Managed through the Claude Console
- **Agent SDK:** Skills integrate directly with the Claude Agent SDK for custom agents

### Note on Code Execution

Skills in the API require the Code Execution Tool beta, which provides the secure sandbox skills need to run scripts.

### Example: Adding a skill to an API request

```json
{
  "model": "claude-sonnet-4-6",
  "messages": [...],
  "container": {
    "skills": ["your-skill-name"]
  }
}
```

---

## GitHub Distribution

The recommended approach for sharing skills with clients or the community.

### Repo Structure

```
your-skill-repo/
├── README.md              # Human-readable docs (NOT inside the skill folder)
├── your-skill-name/       # The skill folder
│   ├── SKILL.md
│   ├── scripts/
│   └── references/
└── examples/              # Screenshots, sample outputs
```

**Critical:** The `README.md` for human visitors lives at the repo root -- NOT inside the skill folder. The skill folder itself must not contain a README.md.

### README Template

```markdown
## Installing the [Skill Name] Skill

1. Download the skill:
   - Clone: `git clone https://github.com/yourcompany/skills`
   - Or download ZIP from Releases

2. Install in Claude:
   - Claude.ai: Settings > Capabilities > Skills > Upload skill
   - Claude Code: Place folder in `.claude/skills/`

3. Test:
   - Ask Claude: "[natural language trigger phrase]"
```

### Installation Guide Checklist

- [ ] Clear installation steps (3-4 steps max)
- [ ] At least one test trigger phrase
- [ ] Screenshot or example output
- [ ] Link from your MCP server docs (if applicable)

---

## Positioning Your Skill

How you describe your skill determines whether clients understand its value.

### Focus on Outcomes, Not Features

```
GOOD: "The X skill enables teams to set up complete workspaces in seconds
      instead of spending 30 minutes on manual setup."

BAD:  "The X skill is a folder containing YAML frontmatter and Markdown
      instructions that calls our MCP server tools."
```

### MCP + Skills Story

If the skill pairs with an MCP server, make that value explicit:

```
"Our MCP server gives Claude access to your [service] data.
Our skill teaches Claude your team's [workflow] workflow.
Together: AI-powered [outcome]."
```

### Iteration Signals to Share with Users

Help users know when to come back for improvements:

- **Undertriggering:** "The skill didn't load when I said X" → add keywords to description
- **Overtriggering:** "The skill loads for unrelated requests" → add negative triggers
- **Execution issues:** "Claude didn't follow the steps" → tighten instructions
