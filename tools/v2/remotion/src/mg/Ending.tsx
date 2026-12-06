/** الختام — MG-E1 (مونتاج الآثار والطلاب ومشروعاتهم) · MG-E2 (بطاقة النهاية). */
import React from "react";
import { AbsoluteFill, Img, Sequence, interpolate, useCurrentFrame } from "remotion";
import { C, F, FPS } from "../theme";
import { CREDITS, TEXT } from "../config";
import { Flash, Grain, Vignette } from "../lib/Fx";
import { DustField, TextDust } from "../lib/TextDust";
import { life, prog, sec } from "../lib/anim";
import { DraftBadge, has, list, src } from "../lib/Real";
import { SolarRig } from "../lib/SolarRig";

/** صورة بحركة Ken Burns بطيئة. */
const KB: React.FC<{ img: string; dur: number; dir?: 1 | -1; style?: React.CSSProperties }> = ({ img, dur, dir = 1, style }) => {
  const f = useCurrentFrame();
  const p = f / Math.max(1, dur);
  return (
    <Img
      src={img}
      style={{
        position: "absolute",
        inset: 0,
        width: "100%",
        height: "100%",
        objectFit: "cover",
        scale: String(1.04 + 0.08 * p),
        translate: `${dir * (p - 0.5) * 40}px 0px`,
        ...style,
      }}
    />
  );
};

const Caption: React.FC<{ names: string; project?: string; color?: string }> = ({ names, project, color = C.gold }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", bottom: 90, width: "100%", textAlign: "center", direction: "rtl", opacity: life(f, 0.15, 100) }}>
      <span style={{ fontFamily: F.title, fontWeight: 700, fontSize: 58, color: C.white, textShadow: "0 3px 18px #000" }}>{names}</span>
      {project && (
        <>
          <span style={{ display: "inline-block", width: 2, height: 46, background: color, margin: "0 28px", verticalAlign: "middle" }} />
          <span style={{ fontFamily: F.latin, fontWeight: 700, fontSize: 48, color, direction: "ltr", unicodeBidi: "isolate", textShadow: "0 3px 18px #000" }}>{project}</span>
        </>
      )}
    </div>
  );
};

/** طالبان (أو أكثر) بجوار مشروعهما. */
const PeopleAndProject: React.FC<{ people: string[]; project: React.ReactNode; names: string; projName?: string; color: string }> = ({ people, project, names, projName, color }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 45%, ${C.lapis}, ${C.lapisDeep} 75%)` }}>
      <div style={{ position: "absolute", left: 120, top: 130, width: 760, height: 700, borderRadius: 16, overflow: "hidden", boxShadow: `0 0 40px ${color}55`, border: `2px solid ${color}`, scale: String(1 + f * 0.0012) }}>
        {project}
      </div>
      <div style={{ position: "absolute", right: 120, top: 130, display: "flex", gap: 20, height: 700 }}>
        {people.map((p, i) => (
          <div key={p} style={{ width: people.length > 2 ? 280 : 400, height: 700, borderRadius: 16, overflow: "hidden", border: `2px solid ${C.gold}`, opacity: life(f, 0.05 + i * 0.12, 100), translate: `0px ${(1 - prog(f, i * 0.12, 0.5 + i * 0.12)) * 40}px` }}>
            <Img src={src(p, "refs")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 30%" }} />
          </div>
        ))}
      </div>
      <Caption names={names} project={projName} color={color} />
    </AbsoluteFill>
  );
};

const VascuCard: React.FC = () =>
  has("vascu_bot_01.jpg") ? (
    <Img src={src("vascu_bot_01.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
  ) : has("projects/vasco_bot_poster.jpg") ? (
    <Img src={src("projects/vasco_bot_poster.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "30% 50%" }} />
  ) : (
    <div />
  );

const SolarCard: React.FC = () => {
  const f = useCurrentFrame();
  return has("solar_guard_01.jpg") ? (
    <Img src={src("solar_guard_01.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
  ) : (
    <svg width={760} height={700} style={{ background: "#0d1530" }}>
      <SolarRig x={-60} y={120} scale={0.86} brush={0.2 + (f / 40) * 0.6} frame={f} id="e1" />
    </svg>
  );
};

// ───────────────────────── MG-E1 ─────────────────────────
export const E1: React.FC = () => {
  const f = useCurrentFrame();
  const montage = list("montage", /\.(jpe?g|png|webp)$/i);
  const extras = list("real", /^kosen_extra_.*\.(jpe?g|png|webp)$/i);
  const imgs = [...montage.map((m) => src(m, "montage")), ...extras.map((e) => src(e))];
  const total = sec(8);

  let beats: { d: number; el: React.ReactNode }[];
  if (imgs.length >= 4) {
    const d = Math.floor(total / imgs.length);
    beats = imgs.map((im, i) => ({ d: i === imgs.length - 1 ? total - d * (imgs.length - 1) : d, el: <KB img={im} dur={d} dir={i % 2 ? -1 : 1} /> }));
  } else {
    beats = [
      { d: sec(1.2), el: <KB img={src("BG-04.jpeg", "bg")} dur={sec(1.2)} /> },
      { d: sec(1.6), el: <PeopleAndProject people={["mariam.jpg", "ruqaya.jpg"]} project={<VascuCard />} names="مريم · رقية" projName={TEXT.vascu} color={C.tech} /> },
      { d: sec(1.1), el: <KB img={src("BG-05.jpeg", "bg")} dur={sec(1.1)} dir={-1} /> },
      { d: sec(1.6), el: <PeopleAndProject people={["anas.jpg", "fatma.jpg"]} project={<SolarCard />} names="أنس · فاطمة" projName={TEXT.solar} color={C.solar} /> },
      { d: sec(1.0), el: <KB img={src("king.jpg", "refs")} dur={sec(1.0)} style={{ objectFit: "contain", background: "#1a1a1a" }} /> },
      { d: 0, el: <PeopleAndProject people={["khadija.jpg", "rawda.jpg", "doctor.jpg"]} project={<KB img={src("BG-01.jpeg", "bg")} dur={sec(1.5)} />} names="خديجة · روضة · د. محمد" color={C.gold} /> },
    ];
    beats[beats.length - 1].d = total - beats.slice(0, -1).reduce((a, b) => a + b.d, 0);
  }
  let acc = 0;
  const cuts: number[] = [];
  const seqs = beats.map((b, i) => {
    const from = acc;
    acc += b.d;
    if (i > 0) cuts.push(from);
    return (
      <Sequence key={i} from={from} durationInFrames={b.d}>
        {b.el}
      </Sequence>
    );
  });
  // وميض ذهبي قصير عند كل قطع (على الموسيقى)
  const flash = Math.max(0, ...cuts.map((c) => interpolate(f, [c - 2, c, c + 4], [0, 0.55, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })));
  const fallback = imgs.length < 4;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {seqs}
      <DustField frame={f} n={70} seed="e1" opacity={0.5} />
      <Flash amount={flash} />
      <Vignette strength={0.45} />
      <Grain opacity={0.06} />
      {fallback && <DraftBadge missing={["shared/montage/*.jpg", "kosen_extra_*.jpg"]} />}
    </AbsoluteFill>
  );
};

// ───────────────────────── MG-E2: بطاقة النهاية ─────────────────────────
export const E2: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const out = 1 - prog(f, 5.4, 6.0);
  const hasLogo = has("kosen_logo.png");
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 35%, ${C.lapis} 0%, ${C.lapisDeep} 55%, #000 100%)` }}>
      <AbsoluteFill style={{ opacity: out }}>
        <DustField frame={f} n={110} seed="e2" opacity={0.7} />
        <TextDust
          seed="e2"
          look="metal"
          texture
          lines={[{ text: TEXT.title2, font: `700 150px ${F.ruqaa}`, y: 250 }]}
          gather={prog(f, 0, 1.5, (x) => x)}
          sweep={t >= 1.6 && t <= 2.6 ? (t - 1.6) : -1}
          count={4200}
        />
        <div style={{ position: "absolute", top: 400, width: "100%", display: "flex", justifyContent: "center", opacity: life(f, 1.2, 100) }}>
          {hasLogo ? (
            <Img src={src("kosen_logo.png")} style={{ height: 130, objectFit: "contain", filter: `drop-shadow(0 0 16px ${C.gold}66)` }} />
          ) : (
            <div style={{ width: 130, height: 130, borderRadius: "50%", border: `3px dashed ${C.gold}`, color: C.goldLight, fontFamily: F.body, fontSize: 20, display: "flex", alignItems: "center", justifyContent: "center" }}>الشعار</div>
          )}
        </div>
        <div style={{ position: "absolute", top: 555, width: "100%", textAlign: "center", fontFamily: F.body, fontWeight: 600, fontSize: 44, color: C.white, opacity: life(f, 1.5, 100), direction: "rtl" }}>
          {TEXT.title3}
        </div>
        <div style={{ position: "absolute", top: 640, left: "50%", translate: "-50% 0", width: 900 * prog(f, 1.7, 2.3), height: 2, background: `linear-gradient(90deg, transparent, ${C.gold}, transparent)` }} />
        <div style={{ position: "absolute", top: 690, width: "100%", display: "flex", justifyContent: "center", gap: 70, direction: "rtl" }}>
          {CREDITS.map((c, i) => {
            const latin = /^[A-Za-z]/.test(c.role);
            return (
              <div key={c.role} style={{ textAlign: "center", opacity: life(f, 2.1 + i * 0.25, 100), translate: `0px ${(1 - prog(f, 2.1 + i * 0.25, 2.6 + i * 0.25)) * 20}px` }}>
                <div style={{ fontFamily: latin ? F.latin : F.body, fontWeight: latin ? 700 : 600, fontSize: 30, color: latin ? (c.role === TEXT.vascu ? C.tech : C.solar) : C.goldLight, direction: latin ? "ltr" : "rtl" }}>{c.role}</div>
                <div style={{ fontFamily: F.title, fontWeight: 700, fontSize: 46, color: C.white, marginTop: 6 }}>{c.names}</div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
      <Vignette strength={0.5} />
      <Grain opacity={0.05} />
      {!hasLogo && <DraftBadge missing={["kosen_logo.png"]} />}
    </AbsoluteFill>
  );
};
