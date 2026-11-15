import React from "react";
import rough from "roughjs";
import type { Drawable, Options } from "roughjs/bin/core";
import type { RoughGenerator } from "roughjs/bin/generator";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { tokens } from "../design-system/tokens";

export function useSketchEngine(baseSeed = 17): {
  gen: RoughGenerator;
  frame: number;
  fps: number;
  boilTick: number;
} {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const boilTick = Math.floor(frame / tokens.motion.lineBoilStepFrames) % 3;
  const gen = rough.generator({
    options: {
      seed: baseSeed + boilTick * 31,
      roughness: 1.85,
      bowing: 1.4,
      stroke: tokens.colors.sketchStroke,
      strokeWidth: 4.5,
      fillStyle: "hachure",
      hachureAngle: -41,
      hachureGap: 10,
      fillWeight: 2.4,
    },
  });
  return { gen, frame, fps, boilTick };
}

type SketchShapeProps = {
  drawable: Drawable;
  delayFrames?: number;
  drawLength?: number;
};

export const SketchShape: React.FC<SketchShapeProps> = ({
  drawable,
  delayFrames = 0,
  drawLength = 1200,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const gen = rough.generator();
  const paths = gen.toPaths(drawable);

  const reveal = spring({
    frame: Math.max(0, frame - delayFrames),
    fps,
    config: tokens.motion.springSnappy,
  });

  const dashOffset = interpolate(reveal, [0, 1], [drawLength, 0]);
  const opacity = interpolate(reveal, [0, 0.15, 1], [0, 1, 1]);

  return (
    <g opacity={opacity}>
      {paths.map((p, idx) => (
        <path
          key={idx}
          d={p.d}
          stroke={p.stroke}
          strokeWidth={p.strokeWidth}
          fill={p.fill ?? "none"}
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeDasharray={p.fill && p.fill !== "none" ? undefined : drawLength}
          strokeDashoffset={p.fill && p.fill !== "none" ? undefined : dashOffset}
        />
      ))}
    </g>
  );
};

export type SketchObjectProps = {
  accentColor?: string;
  label?: string | null;
};

export function sketchOptions(
  overrides: Partial<Options>,
): Options {
  return {
    roughness: 1.9,
    bowing: 1.4,
    stroke: tokens.colors.sketchStroke,
    strokeWidth: 4.5,
    ...overrides,
  };
}
