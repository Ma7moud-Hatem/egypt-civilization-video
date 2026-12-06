/** المشهد ٨ — MG-K1 (خريطة المسار) · MG-K2 (شارات التخصصات) · MG-K3 (الصورتان الرسميتان). */
import React from "react";
import { AbsoluteFill, Img, useCurrentFrame } from "remotion";
import { C, F, H, W } from "../theme";
import { MAJORS, PINS } from "../config";
import { Grain, Vignette } from "../lib/Fx";
import { easeInOut, life, prog } from "../lib/anim";
import { DraftBadge, has, src } from "../lib/Real";
import { EgyptMap, PLACES, Pin, projectionFor, type LonLat } from "../lib/EgyptMap";
import { CornerPin } from "../lib/CornerPin";

// ───────────────────────── MG-K1: الجيزة ⇐ العاشر من رمضان ─────────────────────────
const ROUTE: LonLat[] = [PLACES.giza, [31.25, 30.03], [31.42, 30.1], [31.6, 30.22], PLACES.tenth];

const Chariot: React.FC<{ x: number; y: number; dir: number; f: number }> = ({ x, y, dir, f }) => (
  <g transform={`translate(${x},${y}) rotate(${dir})`} style={{ filter: `drop-shadow(0 0 10px ${C.goldLight})` }}>
    {/* الحصان (مبسّط) */}
    <path d="M22,-18 L44,-26 L50,-20 L40,-14 L40,2 L34,2 L32,-8 L20,-6 L18,2 L12,2 Z" fill={C.goldLight} />
    {/* العربة */}
    <path d="M-30,-22 L4,-22 L8,-4 L-30,-4 Z" fill={C.gold} stroke="#5a3f0c" strokeWidth={1.5} />
    <line x1={8} y1={-8} x2={22} y2={-10} stroke={C.gold} strokeWidth={3} />
    {/* العجلة بستة أذرع تدور */}
    <g transform={`translate(-12,2) rotate(${f * 18})`}>
      <circle r={14} fill="none" stroke={C.goldLight} strokeWidth={3} />
      {[0, 60, 120].map((a) => (
        <line key={a} x1={-14 * Math.cos((a * Math.PI) / 180)} y1={-14 * Math.sin((a * Math.PI) / 180)} x2={14 * Math.cos((a * Math.PI) / 180)} y2={14 * Math.sin((a * Math.PI) / 180)} stroke={C.goldLight} strokeWidth={2} />
      ))}
    </g>
  </g>
);

export const K1: React.FC = () => {
  const f = useCurrentFrame();
  const proj = projectionFor({ bbox: [30.2, 29.3, 32.6, 31.5] }, { bbox: [30.75, 29.65, 32.15, 31.0] }, prog(f, 0, 3, easeInOut));
  const route = prog(f, 0.4, 2.4, easeInOut);
  // نقطة على المسار
  const P = ROUTE.map((p) => proj(p)!);
  const seg: number[] = [0];
  for (let i = 1; i < P.length; i++) seg.push(seg[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
  const L = seg[seg.length - 1];
  const s = L * route;
  let i = 1;
  while (i < seg.length - 1 && seg[i] < s) i++;
  const u = (s - seg[i - 1]) / Math.max(1e-6, seg[i] - seg[i - 1]);
  const cx = P[i - 1][0] + (P[i][0] - P[i - 1][0]) * u;
  const cy = P[i - 1][1] + (P[i][1] - P[i - 1][1]) * u;
  const dir = (Math.atan2(P[i][1] - P[i - 1][1], P[i][0] - P[i - 1][0]) * 180) / Math.PI;
  const d = "M" + P.map((p) => p.map((v) => v.toFixed(1)).join(",")).join(" L");
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 50%, #2a2010, #0d0a05 75%)` }} />
      <EgyptMap proj={proj} draw={prog(f, 0, 0.5)} nile={prog(f, 0, 0.6)} accent={C.gold} neighbors={false}>
        <path d={d} fill="none" stroke={`${C.goldLight}44`} strokeWidth={6} strokeDasharray="4 10" />
        <path d={d} fill="none" stroke={C.goldLight} strokeWidth={6} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - route} style={{ filter: `drop-shadow(0 0 8px ${C.gold})` }} />
        <Pin proj={proj} at={PLACES.giza} label="الجيزة" p={prog(f, 0.2, 0.6)} color={C.gold} side="left" size={44} />
        <Pin proj={proj} at={PLACES.tenth} label="العاشر من رمضان" sub="الشرقية" p={prog(f, 2.2, 2.6)} color={C.turquoise} side="right" size={46} />
        <Pin proj={proj} at={PLACES.avaris} label="أواريس" sub="حرّرها أحمس من الهكسوس" p={prog(f, 1.2, 1.6)} color={C.carnelian} side="right" size={36} />
        {route > 0 && route < 1 && <Chariot x={cx} y={cy - 6} dir={Math.abs(dir) > 90 ? dir - 180 : dir} f={f} />}
      </EgyptMap>
      <Vignette strength={0.55} />
      <Grain opacity={0.07} />
    </AbsoluteFill>
  );
};

// ───────────────────────── MG-K2: شارات التخصصات ─────────────────────────
const ICONS: React.ReactNode[] = [
  // ذكاء اصطناعي: دماغ/شبكة
  <g key="ai" fill="none" strokeWidth={3}>
    <circle cx={0} cy={0} r={16} />
    {[0, 72, 144, 216, 288].map((a) => (
      <g key={a}>
        <line x1={16 * Math.cos((a * Math.PI) / 180)} y1={16 * Math.sin((a * Math.PI) / 180)} x2={26 * Math.cos((a * Math.PI) / 180)} y2={26 * Math.sin((a * Math.PI) / 180)} />
        <circle cx={29 * Math.cos((a * Math.PI) / 180)} cy={29 * Math.sin((a * Math.PI) / 180)} r={4} />
      </g>
    ))}
  </g>,
  // علوم الحاسب: شاشة وأقواس كود
  <g key="cs" fill="none" strokeWidth={3}>
    <rect x={-28} y={-22} width={56} height={36} rx={4} />
    <line x1={-12} y1={24} x2={12} y2={24} />
    <path d="M-8,-10 L-16,-4 L-8,2 M8,-10 L16,-4 L8,2" />
  </g>,
  // روبوتات: ذراع
  <g key="rb" fill="none" strokeWidth={3}>
    <path d="M-24,26 L24,26 M-12,26 L-12,14 L-4,-6 L14,-16" />
    <circle cx={-4} cy={-6} r={5} />
    <path d="M14,-16 L24,-10 M14,-16 L20,-26" />
  </g>,
  // طاقة خضراء: ورقة + برق
  <g key="ge" fill="none" strokeWidth={3}>
    <path d="M-22,22 C-26,-10 0,-26 26,-24 C24,4 6,24 -22,22 Z" />
    <path d="M4,-12 L-6,4 L4,4 L-4,18" />
  </g>,
  // إلكترونيات دقيقة: شريحة
  <g key="me" fill="none" strokeWidth={3}>
    <rect x={-18} y={-18} width={36} height={36} rx={3} />
    <rect x={-8} y={-8} width={16} height={16} />
    {[-10, 0, 10].map((v) => (
      <g key={v}>
        <line x1={v} y1={-18} x2={v} y2={-26} />
        <line x1={v} y1={18} x2={v} y2={26} />
        <line x1={-18} y1={v} x2={-26} y2={v} />
        <line x1={18} y1={v} x2={26} y2={v} />
      </g>
    ))}
  </g>,
];
const MAJOR_COLORS = [C.tech, C.tech, C.turquoise, "#5ee07a", C.solar];

export const K2: React.FC = () => {
  const f = useCurrentFrame();
  const end = 6;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.5) 0%, rgba(0,0,0,0.2) 32%, transparent 48%)", opacity: life(f, 0.2, end) }} />
      <div style={{ position: "absolute", left: 110, top: 190, display: "flex", flexDirection: "column", gap: 26 }}>
        {MAJORS.map((m, i) => {
          const o = life(f, m.at, end);
          const p = prog(f, m.at, m.at + 0.45);
          const col = MAJOR_COLORS[i];
          return (
            <div key={m.ar} style={{ display: "flex", alignItems: "center", gap: 22, opacity: o, translate: `${(1 - p) * -50}px 0px` }}>
              <svg width={84} height={84} viewBox="-42 -42 84 84" style={{ stroke: col, filter: `drop-shadow(0 0 8px ${col})`, border: `1.5px solid ${col}`, borderRadius: 14, background: "rgba(4,10,25,0.7)" }}>
                {ICONS[i]}
              </svg>
              <div style={{ direction: "rtl" }}>
                <div style={{ fontFamily: F.body, fontWeight: 800, fontSize: 44, color: C.white, textShadow: "0 2px 14px rgba(0,0,0,0.7)" }}>{m.ar}</div>
                <div style={{ fontFamily: F.latin, fontWeight: 500, fontSize: 22, color: col, letterSpacing: 2, direction: "ltr", textAlign: "right" }}>{m.en.toUpperCase()}</div>
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ───────────────────────── MG-K3: الصورتان الرسميتان في الإطارين ─────────────────────────
const Portrait: React.FC<{ name: string; label: string }> = ({ name, label }) =>
  has(name) ? (
    <Img src={src(name)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
  ) : (
    <div style={{ width: "100%", height: "100%", background: "#2a2a2a", border: `4px dashed ${C.gold}`, display: "flex", alignItems: "center", justifyContent: "center", color: C.goldLight, fontFamily: F.body, fontSize: 30, textAlign: "center", direction: "rtl", boxSizing: "border-box" }}>
      {label}
    </div>
  );

export const K3: React.FC = () => {
  const missing = ["portrait_eg.jpg", "portrait_jp.jpg"].filter((n) => !has(n));
  return (
    <AbsoluteFill>
      <CornerPin w={600} h={780} dst={PINS.portraitEg}>
        <Portrait name="portrait_eg.jpg" label="الصورة الرسمية لرئيس الجمهورية" />
      </CornerPin>
      <CornerPin w={600} h={780} dst={PINS.portraitJp}>
        <Portrait name="portrait_jp.jpg" label="الصورة الرسمية لإمبراطور اليابان" />
      </CornerPin>
      {/* ظل داخلي خفيف ليبدو داخل الإطار */}
      {[PINS.portraitEg, PINS.portraitJp].map((q, i) => (
        <svg key={i} width={W} height={H} style={{ position: "absolute" }}>
          <polygon points={q.map((p) => p.join(",")).join(" ")} fill="none" stroke="rgba(0,0,0,0.35)" strokeWidth={10} style={{ filter: "blur(4px)" }} />
        </svg>
      ))}
      {missing.length > 0 && <DraftBadge missing={missing} />}
    </AbsoluteFill>
  );
};

