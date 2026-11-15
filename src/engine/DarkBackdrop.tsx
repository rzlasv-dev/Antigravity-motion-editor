import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { tokens } from "../design-system/tokens";

type DarkBackdropProps = {
  accentColor?: string;
};

export const DarkBackdrop: React.FC<DarkBackdropProps> = ({
  accentColor = tokens.colors.accentPrimary,
}) => {
  const frame = useCurrentFrame();
  const gridShiftX = (frame * 0.45) % 64;
  const gridShiftY = (frame * 0.3) % 64;
  const glowX = interpolate(Math.sin(frame / 45), [-1, 1], [32, 68]);
  const glowY = interpolate(Math.cos(frame / 60), [-1, 1], [28, 52]);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: tokens.colors.bgPrimary,
        overflow: "hidden",
      }}
    >
      {/* Subtle drifting architectural grid */}
      <div
        style={{
          position: "absolute",
          inset: -64,
          backgroundImage: `linear-gradient(to right, ${tokens.colors.gridLine} 1px, transparent 1px), linear-gradient(to bottom, ${tokens.colors.gridLine} 1px, transparent 1px)`,
          backgroundSize: "64px 64px",
          transform: `translate3d(${gridShiftX}px, ${gridShiftY}px, 0)`,
        }}
      />

      {/* Ambient moving dark spotlight */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `radial-gradient(circle at ${glowX}% ${glowY}%, ${accentColor}22 0%, rgba(18, 22, 34, 0.55) 38%, rgba(9, 11, 16, 0.96) 78%)`,
        }}
      />

      {/* Vignette */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          boxShadow: "inset 0 0 220px rgba(0, 0, 0, 0.85)",
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};
