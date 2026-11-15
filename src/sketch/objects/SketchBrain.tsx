import React from "react";
import { tokens } from "../../design-system/tokens";
import {
  SketchShape,
  sketchOptions,
  useSketchEngine,
  type SketchObjectProps,
} from "../SketchCanvas";

export const SketchBrain: React.FC<SketchObjectProps> = ({
  accentColor = tokens.colors.accentHighlight,
}) => {
  const { gen, frame } = useSketchEngine(202);
  const floatY = Math.sin(frame / 10) * 8;
  const pulse = 1 + Math.sin(frame / 6) * 0.035;

  const leftLobe = gen.ellipse(215, 225, 165, 215, sketchOptions({ fill: `${accentColor}22`, strokeWidth: 5 }));
  const rightLobe = gen.ellipse(345, 225, 165, 215, sketchOptions({ fill: `${tokens.colors.accentPrimary}22`, strokeWidth: 5 }));
  const divider = gen.line(280, 122, 280, 330, sketchOptions({ stroke: accentColor, strokeWidth: 4 }));
  const node1 = gen.circle(210, 195, 28, sketchOptions({ fill: accentColor, fillStyle: "solid", stroke: accentColor }));
  const node2 = gen.circle(355, 185, 28, sketchOptions({ fill: tokens.colors.accentPrimary, fillStyle: "solid", stroke: tokens.colors.accentPrimary }));
  const node3 = gen.circle(280, 270, 30, sketchOptions({ fill: tokens.colors.accentSecondary, fillStyle: "solid", stroke: tokens.colors.accentSecondary }));
  const link1 = gen.line(210, 195, 355, 185, sketchOptions({ stroke: accentColor, strokeWidth: 3.5 }));
  const link2 = gen.line(210, 195, 280, 270, sketchOptions({ stroke: accentColor, strokeWidth: 3.5 }));
  const link3 = gen.line(355, 185, 280, 270, sketchOptions({ stroke: tokens.colors.accentPrimary, strokeWidth: 3.5 }));

  return (
    <svg viewBox="0 0 560 460" style={{ width: 600, height: 480, overflow: "visible" }}>
      <g transform={`translate(280, ${230 + floatY}) scale(${pulse}) translate(-280, -230)`}>
        <SketchShape drawable={leftLobe} delayFrames={0} />
        <SketchShape drawable={rightLobe} delayFrames={3} />
        <SketchShape drawable={divider} delayFrames={6} />
        <SketchShape drawable={link1} delayFrames={8} />
        <SketchShape drawable={link2} delayFrames={9} />
        <SketchShape drawable={link3} delayFrames={10} />
        <SketchShape drawable={node1} delayFrames={11} />
        <SketchShape drawable={node2} delayFrames={13} />
        <SketchShape drawable={node3} delayFrames={15} />
      </g>
    </svg>
  );
};
