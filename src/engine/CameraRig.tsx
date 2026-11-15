import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export type CameraMode = "zoom-in" | "zoom-out" | "pan-left" | "pan-right" | "drift";

type CameraRigProps = {
  mode: string;
  children: React.ReactNode;
};

export const CameraRig: React.FC<CameraRigProps> = ({ mode, children }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const progress = Math.min(1, frame / Math.max(1, durationInFrames));

  let scale = 1;
  let translateX = 0;
  let translateY = 0;
  let rotateDeg = 0;

  switch (mode as CameraMode) {
    case "zoom-in":
      scale = interpolate(progress, [0, 1], [0.96, 1.07]);
      translateY = interpolate(progress, [0, 1], [12, -14]);
      break;
    case "zoom-out":
      scale = interpolate(progress, [0, 1], [1.09, 0.98]);
      translateY = interpolate(progress, [0, 1], [-10, 10]);
      break;
    case "pan-left":
      scale = 1.04;
      translateX = interpolate(progress, [0, 1], [34, -34]);
      rotateDeg = interpolate(progress, [0, 1], [0.6, -0.6]);
      break;
    case "pan-right":
      scale = 1.04;
      translateX = interpolate(progress, [0, 1], [-34, 34]);
      rotateDeg = interpolate(progress, [0, 1], [-0.6, 0.6]);
      break;
    case "drift":
    default:
      scale = interpolate(progress, [0, 0.5, 1], [0.99, 1.04, 1.02]);
      translateX = Math.sin(frame / 18) * 10;
      translateY = Math.cos(frame / 22) * 10;
      rotateDeg = Math.sin(frame / 26) * 0.7;
      break;
  }

  return (
    <AbsoluteFill
      style={{
        transform: `translate3d(${translateX}px, ${translateY}px, 0) scale(${scale}) rotate(${rotateDeg}deg)`,
        transformOrigin: "center center",
      }}
    >
      {children}
    </AbsoluteFill>
  );
};
