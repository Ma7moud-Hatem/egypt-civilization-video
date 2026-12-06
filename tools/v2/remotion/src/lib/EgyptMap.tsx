/** خريطة مصر المتحركة (حدود حقيقية من world-atlas + النيل + مدن). */
import React from "react";
import { geoMercator, geoPath, type GeoProjection } from "d3-geo";
import type { FeatureCollection } from "geojson";
import geo from "../generated/egypt.json";
import { C, F, H, W } from "../theme";
import { clamp01 } from "./anim";

const FC = geo as unknown as FeatureCollection;
const EGYPT = FC.features.find((f) => f.id === "egypt")!;
const NEIGH = FC.features.filter((f) => f.id !== "egypt");

export type LonLat = [number, number];

// مسار النيل التقريبي (بحيرة ناصر ← أسوان ← القاهرة ← فرعا الدلتا)
export const NILE: LonLat[] = [
  [31.3, 21.9], [31.62, 22.33], [32.1, 22.9], [32.6, 23.5], [32.89, 24.09], [32.95, 24.45], [32.87, 24.98], [32.55, 25.29],
  [32.64, 25.69], [32.73, 26.16], [32.24, 26.05], [31.7, 26.56], [31.18, 27.18], [30.75, 28.1], [31.1, 29.07], [31.23, 30.05],
];
export const ROSETTA: LonLat[] = [[31.23, 30.05], [31.0, 30.4], [30.85, 30.75], [30.6, 31.1], [30.42, 31.46]];
export const DAMIETTA: LonLat[] = [[31.23, 30.05], [31.25, 30.5], [31.3, 30.9], [31.6, 31.2], [31.81, 31.42]];

export const PLACES: Record<string, LonLat> = {
  giza: [31.13, 29.98],
  cairo: [31.24, 30.04],
  tenth: [31.74, 30.3],
  avaris: [31.82, 30.79],
  aswan: [32.9, 24.09],
  benban: [32.74, 24.45],
  abusimbel: [31.63, 22.34],
  luxor: [32.64, 25.69],
};

export type View = { bbox: [number, number, number, number] }; // lon0, lat0, lon1, lat1

const fit = (bbox: View["bbox"], w: number, h: number) => {
  const [a, b, c, d] = bbox;
  const poly = { type: "Feature" as const, properties: {}, geometry: { type: "Polygon" as const, coordinates: [[[a, b], [a, d], [c, d], [c, b], [a, b]]] } };
  const p = geoMercator().fitExtent([[0, 0], [w, h]], poly);
  return { scale: p.scale(), center: p.invert!([w / 2, h / 2]) as LonLat };
};

/** إسقاط بين منظرين (zoom ناعم بمقياس لوغاريتمي). */
export const projectionFor = (from: View, to: View, t: number, w = W, h = H): GeoProjection => {
  const A = fit(from.bbox, w, h);
  const B = fit(to.bbox, w, h);
  const s = Math.exp(Math.log(A.scale) + (Math.log(B.scale) - Math.log(A.scale)) * t);
  const cx = A.center[0] + (B.center[0] - A.center[0]) * t;
  const cy = A.center[1] + (B.center[1] - A.center[1]) * t;
  return geoMercator().scale(s).center([cx, cy]).translate([w / 2, h / 2]);
};

const line = (proj: GeoProjection, pts: LonLat[]) => "M" + pts.map((p) => proj(p)!.map((v) => v.toFixed(1)).join(",")).join(" L");

export const EgyptMap: React.FC<{
  proj: GeoProjection;
  draw: number; // ٠←١ رسم الحدود
  nile?: number; // ٠←١ رسم النيل
  accent?: string;
  neighbors?: boolean;
  children?: React.ReactNode;
}> = ({ proj, draw, nile = 1, accent = C.gold, neighbors = true, children }) => {
  const path = geoPath(proj);
  const eg = path(EGYPT) ?? "";
  const nl = (pts: LonLat[]) => line(proj, pts);
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <linearGradient id="egFill" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#1a2f5e" />
          <stop offset="1" stopColor="#0b1a3c" />
        </linearGradient>
        <filter id="glowMap">
          <feGaussianBlur stdDeviation="4" result="b" />
          <feMerge>
            <feMergeNode in="b" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>
      {neighbors &&
        NEIGH.map((f) => <path key={String(f.id)} d={path(f) ?? ""} fill="#0a1430" stroke={`${accent}33`} strokeWidth={1} opacity={clamp01(draw * 2)} />)}
      <path d={eg} fill="url(#egFill)" opacity={clamp01((draw - 0.4) * 2)} />
      <path
        d={eg}
        fill="none"
        stroke={accent}
        strokeWidth={2.5}
        pathLength={1}
        strokeDasharray={1}
        strokeDashoffset={1 - clamp01(draw)}
        filter="url(#glowMap)"
      />
      {[NILE, ROSETTA, DAMIETTA].map((p, i) => (
        <path
          key={i}
          d={nl(p)}
          fill="none"
          stroke={C.turquoise}
          strokeWidth={i === 0 ? 4 : 3}
          strokeLinecap="round"
          strokeLinejoin="round"
          pathLength={1}
          strokeDasharray={1}
          strokeDashoffset={1 - clamp01(i === 0 ? nile * 1.3 : (nile - 0.7) / 0.3)}
          opacity={0.9}
          filter="url(#glowMap)"
        />
      ))}
      {children}
    </svg>
  );
};

/** دبوس على الخريطة مع اسم عربي. */
export const Pin: React.FC<{ proj: GeoProjection; at: LonLat; label: string; p: number; color?: string; side?: "left" | "right"; size?: number; sub?: string }> = ({
  proj,
  at,
  label,
  p,
  color = C.gold,
  side = "left",
  size = 38,
  sub,
}) => {
  if (p <= 0) return null;
  const [x, y] = proj(at)!;
  const q = clamp01(p);
  const pulse = (p * 1.6) % 1;
  const dx = side === "left" ? -26 : 26;
  return (
    <g opacity={clamp01(p * 3)}>
      <circle cx={x} cy={y} r={10 + pulse * 40} fill="none" stroke={color} strokeWidth={2} opacity={1 - pulse} />
      <circle cx={x} cy={y} r={10 * q} fill={color} style={{ filter: `drop-shadow(0 0 10px ${color})` }} />
      <circle cx={x} cy={y} r={4 * q} fill="#fff" />
      <text
        x={x + dx}
        y={y + size * 0.33}
        fill={C.white}
        fontFamily={F.title}
        fontWeight={700}
        fontSize={size}
        textAnchor={side === "left" ? "end" : "start"}
        direction="rtl"
        style={{ paintOrder: "stroke", stroke: "#000a", strokeWidth: 6 }}
      >
        {label}
      </text>
      {sub && (
        <text x={x + dx} y={y + size * 0.33 + size * 0.95} fill={`${C.white}bb`} fontFamily={F.body} fontSize={size * 0.6} textAnchor={side === "left" ? "end" : "start"} direction="rtl">
          {sub}
        </text>
      )}
    </g>
  );
};
