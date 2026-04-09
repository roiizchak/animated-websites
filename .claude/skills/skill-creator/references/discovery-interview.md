# Discovery Interview Protocol

Structured 6-round interview to understand a skill before building it. This prevents the common failure mode of building without fully understanding requirements.

## Protocol

### Round 1: Goal, Name & Category

Establish the skill's purpose, identity, and category.

**Ask:**
- What does this skill do? What problem does it solve?
- What should it be called? (Will be normalized to lowercase hyphen-case)
- Is there an existing skill or workflow this replaces or improves?
- Which category best describes this skill?
  - **Document & Asset Creation** -- Consistent output: docs, presentations, apps, designs, code
  - **Workflow Automation** -- Multi-step processes with consistent methodology
  - **MCP Enhancement** -- Workflow guidance on top of MCP tool access

**Conclude when:** A clear one-sentence goal statement exists, a name is agreed upon, and a category is selected.

### Round 2: Trigger & Invocation

Define how users activate the skill.

**Ask:**
- What would users say (in natural language) to trigger this skill?
- Should it respond to direct `/name` invocation only, Claude auto-detection, or both?
- Does it accept arguments? If so, what arguments and in what order?

**Conclude when:** Trigger phrases, invocation model, and argument format are clear.

### Round 3: Step-by-Step Process

Map the complete workflow from trigger to output.

**Ask:**
- Walk through what happens step by step after the skill is triggered
- Does it execute directly or delegate subtasks to subagents?
- What decisions does Claude need to make during execution? What information drives those decisions?

**Conclude when:** Every step from trigger to output is documented with no gaps.

### Round 4: Inputs, Outputs & Dependencies

Identify everything the skill consumes and produces.

**Ask:**
- What inputs does it read or receive? (files, arguments, API responses, user context)
- What outputs does it produce and where do they go? (files, console output, modifications)
- External dependencies? (APIs, CLI tools, specific packages, MCP servers)

**Conclude when:** All inputs, outputs, and dependencies are mapped.

### Round 5: Guardrails & Edge Cases

Identify failure modes and constraints.

**Ask:**
- What could go wrong? What should the skill never do?
- Are there cost, safety, or permission concerns?
- Any limits? (file size, rate limits, token budget, required permissions)

**Conclude when:** Failure modes and constraints are identified and documented.

### Round 6: Confirmation Summary & Success Criteria

Present a structured summary for user approval. Define how success will be measured. Do NOT proceed to building without explicit user confirmation.

**Template:**

```
## Skill Summary: [name]

**Goal:** [one sentence]
**Category:** [Document & Asset Creation / Workflow Automation / MCP Enhancement]
**Trigger:** /name + [natural language phrases]
**Arguments:** [what it accepts, or "none"]
**Invocation:** [user-only / Claude-auto / both]

**Process:**
1. [step]
2. [step]
3. [step]

**Inputs:** [what it reads/needs]
**Outputs:** [what it produces + where]
**Dependencies:** [APIs, scripts, agents, reference files, or "none"]
**Guardrails:** [what can go wrong, what to avoid]

**Success Criteria:**

Quantitative (aim for these targets):
- Trigger accuracy: skill loads on 9/10 relevant natural language phrasings
  (Measure: run 10 test queries that should trigger; count automatic loads)
- Tool efficiency: completes workflow in X tool calls or fewer
  (Measure: compare with-skill vs without-skill tool call counts)
- API reliability: 0 failed MCP/API calls per workflow
  (Measure: monitor MCP logs during test runs, track retry rates)

Qualitative:
- Users don't need to prompt about next steps -- workflow runs end to end
  (Assess: during testing, count redirects/clarifications needed)
- Output format is consistent across 3-5 runs of the same request
  (Assess: run same request multiple times, compare structure)
- A new user can accomplish the task on first try with minimal guidance
  (Assess: test with someone unfamiliar with the skill)
```

---

## Interview Guidelines

- Ask 2-3 questions per round, not more. Avoid overwhelming the user.
- Generate hypothetical examples when the user struggles to articulate needs. ("Would it work something like: you say 'review this PR' and it outputs a markdown summary?")
- Do not skip rounds — each round catches different classes of requirements.
- Do not proceed past Round 6 without explicit user confirmation of the summary.
- If the user gives vague answers, ask for a concrete example: "Can you walk me through a specific time you'd use this?"
