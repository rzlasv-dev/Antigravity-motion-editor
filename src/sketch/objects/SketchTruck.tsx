import React from "react";
import { interpolate, spring } from "remotion";
import { tokens } from "../../design-system/tokens";
import {
  SketchShape,
  sketchOptions,
  useSketchEngine,
  type SketchObjectProps,
} from "../SketchCanvas";

export const SketchTruck: React.FC<SketchObjectProps> = ({
  accentColor = tokens.colors.accentHighlight,
}) => {
  const { gen, frame, fps } = useSketchEngine(101);
  const suspensionBounce = Math.sin(frame / 3.5) * 4;
  const enter = spring({ frame, fps, config: tokens.motion.springSnappy });
  const driveX = interpolate(enter, [0, 1], [-120, 0]);
  const wheelSpin = frame * 10;

  const cargo = gen.rectangle(
    90,
    185 + suspensionBounce,
    270,
    165,
    sketchOptions({
      fill: `${accentColor}2A`,
      fillStyle: "hachure",
      stroke: tokens.colors.sketchStroke,
      strokeWidth: 5,
    }),
  );

  const cab = gen.polygon(
    [
      [365, 225 + suspensionBounce],
      [455, 225 + suspensionBounce],
      [495, 285 + suspensionBounce],
      [495, 350 + suspensionBounce],
      [365, 350 + suspensionBounce],
    ],
    sketchOptions({
      fill: `${tokens.colors.accentPrimary}33`,
      fillStyle: "solid",
      stroke: tokens.colors.sketchStroke,
      strokeWidth: 5,
    }),
  );

  const windowBox = gen.polygon(
    [
      [385, 242 + suspensionBounce],
      [445, 242 + suspensionBounce],
      [472, 283 + suspensionBounce],
      [385, 283 + suspensionBounce],
    ],
    sketchOptions({
      fill: "#0B0E16",
      fillStyle: "solid",
      stroke: accentColor,
      strokeWidth: 4,
    }),
  );

  const wheelBack = gen.circle(170, 365, 68, sketchOptions({ stroke: accentColor, strokeWidth: 5.5, fill: "#090B10", fillStyle: "solid" }));
  const wheelFront = gen.circle(425, 365, 68, sketchOptions({ stroke: accentColor, strokeWidth: 5.5, fill: "#090B10", fillStyle: "solid" }));

  const speedLine1 = gen.line(20, 220, 72 - (frame % 18), 220, sketchOptions({ stroke: accentColor, strokeWidth: 4 }));
  const speedLine2 = gen.line(8, 265, 65 - ((frame + 7) % 20), 265, sketchOptions({ stroke: tokens.colors.accentPrimary, strokeWidth: 4 }));
  const roadLine = gen.line(40, 412, 520, 412, sketchOptions({ stroke: tokens.colors.textMuted, strokeWidth: 3.5 }));

  return (
    <svg viewBox="0 0 560 460" style={{ width: 620, height: 500, overflow: "visible" }}>
      <g transform={`translate(${driveX}, 0)`}>
        <SketchShape drawable={roadLine} delayFrames={0} />
        <SketchShape drawable={speedLine1} delayFrames={4} />
        <SketchShape drawable={speedLine2} delayFrames={6} />
        <SketchShape drawable={cargo} delayFrames={2} />
        <SketchShape drawable={cab} delayFrames={6} />
        <SketchShape drawable={windowBox} delayFrames={10} />
        <g transform={`rotate(${wheelSpin}, 170, 365)`}>
          <SketchShape drawable={wheelBack} delayFrames={8} />
          <line x1="150" y1="365" x2="190" y2="365" stroke={accentColor} strokeWidth={4} strokeLinecap="round" />
        </g>
        <g transform={`rotate(${wheelSpin}, 425, 365)`}>
          <SketchShape drawable={wheelFront} delayFrames={10} />
          <line x1="405" y1="365" x2="445" y2="365" stroke={accentColor} strokeWidth={4} strokeLinecap="round" />
        </g>
      </g>
    </svg>
  );
};
