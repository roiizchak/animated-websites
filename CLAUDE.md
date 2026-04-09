# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## What This Is

This workspace builds **premium scroll-driven animated websites from video files**. The user provides a product video (MP4, MOV, etc.) and this workspace transforms it into a single-page HTML/CSS/JS website with canvas-based frame rendering, GSAP + ScrollTrigger animations, and Lenis smooth scrolling.

**This file (CLAUDE.md) is the foundation.** It is automatically loaded at the start of every session. Keep it current — it is the single source of truth for how Claude should understand and operate within this workspace.

Run `/prime` at the start of every session to load full context from CLAUDE.md and `context/` files.

---

## The Pipeline

Every project follows the same core sequence:

1. **Input** — User provides a video file and optionally a theme, brand name, text content, and color preferences
2. **Analyze** — FFprobe reads resolution, duration, frame rate, and total frame count to determine extraction parameters
3. **Extract** — FFmpeg extracts frames as WebP images (150–300 target frames depending on video length)
4. **Scaffold** — Create project directory under `outputs/{project-name}/` with `index.html`, `css/style.css`, `js/app.js`, and `frames/`
5. **Build** — Construct the website following the `video-to-website` skill (canvas renderer, scroll-to-frame binding, section animations, hero reveal, marquee, dark overlay, counter animations) and `frontend-design` skill (typography, color, spatial composition)
6. **Test** — Serve locally and verify: smooth scroll, frame playback, animation variety, staggered reveals, responsive behavior

The `video-to-website` skill in `.claude/skills/video-to-website/SKILL.md` contains the full technical specification for steps 2–6. Read it before building any site.

---

## The WAT Framework

This workspace runs on the **WAT framework** — Workflows, Agents, Tools. WAT separates concerns so that probabilistic AI handles reasoning while deterministic code handles execution. That separation is what makes the system reliable.

### The Architecture

**Layer 1: Workflows (The Instructions)**

- Documented procedures that define what to do, which tools to use, expected outputs, and how to handle edge cases
- In this workspace: skills in `.claude/skills/` (`video-to-website`, `frontend-design`), plans in `plans/`, and slash commands in `.claude/commands/`
- Written in plain language — the same way you'd brief someone on your team

**Layer 2: Agents (The Decision-Maker)**

- This is Claude's role. Responsible for intelligent coordination.
- Read the relevant skill or plan, run tools in the correct sequence, handle failures gracefully, and ask clarifying questions when needed
- Connect intent to execution without trying to do everything directly
- In this workspace: Claude orchestrates the pipeline — analyze the video, extract frames, build the site, iterate on design

**Layer 3: Tools (The Execution)**

- Deterministic scripts and services that do the actual work
- In this workspace: `scripts/ffmpeg.exe` and `scripts/ffprobe.exe` for video processing, CDN libraries (GSAP, Lenis) for animation and scrolling, vanilla HTML/CSS/JS for the output
- These are consistent, testable, and fast — no AI guesswork in execution

**Why this matters:** When AI tries to handle every step directly, accuracy drops fast. If each step is 90% accurate, you're down to 59% success after just five steps. By offloading execution to deterministic scripts, Claude stays focused on orchestration and design decisions — where it excels.

### How to Operate

**1. Look for existing tools first**
Before building anything new, check what already exists. Only create new scripts or patterns when nothing existing can be adapted.

- Check `scripts/` for existing tools (FFmpeg, FFprobe are already there)
- Read the `video-to-website` skill for established patterns and code templates
- Review `outputs/` for prior project examples (e.g., `outputs/oster-master-series/`)
- Search `reference/` for templates and reusable patterns

**2. Learn and adapt when things fail**
When you hit an error:

- Read the full error message and trace
- Fix the script or approach and retest (if it uses paid API calls or credits, check with the user before running again)
- Document what you learned in the relevant skill, CLAUDE.md, or `context/current-data.md`
- Example: FFmpeg extraction fails on a codec, so you investigate, find the right flags, update the extraction command, verify it works, then update the `video-to-website` skill so this never happens again

**3. Keep workflows current**
Skills and documentation should evolve as you learn. When you find better methods, discover constraints, or encounter recurring issues, update the relevant files. That said, don't create or overwrite skills without asking unless explicitly told to. These are instructions that need to be preserved and refined, not tossed after one use.

### WAT Layer Mapping

| WAT Layer | Role | This Workspace |
| ----------- | ------ | ---------------- |
| **Workflows** (instructions) | Documented procedures that define what to do and how | `video-to-website` and `frontend-design` skills, `plans/`, slash commands |
| **Agents** (decision-maker) | Intelligent coordination — read instructions, choose tools, handle failures | Claude orchestrating the pipeline: analyze video, extract frames, build site, iterate |
| **Tools** (execution) | Deterministic scripts and services that do the actual work | `scripts/ffmpeg.exe` + `scripts/ffprobe.exe`, CDN libraries (GSAP, Lenis), vanilla HTML/CSS/JS |

### The Self-Improvement Loop

Every failure is a chance to make the system stronger. The full loop is documented in the **Continuous Improvement** section below — identify what broke, fix it, verify the fix, update documentation, move on. The goal: each problem is encountered at most once.

---

## Technical Stack

### FFmpeg / FFprobe

Pre-installed in `scripts/` directory. Do NOT reinstall or download separately.

```
scripts/ffmpeg.exe    — video frame extraction
scripts/ffprobe.exe   — video analysis (resolution, duration, fps, frame count)
```

Typical commands:

```bash
# Analyze video
scripts/ffprobe -v error -select_streams v:0 -show_entries stream=width,height,duration,r_frame_rate,nb_frames -of csv=p=0 "<VIDEO_PATH>"

# Extract frames
scripts/ffmpeg -i "<VIDEO_PATH>" -vf "fps=<FPS>,scale=<WIDTH>:-1" -c:v libwebp -quality 80 "outputs/<project>/frames/frame_%04d.webp"
```

### CDN Libraries (loaded in HTML, this exact order)

```html
<script src="https://cdn.jsdelivr.net/npm/lenis@1/dist/lenis.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/ScrollTrigger.min.js"></script>
<script src="js/app.js"></script>
```

- **Lenis @1** — smooth scroll behavior
- **GSAP @3 + ScrollTrigger** — animation engine and scroll-linked triggers

### Output Structure

Each project lives in its own directory under `outputs/`:

```text
outputs/{project-name}/
  index.html              # Single page, all sections
  css/style.css           # Custom styles, CSS variables, responsive
  js/app.js               # Lenis + GSAP + canvas renderer + animations
  frames/frame_0001.webp  # Extracted video frames (WebP, quality 80)
  ...
  frames/frame_NNNN.webp
```

**No bundler. No framework.** Vanilla HTML/CSS/JS + CDN libraries + Google Fonts.

### Local Testing

Serve any project directory via HTTP (canvas frames require HTTP, not `file://`):

```bash
cd outputs/{project-name}
npx serve .
# or: python -m http.server 8000
```

---

## Workspace Structure

```text
.
├── CLAUDE.md                    # This file — core context, always loaded
├── .claude/
│   ├── commands/                # Slash commands
│   │   └── prime.md             # /prime — session initialization
│   └── skills/                  # Contextual workflow guides
│       ├── video-to-website/    # Core skill: video-to-animated-website pipeline
│       ├── frontend-design/     # Design methodology for distinctive interfaces
│       ├── skill-creator/       # Toolkit for creating new skills
│       └── mcp-integration/     # MCP server integration patterns
├── context/                     # User/project context (read by /prime)
│   ├── business-info.md         # Organization/project overview
│   ├── personal-info.md         # User role and responsibilities
│   ├── strategy.md              # Goals and priorities
│   └── current-data.md          # Metrics, recent changes, known issues
├── plans/                       # Implementation plans (/create-plan output)
├── outputs/                     # Completed website projects
│   └── oster-master-series/     # Example: Oster blender landing page
├── reference/                   # Templates and reusable patterns
└── scripts/                     # ffmpeg.exe, ffprobe.exe
```

---

## Commands

### /prime

**Purpose:** Initialize a new session with full context awareness.

Run this at the start of every session. Claude will:

1. Read CLAUDE.md and context files
2. Summarize understanding of the user, workspace, and goals
3. Confirm readiness to assist

---

## Skills

Skills are project-level workflow documents in `.claude/skills/` that guide Claude's behavior for specific tasks. They are automatically invoked when the user's request matches the skill's domain.

### frontend-design

**Purpose:** Design methodology for building distinctive, production-grade web interfaces that avoid generic AI aesthetics.

**When it activates:** Automatically referenced when building web components, pages, or full applications. Also invoked by the `video-to-website` skill for styling guidance.

**What it provides:**

- Pre-coding design thinking (purpose, tone, differentiation)
- Typography, color, motion, and spatial composition guidelines
- Scroll-driven website rules (hero sizing, animation choreography, layout variety)
- Anti-patterns to avoid (generic fonts, glassmorphism cards, centered-everything layouts)

**No slash command** — this skill operates as a reference methodology, not a standalone command.

### video-to-website

**Purpose:** Transform a video file into a premium, scroll-driven animated website with canvas-based frame rendering and sophisticated animation choreography.

**When it activates:** When the user asks to convert a video into a website or build a scroll-driven animated page from video content.

**What it produces:** A complete single-page HTML/CSS/JS website featuring:

- Canvas frame rendering synced to scroll position
- GSAP + ScrollTrigger animations (7+ animation types)
- Lenis smooth scrolling
- Circle-wipe hero reveal, dark overlays, counter animations, marquee text
- Responsive design with mobile optimization

**Dependencies:**

- **FFmpeg / FFprobe** — video frame extraction (`scripts/`)
- **GSAP + ScrollTrigger** — animation (CDN)
- **Lenis** — smooth scroll (CDN)
- **frontend-design skill** — styling and design direction

**No slash command** — invoked contextually when the task matches.

### skill-creator

**Purpose:** Toolkit for creating new Claude Code skills with structured validation and packaging.

**When it activates:** When the user asks to create, initialize, or package a new skill.

### mcp-integration

**Purpose:** Reference guide for connecting MCP (Model Context Protocol) servers to Claude Code.

**When it activates:** When the user needs to configure or troubleshoot MCP server connections.

---

## Agent Teams

When the user asks to create a team of agents or run agents in parallel, follow this protocol:

1. **Analyze** — Break the request into independent subtasks. Identify what each needs (research, code, review) and which can run in parallel.
2. **Select agents** — Choose from available agent types. For animated website projects, the typical team is:
   - `frontend-developer` — build the HTML/CSS/JS
   - `code-engineer` — canvas renderer, GSAP animation logic
   - `senior-code-reviewer` — review final output for quality and skill compliance
3. **Launch in parallel** — Use multiple Agent tool calls in a single message for independent subtasks. Pass each agent a self-contained prompt with all context it needs.
4. **Coordinate** — Synthesize results, merge code, resolve conflicts. Present a unified summary.
5. **Iterate** — Resume specific agents for follow-up, launch additional agents if gaps are found.

For the full list of available agent types, refer to `C:\Claude\CLAUDE.md`.

---

## Session Workflow

1. **Start**: Run `/prime` to load context
2. **Work**: Use commands or direct Claude with tasks
3. **Maintain**: Claude updates CLAUDE.md and context/ as the workspace evolves

---

## Continuous Improvement (WAT Self-Improvement Loop)

Every failure is a chance to make the system stronger:

1. **Identify what broke** — read the full error, understand the root cause.
2. **Fix the tool/script/approach** — resolve the error, correct the output.
3. **Verify the fix works** — confirm it actually solved the problem. Never assume success.
4. **Update the relevant documentation** — update `context/current-data.md`, flag for MEMORY.md, or add a warning to the relevant CLAUDE.md section.
5. **Move on with a more robust system** — if a validation step would have caught this, add it. If a new gotcha emerged, document it.

The goal: each problem is encountered at most once.

---

## When Things Go Wrong

When an operation fails — tool error, validation failure, unexpected response:

1. **Read the full error.** Parse the message and context before attempting a fix.
2. **Diagnose before retrying.** Is it transient (retry), structural (fix approach), or known (check MEMORY.md)?
3. **Fix and verify.** Apply the fix, then confirm it worked. Never assume success.
4. **Document the lesson.** If this reveals a new gotcha or constraint, capture it so future sessions avoid repeating it.
5. **Check for collateral damage.** Verify the fix didn't silently break other things.

**Cost-aware retries:** Some operations trigger real costs (API calls, cloud services, paid tools). Check with the user before retrying paid operations. Read-only and local tools can be retried freely.

---

## Critical Instruction: Maintain This File

**Whenever Claude makes changes to the workspace, Claude MUST consider whether CLAUDE.md needs updating.**

After any change — adding commands, scripts, workflows, or modifying structure — ask:

1. Does this change add new functionality users need to know about?
2. Does it modify the workspace structure documented above?
3. Should a new command be listed?
4. Does context/ need new files to capture this?
5. Did you discover a constraint, gotcha, or better method that future sessions need to know?
6. Should a troubleshooting entry be added or updated?

If yes to any, update the relevant sections. This file must always reflect the current state of the workspace so future sessions have accurate context.

---

## Operating Principles (Summary)

- **Orchestrate, don't do everything directly** — use tools, scripts, agent teams, and existing resources
- **Reuse before creating** — search skills, scripts, and prior outputs before building from scratch
- **Verify after modifying** — never assume an update succeeded; confirm with a fresh read
- **Learn from failures** — capture gotchas, constraints, and better methods so they stick
- **Keep this file current** — it is the single source of truth for future sessions

## Context Awareness

Your contents window will be automatically compacted as it approaches its limits, allowing you to continue working indefinitely from where you left off. Therefore, do not stop tasks early due to token budget concerns. As you approach your token budget limits, save your current progress and state it to memory before the contest window refresh. Always be as persistent in tournaments as possible and complete tasks fully, even if the end of the budget is approaching. Never artificially stop any tasks early, regardless of the contest remaining.

### Key References

- **Agent Teams**: `@references/agent-teams-guide.md` -- master guide for building agent teams vs sub-agents. Covers architecture, team sizing, task design, display modes, hooks, prompts, limitations, and use case templates. Consult before creating any agent team.
