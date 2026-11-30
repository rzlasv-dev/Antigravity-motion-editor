import React from "react";
import { Composition, type CalculateMetadataFunction } from "remotion";
import defaultTimeline from "../projects/demo-01/timeline.json" with { type: "json" };
import { ClipReel } from "./compositions/ClipReel";
import { ReelFromTimeline } from "./compositions/ReelFromTimeline";
import {
  ClipTimelineSchema,
  type ClipTimelineData,
} from "./engine/clipTimeline";
import { tokens } from "./design-system/tokens";
import {
  TimelineSchema,
  msToFrames,
  type TimelineData,
} from "./engine/timeline";

const calculateMetadata: CalculateMetadataFunction<TimelineData> = async ({
  props,
}) => {
  const parsed = TimelineSchema.parse(props);
  return {
    durationInFrames: Math.max(
      tokens.canvas.fps,
      msToFrames(parsed.durationMs, tokens.canvas.fps),
    ),
    fps: tokens.canvas.fps,
    width: tokens.canvas.width,
    height: tokens.canvas.height,
  };
};

const calculateClipMetadata: CalculateMetadataFunction<ClipTimelineData> = async ({
  props,
}) => {
  const parsed = ClipTimelineSchema.parse(props);
  return {
    durationInFrames: Math.max(
      tokens.canvas.fps,
      msToFrames(parsed.durationMs, tokens.canvas.fps),
    ),
    fps: tokens.canvas.fps,
    width: tokens.canvas.width,
    height: tokens.canvas.height,
  };
};

const defaultClip: ClipTimelineData = {
  meta: {
    title: "Contoh Clip",
    hook: "Momen terbaik dari video panjang",
    accentColor: tokens.colors.accentHighlight,
    clipIndex: 1,
  },
  videoFile: "",
  durationMs: 6000,
  words: [
    { text: "Render", startMs: 3400, endMs: 3800, emphasis: false },
    { text: "dengan", startMs: 3800, endMs: 4100, emphasis: false },
    { text: "props", startMs: 4100, endMs: 4600, emphasis: true },
    { text: "clip", startMs: 4600, endMs: 5000, emphasis: false },
    { text: "kamu", startMs: 5000, endMs: 5600, emphasis: false },
  ],
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
    <Composition
      id="ClipReel"
      component={ClipReel}
      schema={ClipTimelineSchema}
      calculateMetadata={calculateClipMetadata}
      defaultProps={defaultClip}
      fps={tokens.canvas.fps}
      width={tokens.canvas.width}
      height={tokens.canvas.height}
      durationInFrames={msToFrames(defaultClip.durationMs, tokens.canvas.fps)}
    />
    <Composition
      id="ReelFromTimeline"
      component={ReelFromTimeline}
      schema={TimelineSchema}
      calculateMetadata={calculateMetadata}
      defaultProps={defaultTimeline as TimelineData}
      fps={tokens.canvas.fps}
      width={tokens.canvas.width}
      height={tokens.canvas.height}
      durationInFrames={msToFrames(defaultTimeline.durationMs, tokens.canvas.fps)}
    />
    </>
  );
};
