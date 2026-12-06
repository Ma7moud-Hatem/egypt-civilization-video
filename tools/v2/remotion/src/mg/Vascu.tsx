/** Vascu Bot — MG-V1 … MG-V5 (أسلوب «التقنية»: سماوي #00E5FF). */
import React, { useMemo } from "react";
import { AbsoluteFill, Img, interpolate, useCurrentFrame } from "remotion";
import { C, F, FPS, H, W } from "../theme";
import { PINS, TEXT } from "../config";
import { TechBg, Grain } from "../lib/Fx";
import { Brackets, Chip, HudTitle, Leader, ScanLine } from "../lib/Hud";
import { clamp01, easeInOut, life, prog } from "../lib/anim";
import { DraftBadge, RealVideo, has, src } from "../lib/Real";
import { CornerPin } from "../lib/CornerPin";
import { resample, smoothPath, veinTree, type Pt } from "../lib/veins";

const T = C.tech;

/** دخول بخلل رقمي (شرائح أفقية تنزاح) في أول ٠٫٣ث. */
const GlitchIn: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const f = useCurrentFrame();
  const g = 1 - clamp01(f / 7);
  if (g <= 0) return <>{children}</>;
  return (
    <AbsoluteFill style={{ opacity: clamp01(f / 3) }}>
      {[0, 1, 2, 3, 4].map((i) => (
        <AbsoluteFill
          key={i}
          style={{
            clipPath: `inset(${i * 20}% 0 ${80 - i * 20}% 0)`,
            translate: `${Math.sin(i * 7.1 + f * 3) * 60 * g}px 0px`,
            filter: i % 2 ? `hue-rotate(${g * 40}deg)` : undefined,
          }}
        >
          {children}
        </AbsoluteFill>
      ))}
    </AbsoluteFill>
  );
};

/** صورة الجهاز: الحقيقية، أو قص من البوستر (مسودة). */
const DeviceImage: React.FC<{ w: number; h: number }> = ({ w, h }) => {
  if (has("vascu_bot_01.jpg")) return <Img src={src("vascu_bot_01.jpg")} style={{ width: w, height: h, objectFit: "contain" }} />;
  if (has("projects/vasco_bot_poster.jpg")) {
    // البوستر 1402×1122 — الجهاز تقريبًا في (300..880, 270..800)
    const s = Math.min(w / 580, h / 530);
    return (
      <div style={{ width: w, height: h, overflow: "hidden", position: "relative", borderRadius: 18, WebkitMaskImage: "radial-gradient(ellipse 60% 60% at 50% 50%, black 55%, transparent 100%)" }}>
        <Img src={src("projects/vasco_bot_poster.jpg")} style={{ position: "absolute", width: 1402 * s, height: 1122 * s, left: -300 * s + (w - 580 * s) / 2, top: -270 * s + (h - 530 * s) / 2 }} />
      </div>
    );
  }
  return <div style={{ width: w, height: h, border: `2px dashed ${T}`, borderRadius: 18 }} />;
};

// ───────────────────────── MG-V1: كشف الجهاز ─────────────────────────
export const V1: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const rot = interpolate(t, [0, 4], [-28, 8], { easing: easeInOut });
  const inP = prog(f, 0, 0.7);
  const DW = 640, DH = 580, DX = 260, DY = 250;
  const chips = [
    { t: "NIR Camera", latin: true },
    { t: "AI", latin: true },
    { t: "محمول" },
    { t: "من ١ إلى ٣ ثوانٍ" },
    { t: "بلا حاسوب" },
  ];
  return (
    <AbsoluteFill>
      <TechBg accent={T} glowX={30} glowY={50} />
      <GlitchIn>
        <AbsoluteFill style={{ perspective: 1400 }}>
          <div
            style={{
              position: "absolute",
              left: DX,
              top: DY + Math.sin(t * 2) * 8,
              width: DW,
              height: DH,
              rotate: `y ${rot}deg`,
              scale: String(interpolate(inP, [0, 1], [0.86, 1])),
              opacity: inP,
              filter: `drop-shadow(0 30px 60px rgba(0,0,0,0.6)) drop-shadow(0 0 30px ${T}44)`,
            }}
          >
            <DeviceImage w={DW} h={DH} />
          </div>
        </AbsoluteFill>
        <svg width={W} height={H} style={{ position: "absolute" }}>
          <Brackets x={DX - 30} y={DY - 30} w={DW + 60} h={DH + 60} p={prog(f, 0.3, 1.0)} color={T} />
          <ScanLine x={DX - 20} y={DY - 20} w={DW + 40} h={DH + 40} p={prog(f, 0.6, 1.6, (x) => x)} color={T} />
        </svg>
        {/* الاسم */}
        <div style={{ position: "absolute", right: 150, top: 300, textAlign: "right", direction: "rtl" }}>
          <div
            style={{
              fontFamily: F.latin,
              fontWeight: 700,
              fontSize: 132,
              color: C.white,
              direction: "ltr",
              letterSpacing: 2,
              opacity: life(f, 0.7, 10),
              translate: `${(1 - prog(f, 0.7, 1.2)) * 60}px 0px`,
              textShadow: `0 0 30px ${T}88`,
            }}
          >
            {TEXT.vascu}
          </div>
          <div style={{ height: 3, width: 620 * prog(f, 1.0, 1.6), background: `linear-gradient(270deg, ${T}, transparent)`, marginLeft: "auto", boxShadow: `0 0 10px ${T}` }} />
          <div style={{ fontFamily: F.body, fontWeight: 600, fontSize: 44, color: T, marginTop: 14, opacity: life(f, 1.1, 10) }}>كاشف الأوردة الذكي</div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 16, justifyContent: "flex-start", marginTop: 46, width: 720, direction: "rtl" }}>
            {chips.map((c, i) => (
              <Chip key={c.t} text={c.t} latin={c.latin} a={1.6 + i * 0.28} b={10} color={T} size={34} />
            ))}
          </div>
        </div>
      </GlitchIn>
      <Grain opacity={0.05} />
      {!has("vascu_bot_01.jpg") && <DraftBadge missing={["vascu_bot_01.jpg"]} />}
    </AbsoluteFill>
  );
};

// ───────────────────────── MG-V2: الأشعة داخل الجلد ─────────────────────────
export const V2: React.FC = () => {
  const f = useCurrentFrame();
  // مقطع عرضي: X من 160 إلى 1160
  const X0 = 150, X1 = 1150, SKIN = 430, TISSUE = 520, BOTTOM = 900;
  const VX = 700, VY = 640, VR = 70;
  const build = prog(f, 0, 0.7);
  const rays = [260, 380, 500, 620, 700, 780, 900, 1020];
  const rayP = prog(f, 1.2, 2.6, (x) => x);
  const absorb = prog(f, 2.8, 3.4);
  const cam = prog(f, 3.4, 4.1);
  const veins = useMemo(() => veinTree("v2cam", 0, 0, 560, 380, 2), []);
  const layer = (y: number, h: number, c1: string, c2: string, k: number) => (
    <rect x={X0} y={y} width={(X1 - X0) * clamp01(build * 1.5 - k * 0.2)} height={h} fill={`url(#${c1})`} stroke={c2} strokeWidth={1.5} />
  );
  return (
    <AbsoluteFill>
      <TechBg accent={T} glowX={35} glowY={55} />
      <GlitchIn>
        <svg width={W} height={H} style={{ position: "absolute" }}>
          <defs>
            <linearGradient id="skin" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#c99a7a" />
              <stop offset="1" stopColor="#a8765a" />
            </linearGradient>
            <linearGradient id="tis" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#7a3f3a" stopOpacity="0.85" />
              <stop offset="1" stopColor="#3a1820" stopOpacity="0.9" />
            </linearGradient>
            <linearGradient id="fat" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#d8b27a" stopOpacity="0.55" />
              <stop offset="1" stopColor="#8a6a3a" stopOpacity="0.55" />
            </linearGradient>
            <radialGradient id="vein">
              <stop offset="0" stopColor="#2a0f2a" />
              <stop offset="1" stopColor="#5a1530" />
            </radialGradient>
            <filter id="glowR">
              <feGaussianBlur stdDeviation="3" result="b" />
              <feMerge>
                <feMergeNode in="b" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
          </defs>
          {layer(SKIN, TISSUE - SKIN, "skin", "#e8c0a0", 0)}
          {layer(TISSUE, 120, "fat", "#d8b27a55", 1)}
          {layer(TISSUE + 120, BOTTOM - TISSUE - 120, "tis", "#7a3f3a", 2)}
          {/* الوريد */}
          <circle cx={VX} cy={VY + 60} r={VR * prog(f, 0.4, 0.9)} fill="url(#vein)" stroke={interpolate(absorb, [0, 1], [0, 1]) > 0 ? T : "#8a2a4a"} strokeWidth={2 + absorb * 3} filter={absorb > 0 ? "url(#glowR)" : undefined} />
          {/* الجهاز فوق الجلد */}
          <g opacity={prog(f, 0.8, 1.2)}>
            <rect x={560} y={200} width={280} height={110} rx={18} fill="#0d1f3a" stroke={T} strokeWidth={2} />
            <rect x={640} y={310} width={120} height={18} rx={6} fill={T} opacity={0.4 + 0.6 * clamp01(rayP * 3)} filter="url(#glowR)" />
            <text x={700} y={268} textAnchor="middle" fill={C.white} fontFamily={F.latin} fontWeight={700} fontSize={34}>
              {TEXT.vascu}
            </text>
          </g>
          {/* الأشعة */}
          {rays.map((rx, i) => {
            const hitsVein = Math.abs(rx - VX) < VR;
            const endY = hitsVein ? VY + 60 - Math.sqrt(VR * VR - (rx - VX) ** 2) : 790;
            const startY = 330;
            const p = clamp01(rayP * 1.4 - i * 0.04);
            const y2 = startY + (endY - startY) * p;
            const back = !hitsVein ? clamp01((rayP - 0.55) / 0.45) : 0;
            return (
              <g key={i} filter="url(#glowR)">
                <path
                  d={`M${700 + (rx - 700) * 0.25},${startY} L${rx},${y2}`}
                  stroke="#ff3b3b"
                  strokeWidth={4}
                  strokeDasharray="14 10"
                  strokeDashoffset={-f * 4}
                  opacity={p > 0 ? 0.9 * (1 - absorb * (hitsVein ? 0 : 0.3)) : 0}
                />
                {back > 0 && <path d={`M${rx},790 L${rx + (700 - rx) * 0.15 * back},${790 - 460 * back}`} stroke="#ff8a6a" strokeWidth={2.5} strokeDasharray="8 10" opacity={0.6} />}
                {hitsVein && p >= 1 && <circle cx={rx} cy={endY} r={6 + absorb * 8} fill="#ff3b3b" opacity={0.8 * (1 - absorb)} />}
              </g>
            );
          })}
          {/* التسميات */}
          <Leader x1={X0 + 60} y1={SKIN + 30} x2={X0 + 10} y2={SKIN - 70} p={prog(f, 0.6, 1.0)} color={T} elbow={false} />
          <Leader x1={X0 + 60} y1={TISSUE + 230} x2={X0 + 10} y2={TISSUE + 330} p={prog(f, 0.75, 1.15)} color={T} elbow={false} />
          <Leader x1={VX + VR * 0.7} y1={VY + 60 + VR * 0.7} x2={VX + 260} y2={VY + 260} p={prog(f, 0.9, 1.3)} color={T} />
        </svg>
        {[
          { x: X0 - 10, y: SKIN - 120, t: "الجلد", a: 0.7 },
          { x: X0 - 10, y: TISSUE + 330, t: "الأنسجة", a: 0.85 },
          { x: VX + 270, y: VY + 230, t: "الوريد", a: 1.0 },
        ].map((l) => (
          <div key={l.t} style={{ position: "absolute", left: l.x, top: l.y, fontFamily: F.body, fontWeight: 600, fontSize: 38, color: C.white, opacity: life(f, l.a, 10) }}>
            {l.t}
          </div>
        ))}
        <div style={{ position: "absolute", left: 880, top: 205, fontFamily: F.body, fontWeight: 600, fontSize: 34, color: "#ff6b6b", opacity: life(f, 1.3, 10), direction: "rtl" }}>
          أشعة تحت حمراء قريبة <span style={{ fontFamily: F.latin }}>(NIR)</span>
        </div>
        <div style={{ position: "absolute", left: X0, top: 935, width: X1 - X0, textAlign: "center", fontFamily: F.body, fontWeight: 800, fontSize: 40, color: T, opacity: life(f, 3.0, 10), direction: "rtl" }}>
          الدم يمتص الأشعة أكثر ⇐ يظهر الوريد داكنًا
        </div>
        {/* رؤية الكاميرا */}
        <div
          style={{
            position: "absolute",
            right: 110,
            top: 300,
            width: 560,
            height: 380,
            opacity: cam,
            translate: `${(1 - cam) * 80}px 0px`,
            background: "radial-gradient(ellipse at 50% 50%, #8a8a8a, #4a4a4a)",
            borderRadius: 8,
            overflow: "hidden",
          }}
        >
          <svg width={560} height={380} style={{ position: "absolute" }}>
            {veins.map((v, i) => (
              <path key={i} d={smoothPath(v.pts)} stroke="#1a1a1a" strokeWidth={v.w * 22} fill="none" strokeLinecap="round" opacity={0.75 * prog(f, 3.6 + i * 0.05, 4.4)} style={{ filter: "blur(3px)" }} />
            ))}
          </svg>
        </div>
        <svg width={W} height={H} style={{ position: "absolute" }}>
          <Brackets x={W - 110 - 560 - 16} y={284} w={592} h={412} p={cam} color={T} />
        </svg>
        <div style={{ position: "absolute", right: 110, top: 220, width: 560, textAlign: "right", fontFamily: F.body, fontWeight: 600, fontSize: 38, color: C.white, opacity: cam, direction: "rtl" }}>
          رؤية الكاميرا
        </div>
      </GlitchIn>
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};

/** مخطط الأوردة الإجرائي على خلفية «جلد بالأشعة» (بديل الصورة الخام). */
const ProceduralRaw: React.FC<{ w: number; h: number; seed: string }> = ({ w, h, seed }) => {
  const veins = useMemo(() => veinTree(seed, 0, 0, w, h, 2), [seed, w, h]);
  return (
    <svg width={w} height={h}>
      <defs>
        <radialGradient id={`rawbg${seed}`}>
          <stop offset="0" stopColor="#9a9a9a" />
          <stop offset="1" stopColor="#555" />
        </radialGradient>
        <filter id={`rawn${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="3" seed={3} />
          <feColorMatrix type="saturate" values="0" />
          <feComponentTransfer>
            <feFuncA type="linear" slope="0.35" />
          </feComponentTransfer>
          <feBlend in2="SourceGraphic" mode="multiply" />
        </filter>
      </defs>
      <rect width={w} height={h} fill={`url(#rawbg${seed})`} filter={`url(#rawn${seed})`} />
      {veins.map((v, i) => (
        <path key={i} d={smoothPath(v.pts)} stroke="#2a2a2a" strokeWidth={v.w * 26} fill="none" strokeLinecap="round" opacity={0.55} style={{ filter: "blur(5px)" }} />
      ))}
    </svg>
  );
};

// ───────────────────────── MG-V3: خط معالجة الذكاء الاصطناعي ─────────────────────────
export const V3: React.FC = () => {
  const f = useCurrentFrame();
  const PW = 380, PH = 300, GAP = 70, Y = 330;
  const total = 4 * PW + 3 * GAP;
  const x0 = (W - total) / 2;
  const real = has("vascu_camera_raw.jpg");
  const stages = [
    { t: "صورة خام", filter: "grayscale(1)" },
    { t: "تحسين التباين", filter: "grayscale(1) contrast(2.4) brightness(1.1)" },
    { t: "تقسيم المسارات", filter: "url(#seg)" },
    { t: "أوردة مضيئة", filter: "url(#glowv)" },
  ];
  const veins = useMemo(() => veinTree("v3", 0, 0, PW, PH, 2), []);
  const finalP = prog(f, 3.6, 4.4, easeInOut);
  const Content: React.FC<{ i: number }> = ({ i }) =>
    real ? (
      <Img src={src("vascu_camera_raw.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: stages[i].filter }} />
    ) : i < 2 ? (
      <div style={{ filter: stages[i].filter, width: PW, height: PH }}>
        <ProceduralRaw w={PW} h={PH} seed="v3" />
      </div>
    ) : (
      <svg width={PW} height={PH} style={{ background: i === 2 ? "#000" : "#06101e" }}>
        {veins.map((v, k) => (
          <path
            key={k}
            d={smoothPath(v.pts)}
            stroke={i === 2 ? "#fff" : T}
            strokeWidth={v.w * (i === 2 ? 14 : 10)}
            fill="none"
            strokeLinecap="round"
            style={{ filter: i === 3 ? `drop-shadow(0 0 8px ${T}) drop-shadow(0 0 16px ${T})` : undefined }}
          />
        ))}
      </svg>
    );
  return (
    <AbsoluteFill>
      <TechBg accent={T} />
      {/* فلاتر SVG تعمل على الصورة الحقيقية */}
      <svg width={0} height={0} style={{ position: "absolute" }}>
        <filter id="seg">
          <feColorMatrix type="saturate" values="0" />
          <feComponentTransfer>
            <feFuncR type="linear" slope="-3.2" intercept="2.1" />
            <feFuncG type="linear" slope="-3.2" intercept="2.1" />
            <feFuncB type="linear" slope="-3.2" intercept="2.1" />
          </feComponentTransfer>
          <feComponentTransfer>
            <feFuncR type="discrete" tableValues="0 0 1 1" />
            <feFuncG type="discrete" tableValues="0 0 1 1" />
            <feFuncB type="discrete" tableValues="0 0 1 1" />
          </feComponentTransfer>
        </filter>
        <filter id="glowv">
          <feColorMatrix type="saturate" values="0" />
          <feComponentTransfer>
            <feFuncR type="linear" slope="-3.2" intercept="2.1" />
            <feFuncG type="linear" slope="-3.2" intercept="2.1" />
            <feFuncB type="linear" slope="-3.2" intercept="2.1" />
          </feComponentTransfer>
          <feComponentTransfer result="m">
            <feFuncR type="discrete" tableValues="0 0 1 1" />
            <feFuncG type="discrete" tableValues="0 0 1 1" />
            <feFuncB type="discrete" tableValues="0 0 1 1" />
          </feComponentTransfer>
          <feColorMatrix in="m" type="matrix" values="0 0 0 0 0  0 0.9 0 0 0  0 0 1 0 0  0 0 0 1 0" result="c" />
          <feGaussianBlur in="c" stdDeviation="6" result="b" />
          <feMerge>
            <feMergeNode in="b" />
            <feMergeNode in="c" />
          </feMerge>
        </filter>
      </svg>
      <GlitchIn>
        <HudTitle text="الذكاء الاصطناعي يحدد مسار الوريد" a={0.1} b={10} x={x0} y={150} color={T} />
        {stages.map((s, k) => {
          // RTL: المرحلة الأولى في اليمين
          const i = k;
          const x = x0 + total - PW - i * (PW + GAP);
          const a = 0.3 + i * 0.85;
          const p = prog(f, a, a + 0.5);
          const isLast = i === 3;
          const zoom = isLast ? finalP : 0;
          const fx = interpolate(zoom, [0, 1], [x, (W - PW * 1.9) / 2]);
          const fy = interpolate(zoom, [0, 1], [Y, 250]);
          const sc = interpolate(zoom, [0, 1], [1, 1.9]);
          const dim = !isLast ? 1 - finalP * 0.8 : 1;
          return (
            <React.Fragment key={s.t}>
              <div
                style={{
                  position: "absolute",
                  left: fx,
                  top: fy,
                  width: PW,
                  height: PH,
                  transformOrigin: "0 0",
                  scale: String(sc),
                  opacity: p * dim,
                  translate: `0px ${(1 - p) * 30}px`,
                  border: `1.5px solid ${T}`,
                  borderRadius: 6,
                  overflow: "hidden",
                  boxShadow: `0 0 24px ${T}44`,
                  zIndex: isLast ? 5 : 1,
                }}
              >
                <Content i={i} />
              </div>
              <div
                style={{
                  position: "absolute",
                  left: x,
                  top: Y + PH + 26,
                  width: PW,
                  textAlign: "center",
                  fontFamily: F.body,
                  fontWeight: 600,
                  fontSize: 32,
                  color: C.white,
                  opacity: p * (1 - finalP),
                  direction: "rtl",
                }}
              >
                <span style={{ color: T, fontFamily: F.latin, marginInlineEnd: 10 }}>{i + 1}</span>
                {s.t}
              </div>
              {i > 0 && (
                <svg width={W} height={H} style={{ position: "absolute", opacity: 1 - finalP }}>
                  <Leader x1={x + PW + GAP - 8} y1={Y + PH / 2} x2={x + 10} y2={Y + PH / 2} p={prog(f, a - 0.35, a)} color={T} elbow={false} />
                </svg>
              )}
            </React.Fragment>
          );
        })}
        {/* شبكة عصبية صغيرة تنبض */}
        <NeuralNet x={W / 2 - 130} y={800} f={f} opacity={(1 - finalP) * prog(f, 0.8, 1.4)} />
        <div
          style={{
            position: "absolute",
            top: 860,
            width: "100%",
            textAlign: "center",
            fontFamily: F.body,
            fontWeight: 800,
            fontSize: 46,
            color: T,
            opacity: finalP,
            direction: "rtl",
            textShadow: `0 0 20px ${T}`,
          }}
        >
          ✓ تم تحديد مسار الوريد
        </div>
      </GlitchIn>
      <Grain opacity={0.05} />
      {!real && <DraftBadge missing={["vascu_camera_raw.jpg"]} />}
    </AbsoluteFill>
  );
};

const NeuralNet: React.FC<{ x: number; y: number; f: number; opacity: number }> = ({ x, y, f, opacity }) => {
  const layers = [3, 5, 5, 2];
  const pos = layers.map((n, l) => Array.from({ length: n }, (_, i) => [l * 85, (i - (n - 1) / 2) * 26] as Pt));
  return (
    <svg width={300} height={160} style={{ position: "absolute", left: x, top: y, opacity }} viewBox="-20 -80 300 160">
      {pos.slice(0, -1).map((L, l) =>
        L.map((a, i) =>
          pos[l + 1].map((b, j) => {
            const pulse = 0.5 + 0.5 * Math.sin(f / 4 - l * 1.3 + i + j);
            return <line key={`${l}${i}${j}`} x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={T} strokeWidth={1} opacity={0.15 + 0.5 * pulse} />;
          }),
        ),
      )}
      {pos.flat().map((p, k) => (
        <circle key={k} cx={p[0]} cy={p[1]} r={6} fill={C.lapisDeep} stroke={T} strokeWidth={2} opacity={0.6 + 0.4 * Math.sin(f / 5 + k)} />
      ))}
    </svg>
  );
};

/** محتوى الشاشة (1280×720): فيديو العرض الحقيقي + خريطة الأوردة + ✓ */
const ScreenContent: React.FC = () => {
  const f = useCurrentFrame();
  const SW = 1280, SH = 720;
  const veins = useMemo(() => veinTree("v4", 80, 120, SW - 160, SH - 240, 2), []);
  const mapP = prog(f, 0.9, 2.2, (x) => x);
  const ok = prog(f, 2.8, 3.2);
  const realVid = has("vascu_bot_demo.mp4");
  return (
    <div style={{ width: SW, height: SH, position: "relative", background: "#0a0f18", overflow: "hidden" }}>
      <RealVideo
        name="vascu_bot_demo.mp4"
        fallback={<div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse 80% 70% at 50% 55%, #b98c72, #6a4a3a 80%, #2a1a14)" }} />}
        style={{ position: "absolute", inset: 0, filter: "grayscale(0.6) contrast(1.2)" }}
      />
      <svg width={SW} height={SH} style={{ position: "absolute" }}>
        {veins.map((v, i) => (
          <path
            key={i}
            d={smoothPath(v.pts)}
            stroke={T}
            strokeWidth={v.w * 16}
            fill="none"
            strokeLinecap="round"
            pathLength={1}
            strokeDasharray={1}
            strokeDashoffset={1 - clamp01(mapP * 1.3 - v.depth * 0.3)}
            style={{ filter: `drop-shadow(0 0 10px ${T}) drop-shadow(0 0 22px ${T})` }}
            opacity={0.95}
          />
        ))}
        <Brackets x={40} y={40} w={SW - 80} h={SH - 80} p={prog(f, 0.2, 0.8)} color={T} len={70} stroke={4} />
        <ScanLine x={40} y={40} w={SW - 80} h={SH - 80} p={prog(f, 0.5, 1.8, (x) => x)} color={T} />
      </svg>
      <div style={{ position: "absolute", left: 70, top: 60, fontFamily: F.latin, fontWeight: 700, fontSize: 34, color: T, letterSpacing: 2 }}>
        {TEXT.vascu} · VEIN MAP
      </div>
      <div
        style={{
          position: "absolute",
          left: "50%",
          bottom: 70,
          translate: `-50% ${(1 - ok) * 30}px`,
          opacity: ok,
          padding: "14px 34px",
          background: "rgba(4,20,30,0.85)",
          border: `2px solid ${T}`,
          borderRadius: 10,
          fontFamily: F.body,
          fontWeight: 800,
          fontSize: 48,
          color: C.white,
          direction: "rtl",
          whiteSpace: "nowrap",
          boxShadow: `0 0 30px ${T}88`,
        }}
      >
        <span style={{ color: "#3ef07a" }}>✓</span> تم تحديد الوريد
      </div>
      {!realVid && <DraftBadge missing={["vascu_bot_demo.mp4"]} style={{ left: "auto", right: 20, top: 20 }} />}
    </div>
  );
};

// ───────────────────────── MG-V4: الشاشة الجانبية (مركّبة) ─────────────────────────
export const V4: React.FC = () => {
  const f = useCurrentFrame();
  const o = prog(f, 0, 0.3);
  return (
    <AbsoluteFill>
      <CornerPin w={1280} h={720} dst={PINS.vascuScreen} style={{ opacity: o, boxShadow: `0 0 40px ${T}66` }}>
        <ScreenContent />
      </CornerPin>
    </AbsoluteFill>
  );
};

/** MG-V4-flat: الشاشة نفسها بكادر كامل (للفلاش في S7-02 ولأي بديل). */
export const V4Flat: React.FC = () => (
  <AbsoluteFill style={{ background: C.lapisDeep }}>
    <div style={{ position: "absolute", left: 0, top: 0, width: 1280, height: 720, scale: "1.5", transformOrigin: "0 0" }}>
      <ScreenContent />
    </div>
  </AbsoluteFill>
);

// ───────────────────────── MG-V5: البردية ⇐ شبكة الأوردة ─────────────────────────
export const V5: React.FC = () => {
  const f = useCurrentFrame();
  const N = 24;
  const cx = 960, cy = 520;
  const { chans, veins } = useMemo(() => {
    // قنوات «البردية»: خطوط تنطلق من القلب في كل الاتجاهات (أسلوب رسم طبي قديم)
    const chans: Pt[][] = [];
    for (let k = 0; k < 10; k++) {
      const a = (k / 10) * Math.PI * 2 + 0.2;
      const len = 330 + (k % 3) * 70;
      const pts: Pt[] = [];
      for (let i = 0; i <= 10; i++) {
        const u = i / 10;
        pts.push([cx + Math.cos(a) * (90 + len * u) * 1.6, cy + Math.sin(a) * (70 + len * u) * 0.9 + Math.sin(u * 5 + k) * 14]);
      }
      chans.push(resample(pts, N));
    }
    const tree = veinTree("v5", 260, 200, 1400, 640, 3).slice(0, 10);
    const veins = tree.map((v) => resample(v.pts, N));
    while (veins.length < chans.length) veins.push(veins[veins.length % 3]);
    return { chans, veins };
  }, []);
  const draw = prog(f, 0, 0.6, (x) => x);
  const m = prog(f, 0.6, 1.5, easeInOut);
  const out = 1 - prog(f, 1.75, 2.0);
  const col = (a: string, b: string, t: number) => {
    const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16));
    const pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
    return `rgb(${pa.map((v, i) => Math.round(v + (pb[i] - v) * t)).join(",")})`;
  };
  const stroke = col(C.goldLight, "#1E90FF", m);
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 60% at 50% 50%, rgba(0,0,0,${0.25 + m * 0.35}), transparent)` }} />
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <defs>
          <filter id="v5g">
            <feGaussianBlur stdDeviation="5" result="b" />
            <feMerge>
              <feMergeNode in="b" />
              <feMergeNode in="b" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>
        {chans.map((c, k) => {
          const pts = c.map((p, i) => [p[0] + (veins[k][i][0] - p[0]) * m, p[1] + (veins[k][i][1] - p[1]) * m] as Pt);
          return (
            <path
              key={k}
              d={smoothPath(pts)}
              stroke={stroke}
              strokeWidth={4 + m * 3}
              fill="none"
              strokeLinecap="round"
              pathLength={1}
              strokeDasharray={1}
              strokeDashoffset={1 - clamp01(draw * 1.4 - k * 0.04)}
              filter="url(#v5g)"
            />
          );
        })}
        {/* القلب في المنتصف يتلاشى مع التحول */}
        <path
          d={`M${cx},${cy + 55} C${cx - 90},${cy} ${cx - 70},${cy - 60} ${cx},${cy - 25} C${cx + 70},${cy - 60} ${cx + 90},${cy} ${cx},${cy + 55} Z`}
          fill="none"
          stroke={stroke}
          strokeWidth={4}
          opacity={draw * (1 - m)}
          filter="url(#v5g)"
        />
      </svg>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 50%, ${C.tech}55, transparent 60%)`, opacity: Math.sin(m * Math.PI) * 0.8, mixBlendMode: "screen" }} />
    </AbsoluteFill>
  );
};

