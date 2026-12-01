#!/usr/bin/env python3
"""مونتاج وميكساج الفيديو بـ ffmpeg.

الاستخدام:
  assemble.py status SHOTLIST.json CLIPS_DIR   # أي اللقطات لها ملف وأيها ناقص
  assemble.py check  EDIT.json                 # فحص الملفات والمدد قبل التصدير
  assemble.py build  EDIT.json                 # تصدير الفيديو النهائي

المسارات داخل EDIT.json نسبية إلى مجلد المشروع (المجلد الذي فيه 05_edit عادة = المجلد الأب لـ edit.json
إن كان اسمه 05_edit، وإلا مجلد edit.json نفسه).
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def is_image(path):
    return Path(path).suffix.lower() in IMAGE_EXTS


def die(msg):
    sys.exit(f"خطأ: {msg}")


def run(cmd, cwd=None):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True, cwd=cwd)


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration:stream=codec_type,width,height", "-of", "json", str(path)],
        capture_output=True, text=True)
    if out.returncode != 0:
        die(f"لا يمكن قراءة {path}: {out.stderr.strip()}")
    d = json.loads(out.stdout)
    streams = d.get("streams", [])
    video = next((s for s in streams if s["codec_type"] == "video"), None)
    return {
        "duration": float(d["format"]["duration"]),
        "has_audio": any(s["codec_type"] == "audio" for s in streams),
        "size": (video["width"], video["height"]) if video else None,
    }


def load_edit(edit_path):
    edit_path = Path(edit_path).resolve()
    edit = json.loads(edit_path.read_text(encoding="utf-8"))
    root = edit_path.parent.parent if edit_path.parent.name == "05_edit" else edit_path.parent
    if not edit.get("clips"):
        die("edit.json لا يحتوي على clips")
    return edit, root


def check(edit, root):
    """يعيد قائمة المشاكل؛ فارغة = جاهز للتصدير."""
    problems = []
    for i, c in enumerate(edit["clips"]):
        f = root / c["file"]
        label = c.get("shot", f"clip {i}")
        if not f.exists():
            problems.append(f"{label}: الملف غير موجود {c['file']}")
            continue
        if is_image(f):
            if not c.get("duration"):
                problems.append(f"{label}: البطاقة/الصورة تحتاج \"duration\" بالثواني")
                continue
            start, end = 0, c["duration"]
        else:
            info = probe(f)
            start, end = c.get("in", 0), c.get("out", info["duration"])
        if not is_image(f) and (end > info["duration"] + 0.05 or start >= end):
            problems.append(f"{label}: in/out ({start}-{end}) خارج مدة المقطع {info['duration']:.2f}")
        td = c.get("td", 0.5)
        if i > 0 and c.get("transition", "cut") != "cut" and td >= (end - start):
            problems.append(f"{label}: مدة الانتقال {td} أطول من المقطع")
    for v in edit.get("voiceover", []):
        if not (root / v["file"]).exists():
            problems.append(f"تعليق صوتي غير موجود: {v['file']}")
    for key in ("music", "subtitles"):
        val = edit.get(key)
        f = val.get("file") if isinstance(val, dict) else val
        if f and not (root / f).exists():
            problems.append(f"{key} غير موجود: {f}")
    return problems


def normalize(edit, root, tmp):
    """كل مقطع: قص + نفس المقاس والفريمات + صوت ستيريو 48k (صامت إن لم يوجد)."""
    W, H, fps = edit.get("width", 1920), edit.get("height", 1080), edit.get("fps", 30)
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=decrease,"
          f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,fps={fps},format=yuv420p")
    outs = []
    for i, c in enumerate(edit["clips"]):
        src = root / c["file"]
        out = tmp / f"n{i:03d}.mp4"
        if is_image(src):
            dur = c["duration"]
            # بطاقة ثابتة: الصورة في المنتصف على خلفية بلون "bg" (أبيض افتراضيًا ليناسب الشعار)
            bg = c.get("bg", "white")
            cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", fps, "-t", dur, "-i", src]
            info = {"has_audio": False}
            vf_clip = (f"scale={c.get('scale', 0.45)}*{H}:-2,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color={bg},"
                       f"setsar=1,fps={fps},format=yuv420p")
        else:
            info = probe(src)
            start = c.get("in", 0)
            dur = c.get("out", info["duration"]) - start
            cmd = ["ffmpeg", "-v", "error", "-y", "-ss", start, "-t", dur, "-i", src]
            vf_clip = vf
        if info["has_audio"]:
            amap = "0:a:0"
        else:
            cmd += ["-f", "lavfi", "-t", dur, "-i", "anullsrc=r=48000:cl=stereo"]
            amap = "1:a:0"
        cmd += ["-map", "0:v:0", "-map", amap, "-vf", vf_clip,
                "-af", "aresample=48000,aformat=channel_layouts=stereo,apad", "-t", dur,
                "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                "-c:a", "pcm_s16le", "-f", "matroska", out.with_suffix(".mkv")]
        run(cmd)
        outs.append(out.with_suffix(".mkv"))
    return outs


def join(edit, parts, tmp):
    """ربط المقاطع بقطع مباشر أو xfade/acrossfade. يعيد (الملف، المدة)."""
    inputs, filters = [], []
    for p in parts:
        inputs += ["-i", p]
    # توحيد الـ timebase لكل المدخلات: concat يغيّره وxfade يرفض المدخلات المختلفة
    filters += [f"[{i}:v]settb=AVTB[s{i}]" for i in range(len(parts))]
    v, a = "[s0]", "[0:a]"
    total = probe(parts[0])["duration"]
    for i in range(1, len(parts)):
        c = edit["clips"][i]
        d = probe(parts[i])["duration"]
        kind = c.get("transition", "cut")
        nv, na = f"[v{i}]", f"[a{i}]"
        if kind == "cut":
            filters.append(f"{v}{a}[s{i}][{i}:a]concat=n=2:v=1:a=1{nv}{na}")
            total += d
        else:
            td = c.get("td", 0.5)
            filters.append(f"{v}[s{i}]xfade=transition={kind}:duration={td}:offset={total - td:.3f}{nv}")
            filters.append(f"{a}[{i}:a]acrossfade=d={td}{na}")
            total += d - td
        v, a = nv, na
    out = tmp / "joined.mkv"
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs]
    cmd += ["-filter_complex", ";".join(filters), "-map", v, "-map", a if len(parts) > 1 else "0:a"]
    cmd += ["-c:v", "libx264", "-crf", "16", "-preset", "fast", "-c:a", "pcm_s16le", out]
    run(cmd)
    return out, total


def finish(edit, root, joined, total, tmp):
    """ميكساج: صوت المقاطع + التعليق + موسيقى مع ducking، ثم loudnorm وحرق الترجمة."""
    inputs = ["-i", joined]
    filters = [f"[0:a]volume={edit.get('clip_volume', 0.6)}[ca]"]
    mix = ["[ca]"]
    vo = edit.get("voiceover", [])
    for k, item in enumerate(vo):
        inputs += ["-i", root / item["file"]]
        ms = int(item.get("start", 0) * 1000)
        filters.append(f"[{k + 1}:a]aresample=48000,aformat=channel_layouts=stereo,"
                       f"volume={item.get('volume', 1.0)},adelay={ms}:all=1[vo{k}]")
    if vo:
        labels = "".join(f"[vo{k}]" for k in range(len(vo)))
        filters.append(f"{labels}amix=inputs={len(vo)}:normalize=0:duration=longest,asplit=2[vo][vokey]")
        mix.append("[vo]")
    music = edit.get("music")
    if music:
        idx = len(vo) + 1
        inputs += ["-stream_loop", "-1", "-i", root / music["file"]]
        fade_out = max(total - 2, 0)
        filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,"
                       f"volume={music.get('volume', 0.3)},atrim=0:{total:.3f},"
                       f"afade=t=in:d=1.5,afade=t=out:st={fade_out:.3f}:d=2[mu]")
        if vo and music.get("duck", True):
            filters.append("[mu][vokey]sidechaincompress=threshold=0.03:ratio=8:attack=30:release=500[mud]")
            mix.append("[mud]")
        else:
            mix.append("[mu]")
    elif vo:
        filters.append("[vokey]anullsink")
    lufs = edit.get("loudness", -14)
    filters.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,"
                   f"loudnorm=I={lufs}:TP=-1.5:LRA=11,aresample=48000,atrim=0:{total:.3f}[aout]")

    vmap = "0:v"
    subs = edit.get("subtitles")
    if subs:
        # نسخ الترجمة لمجلد مؤقت باسم بسيط لتجنب مشاكل الهروب في مسار فلتر subtitles
        shutil.copy(root / subs, tmp / ("subs" + Path(subs).suffix))
        filters.append(f"[0:v]subtitles=subs{Path(subs).suffix}[vout]")
        vmap = "[vout]"

    out = (root / edit.get("output", "05_edit/final.mp4")).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y", *[str(Path(x).resolve()) if isinstance(x, Path) else x for x in inputs],
           "-filter_complex", ";".join(filters), "-map", vmap, "-map", "[aout]",
           "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    run(cmd, cwd=tmp)
    return out


def status(shotlist_path, clips_dir):
    shots = json.loads(Path(shotlist_path).read_text(encoding="utf-8"))["shots"]
    clips = Path(clips_dir)
    missing = 0
    shots = [s for s in shots if s.get("mode") != "card"]
    for s in shots:
        final = clips / f"{s['id']}_final.mp4"
        takes = sorted(clips.glob(f"{s['id']}_take*.mp4"))
        if final.exists():
            state = "معتمد"
        elif takes:
            state = f"{len(takes)} محاولة — لم يُعتمد"
            missing += 1
        else:
            state = "ناقص"
            missing += 1
        print(f"{s['id']}\t{state}")
    print(f"\nالإجمالي: {len(shots)} لقطة — المعتمد {len(shots) - missing} — المتبقي {missing}")
    return missing


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("status", "check", "build"):
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "status":
        if len(sys.argv) != 4:
            sys.exit(__doc__)
        sys.exit(1 if status(sys.argv[2], sys.argv[3]) else 0)
    edit, root = load_edit(sys.argv[2])
    problems = check(edit, root)
    for p in problems:
        print("✗", p)
    if problems:
        sys.exit(1)
    print("✓ كل الملفات سليمة")
    if cmd == "check":
        return
    with tempfile.TemporaryDirectory(prefix="assemble_") as t:
        tmp = Path(t)
        parts = normalize(edit, root, tmp)
        joined, total = join(edit, parts, tmp)
        out = finish(edit, root, joined, total, tmp)
    print(f"✓ تم التصدير: {out} ({total:.1f} ثانية)")


if __name__ == "__main__":
    main()
