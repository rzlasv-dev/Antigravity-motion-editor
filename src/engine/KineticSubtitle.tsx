import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { tokens } from "../design-system/tokens";
import { getCaptionWindowWords, type WordTiming } from "./timeline";

type KineticSubtitleProps = {
  words: WordTiming[];
  accentColor?: string;
  offsetMs?: number;
};

export const KineticSubtitle: React.FC<KineticSubtitleProps> = ({
  words,
  accentColor = tokens.colors.accentHighlight,
  offsetMs = 0,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentMs = offsetMs + (frame / fps) * 1000;

  const visibleWords = getCaptionWindowWords(words, currentMs, 3);
  if (visibleWords.length === 0) {
    return null;
  }

  return (
    <div
      style={{
        position: "absolute",
        left: tokens.canvas.safeZone.left,
        right: tokens.canvas.safeZone.left,
        bottom: tokens.canvas.safeZone.bottom,
        display: "flex",
        flexWrap: "wrap",
        justifyContent: "center",
        alignItems: "center",
        gap: "14px 18px",
        padding: "18px 24px",
        borderRadius: 20,
        backgroundColor: "rgba(9, 11, 16, 0.68)",
        border: "1px solid rgba(255, 255, 255, 0.08)",
        backdropFilter: "blur(8px)",
      }}
    >
      {visibleWords.map((word, idx) => {
        const isActive = currentMs >= word.startMs && currentMs <= word.endMs + 140;
        const hasSpoken = currentMs >= word.startMs;
        const wordStartFrame = Math.round(((word.startMs - offsetMs) / 1000) * fps);
        const popSpring = spring({
          frame: Math.max(0, frame - wordStartFrame),
          fps,
          config: tokens.motion.springSnappy,
        });

        const baseScale = word.emphasis
          ? interpolate(popSpring, [0, 1], [0.85, 1.16])
          : isActive
            ? interpolate(popSpring, [0, 1], [0.95, 1.07])
            : 1;

        const color = word.emphasis && hasSpoken
          ? accentColor
          : isActive
            ? tokens.colors.textPrimary
            : hasSpoken
              ? "#CBD5E1"
              : tokens.colors.textMuted;

        return (
          <span
            key={`${word.startMs}-${idx}-${word.text}`}
            style={{
              position: "relative",
              display: "inline-block",
              fontFamily: tokens.typography.displayFont,
              fontWeight: word.emphasis ? 900 : 750,
              fontSize: word.emphasis
                ? tokens.typography.subtitleEmphasisSize
                : tokens.typography.subtitleSize,
              lineHeight: 1.15,
              letterSpacing: "-0.02em",
              color,
              transform: `scale(${baseScale}) translateY(${isActive ? -4 : 0}px)`,
              textShadow: word.emphasis
                ? `0 0 24px ${accentColor}55, 0 4px 14px rgba(0,0,0,0.8)`
                : "0 4px 12px rgba(0, 0, 0, 0.85)",
            }}
          >
            {word.text}
            {word.emphasis && hasSpoken && (
              <svg
                viewBox="0 0 120 14"
                preserveAspectRatio="none"
                style={{
                  position: "absolute",
                  left: -4,
                  right: -4,
                  bottom: -8,
                  width: "calc(100% + 8px)",
                  height: 12,
                  overflow: "visible",
                }}
              >
                <path
                  d="M 2 9 Q 32 2, 62 7 T 118 5"
                  fill="none"
                  stroke={accentColor}
                  strokeWidth={4}
                  strokeLinecap="round"
                  strokeDasharray={130}
                  strokeDashoffset={interpolate(popSpring, [0, 1], [130, 0])}
                />
              </svg>
            )}
          </span>
        );
      })}
    </div>
  );
};
