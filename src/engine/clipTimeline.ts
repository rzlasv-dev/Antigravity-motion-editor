import { z } from "zod";
import { WordTimingSchema, type WordTiming } from "./timeline.ts";

export const ClipTimelineSchema = z.object({
  meta: z.object({
    title: z.string(),
    hook: z.string().default(""),
    accentColor: z.string().default("#A3E635"),
    clipIndex: z.number().int().nonnegative().default(1),
  }),
  source: z
    .object({
      url: z.string().default(""),
      title: z.string().default(""),
      startMs: z.number().nonnegative().default(0),
      endMs: z.number().nonnegative().default(0),
    })
    .optional(),
  // Path relative to public/. Empty string renders a placeholder (Studio default).
  videoFile: z.string(),
  durationMs: z.number().positive(),
  words: z.array(WordTimingSchema),
});

export type ClipTimelineData = z.infer<typeof ClipTimelineSchema>;

/** Start times (ms) of emphasized words, at least `minGapMs` apart, used for punch-ins and pops. */
export function getEmphasisHits(words: WordTiming[], minGapMs = 1200): number[] {
  const hits: number[] = [];
  for (const w of words) {
    if (!w.emphasis) continue;
    if (hits.length === 0 || w.startMs - hits[hits.length - 1] >= minGapMs) {
      hits.push(w.startMs);
    }
  }
  return hits;
}

/** Most recent hit at or before currentMs, or null. */
export function getLastHit(hits: number[], currentMs: number): number | null {
  let last: number | null = null;
  for (const h of hits) {
    if (h <= currentMs) last = h;
    else break;
  }
  return last;
}
