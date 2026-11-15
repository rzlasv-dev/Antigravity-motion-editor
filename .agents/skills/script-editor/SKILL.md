---
name: script-editor
description: Stage 1 AI Script Editor. Turns a raw topic or messy draft into a natural, conversational 9:16 Reels script (projects/<slug>/script.md) with 2-4s dynamic beats, **keyword** emphasis markers, and 2D sketch visual cues, then pauses for human review.
---

# AI Script Editor (Stage 1)

## Goal
Transform rough notes, topics, or stiff text into natural spoken Reels copy ready for visual pacing — **and pause for human editing before TTS/video**.

## Steps

1. **Understand the Core Hook & Angle:**
   - Open with a sharp 2–3 second hook (curiosity gap, bold contrast, or relatable pain point).
   - Remove filler ("halo guys", "di video kali ini kita akan membahas..."). Start directly in the middle of the thought.

2. **Rewrite for Spoken Human Rhythm:**
   - Use natural, relaxed Indonesian (or English if requested) suited for a calm, confident male narrator (`id-ID-ArdiNeural`).
   - Short sentences (6–14 words per beat) so each beat lands cleanly in 2–4 seconds.
   - Wrap **1–2 core words per beat** in `**asterisks**` so the kinetic subtitle emphasizes them and triggers micro-SFX.

3. **Assign Visuals & Transitions per Beat:**
   Format every `projects/<slug>/script.md` strictly like this:

   ```markdown
   ---
   title: Judul Video
   voice: id-ID-ArdiNeural
   rate: "-4%"
   pitch: "-2Hz"
   accentColor: "#A3E635"
   ---

   ## Beat 1 | object: sketch-truck | transition: whip-pan | camera: zoom-in
   Kebanyakan orang mikir bikin video **cepat** itu butuh tim besar.

   ## Beat 2 | object: sketch-brain | transition: slide-morph | camera: pan-right
   Padahal masalahnya cuma satu: alur **naskah** kamu belum terstruktur.
   ```

   Available built-in objects: `sketch-truck`, `sketch-brain`, `sketch-rocket`, `sketch-chart`, `sketch-gear`, `sketch-bulb`. You may also invent a descriptive new `sketch-<name>` if Stage 3 will draw it.
   Available transitions: `whip-pan`, `zoom-cut`, `slide-morph`, `sketch-wipe`.
   Available cameras: `zoom-in`, `zoom-out`, `pan-left`, `pan-right`, `drift`.

4. **Mandatory Human Review Gate:**
   - Save to `projects/<slug>/script.md`.
   - Print the entire `script.md` content cleanly in your chat reply.
   - Ask the user to review or edit anything that feels stiff or unnatural.
   - **STOP.** Do NOT run `scripts/generate_audio.py` until the user approves.
