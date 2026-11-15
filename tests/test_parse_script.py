import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from parse_script import ScriptValidationError, parse_script_markdown  # noqa: E402


SAMPLE_SCRIPT = """---
title: Cara Kerja Pipeline
voice: id-ID-ArdiNeural
rate: "-4%"
pitch: "-2Hz"
accentColor: "#A3E635"
---

## Beat 1 | object: sketch-truck | transition: whip-pan | camera: zoom-in | label: HOOK
Kebanyakan orang mikir bikin video **cepat** itu butuh **tim** besar.

## Beat 2 | object: sketch-brain | transition: slide-morph | camera: pan-right
Padahal masalahnya cuma satu, alur **naskah** kamu belum rapi.
"""


class ParseScriptTests(unittest.TestCase):
    def test_parses_frontmatter_beats_and_emphasis(self) -> None:
        parsed = parse_script_markdown(SAMPLE_SCRIPT)
        self.assertEqual(parsed.meta.title, "Cara Kerja Pipeline")
        self.assertEqual(parsed.meta.voice, "id-ID-ArdiNeural")
        self.assertEqual(parsed.meta.rate, "-4%")
        self.assertEqual(parsed.meta.pitch, "-2Hz")
        self.assertEqual(parsed.meta.accent_color, "#A3E635")
        self.assertEqual(len(parsed.beats), 2)

        b1 = parsed.beats[0]
        self.assertEqual(b1.index, 1)
        self.assertEqual(b1.object, "sketch-truck")
        self.assertEqual(b1.transition, "whip-pan")
        self.assertEqual(b1.camera, "zoom-in")
        self.assertEqual(b1.label, "HOOK")
        self.assertEqual(
            b1.clean_text,
            "Kebanyakan orang mikir bikin video cepat itu butuh tim besar.",
        )
        self.assertEqual(b1.emphasis_word_indices, [5, 8])

        b2 = parsed.beats[1]
        self.assertEqual(b2.index, 2)
        self.assertEqual(b2.object, "sketch-brain")
        self.assertEqual(b2.emphasis_word_indices, [5])

    def test_uses_default_voice_when_frontmatter_omitted(self) -> None:
        minimal = """## Beat 1 | object: sketch-rocket | transition: zoom-cut | camera: drift
Mulai dari **ide** kecil dulu.
"""
        parsed = parse_script_markdown(minimal)
        self.assertEqual(parsed.meta.voice, "id-ID-ArdiNeural")
        self.assertEqual(parsed.beats[0].emphasis_word_indices, [2])

    def test_rejects_missing_beats(self) -> None:
        with self.assertRaises(ScriptValidationError):
            parse_script_markdown("Just plain text without beats.")

    def test_rejects_missing_required_metadata(self) -> None:
        bad = """## Beat 1 | transition: whip-pan
Kalimat tanpa object.
"""
        with self.assertRaises(ScriptValidationError):
            parse_script_markdown(bad)

    def test_rejects_empty_spoken_text(self) -> None:
        bad = """## Beat 1 | object: sketch-truck | transition: whip-pan | camera: zoom-in
"""
        with self.assertRaises(ScriptValidationError):
            parse_script_markdown(bad)


if __name__ == "__main__":
    unittest.main()
