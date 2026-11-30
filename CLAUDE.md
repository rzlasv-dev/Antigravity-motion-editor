# Claude Code Guide

@AGENTS.md

## Modes in this repo

1. **Script mode (idea → narrated motion reel)** — follow AGENTS.md and the skills in `.agents/skills/script-editor` and `.agents/skills/motion-editor` (read those SKILL.md files; they apply to Claude Code too).
2. **Clip mode (YouTube link → short clips)** — use the `youtube-clipper` skill in `.claude/skills/youtube-clipper/SKILL.md`. It has its own human review gate at stage C3 (`clips.md`): show the clip list and STOP before cutting.

## Setup (once)
```bash
npm install
pip install -r requirements.txt
# plus FFmpeg on PATH (ffmpeg -version)
```

## Verify
`npm test` (Python unittest + node --test + tsc).
