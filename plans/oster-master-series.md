# Oster Master Series Blender — Premium Scroll-Driven Landing Page

## Context

You dropped in a video (`reference/blander/blander video.mp4`) of an **Oster Master Series blender** — brushed stainless steel base, glass pitcher, shot on a **pure black background**. The video is 5 seconds, 1284x716, 24fps, 121 frames. You also have two reference JPEGs (empty blender + blender with fruit).

**Goal:** Build a one-page product landing page that feels like a premium Apple/Dyson product showcase — modern, professional, smooth animations, dark mode, with the black background blending seamlessly into the video imagery.

**Layout:** Split-screen design — **product video occupies the right two-thirds** of the viewport, **all text is left-aligned** in the left third. This creates a clean reading rail on the left with the blender as a persistent visual anchor on the right.

**Approach:** Use the workspace's `video-to-website` skill methodology — extract video frames, render them on a scroll-driven canvas with GSAP + Lenis, and layer animated text sections over the product. The canvas `drawFrame` function offsets the image rightward so the blender sits in the right 2/3, with the left 1/3 remaining pure black for text.

---

## Output Location

```
outputs/oster-master-series/
  index.html
  css/style.css
  js/app.js
  frames/frame_0001.webp ... frame_0121.webp
```

No bundler. Vanilla HTML/CSS/JS + CDN libraries (Lenis, GSAP, ScrollTrigger).

---

## Step 1: Extract Frames

```bash
scripts/ffmpeg -i "reference/blander/blander video.mp4" \
  -vf "fps=24,scale=1284:-1" -c:v libwebp -quality 80 \
  "outputs/oster-master-series/frames/frame_%04d.webp"
```

- 121 frames at native 24fps (short video, use all frames)
- WebP format, quality 80
- Verify: `ls frames/ | wc -l` should return 121

---

## Step 2: Build index.html

### Structure (in order):
1. **Loader** — full-screen black, "OSTER" brand text, gold progress bar, percentage counter
2. **Fixed header** — logo left, nav links right, blur backdrop on scroll
3. **Hero** (100vh) — "Blend Without Limits" word-split heading, "MASTER SERIES" label, tagline, scroll indicator
4. **Canvas** — fixed, full viewport, renders video frames synced to scroll
5. **Dark overlay** — fixed, controlled via JS for stats section
6. **Marquee** — "MASTER SERIES — PROFESSIONAL BLENDING" at 14vw, ghostly atmospheric text
7. **Scroll container** (900vh) — 5 content sections with different animations

### Section Content:

All text sections are **left-aligned** (left ~35% of viewport). The product video fills the right two-thirds.

| # | Label | Heading | Animation | Scroll Range |
|---|-------|---------|-----------|-------------|
| 1 | 001 / POWER | 900 Watts of Crushing Force | `slide-left` | 22-36% |
| 2 | 002 / PRECISION | Five Speeds. Total Control. | `fade-up` | 37-51% |
| 3 | 003 / CRAFT | Brushed Steel. Built to Last. | `clip-reveal` | 52-66% |
| 4 | Stats | 900W / 48oz / 5 speeds / 10yr warranty | `stagger-up` | 67-80% |
| 5 | CTA | Elevate Your Kitchen + Shop Now $79.99 | `scale-up` | 82-98% |

- **All 5 sections left-aligned** — consistent reading rail
- **5 different animation types**, never repeated consecutively
- Stats section gets dark overlay (0.90 opacity) + counter animations — stats displayed as a vertical stack on the left rather than a wide centered grid
- CTA section has `data-persist="true"` — stays visible at page bottom

---

## Step 3: Build css/style.css

### Fonts
- **Display:** Playfair Display 700-800 (refined serif — conveys craftsmanship)
- **Body:** DM Sans 400-600 (clean, readable, not generic)

### Color Palette (all dark mode)
| Variable | Value | Use |
|----------|-------|-----|
| `--bg-dark` | `#000000` | Page bg, matches video frames |
| `--text-primary` | `#f0ede8` | Headings, hero |
| `--text-secondary` | `#a8a49e` | Body text |
| `--text-tertiary` | `#6b6660` | Labels, section numbers |
| `--accent-gold` | `#c9a96e` | CTAs, stat numbers, loader bar |

### Layout: Left Text / Right Product Split
- **Text zone:** left ~35% of viewport (`padding-right: 60vw`)
- **Canvas drawing:** image offset rightward so blender occupies right 2/3
- The left 1/3 of canvas is pure black fill — seamless with page background
- Sections: `position: absolute`, placed at midpoint of enter/leave range
- Hero: 12rem heading (5rem mobile), 0.92 line-height, left-aligned
- Stats: vertical 2x2 or stacked layout in the left zone (not wide centered grid)
- No glassmorphism, no cards — text directly on background
- Responsive: on mobile (<768px), canvas goes full-width behind text with dark overlay for readability

---

## Step 4: Build js/app.js

### Architecture (all from the video-to-website skill):

1. **Lenis smooth scroll** — duration 1.2, connected to ScrollTrigger
2. **Two-phase preloader** — load first 10 frames fast, then remaining 111 in background
3. **Canvas renderer** — `IMAGE_SCALE: 0.85`, `devicePixelRatio` scaling, bg fill black. **Key change:** `drawFrame` offsets image rightward (`dx = (cw - dw) / 2 + cw * 0.17`) so the blender sits in the right 2/3 of the viewport. Left 1/3 is pure black fill — seamless with page bg.
4. **Scroll-to-frame binding** — `FRAME_SPEED: 2.0`, video completes at ~50% scroll
5. **Section animations** — 5 types via switch statement, staggered child reveals (label > heading > body > CTA)
6. **Counter animations** — stats count from 0 to target values
7. **Marquee** — `xPercent: -25` scrubbed to scroll, fades in/out between 25-75%
8. **Dark overlay** — enters 67%, exits 80%, peak 0.90 opacity
9. **Circle-wipe hero reveal** — hero fades, canvas reveals via expanding `clip-path: circle()`

---

## Step 5: Test

Serve with `npx serve .` or `python -m http.server`, then verify:
- Loader with gold progress bar, disappears after preload
- Hero word stagger animation
- Circle-wipe canvas reveal on scroll
- Smooth frame playback synced to scroll (completes ~50%)
- 5 sections with 5 different animation types
- Staggered reveals (label > heading > body)
- Marquee slides horizontally
- Dark overlay around stats, numbers count up from 0
- CTA persists at bottom
- Responsive on mobile

---

## Key Files Referenced
- [video-to-website/SKILL.md](.claude/skills/video-to-website/SKILL.md) — complete JS patterns to follow
- [frontend-design/SKILL.md](.claude/skills/frontend-design/SKILL.md) — design methodology
- ffmpeg/ffprobe: `C:/Creative Cloner AI Agent/tools/`
