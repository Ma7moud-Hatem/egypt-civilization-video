/** عناصر HUD «التقنية» الموحدة: خطوط ١٫٥px، أقواس زوايا، خط مسح، شارات، عدّاد. */
import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { C, F } from "../theme";
import { clamp01, easeOut, life, prog } from "./anim";

/** أقواس الزوايا الأربع حول مستطيل — تُرسم تدريجيًا (p: ٠←١). */
export const Brackets: React.FC<{ x: number; y: number; w: number; h: number; p: number; color?: string; len?: number; stroke?: number }> = ({
  x,
  y,
  w,
  h,
  p,
  color = C.tech,
  len = 46,
  stroke = 3,
}) => {
  const L = len * clamp01(p);
  const o = clamp01(p * 3);
  const s = { stroke: color, strokeWidth: stroke, fill: "none", opacity: o, strokeLinecap: "square" as const };
  return (
    <g style={{ filter: `drop-shadow(0 0 6px ${color})` }}>
      <path d={`M${x},${y + L} L${x},${y} L${x + L},${y}`} {...s} />
      <path d={`M${x + w - L},${y} L${x + w},${y} L${x + w},${y + L}`} {...s} />
      <path d={`M${x + w},${y + h - L} L${x + w},${y + h} L${x + w - L},${y + h}`} {...s} />
      <path d={`M${x + L},${y + h} L${x},${y + h} L${x},${y + h - L}`} {...s} />
    </g>
  );
};

/** خط مسح أفقي يتحرك من أعلى لأسفل داخل مستطيل. */
export const ScanLine: React.FC<{ x: number; y: number; w: number; h: number; p: number; color?: string }> = ({ x, y, w, h, p, color = C.tech }) => {
  if (p <= 0 || p >= 1) return null;
  const yy = y + h * p;
  return (
    <g>
      <defs>
        <linearGradient id="scanTrail" x1="0" y1="1" x2="0" y2="0">
          <stop offset="0" stopColor={color} stopOpacity="0.35" />
          <stop offset="1" stopColor={color} stopOpacity="0" />
        </linearGradient>
      </defs>
      <rect x={x} y={Math.max(y, yy - 120)} width={w} height={Math.min(120, yy - y)} fill="url(#scanTrail)" />
      <line x1={x} x2={x + w} y1={yy} y2={yy} stroke={color} strokeWidth={2.5} style={{ filter: `drop-shadow(0 0 10px ${color})` }} />
    </g>
  );
};

/** يعزل المقاطع اللاتينية/الرقمية داخل نص عربي حتى لا ينقلب ترتيبها (مثل «محرك DC 77 RPM»). */
export const bidi = (text: string): React.ReactNode =>
  text.split(/([A-Za-z0-9][A-Za-z0-9 .\-‑]*[A-Za-z0-9]|[A-Za-z0-9])/).map((part, i) =>
    i % 2 ? (
      <span key={i} style={{ direction: "ltr", unicodeBidi: "isolate", fontFamily: F.latin }}>
        {part}
      </span>
    ) : (
      part
    ),
  );

/** شارة (chip) بنص — تدخل بـ ease-out وتنزلق قليلًا. a/b بالثواني. */
export const Chip: React.FC<{
  text: string;
  a: number;
  b: number;
  color?: string;
  latin?: boolean;
  size?: number;
  icon?: React.ReactNode;
  style?: React.CSSProperties;
}> = ({ text, a, b, color = C.tech, latin = false, size = 34, icon, style }) => {
  const frame = useCurrentFrame();
  const o = life(frame, a, b);
  const p = prog(frame, a, a + 0.45);
  return (
    <div
      style={{
        display: "inline-flex",
        alignItems: "center",
        gap: 14,
        padding: `${size * 0.32}px ${size * 0.7}px`,
        border: `1.5px solid ${color}`,
        borderRadius: 6,
        background: `linear-gradient(90deg, ${color}26, ${color}0d)`,
        color: C.white,
        fontFamily: latin ? F.latin : F.body,
        fontWeight: latin ? 700 : 600,
        fontSize: size,
        direction: latin ? "ltr" : "rtl",
        opacity: o,
        translate: `0px ${interpolate(p, [0, 1], [18, 0])}px`,
        boxShadow: `0 0 18px ${color}40, inset 0 0 12px ${color}22`,
        whiteSpace: "nowrap",
        ...style,
      }}
    >
      {icon}
      <span>{latin ? text : bidi(text)}</span>
    </div>
  );
};

/** عدّاد تصاعدي. */
export const CountUp: React.FC<{ from?: number; to: number; a: number; b: number; decimals?: number; suffix?: string; style?: React.CSSProperties }> = ({
  from = 0,
  to,
  a,
  b,
  decimals = 0,
  suffix = "",
  style,
}) => {
  const frame = useCurrentFrame();
  const v = from + (to - from) * prog(frame, a, b, easeOut);
  return <span style={{ fontFamily: F.latin, fontVariantNumeric: "tabular-nums", ...style }}>{v.toFixed(decimals) + suffix}</span>;
};

/** خط إشارة يُرسم تدريجيًا من نقطة إلى نقطة مع دائرة في البداية. */
export const Leader: React.FC<{ x1: number; y1: number; x2: number; y2: number; p: number; color?: string; elbow?: boolean }> = ({
  x1,
  y1,
  x2,
  y2,
  p,
  color = C.tech,
  elbow = true,
}) => {
  if (p <= 0) return null;
  const pts = elbow ? [[x1, y1], [x1 + (x2 - x1) * 0.3, y2], [x2, y2]] : [[x1, y1], [x2, y2]];
  // طول المسار
  let len = 0;
  for (let i = 1; i < pts.length; i++) len += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
  const d = "M" + pts.map((q) => q.join(",")).join(" L");
  return (
    <g style={{ filter: `drop-shadow(0 0 5px ${color})` }}>
      <circle cx={x1} cy={y1} r={7 * clamp01(p * 4)} fill="none" stroke={color} strokeWidth={2} />
      <circle cx={x1} cy={y1} r={2.5} fill={color} opacity={clamp01(p * 4)} />
      <path d={d} fill="none" stroke={color} strokeWidth={1.5} strokeDasharray={len} strokeDashoffset={len * (1 - clamp01(p))} />
    </g>
  );
};

/** عنوان HUD صغير مع خط تحته (للعناوين داخل الموشن التقني). */
export const HudTitle: React.FC<{ text: string; sub?: string; a: number; b: number; color?: string; x: number; y: number; align?: "right" | "left" }> = ({
  text,
  sub,
  a,
  b,
  color = C.tech,
  x,
  y,
  align = "right",
}) => {
  const frame = useCurrentFrame();
  const o = life(frame, a, b);
  const p = prog(frame, a, a + 0.6);
  return (
    <div style={{ position: "absolute", [align]: x, top: y, opacity: o, textAlign: align, direction: "rtl" }}>
      <div style={{ fontFamily: F.title, fontWeight: 700, fontSize: 64, color: C.white, textShadow: `0 0 24px ${color}66` }}>{text}</div>
      <div style={{ height: 2, width: 420 * p, background: `linear-gradient(${align === "right" ? 270 : 90}deg, ${color}, transparent)`, marginTop: 6, marginInlineStart: 0 }} />
      {sub && <div style={{ fontFamily: F.body, fontSize: 30, color: `${C.white}cc`, marginTop: 12 }}>{sub}</div>}
    </div>
  );
};
