#!/usr/bin/env node
// يجهّز مشروع Remotion قبل المعاينة أو التصيير:
//  ١) يقرأ مدد الموشن جرافيك من V2/shotlist.json ⇒ src/generated/mg.json
//  ٢) ينسخ المواد الحقيقية الموجودة من shared/real و shared/montage و shared/projects و 03_assets/refs
//     إلى public/ ⇒ src/generated/assets.json (قائمة بما وُجد فعلًا)
//  ٣) ينسخ «اللقطات الخلفية» (plates) من 03_assets/clips_v2 إن وُجدت (لـ MG-V4 و MG-K3 و MG-V5)
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const PROJ = path.resolve(HERE, "..");
const ROOT = path.resolve(PROJ, "..", "..", "..");
const GEN = path.join(PROJ, "src", "generated");
fs.mkdirSync(GEN, { recursive: true });

// ١) المدد
const shotlist = JSON.parse(fs.readFileSync(path.join(ROOT, "V2", "shotlist.json"), "utf8"));
const mg = {};
for (const m of shotlist.mg) mg[m.id] = { at: m.at, dur: m.dur, what: m.what, assets: m.assets };
fs.writeFileSync(path.join(GEN, "mg.json"), JSON.stringify(mg, null, 1));

// ٢) المواد
const MEDIA = /\.(jpe?g|png|webp|mp4|mov|webm|svg)$/i;
// المحذوف بطلب الدكتور (06_DRAFT_CUTS.md) لا يدخل المشروع أبدًا
const BANNED = /flexi/i;
const copyDir = (src, dst) => {
  const out = [];
  if (!fs.existsSync(src)) return out;
  fs.mkdirSync(dst, { recursive: true });
  for (const f of fs.readdirSync(src).sort()) {
    if (!MEDIA.test(f) || BANNED.test(f)) continue;
    const s = path.join(src, f), d = path.join(dst, f);
    const st = fs.statSync(s);
    if (!fs.existsSync(d) || fs.statSync(d).mtimeMs < st.mtimeMs || fs.statSync(d).size !== st.size) {
      fs.copyFileSync(s, d);
    }
    out.push(f);
  }
  return out;
};
const pub = path.join(PROJ, "public");
const assets = {
  real: copyDir(path.join(ROOT, "shared", "real"), path.join(pub, "real")),
  projects: copyDir(path.join(ROOT, "shared", "projects"), path.join(pub, "real", "projects")).map((f) => "projects/" + f),
  montage: copyDir(path.join(ROOT, "shared", "montage"), path.join(pub, "montage")),
  refs: copyDir(path.join(ROOT, "03_assets", "refs"), path.join(pub, "refs")),
  bg: copyDir(path.join(ROOT, "03_assets", "backgrounds"), path.join(pub, "bg")),
  plates: [],
};
// ٣) اللقطات الخلفية المطلوبة فقط
const PLATES = ["S5-11", "S5-20", "S8-13"];
const clipsDir = path.join(ROOT, "03_assets", "clips_v2");
if (fs.existsSync(clipsDir)) {
  fs.mkdirSync(path.join(pub, "plates"), { recursive: true });
  for (const f of fs.readdirSync(clipsDir)) {
    const id = PLATES.find((p) => f.toLowerCase().startsWith(p.toLowerCase()) && /\.(mp4|mov)$/i.test(f));
    if (id && !assets.plates.includes(id + ".mp4")) {
      fs.copyFileSync(path.join(clipsDir, f), path.join(pub, "plates", id + ".mp4"));
      assets.plates.push(id + ".mp4");
    }
  }
}
fs.writeFileSync(path.join(GEN, "assets.json"), JSON.stringify(assets, null, 1));
const n = assets.real.length + assets.projects.length + assets.montage.length;
console.log(`sync: ${Object.keys(mg).length} MG · ${n} مادة حقيقية · ${assets.refs.length} صورة مرجعية · ${assets.plates.length} لقطة خلفية`);

// ٤) حدود مصر وجيرانها (world-atlas 10m) ⇒ src/generated/egypt.json (مرة واحدة)
const geoOut = path.join(GEN, "egypt.json");
if (!fs.existsSync(geoOut)) {
  const { feature } = await import("topojson-client");
  const topo = JSON.parse(fs.readFileSync(path.join(PROJ, "node_modules", "world-atlas", "countries-10m.json"), "utf8"));
  const all = feature(topo, topo.objects.countries).features;
  const want = { "818": "egypt", "434": "libya", "729": "sudan", "376": "israel", "275": "palestine", "400": "jordan", "682": "saudi" };
  const round = (c) => (typeof c[0] === "number" ? [Math.round(c[0] * 1e4) / 1e4, Math.round(c[1] * 1e4) / 1e4] : c.map(round));
  const out = all
    .filter((f) => want[f.id])
    .map((f) => ({ type: "Feature", id: want[f.id], properties: {}, geometry: { type: f.geometry.type, coordinates: round(f.geometry.coordinates) } }));
  fs.writeFileSync(geoOut, JSON.stringify({ type: "FeatureCollection", features: out }));
  console.log("sync: egypt.json", out.map((f) => f.id).join(","), Math.round(fs.statSync(geoOut).size / 1024) + "KB");
}
