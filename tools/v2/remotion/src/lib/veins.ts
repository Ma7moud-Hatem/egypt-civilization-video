/** مولّد أوردة/قنوات حتمي (خطوط متفرعة ناعمة) — يُستخدم في V2 و V3 و V4 و V5 حين لا توجد صورة حقيقية. */
import { rnd } from "./anim";

export type Pt = [number, number];

/** مسار ناعم (Catmull‑Rom ⇒ Bézier) يمر بكل النقاط. */
export const smoothPath = (pts: Pt[]) => {
  if (pts.length < 2) return "";
  let d = `M${pts[0][0].toFixed(1)},${pts[0][1].toFixed(1)}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[i - 1] ?? pts[i];
    const p1 = pts[i];
    const p2 = pts[i + 1];
    const p3 = pts[i + 2] ?? p2;
    const c1: Pt = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
    const c2: Pt = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    d += ` C${c1[0].toFixed(1)},${c1[1].toFixed(1)} ${c2[0].toFixed(1)},${c2[1].toFixed(1)} ${p2[0].toFixed(1)},${p2[1].toFixed(1)}`;
  }
  return d;
};

export type Vein = { pts: Pt[]; w: number; depth: number };

/** شجرة أوردة داخل مستطيل: جذوع من اليسار لليمين + فروع. */
export const veinTree = (seed: string, x: number, y: number, w: number, h: number, trunks = 2, N = 18): Vein[] => {
  const out: Vein[] = [];
  for (let t = 0; t < trunks; t++) {
    const y0 = y + h * (0.3 + 0.4 * rnd(seed + "ty" + t));
    const amp = h * (0.08 + 0.1 * rnd(seed + "ta" + t));
    const ph = rnd(seed + "tp" + t) * 6.28;
    const drift = (rnd(seed + "td" + t) - 0.5) * h * 0.4;
    const pts: Pt[] = [];
    for (let i = 0; i <= N; i++) {
      const u = i / N;
      pts.push([x + w * u, y0 + Math.sin(u * 3.2 + ph) * amp + drift * u + (rnd(seed + "tj" + t + i) - 0.5) * h * 0.03]);
    }
    out.push({ pts, w: 1, depth: 0 });
    // فروع
    const nb = 3 + Math.floor(rnd(seed + "nb" + t) * 3);
    for (let b = 0; b < nb; b++) {
      const k = 2 + Math.floor(rnd(seed + "bk" + t + b) * (N - 5));
      const [bx, by] = pts[k];
      const dir = rnd(seed + "bd" + t + b) > 0.5 ? 1 : -1;
      const len = w * (0.15 + 0.25 * rnd(seed + "bl" + t + b));
      const M = 8;
      const bpts: Pt[] = [];
      for (let i = 0; i <= M; i++) {
        const u = i / M;
        bpts.push([bx + len * u, by + dir * h * 0.32 * Math.pow(u, 0.8) * (0.6 + 0.4 * rnd(seed + "bh" + t + b)) + (rnd(seed + "bj" + t + b + i) - 0.5) * 6]);
      }
      out.push({ pts: bpts, w: 0.55, depth: 1 });
    }
  }
  return out;
};

/** تبسيط/إعادة أخذ عينات لمسار إلى n نقطة (لأجل التحويل بين شكلين). */
export const resample = (pts: Pt[], n: number): Pt[] => {
  const seg: number[] = [0];
  for (let i = 1; i < pts.length; i++) seg.push(seg[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const L = seg[seg.length - 1] || 1;
  const out: Pt[] = [];
  for (let k = 0; k < n; k++) {
    const s = (k / (n - 1)) * L;
    let i = 1;
    while (i < seg.length - 1 && seg[i] < s) i++;
    const u = (s - seg[i - 1]) / Math.max(1e-6, seg[i] - seg[i - 1]);
    out.push([pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * u, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * u]);
  }
  return out;
};
