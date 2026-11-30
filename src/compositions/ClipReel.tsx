import React from "react";
import {
  AbsoluteFill,
  Audio,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { tokens } from "../design-system/tokens";
import { DarkBackdrop } from "../engine/DarkBackdrop";
import { KineticSubtitle } from "../engine/KineticSubtitle";
import {
  getEmphasisHits,
  getLastHit,
  type ClipTimelineData,
} from "../engine/clipTimeline";
import { msToFrames } from "../engine/timeline";

const HOOK_MS = 3200;

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Video layer with a slow drift zoom plus a short punch-in on each emphasized word. */
const PunchVideo: React.FC<{ src: string; hits: number[] }> = ({ src, hits }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const currentMs = (frame / fps) * 1000;
  const lastHit = getLastHit(hits, currentMs);
  const sinceHitFrames = lastHit === null ? Infinity : frame - msToFrames(lastHit, fps);
  const punch = Number.isFinite(sinceHitFrames)
    ? interpolate(sinceHitFrames, [0, 4, 26], [0, 1, 0], clamp)
    : 0;
  const drift = interpolate(frame, [0, durationInFrames], [1, 1.045], clamp);

  return (
    <AbsoluteFill style={{ transform: `scale(${drift + punch * 0.055})` }}>
      <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
  );
};

const HookCard: React.FC<{ hook: string; accentColor: string }> = ({ hook, accentColor }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const hookFrames = msToFrames(HOOK_MS, fps);
  const enter = spring({ frame, fps, config: tokens.motion.springSnappy });
  const exit = interpolate(frame, [hookFrames - 8, hookFrames], [1, 0], clamp);
  const underline = spring({ frame: frame - 8, fps, config: tokens.motion.springSmooth });

  return (
    <div
      style={{
        position: "absolute",
        top: tokens.canvas.safeZone.top,
        left: tokens.canvas.safeZone.left,
        right: tokens.canvas.safeZone.left,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        gap: 18,
        opacity: interpolate(enter, [0, 1], [0, 1]) * exit,
        transform: `translateY(${interpolate(enter, [0, 1], [-30, 0])}px) scale(${interpolate(exit, [0, 1], [0.94, 1])})`,
      }}
    >
      <div
        style={{
          padding: "8px 18px",
          borderRadius: 999,
          border: `1.5px solid ${accentColor}88`,
          backgroundColor: "rgba(18, 22, 34, 0.82)",
          color: accentColor,
          fontFamily: tokens.typography.monoFont,
          fontSize: tokens.typography.labelSize - 4,
          fontWeight: 700,
          letterSpacing: "0.1em",
        }}
      >
        HOOK
      </div>
      <div
        style={{
          position: "relative",
          padding: "22px 30px",
          borderRadius: 24,
          backgroundColor: "rgba(9, 11, 16, 0.84)",
          border: "1px solid rgba(255, 255, 255, 0.1)",
          color: tokens.colors.textPrimary,
          fontFamily: tokens.typography.displayFont,
          fontSize: 62,
          fontWeight: 900,
          lineHeight: 1.12,
          letterSpacing: "-0.02em",
          textAlign: "center",
          textShadow: "0 4px 18px rgba(0,0,0,0.7)",
        }}
      >
        {hook}
        <svg
          viewBox="0 0 300 14"
          preserveAspectRatio="none"
          style={{ position: "absolute", left: "12%", bottom: 8, width: "76%", height: 14, overflow: "visible" }}
        >
          <path
            d="M 4 9 Q 80 2, 150 7 T 296 5"
            fill="none"
            stroke={accentColor}
            strokeWidth={5}
            strokeLinecap="round"
            strokeDasharray={320}
            strokeDashoffset={interpolate(underline, [0, 1], [320, 0])}
          />
        </svg>
      </div>
    </div>
  );
};

const Placeholder: React.FC<{ accentColor: string }> = ({ accentColor }) => (
  <AbsoluteFill>
    <DarkBackdrop accentColor={accentColor} />
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        color: tokens.colors.textMuted,
        fontFamily: tokens.typography.monoFont,
        fontSize: 34,
        textAlign: "center",
        padding: 120,
      }}
    >
      Pilih props dari projects/&lt;slug&gt;/clips/clip-NN.timeline.json
    </AbsoluteFill>
  </AbsoluteFill>
);

export const ClipReel: React.FC<ClipTimelineData> = (props) => {
  const { fps } = useVideoConfig();
  const accentColor = props.meta.accentColor || tokens.colors.accentHighlight;
  const hits = getEmphasisHits(props.words);

  return (
    <AbsoluteFill style={{ backgroundColor: tokens.colors.bgPrimary, overflow: "hidden" }}>
      {props.videoFile ? <PunchVideo src={props.videoFile} hits={hits} /> : <Placeholder accentColor={accentColor} />}

      {/* Readability gradients over the footage */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(9,11,16,0.55) 0%, rgba(9,11,16,0) 22%, rgba(9,11,16,0) 62%, rgba(9,11,16,0.75) 100%)",
        }}
      />

      {hits.map((ms) => (
        <Sequence key={`pop-${ms}`} from={msToFrames(ms, fps)} durationInFrames={15}>
          <Audio src={staticFile("sfx/pop.wav")} volume={0.16} />
        </Sequence>
      ))}

      {props.meta.hook ? (
        <Sequence durationInFrames={msToFrames(HOOK_MS, fps)}>
          <Audio src={staticFile("sfx/whoosh.wav")} volume={0.22} />
          <HookCard hook={props.meta.hook} accentColor={accentColor} />
        </Sequence>
      ) : null}

      <KineticSubtitle words={props.words} accentColor={accentColor} offsetMs={0} />
    </AbsoluteFill>
  );
};
