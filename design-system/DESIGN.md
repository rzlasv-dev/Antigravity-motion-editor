# Personal Motion Design System

## Aesthetic DNA
- **Dark Canvas:** Deep charcoal/midnight canvas (`#090B10` / `#121622`) with a subtle animated architectural grid and radial spotlight — never flat `#000000`.
- **Anti-PPT Rule:** Never place static centered text on a static slide. Every beat (2–4 seconds max) must have continuous camera drift (`CameraRig`), staggered object entrance, and an explicit transition (`whip-pan`, `zoom-cut`, `slide-morph`, or `sketch-wipe`).
- **2D Hand-Drawn Objects (Anti-Emoji Rule):** Visual concepts are custom 2D hand-drawn/sketch SVGs built with `roughjs` + SVG stroke draw-on + subtle 4-frame deterministic line boil. Never use Unicode emojis (`🚚`, `🚀`, `💡`) as scene props.
- **Kinetic Subtitles:** Short phrase windows inside the 9:16 safe zone. Words wrapped in `**asterisks**` in `script.md` pop in scale, switch to `accentHighlight` (`#A3E635`), and receive a hand-drawn sketch underline.
- **Sound Design:** Every beat transition plays a subtle `whoosh.wav` or `scribble.wav`; every emphasized keyword can trigger a soft `pop.wav`.
- **Voice-Over Default:** Relaxed Indonesian male voice (`id-ID-ArdiNeural`, rate `-4%`, pitch `-2Hz`) via free `edge-tts`.
