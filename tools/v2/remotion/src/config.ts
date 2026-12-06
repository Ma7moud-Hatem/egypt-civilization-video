/**
 * نصوص الشاشة القابلة للتعديل (05_NEEDS.md §١ — القرارات ٣ و٤ و٨).
 * عدّلوا هنا فقط ثم أعيدوا التصيير.
 */
export const TEXT = {
  title1: ["رحلة من الحضارة المصرية القديمة", "إلى ابتكارات الأحفاد"],
  title2: "حين استيقظ القناع",
  // نص صاحب المشروع حرفيًا (القرار ٣)
  title3: "طلاب معهد الكوزن المصري الياباني",
  part2: { kicker: "الجزء الثاني", title: "سِجال الإبداع بين الماضي والمستقبل" },
  vascu: "Vascu Bot", // القرار ٤
  solar: "Solar Guard",
};

export type LowerThirdId = "hosts" | "vascu" | "solar" | "doctor";
export const LOWER_THIRDS: Record<LowerThirdId, { names: string; role: string; side: "right" | "left"; accent: "gold" | "tech" | "solar" }> = {
  hosts: { names: "خديجة · روضة", role: "تقديم وربط", side: "right", accent: "gold" },
  vascu: { names: "مريم · رقية", role: "Vascu Bot", side: "right", accent: "tech" },
  solar: { names: "أنس · فاطمة", role: "Solar Guard", side: "right", accent: "solar" },
  // الكبير يسار الكادر ⇒ اسمه أسفل اليسار
  doctor: { names: "د. محمد", role: "أستاذ التاريخ", side: "left", accent: "gold" },
};

/** بطاقة النهاية (MG-E2) — أضيفوا أسماء فريق العمل هنا عند وصولها. */
export const CREDITS: { role: string; names: string }[] = [
  { role: "تقديم وربط", names: "خديجة · روضة" },
  { role: "Vascu Bot", names: "مريم · رقية" },
  { role: "Solar Guard", names: "أنس · فاطمة" },
  { role: "أستاذ التاريخ", names: "د. محمد" },
];

/** شارات التخصصات (MG-K2) بالترتيب الذي تُنطق به في S8-15/S8-16 ومتى تظهر (ثوانٍ من بداية العنصر). */
export const MAJORS: { ar: string; en: string; at: number }[] = [
  { ar: "الذكاء الاصطناعي", en: "AI", at: 0.6 },
  { ar: "علوم الحاسب", en: "Computer Science", at: 1.6 },
  { ar: "الروبوتات والميكاترونكس", en: "Robotics & Mechatronics", at: 2.6 },
  { ar: "الطاقة الخضراء", en: "Green Energy", at: 3.7 },
  { ar: "الإلكترونيات الدقيقة", en: "Microelectronics", at: 4.6 },
];

/**
 * أماكن التركيب المنظوري (corner pin) — تُضبط بعد وصول لقطة فلو:
 * افتحوا اللقطة في Remotion Studio واقرؤوا إحداثيات الزوايا الأربع بالبكسل (1920×1080):
 * أعلى‑يسار، أعلى‑يمين، أسفل‑يمين، أسفل‑يسار.
 */
type Quad = [[number, number], [number, number], [number, number], [number, number]];
export const PINS: { vascuScreen: Quad; portraitEg: Quad; portraitJp: Quad } = {
  // الشاشة الجانبية في D-DEMO (S5-20) — قيمة مؤقتة
  vascuScreen: [[1190, 250], [1710, 282], [1700, 600], [1184, 588]],
  // الإطاران في البهو G-LOBBY (S8-13) — قيم مؤقتة (الكاميرا ثابتة)
  portraitEg: [[560, 170], [860, 170], [860, 560], [560, 560]],
  portraitJp: [[1060, 170], [1360, 170], [1360, 560], [1060, 560]],
};

/** لافتات المكان الصغيرة (MG-LOC) — أسفل اليمين. */
export const PLACES_TEXT: Record<"gem" | "kosen", { title: string; sub: string }> = {
  gem: { title: "المتحف المصري الكبير", sub: "الجيزة" },
  kosen: { title: "معهد كوزن المصري الياباني", sub: "العاشر من رمضان" },
};

/**
 * أسماء قطع Solar Guard في MG-S4 (التفكيك) وMG-S5 (الإلكترونيات) — كتابة فقط، لا تُنطق.
 * ⚠️ تنتظر تأكيد الفريق (V2/05_NEEDS.md): صورة النموذج الحقيقي shared/projects/solar_guard_01.jpg
 * تُظهر Arduino Uno + منظم شحن PWM + ريلاي + شاشة LCD، بينما الخطة تقول ESP32 وL298N.
 * إن كانت الصورة هي النسخة النهائية: esp ← { t: "Arduino Uno", sub: "المتحكم الدقيق" } وهكذا.
 */
export const SOLAR_PARTS = {
  s4: {
    pipe: "مواسير رش المياه",
    railTop: "قطاعات V‑Slot",
    belt: "سير GT2 وبكرات",
    motor: "محرك DC · 77 RPM",
    brush: "الفرشاة",
  },
  s5: {
    esp: { t: "ESP32", sub: "المتحكم الدقيق" },
    drv: { t: "L298N", sub: "مشغل المحركات" },
    mot: { t: "DC Motor", sub: "77 RPM" },
    lim: { t: "Limit Switches", sub: "مفاتيح نهاية" },
    cur: { t: "Current Sensor", sub: "مستشعر التيار" },
    rel: { t: "Relay", sub: "ريلاي" },
    pmp: { t: "Pump", sub: "مضخة" },
  },
};
