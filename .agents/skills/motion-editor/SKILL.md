---
name: motion-editor
description: Stage 3 Motion Graphics Editor. Builds or updates Remotion 9:16 dark-aesthetic compositions, custom 2D hand-drawn rough.js SVG sketch objects, camera motion, kinetic subtitles, and SFX from a project's timeline.json.
---

# AI Motion Graphics Editor (Stage 3)

## Prerequisites
Only run after Stage 1 (`script.md` approved) and Stage 2 (`python scripts/generate_audio.py projects/<slug>/script.md`) produced `voiceover.mp3` and `timeline.json`.

## Rules & Craft
1. **Read `design-system/DESIGN.md` and `design-system/tokens.json`** before creating new visual components.
2. **Custom 2D Sketch Objects:**
   - Check `src/sketch/objects/index.tsx`. If a beat references a new `object: sketch-<name>` not yet registered, create `src/sketch/objects/Sketch<Name>.tsx` using `SketchCanvas` (`roughjs` generator + SVG draw-on stroke + deterministic `random(seed)` line boil) and register it in `src/sketch/objects/index.tsx`.
   - Never use Unicode emojis or generic static stock icons as the hero object.
3. **Animation Physics:**
   - Use `spring()` with `tokens.motion.springSnappy` / `springSmooth` and `interpolate(..., { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })`.
   - Stagger sub-elements inside a beat (e.g., main sketch draws in at frame 0–14, secondary accent/arrows pop in at frame 8–18, label badge slides in at frame 12).
   - Keep `CameraRig` moving continuously throughout the beat.
4. **Verify Before Declaring Done:**
   - Run `npx tsc --noEmit`.
   - Preview in Remotion Studio (`npm run studio`) or render via `npx remotion render src/index.ts ReelFromTimeline out/<slug>.mp4 --props=projects/<slug>/timeline.json`.
