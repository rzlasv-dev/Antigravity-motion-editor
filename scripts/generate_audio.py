"""Generate Edge-TTS voiceover audio and word-level timeline.json from script.md."""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path
import re
import shutil
import sys
from typing import Any

import edge_tts

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from parse_script import ParsedScript, parse_script_markdown  # noqa: E402


class AudioGenerationError(RuntimeError):
    """Raised when Edge-TTS fails or emits no usable WordBoundary events."""


def _norm_token(text: str) -> str:
    return re.sub(r"[^\w]+", "", text.lower(), flags=re.UNICODE)


def _split_subtokens(words: list[str], emphasis_indices: list[int]) -> list[tuple[str, bool]]:
    """Expand hyphenated/punctuation-split words while preserving emphasis flags."""
    emph_set = set(emphasis_indices)
    out: list[tuple[str, bool]] = []
    for idx, word in enumerate(words):
        is_emph = idx in emph_set
        subparts = [p for p in re.split(r"[-/]+", word) if _norm_token(p)]
        if not subparts:
            subparts = [word]
        for sub in subparts:
            out.append((sub, is_emph))
    return out


def build_timeline_from_boundaries(
    parsed: ParsedScript,
    word_boundaries: list[dict[str, Any]],
    audio_file: str,
    tail_pad_ms: int = 450,
) -> dict[str, Any]:
    """Align Edge-TTS WordBoundary events back onto parsed beats and emphasis markers."""
    if not word_boundaries:
        raise AudioGenerationError(
            "Edge-TTS returned zero WordBoundary events. Check network connectivity or try another voice."
        )

    # Flatten expected subtokens per beat to match WordBoundary stream accurately.
    beat_token_groups: list[list[tuple[str, bool]]] = [
        _split_subtokens(beat.words, beat.emphasis_word_indices) for beat in parsed.beats
    ]
    total_expected = sum(len(group) for group in beat_token_groups)

    boundary_cursor = 0
    aligned_beats: list[list[dict[str, Any]]] = []
    total_boundaries = len(word_boundaries)

    for beat_idx, group in enumerate(beat_token_groups):
        remaining_beats_tokens = sum(len(g) for g in beat_token_groups[beat_idx:])
        beat_words: list[dict[str, Any]] = []

        if boundary_cursor >= total_boundaries:
            raise AudioGenerationError(
                f"Ran out of WordBoundary events at beat {beat_idx + 1}."
            )

        # Allocate boundaries proportionally if Edge-TTS merged/split tokens slightly.
        remaining_boundaries = total_boundaries - boundary_cursor
        if beat_idx == len(beat_token_groups) - 1:
            take_count = remaining_boundaries
        else:
            ratio = len(group) / max(1, remaining_beats_tokens)
            take_count = max(1, round(remaining_boundaries * ratio))
            # Prefer exact normalized end-word match within +/- 2 tokens when possible.
            target_last = _norm_token(group[-1][0])
            best_end = boundary_cursor + take_count
            for candidate_offset in range(max(1, take_count - 2), min(remaining_boundaries, take_count + 3) + 1):
                cand_idx = boundary_cursor + candidate_offset - 1
                if _norm_token(word_boundaries[cand_idx]["text"]) == target_last:
                    best_end = cand_idx + 1
                    break
            take_count = max(1, min(best_end - boundary_cursor, remaining_boundaries - (len(beat_token_groups) - beat_idx - 1)))

        slice_boundaries = word_boundaries[boundary_cursor : boundary_cursor + take_count]
        boundary_cursor += take_count

        emph_norms = {_norm_token(tok) for tok, is_emph in group if is_emph and _norm_token(tok)}
        for pos, wb in enumerate(slice_boundaries):
            mapped_emph = False
            if pos < len(group):
                mapped_emph = group[pos][1]
            if not mapped_emph and _norm_token(wb["text"]) in emph_norms:
                # Only mark via norm fallback when exact positional map drifted.
                if total_boundaries != total_expected:
                    mapped_emph = True
            start_ms = int(wb["offsetMs"])
            dur_ms = max(40, int(wb["durationMs"]))
            beat_words.append(
                {
                    "text": wb["text"],
                    "startMs": start_ms,
                    "endMs": start_ms + dur_ms,
                    "emphasis": mapped_emph,
                }
            )
        aligned_beats.append(beat_words)

    beats_out: list[dict[str, Any]] = []
    for idx, (beat, words_timed) in enumerate(zip(parsed.beats, aligned_beats)):
        start_ms = 0 if idx == 0 else words_timed[0]["startMs"]
        if idx < len(parsed.beats) - 1:
            end_ms = aligned_beats[idx + 1][0]["startMs"]
        else:
            end_ms = words_timed[-1]["endMs"] + tail_pad_ms

        beats_out.append(
            {
                "index": beat.index,
                "object": beat.object,
                "transition": beat.transition,
                "camera": beat.camera,
                "label": beat.label,
                "text": beat.clean_text,
                "startMs": start_ms,
                "endMs": max(start_ms + 300, end_ms),
                "words": words_timed,
            }
        )

    return {
        "meta": {
            "title": parsed.meta.title,
            "voice": parsed.meta.voice,
            "rate": parsed.meta.rate,
            "pitch": parsed.meta.pitch,
            "accentColor": parsed.meta.accent_color,
        },
        "audioFile": audio_file,
        "durationMs": beats_out[-1]["endMs"],
        "beats": beats_out,
    }


async def synthesize_with_edge_tts(
    text: str,
    voice: str,
    rate: str,
    pitch: str,
    mp3_path: Path,
) -> list[dict[str, Any]]:
    """Run Edge-TTS synthesis and collect WordBoundary timing events."""
    communicate = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate=rate,
        pitch=pitch,
        boundary="WordBoundary",
    )
    mp3_path.parent.mkdir(parents=True, exist_ok=True)
    word_boundaries: list[dict[str, Any]] = []

    with mp3_path.open("wb") as audio_out:
        async for chunk in communicate.stream():
            chunk_type = chunk.get("type")
            if chunk_type == "audio":
                audio_out.write(chunk["data"])
            elif chunk_type == "WordBoundary":
                offset_ms = int(chunk["offset"] / 10_000)
                duration_ms = int(chunk["duration"] / 10_000)
                word_boundaries.append(
                    {
                        "text": chunk["text"],
                        "offsetMs": offset_ms,
                        "durationMs": duration_ms,
                    }
                )

    if not word_boundaries:
        raise AudioGenerationError(
            f"Edge-TTS produced audio without WordBoundary timings for voice '{voice}'."
        )
    return word_boundaries


def generate_project_audio(script_path: Path, sync_public: bool = True) -> Path:
    """Parse script.md, synthesize voiceover.mp3, and write timeline.json."""
    script_path = script_path.resolve()
    project_dir = script_path.parent
    parsed = parse_script_markdown(script_path.read_text(encoding="utf-8"))

    full_text = " ".join(beat.clean_text for beat in parsed.beats)
    mp3_path = project_dir / "voiceover.mp3"
    word_boundaries = asyncio.run(
        synthesize_with_edge_tts(
            text=full_text,
            voice=parsed.meta.voice,
            rate=parsed.meta.rate,
            pitch=parsed.meta.pitch,
            mp3_path=mp3_path,
        )
    )

    root_dir = Path(__file__).resolve().parents[1]
    public_audio_rel = f"projects/{project_dir.name}/voiceover.mp3"
    if sync_public:
        public_mp3 = root_dir / "public" / public_audio_rel
        public_mp3.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(mp3_path, public_mp3)

    timeline = build_timeline_from_boundaries(
        parsed=parsed,
        word_boundaries=word_boundaries,
        audio_file=public_audio_rel if sync_public else "voiceover.mp3",
    )
    timeline_path = project_dir / "timeline.json"
    timeline_path.write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")
    return timeline_path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate Edge-TTS voiceover.mp3 and timeline.json from script.md"
    )
    parser.add_argument("script", type=Path, help="Path to projects/<slug>/script.md")
    parser.add_argument(
        "--no-public-sync",
        action="store_true",
        help="Do not copy voiceover.mp3 into public/projects/<slug>/",
    )
    args = parser.parse_args()
    timeline_path = generate_project_audio(args.script, sync_public=not args.no_public_sync)
    print(f"Generated timeline: {timeline_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
