import sys
import tempfile
import unittest
from pathlib import Path
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from parse_script import parse_script_markdown  # noqa: E402
from generate_audio import AudioGenerationError, build_timeline_from_boundaries  # noqa: E402
from generate_sfx import generate_all_sfx  # noqa: E402


SAMPLE_SCRIPT = """---
title: Demo Alignment
voice: id-ID-ArdiNeural
rate: "-4%"
pitch: "-2Hz"
accentColor: "#A3E635"
---

## Beat 1 | object: sketch-truck | transition: whip-pan | camera: zoom-in
Video **cepat** itu butuh sistem.

## Beat 2 | object: sketch-brain | transition: slide-morph | camera: pan-right
Bukan cuma **niat** doang.
"""


class GenerateAudioTests(unittest.TestCase):
    def test_builds_contiguous_beats_and_marks_emphasis(self) -> None:
        parsed = parse_script_markdown(SAMPLE_SCRIPT)
        boundaries = [
            {"text": "Video", "offsetMs": 100, "durationMs": 300},
            {"text": "cepat", "offsetMs": 420, "durationMs": 320},
            {"text": "itu", "offsetMs": 760, "durationMs": 200},
            {"text": "butuh", "offsetMs": 980, "durationMs": 280},
            {"text": "sistem", "offsetMs": 1280, "durationMs": 400},
            {"text": "Bukan", "offsetMs": 1900, "durationMs": 260},
            {"text": "cuma", "offsetMs": 2180, "durationMs": 240},
            {"text": "niat", "offsetMs": 2440, "durationMs": 310},
            {"text": "doang", "offsetMs": 2770, "durationMs": 330},
        ]

        timeline = build_timeline_from_boundaries(parsed, boundaries, audio_file="voiceover.mp3")
        self.assertEqual(timeline["audioFile"], "voiceover.mp3")
        self.assertEqual(len(timeline["beats"]), 2)

        b1, b2 = timeline["beats"]
        self.assertEqual(b1["startMs"], 0)
        self.assertEqual(b1["endMs"], 1900)
        self.assertEqual(b2["startMs"], 1900)
        self.assertGreaterEqual(b2["endMs"], 3100)

        b1_emph = [w["text"] for w in b1["words"] if w["emphasis"]]
        b2_emph = [w["text"] for w in b2["words"] if w["emphasis"]]
        self.assertEqual(b1_emph, ["cepat"])
        self.assertEqual(b2_emph, ["niat"])

    def test_raises_when_word_boundaries_empty(self) -> None:
        parsed = parse_script_markdown(SAMPLE_SCRIPT)
        with self.assertRaises(AudioGenerationError):
            build_timeline_from_boundaries(parsed, [], audio_file="voiceover.mp3")

    def test_generates_valid_wav_sfx_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            files = generate_all_sfx(out_dir)
            self.assertEqual(set(files.keys()), {"whoosh", "pop", "scribble"})
            for path in files.values():
                self.assertTrue(path.exists())
                with wave.open(str(path), "rb") as wf:
                    self.assertGreater(wf.getnframes(), 1000)


if __name__ == "__main__":
    unittest.main()
