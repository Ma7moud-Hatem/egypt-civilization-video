#!/usr/bin/env node
/**
 * تصيير الموشن جرافيك للنسخة الثانية.
 *
 *   node scripts/render.mjs --status              ← ما الناقص؟ ⇒ V2/edit/MG_STATUS.md + V2/edit/mg_cues.json
 *   node scripts/render.mjs --preview [IDs…]      ← ٤ صور ثابتة لكل عنصر + ورقة واحدة ⇒ out/preview/
 *   node scripts/render.mjs [IDs…]                ← مسودات ⇒ 03_assets/mg_v2/draft/
 *   node scripts/render.mjs --final [IDs…]        ← النهائي ⇒ 03_assets/mg_v2/ (يرفض أي عنصر تنقصه مادة حقيقية)
 *
 * الطبقات الشفافة (alpha) ⇒ ProRes 4444 ‎.mov · الكادر الكامل ⇒ H.264 ‎.mp4 (CRF 16) · 1920×1080 · 24fps
 * يشغّل scripts/sync.mjs أولًا تلقائيًا.
 */
import fs from "fs";
import os from "os";
import path from "path";
import { execFileSync } from "child_process";
import { fileURLToPath } from "url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const PROJ = path.resolve(HERE, "..");
const ROOT = path.resolve(PROJ, "..", "..", "..");
const SHELL = "/opt/pw-browsers/chromium_headless_shell";

const args = process.argv.slice(2);
const flag = (f) => args.includes(f);
const ids = args.filter((a) => !a.startsWith("--"));

execFileSync("node", [path.join(HERE, "sync.mjs")], { stdio: "inherit" });

const meta = JSON.parse(fs.readFileSync(path.join(PROJ, "src", "mg_meta.json"), "utf8"));
const mgDur = JSON.parse(fs.readFileSync(path.join(PROJ, "src", "generated", "mg.json"), "utf8"));
const assets = JSON.parse(fs.readFileSync(path.join(PROJ, "src", "generated", "assets.json"), "utf8"));

const present = (n) => {
  if (n.startsWith("shared/montage")) return assets.montage.length > 0;
  if (n.includes("*")) {
    const re = new RegExp("^" + n.replace(/\./g, "\\.").replace(/\*/g, ".*") + "$");
    return assets.real.some((f) => re.test(f));
  }
  return assets.real.includes(n) || assets.projects.includes(n) || assets.projects.includes("projects/" + n);
};
const missing = (id) => (meta[id].needs || []).filter((n) => !present(n));
const plateMissing = (id) => meta[id].plate && !assets.plates.includes(meta[id].plate + ".mp4");

// ───── تقرير الحالة + إشارات المؤثرات ─────
const writeStatus = (rendered = {}) => {
  const outDir = path.join(ROOT, "V2", "edit");
  fs.mkdirSync(outDir, { recursive: true });
  const finalDir = path.join(ROOT, "03_assets", "mg_v2");
  const rows = Object.keys(meta).map((id) => {
    const m = meta[id];
    const miss = missing(id);
    const opt = (m.optional || []).filter((n) => !present(n));
    const ext = m.alpha ? "mov" : "mp4";
    const fin = fs.existsSync(path.join(finalDir, `${id}.${ext}`));
    const state = fin ? "✅ نهائي" : miss.length ? "🟠 مسودة (تنقصه مادة)" : plateMissing(id) ? "🟡 جاهز — ينتظر لقطة فلو للتركيب" : "🟢 جاهز للنهائي";
    return `| ${id} | ${mgDur[m.list]?.dur ?? "?"}ث | ${m.alpha ? "شفاف ‎.mov" : "كادر كامل ‎.mp4"} | ${m.over || ""} | ${state} | ${miss.join("، ") || "—"} | ${opt.join("، ") || "—"} |`;
  });
  const md = [
    "# حالة الموشن جرافيك (MG) — تُولَّد آليًا",
    "",
    "> `node tools/v2/remotion/scripts/render.mjs --status` · المواد تُوضع في `shared/real/` بالأسماء المكتوبة (راجع `V2/05_NEEDS.md` §٣).",
    "> العنصر الذي تنقصه مادة يُصيَّر **مسودة** برسم توضيحي وشارة حمراء، ولا يدخل النسخة النهائية.",
    "",
    "| العنصر | المدة | النوع | فوق | الحالة | مادة ناقصة (إلزامي) | مادة ناقصة (اختياري) |",
    "|---|---|---|---|---|---|---|",
    ...rows,
    "",
    `آخر تحديث: ${new Date().toISOString().slice(0, 16).replace("T", " ")} UTC`,
    "",
  ].join("\n");
  fs.writeFileSync(path.join(outDir, "MG_STATUS.md"), md);
  const cues = Object.fromEntries(Object.keys(meta).map((id) => [id, { over: meta[id].over, sfx: meta[id].sfx }]));
  fs.writeFileSync(path.join(outDir, "mg_cues.json"), JSON.stringify(cues, null, 1));
  console.log("status ⇒ V2/edit/MG_STATUS.md · cues ⇒ V2/edit/mg_cues.json");
};

if (flag("--status")) {
  writeStatus();
  process.exit(0);
}

// ───── التصيير ─────
const { bundle } = await import("@remotion/bundler");
const { renderMedia, renderStill, selectComposition, getCompositions } = await import("@remotion/renderer");

console.log("bundling…");
const serveUrl = await bundle({ entryPoint: path.join(PROJ, "src", "index.ts"), publicDir: path.join(PROJ, "public") });
const browserExecutable = fs.existsSync(SHELL) ? SHELL : null;
const comps = await getCompositions(serveUrl, { browserExecutable, logLevel: "error" });
const todo = comps.filter((c) => !ids.length || ids.some((i) => c.id === i || c.id.startsWith(i + "-")));
if (!todo.length) {
  console.error("لا عناصر مطابقة:", ids.join(" "));
  process.exit(1);
}

if (flag("--preview")) {
  const dir = path.join(PROJ, "out", "preview");
  fs.mkdirSync(dir, { recursive: true });
  const sheets = [];
  for (const c of todo) {
    const frames = [0.18, 0.42, 0.66, 0.9].map((p) => Math.min(c.durationInFrames - 1, Math.round(c.durationInFrames * p)));
    const files = [];
    for (const fr of frames) {
      const out = path.join(dir, `${c.id}_f${String(fr).padStart(3, "0")}.png`);
      const comp = await selectComposition({ serveUrl, id: c.id, browserExecutable, logLevel: "error" });
      await renderStill({ composition: comp, serveUrl, output: out, frame: fr, browserExecutable, imageFormat: "png", scale: 0.5, logLevel: "error" });
      files.push(out);
    }
    // ورقة ٢×٢ على خلفية رمادية (لرؤية الشفافية)
    const sheet = path.join(dir, `${c.id}.jpg`);
    execFileSync("ffmpeg", [
      "-y", "-loglevel", "error",
      ...files.flatMap((f) => ["-i", f]),
      "-filter_complex",
      files.map((_, i) => `color=c=0x3a3a3a:s=960x540[bg${i}];[bg${i}][${i}:v]overlay[o${i}]`).join(";") + ";" + "[o0][o1][o2][o3]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0",
      "-frames:v", "1", "-q:v", "3", sheet,
    ]);
    files.forEach((f) => fs.unlinkSync(f));
    sheets.push(sheet);
    console.log("preview", c.id, "⇒", path.relative(ROOT, sheet));
  }
  process.exit(0);
}

const final = flag("--final");
const outDir = path.join(ROOT, "03_assets", "mg_v2", final ? "" : "draft");
fs.mkdirSync(outDir, { recursive: true });
let refused = 0;
for (const c of todo) {
  const m = meta[c.id];
  if (final && missing(c.id).length) {
    console.log(`✗ ${c.id}: لا يُصيَّر نهائيًا — ينقص ${missing(c.id).join("، ")}`);
    refused++;
    continue;
  }
  const alpha = !!m.alpha;
  const out = path.join(outDir, `${c.id}.${alpha ? "mov" : "mp4"}`);
  const comp = await selectComposition({ serveUrl, id: c.id, browserExecutable, logLevel: "error" });
  const t0 = Date.now();
  await renderMedia({
    composition: comp,
    serveUrl,
    outputLocation: out,
    browserExecutable,
    muted: true,
    logLevel: "error",
    ...(alpha
      ? { codec: "prores", proResProfile: "4444", imageFormat: "png", pixelFormat: "yuva444p10le" }
      : { codec: "h264", crf: 16, imageFormat: "jpeg", jpegQuality: 95, pixelFormat: "yuv420p" }),
    concurrency: Math.min(os.cpus().length, Number(process.env.MG_CONCURRENCY || os.cpus().length)),
  });
  console.log(`✓ ${c.id} ⇒ ${path.relative(ROOT, out)} (${((Date.now() - t0) / 1000).toFixed(0)}ث)${missing(c.id).length ? " [مسودة]" : ""}`);
}
writeStatus();
process.exit(refused && final ? 2 : 0);
