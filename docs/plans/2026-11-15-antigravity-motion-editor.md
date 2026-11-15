# Antigravity Motion Editor Implementation Plan

> **For Antigravity:** REQUIRED WORKFLOW: Use `.agent/skills/single-flow-task-execution/SKILL.md` to execute this plan in single-flow mode.

**Goal:** Build a complete Antigravity-powered AI Script Editor + Remotion 9:16 motion graphics repository featuring a dark aesthetic, human-editable `script.md` gate, relaxed male Indonesian Edge-TTS (`id-ID-ArdiNeural`), kinetic keyword captions, frequent dynamic transitions, and hand-drawn 2D sketch SVG objects.

**Architecture:** Three-stage pipeline orchestrated via Antigravity customizations (`AGENTS.md`, `.agents/rules/`, `.agents/skills/`): Stage 1 drafts a human-editable `script.md` and pauses for human review; Stage 2 parses `script.md`, generates `voiceover.mp3` + `WordBoundary` `timeline.json` via `edge-tts`, and uses local procedural WAV micro-SFX; Stage 3 renders a deterministic Remotion 9:16 composition driven by `timeline.json` with `CameraRig`, `SceneTransition`, `KineticSubtitle`, and `roughjs`-powered 2D sketch objects.

**Tech Stack:** Antigravity Customizations (Rules & Skills), Python 3.12 (`edge-tts`, `unittest`), Node.js 26 + TypeScript, Remotion 4, Zod, `roughjs`.

---

### Task 1: Design System & Antigravity Customizations

**Files:**
- Create: `design-system/tokens.json`
- Create: `design-system/DESIGN.md`
- Create: `AGENTS.md`
- Create: `.agents/rules/editor-guardrails.md`
- Create: `.agents/skills/script-editor/SKILL.md`
- Create: `.agents/skills/motion-editor/SKILL.md`

**Step 1:** Create `design-system/tokens.json` with dark palette, safe-zone dimensions (`1080x1920`, `30fps`), typography, spring presets, and relaxed male default voice (`id-ID-ArdiNeural`, `rate: "-4%"`, `pitch: "-2Hz"`).
**Step 2:** Create `design-system/DESIGN.md`, `AGENTS.md`, `.agents/rules/editor-guardrails.md`, and both skills (`script-editor`, `motion-editor`) encoding the human-edit gate, anti-PPT pacing (2–4s beats), anti-emoji rule, and deterministic Remotion patterns.
**Step 3:** Verify JSON validity of `design-system/tokens.json` and commit.

---

### Task 2: Script Parser & Validator (`scripts/parse_script.py`)

**Files:**
- Create: `scripts/parse_script.py`
- Test: `tests/test_parse_script.py`

**Step 1:** Write failing unit tests in `tests/test_parse_script.py` covering frontmatter parsing, beat metadata (`object`, `transition`, `camera`), `**keyword**` extraction into clean TTS text + emphasis tokens, and validation errors for missing beats or empty spoken lines.
**Step 2:** Run `python -m unittest tests/test_parse_script.py -v` and confirm FAIL (`ModuleNotFoundError`).
**Step 3:** Implement `scripts/parse_script.py` with clean dataclasses, validation, and JSON serialization.
**Step 4:** Run `python -m unittest tests/test_parse_script.py -v` and confirm PASS.
**Step 5:** Commit `scripts/parse_script.py` and `tests/test_parse_script.py`.

---

### Task 3: Edge-TTS Audio/Timeline Generator & Procedural Micro-SFX

**Files:**
- Create: `scripts/generate_audio.py`
- Create: `scripts/generate_sfx.py`
- Test: `tests/test_generate_audio.py`

**Step 1:** Write failing tests in `tests/test_generate_audio.py` covering beat-to-word alignment, `emphasis` word matching, fail-loudly behavior when `WordBoundary` events are empty, and procedural WAV SFX file generation (`whoosh.wav`, `pop.wav`, `scribble.wav`).
**Step 2:** Run `python -m unittest tests/test_generate_audio.py -v` and confirm FAIL.
**Step 3:** Implement `scripts/generate_audio.py` (using `edge_tts.Communicate(..., boundary="WordBoundary")`) and `scripts/generate_sfx.py` (pure Python `wave`/`struct`/`math` synthesizing subtle whoosh, pop, and scribble SFX into `public/sfx/`).
**Step 4:** Run `python -m unittest tests/test_generate_audio.py -v` and verify `public/sfx/` generation.
**Step 5:** Commit.

---

### Task 4: Remotion Project Scaffold, Typed Tokens & Timeline Engine

**Files:**
- Create: `.gitignore`
- Create: `package.json`
- Create: `tsconfig.json`
- Create: `remotion.config.ts`
- Create: `src/design-system/tokens.ts`
- Create: `src/engine/timeline.ts`
- Test: `tests/timeline.test.mjs`

**Step 1:** Initialize `package.json` with `remotion`, `@remotion/cli`, `@remotion/media`, `react`, `react-dom`, `roughjs`, `zod`, `typescript`, `@types/react`, `@types/react-dom`. Install dependencies via `npm install`.
**Step 2:** Write failing Node test `tests/timeline.test.mjs` for Zod timeline validation and millisecond-to-frame / beat-window helpers.
**Step 3:** Implement `src/design-system/tokens.ts` and `src/engine/timeline.ts`.
**Step 4:** Run `node --test tests/timeline.test.mjs` and `npx tsc --noEmit` and confirm PASS.
**Step 5:** Commit.

---

### Task 5: Core Motion Engine (`DarkBackdrop`, `CameraRig`, `SceneTransition`, `KineticSubtitle`)

**Files:**
- Create: `src/engine/DarkBackdrop.tsx`
- Create: `src/engine/CameraRig.tsx`
- Create: `src/engine/SceneTransition.tsx`
- Create: `src/engine/KineticSubtitle.tsx`

**Step 1:** Implement `DarkBackdrop.tsx` (textured dark grid, moving subtle spotlight, vignette).
**Step 2:** Implement `CameraRig.tsx` (continuous pan, zoom, subtle drift per beat using `spring()` and `interpolate()`).
**Step 3:** Implement `SceneTransition.tsx` (`whip-pan`, `zoom-cut`, `slide-morph`, `sketch-wipe`).
**Step 4:** Implement `KineticSubtitle.tsx` (active phrase windowing, word-level emphasis pop, sketch underline on `**keywords**`, 9:16 safe-zone placement).
**Step 5:** Run `npx tsc --noEmit` and commit.

---

### Task 6: 2D Hand-Drawn Sketch System (`SketchCanvas` & Objects)

**Files:**
- Create: `src/sketch/SketchCanvas.tsx`
- Create: `src/sketch/objects/SketchTruck.tsx`
- Create: `src/sketch/objects/SketchBrain.tsx`
- Create: `src/sketch/objects/SketchRocket.tsx`
- Create: `src/sketch/objects/SketchChart.tsx`
- Create: `src/sketch/objects/SketchGear.tsx`
- Create: `src/sketch/objects/SketchIdeaBulb.tsx`
- Create: `src/sketch/objects/index.tsx`

**Step 1:** Implement `SketchCanvas.tsx` using `roughjs` generator paths + deterministic seeded jitter (`random(seed)`) for authentic 2D hand-drawn *line boil* + `strokeDashoffset` draw-on entrance animation.
**Step 2:** Build modular, multi-part animated 2D sketch SVG objects (including `SketchTruck` as requested, plus `SketchBrain`, `SketchRocket`, `SketchChart`, `SketchGear`, `SketchIdeaBulb`) with object registry lookup and crisp fallback sketch card.
**Step 3:** Run `npx tsc --noEmit` and commit.

---

### Task 7: Root Composition, Demo Project & End-to-End Verification

**Files:**
- Create: `src/compositions/ReelFromTimeline.tsx`
- Create: `src/Root.tsx`
- Create: `src/index.ts`
- Create: `projects/demo-01/raw-idea.md`
- Create: `projects/demo-01/script.md`
- Create: `README.md`

**Step 1:** Implement `ReelFromTimeline.tsx` combining `DarkBackdrop`, `CameraRig`, `SceneTransition`, `SketchObjectRegistry`, `KineticSubtitle`, `voiceover.mp3`, and local micro-SFX (`whoosh.wav`, `pop.wav`, `scribble.wav`).
**Step 2:** Wire `src/Root.tsx` and `src/index.ts` with `calculateMetadata` so Remotion automatically matches composition duration to `timeline.json`.
**Step 3:** Create `projects/demo-01/raw-idea.md` and `projects/demo-01/script.md`, run `scripts/generate_sfx.py`, run `scripts/generate_audio.py projects/demo-01/script.md`, verify `timeline.json` + `voiceover.mp3`, run all Python & Node tests, `npx tsc --noEmit`, and render a verification frame & short/full MP4 with `npx remotion render`!
**Step 4:** Commit and review everything.
