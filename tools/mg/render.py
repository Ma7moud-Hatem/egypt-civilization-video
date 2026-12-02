#!/usr/bin/env python3
"""مُصيِّر الموشن جرافيك (MG): يحوّل مساحات المشروعات إلى مقاطع mp4.

  python3 tools/mg/render.py                    # كل المساحات ← 03_assets/mg_draft/<ID>.mp4 (مسودات)
  python3 tools/mg/render.py S06-26 S07-24      # مساحات محددة
  python3 tools/mg/render.py --final            # النهائي ← 03_assets/clips/<ID>.mp4 (يتخطى ما ينقصه ملف حقيقي)
  python3 tools/mg/render.py --preview          # ٣ صور ثابتة لكل مساحة فقط (فحص سريع) ← mg_draft/preview/
  python3 tools/mg/render.py --status           # تحديث production/MG/STATUS.md فقط

المواد الحقيقية تُوضع في shared/projects/ (و shared/montage/). ما لم يوجد منها يُستعاض عنه
برسم توضيحي أو صورة بديلة وتظهر شارة «مسودة» على المقطع. الصوت: 04_audio/vo/<ID>.wav إن وُجد.
"""
import argparse, json, subprocess, shutil, sys
from pathlib import Path
from PIL import Image
import cv2, numpy as np

ROOT = Path(__file__).resolve().parents[2]
SHARED = ROOT / 'shared'
PROJ = SHARED / 'projects'
CACHE = Path(__file__).parent / '.cache'
FPS = 24

# مفتاح ← (اسم الملف الحقيقي، صندوق قص من البوستر كبديل مؤقت أو None)
IMG = {
    'vasco_device': ('vasco_bot_01.jpg', (300, 270, 880, 850)),
    'vasco_screen': ('vasco_screen.jpg', (345, 300, 730, 465)),
    'vasco_camera': ('vasco_camera_raw.jpg', (950, 615, 1282, 845)),
    'flexi_photo':  ('flexidamp_labeled.jpg', None),
    'flexi_graph':  ('flexidamp_graph.png', None),
    'solar_01':     ('solar_guard_01.jpg', None),
    'solar_before': ('solar_guard_before.jpg', None),
    'solar_after':  ('solar_guard_after.jpg', None),
    'solar_current':('solar_current.png', None),
}
# مفتاح ← (ملف الفيديو، ثانية البداية)
VID = {
    'vasco_demo_a': ('vasco_bot_demo.mp4', 0), 'vasco_demo_b': ('vasco_bot_demo.mp4', 8),
    'flexi_demo': ('flexidamp_demo.mp4', 0), 'solar_brush': ('solar_guard_brush.mp4', 0),
    'solar_spray': ('solar_guard_spray.mp4', 0), 'solar_app': ('solar_guard_app.mp4', 0),
}
# ما تحتاجه كل مساحة من مواد حقيقية (الباقي رسوم توضيحية كاملة لا تحتاج شيئًا)
NEEDS = {
    'S05-20': ['vasco_device'], 'S05-23': ['vasco_camera'], 'S05-25': ['vasco_camera'], 'S05-26': ['vasco_screen'],
    'S05-30': ['vasco_demo_a'], 'S05-31': ['vasco_demo_b'], 'S06-30': ['flexi_demo', 'flexi_graph'],
    'S07-22': ['solar_01'], 'S07-23': ['solar_current'], 'S07-25': ['solar_brush'], 'S07-27': ['solar_spray'],
    'S07-28': ['solar_app'], 'S07-29': ['solar_before', 'solar_after'], 'S08-36': ['montage'],
}
ACCENT = {'S05': '#38bdf8', 'S06': '#fbbf24', 'S07': '#34d399', 'S08': '#facc15'}
REAL_NAME = {k: v[0] for k, v in IMG.items()} | {k: v[0] for k, v in VID.items()} | {'montage': 'shared/montage/ (٦ صور فأكثر)'}


def media_state():
    """يحدد ما هو موجود فعليًا. يعيد dict: مفتاح ← {'path': Path|None, 'real': bool}"""
    st = {}
    for k, (name, _) in IMG.items():
        p = PROJ / name; st[k] = {'path': p if p.exists() else None, 'real': p.exists()}
    for k, (name, _) in VID.items():
        p = PROJ / name; st[k] = {'path': p if p.exists() else None, 'real': p.exists()}
    mont = sorted(f for f in (SHARED / 'montage').glob('*') if f.suffix.lower() in ('.jpg', '.jpeg', '.png')) if (SHARED / 'montage').exists() else []
    st['montage'] = {'path': mont, 'real': len(mont) >= 6}
    return st


def standin(key):
    """بديل مؤقت مقصوص من بوستر فاسكو (يُعتبر غير حقيقي)."""
    box = IMG[key][1]
    out = CACHE / f'standin_{key}.jpg'
    if not out.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        Image.open(PROJ / 'vasco_bot_poster.jpg').convert('RGB').crop(box).save(out, quality=94)
    return out


def vein_stages(src, dark):
    """يولّد مراحل المعالجة من صورة الأوردة الخام: تباين ← مسارات ← إبراز."""
    img = cv2.imread(str(src)); mh, mw = img.shape[:2]; img = img[int(.05 * mh):int(.95 * mh), int(.05 * mw):int(.95 * mw)]; img = cv2.resize(img, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    contrast = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(6, 6)).apply(gray)
    g = contrast.astype(np.float32) / 255
    best = np.zeros_like(g)
    for sg in (2.5, 4, 6):
        b = cv2.GaussianBlur(g, (0, 0), sg)
        ixx = cv2.Sobel(b, cv2.CV_32F, 2, 0, ksize=5); iyy = cv2.Sobel(b, cv2.CV_32F, 0, 2, ksize=5); ixy = cv2.Sobel(b, cv2.CV_32F, 1, 1, ksize=5)
        tmp = np.sqrt(((ixx - iyy) / 2) ** 2 + ixy ** 2); lmin = (ixx + iyy) / 2 - tmp; lmax = (ixx + iyy) / 2 + tmp
        r = (np.maximum(lmax, 0) if dark else np.maximum(-lmin, 0)) * sg ** 2
        best = np.maximum(best, r)
    best /= best.max() + 1e-9
    ridge = (np.clip(best * 1.6, 0, 1) * 255).astype(np.uint8)
    h, w = best.shape; edge = np.zeros_like(best); edge[int(.08 * h):int(.92 * h), int(.08 * w):int(.92 * w)] = 1; best *= edge
    mask = (best > np.percentile(best, 91)).astype(np.uint8) * 255
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask)
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] < 450: mask[lab == i] = 0
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); mask = cv2.dilate(mask, np.ones((3, 3), np.uint8))
    contrast_bgr = cv2.cvtColor(contrast, cv2.COLOR_GRAY2BGR)
    heat = np.zeros_like(img); ridge = np.clip(ridge.astype(np.int32) * 2, 0, 255).astype(np.uint8); heat[..., 0] = ridge; heat[..., 1] = (ridge * .75).astype(np.uint8)  # أزرق سماوي
    over = (contrast_bgr * .75).astype(np.uint8); over[mask > 0] = (248, 189, 56)  # BGR لـ #38bdf8
    outs = {'vein_raw': img, 'vein_contrast': contrast_bgr, 'vein_ridge': heat, 'vein_overlay': over}
    d = CACHE / 'vein'; d.mkdir(parents=True, exist_ok=True)
    res = {}
    for k, v in outs.items():
        p = d / f'{k}.jpg'; cv2.imwrite(str(p), v, [cv2.IMWRITE_JPEG_QUALITY, 93]); res[k] = p
    return res


def extract_frames(video, start, dur, tag):
    d = CACHE / 'frames' / tag
    if d.exists(): shutil.rmtree(d)
    d.mkdir(parents=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-t', str(dur), '-i', str(video), '-vf', f'fps={FPS},scale=1740:-2', '-q:v', '3', str(d / '%05d.jpg')], check=True)
    return d, len(list(d.glob('*.jpg')))


def build_ctx(shot, st, final):
    sid = shot['id']; media = {}; missing = []
    for k in NEEDS.get(sid, []):
        if not st[k]['real']: missing.append(REAL_NAME[k])
    # صور
    for k, (name, box) in IMG.items():
        s = st[k]
        if s['path']: media[k] = {'url': s['path'].as_uri(), 'real': True, 'kind': 'img'}
        elif box and any(k in (NEEDS.get(sid, []) + (['vasco_camera'] if sid == 'S05-25' else []) + (['vasco_device'] if sid == 'S08-36' else [])) for _ in [0]): media[k] = {'url': standin(k).as_uri(), 'real': False, 'kind': 'img'}
        else: media[k] = {'url': '', 'real': False, 'kind': 'none'}
    # مراحل معالجة الأوردة
    if sid == 'S05-25':
        real = st['vasco_camera']['real']; src = st['vasco_camera']['path'] if real else standin('vasco_camera')
        for k, p in vein_stages(src, dark=real).items(): media[k] = {'url': p.as_uri(), 'real': True, 'kind': 'img'}
    # فيديو
    for k, (name, off) in VID.items():
        if sid in [s for s, n in NEEDS.items() if k in n] and st[k]['real']:
            d, n = extract_frames(st[k]['path'], off, shot['duration'], f'{sid}_{k}')
            media[k] = {'kind': 'frames', 'dir': d.as_uri() + '/', 'n': n, 'fps': FPS, 'real': True}
    if sid == 'S08-36':
        media['montage_list'] = [{'url': p.as_uri()} for p in st['montage']['path']]
    return dict(id=sid, dur=shot['duration'], accent=ACCENT.get(sid[:3], '#38bdf8'), final=final, missing=missing, media=media)


def voice_for(sid):
    for ext in ('wav', 'mp3', 'm4a'):
        p = ROOT / '04_audio' / 'vo' / f'{sid}.{ext}'
        if p.exists(): return p
    return None


def write_status(shots, st):
    L = ['# حالة مساحات الموشن جرافيك', '', 'يُحدَّث تلقائيًا بتشغيل `python3 tools/mg/render.py --status`.', '',
         '| المساحة | المدة | الصوت | مواد حقيقية ناقصة | الحالة |', '|---|---|---|---|---|']
    ready = 0
    for s in shots:
        miss = [REAL_NAME[k] for k in NEEDS.get(s['id'], []) if not st[k]['real']]
        v = '✅' if voice_for(s['id']) else ('— موسيقى فقط' if s['id'] == 'S08-36' else '⏳ لم يُسجَّل')
        stt = '✅ جاهزة للنهائي' if not miss else '📝 مسودة'
        ready += not miss
        L.append(f"| `{s['id']}` | {s['duration']}ث | {v} | {'، '.join(f'`{m}`' for m in miss) or '—'} | {stt} |")
    L += ['', f'**{ready} من {len(shots)}** جاهزة للتصيير النهائي من حيث المواد.']
    (ROOT / 'production/MG/STATUS.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    return ready


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('ids', nargs='*'); ap.add_argument('--final', action='store_true')
    ap.add_argument('--preview', action='store_true'); ap.add_argument('--status', action='store_true'); ap.add_argument('--preview-dir')
    ap.add_argument('--allow-illustrated', action='store_true', help='مع --final: صيِّر النهائي بالرسوم التوضيحية لما ينقصه ملف حقيقي، بلا شارة مسودة')
    a = ap.parse_args()
    shots = [s for s in json.load(open(ROOT / '01_script/shotlist.json', encoding='utf-8'))['shots'] if s.get('mode') == 'mg']
    st = media_state(); ready = write_status(shots, st)
    todo = [s for s in shots if not a.ids or s['id'] in a.ids]
    print(f'{len(shots)} مساحة · جاهزة موادًا: {ready}')
    if a.status: return
    from playwright.sync_api import sync_playwright
    out_dir = ROOT / ('03_assets/clips' if a.final else '03_assets/mg_draft'); out_dir.mkdir(parents=True, exist_ok=True)
    pv = Path(a.preview_dir) if a.preview_dir else out_dir / 'preview'
    with sync_playwright() as pw:
        exe = next((str(x) for x in (Path('/usr/bin/chromium'), Path('/opt/pw-browsers/chromium')) if x.exists()), None)
        br = pw.chromium.launch(executable_path=exe, args=['--allow-file-access-from-files', '--force-device-scale-factor=1'])
        page = br.new_page(viewport={'width': 1920, 'height': 1080}); page.goto((Path(__file__).parent / 'stage.html').as_uri())
        page.on('pageerror', lambda e: print('  JS:', e))
        for s in todo:
            sid = s['id']; ctx = build_ctx(s, st, a.final)
            if a.final and ctx['missing'] and not a.allow_illustrated: print(f'⏭  {sid}: ينقص {ctx["missing"]} — تخطّيت'); continue
            page.evaluate('([i,c])=>load(i,c)', [sid, ctx])
            if a.preview:
                pv.mkdir(parents=True, exist_ok=True)
                for k, f in enumerate((.3, .6, .95)):
                    page.evaluate('t=>seek(t)', s['duration'] * f); page.screenshot(path=str(pv / f'{sid}_{k + 1}.png'))
                print('🖼 ', sid); continue
            vo = voice_for(sid); n = int(s['duration'] * FPS); dst = out_dir / f'{sid}.mp4'
            cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-']
            if vo: cmd += ['-i', str(vo), '-af', f'apad=whole_dur={s["duration"]}', '-c:a', 'aac', '-b:a', '192k']
            cmd += ['-t', str(s['duration']), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(dst)]
            pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
            for i in range(n):
                page.evaluate('t=>seek(t)', i / FPS); pr.stdin.write(page.screenshot(type='jpeg', quality=93))
            pr.stdin.close(); pr.wait()
            print(f'🎬 {sid}  {s["duration"]}ث  {"🔊" if vo else "🔇"}  {"مسودة (ينقص: " + "، ".join(ctx["missing"]) + ")" if ctx["missing"] else "✓"}')
        br.close()


if __name__ == '__main__':
    main()
