/**
 * رسم «سولار جارد» التوضيحي (منظر أمامي): لوح شمسي + سكتا V‑Slot أعلى وأسفل + عربة الفرشاة
 * + ماسورة الرش بفوهات + سير GT2 وبكرتان + محرك DC.  explode ٠←١ يفكك الأجزاء (MG-S4).
 * الإحداثيات داخل صندوق 1000×640 (يُوضع بـ x,y,scale).
 */
import React from "react";
import { C } from "../theme";
import { clamp01, rnd } from "./anim";

export const RIG_W = 1000;
export const RIG_H = 640;
// اللوح
const PX = 90, PY = 110, PW = 820, PH = 430;

export type RigState = {
  brush: number; // ٠ (يسار) ← ١ (يمين)
  dust?: number; // ٠←١ كثافة الأتربة
  cleaned?: number; // ٠←١ ما مسحته الفرشاة خلفها (يُحسب من brush إن لم يُعطَ)
  spray?: number; // ٠←١ شدة الرش
  explode?: number;
  shine?: number; // ٠←١ لمعة بعد التنظيف
  frame: number;
};

/** مواضع الأجزاء بعد التفكيك (dx, dy) — يُستخدم أيضًا لوضع التسميات. */
export const EXPLODE = {
  railTop: [0, -150],
  railBot: [0, 150],
  brush: [0, 0],
  pipe: [0, -250],
  belt: [0, -80],
  motor: [170, -90],
  panel: [0, 0],
} as const;

export const SolarRig: React.FC<RigState & { x: number; y: number; scale?: number; id?: string }> = ({
  x,
  y,
  scale = 1,
  brush,
  dust = 0,
  cleaned,
  spray = 0,
  explode = 0,
  shine = 0,
  frame,
  id = "rig",
}) => {
  const e = clamp01(explode);
  const off = (k: keyof typeof EXPLODE) => `translate(${EXPLODE[k][0] * e},${EXPLODE[k][1] * e})`;
  const bx = PX + 20 + (PW - 60) * clamp01(brush);
  const cl = cleaned ?? clamp01(brush);
  const motorSpin = frame * 9;
  const cells: React.ReactNode[] = [];
  for (let r = 0; r < 6; r++)
    for (let c = 0; c < 12; c++)
      cells.push(<rect key={`${r}-${c}`} x={PX + 8 + c * ((PW - 16) / 12)} y={PY + 8 + r * ((PH - 16) / 6)} width={(PW - 16) / 12 - 4} height={(PH - 16) / 6 - 4} rx={2} fill="#14306a" stroke="#2c5aa8" strokeWidth={1} />);
  // ذرات الأتربة (حتمية)
  const specks: React.ReactNode[] = [];
  if (dust > 0) {
    for (let i = 0; i < 520; i++) {
      const sx = PX + rnd(id + "dx" + i) * PW;
      const sy = PY + rnd(id + "dy" + i) * PH;
      const show = rnd(id + "dt" + i) < dust;
      const wiped = (sx - PX) / PW < cl * (PW - 40) / PW + 0.02 && cl > 0;
      if (!show || wiped) continue;
      specks.push(<circle key={i} cx={sx} cy={sy} r={1.5 + rnd(id + "dr" + i) * 3.5} fill="#b8925a" opacity={0.55 + rnd(id + "do" + i) * 0.35} />);
    }
  }
  return (
    <g transform={`translate(${x},${y}) scale(${scale})`}>
      <defs>
        <linearGradient id={`${id}alu`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#d9dde3" />
          <stop offset="0.5" stopColor="#9aa1ab" />
          <stop offset="1" stopColor="#c7ccd3" />
        </linearGradient>
        <linearGradient id={`${id}shine`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#fff" stopOpacity="0" />
          <stop offset="0.5" stopColor="#fff" stopOpacity="0.75" />
          <stop offset="1" stopColor="#fff" stopOpacity="0" />
        </linearGradient>
        <clipPath id={`${id}clip`}>
          <rect x={PX} y={PY} width={PW} height={PH} rx={6} />
        </clipPath>
      </defs>
      {/* اللوح */}
      <g transform={off("panel")}>
        <rect x={PX - 8} y={PY - 8} width={PW + 16} height={PH + 16} rx={8} fill="#1b1f27" stroke="#8a93a0" strokeWidth={3} />
        <rect x={PX} y={PY} width={PW} height={PH} rx={6} fill="#0b1c44" />
        {cells}
        <g clipPath={`url(#${id}clip)`}>
          {specks}
          {shine > 0 && <rect x={PX - 300 + (PW + 600) * shine} y={PY} width={260} height={PH} fill={`url(#${id}shine)`} transform={`skewX(-20)`} />}
          {/* رذاذ الماء على اللوح */}
          {spray > 0 &&
            Array.from({ length: 60 }, (_, i) => {
              const sx = PX + rnd(id + "wx" + i) * PW;
              const fall = ((frame * 14 + rnd(id + "wy" + i) * PH) % PH) * spray;
              return <line key={i} x1={sx} y1={PY + fall} x2={sx} y2={PY + fall + 18} stroke="#9fe6ff" strokeWidth={2} opacity={0.6 * spray} />;
            })}
        </g>
      </g>
      {/* السكتان V-Slot */}
      {(["railTop", "railBot"] as const).map((k, i) => {
        const ry = i === 0 ? PY - 46 : PY + PH + 14;
        return (
          <g key={k} transform={off(k)}>
            <rect x={PX - 40} y={ry} width={PW + 80} height={32} rx={3} fill={`url(#${id}alu)`} stroke="#6b737e" strokeWidth={1.5} />
            <line x1={PX - 36} x2={PX + PW + 36} y1={ry + 11} y2={ry + 11} stroke="#59616c" strokeWidth={2} />
            <line x1={PX - 36} x2={PX + PW + 36} y1={ry + 21} y2={ry + 21} stroke="#59616c" strokeWidth={2} />
          </g>
        );
      })}
      {/* سير GT2 وبكرتان */}
      <g transform={off("belt")}>
        <line x1={PX - 20} x2={PX + PW + 20} y1={PY - 60} y2={PY - 60} stroke="#222" strokeWidth={5} strokeDasharray="6 3" strokeDashoffset={-brush * 600} />
        {[PX - 20, PX + PW + 20].map((cx) => (
          <g key={cx}>
            <circle cx={cx} cy={PY - 60} r={16} fill="#c9ced6" stroke="#555" strokeWidth={2} />
            <line x1={cx} y1={PY - 60} x2={cx + 12 * Math.cos(motorSpin / 30)} y2={PY - 60 + 12 * Math.sin(motorSpin / 30)} stroke="#444" strokeWidth={3} />
          </g>
        ))}
      </g>
      {/* ماسورة الرش */}
      <g transform={off("pipe")}>
        <rect x={PX - 10} y={PY - 98} width={PW + 20} height={16} rx={8} fill="#e9eef2" stroke="#7d8a96" strokeWidth={2} />
        {Array.from({ length: 9 }, (_, i) => {
          const nx = PX + 40 + i * ((PW - 80) / 8);
          return (
            <g key={i}>
              <rect x={nx - 6} y={PY - 84} width={12} height={12} fill="#7d8a96" />
              {spray > 0 && e < 0.1 && (
                <path d={`M${nx},${PY - 72} L${nx - 26},${PY + 10} L${nx + 26},${PY + 10} Z`} fill="#7fd8ff" opacity={0.28 * spray * (0.7 + 0.3 * Math.sin(frame / 2 + i))} />
              )}
            </g>
          );
        })}
      </g>
      {/* عربة الفرشاة */}
      <g transform={off("brush")}>
        <rect x={bx - 14} y={PY - 50} width={28} height={PH + 100} rx={4} fill="#3a3f47" stroke="#888" strokeWidth={2} />
        {Array.from({ length: 34 }, (_, i) => (
          <line key={i} x1={bx + 14} y1={PY + 4 + i * (PH / 34)} x2={bx + 30} y2={PY + 4 + i * (PH / 34) + Math.sin(frame / 2 + i) * 2} stroke={C.solar} strokeWidth={3} />
        ))}
      </g>
      {/* المحرك */}
      <g transform={off("motor")}>
        <rect x={PX + PW + 32} y={PY - 92} width={70} height={64} rx={8} fill="#2a2e35" stroke="#9aa1ab" strokeWidth={2} />
        <circle cx={PX + PW + 67} cy={PY - 60} r={14} fill="none" stroke={C.solar} strokeWidth={3} strokeDasharray="10 6" strokeDashoffset={-motorSpin} />
      </g>
    </g>
  );
};

/** مواضع مراكز الأجزاء (لخطوط التسميات في MG-S4) بعد التفكيك الكامل، بإحداثيات الصندوق. */
export const PART_ANCHORS = {
  railTop: [PX + PW * 0.25, PY - 30 + EXPLODE.railTop[1]],
  railBot: [PX + PW * 0.25, PY + PH + 30 + EXPLODE.railBot[1]],
  brush: [PX + 20 + (PW - 60) * 0.5 + 22, PY + PH * 0.5],
  pipe: [PX + PW * 0.6, PY - 90 + EXPLODE.pipe[1]],
  belt: [PX + PW * 0.85, PY - 60 + EXPLODE.belt[1]],
  motor: [PX + PW + 67 + EXPLODE.motor[0], PY - 60 + EXPLODE.motor[1]],
} as const;
