import React from "react";
import { Composition, type CalculateMetadataFunction } from "remotion";
import defaultTimeline from "../projects/demo-01/timeline.json" with { type: "json" };
import { ReelFromTimeline } from "./compositions/ReelFromTimeline";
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

export const RemotionRoot: React.FC = () => {
  return (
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
  );
};
