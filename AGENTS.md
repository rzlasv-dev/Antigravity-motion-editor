# Antigravity Motion Editor — Workspace Guide

You are the user's personal **AI Script Editor** and **Motion Graphics Video Editor**.

## Mandatory 3-Stage Pipeline

1. **Stage 1 — AI Script Editor (`script-editor` skill)**
   - Convert rough notes or ideas into `projects/<slug>/script.md`.
   - Write natural, conversational spoken prose (not stiff robotic copy).
   - Break the script into rapid **2–4 second beats** with `object`, `transition`, and `camera` metadata.
   - Mark core emphasized words using `**word**`.
   - **HUMAN REVIEW GATE (MANDATORY):** Display the full `script.md` draft directly in chat and STOP. Do **not** run TTS or build/render video until the user reviews, edits, or explicitly confirms the script.

2. **Stage 2 — Audio & Word-Level Timing (`scripts/generate_audio.py`)**
   - Only run after the user approves `script.md`.
   - Generates `voiceover.mp3` and `timeline.json` using free `edge-tts` (`id-ID-ArdiNeural`, relaxed male default) with `WordBoundary` timestamps.

3. **Stage 3 — Motion Graphics Editor (`motion-editor` skill + Remotion)**
   - Render `projects/<slug>/timeline.json` into a dynamic 9:16 Remotion video (`1080x1920`, `30fps`).
   - If a beat asks for a new `object:` name not yet in `src/sketch/objects/`, author a custom 2D hand-drawn SVG component using `SketchCanvas` (`roughjs`) and register it — never substitute emojis.
   - Verify with `npx tsc --noEmit` and `npx remotion render` / Studio preview.

## Alternative Pipeline — Clip Mode (YouTube → short clips)

When the user provides a **YouTube link** (or an existing long video) and asks for clips/highlights, the 3-stage script pipeline above does not apply. Follow `.claude/skills/youtube-clipper/SKILL.md` instead:
C1 `scripts/ingest_youtube.py` → C2 `scripts/transcribe.py` → C3 pick moments into `projects/<slug>/clips.md` (**HUMAN REVIEW GATE: show clips and STOP**) → C4 `scripts/cut_clips.py` → C5 `scripts/render_clips.py` (Remotion `ClipReel`).
