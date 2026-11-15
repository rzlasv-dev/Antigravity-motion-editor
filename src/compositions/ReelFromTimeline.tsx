import React from "react";
import {
  AbsoluteFill,
  Audio,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { tokens } from "../design-system/tokens";
import { CameraRig } from "../engine/CameraRig";
import { DarkBackdrop } from "../engine/DarkBackdrop";
import { KineticSubtitle } from "../engine/KineticSubtitle";
import { SceneTransition } from "../engine/SceneTransition";
import {
  getBeatFrameRange,
  msToFrames,
  type TimelineData,
} from "../engine/timeline";
import { SketchObject } from "../sketch/objects";

const BeatBadge: React.FC<{
  index: number;
  total: number;
  label?: string | null;
  accentColor: string;
}> = ({ index, total, label, accentColor }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: tokens.motion.springSnappy });
  const text = label
    ? label.toUpperCase()
    : `BEAT ${String(index).padStart(2, "0")}/${String(total).padStart(2, "0")}`;

  return (
    <div
      style={{
        position: "absolute",
        top: tokens.canvas.safeZone.top,
        left: tokens.canvas.safeZone.left,
        padding: "10px 20px",
        borderRadius: 999,
        border: `1.5px solid ${accentColor}88`,
        backgroundColor: "rgba(18, 22, 34, 0.78)",
        color: accentColor,
        fontFamily: tokens.typography.monoFont,
        fontSize: tokens.typography.labelSize,
        fontWeight: 700,
        letterSpacing: "0.08em",
        transform: `translateY(${interpolate(enter, [0, 1], [-18, 0])}px)`,
        opacity: interpolate(enter, [0, 1], [0, 1]),
      }}
    >
      {text}
    </div>
  );
};

export const ReelFromTimeline: React.FC<TimelineData> = (props) => {
  const { fps } = useVideoConfig();
  const accentColor = props.meta.accentColor || tokens.colors.accentHighlight;

  return (
    <AbsoluteFill style={{ backgroundColor: tokens.colors.bgPrimary }}>
      <DarkBackdrop accentColor={accentColor} />

      {props.audioFile ? <Audio src={staticFile(props.audioFile)} /> : null}

      {props.beats.map((beat, idx) => {
        const { from, durationInFrames } = getBeatFrameRange(beat, fps);
        const transitionSfx =
          beat.transition === "sketch-wipe" || beat.transition === "slide-morph"
            ? "sfx/scribble.wav"
            : "sfx/whoosh.wav";

        const firstEmphWord = beat.words.find((w) => w.emphasis);
        const emphDelayFrames = firstEmphWord
          ? Math.max(0, msToFrames(firstEmphWord.startMs - beat.startMs, fps))
          : null;

        return (
          <Sequence
            key={`${beat.index}-${idx}`}
            from={from}
            durationInFrames={durationInFrames}
          >
            <Audio src={staticFile(transitionSfx)} volume={0.26} />

            {emphDelayFrames !== null && emphDelayFrames < durationInFrames - 2 ? (
              <Sequence from={emphDelayFrames} durationInFrames={15}>
                <Audio src={staticFile("sfx/pop.wav")} volume={0.22} />
              </Sequence>
            ) : null}

            <SceneTransition mode={beat.transition}>
              <CameraRig mode={beat.camera}>
                <BeatBadge
                  index={beat.index}
                  total={props.beats.length}
                  label={beat.label}
                  accentColor={accentColor}
                />

                <div
                  style={{
                    position: "absolute",
                    top: 470,
                    left: 0,
                    right: 0,
                    display: "flex",
                    justifyContent: "center",
                    alignItems: "center",
                    transform: "scale(1.16)",
                  }}
                >
                  <SketchObject
                    objectKey={beat.object}
                    accentColor={accentColor}
                    label={beat.label}
                  />
                </div>
              </CameraRig>
            </SceneTransition>

            <KineticSubtitle
              words={beat.words}
              accentColor={accentColor}
              offsetMs={beat.startMs}
            />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
