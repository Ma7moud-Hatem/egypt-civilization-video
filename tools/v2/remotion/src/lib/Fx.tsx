import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { C, H, W } from "../theme";
import { rnd } from "./anim";

/** حبيبات فيلم حتمية (SVG turbulence بذرة متغيرة كل إطارين). */
export const Grain: React.FC<{ opacity?: number }> = ({ opacity = 0.07 }) => {
  const frame = useCurrentFrame();
  const seed = Math.floor(frame / 2) % 97;
  return (
    <AbsoluteFill style={{ opacity, mixBlendMode: "overlay", pointerEvents: "none" }}>
      <svg width={W} height={H}>
        <filter id={`g${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={seed} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width={W} height={H} filter={`url(#g${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

export const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.55 }) => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(ellipse 75% 70% at 50% 50%, transparent 55%, rgba(0,0,0,${strength}) 100%)`,
      pointerEvents: "none",
    }}
  />
);

/** خلفية «التقنية» الموحدة: لازوردي عميق + شبكة + توهج لون المشروع. */
export const TechBg: React.FC<{ accent?: string; grid?: boolean; glowX?: number; glowY?: number }> = ({
  accent = C.tech,
  grid = true,
  glowX = 50,
  glowY = 45,
}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 80% 70% at ${glowX}% ${glowY}%, ${C.lapis} 0%, ${C.lapisDeep} 60%, #01030a 100%)` }}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at ${glowX}% ${glowY}%, ${accent}22 0%, transparent 45%)`,
        }}
      />
      {grid && (
        <AbsoluteFill
          style={{
            opacity: 0.18,
            backgroundImage: `linear-gradient(${accent}55 1px, transparent 1px), linear-gradient(90deg, ${accent}55 1px, transparent 1px)`,
            backgroundSize: "80px 80px",
            backgroundPosition: `${(frame * 0.4) % 80}px 0px`,
            maskImage: "radial-gradient(ellipse 70% 65% at 50% 50%, black 30%, transparent 85%)",
          }}
        />
      )}
      <Vignette strength={0.6} />
    </AbsoluteFill>
  );
};

/** وميض ضوئي يملأ الكادر (ذهبي أو أبيض). */
export const Flash: React.FC<{ amount: number; color?: string }> = ({ amount, color = C.goldLight }) =>
  amount <= 0 ? null : (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at 50% 50%, #fff ${amount * 30}%, ${color} ${amount * 70}%, transparent 100%)`,
        opacity: amount,
        mixBlendMode: "screen",
      }}
    />
  );

/** تسريب ضوئي دافئ يتحرك ببطء (مضاف بالكود). */
export const LightLeak: React.FC<{ opacity?: number; color?: string; seed?: number }> = ({ opacity = 0.35, color = C.solar, seed = 1 }) => {
  const frame = useCurrentFrame();
  const x = 20 + 60 * rnd("lx" + seed) + Math.sin(frame / 40 + seed) * 12;
  const y = 20 + 50 * rnd("ly" + seed) + Math.cos(frame / 55 + seed) * 10;
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse 45% 35% at ${x}% ${y}%, ${color}aa 0%, transparent 70%)`,
        mixBlendMode: "screen",
        opacity,
      }}
    />
  );
};
