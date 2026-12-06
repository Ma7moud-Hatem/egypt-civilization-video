// الخطوط من @fontsource (عربي + لاتيني بـ unicode-range)، وننتظر تحميلها قبل أي إطار.
import "@fontsource/el-messiri/500.css";
import "@fontsource/el-messiri/700.css";
import "@fontsource/reem-kufi/500.css";
import "@fontsource/reem-kufi/700.css";
import "@fontsource/aref-ruqaa/700.css";
import "@fontsource/noto-kufi-arabic/400.css";
import "@fontsource/noto-kufi-arabic/600.css";
import "@fontsource/noto-kufi-arabic/800.css";
import "@fontsource/inter/500.css";
import "@fontsource/inter/700.css";
import "@fontsource/noto-sans-egyptian-hieroglyphs/400.css";
import { continueRender, delayRender } from "remotion";

const FACES = [
  "500 40px 'El Messiri'",
  "700 40px 'El Messiri'",
  "500 40px 'Reem Kufi'",
  "700 40px 'Reem Kufi'",
  "700 40px 'Aref Ruqaa'",
  "400 40px 'Noto Kufi Arabic'",
  "600 40px 'Noto Kufi Arabic'",
  "800 40px 'Noto Kufi Arabic'",
];

let ready: Promise<void> | null = null;
export const fontsReady = (): Promise<void> => {
  if (!ready) {
    ready = Promise.all([
      ...FACES.map((f) => document.fonts.load(f, "حين استيقظ القناع")),
      document.fonts.load("500 40px 'Inter'", "ESP32 AI"),
      document.fonts.load("700 40px 'Inter'", "ESP32 AI"),
      document.fonts.load("400 40px 'Noto Sans Egyptian Hieroglyphs'", "\u{13000}\u{13080}"),
    ]).then(() => undefined);
  }
  return ready;
};

if (typeof document !== "undefined") {
  const h = delayRender("fonts");
  fontsReady()
    .then(() => continueRender(h))
    .catch(() => continueRender(h));
}
