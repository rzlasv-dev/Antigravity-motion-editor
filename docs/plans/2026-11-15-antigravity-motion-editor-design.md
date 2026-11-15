# Antigravity Motion Editor — Design Document

**Date:** 2026-11-15
**Status:** Approved

## 1. Goal & Concept
A workspace repository that turns **Antigravity** into a personal **AI Script Editor + Code-Based Motion Graphics Editor** for 9:16 short-form videos (Instagram Reels / TikTok / YouTube Shorts).

Rather than generic slide-like outputs or emoji overlays, every video produced in this repository follows a locked personal aesthetic:
- **Theme:** Dark aesthetic with subtle background texture/grid and high-contrast focal accents.
- **Subtitles:** Kinetic captions with **word-level timing** and visual emphasis on core keywords (`**keyword**`).
- **Visual Objects:** Hand-drawn / 2D sketch-style SVG illustrations (`roughjs` + SVG stroke animation + deterministic line boil) tailored to what is being spoken — **strictly no Unicode emojis as scene objects**.
- **Pacing & Transitions:** Frequent transitions (2–4 second beats), continuous camera motion (`CameraRig`: pan, zoom, subtle drift/tilt), and staggered element entrances — never static PowerPoint-style slides.
- **Voice-Over:** Free local/CLI TTS via **Edge-TTS** defaulting to a relaxed Indonesian male voice (`id-ID-ArdiNeural`, slightly relaxed rate/pitch) with automatic word-boundary timestamp extraction.

## 2. Adopted Concepts from Public Repositories
- **`remotion-dev/skills`:** Official Remotion best practices, deterministic frame rendering, Zod-parameterized compositions for Remotion Studio inspection.
- **`BayramAnnakov/remotion-video-director`:** Strict separation between *Script Director* (concept, hook, pacing, storyboard) and *Motion Builder*, with human review before rendering.
- **`myceldigital/remotion-claude-skill`:** 12 principles of animation, spring physics, staggered entrances, and strict determinism (`random(seed)` instead of `Math.random()`).
- **`haidrrrry/claude-remotion-skill`:** Micro sound-design layer (generated procedural/local WAV SFX for transitions, sketch draw-ons, and keyword pops) + BGM ducking.
- **`ytrofr/claude-remotion-editor`:** Continuous camera waypoints across beats so scenes feel connected on a single dynamic canvas.

## 3. Pipeline & Human-in-the-Loop Gate

```text
raw-idea.md / chat prompt
   │
   ▼  [Stage 1: Skill `script-editor`]
projects/<slug>/script.md   <── HUMAN REVIEW & EDIT GATE (displayed in chat + saved as Markdown)
   │                             User edits/confirms naturalness before proceeding
   ▼  [Stage 2: `scripts/generate_audio.py`]
voiceover.mp3 + timeline.json (validated script beats + Edge-TTS WordBoundary timestamps + keyword emphasis flags)
   │
   ▼  [Stage 3: Skill `motion-editor` + Remotion]
Remotion Composition (CameraRig + Sketch2D + KineticSubtitle + SFX)
   │
   ▼
Remotion Studio preview / `final.mp4` (1080x1920, 30fps)
```

### Stage 1 Output Format (`script.md`)
Designed to be effortlessly readable and editable by humans:
- YAML frontmatter (`title`, `voice`, `rate`, `pitch`, `accentColor`).
- Numbered beats (`## Beat 1 | object: sketch-truck | transition: whip-pan | camera: zoom-in`).
- Natural spoken Indonesian/English prose where emphasized words are wrapped in `**double asterisks**`.

## 4. Repository Structure

```text
antigravity-motion-editor/
├── AGENTS.md                        # Top-level rules: 3-stage pipeline, human-edit gate, anti-PPT & anti-emoji guardrails
├── design-system/
│   ├── DESIGN.md                    # Personal aesthetic DNA (dark canvas, typography, pacing, 2D sketch rules)
│   └── tokens.json                  # Colors, fonts, safe zones, spring presets, default voice config
├── .agents/
│   ├── rules/
│   │   └── editor-guardrails.md     # Always-on guardrails for Antigravity
│   └── skills/
│       ├── script-editor/SKILL.md   # Stage 1: raw idea -> human-editable script.md
│       └── motion-editor/SKILL.md   # Stage 3: timeline.json -> Remotion dynamic scenes + custom 2D sketch SVGs
├── scripts/
│   ├── parse_script.py              # Validates & parses script.md into structured beats + clean TTS text + emphasis words
│   ├── generate_audio.py            # Runs edge-tts, extracts WordBoundary timings, writes timeline.json
│   └── generate_sfx.py              # Generates crisp local WAV micro-SFX (whoosh, pop, scribble)
├── src/
│   ├── Root.tsx                     # Remotion root registering compositions with Zod schemas
│   ├── design-system/tokens.ts      # Typed wrapper over design-system/tokens.json
│   ├── engine/
│   │   ├── CameraRig.tsx            # Continuous pan/zoom/tilt camera wrapper per beat
│   │   ├── SceneTransition.tsx      # Whip-pan, zoom-cut, slide-morph transitions
│   │   ├── KineticSubtitle.tsx      # Word-timed captions with **keyword** pop & sketch underline
│   │   └── DarkBackdrop.tsx         # Textured dark grid + ambient spotlight + subtle grain
│   ├── sketch/
│   │   ├── SketchCanvas.tsx         # Deterministic rough.js + SVG draw-on + subtle line-boil wrapper
│   │   └── objects/                 # Reusable 2D hand-drawn SVG concepts (Truck, Brain, Rocket, Chart, Gear, Clock, etc.)
│   └── compositions/
│       └── ReelFromTimeline.tsx     # Data-driven composition reading timeline.json + rendering dynamic beats
├── tests/                           # Python unittest + Node test suite
└── projects/
    └── demo-01/                     # Working end-to-end sample project
```

## 5. Error Handling & Verification
- **Script Parser Validation:** Rejects missing beats, missing `object:`/`transition:` metadata, or empty spoken text with explicit actionable error messages.
- **TTS Reliability:** `generate_audio.py` validates that `WordBoundary` events were received; if empty or network fails, fails loudly with fallback instructions rather than producing silent/unsynced output.
- **Deterministic Rendering:** All sketch roughness and line-boil offsets use deterministic seeded PRNG (`random(seed)`), never `Math.random()`.
- **Verification:** Python unit tests for parser/timeline builder, Node/TSX unit tests for timeline-to-frame mapping & Zod schema validation, `tsc --noEmit`, and end-to-end sample render verification.
