import { z } from "zod";

export const WordTimingSchema = z.object({
  text: z.string(),
  startMs: z.number().nonnegative(),
  endMs: z.number().nonnegative(),
  emphasis: z.boolean(),
});

export const BeatSchema = z.object({
  index: z.number().int().positive(),
  object: z.string(),
  transition: z.string(),
  camera: z.string().default("drift"),
  label: z.string().nullable().optional(),
  text: z.string(),
  startMs: z.number().nonnegative(),
  endMs: z.number().positive(),
  words: z.array(WordTimingSchema),
});

export const TimelineMetaSchema = z.object({
  title: z.string(),
  voice: z.string(),
  rate: z.string(),
  pitch: z.string(),
  accentColor: z.string().default("#A3E635"),
});

export const TimelineSchema = z.object({
  meta: TimelineMetaSchema,
  audioFile: z.string(),
  durationMs: z.number().positive(),
  beats: z.array(BeatSchema).min(1),
});

export type WordTiming = z.infer<typeof WordTimingSchema>;
export type TimelineBeat = z.infer<typeof BeatSchema>;
export type TimelineData = z.infer<typeof TimelineSchema>;

export function msToFrames(ms: number, fps: number): number {
  return Math.round((ms / 1000) * fps);
}

export function getBeatFrameRange(
  beat: Pick<TimelineBeat, "startMs" | "endMs">,
  fps: number,
): { from: number; durationInFrames: number } {
  const from = msToFrames(beat.startMs, fps);
  const to = msToFrames(beat.endMs, fps);
  return {
    from,
    durationInFrames: Math.max(1, to - from),
  };
}

export function getCaptionWindowWords(
  words: WordTiming[],
  currentMs: number,
  chunkSize = 3,
): WordTiming[] {
  if (words.length === 0) {
    return [];
  }

  let activeIdx = words.findIndex(
    (w) => currentMs >= w.startMs && currentMs <= w.endMs,
  );

  if (activeIdx === -1) {
    // Hold the most recently started word until the next word begins.
    for (let i = words.length - 1; i >= 0; i--) {
      if (currentMs >= words[i].startMs) {
        activeIdx = i;
        break;
      }
    }
  }

  if (activeIdx === -1) {
    activeIdx = 0;
  }

  const chunkIndex = Math.floor(activeIdx / chunkSize);
  const start = chunkIndex * chunkSize;
  return words.slice(start, start + chunkSize);
}
