import React from "react";
import { interpolate, spring } from "remotion";
import { tokens } from "../../design-system/tokens";
import {
  SketchShape,
  sketchOptions,
  useSketchEngine,
  type SketchObjectProps,
} from "../SketchCanvas";

export const SketchChart: React.FC<SketchObjectProps> = ({
  accentColor = tokens.colors.accentHighlight,
}) => {
  const { gen, frame, fps } = useSketchEngine(404);
  const axisX = gen.line(95, 370, 470, 370, sketchOptions({ strokeWidth: 5 }));
  const axisY = gen.line(95, 370, 95, 85, sketchOptions({ strokeWidth: 5 }));

  const heights = [95, 155, 225, 275];
  const barColors = [
    tokens.colors.accentPrimary,
    tokens.colors.accentPrimary,
    tokens.colors.accentSecondary,
    accentColor,
  ];

  const trend = gen.curve(
    [
      [135, 260],
      [225, 210],
      [315, 145],
      [415, 85],
    ],
    sketchOptions({ stroke: accentColor, strokeWidth: 5.5 }),
  );
  const arrowHead = gen.polygon([[415, 85], [388, 92], [406, 114]], sketchOptions({ fill: accentColor, fillStyle: "solid", stroke: accentColor }));

  return (
    <svg viewBox="0 0 560 460" style={{ width: 600, height: 480, overflow: "visible" }}>
      <SketchShape drawable={axisX} delayFrames={0} />
      <SketchShape drawable={axisY} delayFrames={0} />
      {heights.map((h, i) => {
        const s = spring({
          frame: Math.max(0, frame - (4 + i * 4)),
          fps,
          config: tokens.motion.springSnappy,
        });
        const curH = Math.max(8, interpolate(s, [0, 1], [8, h]));
        const bar = gen.rectangle(
          130 + i * 82,
          366 - curH,
          56,
          curH,
          sketchOptions({
            fill: `${barColors[i]}55`,
            stroke: barColors[i],
            strokeWidth: 4.5,
          }),
        );
        return <SketchShape key={i} drawable={bar} delayFrames={4 + i * 4} />;
      })}
      <SketchShape drawable={trend} delayFrames={14} />
      <SketchShape drawable={arrowHead} delayFrames={18} />
    </svg>
  );
};
