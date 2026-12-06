#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""الإخراج النهائي + بوابات الجودة (04_MONTAGE_PLAN.md §٢، §٩).

  python3 tools/v2/edit/master.py [--scale 0.5] [--prores]
    ⇒ 05_edit/v2/final_1080p24.mp4 (H.264 ≈٢٠ Mbps + AAC 320k) · review_720p.mp4 · [master_prores422hq.mov]
       (مع --scale: preview_s50.mp4 فقط — للمراجعة)
    ⇒ V2/edit/gates.md (المدة · الصوت · الإطارات السوداء · الصمت داخل الحوار · المواد الناقصة · بنود المراجعة البشرية)
    ⇒ V2/edit/faces/<الشخصية>.jpg (صفحة «وجوه»: إطار من كل لقطة كلام للشخصية جنبًا إلى جنب)
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, CACHE, OUTDIR, FPS, sh, load_json  # noqa: E402

DEST = os.path.join(ROOT, '05_edit', 'v2')
MAX_DUR = 590.0


def mmss(t):
    return f'{int(t // 60)}:{t % 60:04.1f}'


def encode(picture, mix, s, prores):
    os.makedirs(DEST, exist_ok=True)
    outs = []
    tag = '' if s == 1 else f'_s{int(s * 100)}'
    common = ['-map', '0:v', '-map', '1:a', '-shortest', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709']
    if s == 1:
        final = os.path.join(DEST, 'final_1080p24.mp4')
        sh(['ffmpeg', '-y', '-v', 'error', '-i', picture, '-i', mix, *common, '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
            '-maxrate', '24M', '-bufsize', '48M', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '320k',
            '-movflags', '+faststart', final], check=True)
        outs.append(final)
        if prores:
            pr = os.path.join(DEST, 'master_prores422hq.mov')
            sh(['ffmpeg', '-y', '-v', 'error', '-i', picture, '-i', mix, *common, '-c:v', 'prores_ks', '-profile:v', '3',
                '-pix_fmt', 'yuv422p10le', '-c:a', 'pcm_s24le', pr], check=True)
            outs.append(pr)
        rv = os.path.join(DEST, 'review_720p.mp4')
        sh(['ffmpeg', '-y', '-v', 'error', '-i', final, '-vf', 'scale=1280:720', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24',
            '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', rv], check=True)
        outs.append(rv)
    else:
        pv = os.path.join(DEST, f'preview{tag}.mp4')
        sh(['ffmpeg', '-y', '-v', 'error', '-i', picture, '-i', mix, *common, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
            '-movflags', '+faststart', pv], check=True)
        outs.append(pv)
    return outs


def probe_dur(p):
    r = sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p])
    return float(r.stdout.strip() or 0)


def loudness(p):
    r = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-'])
    tail = r.stderr[r.stderr.rfind('Summary'):]
    i = re.search(r'I:\s+(-?[\d.]+) LUFS', tail)
    tp = re.search(r'Peak:\s+(-?[\d.]+) dBFS', tail)
    return float(i.group(1)) if i else None, float(tp.group(1)) if tp else None


def black(p, skip=2.6):
    r = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-map', '0:v', '-vf', 'blackdetect=d=0.25:pix_th=0.06', '-an', '-f', 'null', '-'])
    out = []
    for m in re.finditer(r'black_start:([\d.]+) black_end:([\d.]+)', r.stderr):
        a, b = float(m.group(1)), float(m.group(2))
        if b > skip + 0.05:
            out.append((max(a, skip), b))
    return out


def dialogue_silences(T, stem, limit=0.4):
    """صمت > ٠٫٤ث داخل تتابع الحوار (جمل متتالية بلا لقطة صامتة بينها)."""
    if not os.path.exists(stem):
        return None
    r = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', stem, '-af', f'silencedetect=noise=-42dB:d={limit}', '-f', 'null', '-'])
    sil, cur = [], None
    for ln in r.stderr.splitlines():
        m = re.search(r'silence_start: (-?[\d.]+)', ln)
        if m:
            cur = float(m.group(1))
        m = re.search(r'silence_end: ([\d.]+)', ln)
        if m and cur is not None:
            sil.append((cur, float(m.group(1)))); cur = None
    runs, D = [], sorted(T['dialogue'], key=lambda d: d['t0'])
    for d in D:
        if runs and d['t0'] - runs[-1][1] < 0.5:
            runs[-1][1] = d['t1']; runs[-1][2].append(d['id'])
        else:
            runs.append([d['t0'], d['t1'], [d['id']]])
    bad = []
    for a, b in sil:
        for r0, r1, ids in runs:
            if a >= r0 - 0.01 and b <= r1 + 0.01 and len(ids) > 1:
                near = min(D, key=lambda d: abs(d['t0'] - b))
                bad.append((a, b, near['id']))
    return bad


def faces(T):
    """صفحة لكل شخصية: إطار من منتصف كل جملة (من المقطع الأصلي) بالترتيب."""
    from PIL import Image, ImageDraw, ImageFont
    d_out = os.path.join(OUTDIR, 'faces')
    os.makedirs(d_out, exist_ok=True)
    by = {}
    for d in T['dialogue']:
        if d.get('file'):
            by.setdefault(d['who'], []).append(d)
    tw, th, cols = 480, 270, 5
    font_p = next((p for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'] if os.path.exists(p)), None)
    font = ImageFont.truetype(font_p, 20) if font_p else ImageFont.load_default()
    tmp = os.path.join(CACHE, 'faces')
    os.makedirs(tmp, exist_ok=True)
    made = []
    for who, ds in by.items():
        rows = (len(ds) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * tw, rows * (th + 30)), (18, 18, 18))
        for i, d in enumerate(ds):
            jpg = os.path.join(tmp, f"{d['id']}.jpg")
            mid = d['src_in'] + (d['t1'] - d['t0']) * d['speed'] / 2
            sh(['ffmpeg', '-y', '-v', 'error', '-ss', f'{mid:.2f}', '-i', d['file'], '-frames:v', '1', '-vf', f'scale={tw}:{th}', jpg])
            x, y = (i % cols) * tw, (i // cols) * (th + 30)
            if os.path.exists(jpg):
                sheet.paste(Image.open(jpg), (x, y))
            ImageDraw.Draw(sheet).text((x + 8, y + th + 4), d['id'], fill=(245, 210, 122), font=font)
        p = os.path.join(d_out, f'{who}.jpg')
        sheet.save(p, quality=85)
        made.append((who, len(ds), os.path.relpath(p, OUTDIR)))
    return made


def lang_row(row):
    """البوابة ١ (اللغة) من تقرير qc_lang.py إن وُجد."""
    import csv
    p = os.path.join(OUTDIR, 'lang_report.csv')
    if not os.path.exists(p):
        return '| ⬜ | النطق = النص المشكول (Whisper) | لم يُشغَّل — `cut.py lang CLIPS_DIR` |'
    with open(p, encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    n = {k: sum(r['status'] == k for r in rows) for k in ('ok', 'minor', 'redo', 'missing')}
    bad = [r['id'] for r in rows if r['status'] == 'redo']
    return row(not bad and not n['missing'], 'النطق = النص المشكول (Whisper)',
               f"✅ {n['ok']} · 🟡 {n['minor']} (اسمعوها) · ❌ {n['redo']}" + (f" ({'، '.join(bad[:15])})" if bad else '')
               + (f" · بلا تفريغ {n['missing']}" if n['missing'] else '') + ' — التفاصيل في `lang_report.md`')


def main():
    a = sys.argv[1:]
    s = float(a[a.index('--scale') + 1]) if '--scale' in a else 1.0
    tag = '' if s == 1 else f'_s{int(s * 100)}'
    T = load_json(os.path.join(OUTDIR, 'timeline.json'))
    picture, mix = os.path.join(CACHE, f'picture{tag}.mp4'), os.path.join(CACHE, 'mix.wav')
    for p in (picture, mix):
        if not os.path.exists(p):
            sys.exit(f'ناقص: {os.path.relpath(p, ROOT)} — شغّلوا picture.py و mix.py أولًا')
    outs = encode(picture, mix, s, '--prores' in a)
    main_out = outs[0]

    dur = probe_dur(main_out)
    lufs, tp = loudness(main_out)
    if tp is not None and tp > -1.0:          # ترميز AAC رفع الذروة: خفض بسيط للصوت فقط (الصورة تُنسخ كما هي)
        trim = -(tp + 1.15)
        for o in [x for x in outs if x.endswith('.mp4')]:
            tmp = o + '.tp.mp4'
            sh(['ffmpeg', '-y', '-v', 'error', '-i', o, '-map', '0', '-c:v', 'copy', '-af', f'volume={trim:.2f}dB', '-c:a', 'aac',
                '-b:a', '320k' if s == 1 else '192k', '-movflags', '+faststart', tmp], check=True)
            os.replace(tmp, o)
        print(f'الذروة {tp} dBTP بعد الترميز ⇒ خُفض الصوت {trim:.2f}dB')
        lufs, tp = loudness(main_out)
    blk = black(main_out)
    sil = dialogue_silences(T, os.path.join(CACHE, 'stems', 'dialogue.wav'))
    fc = faces(T)

    mgs = [e for e in T['video'] + T['overlays'] if e['kind'] == 'mg']
    drafts = sorted({e['id'] for e in mgs if e.get('file') and '/draft/' in e['file']})
    nomg = sorted({e['id'] for e in mgs if not e.get('file')})
    miss = sorted({e['id'] for e in T['video'] + T['overlays'] if e['kind'] == 'missing'})
    mixrep = open(os.path.join(OUTDIR, 'mix_report.md'), encoding='utf-8').read() if os.path.exists(os.path.join(OUTDIR, 'mix_report.md')) else ''

    def row(ok, name, val):
        return f"| {'✅' if ok else '❌'} | {name} | {val} |"
    G = ['# بوابات الجودة — يُولَّد آليًا', '',
         f"الملف: `{os.path.relpath(main_out, ROOT)}`" + (' (معاينة مصغرة)' if s != 1 else ''), '',
         '| | البوابة | النتيجة |', '|---|---|---|',
         lang_row(row),
         row(dur <= MAX_DUR, 'المدة ≤ ٩:٥٠', mmss(dur)),
         row(lufs is not None and abs(lufs + 14) <= 0.5, 'المستوى −١٤ LUFS (±٠٫٥)', f'{lufs} LUFS'),
         row(tp is not None and tp <= -0.9, 'الذروة الحقيقية ≤ −١ dBTP', f'{tp} dBTP'),
         row(not blk, 'لا إطارات سوداء (بعد الافتتاح)', '، '.join(f'{mmss(x)}–{mmss(y)}' for x, y in blk) or 'لا شيء'),
         row(sil is not None and not sil, 'لا صمت > ٠٫٤ث داخل الحوار',
             'لا شيء' if sil == [] else ('بلا ملف حوار' if sil is None else '، '.join(f'{mmss(x)} ({y - x:.2f}ث قرب {i})' for x, y, i in sil[:12]))),
         row(not miss, 'كل اللقطات موجودة', '، '.join(miss) or 'كلها'),
         row(not drafts and not nomg, 'الموشن جرافيك نهائي', (f"مسودات: {'، '.join(drafts)}" if drafts else '') + (f" · غير مُصيَّر: {'، '.join(nomg)}" if nomg else '') or 'كله نهائي'),
         row('⚠️' not in mixrep, 'الموسيقى والأسرّة والمؤثرات حقيقية', 'راجع `mix_report.md`' if '⚠️' in mixrep or 'ناقصة' in mixrep else 'كلها'),
         '', '## مراجعة بشرية (لا تُفحص آليًا)', '',
         '- [ ] **اللغة:** كل جملة مسموعة = النص المشكول حرفيًا (بسماعة) — وخاصة 🟡 في `lang_report.md`.',
         '- [ ] **التزامن:** الشفاه مع الصوت في كل لقطة — بسرعة ١٠٠٪ و٥٠٪.',
         '- [ ] **الثبات:** صفحات الوجوه أدناه — أي وجه أو زي مختلف يُعاد توليده.',
         '- [ ] **الصورة:** لا نص من فلو، لا شعارات، لا تشوه أيدٍ.',
         '- [ ] **العرض:** تشغيل تجريبي على شاشة الحدث ونظام صوته.', '',
         '## صفحات الوجوه', '', '| الشخصية | عدد اللقطات | الصفحة |', '|---|---|---|']
    G += [f'| {w} | {n} | `{p}` |' for w, n, p in fc]
    if T.get('notes'):
        G += ['', '## ملاحظات التايملاين', ''] + [f'- {n}' for n in T['notes']]
    with open(os.path.join(OUTDIR, 'gates.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(G) + '\n')
    for o in outs:
        print('✓', os.path.relpath(o, ROOT))
    print(f'gates: المدة {mmss(dur)} · {lufs} LUFS · {tp} dBTP · أسود {len(blk)} · صمت {len(sil or [])} ⇒ {os.path.join(OUTDIR, "gates.md")}')


if __name__ == '__main__':
    main()
