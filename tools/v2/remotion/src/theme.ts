// لغة التصميم الموحدة — 04_MONTAGE_PLAN.md §٦
export const C = {
  gold: "#D4AF37",
  goldLight: "#F5D27A",
  goldDeep: "#8A6A1C",
  lapis: "#0B1F4B",
  lapisDeep: "#050D22",
  turquoise: "#2EC4B6",
  carnelian: "#B23A2E",
  tech: "#00E5FF", // فاسكو بوت
  solar: "#FFB020", // سولار جارد
  white: "#F7F3E8",
  ink: "#04060C",
} as const;

export const F = {
  title: "'El Messiri', 'Reem Kufi', serif",
  kufi: "'Reem Kufi', 'El Messiri', sans-serif",
  ruqaa: "'Aref Ruqaa', 'El Messiri', serif",
  body: "'Noto Kufi Arabic', sans-serif",
  latin: "'Inter', 'Noto Kufi Arabic', sans-serif",
  glyph: "'Noto Sans Egyptian Hieroglyphs', serif",
} as const;

export const W = 1920;
export const H = 1080;
export const FPS = 24;
// المنطقة الآمنة ٥٪
export const SAFE_X = 96;
export const SAFE_Y = 54;
