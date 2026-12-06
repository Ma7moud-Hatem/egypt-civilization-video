/**
 * نص يتكوّن من غبار ذهبي ثم يتفتت إليه — يُرسم على canvas بشكل حتمي لكل إطار.
 *   gather  ٠←١ : الذرات تطير من أماكن عشوائية إلى شكل الحروف (من اليمين لليسار)، ثم يظهر النص الصلب.
 *   scatter ٠←١ : النص يختفي والذرات تتطاير إلى أعلى مع الريح.
 *   sweep   ٠←١ : خط ضوء يمسح النص من اليمين لليسار (‑١ = بلا مسح).
 */
import React, { useEffect, useMemo, useRef, useState } from "react";
import { continueRender, delayRender } from "remotion";
import { C, F, H, W } from "../theme";
import { fontsReady } from "../fonts";
import { clamp01, rnd } from "./anim";

type Look = "gold" | "metal" | "white";

export type TextLine = { text: string; font: string; y: number; letterSpacing?: number };

type Props = {
  lines: TextLine[];
  gather: number;
  scatter?: number;
  sweep?: number;
  look?: Look;
  count?: number;
  seed?: string;
  glow?: number;
  texture?: boolean; // ملمس هيروغليفي محفور داخل الحروف
  textOpacity?: number;
  /** نقطة انطلاق الذرات (افتراضيًا من كل الاتجاهات) */
  from?: { x: number; y: number; spread: number };
};

type P = { tx: number; ty: number; sx: number; sy: number; d: number; vx: number; vy: number; r: number; tw: number };

const easeOutCubic = (x: number) => 1 - Math.pow(1 - x, 3);

const drawLines = (ctx: CanvasRenderingContext2D, lines: TextLine[]) => {
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.direction = "rtl";
  for (const l of lines) {
    ctx.font = l.font;
    // letterSpacing مدعوم في Chrome الحديث
    (ctx as unknown as { letterSpacing: string }).letterSpacing = `${l.letterSpacing ?? 0}px`;
    ctx.fillText(l.text, W / 2, l.y);
  }
};

const GLYPHS = "𓀀𓁐𓂀𓃒𓅓𓆣𓇳𓈖𓉐𓊖𓋹𓌳𓍿𓎛𓏏𓐍𓂋𓄿𓅱𓆑";

export const TextDust: React.FC<Props> = ({
  lines,
  gather,
  scatter = 0,
  sweep = -1,
  look = "gold",
  count = 3200,
  seed = "td",
  glow = 1,
  texture = false,
  textOpacity = 1,
  from,
}) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [handle] = useState(() => delayRender("TextDust sampling"));
  const [pts, setPts] = useState<P[] | null>(null);
  const [bbox, setBbox] = useState({ x0: 0, x1: W, y0: 0, y1: H });
  const key = JSON.stringify(lines);

  // ١) عيّنات شكل الحروف (مرة واحدة بعد تحميل الخطوط)
  useEffect(() => {
    let alive = true;
    fontsReady().then(() => {
      if (!alive) return;
      const off = document.createElement("canvas");
      off.width = W;
      off.height = H;
      const o = off.getContext("2d", { willReadFrequently: true })!;
      o.fillStyle = "#fff";
      drawLines(o, lines);
      const img = o.getImageData(0, 0, W, H).data;
      const cand: [number, number][] = [];
      let x0 = W, x1 = 0, y0 = H, y1 = 0;
      for (let y = 0; y < H; y += 2) {
        for (let x = 0; x < W; x += 2) {
          if (img[(y * W + x) * 4 + 3] > 140) {
            cand.push([x, y]);
            if (x < x0) x0 = x;
            if (x > x1) x1 = x;
            if (y < y0) y0 = y;
            if (y > y1) y1 = y;
          }
        }
      }
      const step = Math.max(1, cand.length / count);
      const out: P[] = [];
      for (let i = 0; i < cand.length && out.length < count; i += step) {
        const k = out.length;
        const [tx, ty] = cand[Math.floor(i)];
        const a = rnd(seed + "a" + k) * Math.PI * 2;
        const dist = 260 + rnd(seed + "r" + k) * 900;
        const sx = from ? from.x + (rnd(seed + "fx" + k) - 0.5) * from.spread : tx + Math.cos(a) * dist;
        const sy = from ? from.y + (rnd(seed + "fy" + k) - 0.5) * from.spread : ty + Math.sin(a) * dist * 0.6 + 120;
        const xr = (tx - x0) / Math.max(1, x1 - x0);
        out.push({
          tx,
          ty,
          sx,
          sy,
          d: (1 - xr) * 0.38 + rnd(seed + "d" + k) * 0.08, // اليمين أولًا
          vx: 120 + rnd(seed + "vx" + k) * 520,
          vy: -(80 + rnd(seed + "vy" + k) * 420),
          r: 0.8 + rnd(seed + "s" + k) * 1.9,
          tw: rnd(seed + "t" + k) * 6.28,
        });
      }
      setBbox({ x0, x1, y0, y1 });
      setPts(out);
      continueRender(handle);
    });
    return () => {
      alive = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, count, seed]);

  const glyphRow = useMemo(() => {
    const arr = [...GLYPHS];
    let s = "";
    for (let i = 0; i < 60; i++) s += arr[Math.floor(rnd(seed + "g" + i) * arr.length)] + " ";
    return s;
  }, [seed]);

  // ٢) الرسم لكل إطار
  useEffect(() => {
    const cv = ref.current;
    if (!cv || !pts) return;
    const ctx = cv.getContext("2d")!;
    ctx.clearRect(0, 0, W, H);

    const solid = clamp01((gather - 0.72) / 0.28) * (1 - clamp01(scatter * 2.2)) * textOpacity;

    // النص الصلب
    if (solid > 0.001) {
      ctx.save();
      ctx.globalAlpha = solid;
      const g = ctx.createLinearGradient(0, bbox.y0, 0, bbox.y1);
      if (look === "white") {
        g.addColorStop(0, "#ffffff");
        g.addColorStop(1, "#e9e4d6");
      } else if (look === "metal") {
        g.addColorStop(0, "#5a3f0c");
        g.addColorStop(0.22, C.goldLight);
        g.addColorStop(0.45, "#fff3c4");
        g.addColorStop(0.5, C.gold);
        g.addColorStop(0.72, C.goldDeep);
        g.addColorStop(1, "#f0cf6a");
      } else {
        g.addColorStop(0, C.goldDeep);
        g.addColorStop(0.35, C.goldLight);
        g.addColorStop(0.6, C.gold);
        g.addColorStop(1, "#7a5a14");
      }
      // عمق معدني: نسخة داكنة تحت النص (حافة سفلية)
      if (look === "metal") {
        ctx.save();
        ctx.fillStyle = "rgba(48,30,4,0.9)";
        for (const l of lines) {
          drawLines(ctx, [{ ...l, y: l.y + 5 }]);
        }
        ctx.restore();
      }
      ctx.shadowColor = look === "white" ? "rgba(255,255,255,0.35)" : "rgba(245,210,122,0.55)";
      ctx.shadowBlur = 28 * glow;
      ctx.fillStyle = g;
      drawLines(ctx, lines);
      ctx.shadowBlur = 0;

      // ملمس هيروغليفي
      if (texture) {
        ctx.globalCompositeOperation = "source-atop";
        ctx.fillStyle = "rgba(70,45,8,0.28)";
        ctx.font = `34px ${F.glyph}`;
        ctx.textAlign = "left";
        ctx.direction = "ltr";
        for (let y = bbox.y0 - 10, i = 0; y < bbox.y1 + 40; y += 40, i++) {
          ctx.fillText(glyphRow, bbox.x0 - 60 - (i % 2) * 20, y);
        }
      }
      // خط الضوء
      if (sweep >= 0 && sweep <= 1) {
        ctx.globalCompositeOperation = "source-atop";
        const cx = bbox.x1 + 300 - (bbox.x1 - bbox.x0 + 600) * sweep;
        const sg = ctx.createLinearGradient(cx - 160, 0, cx + 160, 0);
        sg.addColorStop(0, "rgba(255,255,255,0)");
        sg.addColorStop(0.5, "rgba(255,252,235,0.95)");
        sg.addColorStop(1, "rgba(255,255,255,0)");
        ctx.fillStyle = sg;
        ctx.setTransform(1, 0, -0.35, 1, (bbox.y0 + bbox.y1) * 0.175, 0);
        ctx.fillRect(cx - 160, bbox.y0 - 40, 320, bbox.y1 - bbox.y0 + 80);
        ctx.setTransform(1, 0, 0, 1, 0, 0);
      }
      ctx.restore();
    }

    // الذرات
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    const col = look === "white" ? "255,250,235" : "245,210,122";
    for (let i = 0; i < pts.length; i++) {
      const p = pts[i];
      let x: number, y: number, a: number;
      if (scatter > 0) {
        const q = clamp01((scatter - p.d * 0.6) / 0.7);
        const e = q * q;
        x = p.tx + p.vx * e + Math.sin(q * 6 + p.tw) * 18 * q;
        y = p.ty + p.vy * e;
        a = (1 - q) * (q > 0 ? 1 : solid > 0.5 ? 0 : 1);
      } else {
        const q = clamp01((gather - p.d) / 0.55);
        const e = easeOutCubic(q);
        const swirl = Math.sin(q * Math.PI) * 60;
        x = p.sx + (p.tx - p.sx) * e + Math.cos(p.tw) * swirl;
        y = p.sy + (p.ty - p.sy) * e + Math.sin(p.tw) * swirl;
        a = Math.min(1, q * 3) * (1 - solid * 0.9);
        if (gather <= 0) a = 0;
      }
      if (a < 0.02) continue;
      const tw = 0.6 + 0.4 * Math.sin(p.tw + gather * 30 + scatter * 30);
      ctx.fillStyle = `rgba(${col},${(a * tw).toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(x, y, p.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }, [pts, gather, scatter, sweep, look, glow, texture, textOpacity, bbox, lines, glyphRow]);

  return <canvas ref={ref} width={W} height={H} style={{ position: "absolute", inset: 0 }} />;
};

/** ذرات غبار ذهبية سابحة في الهواء (جو عام). */
export const DustField: React.FC<{ frame: number; n?: number; seed?: string; opacity?: number; color?: string; speed?: number }> = ({
  frame,
  n = 140,
  seed = "df",
  opacity = 1,
  color = "245,210,122",
  speed = 1,
}) => {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const ctx = ref.current?.getContext("2d");
    if (!ctx) return;
    ctx.clearRect(0, 0, W, H);
    ctx.globalCompositeOperation = "lighter";
    const t = frame / 24;
    for (let i = 0; i < n; i++) {
      const x0 = rnd(seed + "x" + i) * W;
      const y0 = rnd(seed + "y" + i) * H;
      const vx = (rnd(seed + "vx" + i) - 0.3) * 18 * speed;
      const vy = -(4 + rnd(seed + "vy" + i) * 16) * speed;
      const x = (((x0 + vx * t + Math.sin(t * 0.7 + i) * 14) % W) + W) % W;
      const y = (((y0 + vy * t) % H) + H) % H;
      const depth = rnd(seed + "z" + i);
      const r = 0.6 + depth * 2.6;
      const a = (0.25 + 0.75 * Math.abs(Math.sin(t * (0.6 + depth) + i))) * opacity * (0.35 + depth * 0.65);
      const g = ctx.createRadialGradient(x, y, 0, x, y, r * 3);
      g.addColorStop(0, `rgba(${color},${a})`);
      g.addColorStop(1, `rgba(${color},0)`);
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(x, y, r * 3, 0, Math.PI * 2);
      ctx.fill();
    }
  }, [frame, n, seed, opacity, color, speed]);
  return <canvas ref={ref} width={W} height={H} style={{ position: "absolute", inset: 0 }} />;
};
