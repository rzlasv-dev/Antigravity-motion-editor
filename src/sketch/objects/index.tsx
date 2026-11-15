import React from "react";
import { tokens } from "../../design-system/tokens";
import {
  SketchShape,
  sketchOptions,
  useSketchEngine,
  type SketchObjectProps,
} from "../SketchCanvas";
import { SketchBrain } from "./SketchBrain";
import { SketchChart } from "./SketchChart";
import { SketchGear } from "./SketchGear";
import { SketchIdeaBulb } from "./SketchIdeaBulb";
import { SketchRocket } from "./SketchRocket";
import { SketchTruck } from "./SketchTruck";

const SketchFallbackCard: React.FC<SketchObjectProps & { objectKey: string }> = ({
  accentColor = tokens.colors.accentHighlight,
  objectKey,
}) => {
  const { gen } = useSketchEngine(777);
  const frameBox = gen.rectangle(90, 110, 380, 240, sketchOptions({ fill: `${accentColor}1E`, strokeWidth: 5 }));
  const accentLine = gen.line(130, 265, 430, 265, sketchOptions({ stroke: accentColor, strokeWidth: 5 }));

  return (
    <svg viewBox="0 0 560 460" style={{ width: 600, height: 480, overflow: "visible" }}>
      <SketchShape drawable={frameBox} delayFrames={0} />
      <SketchShape drawable={accentLine} delayFrames={6} />
      <text
        x="280"
        y="225"
        textAnchor="middle"
        fill={tokens.colors.textPrimary}
        fontSize="30"
        fontWeight="800"
        fontFamily={tokens.typography.monoFont}
      >
        {objectKey.toUpperCase()}
      </text>
    </svg>
  );
};

const SKETCH_REGISTRY: Record<string, React.FC<SketchObjectProps>> = {
  "sketch-truck": SketchTruck,
  "sketch-brain": SketchBrain,
  "sketch-rocket": SketchRocket,
  "sketch-chart": SketchChart,
  "sketch-gear": SketchGear,
  "sketch-bulb": SketchIdeaBulb,
};

export const SketchObject: React.FC<SketchObjectProps & { objectKey: string }> = ({
  objectKey,
  accentColor,
  label,
}) => {
  const Component = SKETCH_REGISTRY[objectKey.toLowerCase()];
  if (!Component) {
    return <SketchFallbackCard objectKey={objectKey} accentColor={accentColor} label={label} />;
  }
  return <Component accentColor={accentColor} label={label} />;
};
