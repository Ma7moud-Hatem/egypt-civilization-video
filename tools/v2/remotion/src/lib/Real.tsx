/**
 * المواد الحقيقية (shared/real ...) — تُستخدم إن وُجدت، وإلا رسم توضيحي + شارة «مسودة».
 * القائمة تأتي من scripts/sync.mjs ⇒ src/generated/assets.json
 */
import React from "react";
import { Img, staticFile } from "remotion";
import { Video } from "@remotion/media";
import assets from "../generated/assets.json";
import { C, F } from "../theme";

type Bucket = "real" | "montage" | "refs" | "plates" | "bg";
const A = assets as Record<Bucket | "projects", string[]>;

/** صور المشروعات (shared/projects) تُقبل أيضًا بالاسم المجرد: has("solar_guard_01.jpg"). */
const inProjects = (name: string) => (A.projects ?? []).includes(name) || (A.projects ?? []).includes(`projects/${name}`);
export const has = (name: string, bucket: Bucket = "real") =>
  (A[bucket] ?? []).includes(name) || (bucket === "real" && inProjects(name));
export const src = (name: string, bucket: Bucket = "real") =>
  staticFile(
    bucket === "real" && !(A.real ?? []).includes(name) && !name.startsWith("projects/") && inProjects(name)
      ? `real/projects/${name}`
      : `${bucket}/${name}`,
  );
export const list = (bucket: Bucket, re?: RegExp) => (A[bucket] ?? []).filter((f) => !re || re.test(f));
/** أول اسم موجود من قائمة بدائل. */
export const first = (names: string[], bucket: Bucket = "real") => names.find((n) => has(n, bucket)) ?? null;
export const realVideos = (re: RegExp) => list("real", re);

export const DraftBadge: React.FC<{ missing: string[]; style?: React.CSSProperties }> = ({ missing, style }) => (
  <div
    style={{
      position: "absolute",
      left: 28,
      top: 24,
      padding: "8px 16px",
      background: "rgba(178,58,46,0.88)",
      color: "#fff",
      fontFamily: F.body,
      fontSize: 22,
      borderRadius: 6,
      direction: "rtl",
      zIndex: 50,
      border: `1px solid ${C.goldLight}`,
      ...style,
    }}
  >
    مسودة · ينقص: <span style={{ fontFamily: F.latin, direction: "ltr", unicodeBidi: "isolate" }}>{missing.join("، ")}</span>
  </div>
);

/** صورة حقيقية أو بديل. */
export const RealImg: React.FC<{
  name: string;
  fallback: React.ReactNode;
  style?: React.CSSProperties;
  alt?: { name: string; bucket: Bucket; style?: React.CSSProperties };
}> = ({ name, fallback, style, alt }) => {
  if (has(name)) return <Img src={src(name)} style={{ objectFit: "contain", ...style }} />;
  if (alt && has(alt.name, alt.bucket)) return <Img src={src(alt.name, alt.bucket)} style={{ objectFit: "cover", ...style, ...alt.style }} />;
  return <>{fallback}</>;
};

/** فيديو حقيقي صامت أو بديل. */
export const RealVideo: React.FC<{ name: string; fallback: React.ReactNode; style?: React.CSSProperties; trimBefore?: number; bucket?: Bucket }> = ({
  name,
  fallback,
  style,
  trimBefore,
  bucket = "real",
}) => {
  if (!has(name, bucket)) return <>{fallback}</>;
  return <Video src={src(name, bucket)} muted trimBefore={trimBefore} style={{ objectFit: "cover", width: "100%", height: "100%", ...style }} />;
};
