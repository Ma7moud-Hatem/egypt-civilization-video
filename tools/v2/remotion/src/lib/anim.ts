import { Easing, interpolate, random } from "remotion";
import { FPS } from "../theme";

export const sec = (s: number) => Math.round(s * FPS);
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeIn = Easing.bezier(0.7, 0, 0.84, 0);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

const CL = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** تقدم ٠←١ بين ثانيتين (بالثواني). */
export const prog = (frame: number, a: number, b: number, easing = easeOut) =>
  interpolate(frame / FPS, [a, b], [0, 1], { ...CL, easing });

/** شفافية عنصر: دخول ease-out ٠٫٤ث من a، وخروج ٠٫٣ث ينتهي عند b (بالثواني). */
export const life = (frame: number, a: number, b: number, inD = 0.4, outD = 0.3) => {
  const t = frame / FPS;
  const i = interpolate(t, [a, a + inD], [0, 1], { ...CL, easing: easeOut });
  const o = interpolate(t, [b - outD, b], [1, 0], { ...CL, easing: easeIn });
  return Math.min(i, o);
};

export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));

/** رقم عشوائي ثابت لكل بذرة (حتمي بين الإطارات وعلامات التبويب). */
export const rnd = (seed: string | number) => random(seed);

/** اهتزاز كاميرا حتمي يتلاشى خلال n إطار بعد إطار البداية. */
export const shake = (frame: number, at: number, n = 6, amp = 14) => {
  const k = frame - at;
  if (k < 0 || k > n) return { x: 0, y: 0 };
  const f = 1 - k / n;
  return { x: (rnd("sx" + k) - 0.5) * 2 * amp * f, y: (rnd("sy" + k) - 0.5) * 2 * amp * f };
};

/** أرقام عربية-هندية. */
export const arNum = (n: number | string) =>
  String(n).replace(/[0-9]/g, (d) => "٠١٢٣٤٥٦٧٨٩"[Number(d)]);
