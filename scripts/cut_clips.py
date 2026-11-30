"""Cut approved clips from clips.md into 9:16 videos + Remotion props (Stage C4).

Outputs per clip N:
  public/projects/<slug>/clips/clip-NN.mp4       (1080x1920, 30fps, reframed)
  projects/<slug>/clips/clip-NN.timeline.json    (props for the ClipReel composition)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from clip_tools import (  # noqa: E402
    build_clip_timeline,
    build_cut_command,
    format_timestamp,
    parse_clips_markdown,
    snap_to_words,
)
from transcribe import find_source  # noqa: E402

ROOT_DIR = SCRIPT_DIR.parent


def load_accent() -> str:
    tokens = json.loads((ROOT_DIR / "design-system" / "tokens.json").read_text(encoding="utf-8"))
    return tokens.get("colors", {}).get("accentHighlight", "#A3E635")


def parse_only(value: str | None) -> set[int] | None:
    if not value:
        return None
    return {int(v) for v in value.split(",") if v.strip()}


def cut_project(project_dir: Path, only: set[int] | None = None) -> list[Path]:
    project_dir = project_dir.resolve()
    slug = project_dir.name
    transcript = json.loads((project_dir / "transcript.json").read_text(encoding="utf-8"))
    duration_ms = int(transcript["durationMs"])
    words = transcript["words"]
    clips = parse_clips_markdown((project_dir / "clips.md").read_text(encoding="utf-8"), duration_ms)
    source = find_source(project_dir)
    meta_path = project_dir / "source.json"
    source_meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    accent = load_accent()

    video_dir = ROOT_DIR / "public" / "projects" / slug / "clips"
    props_dir = project_dir / "clips"
    video_dir.mkdir(parents=True, exist_ok=True)
    props_dir.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    for clip in clips:
        if only and clip.index not in only:
            continue
        start_ms, end_ms = snap_to_words(clip.start_ms, clip.end_ms, words, source_duration_ms=duration_ms)
        name = f"clip-{clip.index:02d}"
        video_path = video_dir / f"{name}.mp4"
        print(
            f"Clip {clip.index}: {format_timestamp(start_ms, True)} → {format_timestamp(end_ms, True)} "
            f"({(end_ms - start_ms) / 1000:.1f}s, fit={clip.fit}) — {clip.title}"
        )
        subprocess.run(
            build_cut_command(str(source), str(video_path), start_ms, end_ms, clip.fit, clip.crop_x),
            check=True,
        )
        timeline = build_clip_timeline(
            clip,
            start_ms,
            end_ms,
            words,
            video_file=f"projects/{slug}/clips/{name}.mp4",
            accent_color=accent,
            source=source_meta,
        )
        props_path = props_dir / f"{name}.timeline.json"
        props_path.write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")
        written.append(props_path)
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description="Cut clips listed in projects/<slug>/clips.md")
    parser.add_argument("project", type=Path, help="projects/<slug>")
    parser.add_argument("--only", help="Comma-separated clip numbers, e.g. 1,3")
    args = parser.parse_args()
    written = cut_project(args.project, parse_only(args.only))
    for p in written:
        print(f"Props: {p.relative_to(ROOT_DIR)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
