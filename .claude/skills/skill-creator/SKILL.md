---
name: skill-creator
description: Create, update, or audit AgentSkills. Use when designing, structuring, auditing, improving, or packaging skills. Use for "build a skill", "create a skill", "review this skill", "improve my skill", "help me make a skill for X", "skill audit".
---

# Skill Creator

## Core Principles

### Composability

Claude loads multiple skills simultaneously. Design skills to work alongside others -- don't assume the skill is the only one active or that it controls the full context window.

### Portability

Skills work identically across Claude.ai, Claude Code, and the API. Avoid surface-specific instructions unless necessary. Use the `compatibility` frontmatter field to document environment requirements.

### Concise is Key

The context window is a public good. Skills share the context window with everything else Claude needs: system prompt, conversation history, other Skills' metadata, and the actual user request.

**Default assumption: Claude is already very smart.** Only add context Claude doesn't already have. Challenge each piece of information: "Does Claude really need this explanation?" and "Does this paragraph justify its token cost?"

Prefer concise examples over verbose explanations.

### Set Appropriate Degrees of Freedom

Match the level of specificity to the task's fragility and variability:

**High freedom (text-based instructions)**: Use when multiple approaches are valid, decisions depend on context, or heuristics guide the approach.

**Medium freedom (pseudocode or scripts with parameters)**: Use when a preferred pattern exists, some variation is acceptable, or configuration affects behavior.

**Low freedom (specific scripts, few parameters)**: Use when operations are fragile and error-prone, consistency is critical, or a specific sequence must be followed.

Think of Claude as exploring a path: a narrow bridge with cliffs needs specific guardrails (low freedom), while an open field allows many routes (high freedom).

### Anatomy of a Skill

Every skill consists of a required SKILL.md file and optional bundled resources:

```
skill-name/
├── SKILL.md (required)
│   ├── YAML frontmatter metadata (required)
│   │   ├── name: (required)
│   │   └── description: (required)
│   └── Markdown instructions (required)
└── Bundled Resources (optional)
    ├── scripts/          - Executable code (Python/Bash/etc.)
    ├── references/       - Documentation intended to be loaded into context as needed
    └── assets/           - Files used in output (templates, icons, fonts, etc.)
```

#### SKILL.md (required)

Every SKILL.md consists of:

- **Frontmatter** (YAML): Contains `name` and `description` fields. These are the only fields that Claude reads to determine when the skill gets used, thus it is very important to be clear and comprehensive in describing what the skill is, and when it should be used.
- **Body** (Markdown): Instructions and guidance for using the skill. Only loaded AFTER the skill triggers (if at all).

#### Bundled Resources (optional)

##### Scripts (`scripts/`)

Executable code (Python/Bash/etc.) for tasks that require deterministic reliability or are repeatedly rewritten.

- **When to include**: When the same code is being rewritten repeatedly or deterministic reliability is needed
- **Example**: `scripts/rotate_pdf.py` for PDF rotation tasks
- **Benefits**: Token efficient, deterministic, may be executed without loading into context
- **Note**: Scripts may still need to be read by Claude for patching or environment-specific adjustments

##### References (`references/`)

Documentation and reference material intended to be loaded as needed into context to inform Claude's process and thinking.

- **When to include**: For documentation that Claude should reference while working
- **Examples**: `references/finance.md` for financial schemas, `references/mnda.md` for company NDA template, `references/policies.md` for company policies, `references/api_docs.md` for API specifications
- **Use cases**: Database schemas, API documentation, domain knowledge, company policies, detailed workflow guides
- **Benefits**: Keeps SKILL.md lean, loaded only when Claude determines it's needed
- **Best practice**: If files are large (>10k words), include grep search patterns in SKILL.md
- **Avoid duplication**: Information should live in either SKILL.md or references files, not both. Prefer references files for detailed information unless it's truly core to the skill—this keeps SKILL.md lean while making information discoverable without hogging the context window. Keep only essential procedural instructions and workflow guidance in SKILL.md; move detailed reference material, schemas, and examples to references files.

##### Assets (`assets/`)

Files not intended to be loaded into context, but rather used within the output Claude produces.

- **When to include**: When the skill needs files that will be used in the final output
- **Examples**: `assets/logo.png` for brand assets, `assets/slides.pptx` for PowerPoint templates, `assets/frontend-template/` for HTML/React boilerplate, `assets/font.ttf` for typography
- **Use cases**: Templates, images, icons, boilerplate code, fonts, sample documents that get copied or modified
- **Benefits**: Separates output resources from documentation, enables Claude to use files without loading them into context

#### What to Not Include in a Skill

Do NOT create extraneous documentation files: `README.md`, `INSTALLATION_GUIDE.md`, `QUICK_REFERENCE.md`, `CHANGELOG.md`, etc. Skills contain only what an AI agent needs to execute -- not setup instructions, user-facing docs, or process notes.

### Progressive Disclosure Design Principle

Skills use a three-level loading system to manage context efficiently:

1. **Metadata (name + description)** - Always in context (~100 words)
2. **SKILL.md body** - When skill triggers (<5k words)
3. **Bundled resources** - As needed by Claude (Unlimited because scripts can be executed without reading into context window)

#### Progressive Disclosure Patterns

Keep SKILL.md body under 500 lines. When approaching this limit, move variant-specific or detailed content to `references/` and link back from SKILL.md.

Three common patterns: (1) high-level guide with linked detail files, (2) domain-organized references so only the relevant domain file loads, (3) conditional links to advanced content only when needed.

**Guidelines:** Keep references one level deep from SKILL.md. For reference files longer than 100 lines, include a table of contents at the top. See references/platform-reference.md for examples of each pattern.

## Skill Creation Process

Skill creation involves these steps:

1. Understand the skill with concrete examples
2. Plan reusable skill contents (scripts, references, assets)
3. Initialize the skill (run init_skill.py)
4. Edit the skill (implement resources and write SKILL.md)
5. Package the skill (run package_skill.py)
6. Iterate based on real usage

Follow these steps in order, skipping only if there is a clear reason why they are not applicable.

### Skill Naming

- Use lowercase letters, digits, and hyphens only; normalize user-provided titles to hyphen-case (e.g., "Plan Mode" -> `plan-mode`).
- When generating names, generate a name under 64 characters (letters, digits, hyphens).
- Prefer short, verb-led phrases that describe the action.
- Namespace by tool when it improves clarity or triggering (e.g., `gh-address-comments`, `linear-address-issue`).
- Name the skill folder exactly after the skill name.

### Step 1: Discover Requirements

Skip this step only when the skill's usage patterns are already clearly understood.

**Pro tip:** Iterate on a single challenging task until Claude succeeds, then extract the winning approach into a skill. This provides faster signal than designing broadly from the start.

Conduct a structured discovery interview to understand the skill before building it. Follow the 6-round protocol in references/discovery-interview.md, covering:

1. **Goal & Name** — What does it do? What problem does it solve? What category?
2. **Trigger & Invocation** — What would users say? Arguments? User-only or auto?
3. **Step-by-Step Process** — Walk through trigger to output
4. **Inputs, Outputs & Dependencies** — What it reads, produces, and requires
5. **Guardrails & Edge Cases** — What could go wrong? What should it NOT do?
6. **Confirmation & Success Criteria** — Present structured summary with measurable success criteria, get user approval before building

**Skill categories** (identify early -- shapes the entire design):
- **Document & Asset Creation** — Consistent output: docs, presentations, apps, designs, code
- **Workflow Automation** — Multi-step processes with consistent methodology
- **MCP Enhancement** — Workflow guidance on top of MCP tool access

Ask 2-3 questions per round. Do not overwhelm users. Generate hypothetical examples when users struggle to articulate needs. Do not proceed past Round 6 without explicit user confirmation of the summary.

Conclude this step when the user has approved the confirmation summary.

### Step 2: Planning the Reusable Skill Contents

To turn concrete examples into an effective skill, analyze each example by:

1. Considering how to execute on the example from scratch
2. Identifying what scripts, references, and assets would be helpful when executing these workflows repeatedly

Example: When building a `pdf-editor` skill to handle queries like "Help me rotate this PDF," the analysis shows:

1. Rotating a PDF requires re-writing the same code each time
2. A `scripts/rotate_pdf.py` script would be helpful to store in the skill

Example: When designing a `frontend-webapp-builder` skill for queries like "Build me a todo app" or "Build me a dashboard to track my steps," the analysis shows:

1. Writing a frontend webapp requires the same boilerplate HTML/React each time
2. An `assets/hello-world/` template containing the boilerplate HTML/React project files would be helpful to store in the skill

Example: When building a `big-query` skill to handle queries like "How many users have logged in today?" the analysis shows:

1. Querying BigQuery requires re-discovering the table schemas and relationships each time
2. A `references/schema.md` file documenting the table schemas would be helpful to store in the skill

To establish the skill's contents, analyze each concrete example to create a list of the reusable resources to include: scripts, references, and assets. For common skill architectural patterns and starter templates, see references/skill-patterns.md.

### Step 3: Initializing the Skill

At this point, it is time to actually create the skill.

Skip this step only if the skill being developed already exists, and iteration or packaging is needed. In this case, continue to the next step.

When creating a new skill from scratch, always run the `init_skill.py` script. The script conveniently generates a new template skill directory that automatically includes everything a skill requires, making the skill creation process much more efficient and reliable.

Usage:

```bash
scripts/init_skill.py <skill-name> --path <output-directory> [--resources scripts,references,assets] [--examples]
```

Examples:

```bash
scripts/init_skill.py my-skill --path skills/public
scripts/init_skill.py my-skill --path skills/public --resources scripts,references
scripts/init_skill.py my-skill --path skills/public --resources scripts --examples
```

The script:

- Creates the skill directory at the specified path
- Generates a SKILL.md template with proper frontmatter and TODO placeholders
- Optionally creates resource directories based on `--resources`
- Optionally adds example files when `--examples` is set

After initialization, customize the SKILL.md and add resources as needed. If you used `--examples`, replace or delete placeholder files.

### Step 4: Edit the Skill

When editing the (newly-generated or existing) skill, remember that the skill is being created for another instance of Claude to use. Include information that would be beneficial and non-obvious to Claude. Consider what procedural knowledge, domain-specific details, or reusable assets would help another Claude instance execute these tasks more effectively.

#### Consult Reference Materials

Reference guides in `references/` provide detailed knowledge for skill design:

- **Platform features**: See references/platform-reference.md for all frontmatter fields, argument substitution, permissions, dynamic context injection, subagent execution, hooks, and skill location hierarchy
- **Complete example**: See references/example-skill.md for a fully-featured meeting-notes skill demonstrating argument handling, workflow steps, output templates, and guardrails
- **Quality checklists**: See references/quality-checklists.md for 26-point audit checklists and testing protocol (use after editing or during iteration)
- **Output patterns**: See references/output-patterns.md for template and examples patterns for structuring skill outputs
- **Workflow patterns**: See references/workflows.md for sequential, conditional, multi-phase, and error-recovery workflow patterns

#### Start with Reusable Skill Contents

To begin implementation, start with the reusable resources identified above: `scripts/`, `references/`, and `assets/` files. Note that this step may require user input. For example, when implementing a `brand-guidelines` skill, the user may need to provide brand assets or templates to store in `assets/`, or documentation to store in `references/`.

Added scripts must be tested by actually running them to ensure there are no bugs and that the output matches what is expected. If there are many similar scripts, only a representative sample needs to be tested to ensure confidence that they all work while balancing time to completion.

If you used `--examples`, delete any placeholder files that are not needed for the skill. Only create resource directories that are actually required.

#### Update SKILL.md

**Writing Guidelines:** Always use imperative/infinitive form.

##### Output Conventions

If the skill produces files, use predictable output paths: `outputs/[skill-name]/[descriptive-filename]`. Document the exact path pattern in the Output section so users know where to find results. API keys and credentials go in environment variables, never hardcoded.

##### Frontmatter

Write the YAML frontmatter with `name` and `description`:

- `name`: The skill name
- `description`: This is the primary triggering mechanism for your skill, and helps Claude understand when to use the skill.
  - **Formula:** `[What it does] + [When to use it] + [Key capabilities]`
  - Include both what the Skill does and specific triggers/contexts for when to use it.
  - Include all "when to use" information here - Not in the body. The body is only loaded after triggering, so "When to Use This Skill" sections in the body are not helpful to Claude.
  - Do not use angle brackets (`<>`) in descriptions — validators will reject them.
  - Use negative triggers when needed: "Do NOT use for [out-of-scope task]"
  - Max 1024 characters. Keep under 200 characters when possible.
  - For detailed guidance on writing effective descriptions, see references/description-guide.md
- `license` (optional): License identifier for distribution (e.g., `Apache-2.0`). Informational only.

**Common optional fields** (see references/platform-reference.md for complete details):

- `argument-hint`: Autocomplete hint in `/` menu (e.g., `[file-path]` or `[component] [from] [to]`)
- `disable-model-invocation`: Set to `true` to prevent Claude from auto-invoking (user-only via `/name`)
- `allowed-tools`: Comma-separated tools allowed without permission prompts (e.g., `Read, Grep, Glob, Bash(git *)`)
- `context`: Set to `fork` to run in an isolated subagent
- `category`: Category for organizing skills (e.g., `development`, `documentation`)

For guidance on writing effective descriptions (the most critical field), see references/description-guide.md.

##### Body

Write instructions for using the skill and its bundled resources.

### Step 5: Packaging and Distribution

Packaging is only needed when distributing skills to others as `.skill` files. For personal or project-level skills, skip this step — the skill works immediately from its directory.

For distributing to clients, GitHub, or via the Skills API, see references/distribution-guide.md for hosting strategy, positioning, and API integration guidance.

To create a distributable package, run the packaging script. It automatically validates the skill first:

```bash
scripts/package_skill.py <path/to/skill-folder>
```

Optional output directory specification:

```bash
scripts/package_skill.py <path/to/skill-folder> ./dist
```

The packaging script will:

1. **Validate** the skill automatically, checking:
   - YAML frontmatter format and required fields
   - Skill naming conventions and directory structure
   - Description completeness and quality
   - File organization and resource references

2. **Package** the skill if validation passes, creating a .skill file named after the skill (e.g., `my-skill.skill`) that includes all files and maintains the proper directory structure for distribution. The .skill file is a zip file with a .skill extension.

If validation fails, the script will report the errors and exit without creating a package. Fix any validation errors and run the packaging command again.

### Step 6: Test, Audit & Iterate

Before considering a skill complete, run through the testing and quality process.

**Testing (do this first):**

1. **Natural language trigger** — Say something matching the description without using the skill name. Try 2-3 phrasings.
2. **Direct invocation** — Run `/skill-name` with test arguments. Verify argument substitution and output location.
3. **Edge cases** — Invoke with missing arguments, unusual input, empty input.
4. **Context budget** — Run `/context` to confirm the skill appears in loaded metadata.

**Troubleshooting:** If the skill misbehaves after testing, consult references/troubleshooting.md for common issues (won't trigger, triggers too often, instructions not followed, large context issues) with specific fixes.

**Quality audit:** Run through the checklists in references/quality-checklists.md covering frontmatter, content, integration, and quality.

**CLAUDE.md integration:** After completing the skill, document it in the project's CLAUDE.md. Use this format:

```markdown
### /skill-name
[Brief description of what the skill does]. Triggered by: [natural language phrases].
Output: `outputs/skill-name/` (or "no file output" if applicable).
```

**Eval testing (for description optimization):**

Script dependencies: `run_loop.py` and `improve_description.py` require `pip install anthropic`. `run_eval.py` requires the `claude` CLI (`npm install -g @anthropic-ai/claude-code`).

For systematic verification that a skill's description triggers correctly, use the eval framework documented in references/eval-guide.md:

1. Create an eval set (JSON array of `{"query": "...", "should_trigger": true/false}` test cases)
2. Run `scripts/run_eval.py` to test whether the skill triggers for each query
3. Run `scripts/run_loop.py` to iteratively optimize the description (uses `scripts/improve_description.py` and `scripts/generate_report.py`)
4. Aggregate benchmark results with `scripts/aggregate_benchmark.py`

Shared utilities live in `scripts/utils.py`. The `scripts/__init__.py` file enables package imports.

**Comparative testing (for A/B skill comparison):**

Use the agents in `agents/` for rigorous skill comparison:

- **agents/grader.md** — Grade individual skill outputs against expectations
- **agents/comparator.md** — Blind A/B test two skill versions without bias
- **agents/analyzer.md** — Post-hoc analysis of comparison results and benchmark aggregation

**Iteration workflow:**

1. Use the skill on real tasks
2. Notice struggles or inefficiencies
3. Identify how SKILL.md or bundled resources should be updated
4. Implement changes, re-test, and re-audit

## Auditing an Existing Skill

When asked to review, improve, or audit an existing skill (rather than create one from scratch):

1. **Read the skill** — Read SKILL.md and all referenced files. Understand the skill's purpose and workflow.
2. **Run audit validation** — Execute `scripts/quick_validate.py <skill-dir> --audit` for automated checks covering structure, broken references, orphaned files, description quality, argument consistency, tool syntax, and hook structure.
3. **Manual quality review** — Run through the checklists in references/quality-checklists.md for checks that can't be automated (clarity, actionability, completeness).
4. **Test** — Follow the 4-part testing protocol in references/quality-checklists.md.
5. **Propose changes** — Present findings to the user with specific, actionable improvements ranked by impact.
6. **Implement & re-audit** — Apply approved changes, re-run validation, re-test.
