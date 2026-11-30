---
name: youtube-clipper
description: Turn a long YouTube video (podcast, interview, talk) into short 9:16 clips with kinetic subtitles. Use when the user gives a YouTube link and asks for clips, highlights, shorts, reels, or "potong video". Downloads, transcribes, lets Claude pick the best moments, pauses for human review, then cuts and renders with Remotion.
---

# YouTube Clipper (Clip Mode)

Pipeline idea adapted from AutoClip (github.com/zhouxiaoka/autoclip, MIT). You (Claude Code) are the highlight picker — no LLM API key is needed.

## C1 — Download
```bash
python scripts/ingest_youtube.py "<youtube-url>" --slug <short-slug>
```
Creates `projects/<slug>/source.mp4` and `source.json`.
If YouTube answers "Sign in to confirm you're not a bot", retry with `--cookies-from-browser chrome` (or `firefox`/`edge`) and tell the user why.

## C2 — Transcribe (word timestamps)
```bash
python scripts/transcribe.py projects/<slug> --model small --language id
```
- Writes `transcript.json` (words with ms timings) and `transcript.md` (paragraphs with `[HH:MM:SS]`).
- This is slow on CPU (roughly 0.3–1x real time with `small`). Run it in the background for long videos and tell the user the expected wait.
- Use `--model medium` for better accuracy, `--language auto` for non-Indonesian, `--device cuda --compute-type float16` with an NVIDIA GPU.

## C3 — Pick moments (YOU do this) → HUMAN REVIEW GATE
Read `projects/<slug>/transcript.md` (for long transcripts read it in chunks with offset/limit until you have covered all of it). Choose **3–8 clips**, each **20–90 seconds**, that:
- start on a strong hook (a question, bold claim, conflict, surprising number) — never on filler like "oke jadi", "nah";
- are self-contained: understandable without the rest of the video;
- end on a payoff or punchline, not mid-thought;
- do not overlap each other.

Write `projects/<slug>/clips.md` exactly in this format:

```markdown
# Kandidat Clip — <video title>

## Clip 1 | start: 00:12:03 | end: 00:12:51 | fit: crop | crop_x: 0.5
title: Judul singkat untuk caption upload
hook: Teks layar 3 detik pertama (maks ~8 kata)
keywords: kata, kunci, yang disorot
note: Kenapa momen ini kuat (1 kalimat).
```

Field rules:
- `start`/`end`: `HH:MM:SS` or `MM:SS` (decimals OK). Approximate is fine — the cutter snaps to word boundaries.
- `fit`: `crop` (fill 9:16, best for one speaker / talking head) or `blur` (whole 16:9 frame over a blurred background, best for two people side by side, slides, gameplay).
- `crop_x`: 0 = left edge, 0.5 = center, 1 = right edge. Use when the speaker is not centered.
- `keywords`: 2–5 words/phrases that are actually spoken in that clip; they get highlighted in subtitles and trigger punch-in zooms.
- `hook`: optional; omit the line to skip the hook card.

Then **print the whole clips.md in chat as a table or list and STOP.** Ask the user which clips to keep and whether to adjust times, hooks, fit or crop. Do NOT run C4 until they approve.

## C4 — Cut & reframe
```bash
python scripts/cut_clips.py projects/<slug>            # all clips
python scripts/cut_clips.py projects/<slug> --only 1,3  # selected clips
```
Outputs `public/projects/<slug>/clips/clip-NN.mp4` (1080x1920, 30fps) and `projects/<slug>/clips/clip-NN.timeline.json`.
Optionally sanity-check framing: `ffmpeg -ss 2 -i public/projects/<slug>/clips/clip-01.mp4 -frames:v 1 /tmp/check.png` and look at it; if the speaker is cut off, adjust `crop_x` or switch to `fit: blur` and re-run with `--only`.

## C5 — Render
```bash
python scripts/render_clips.py projects/<slug>            # → out/<slug>/clip-NN.mp4
python scripts/render_clips.py projects/<slug> --only 2
```
Preview interactively with `npm run studio` → composition `ClipReel` → load props from the timeline JSON.

## Finish
List the rendered files with duration, title and a suggested upload caption (title + 3–5 hashtags) per clip.

## Rules
- Only process videos the user owns or has rights to reuse; mention this once if the source looks like someone else's content.
- Never call paid APIs; transcription stays local (faster-whisper).
- Do not commit `source.*`, cut clips, or renders — they are gitignored.
