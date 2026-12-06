/** تركيب منظوري (Corner pin): يضع عنصرًا مستطيلًا w×h داخل ٤ نقاط بـ matrix3d. */
import React from "react";

type Pt = [number, number];

// حل نظام ٨×٨ (Gauss) لإيجاد مصفوفة الإسقاط
const solve = (A: number[][], b: number[]) => {
  const n = b.length;
  const M = A.map((r, i) => [...r, b[i]]);
  for (let c = 0; c < n; c++) {
    let p = c;
    for (let r = c + 1; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
    [M[c], M[p]] = [M[p], M[c]];
    for (let r = 0; r < n; r++) {
      if (r === c) continue;
      const f = M[r][c] / M[c][c];
      for (let k = c; k <= n; k++) M[r][k] -= f * M[c][k];
    }
  }
  return M.map((r, i) => r[n] / r[i]);
};

export const pinMatrix = (w: number, h: number, dst: [Pt, Pt, Pt, Pt]) => {
  const srcPts: Pt[] = [
    [0, 0],
    [w, 0],
    [w, h],
    [0, h],
  ];
  const A: number[][] = [];
  const b: number[] = [];
  for (let i = 0; i < 4; i++) {
    const [x, y] = srcPts[i];
    const [u, v] = dst[i];
    A.push([x, y, 1, 0, 0, 0, -u * x, -u * y]);
    b.push(u);
    A.push([0, 0, 0, x, y, 1, -v * x, -v * y]);
    b.push(v);
  }
  const [a, bb, c, d, e, f, g, hh] = solve(A, b);
  // matrix3d بترتيب الأعمدة
  return `matrix3d(${a},${d},0,${g},${bb},${e},0,${hh},0,0,1,0,${c},${f},0,1)`;
};

/** dst: أعلى‑يسار، أعلى‑يمين، أسفل‑يمين، أسفل‑يسار (بكسل في كادر 1920×1080). */
export const CornerPin: React.FC<{ w: number; h: number; dst: [Pt, Pt, Pt, Pt]; children: React.ReactNode; style?: React.CSSProperties }> = ({
  w,
  h,
  dst,
  children,
  style,
}) => (
  <div
    style={{
      position: "absolute",
      left: 0,
      top: 0,
      width: w,
      height: h,
      transformOrigin: "0 0",
      transform: pinMatrix(w, h, dst),
      overflow: "hidden",
      ...style,
    }}
  >
    {children}
  </div>
);
