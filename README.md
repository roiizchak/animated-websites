# Animated Websites

Transform product videos into premium, scroll-driven animated websites. Provide a video file and get a single-page HTML/CSS/JS site with canvas-based frame rendering, GSAP + ScrollTrigger animations, and Lenis smooth scrolling.

## How It Works

1. **Analyze** — FFprobe reads video metadata (resolution, duration, fps)
2. **Extract** — FFmpeg extracts frames as WebP images
3. **Build** — Scaffold a single-page site with canvas renderer, scroll-linked animations, and responsive design
4. **Test** — Serve locally and verify smooth playback

## Tech Stack

- **Canvas frame rendering** — video frames painted to canvas synced with scroll position
- **GSAP + ScrollTrigger** — animation engine for scroll-linked effects
- **Lenis** — smooth scroll behavior
- **FFmpeg / FFprobe** — video analysis and frame extraction
- **Vanilla HTML/CSS/JS** — no bundler, no framework

## Getting Started

### Prerequisites

- [FFmpeg](https://ffmpeg.org/download.html) installed and available in your PATH (or place `ffmpeg.exe` and `ffprobe.exe` in `scripts/`)
- A local HTTP server (canvas requires HTTP, not `file://`)

### Run a project locally

```bash
cd outputs/{project-name}
npx serve .
```

## Project Structure

```
├── CLAUDE.md              # Claude Code context and instructions
├── .claude/               # Skills, commands, and settings
├── context/               # Project context templates
├── outputs/               # Completed website projects
│   └── {project-name}/
│       ├── index.html
│       ├── css/style.css
│       ├── js/app.js
│       └── frames/        # Extracted WebP frames
├── plans/                 # Implementation plans
└── scripts/               # FFmpeg/FFprobe (not committed — install separately)
```

## License

MIT
