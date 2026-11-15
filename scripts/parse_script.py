"""Parse and validate human-editable script.md files into structured beats."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
import re
from typing import Any


ROOT_DIR = Path(__file__).resolve().parents[1]
TOKENS_PATH = ROOT_DIR / "design-system" / "tokens.json"

BEAT_HEADER_RE = re.compile(r"^##\s+Beat\s+(\d+)\s*(?:\|\s*(.+))?$", re.IGNORECASE)
EMPHASIS_SPAN_RE = re.compile(r"\*\*(.+?)\*\*")


class ScriptValidationError(ValueError):
    """Raised when a script.md file is missing required structure or content."""


@dataclass(frozen=True)
class ScriptMeta:
    """Top-level configuration parsed from script.md frontmatter."""

    title: str = "Untitled Reel"
    voice: str = "id-ID-ArdiNeural"
    rate: str = "-4%"
    pitch: str = "-2Hz"
    accent_color: str = "#A3E635"


@dataclass(frozen=True)
class ScriptBeat:
    """Single 2-4 second motion beat in the script."""

    index: int
    object: str
    transition: str
    camera: str
    label: str | None
    raw_text: str
    clean_text: str
    words: list[str] = field(default_factory=list)
    emphasis_word_indices: list[int] = field(default_factory=list)


@dataclass(frozen=True)
class ParsedScript:
    """Validated script ready for TTS synthesis and Remotion rendering."""

    meta: ScriptMeta
    beats: list[ScriptBeat]


def _load_default_meta() -> dict[str, str]:
    defaults = {
        "title": "Untitled Reel",
        "voice": "id-ID-ArdiNeural",
        "rate": "-4%",
        "pitch": "-2Hz",
        "accentColor": "#A3E635",
    }
    if TOKENS_PATH.exists():
        data = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
        voice_cfg = data.get("voice", {})
        colors_cfg = data.get("colors", {})
        defaults["voice"] = voice_cfg.get("defaultVoice", defaults["voice"])
        defaults["rate"] = voice_cfg.get("defaultRate", defaults["rate"])
        defaults["pitch"] = voice_cfg.get("defaultPitch", defaults["pitch"])
        defaults["accentColor"] = colors_cfg.get("accentHighlight", defaults["accentColor"])
    return defaults


def _parse_frontmatter(text: str) -> tuple[ScriptMeta, str]:
    defaults = _load_default_meta()
    stripped = text.lstrip("\ufeff")
    if not stripped.startswith("---"):
        return (
            ScriptMeta(
                title=defaults["title"],
                voice=defaults["voice"],
                rate=defaults["rate"],
                pitch=defaults["pitch"],
                accent_color=defaults["accentColor"],
            ),
            stripped,
        )

    lines = stripped.splitlines()
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break

    if end_idx is None:
        raise ScriptValidationError("Unclosed YAML frontmatter block in script.md.")

    meta_map = dict(defaults)
    for line in lines[1:end_idx]:
        raw = line.strip()
        if not raw or raw.startswith("#") or ":" not in raw:
            continue
        key, value = raw.split(":", 1)
        meta_map[key.strip()] = value.strip().strip('"').strip("'")

    body = "\n".join(lines[end_idx + 1 :])
    return (
        ScriptMeta(
            title=meta_map["title"],
            voice=meta_map["voice"],
            rate=meta_map["rate"],
            pitch=meta_map["pitch"],
            accent_color=meta_map["accentColor"],
        ),
        body,
    )


def _extract_words_and_emphasis(raw_text: str) -> tuple[str, list[str], list[int]]:
    """Strip **emphasis** markers and return clean text, words, and emphasized indices."""
    normalized = " ".join(line.strip() for line in raw_text.splitlines() if line.strip())
    if not normalized:
        return "", [], []

    clean_parts: list[str] = []
    emphasis_indices: list[int] = []
    words: list[str] = []
    cursor = 0

    for match in EMPHASIS_SPAN_RE.finditer(normalized):
        before = normalized[cursor : match.start()]
        if before:
            clean_parts.append(before)
        span = match.group(1)
        clean_parts.append(span)

        before_tokens = ("".join(clean_parts[:-1])).split()
        span_tokens = span.split()
        start_word_idx = len(before_tokens)
        for offset in range(len(span_tokens)):
            emphasis_indices.append(start_word_idx + offset)
        cursor = match.end()

    tail = normalized[cursor:]
    if tail:
        clean_parts.append(tail)

    clean_text = re.sub(r"\s+", " ", "".join(clean_parts)).strip()
    words = clean_text.split()
    return clean_text, words, emphasis_indices


def _parse_beat_metadata(meta_str: str | None, beat_num: int) -> dict[str, str]:
    if not meta_str:
        raise ScriptValidationError(
            f"Beat {beat_num} is missing metadata (expected '| object: ... | transition: ...')."
        )
    parsed: dict[str, str] = {}
    for segment in meta_str.split("|"):
        part = segment.strip()
        if not part:
            continue
        if ":" not in part:
            raise ScriptValidationError(
                f"Beat {beat_num} has malformed metadata segment '{part}'."
            )
        key, val = part.split(":", 1)
        parsed[key.strip().lower()] = val.strip()

    for required in ("object", "transition"):
        if not parsed.get(required):
            raise ScriptValidationError(
                f"Beat {beat_num} is missing required '{required}:' metadata."
            )
    return parsed


def parse_script_markdown(markdown_text: str) -> ParsedScript:
    """Parse markdown script content into a validated ParsedScript object."""
    meta, body = _parse_frontmatter(markdown_text)

    beats_raw: list[tuple[int, dict[str, str], list[str]]] = []
    current_index: int | None = None
    current_meta: dict[str, str] | None = None
    current_lines: list[str] = []

    for line in body.splitlines():
        header_match = BEAT_HEADER_RE.match(line.strip())
        if header_match:
            if current_index is not None and current_meta is not None:
                beats_raw.append((current_index, current_meta, current_lines))
            current_index = int(header_match.group(1))
            current_meta = _parse_beat_metadata(header_match.group(2), current_index)
            current_lines = []
        elif current_index is not None:
            current_lines.append(line)

    if current_index is not None and current_meta is not None:
        beats_raw.append((current_index, current_meta, current_lines))

    if not beats_raw:
        raise ScriptValidationError(
            "No beats found. Add sections like '## Beat 1 | object: sketch-truck | transition: whip-pan | camera: zoom-in'."
        )

    beats: list[ScriptBeat] = []
    for beat_num, beat_meta, lines in beats_raw:
        raw_text = "\n".join(lines).strip()
        clean_text, words, emphasis_indices = _extract_words_and_emphasis(raw_text)
        if not clean_text:
            raise ScriptValidationError(f"Beat {beat_num} has no spoken text.")
        beats.append(
            ScriptBeat(
                index=beat_num,
                object=beat_meta["object"],
                transition=beat_meta["transition"],
                camera=beat_meta.get("camera", "drift"),
                label=beat_meta.get("label"),
                raw_text=raw_text,
                clean_text=clean_text,
                words=words,
                emphasis_word_indices=emphasis_indices,
            )
        )

    return ParsedScript(meta=meta, beats=beats)


def parsed_script_to_dict(parsed: ParsedScript) -> dict[str, Any]:
    """Convert ParsedScript to a JSON-serializable dictionary."""
    return {
        "meta": {
            "title": parsed.meta.title,
            "voice": parsed.meta.voice,
            "rate": parsed.meta.rate,
            "pitch": parsed.meta.pitch,
            "accentColor": parsed.meta.accent_color,
        },
        "beats": [
            {
                "index": b.index,
                "object": b.object,
                "transition": b.transition,
                "camera": b.camera,
                "label": b.label,
                "cleanText": b.clean_text,
                "words": b.words,
                "emphasisWordIndices": b.emphasis_word_indices,
            }
            for b in parsed.beats
        ],
    }
