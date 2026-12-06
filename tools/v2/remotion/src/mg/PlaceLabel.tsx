/** MG-LOC — لافتة مكان صغيرة أسفل اليمين (S0-02 المتحف · S8-11 المعهد). */
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { C, F, SAFE_X } from "../theme";
import { PLACES_TEXT } from "../config";
import { life, prog } from "../lib/anim";

export const PlaceLabel: React.FC<{ place: "gem" | "kosen" }> = ({ place }) => {
  const f = useCurrentFrame();
  const P = PLACES_TEXT[place];
  const line = prog(f, 0.1, 0.7);
  return (
    <AbsoluteFill style={{ opacity: life(f, 0, 3.5, 0.4, 0.4) }}>
      <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,0.45), transparent 30%)" }} />
      <div style={{ position: "absolute", right: SAFE_X + 10, bottom: 110, textAlign: "right", direction: "rtl" }}>
        <div style={{ fontFamily: F.title, fontWeight: 700, fontSize: 52, color: C.white, textShadow: "0 2px 16px rgba(0,0,0,0.7)", opacity: prog(f, 0.15, 0.6) }}>{P.title}</div>
        <div style={{ height: 2, width: 380 * line, marginLeft: "auto", marginTop: 6, background: `linear-gradient(270deg, ${C.gold}, transparent)` }} />
        <div style={{ fontFamily: F.body, fontSize: 32, color: C.goldLight, marginTop: 8, opacity: prog(f, 0.35, 0.8) }}>{P.sub}</div>
      </div>
    </AbsoluteFill>
  );
};
