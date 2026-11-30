"""Transcribe projects/<slug>/source.* with word timestamps (Stage C2).

Writes:
  transcript.json  - segments + words (startMs/endMs) for cutting & subtitles
  transcript.md    - compact timestamped paragraphs for Claude Code to read
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from clip_tools import build_transcript_markdown, clean_word  # noqa: E402


def find_source(project_dir: Path) -> Path:
    meta_path = project_dir / "source.json"
    if meta_path.exists():
        name = json.loads(meta_path.read_text(encoding="utf-8")).get("sourceFile")
        if name and (project_dir / name).exists():
            return project_dir / name
    candidates = sorted(project_dir.glob("source.*"))
    candidates = [c for c in candidates if c.suffix != ".json"]
    if not candidates:
        raise SystemExit(f"Tidak ada source video di {project_dir}. Jalankan ingest_youtube.py dulu.")
    return candidates[0]


def probe_duration_ms(path: Path) -> int:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return int(float(out.stdout.strip()) * 1000)


def transcribe(project_dir: Path, model_size: str, language: str | None, device: str, compute_type: str) -> Path:
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("faster-whisper belum terpasang. Jalankan: pip install -r requirements.txt", file=sys.stderr)
        raise SystemExit(1)

    source = find_source(project_dir)
    duration_ms = probe_duration_ms(source)
    print(f"Model whisper '{model_size}' ({device}/{compute_type}) — memuat...")
    model = WhisperModel(model_size, device=device, compute_type=compute_type)

    started = time.time()
    segments_iter, info = model.transcribe(
        str(source),
        language=language,
        word_timestamps=True,
        vad_filter=True,
        beam_size=5,
    )

    segments: list[dict] = []
    words: list[dict] = []
    for seg in segments_iter:
        seg_words = []
        for w in seg.words or []:
            text = clean_word(w.word)
            if not text:
                continue
            item = {
                "text": text,
                "startMs": int(w.start * 1000),
                "endMs": int(w.end * 1000),
                "prob": round(float(w.probability), 3),
            }
            seg_words.append(item)
            words.append(item)
        segments.append(
            {
                "startMs": int(seg.start * 1000),
                "endMs": int(seg.end * 1000),
                "text": seg.text.strip(),
            }
        )
        pct = min(100, seg.end * 1000 / max(1, duration_ms) * 100)
        print(f"\r  {pct:5.1f}%  ({int(time.time() - started)}s)", end="", flush=True)
    print()

    meta_path = project_dir / "source.json"
    source_meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    title = source_meta.get("title") or project_dir.name

    data = {
        "language": info.language,
        "model": model_size,
        "durationMs": duration_ms,
        "segments": segments,
        "words": words,
    }
    out_json = project_dir / "transcript.json"
    out_json.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    (project_dir / "transcript.md").write_text(
        build_transcript_markdown(segments, title, duration_ms), encoding="utf-8"
    )
    print(f"Selesai dalam {int(time.time() - started)}s. Bahasa terdeteksi: {info.language}")
    return out_json


def main() -> int:
    parser = argparse.ArgumentParser(description="Transcribe a project's source video with word timestamps")
    parser.add_argument("project", type=Path, help="projects/<slug>")
    parser.add_argument("--model", default="small", help="tiny|base|small|medium|large-v3 (default: small)")
    parser.add_argument("--language", default="id", help="Language code, or 'auto' (default: id)")
    parser.add_argument("--device", default="auto", help="auto|cpu|cuda")
    parser.add_argument("--compute-type", default="default", help="e.g. int8 (CPU), float16 (GPU)")
    args = parser.parse_args()
    language = None if args.language == "auto" else args.language
    out = transcribe(args.project.resolve(), args.model, language, args.device, args.compute_type)
    print(f"Transcript: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
