/** MG-L — أسماء الطلاب (Lower thirds). الطلاب يمين الكادر ⇒ أسفل اليمين · الدكتور يسار ⇒ أسفل اليسار. */
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { C, F, SAFE_X } from "../theme";
import { LOWER_THIRDS, type LowerThirdId } from "../config";
import { life, prog } from "../lib/anim";

const ACC = { gold: C.gold, tech: C.tech, solar: C.solar } as const;

export const LowerThird: React.FC<{ who: LowerThirdId }> = ({ who }) => {
  const f = useCurrentFrame();
  const L = LOWER_THIRDS[who];
  const acc = ACC[L.accent];
  const o = life(f, 0, 3, 0.4, 0.3);
  const line = prog(f, 0.05, 0.6);
  const nameIn = prog(f, 0.2, 0.7);
  const roleIn = prog(f, 0.35, 0.85);
  const right = L.side === "right";
  const latinRole = /^[A-Za-z]/.test(L.role);
  const edge = { [right ? "right" : "left"]: SAFE_X + 10 } as React.CSSProperties;
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <AbsoluteFill
        style={{
          background: `linear-gradient(${right ? 270 : 90}deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0.25) 30%, transparent 50%), linear-gradient(0deg, rgba(0,0,0,0.35), transparent 35%)`,
        }}
      />
      <div style={{ position: "absolute", bottom: 150, ...edge, textAlign: right ? "right" : "left", direction: "rtl" }}>
        <div
          style={{
            fontFamily: F.title,
            fontWeight: 700,
            fontSize: 66,
            color: C.white,
            textShadow: "0 2px 18px rgba(0,0,0,0.6)",
            opacity: nameIn,
            translate: `${(right ? 1 : -1) * (1 - nameIn) * 40}px 0px`,
          }}
        >
          {L.names}
        </div>
        <div
          style={{
            height: 3,
            width: 460 * line,
            marginTop: 8,
            marginInlineStart: right ? 0 : "auto",
            [right ? "marginLeft" : "marginRight"]: "auto",
            background: `linear-gradient(${right ? 270 : 90}deg, ${acc}, ${acc}00)`,
            boxShadow: `0 0 10px ${acc}`,
          }}
        />
        <div
          style={{
            marginTop: 14,
            fontFamily: latinRole ? F.latin : F.body,
            fontWeight: latinRole ? 700 : 600,
            fontSize: 36,
            letterSpacing: latinRole ? 3 : 0,
            color: acc,
            direction: latinRole ? "ltr" : "rtl",
            opacity: roleIn,
            translate: `0px ${(1 - roleIn) * 12}px`,
          }}
        >
          {L.role}
        </div>
      </div>
    </AbsoluteFill>
  );
};
