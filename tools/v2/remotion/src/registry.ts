/**
 * سجل عناصر الموشن جرافيك (04a_MG_LIST.md).
 *  المدة      : من V2/shotlist.json (عبر scripts/sync.mjs ⇒ generated/mg.json)
 *  mg_meta.json: alpha (طبقة شفافة ProRes 4444 أم كادر كامل H.264) · needs (مواد shared/real) · sfx · over (فوق أي لقطة)
 *  يقرأ scripts/render.mjs الملف نفسه لتقرير الحالة ولرفض النسخة النهائية إن نقصت مادة.
 */
import React from "react";
import mgJson from "./generated/mg.json";
import meta from "./mg_meta.json";
import { T0, T1, T2, T3, P2 } from "./mg/Titles";
import { LowerThird } from "./mg/LowerThird";
import { PlaceLabel } from "./mg/PlaceLabel";
import { V1, V2, V3, V4, V4Flat, V5 } from "./mg/Vascu";
import { S0, S1, S2, S3, S4, S5, S6 } from "./mg/Solar";
import { K1, K2, K3 } from "./mg/Kosen";
import { E1, E2 } from "./mg/Ending";

export type Group = "titles" | "people" | "vascu" | "solar" | "kosen" | "ending";
export type MgDef = { id: string; group: Group; component: React.FC; dur: number };

const D = mgJson as Record<string, { dur: number }>;
const M = meta as Record<string, { list: string; group: Group; dur?: number }>;

const L = (who: "hosts" | "vascu" | "solar" | "doctor") => {
  const C: React.FC = () => React.createElement(LowerThird, { who });
  C.displayName = `L_${who}`;
  return C;
};

const LOC = (place: "gem" | "kosen") => {
  const C: React.FC = () => React.createElement(PlaceLabel, { place });
  C.displayName = `LOC_${place}`;
  return C;
};

const COMPONENTS: Record<string, React.FC> = {
  "MG-T0": T0,
  "MG-T1": T1,
  "MG-T2": T2,
  "MG-T3": T3,
  "MG-P2": P2,
  "MG-L-hosts": L("hosts"),
  "MG-L-vascu": L("vascu"),
  "MG-L-solar": L("solar"),
  "MG-L-doctor": L("doctor"),
  "MG-LOC-gem": LOC("gem"),
  "MG-LOC-kosen": LOC("kosen"),
  "MG-V1": V1,
  "MG-V2": V2,
  "MG-V3": V3,
  "MG-V4": V4,
  "MG-V4-flat": V4Flat,
  "MG-V5": V5,
  "MG-S0": S0,
  "MG-S1": S1,
  "MG-S2": S2,
  "MG-S3": S3,
  "MG-S4": S4,
  "MG-S5": S5,
  "MG-S6": S6,
  "MG-K1": K1,
  "MG-K2": K2,
  "MG-K3": K3,
  "MG-E1": E1,
  "MG-E2": E2,
};

export const MG: MgDef[] = Object.keys(M)
  .filter((id) => COMPONENTS[id])
  .map((id) => ({ id, group: M[id].group, component: COMPONENTS[id], dur: M[id].dur ?? D[M[id].list]?.dur ?? 3 }));
