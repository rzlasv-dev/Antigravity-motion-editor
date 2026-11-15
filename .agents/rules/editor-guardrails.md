---
trigger: always_on
---

# Editor Guardrails

1. **Human-Edit Gate First:** Never run `scripts/generate_audio.py` or `remotion render` right after drafting a new script. Always show `script.md` to the user first so they can humanize and edit the copy.
2. **No Static PPT Slides:** Every beat must specify a `camera` move (`zoom-in`, `zoom-out`, `pan-left`, `pan-right`, `drift`) and a `transition` (`whip-pan`, `zoom-cut`, `slide-morph`, `sketch-wipe`). Keep beats punchy (around 2–4 seconds of speech).
3. **No Unicode Emojis as Visual Objects:** Never render emojis inside Remotion scene objects. Always use `src/sketch/SketchCanvas.tsx` and 2D vector sketch components under `src/sketch/objects/`.
4. **Strict Determinism in Remotion:** Never call `Math.random()` inside React render functions. Always use Remotion's `random(seed)` with a string seed so line boil and roughjs drawings never flicker unpredictably across frames.
5. **No Unrequested Cloud Paid APIs:** Keep TTS on free `edge-tts` (`id-ID-ArdiNeural` default) unless the user explicitly asks to switch engines.
