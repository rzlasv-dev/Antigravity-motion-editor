import React from "react";
import { tokens } from "../../design-system/tokens";
import {
  SketchShape,
  sketchOptions,
  useSketchEngine,
  type SketchObjectProps,
} from "../SketchCanvas";

export const SketchIdeaBulb: React.FC<SketchObjectProps> = ({
  accentColor = tokens.colors.accentHighlight,
}) => {
  const { gen, frame } = useSketchEngine(606);
  const floatY = Math.sin(frame / 8) * 7;

  const glass = gen.circle(280, 200, 175, sketchOptions({ fill: `${accentColor}26`, stroke: tokens.colors.sketchStroke, strokeWidth: 5 }));
  const base1 = gen.rectangle(236, 285, 88, 34, sketchOptions({ fill: `${tokens.colors.accentPrimary}33`, stroke: tokens.colors.sketchStroke, strokeWidth: 4.5 }));
  const base2 = gen.rectangle(246, 324, 68, 26, sketchOptions({ fill: `${tokens.colors.accentPrimary}33`, stroke: tokens.colors.sketchStroke, strokeWidth: 4.5 }));
  const filament = gen.linearPath([[250, 225], [268, 175], [282, 210], [298, 175], [312, 225]], sketchOptions({ stroke: accentColor, strokeWidth: 5 }));

  const rays = [
    gen.line(280, 60, 280, 92, sketchOptions({ stroke: accentColor, strokeWidth: 5 })),
    gen.line(155, 110, 180, 134, sketchOptions({ stroke: accentColor, strokeWidth: 5 })),
    gen.line(405, 110, 380, 134, sketchOptions({ stroke: accentColor, strokeWidth: 5 })),
    gen.line(125, 200, 162, 200, sketchOptions({ stroke: tokens.colors.accentSecondary, strokeWidth: 5 })),
    gen.line(435, 200, 398, 200, sketchOptions({ stroke: tokens.colors.accentSecondary, strokeWidth: 5 })),
  ];

  return (
    <svg viewBox="0 0 560 460" style={{ width: 600, height: 480, overflow: "visible" }}>
      <g transform={`translate(0, ${floatY})`}>
        <SketchShape drawable={glass} delayFrames={0} />
        <SketchShape drawable={base1} delayFrames={4} />
        <SketchShape drawable={base2} delayFrames={6} />
        <SketchShape drawable={filament} delayFrames={8} />
        {rays.map((ray, idx) => (
          <SketchShape key={idx} drawable={ray} delayFrames={10 + idx} />
        ))}
      </g>
    </svg>
  );
};
