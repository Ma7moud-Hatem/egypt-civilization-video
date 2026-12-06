/** الشمس — MG-S1 (أبو سمبل) · MG-S0 (قوس الشمس + بنبان) · MG-S2 … MG-S6 (Solar Guard، كهرماني #FFB020). */
import React from "react";
import { AbsoluteFill, Img, interpolate, useCurrentFrame } from "remotion";
import { C, F, FPS, H, W } from "../theme";
import { TEXT } from "../config";
import { Grain, LightLeak, TechBg, Vignette } from "../lib/Fx";
import { Brackets, Chip, HudTitle, Leader } from "../lib/Hud";
import { arNum, clamp01, easeInOut, life, prog } from "../lib/anim";
import { DraftBadge, RealVideo, has, src } from "../lib/Real";
import { EgyptMap, PLACES, Pin, projectionFor } from "../lib/EgyptMap";
import { PART_ANCHORS, SolarRig } from "../lib/SolarRig";

const S = C.solar;

// ───────────────────────── MG-S1: مقطع أبو سمبل ─────────────────────────
export const S1: React.FC = () => {
  const f = useCurrentFrame();
  const build = prog(f, 0, 0.8);
  const beam = prog(f, 0.9, 2.6, easeInOut);
  const glow = prog(f, 2.5, 3.0);
  // الصخر من 520 إلى 1820، المدخل عند x=600، قدس الأقداس عند x=1600
  const GY = 760; // مستوى الأرض/الممر
  const EX = 620, SX = 1600;
  const beamX = EX + (SX - EX) * beam;
  const sunY = interpolate(beam, [0, 1], [720, 690]);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #0b1f4b 0%, #4a3a6a 45%, #e89a4a 75%, #f5c070 100%)" }} />
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <defs>
          <linearGradient id="rock" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#c98e55" />
            <stop offset="1" stopColor="#7a4e2a" />
          </linearGradient>
          <linearGradient id="beamG" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#fff6d0" stopOpacity="0.95" />
            <stop offset="1" stopColor={C.goldLight} stopOpacity="0.85" />
          </linearGradient>
          <radialGradient id="sunG">
            <stop offset="0" stopColor="#fffbe8" />
            <stop offset="0.4" stopColor="#ffd56a" />
            <stop offset="1" stopColor="#ff9a30" stopOpacity="0" />
          </radialGradient>
          <filter id="bl">
            <feGaussianBlur stdDeviation="6" />
          </filter>
        </defs>
        {/* الشمس عند الأفق (شرقًا) */}
        <circle cx={170} cy={sunY} r={150} fill="url(#sunG)" opacity={build} />
        {/* النيل والأرض */}
        <rect x={0} y={GY + 40} width={W} height={H - GY} fill="#3a2a1a" opacity={build} />
        <rect x={0} y={GY + 40} width={520} height={30} fill="#2a6a8a" opacity={0.8 * build} />
        {/* الجبل (مقطع) */}
        <path
          d={`M520,${GY + 40} L560,420 L700,330 L980,280 L1300,300 L1600,340 L1820,420 L1880,${GY + 40} Z`}
          fill="url(#rock)"
          stroke="#e0b070"
          strokeWidth={2}
          opacity={build}
          style={{ clipPath: `inset(0 ${(1 - build) * 100}% 0 0)` }}
        />
        {/* الواجهة: ٤ تماثيل جالسة (ظلال) */}
        {[0, 1, 2, 3].map((i) => (
          <g key={i} opacity={build} transform={`translate(${540 + i * 22},${GY - 260 + i * 0})`}>
            <rect x={0} y={60 + i * 30} width={14} height={200 - i * 30} fill="#8a5a30" />
          </g>
        ))}
        {/* الممر والقاعات حتى قدس الأقداس */}
        <g opacity={build}>
          <rect x={EX} y={GY - 70} width={SX - EX + 40} height={70} fill="#2a1a10" />
          <rect x={EX + 120} y={GY - 140} width={300} height={140} fill="#2a1a10" />
          <rect x={EX + 520} y={GY - 115} width={240} height={115} fill="#2a1a10" />
          {/* ٤ تماثيل قدس الأقداس */}
          {[0, 1, 2, 3].map((i) => (
            <g key={i} transform={`translate(${SX - 60 + i * 22},${GY - 64})`}>
              <rect x={0} y={0} width={14} height={60} rx={3} fill={i === 3 ? "#3a2a1a" : interpolate(glow, [0, 1], [0, 1]) > 0 ? C.goldLight : "#4a3a2a"} opacity={i === 3 ? 1 : 0.4 + glow * 0.6} />
              <circle cx={7} cy={-6} r={8} fill={i === 3 ? "#3a2a1a" : C.goldLight} opacity={i === 3 ? 1 : 0.3 + glow * 0.7} />
            </g>
          ))}
        </g>
        {/* الشعاع */}
        {beam > 0 && (
          <g>
            <polygon points={`${170},${sunY} ${EX},${GY - 50} ${EX},${GY - 20}`} fill="url(#beamG)" opacity={0.55} filter="url(#bl)" />
            <rect x={EX} y={GY - 50} width={beamX - EX} height={30} fill="url(#beamG)" filter="url(#bl)" />
            <rect x={EX} y={GY - 40} width={beamX - EX} height={10} fill="#fffbe8" />
            <circle cx={beamX} cy={GY - 35} r={22} fill="#fffbe8" filter="url(#bl)" />
          </g>
        )}
        {glow > 0 && <circle cx={SX + 10} cy={GY - 40} r={90 * glow} fill={C.goldLight} opacity={0.45 * glow} filter="url(#bl)" />}
        {/* خط القياس ٦٠ م */}
        <g opacity={prog(f, 0.9, 1.2)}>
          <line x1={EX} x2={beamX} y1={GY + 90} y2={GY + 90} stroke={C.white} strokeWidth={2} />
          <line x1={EX} x2={EX} y1={GY + 76} y2={GY + 104} stroke={C.white} strokeWidth={2} />
          <line x1={beamX} x2={beamX} y1={GY + 76} y2={GY + 104} stroke={C.white} strokeWidth={2} />
        </g>
      </svg>
      <div style={{ position: "absolute", left: (EX + beamX) / 2 - 150, top: GY + 108, width: 300, textAlign: "center", fontFamily: F.title, fontWeight: 700, fontSize: 60, color: C.white, opacity: prog(f, 0.9, 1.2), direction: "rtl" }}>
        {arNum(Math.round(60 * beam))} مترًا
      </div>
      <div style={{ position: "absolute", right: 120, top: 90, textAlign: "right", direction: "rtl", opacity: life(f, 0.2, 10) }}>
        <div style={{ fontFamily: F.title, fontWeight: 700, fontSize: 76, color: C.white, textShadow: "0 3px 20px rgba(0,0,0,0.5)" }}>معبد أبو سمبل</div>
        <div style={{ height: 3, width: 380 * prog(f, 0.4, 1.0), background: `linear-gradient(270deg, ${C.gold}, transparent)`, marginLeft: "auto" }} />
      </div>
      <div style={{ position: "absolute", right: 120, top: 250, display: "flex", gap: 18, direction: "rtl" }}>
        <Chip text="٢٢ فبراير" a={2.8} b={10} color={C.gold} size={44} />
        <Chip text="٢٢ أكتوبر" a={3.05} b={10} color={C.gold} size={44} />
      </div>
      <div style={{ position: "absolute", left: SX - 120, top: GY - 200, width: 280, textAlign: "center", fontFamily: F.body, fontWeight: 600, fontSize: 32, color: C.goldLight, opacity: life(f, 2.6, 10), direction: "rtl", textShadow: "0 2px 10px #000" }}>
        قدس الأقداس
      </div>
      <Vignette strength={0.45} />
      <Grain opacity={0.06} />
    </AbsoluteFill>
  );
};

// ───────────────────────── MG-S0: قوس الشمس ⇐ خريطة بنبان ─────────────────────────
export const S0: React.FC = () => {
  const f = useCurrentFrame();
  const arc = prog(f, 0.0, 1.6, easeInOut);
  const arcOut = 1 - prog(f, 1.7, 2.0);
  const mapIn = prog(f, 1.8, 2.3);
  // القوس في يسار الكادر (فاطمة في اليمين)
  const cx = 640, cy = 760, R = 470;
  const elev = 15 + 60 * arc; // ارتفاع الشمس بالدرجات
  const ang = Math.PI - (elev * Math.PI) / 180;
  const sx = cx + R * Math.cos(ang), sy = cy - R * Math.sin(ang);
  const view0 = { bbox: [24.5, 21.7, 37.0, 31.9] as [number, number, number, number] };
  const view1 = { bbox: [29.8, 22.0, 35.6, 27.4] as [number, number, number, number] };
  const proj = projectionFor(view0, view1, prog(f, 2.6, 3.6, easeInOut));
  return (
    <AbsoluteFill>
      {/* الجزء الأول: فوق كادر فاطمة */}
      <AbsoluteFill style={{ opacity: arcOut }}>
        <svg width={W} height={H} style={{ position: "absolute" }}>
          <defs>
            <radialGradient id="s0sun">
              <stop offset="0" stopColor="#fffbe8" />
              <stop offset="0.35" stopColor="#ffd56a" />
              <stop offset="1" stopColor={S} stopOpacity="0" />
            </radialGradient>
          </defs>
          <path d={`M${cx - R},${cy} A${R},${R} 0 0 1 ${cx + R},${cy}`} fill="none" stroke={S} strokeWidth={2.5} strokeDasharray="10 12" opacity={0.85} pathLength={1} style={{ strokeDashoffset: 0 }} />
          <line x1={cx - R - 40} x2={cx + R + 40} y1={cy} y2={cy} stroke={`${C.white}88`} strokeWidth={1.5} />
          {/* اللوح والزاوية */}
          <g transform={`translate(${cx},${cy})`}>
            <rect x={-70} y={-8} width={140} height={14} fill="#1d3a7a" stroke={C.white} strokeWidth={2} transform={`rotate(${-elev * 0.5})`} />
            <line x1={0} y1={0} x2={sx - cx} y2={sy - cy} stroke={S} strokeWidth={3} strokeDasharray="6 6" />
            <path d={`M${80},0 A80,80 0 0 0 ${80 * Math.cos(ang)},${-80 * Math.sin(ang)}`} fill="none" stroke={C.white} strokeWidth={2.5} />
          </g>
          <circle cx={sx} cy={sy} r={90} fill="url(#s0sun)" />
          <circle cx={sx} cy={sy} r={28} fill="#fff7d6" />
        </svg>
        <div style={{ position: "absolute", left: cx + 100, top: cy - 120, fontFamily: F.latin, fontWeight: 700, fontSize: 54, color: C.white, textShadow: "0 2px 12px #000" }}>
          {Math.round(elev)}°
        </div>
        <div style={{ position: "absolute", left: cx - R, top: cy + 30, display: "flex", gap: 14, direction: "rtl" }}>
          <Chip text="زاوية السقوط" a={0.3} b={10} color={S} size={32} />
          <Chip text="ساعات السطوع" a={0.6} b={10} color={S} size={32} />
        </div>
      </AbsoluteFill>
      {/* الجزء الثاني: خريطة مصر ⇐ أسوان/بنبان */}
      <AbsoluteFill style={{ opacity: mapIn, clipPath: `circle(${mapIn * 130}% at ${(sx / W) * 100}% ${(sy / H) * 100}%)` }}>
        <AbsoluteFill style={{ background: `radial-gradient(ellipse at 55% 55%, ${C.lapis}, ${C.lapisDeep} 70%)` }} />
        <EgyptMap proj={proj} draw={prog(f, 1.9, 2.8)} nile={prog(f, 2.2, 3.0)} accent={C.gold}>
          <Pin proj={proj} at={PLACES.benban} label="مجمع بنبان" sub="أسوان" p={prog(f, 3.0, 3.4)} color={S} side="right" size={52} />
          <Pin proj={proj} at={PLACES.cairo} label="القاهرة" p={prog(f, 2.4, 2.7) * (1 - prog(f, 2.9, 3.2))} color={C.gold} size={34} />
        </EgyptMap>
        <Vignette strength={0.5} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** خلفية الشمس الدافئة للمشاهد التقنية لسولار جارد. */
const SolarBg: React.FC = () => (
  <>
    <TechBg accent={S} glowX={55} glowY={45} />
    <LightLeak color={S} opacity={0.22} seed={3} />
  </>
);

// ───────────────────────── MG-S2: كشف النموذج ─────────────────────────
export const S2: React.FC = () => {
  const f = useCurrentFrame();
  const flare = interpolate(f, [0, 3, 14], [0, 1, 0], { extrapolateRight: "clamp" });
  const inP = prog(f, 0.1, 0.8);
  const real = has("solar_guard_01.jpg");
  return (
    <AbsoluteFill>
      <SolarBg />
      <div
        style={{
          position: "absolute",
          left: 130,
          top: 200,
          width: 860,
          height: 640,
          opacity: inP,
          scale: String(interpolate(inP, [0, 1], [0.9, 1]) + prog(f, 0, 4, (x) => x) * 0.04),
          borderRadius: 14,
          overflow: "hidden",
          boxShadow: `0 30px 80px rgba(0,0,0,0.55), 0 0 40px ${S}33`,
        }}
      >
        {real ? (
          <Img src={src("solar_guard_01.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        ) : (
          <svg width={860} height={640} style={{ background: "#0d1530" }}>
            <SolarRig x={-40} y={20} scale={0.94} brush={0.15 + 0.7 * prog(f, 0.6, 3.6, easeInOut)} frame={f} id="s2" />
          </svg>
        )}
      </div>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <Brackets x={110} y={180} w={900} h={680} p={prog(f, 0.4, 1.0)} color={S} />
      </svg>
      <div style={{ position: "absolute", right: 140, top: 320, textAlign: "right", direction: "rtl" }}>
        <div style={{ fontFamily: F.latin, fontWeight: 700, fontSize: 124, color: C.white, direction: "ltr", opacity: life(f, 0.5, 10), translate: `${(1 - prog(f, 0.5, 1.0)) * 60}px 0px`, textShadow: `0 0 30px ${S}88` }}>
          {TEXT.solar}
        </div>
        <div style={{ height: 3, width: 640 * prog(f, 0.8, 1.4), background: `linear-gradient(270deg, ${S}, transparent)`, marginLeft: "auto", boxShadow: `0 0 10px ${S}` }} />
        <div style={{ fontFamily: F.body, fontWeight: 600, fontSize: 46, color: S, marginTop: 18, opacity: life(f, 1.0, 10) }}>تنظيف ذكي عند الحاجة فقط</div>
        <div style={{ display: "flex", gap: 16, marginTop: 40, direction: "rtl" }}>
          <Chip text="آلي بالكامل" a={1.6} b={10} color={S} />
          <Chip text="بلا تدخل بشري" a={1.9} b={10} color={S} />
        </div>
      </div>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 30% 40%, #fff, ${S} 30%, transparent 70%)`, opacity: flare, mixBlendMode: "screen" }} />
      <Grain opacity={0.05} />
      {!real && <DraftBadge missing={["solar_guard_01.jpg"]} />}
    </AbsoluteFill>
  );
};

// ───────────────────────── MG-S3: الغبار ⇐ الكفاءة ⇐ بدء التنظيف ─────────────────────────
export const S3: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const dust = prog(f, 0.2, 2.6, (x) => x);
  const clean = prog(f, 3.3, 4.6, easeInOut);
  // منحنى الكفاءة: ١٠٠ ⇐ ٧٢ ثم يعود ١٠٠ بعد التنظيف
  const effAt = (tt: number) => (tt < 3.3 ? 100 - 28 * clamp01((tt - 0.2) / 2.6) ** 1.2 : 72 + 28 * clamp01((tt - 3.3) / 1.3));
  const GX = 1040, GY = 300, GW = 760, GH = 420;
  const TH = 85; // حد التنظيف
  const yOf = (v: number) => GY + GH - ((v - 60) / 45) * GH;
  const xOf = (tt: number) => GX + (tt / 5) * GW;
  const pts: string[] = [];
  for (let k = 0; k <= Math.min(t, 5) * 12; k++) {
    const tt = k / 12;
    pts.push(`${xOf(tt).toFixed(1)},${yOf(effAt(tt)).toFixed(1)}`);
  }
  const crossed = t >= 1.95;
  const alert = crossed ? 0.6 + 0.4 * Math.sin(f / 2) : 0;
  const realCurrent = has("solar_current.png");
  return (
    <AbsoluteFill>
      <SolarBg />
      <HudTitle text="مستشعر التيار يراقب الإنتاج" a={0.1} b={10} x={120} y={110} color={S} />
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <SolarRig x={80} y={260} scale={0.86} brush={clean} cleaned={clean} dust={dust} spray={clean > 0 && clean < 0.95 ? 1 : 0} shine={prog(f, 4.5, 5.0)} frame={f} id="s3" />
        {!realCurrent && (
          <g>
            {/* المحاور */}
            <line x1={GX} y1={GY} x2={GX} y2={GY + GH} stroke={`${C.white}88`} strokeWidth={1.5} />
            <line x1={GX} y1={GY + GH} x2={GX + GW} y2={GY + GH} stroke={`${C.white}88`} strokeWidth={1.5} />
            {[100, 90, 80, 70].map((v) => (
              <g key={v}>
                <line x1={GX} x2={GX + GW} y1={yOf(v)} y2={yOf(v)} stroke={`${C.white}18`} />
                <text x={GX - 14} y={yOf(v) + 8} fill={`${C.white}aa`} fontFamily={F.latin} fontSize={22} textAnchor="end">
                  {v}%
                </text>
              </g>
            ))}
            {/* خط الحد */}
            <line x1={GX} x2={GX + GW} y1={yOf(TH)} y2={yOf(TH)} stroke={C.carnelian} strokeWidth={2.5} strokeDasharray="12 8" />
            <polyline points={pts.join(" ")} fill="none" stroke={S} strokeWidth={4} style={{ filter: `drop-shadow(0 0 8px ${S})` }} />
            {pts.length > 0 && <circle cx={Number(pts[pts.length - 1].split(",")[0])} cy={Number(pts[pts.length - 1].split(",")[1])} r={8} fill="#fff" />}
          </g>
        )}
      </svg>
      {realCurrent && <Img src={src("solar_current.png")} style={{ position: "absolute", left: GX, top: GY, width: GW, height: GH, objectFit: "contain" }} />}
      {!realCurrent && (
        <>
          <div style={{ position: "absolute", left: GX, top: GY - 60, fontFamily: F.body, fontWeight: 600, fontSize: 32, color: C.white, direction: "rtl" }}>
            كفاءة اللوح <span style={{ fontSize: 22, color: `${C.white}88` }}>(رسم توضيحي)</span>
          </div>
          <div style={{ position: "absolute", left: GX + GW - 220, top: yOf(TH) - 46, fontFamily: F.body, fontSize: 26, color: "#ff8a7a", direction: "rtl" }}>حد التنظيف</div>
        </>
      )}
      <div
        style={{
          position: "absolute",
          left: GX + GW / 2 - 240,
          top: GY + GH + 50,
          width: 480,
          whiteSpace: "nowrap",
          textAlign: "center",
          padding: "16px 0",
          borderRadius: 10,
          border: `2px solid ${clean > 0 ? "#3ef07a" : C.carnelian}`,
          background: clean > 0 ? "rgba(20,80,40,0.6)" : `rgba(178,58,46,${0.3 + alert * 0.3})`,
          fontFamily: F.body,
          fontWeight: 800,
          fontSize: 44,
          color: C.white,
          opacity: crossed ? 1 : 0,
          direction: "rtl",
          boxShadow: `0 0 ${20 + alert * 20}px ${clean > 0 ? "#3ef07a" : C.carnelian}`,
        }}
      >
        {clean > 0 ? "▶ بدء التنظيف" : "⚠ الكفاءة انخفضت"}
      </div>
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};

// ───────────────────────── MG-S4: تفكيك النموذج ─────────────────────────
export const S4: React.FC = () => {
  const f = useCurrentFrame();
  const ex = prog(f, 0.3, 1.3, easeInOut);
  const RX = 150, RY = 330, SC = 0.85;
  const parts: { k: keyof typeof PART_ANCHORS; t: string; latin?: boolean; lx: number; ly: number; a: number }[] = [
    { k: "pipe", t: "مواسير رش المياه", lx: 1300, ly: 250, a: 1.0 },
    { k: "railTop", t: "قطاعات V‑Slot", lx: 1300, ly: 380, a: 1.4 },
    { k: "belt", t: "سير GT2 وبكرات", lx: 1300, ly: 510, a: 1.8 },
    { k: "motor", t: "محرك DC · 77 RPM", lx: 1300, ly: 640, a: 2.2 },
    { k: "brush", t: "الفرشاة", lx: 1300, ly: 770, a: 2.6 },
  ];
  return (
    <AbsoluteFill>
      <SolarBg />
      <HudTitle text="التصميم الميكانيكي" a={0.1} b={10} x={120} y={70} color={S} />
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <SolarRig x={RX} y={RY} scale={SC} brush={0.5 + Math.sin(f / 12) * 0.03 * (1 - ex)} explode={ex} frame={f} id="s4" />
        {parts.map((p) => {
          const [ax, ay] = PART_ANCHORS[p.k];
          return <Leader key={p.k} x1={RX + ax * SC} y1={RY + ay * SC} x2={p.lx - 20} y2={p.ly + 26} p={prog(f, p.a, p.a + 0.4)} color={S} />;
        })}
      </svg>
      {parts.map((p) => (
        <div key={p.k} style={{ position: "absolute", left: p.lx, top: p.ly }}>
          <Chip text={p.t} a={p.a + 0.2} b={10} color={S} size={36} />
        </div>
      ))}
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};

// ───────────────────────── MG-S5: الإلكترونيات ─────────────────────────
type Node = { id: string; x: number; y: number; w: number; t: string; sub?: string };
export const S5: React.FC = () => {
  const f = useCurrentFrame();
  const N: Record<string, Node> = {
    esp: { id: "esp", x: 960, y: 520, w: 300, t: "ESP32", sub: "المتحكم الدقيق" },
    drv: { id: "drv", x: 520, y: 330, w: 260, t: "L298N", sub: "مشغل المحركات" },
    mot: { id: "mot", x: 190, y: 330, w: 220, t: "DC Motor", sub: "77 RPM" },
    lim: { id: "lim", x: 520, y: 720, w: 260, t: "Limit Switches", sub: "مفاتيح نهاية" },
    cur: { id: "cur", x: 1400, y: 330, w: 280, t: "Current Sensor", sub: "مستشعر التيار" },
    rel: { id: "rel", x: 1400, y: 720, w: 220, t: "Relay", sub: "ريلاي" },
    pmp: { id: "pmp", x: 1730, y: 720, w: 200, t: "Pump", sub: "مضخة" },
  };
  const links: [string, string, number][] = [
    ["esp", "drv", 0.9],
    ["drv", "mot", 1.2],
    ["lim", "esp", 1.7],
    ["cur", "esp", 2.5],
    ["esp", "rel", 3.2],
    ["rel", "pmp", 3.5],
  ];
  const nodeA: Record<string, number> = { esp: 0.3, drv: 0.8, mot: 1.1, lim: 1.6, cur: 2.4, rel: 3.1, pmp: 3.4 };
  const realBoard = has("solar_guard_board.jpg");
  return (
    <AbsoluteFill>
      <SolarBg />
      {realBoard && <Img src={src("solar_guard_board.jpg")} style={{ position: "absolute", inset: 0, width: W, height: H, objectFit: "cover", opacity: 0.18, filter: "blur(2px) saturate(0.6)" }} />}
      <HudTitle text="التحكم الإلكتروني" a={0.1} b={10} x={120} y={80} color={S} />
      <svg width={W} height={H} style={{ position: "absolute" }}>
        {links.map(([a, b, at]) => {
          const A = N[a], B = N[b];
          const p = prog(f, at, at + 0.35);
          const d = `M${A.x},${A.y} L${A.x + (B.x - A.x) * p},${A.y + (B.y - A.y) * p}`;
          // نبضة إشارة تتحرك
          const q = ((f / FPS - at - 0.35) * 0.9) % 1;
          const live = f / FPS > at + 0.35;
          return (
            <g key={a + b}>
              <path d={d} stroke={S} strokeWidth={2} opacity={0.75} />
              {live && <circle cx={A.x + (B.x - A.x) * q} cy={A.y + (B.y - A.y) * q} r={7} fill="#fff" style={{ filter: `drop-shadow(0 0 8px ${S})` }} />}
            </g>
          );
        })}
      </svg>
      {Object.values(N).map((n) => {
        const o = prog(f, nodeA[n.id], nodeA[n.id] + 0.4);
        const main = n.id === "esp";
        return (
          <div
            key={n.id}
            style={{
              position: "absolute",
              left: n.x - n.w / 2,
              top: n.y - (main ? 80 : 60),
              width: n.w,
              height: main ? 160 : 120,
              opacity: o,
              scale: String(0.9 + 0.1 * o),
              border: `${main ? 2.5 : 1.5}px solid ${S}`,
              borderRadius: 10,
              background: main ? `linear-gradient(180deg, ${S}33, ${C.lapisDeep})` : "rgba(5,13,34,0.85)",
              boxShadow: `0 0 ${main ? 40 : 18}px ${S}44`,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "center",
              gap: 6,
            }}
          >
            <div style={{ fontFamily: F.latin, fontWeight: 700, fontSize: main ? 56 : 34, color: C.white }}>{n.t}</div>
            <div style={{ fontFamily: /[A-Za-z]/.test(n.sub ?? "") ? F.latin : F.body, fontSize: main ? 30 : 24, color: S, direction: /[A-Za-z]/.test(n.sub ?? "") ? "ltr" : "rtl" }}>{n.sub}</div>
          </div>
        );
      })}
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};

// ───────────────────────── MG-S6: التطبيق + الفيديو الحقيقي ─────────────────────────
export const S6: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const moveOn = t >= 0.6;
  const sprayOn = t >= 2.2;
  const tap = (at: number) => interpolate(t, [at, at + 0.08, at + 0.3], [0, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const shine = prog(f, 3.4, 4.0);
  const hasApp = has("solar_guard_app.mp4");
  const missing = ["solar_guard_brush.mp4", "solar_guard_spray.mp4"].filter((n) => !has(n));
  const Btn: React.FC<{ label: string; on: boolean; tp: number }> = ({ label, on, tp }) => (
    <div
      style={{
        position: "relative",
        margin: "0 34px",
        padding: "22px 0",
        borderRadius: 18,
        textAlign: "center",
        fontFamily: F.body,
        fontWeight: 800,
        fontSize: 34,
        color: on ? "#111" : C.white,
        background: on ? S : "rgba(255,255,255,0.08)",
        border: `2px solid ${S}`,
        boxShadow: on ? `0 0 30px ${S}` : "none",
        scale: String(1 - tp * 0.06),
        direction: "rtl",
      }}
    >
      {label} {on ? "· يعمل" : ""}
      {tp > 0 && <div style={{ position: "absolute", left: "50%", top: "50%", width: 90, height: 90, marginLeft: -45, marginTop: -45, borderRadius: "50%", background: "rgba(255,255,255,0.5)", scale: String(0.4 + tp) }} />}
    </div>
  );
  return (
    <AbsoluteFill>
      <SolarBg />
      {/* الفيديو الكبير */}
      <div style={{ position: "absolute", left: 110, top: 150, width: 1160, height: 780, borderRadius: 16, overflow: "hidden", border: `1.5px solid ${S}`, boxShadow: `0 0 40px ${S}33`, background: "#0d1530" }}>
        {!sprayOn ? (
          <RealVideo
            name="solar_guard_brush.mp4"
            fallback={
              <svg width={1160} height={780}>
                <SolarRig x={40} y={80} scale={1.08} brush={moveOn ? prog(f, 0.6, 2.2, easeInOut) * 0.6 : 0} frame={f} id="s6a" dust={0.5} />
              </svg>
            }
          />
        ) : (
          <RealVideo
            name="solar_guard_spray.mp4"
            fallback={
              <svg width={1160} height={780}>
                <SolarRig x={40} y={80} scale={1.08} brush={0.6 + prog(f, 2.2, 3.4) * 0.4} spray={1 - shine} shine={shine} frame={f} id="s6b" />
              </svg>
            }
          />
        )}
        <div style={{ position: "absolute", right: 24, top: 20, padding: "8px 18px", borderRadius: 6, background: "rgba(0,0,0,0.55)", fontFamily: F.body, fontSize: 28, color: S, direction: "rtl" }}>
          {sprayOn ? "الرش" : "حركة الفرشاة"}
        </div>
        <AbsoluteFill style={{ background: "linear-gradient(110deg, transparent 30%, rgba(255,255,255,0.55) 50%, transparent 70%)", translate: `${(shine * 2 - 1) * 1200}px 0px`, opacity: shine > 0 && shine < 1 ? 1 : 0, mixBlendMode: "screen" }} />
      </div>
      {/* الهاتف */}
      <div
        style={{
          position: "absolute",
          right: 150,
          top: 130,
          width: 420,
          height: 820,
          borderRadius: 56,
          background: "#05070c",
          border: "10px solid #1d2230",
          boxShadow: `0 30px 80px rgba(0,0,0,0.6), 0 0 40px ${S}33`,
          overflow: "hidden",
          translate: `${(1 - prog(f, 0, 0.5)) * 160}px 0px`,
        }}
      >
        {hasApp ? (
          <RealVideo name="solar_guard_app.mp4" fallback={null} style={{ objectFit: "contain" }} />
        ) : (
          <div style={{ display: "flex", flexDirection: "column", gap: 26, paddingTop: 90 }}>
            <div style={{ textAlign: "center", fontFamily: F.latin, fontWeight: 700, fontSize: 40, color: C.white }}>{TEXT.solar}</div>
            <div style={{ textAlign: "center", fontFamily: F.body, fontSize: 24, color: `${C.white}99`, marginBottom: 30, direction: "rtl" }}>
              متصل <span style={{ color: "#3ef07a" }}>●</span> Wi‑Fi
            </div>
            <Btn label="الحركة" on={moveOn} tp={tap(0.6)} />
            <Btn label="الرش" on={sprayOn} tp={tap(2.2)} />
            <div style={{ margin: "20px 34px 0", padding: "18px 0", borderRadius: 18, textAlign: "center", fontFamily: F.body, fontWeight: 600, fontSize: 30, color: C.white, border: `2px solid ${C.carnelian}`, direction: "rtl" }}>إيقاف</div>
          </div>
        )}
      </div>
      <Grain opacity={0.05} />
      {missing.length > 0 && <DraftBadge missing={missing} />}
    </AbsoluteFill>
  );
};
