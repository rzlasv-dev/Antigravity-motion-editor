import React from "react";
import { tokens } from "../../design-system/tokens";
import {
  SketchShape,
  sketchOptions,
  useSketchEngine,
  type SketchObjectProps,
} from "../SketchCanvas";

function makeGearDrawable(
  gen: ReturnType<typeof useSketchEngine>["gen"],
  cx: number,
  cy: number,
  radius: number,
  stroke: string,
  fill: string,
) {
  const pts: [number, number][] = [];
  const teeth = 8;
  for (let i = 0; i < teeth * 2; i++) {
    const angle = (i / (teeth * 2)) * Math.PI * 2;
    const r = i % 2 === 0 ? radius + 22 : radius - 4;
    pts.push([cx + Math.cos(angle) * r, cy + Math.sin(angle) * r]);
  }
  return gen.polygon(pts, sketchOptions({ stroke, fill, strokeWidth: 4.5 }));
}

export const SketchGear: React.FC<SketchObjectProps> = ({
  accentColor = tokens.colors.accentHighlight,
}) => {
  const { gen, frame } = useSketchEngine(505);
  const gearA = makeGearDrawable(gen, 225, 220, 95, tokens.colors.sketchStroke, `${accentColor}2A`);
  const holeA = gen.circle(225, 220, 62, sketchOptions({ fill: "#090B10", fillStyle: "solid", stroke: accentColor, strokeWidth: 4.5 }));

  const gearB = makeGearDrawable(gen, 375, 305, 68, tokens.colors.accentPrimary, `${tokens.colors.accentPrimary}2A`);
  const holeB = gen.circle(375, 305, 42, sketchOptions({ fill: "#090B10", fillStyle: "solid", stroke: tokens.colors.accentPrimary, strokeWidth: 4 }));

  return (
    <svg viewBox="0 0 560 460" style={{ width: 600, height: 480, overflow: "visible" }}>
      <g transform={`rotate(${frame * 1.4}, 225, 220)`}>
        <SketchShape drawable={gearA} delayFrames={0} />
        <SketchShape drawable={holeA} delayFrames={4} />
      </g>
      <g transform={`rotate(${-frame * 1.9}, 375, 305)`}>
        <SketchShape drawable={gearB} delayFrames={6} />
        <SketchShape drawable={holeB} delayFrames={10} />
      </g>
    </svg>
  );
};
