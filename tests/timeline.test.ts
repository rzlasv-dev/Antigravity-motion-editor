import assert from "node:assert/strict";
import test from "node:test";
import {
  TimelineSchema,
  msToFrames,
  getBeatFrameRange,
  getCaptionWindowWords,
} from "../src/engine/timeline.ts";

const sampleTimeline = {
  meta: {
    title: "Test Video",
    voice: "id-ID-ArdiNeural",
    rate: "-4%",
    pitch: "-2Hz",
    accentColor: "#A3E635",
  },
  audioFile: "projects/demo-01/voiceover.mp3",
  durationMs: 3200,
  beats: [
    {
      index: 1,
      object: "sketch-truck",
      transition: "whip-pan",
      camera: "zoom-in",
      label: "HOOK",
      text: "Video cepat itu butuh sistem.",
      startMs: 0,
      endMs: 1800,
      words: [
        { text: "Video", startMs: 100, endMs: 400, emphasis: false },
        { text: "cepat", startMs: 420, endMs: 750, emphasis: true },
        { text: "itu", startMs: 770, endMs: 950, emphasis: false },
        { text: "butuh", startMs: 970, endMs: 1300, emphasis: false },
        { text: "sistem", startMs: 1320, endMs: 1700, emphasis: false },
      ],
    },
  ],
};

test("TimelineSchema validates valid timeline payload", () => {
  const parsed = TimelineSchema.parse(sampleTimeline);
  assert.equal(parsed.beats.length, 1);
  assert.equal(parsed.beats[0].words[1].emphasis, true);
});

test("msToFrames converts milliseconds to rounded integer frames with minimum 1", () => {
  assert.equal(msToFrames(0, 30), 0);
  assert.equal(msToFrames(1000, 30), 30);
  assert.equal(msToFrames(1800, 30), 54);
});

test("getBeatFrameRange returns startFrame and positive durationInFrames", () => {
  const range = getBeatFrameRange(sampleTimeline.beats[0], 30);
  assert.deepEqual(range, { from: 0, durationInFrames: 54 });
});

test("getCaptionWindowWords chunks words into readable 3-4 word groups around active time", () => {
  const words = sampleTimeline.beats[0].words;
  const firstChunk = getCaptionWindowWords(words, 450, 3);
  assert.deepEqual(
    firstChunk.map((w) => w.text),
    ["Video", "cepat", "itu"],
  );
  const secondChunk = getCaptionWindowWords(words, 1000, 3);
  assert.deepEqual(
    secondChunk.map((w) => w.text),
    ["butuh", "sistem"],
  );
});
