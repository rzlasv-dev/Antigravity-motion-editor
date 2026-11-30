import assert from "node:assert/strict";
import test from "node:test";
import {
  ClipTimelineSchema,
  getEmphasisHits,
  getLastHit,
} from "../src/engine/clipTimeline.ts";

const words = [
  { text: "satu", startMs: 0, endMs: 300, emphasis: true },
  { text: "dua", startMs: 400, endMs: 700, emphasis: true },
  { text: "tiga", startMs: 1500, endMs: 1800, emphasis: true },
  { text: "empat", startMs: 2000, endMs: 2300, emphasis: false },
];

test("ClipTimelineSchema applies defaults", () => {
  const parsed = ClipTimelineSchema.parse({
    meta: { title: "x" },
    videoFile: "projects/x/clips/clip-01.mp4",
    durationMs: 3000,
    words,
  });
  assert.equal(parsed.meta.hook, "");
  assert.equal(parsed.meta.accentColor, "#A3E635");
});

test("getEmphasisHits enforces a minimum gap", () => {
  assert.deepEqual(getEmphasisHits(words), [0, 1500]);
  assert.deepEqual(getEmphasisHits(words, 100), [0, 400, 1500]);
});

test("getLastHit returns the most recent hit", () => {
  const hits = [0, 1500];
  assert.equal(getLastHit(hits, 1499), 0);
  assert.equal(getLastHit(hits, 1500), 1500);
  assert.equal(getLastHit([500], 100), null);
});
