#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""التلوين (04_MONTAGE_PLAN.md §٧).

  python3 tools/v2/edit/grade.py CLIPS_DIR            ← LUT لكل مقطع ⇒ 03_assets/edit_cache/luts/<ID>.cube + V2/edit/grade_report.md
  python3 tools/v2/edit/grade.py CLIPS_DIR --sheet    ← + ورقة قبل/بعد لكل مشهد ⇒ V2/edit/grade_sheets/

الطريقة لكل مقطع، في LUT ثلاثي الأبعاد واحد (33³):
  (١) مطابقة إحصائية Reinhard في فضاء LAB مع «الإطار المرجعي» للمكان (المتوسط والانحراف لكل قناة، بحدود آمنة)
  (٢) «المظهر» الإبداعي للمشهد (خطة اللون): منحنى تباين، سحق/رفع الظلال، تشبع، صبغة ظلال/إضاءات، حماية البشرة والذهب
التشطيب (حبيبات · هالة · تظليل أطراف) يُطبَّق عند تصيير الصورة (picture.py) لا هنا.

المرجع الافتراضي لكل مكان = أول لقطة حوار فيه. لتغييره: V2/edit/grade_refs.json  {"maskhall": "S2-03@3.5", ...}
"""
import os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CACHE, OUTDIR, sh, load_json, shotlist, location, resolve_setups, save_json  # noqa: E402
from cut import find_clip, probe  # noqa: E402

N = 33
SW, SH = 320, 180

# ───── تحويلات اللون (sRGB D65) ─────
M_RGB2XYZ = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
M_XYZ2RGB = np.linalg.inv(M_RGB2XYZ)
WHITE = np.array([0.95047, 1.0, 1.08883])


def srgb2lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin2srgb(c):
    c = np.clip(c, 0, None)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def rgb2lab(rgb):
    xyz = srgb2lin(rgb) @ M_RGB2XYZ.T / WHITE
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def lab2rgb(lab):
    fy = (lab[..., 0] + 16) / 116
    fx = fy + lab[..., 1] / 500
    fz = fy - lab[..., 2] / 200
    f = np.stack([fx, fy, fz], -1)
    xyz = np.where(f ** 3 > 216 / 24389, f ** 3, (116 * f - 16) / (24389 / 27)) * WHITE
    return lin2srgb(xyz @ M_XYZ2RGB.T)


# ───── «المظهر» لكل مشهد (خطة اللون §٧) ─────
# contrast: ميل منحنى L حول pivot · crush: سحق الأسود (L) · sat: تشبع · shadow/high: صبغة (a,b) · warm: إزاحة b عامة
LOOKS = {
    'opening':  dict(contrast=1.22, pivot=45, crush=4, sat=0.82, shadow=(-1, -4), high=(2, 6), gold=1.35),
    'museum':   dict(contrast=1.08, pivot=50, crush=1, sat=0.98, shadow=(-3, -5), high=(2, 5), gold=1.15),  # teal & orange خفيف
    'magic':    dict(contrast=1.18, pivot=42, crush=5, sat=0.92, shadow=(-1, -3), high=(3, 9), gold=1.3),
    'king':     dict(contrast=1.10, pivot=48, crush=2, sat=1.0, shadow=(1, 0), high=(3, 8), gold=1.2),
    'medicine': dict(contrast=1.06, pivot=50, crush=1, sat=1.0, shadow=(-1, -2), high=(2, 5), gold=1.1),
    'sun':      dict(contrast=1.08, pivot=50, crush=1, sat=1.04, shadow=(0, 0), high=(4, 11), gold=1.2),
    'message':  dict(contrast=1.07, pivot=50, crush=2, sat=1.0, shadow=(-3, -6), high=(3, 8), gold=1.2),
    'road':     dict(contrast=1.08, pivot=50, crush=1, sat=1.05, shadow=(1, 2), high=(4, 12), gold=1.15),
    'kosen':    dict(contrast=1.04, pivot=52, crush=0, sat=0.98, shadow=(-1, -4), high=(0, 1), gold=1.05),
    'memory':   dict(contrast=1.12, pivot=48, crush=3, sat=0.35, shadow=(3, 8), high=(6, 18), gold=1.0),   # ذكرى أحمس
}


def look_for(shot, loc):
    if shot['id'] == 'S8-06':
        return 'memory'
    sc = shot['scene']
    if sc == 0:
        return 'opening'
    if sc in (1, 2):
        return 'museum'
    if sc == 3:
        return 'magic'
    if sc == 4:
        return 'king'
    if sc == 5:
        return 'medicine'
    if sc == 6:
        return 'sun'
    if sc == 7:
        return 'message'
    return 'road' if loc == 'road' else 'kosen'


def apply_look(lab, lk):
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    # منحنى S ناعم حول المحور
    x = (L - lk['pivot']) / 50
    Ln = lk['pivot'] + 50 * np.tanh(x * lk['contrast']) / np.tanh(lk['contrast'])
    Ln = np.where(L < 12, Ln - lk['crush'] * (1 - L / 12), Ln)
    w_sh = np.clip(1 - Ln / 50, 0, 1) ** 1.5
    w_hi = np.clip((Ln - 50) / 50, 0, 1) ** 1.2
    # حماية البشرة (hue ≈ 20°–70° في a,b مع تشبع متوسط) والذهب (hue ≈ 70°–95°)
    hue = np.degrees(np.arctan2(b, a)) % 360
    chroma = np.hypot(a, b)
    skin = np.clip(1 - np.abs(hue - 50) / 25, 0, 1) * np.clip((chroma - 8) / 10, 0, 1) * np.clip((45 - chroma) / 10, 0, 1)
    gold = np.clip(1 - np.abs(hue - 82) / 16, 0, 1) * np.clip((chroma - 15) / 15, 0, 1)
    sat = lk['sat'] * (1 - skin * 0.5) + skin * 0.5 * 1.0
    sat = sat * (1 + gold * (lk['gold'] - 1))
    an = a * sat + (lk['shadow'][0] * w_sh + lk['high'][0] * w_hi) * (1 - skin * 0.6)
    bn = b * sat + (lk['shadow'][1] * w_sh + lk['high'][1] * w_hi) * (1 - skin * 0.6)
    return np.stack([np.clip(Ln, 0, 100), an, bn], -1)


# ───── الإحصاءات ─────
def frames(path, times):
    out = []
    for t in times:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', path, '-frames:v', '1', '-vf', f'scale={SW}:{SH}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(raw) == SW * SH * 3:
            out.append(np.frombuffer(raw, np.uint8).reshape(SH, SW, 3) / 255.0)
    return out


def stats(imgs):
    lab = rgb2lab(np.concatenate([i.reshape(-1, 3) for i in imgs]))
    # استبعاد الأطراف القصوى (نصوص، إضاءات محترقة)
    lo, hi = np.percentile(lab[:, 0], [2, 98])
    m = (lab[:, 0] >= lo) & (lab[:, 0] <= hi)
    return lab[m].mean(0), lab[m].std(0) + 1e-3


def build_lut(src_stats, ref_stats, lk, strength=1.0):
    g = np.linspace(0, 1, N)
    # ترتيب .cube: R الأسرع تغيرًا
    b, gg, r = np.meshgrid(g, g, g, indexing='ij')
    rgb = np.stack([r, gg, b], -1).reshape(-1, 3)
    lab = rgb2lab(rgb)
    if src_stats is not None and ref_stats is not None:
        (ms, ss), (mr, sr) = src_stats, ref_stats
        scale = np.clip(sr / ss, 0.7, 1.4)
        shift_lim = np.array([15, 10, 10])
        target_mean = ms + np.clip(mr - ms, -shift_lim, shift_lim)
        matched = (lab - ms) * scale + target_mean
        lab = lab + (matched - lab) * strength
    lab = apply_look(lab, LOOKS[lk])
    return np.clip(lab2rgb(lab), 0, 1)


def write_cube(path, rgb, title):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write(f'TITLE "{title}"\nLUT_3D_SIZE {N}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
        f.write('\n'.join(f'{c[0]:.6f} {c[1]:.6f} {c[2]:.6f}' for c in rgb))
        f.write('\n')


def grade(clips, sheet=False):
    data = shotlist()
    shots = data['shots']
    setups = resolve_setups(shots)
    refs_cfg = load_json(os.path.join(OUTDIR, 'grade_refs.json'), {})
    lut_dir = os.path.join(CACHE, 'luts')
    st_cache = {}

    def clip_stats(sid, at=None):
        key = (sid, at)
        if key in st_cache:
            return st_cache[key]
        p = find_clip(clips, sid)
        if not p:
            st_cache[key] = None
            return None
        d = probe(p)['dur']
        times = [at] if at is not None else [d * 0.3, d * 0.5, d * 0.7]
        im = frames(p, times)
        st_cache[key] = stats(im) if im else None
        return st_cache[key]

    # المرجع لكل مكان
    loc_of = {s['id']: location(s, setups) for s in shots}
    refs = {}
    for s in shots:
        loc = loc_of[s['id']]
        if loc in refs:
            continue
        spec = refs_cfg.get(loc)
        if spec:
            sid, _, at = spec.partition('@')
            refs[loc] = (sid, float(at) if at else None)
        elif s['kind'] == 'talk' and find_clip(clips, s['id']):
            refs[loc] = (s['id'], None)
    rows = []
    for s in shots:
        loc = loc_of[s['id']]
        lk = look_for(s, loc)
        p = find_clip(clips, s['id'])
        if not p:
            rows.append((s['id'], loc, lk, '—', 'ناقص'))
            continue
        ref = refs.get(loc)
        # لا نطابق: المراجع نفسها · لقطات الذكرى · اللقطات السحرية (الوميض مقصود)
        match = ref and ref[0] != s['id'] and lk not in ('memory', 'opening') and s['kind'] != 'xform'
        src_st = clip_stats(s['id']) if match else None
        ref_st = clip_stats(*ref) if match else None
        lut = build_lut(src_st, ref_st, lk, strength=0.85)
        write_cube(os.path.join(lut_dir, f"{s['id']}.cube"), lut, f"{s['id']} {lk}")
        note = f"ΔL {ref_st[0][0] - src_st[0][0]:+.1f} · Δa {ref_st[0][1] - src_st[0][1]:+.1f} · Δb {ref_st[0][2] - src_st[0][2]:+.1f}" if src_st and ref_st else 'مظهر فقط'
        rows.append((s['id'], loc, lk, ref[0] if ref else '—', note))
    save_json(os.path.join(OUTDIR, 'grade_refs_used.json'), {k: f'{v[0]}' + (f'@{v[1]}' if v[1] else '') for k, v in refs.items()})
    L = ['# تقرير التلوين — يُولَّد آليًا', '',
         '> لكل مقطع LUT واحد (مطابقة مع مرجع المكان + مظهر المشهد) في `03_assets/edit_cache/luts/`. لتغيير مرجع مكان: `V2/edit/grade_refs.json`.', '',
         '| المكان | الإطار المرجعي |', '|---|---|'] + [f'| {k} | {v[0]}' + (f' @ {v[1]}ث' if v[1] else '') + ' |' for k, v in refs.items()] + [
         '', '| اللقطة | المكان | المظهر | المرجع | التصحيح |', '|---|---|---|---|---|'] + [f'| {" | ".join(map(str, r))} |' for r in rows]
    with open(os.path.join(OUTDIR, 'grade_report.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')
    print(f'grade: {sum(1 for r in rows if r[4] != "ناقص")} LUT ⇒ {lut_dir} · تقرير ⇒ {os.path.join(OUTDIR, "grade_report.md")}')
    if sheet:
        sheets(clips, shots, lut_dir)


def sheets(clips, shots, lut_dir):
    """ورقة لكل مشهد: صف «قبل» وصف «بعد» (أول ٨ لقطات)."""
    out = os.path.join(OUTDIR, 'grade_sheets')
    os.makedirs(out, exist_ok=True)
    for sc in sorted({s['scene'] for s in shots}):
        ids = [s['id'] for s in shots if s['scene'] == sc and find_clip(clips, s['id'])][:8]
        if not ids:
            continue
        inputs, fc = [], []
        for i, sid in enumerate(ids):
            p = find_clip(clips, sid)
            t = probe(p)['dur'] * 0.5
            inputs += ['-ss', f'{t:.2f}', '-i', p]
            lut = os.path.join(lut_dir, f'{sid}.cube').replace(':', r'\:')
            fc.append(f'[{i}:v]scale=320:180,split[a{i}][b{i}];[b{i}]lut3d=file={lut}:interp=tetrahedral[g{i}]')
        n = len(ids)
        fc.append(''.join(f'[a{i}]' for i in range(n)) + f'hstack=inputs={n}[top]' if n > 1 else '[a0]null[top]')
        fc.append(''.join(f'[g{i}]' for i in range(n)) + f'hstack=inputs={n}[bot]' if n > 1 else '[g0]null[bot]')
        fc.append('[top][bot]vstack[o]')
        sh(['ffmpeg', '-y', '-v', 'error', *inputs, '-filter_complex', ';'.join(fc), '-map', '[o]', '-frames:v', '1',
            os.path.join(out, f'scene{sc}.jpg')], check=True)
    print(f'grade: أوراق قبل/بعد ⇒ {out}')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    grade(sys.argv[1], sheet='--sheet' in sys.argv)
