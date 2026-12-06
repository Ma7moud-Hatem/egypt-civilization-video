/** العناوين: MG-T1 · MG-T2 · MG-T3 · MG-P2 (كلها شفافة فوق الصورة — لا شاشات سوداء). */
import React from "react";
import { AbsoluteFill, Img, interpolate, useCurrentFrame } from "remotion";
import { C, F, FPS } from "../theme";
import { TEXT } from "../config";
import { TextDust, DustField } from "../lib/TextDust";
import { clamp01, easeOut, life, prog, shake } from "../lib/anim";
import { DraftBadge, has, src } from "../lib/Real";

/** ظل خلفي ناعم يرفع وضوح النص فوق اللقطة دون أن يصبح شاشة سوداء. */
const Backdrop: React.FC<{ o: number; y?: number; size?: string; strength?: number }> = ({ o, y = 50, size = "60% 38%", strength = 0.55 }) => (
  <AbsoluteFill style={{ opacity: o, background: `radial-gradient(ellipse ${size} at 50% ${y}%, rgba(0,0,0,${strength}) 0%, transparent 100%)` }} />
);

/** انحراف لوني (Chromatic aberration) بفلتر SVG — amt بالبكسل. */
const CaFilter: React.FC<{ id: string; amt: number }> = ({ id, amt }) => (
  <svg width={0} height={0} style={{ position: "absolute" }}>
    <filter id={id} x="-10%" y="-10%" width="120%" height="120%">
      <feColorMatrix in="SourceGraphic" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r" />
      <feOffset in="r" dx={amt} dy={0} result="r2" />
      <feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0" result="g" />
      <feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0" result="b" />
      <feOffset in="b" dx={-amt} dy={0} result="b2" />
      <feBlend in="r2" in2="g" mode="screen" result="rg" />
      <feBlend in="rg" in2="b2" mode="screen" />
    </filter>
  </svg>
);

// ───────────────────────── MG-T0: ظلام + خط ضوء ذهبي (٠:٠٠–٠:٠٢٫٥) ─────────────────────────
export const T0: React.FC = () => {
  const f = useCurrentFrame();
  const draw = prog(f, 0.2, 1.9, (x) => x * x * (3 - 2 * x));
  const pulse = 0.75 + 0.25 * Math.sin(f / 3);
  const out = 1 - prog(f, 2.2, 2.5);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ opacity: out }}>
        <div
          style={{
            position: "absolute",
            top: 539,
            left: 960 - 760 * draw,
            width: 1520 * draw,
            height: 2,
            background: `linear-gradient(90deg, transparent, ${C.gold} 20%, #fff7d6 50%, ${C.gold} 80%, transparent)`,
            boxShadow: `0 0 ${18 * pulse}px ${C.goldLight}, 0 0 ${60 * pulse}px ${C.gold}`,
          }}
        />
        <AbsoluteFill style={{ background: `radial-gradient(ellipse ${30 * draw + 1}% 6% at 50% 50%, ${C.gold}40, transparent 70%)` }} />
        <DustField frame={f} n={30} seed="t0" opacity={draw * 0.5} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ───────────────────────── MG-T1 ─────────────────────────
export const T1: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const gather = prog(f, 0.1, 2.7, (x) => x);
  const sweep = t >= 2.9 && t <= 4.1 ? (t - 2.9) / 1.2 : -1;
  const scatter = prog(f, 4.7, 6.0, (x) => x);
  return (
    <AbsoluteFill>
      <Backdrop o={life(f, 0, 6, 0.8, 0.8)} />
      <DustField frame={f} n={90} seed="t1" opacity={0.7} />
      <TextDust
        seed="t1"
        lines={[
          { text: TEXT.title1[0], font: `700 92px ${F.title}`, y: 480 },
          { text: TEXT.title1[1], font: `700 92px ${F.title}`, y: 610 },
        ]}
        gather={gather}
        sweep={sweep}
        scatter={scatter}
        count={4200}
      />
    </AbsoluteFill>
  );
};

// ───────────────────────── MG-T2 ─────────────────────────
// الإطار ٠ = لمعة عيني القناع (ضعوه على إطار اللمعة بالضبط في المونتاج)
export const T2: React.FC = () => {
  const f = useCurrentFrame();
  const sk = shake(f, 0, 6, 16);
  const hit = prog(f, 0, 0.25, easeOut);
  const scale = interpolate(hit, [0, 1], [1.28, 1]);
  const ca = interpolate(f, [0, 6], [14, 0], { extrapolateRight: "clamp" });
  const wave = prog(f, 0, 0.9, easeOut);
  const scatter = prog(f, 2.0, 3.0, (x) => x);
  const flash = interpolate(f, [0, 1, 5], [0, 0.85, 0], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ translate: `${sk.x}px ${sk.y}px` }}>
      <Backdrop o={interpolate(f, [0, 3, 60, 72], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} size="70% 45%" strength={0.6} />
      {/* موجة الصدمة */}
      <AbsoluteFill style={{ display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div
          style={{
            width: 200 + wave * 2400,
            height: 200 + wave * 2400,
            borderRadius: "50%",
            border: `${(1 - wave) * 40 + 2}px solid ${C.goldLight}`,
            opacity: (1 - wave) * 0.7,
            filter: "blur(6px)",
          }}
        />
      </AbsoluteFill>
      <CaFilter id="caT2" amt={ca} />
      <AbsoluteFill style={{ scale: String(scale), filter: ca > 0.3 ? "url(#caT2)" : undefined }}>
        <TextDust
          seed="t2"
          look="metal"
          texture
          glow={1.4}
          lines={[{ text: TEXT.title2, font: `700 190px ${F.ruqaa}`, y: 520 }]}
          gather={1}
          sweep={f >= 6 && f <= 30 ? (f - 6) / 24 : -1}
          scatter={scatter}
          count={5200}
        />
      </AbsoluteFill>
      <DustField frame={f} n={70} seed="t2" opacity={clamp01(1 - wave) * 0.9 + 0.2} speed={2} />
      <AbsoluteFill style={{ background: C.goldLight, opacity: flash, mixBlendMode: "screen" }} />
    </AbsoluteFill>
  );
};

// ───────────────────────── MG-T3 ─────────────────────────
export const T3: React.FC = () => {
  const f = useCurrentFrame();
  const gather = prog(f, 0, 1.8, (x) => x);
  const out = 1 - prog(f, 3.5, 4.0);
  const logoIn = prog(f, 0.9, 1.9);
  const line = prog(f, 1.6, 2.4);
  const hasLogo = has("kosen_logo.png");
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <Backdrop o={1} strength={0.65} size="70% 55%" />
      <DustField frame={f} n={80} seed="t3" opacity={0.6} />
      {/* الشعار */}
      <AbsoluteFill style={{ display: "flex", alignItems: "center", justifyContent: "center", top: -170 }}>
        <div
          style={{
            width: 260,
            height: 260,
            opacity: logoIn,
            scale: String(interpolate(logoIn, [0, 1], [0.85, 1])),
            filter: `drop-shadow(0 0 ${30 * (1 - logoIn) + 10}px ${C.goldLight})`,
            WebkitMaskImage: `radial-gradient(circle, black ${logoIn * 70}%, transparent ${logoIn * 100}%)`,
          }}
        >
          {hasLogo ? (
            <Img src={src("kosen_logo.png")} style={{ width: "100%", height: "100%", objectFit: "contain" }} />
          ) : (
            <div
              style={{
                width: "100%",
                height: "100%",
                borderRadius: "50%",
                border: `3px dashed ${C.gold}`,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                color: C.goldLight,
                fontFamily: F.body,
                fontSize: 30,
              }}
            >
              شعار المعهد
            </div>
          )}
        </div>
      </AbsoluteFill>
      <TextDust
        seed="t3"
        look="white"
        glow={0.6}
        lines={[{ text: TEXT.title3, font: `600 74px ${F.body}`, y: 700 }]}
        gather={gather}
        count={2600}
        from={{ x: 960, y: 520, spread: 900 }}
      />
      {/* الخط الذهبي الرفيع تحت النص */}
      <div
        style={{
          position: "absolute",
          top: 776,
          left: 960 - 520 * line,
          width: 1040 * line,
          height: 2,
          background: `linear-gradient(90deg, transparent, ${C.gold} 15%, ${C.goldLight} 50%, ${C.gold} 85%, transparent)`,
          boxShadow: `0 0 12px ${C.gold}`,
        }}
      />
      {!hasLogo && <DraftBadge missing={["kosen_logo.png"]} />}
    </AbsoluteFill>
  );
};

// ───────────────────────── MG-P2 ─────────────────────────
export const P2: React.FC = () => {
  const f = useCurrentFrame();
  const gather = prog(f, 0, 1.0, (x) => x);
  const t = f / FPS;
  const sweep = t >= 1.0 && t <= 1.8 ? (t - 1.0) / 0.8 : -1;
  const scatter = prog(f, 2.35, 3.0, (x) => x);
  const kick = life(f, 0.15, 2.7);
  return (
    <AbsoluteFill>
      <AbsoluteFill
        style={{
          opacity: life(f, 0, 3, 0.4, 0.5),
          background: "linear-gradient(0deg, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0.35) 28%, transparent 45%)",
        }}
      />
      <div
        style={{
          position: "absolute",
          top: 752,
          width: "100%",
          textAlign: "center",
          fontFamily: F.title,
          fontWeight: 500,
          fontSize: 40,
          letterSpacing: 6,
          color: C.goldLight,
          opacity: kick,
          direction: "rtl",
        }}
      >
        — {TEXT.part2.kicker} —
      </div>
      <TextDust seed="p2" lines={[{ text: TEXT.part2.title, font: `700 86px ${F.title}`, y: 870 }]} gather={gather} sweep={sweep} scatter={scatter} count={3000} />
    </AbsoluteFill>
  );
};
