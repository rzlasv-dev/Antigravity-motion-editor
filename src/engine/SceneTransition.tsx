import React from "react";
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { tokens } from "../design-system/tokens";

export type TransitionMode = "whip-pan" | "zoom-cut" | "slide-morph" | "sketch-wipe";

type SceneTransitionProps = {
  mode: string;
  children: React.ReactNode;
};

export const SceneTransition: React.FC<SceneTransitionProps> = ({
  mode,
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const enter = spring({
    frame,
    fps,
    config: tokens.motion.springSnappy,
  });

  const exitFrames = Math.min(8, Math.floor(durationInFrames / 4));
  const exitProgress =
    exitFrames > 0
      ? interpolate(
          frame,
          [durationInFrames - exitFrames, durationInFrames],
          [0, 1],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
        )
      : 0;

  let transform = "";
  let opacity = interpolate(exitProgress, [0, 1], [1, 0.15]);
  let clipPath: string | undefined;

  switch (mode as TransitionMode) {
    case "whip-pan": {
      const enterX = interpolate(enter, [0, 1], [520, 0]);
      const exitX = interpolate(exitProgress, [0, 1], [0, -420]);
      const skew = interpolate(enter, [0, 0.7, 1], [-8, -2, 0]);
      transform = `translateX(${enterX + exitX}px) skewX(${skew}deg)`;
      break;
    }
    case "zoom-cut": {
      const enterScale = interpolate(enter, [0, 1], [1.28, 1]);
      const exitScale = interpolate(exitProgress, [0, 1], [1, 0.88]);
      transform = `scale(${enterScale * exitScale})`;
      opacity *= interpolate(enter, [0, 0.4, 1], [0, 0.9, 1]);
      break;
    }
    case "sketch-wipe": {
      const reveal = interpolate(enter, [0, 1], [100, 0]);
      const hide = interpolate(exitProgress, [0, 1], [0, 100]);
      clipPath = `inset(${hide}% 0% ${reveal}% 0%)`;
      transform = `translateY(${interpolate(enter, [0, 1], [30, 0])}px)`;
      break;
    }
    case "slide-morph":
    default: {
      const enterY = interpolate(enter, [0, 1], [160, 0]);
      const exitY = interpolate(exitProgress, [0, 1], [0, -120]);
      const enterScale = interpolate(enter, [0, 1], [0.92, 1]);
      transform = `translateY(${enterY + exitY}px) scale(${enterScale})`;
      opacity *= interpolate(enter, [0, 0.5, 1], [0, 0.95, 1]);
      break;
    }
  }

  return (
    <AbsoluteFill
      style={{
        transform,
        opacity,
        clipPath,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};
