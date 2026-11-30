"""Pure helpers for the YouTube -> short clips pipeline.

Kept free of heavy imports (faster-whisper, yt-dlp, ffmpeg) so it can be unit tested.
Pipeline idea adapted from AutoClip (https://github.com/zhouxiaoka/autoclip, MIT).
"""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Any

CLIP_HEADER_RE = re.compile(r"^##\s+Clip\s+(\d+)\s*(?:\|\s*(.+))?$", re.IGNORECASE)
TIMESTAMP_RE = re.compile(r"^(?:(\d+):)?(\d{1,2}):(\d{1,2}(?:\.\d+)?)$")

VALID_FITS = ("crop", "blur")
MIN_CLIP_MS = 5_000
MAX_CLIP_MS = 180_000


class ClipValidationError(ValueError):
    """Raised when clips.md is malformed or a clip is out of range."""


# ---------------------------------------------------------------------------
# Timestamps
# ---------------------------------------------------------------------------

def parse_timestamp(value: str) -> int:
    """Parse 'HH:MM:SS(.s)', 'MM:SS(.s)' or plain seconds into milliseconds."""
    raw = value.strip()
    if re.fullmatch(r"\d+(?:\.\d+)?", raw):
        return int(round(float(raw) * 1000))
    match = TIMESTAMP_RE.match(raw)
    if not match:
        raise ClipValidationError(f"Invalid timestamp '{value}'. Use HH:MM:SS or MM:SS.")
    hours = int(match.group(1) or 0)
    minutes = int(match.group(2))
    seconds = float(match.group(3))
    if minutes >= 60 or seconds >= 60:
        raise ClipValidationError(f"Invalid timestamp '{value}': minutes/seconds must be < 60.")
    return int(round((hours * 3600 + minutes * 60 + seconds) * 1000))


def format_timestamp(ms: int, with_fraction: bool = False) -> str:
    """Format milliseconds as HH:MM:SS (optionally HH:MM:SS.s)."""
    ms = max(0, int(ms))
    total_seconds, rem_ms = divmod(ms, 1000)
    hours, rem = divmod(total_seconds, 3600)
    minutes, seconds = divmod(rem, 60)
    base = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    if with_fraction:
        return f"{base}.{rem_ms // 100}"
    return base


# ---------------------------------------------------------------------------
# Transcript
# ---------------------------------------------------------------------------

def clean_word(text: str) -> str:
    return text.strip()


def build_transcript_markdown(
    segments: list[dict[str, Any]],
    title: str,
    duration_ms: int,
    paragraph_max_ms: int = 20_000,
) -> str:
    """Render whisper segments as compact timestamped paragraphs for an LLM to read.

    Segments are merged into paragraphs of up to ``paragraph_max_ms`` so a 2-hour
    transcript stays readable without a timestamp on every short line.
    """
    lines = [
        f"# Transcript: {title}",
        "",
        f"Duration: {format_timestamp(duration_ms)}",
        "",
    ]
    para_start: int | None = None
    para_texts: list[str] = []

    def flush() -> None:
        if para_start is not None and para_texts:
            lines.append(f"[{format_timestamp(para_start)}] {' '.join(para_texts)}")

    for seg in segments:
        text = seg.get("text", "").strip()
        if not text:
            continue
        start = int(seg["startMs"])
        if para_start is None:
            para_start = start
        elif start - para_start >= paragraph_max_ms:
            flush()
            para_start = start
            para_texts = []
        para_texts.append(text)
    flush()
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# clips.md
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ClipSpec:
    index: int
    start_ms: int
    end_ms: int
    title: str
    hook: str = ""
    keywords: list[str] = field(default_factory=list)
    fit: str = "crop"
    crop_x: float = 0.5
    note: str = ""

    @property
    def duration_ms(self) -> int:
        return self.end_ms - self.start_ms


def _parse_header_meta(meta_str: str | None, clip_num: int) -> dict[str, str]:
    if not meta_str:
        raise ClipValidationError(
            f"Clip {clip_num} is missing metadata (expected '| start: ... | end: ...')."
        )
    parsed: dict[str, str] = {}
    for segment in meta_str.split("|"):
        part = segment.strip()
        if not part:
            continue
        if ":" not in part:
            raise ClipValidationError(f"Clip {clip_num} has malformed metadata '{part}'.")
        key, val = part.split(":", 1)
        parsed[key.strip().lower()] = val.strip()
    for required in ("start", "end"):
        if not parsed.get(required):
            raise ClipValidationError(f"Clip {clip_num} is missing '{required}:'.")
    return parsed


def _parse_body(lines: list[str]) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in lines:
        raw = line.strip().lstrip("-").strip()
        if ":" not in raw:
            continue
        key, val = raw.split(":", 1)
        key = key.strip().lower()
        if key in ("title", "hook", "keywords", "note"):
            fields[key] = val.strip().strip('"')
    return fields


def parse_clips_markdown(markdown_text: str, source_duration_ms: int | None = None) -> list[ClipSpec]:
    """Parse clips.md into validated ClipSpec objects."""
    blocks: list[tuple[int, dict[str, str], list[str]]] = []
    current: tuple[int, dict[str, str]] | None = None
    current_lines: list[str] = []

    for line in markdown_text.splitlines():
        header = CLIP_HEADER_RE.match(line.strip())
        if header:
            if current is not None:
                blocks.append((current[0], current[1], current_lines))
            num = int(header.group(1))
            current = (num, _parse_header_meta(header.group(2), num))
            current_lines = []
        elif current is not None:
            current_lines.append(line)
    if current is not None:
        blocks.append((current[0], current[1], current_lines))

    if not blocks:
        raise ClipValidationError(
            "No clips found. Add sections like '## Clip 1 | start: 00:01:10 | end: 00:01:55'."
        )

    clips: list[ClipSpec] = []
    seen: set[int] = set()
    for num, meta, body_lines in blocks:
        if num in seen:
            raise ClipValidationError(f"Duplicate Clip {num}.")
        seen.add(num)
        body = _parse_body(body_lines)
        start_ms = parse_timestamp(meta["start"])
        end_ms = parse_timestamp(meta["end"])
        if end_ms <= start_ms:
            raise ClipValidationError(f"Clip {num}: end must be after start.")
        if end_ms - start_ms < MIN_CLIP_MS:
            raise ClipValidationError(f"Clip {num}: shorter than {MIN_CLIP_MS // 1000}s.")
        if end_ms - start_ms > MAX_CLIP_MS:
            raise ClipValidationError(f"Clip {num}: longer than {MAX_CLIP_MS // 1000}s.")
        if source_duration_ms is not None and start_ms >= source_duration_ms:
            raise ClipValidationError(f"Clip {num}: start is past the end of the video.")

        fit = meta.get("fit", "crop").lower()
        if fit not in VALID_FITS:
            raise ClipValidationError(f"Clip {num}: fit must be one of {VALID_FITS}.")
        try:
            crop_x = float(meta.get("crop_x", "0.5"))
        except ValueError as exc:
            raise ClipValidationError(f"Clip {num}: crop_x must be a number 0-1.") from exc
        if not 0.0 <= crop_x <= 1.0:
            raise ClipValidationError(f"Clip {num}: crop_x must be between 0 and 1.")

        keywords = [k.strip() for k in body.get("keywords", "").split(",") if k.strip()]
        clips.append(
            ClipSpec(
                index=num,
                start_ms=start_ms,
                end_ms=end_ms,
                title=body.get("title", f"Clip {num}"),
                hook=body.get("hook", ""),
                keywords=keywords,
                fit=fit,
                crop_x=crop_x,
                note=body.get("note", ""),
            )
        )
    return sorted(clips, key=lambda c: c.index)


# ---------------------------------------------------------------------------
# Word alignment
# ---------------------------------------------------------------------------

def snap_to_words(
    start_ms: int,
    end_ms: int,
    words: list[dict[str, Any]],
    pad_start_ms: int = 150,
    pad_end_ms: int = 300,
    source_duration_ms: int | None = None,
) -> tuple[int, int]:
    """Snap approximate clip bounds to word boundaries so speech is not cut mid-word."""
    inside = [w for w in words if w["endMs"] > start_ms and w["startMs"] < end_ms]
    if inside:
        start_ms = int(inside[0]["startMs"])
        end_ms = int(inside[-1]["endMs"])
    start_ms = max(0, start_ms - pad_start_ms)
    end_ms = end_ms + pad_end_ms
    if source_duration_ms is not None:
        end_ms = min(end_ms, source_duration_ms)
    return start_ms, end_ms


def _norm(text: str) -> str:
    return re.sub(r"[^\w]+", "", text.lower(), flags=re.UNICODE)


def build_clip_words(
    words: list[dict[str, Any]],
    start_ms: int,
    end_ms: int,
    keywords: list[str],
) -> list[dict[str, Any]]:
    """Slice transcript words to the clip window, shift to clip time, flag keywords."""
    keyword_tokens = {_norm(tok) for kw in keywords for tok in kw.split() if _norm(tok)}
    out: list[dict[str, Any]] = []
    for w in words:
        if w["endMs"] <= start_ms or w["startMs"] >= end_ms:
            continue
        text = clean_word(w["text"])
        if not text:
            continue
        rel_start = max(0, int(w["startMs"]) - start_ms)
        rel_end = max(rel_start + 40, min(int(w["endMs"]), end_ms) - start_ms)
        out.append(
            {
                "text": text,
                "startMs": rel_start,
                "endMs": rel_end,
                "emphasis": _norm(text) in keyword_tokens,
            }
        )
    return out


def build_clip_timeline(
    clip: ClipSpec,
    start_ms: int,
    end_ms: int,
    words: list[dict[str, Any]],
    video_file: str,
    accent_color: str,
    source: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build the props JSON consumed by the Remotion ClipReel composition."""
    return {
        "meta": {
            "title": clip.title,
            "hook": clip.hook,
            "accentColor": accent_color,
            "clipIndex": clip.index,
        },
        "source": {
            "url": (source or {}).get("url", ""),
            "title": (source or {}).get("title", ""),
            "startMs": start_ms,
            "endMs": end_ms,
        },
        "videoFile": video_file,
        "durationMs": end_ms - start_ms,
        "words": build_clip_words(words, start_ms, end_ms, clip.keywords),
    }


# ---------------------------------------------------------------------------
# FFmpeg
# ---------------------------------------------------------------------------

def build_video_filter(fit: str, crop_x: float = 0.5, width: int = 1080, height: int = 1920, fps: int = 30) -> str:
    """Return an ffmpeg -filter_complex graph producing a [v] 9:16 output."""
    if fit == "crop":
        return (
            f"[0:v]scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height}:(iw-{width})*{crop_x:.3f}:(ih-{height})/2,"
            f"setsar=1,fps={fps}[v]"
        )
    if fit == "blur":
        return (
            f"[0:v]split=2[bgsrc][fgsrc];"
            f"[bgsrc]scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},boxblur=24:2,eq=brightness=-0.12[bg];"
            f"[fgsrc]scale={width}:-2[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,fps={fps}[v]"
        )
    raise ClipValidationError(f"Unknown fit '{fit}'.")


def build_cut_command(
    source: str,
    output: str,
    start_ms: int,
    end_ms: int,
    fit: str,
    crop_x: float = 0.5,
) -> list[str]:
    """Frame-accurate re-encoding cut + 9:16 reframe."""
    return [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-ss",
        f"{start_ms / 1000:.3f}",
        "-i",
        source,
        "-t",
        f"{(end_ms - start_ms) / 1000:.3f}",
        "-filter_complex",
        build_video_filter(fit, crop_x),
        "-map",
        "[v]",
        "-map",
        "0:a:0?",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        "-movflags",
        "+faststart",
        output,
    ]
