import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from clip_tools import (  # noqa: E402
    ClipValidationError,
    build_clip_timeline,
    build_cut_command,
    build_transcript_markdown,
    build_video_filter,
    format_timestamp,
    parse_clips_markdown,
    parse_timestamp,
    snap_to_words,
)

SAMPLE_CLIPS = """# Kandidat Clip

## Clip 1 | start: 00:01:10 | end: 00:01:55.5
title: Kenapa nabung itu susah
hook: Gaji naik tapi tabungan segitu-gitu aja?
keywords: tabungan, gaya hidup
note: Cerita personal, emosinya kuat.

## Clip 2 | start: 12:03 | end: 12:48 | fit: blur | crop_x: 0.3
title: Aturan 50/30/20
keywords: 50/30/20
"""

WORDS = [
    {"text": "Jadi", "startMs": 69_800, "endMs": 70_200},
    {"text": "tabungan", "startMs": 70_250, "endMs": 70_900},
    {"text": "kamu", "startMs": 70_900, "endMs": 71_200},
    {"text": "habis", "startMs": 115_000, "endMs": 115_700},
    {"text": "Gaya", "startMs": 115_800, "endMs": 116_100},
    {"text": "hidup!", "startMs": 116_100, "endMs": 116_600},
]


class TimestampTests(unittest.TestCase):
    def test_parse_formats(self) -> None:
        self.assertEqual(parse_timestamp("00:01:10"), 70_000)
        self.assertEqual(parse_timestamp("12:03"), 723_000)
        self.assertEqual(parse_timestamp("1:02:03.5"), 3_723_500)
        self.assertEqual(parse_timestamp("95.25"), 95_250)

    def test_rejects_invalid(self) -> None:
        for bad in ("abc", "1:75", "00:00:61"):
            with self.assertRaises(ClipValidationError):
                parse_timestamp(bad)

    def test_format_roundtrip(self) -> None:
        self.assertEqual(format_timestamp(3_723_500), "01:02:03")
        self.assertEqual(format_timestamp(3_723_500, with_fraction=True), "01:02:03.5")


class ClipsMarkdownTests(unittest.TestCase):
    def test_parses_clips(self) -> None:
        clips = parse_clips_markdown(SAMPLE_CLIPS)
        self.assertEqual(len(clips), 2)
        first, second = clips
        self.assertEqual(first.start_ms, 70_000)
        self.assertEqual(first.end_ms, 115_500)
        self.assertEqual(first.hook, "Gaji naik tapi tabungan segitu-gitu aja?")
        self.assertEqual(first.keywords, ["tabungan", "gaya hidup"])
        self.assertEqual(first.fit, "crop")
        self.assertEqual(second.fit, "blur")
        self.assertAlmostEqual(second.crop_x, 0.3)
        self.assertEqual(second.hook, "")

    def test_validation_errors(self) -> None:
        cases = [
            "nothing here",
            "## Clip 1 | start: 00:10",
            "## Clip 1 | start: 00:20 | end: 00:10",
            "## Clip 1 | start: 00:00 | end: 00:02",
            "## Clip 1 | start: 00:00 | end: 05:00",
            "## Clip 1 | start: 00:00 | end: 00:30 | fit: stretch",
            "## Clip 1 | start: 00:00 | end: 00:30 | crop_x: 2",
            "## Clip 1 | start: 00:00 | end: 00:30\n## Clip 1 | start: 00:40 | end: 01:10",
        ]
        for text in cases:
            with self.subTest(text=text), self.assertRaises(ClipValidationError):
                parse_clips_markdown(text)

    def test_start_past_video_end(self) -> None:
        with self.assertRaises(ClipValidationError):
            parse_clips_markdown(SAMPLE_CLIPS, source_duration_ms=100_000)


class AlignmentTests(unittest.TestCase):
    def test_snap_to_word_boundaries(self) -> None:
        start, end = snap_to_words(70_000, 116_200, WORDS, source_duration_ms=116_700)
        # "Jadi" is still being spoken at 70s, so the clip starts at its beginning (minus pad)
        self.assertEqual(start, 69_800 - 150)
        # ends after "hidup!" (last word starting before 116.2s), clamped to video length
        self.assertEqual(end, 116_700)

    def test_clip_timeline_shifts_and_flags_keywords(self) -> None:
        clip = parse_clips_markdown(SAMPLE_CLIPS)[0]
        timeline = build_clip_timeline(
            clip, 70_100, 116_700, WORDS, "projects/x/clips/clip-01.mp4", "#A3E635",
            source={"url": "https://youtu.be/x", "title": "Video"},
        )
        self.assertEqual(timeline["durationMs"], 46_600)
        self.assertEqual(timeline["meta"]["hook"], clip.hook)
        words = timeline["words"]
        self.assertEqual([w["text"] for w in words], ["Jadi", "tabungan", "kamu", "habis", "Gaya", "hidup!"])
        self.assertEqual(words[0]["startMs"], 0)  # clamped, word started before clip
        self.assertEqual(words[1]["startMs"], 150)
        self.assertEqual([w["emphasis"] for w in words], [False, True, False, False, True, True])


class FfmpegTests(unittest.TestCase):
    def test_filters(self) -> None:
        crop = build_video_filter("crop", 0.25)
        self.assertIn("crop=1080:1920:(iw-1080)*0.250", crop)
        self.assertTrue(crop.endswith("[v]"))
        blur = build_video_filter("blur")
        self.assertIn("boxblur", blur)
        with self.assertRaises(ClipValidationError):
            build_video_filter("zoom")

    def test_cut_command(self) -> None:
        cmd = build_cut_command("in.mp4", "out.mp4", 70_100, 116_700, "crop")
        self.assertEqual(cmd[cmd.index("-ss") + 1], "70.100")
        self.assertEqual(cmd[cmd.index("-t") + 1], "46.600")
        self.assertEqual(cmd[-1], "out.mp4")


class TranscriptMarkdownTests(unittest.TestCase):
    def test_groups_segments_into_paragraphs(self) -> None:
        segments = [
            {"startMs": 0, "endMs": 4000, "text": "Halo."},
            {"startMs": 5000, "endMs": 9000, "text": "Kita mulai."},
            {"startMs": 21_000, "endMs": 25_000, "text": "Bagian kedua."},
            {"startMs": 26_000, "endMs": 27_000, "text": "  "},
        ]
        md = build_transcript_markdown(segments, "Judul", 27_000)
        self.assertIn("[00:00:00] Halo. Kita mulai.", md)
        self.assertIn("[00:00:21] Bagian kedua.", md)
        self.assertIn("Duration: 00:00:27", md)


if __name__ == "__main__":
    unittest.main()
