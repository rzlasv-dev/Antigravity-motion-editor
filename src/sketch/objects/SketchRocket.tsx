import React from "react";
import { interpolate, spring } from "remotion";
import { tokens } from "../../design-system/tokens";
import {
  SketchShape,
  sketchOptions,
  useSketchEngine,
  type SketchObjectProps,
} from "../SketchCanvas";

export const SketchRocket: React.FC<SketchObjectProps> = ({
  accentColor = tokens.colors.accentHighlight,
}) => {
  const { gen, frame, fps } = useSketchEngine(303);
  const launch = spring({ frame, fps, config: tokens.motion.springSnappy });
  const hoverY = interpolate(launch, [0, 1], [110, 0]) + Math.sin(frame / 4) * 6;
  const flameScale = 0.85 + Math.abs(Math.sin(frame / 2.2)) * 0.45;

  const body = gen.polygon(
    [
      [280, 75],
      [345, 180],
      [345, 315],
      [215, 315],
      [215, 180],
    ],
    sketchOptions({
      fill: `${tokens.colors.accentPrimary}28`,
      stroke: tokens.colors.sketchStroke,
      strokeWidth: 5,
    }),
  );
  const finLeft = gen.polygon([[215, 255], [160, 330], [215, 315]], sketchOptions({ fill: `${accentColor}44`, stroke: accentColor, strokeWidth: 4.5 }));
  const finRight = gen.polygon([[345, 255], [400, 330], [345, 315]], sketchOptions({ fill: `${accentColor}44`, stroke: accentColor, strokeWidth: 4.5 }));
  const porthole = gen.circle(280, 195, 58, sketchOptions({ fill: "#090B10", fillStyle: "solid", stroke: accentColor, strokeWidth: 5 }));
  const flame = gen.polygon(
    [[245, 325], [280, 325 + 88 * flameScale], [315, 325]],
    sketchOptions({ fill: `${tokens.colors.accentSecondary}88`, fillStyle: "solid", stroke: tokens.colors.accentSecondary, strokeWidth: 4 }),
  );
  const star1 = gen.line(125, 130, 145, 130, sketchOptions({ stroke: accentColor, strokeWidth: 4 }));
  const star2 = gen.line(135, 120, 135, 140, sketchOptions({ stroke: accentColor, strokeWidth: 4 }));
  const star3 = gen.line(425, 155, 447, 155, sketchOptions({ stroke: tokens.colors.accentSecondary, strokeWidth: 4 }));

  return (
    <svg viewBox="0 0 560 460" style={{ width: 600, height: 480, overflow: "visible" }}>
      <SketchShape drawable={star1} delayFrames={8} />
      <SketchShape drawable={star2} delayFrames={8} />
      <SketchShape drawable={star3} delayFrames={10} />
      <g transform={`translate(0, ${hoverY}) rotate(-8, 280, 230)`}>
        <SketchShape drawable={flame} delayFrames={4} />
        <SketchShape drawable={finLeft} delayFrames={4} />
        <SketchShape drawable={finRight} delayFrames={4} />
        <SketchShape drawable={body} delayFrames={0} />
        <SketchShape drawable={porthole} delayFrames={8} />
      </g>
    </svg>
  );
};
