#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""خط المونتاج الآلي للنسخة الثانية.

  python3 tools/v2/edit/cut.py qc    CLIPS_DIR            ← فحص كل المقاطع ⇒ V2/edit/qc_report.csv + qc_report.md
  python3 tools/v2/edit/cut.py edl   CLIPS_DIR            ← قائمة القص (أول صوت − ٠٫١٢ث … آخر صوت + ٠٫٢٠ث) ⇒ V2/edit/EDL.json
  python3 tools/v2/edit/cut.py rough CLIPS_DIR OUT.mp4    ← نسخة أولى بالترتيب: قص + تسريع ×١٫٠٧ + توحيد الصوت

الخط الكامل (04_MONTAGE_PLAN.md §٢–٩):
  python3 tools/v2/edit/cut.py lang     CLIPS_DIR          ← فحص النطق بـ Whisper (كل جملة = النص المشكول؟) ⇒ V2/edit/lang_report.md
  python3 tools/v2/edit/cut.py grade    CLIPS_DIR [--sheet] ← LUT لكل مقطع (مطابقة لون + مظهر المشهد)
  python3 tools/v2/edit/cut.py timeline CLIPS_DIR         ← التايملاين الكامل ⇒ V2/edit/timeline.json + timeline_report.md
  python3 tools/v2/edit/cut.py picture  [--scale 0.5]     ← الصورة (قص · تسريع · LUT · دفع · تشطيب · موشن · ومضات)
  python3 tools/v2/edit/cut.py mix                        ← المكساج (حوار · أسرّة · موسيقى بخفض آلي · مؤثرات · −١٤ LUFS)
  python3 tools/v2/edit/cut.py master   [--scale 0.5] [--prores] ← الملفات النهائية + V2/edit/gates.md + صفحات الوجوه
  python3 tools/v2/edit/cut.py all      CLIPS_DIR [--scale 0.5] [--lang]  ← كل ما سبق بالترتيب (--lang يضيف فحص النطق، ~١٥ د)

أسماء المقاطع: رقم اللقطة (S5-07.mp4). يقبل أيضًا S5-07_t2.mp4 أو s5-07 أي حالة أحرف؛ الأفضلية للاسم المطابق تمامًا.
"""
import csv, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SHOTLIST = os.path.join(ROOT, 'V2', 'shotlist.json')
OUTDIR = os.environ.get('EDIT_OUT') or os.path.join(ROOT, 'V2', 'edit')

SPEED = 1.07          # تسريع الحوار (صورة + صوت)
HEAD, TAIL = 0.12, 0.20
NOISE_DB = -32        # أقل من هذا = صمت
MIN_SIL = 0.20
W, H, FPS = 1920, 1080, 24

def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def load_shots():
    with open(SHOTLIST, encoding='utf-8') as f:
        return json.load(f)['shots']

def find_clip(d, sid):
    files = [f for f in os.listdir(d) if f.lower().endswith(('.mp4', '.mov', '.webm', '.mkv'))]
    exact = [f for f in files if os.path.splitext(f)[0].lower() == sid.lower()]
    if exact:
        return os.path.join(d, exact[0])
    pre = sorted(f for f in files if re.match(re.escape(sid.lower()) + r'([_\- ]|$)', f.lower()))
    return os.path.join(d, pre[0]) if pre else None

def probe(path):
    r = sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height,r_frame_rate',
            '-of', 'json', path])
    j = json.loads(r.stdout or '{}')
    v = next((s for s in j.get('streams', []) if s.get('codec_type') == 'video'), {})
    a = any(s.get('codec_type') == 'audio' for s in j.get('streams', []))
    fr = v.get('r_frame_rate', '0/1').split('/')
    return dict(dur=float(j.get('format', {}).get('duration', 0)), w=v.get('width'), h=v.get('height'),
                fps=round(float(fr[0]) / float(fr[1] or 1), 2), audio=a)

def speech_bounds(path, dur):
    """بداية ونهاية الصوت المسموع (كلام) من silencedetect."""
    r = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af',
            f'highpass=f=120,lowpass=f=7000,silencedetect=noise={NOISE_DB}dB:d={MIN_SIL}', '-f', 'null', '-'])
    sil, cur = [], None
    for ln in r.stderr.splitlines():
        m = re.search(r'silence_start: ([\d.]+)', ln)
        if m:
            cur = float(m.group(1))
        m = re.search(r'silence_end: ([\d.]+)', ln)
        if m and cur is not None:
            sil.append((cur, float(m.group(1)))); cur = None
    if cur is not None:
        sil.append((cur, dur))
    # الأجزاء المسموعة = المكمّل
    segs, t = [], 0.0
    for a, b in sorted(sil):
        if a - t > 0.05:
            segs.append((t, a))
        t = max(t, b)
    if dur - t > 0.05:
        segs.append((t, dur))
    if not segs:
        return None, None, 0.0, 0.0
    longest_gap = max((segs[i + 1][0] - segs[i][1] for i in range(len(segs) - 1)), default=0.0)
    return segs[0][0], segs[-1][1], sum(b - a for a, b in segs), longest_gap

def qc(clips):
    os.makedirs(OUTDIR, exist_ok=True)
    rows = []
    for s in load_shots():
        p = find_clip(clips, s['id'])
        row = dict(id=s['id'], kind=s['kind'], speaker=s.get('who', ''), file=os.path.basename(p) if p else '', status='', problems='')
        probs = []
        if not p:
            row['status'] = 'missing'
            rows.append(row); continue
        m = probe(p)
        row.update(dur=round(m['dur'], 2), res=f"{m['w']}x{m['h']}", fps=m['fps'])
        talk = s['kind'] in ('talk', 'chorus')
        if talk and m['dur'] < 7.9:
            probs.append(f"أقصر من ٨ث ({m['dur']:.1f})")
        if (m['w'] or 0) < 1280:
            probs.append('دقة أقل من 720p')
        if talk and not m['audio']:
            probs.append('بلا صوت')
        if m['audio']:
            st, en, voiced, gap = speech_bounds(p, m['dur'])
            row.update(speech_start=round(st, 2) if st is not None else '', speech_end=round(en, 2) if en is not None else '',
                       voiced=round(voiced, 2), longest_gap=round(gap, 2))
            if talk:
                if st is None:
                    probs.append('لا يوجد كلام مسموع')
                else:
                    if en > m['dur'] - 0.25:
                        probs.append('الكلام قد يكون مقطوعًا في النهاية')
                    if gap > 0.9:
                        probs.append(f'وقفة طويلة داخل الجملة ({gap:.1f}ث)')
                    rate = s.get('words', 0) / max(en - st, 0.1)
                    row['words_per_sec'] = round(rate, 2)
                    if rate > 4.2:
                        probs.append('سريع جدًا — راجع أن الجملة كاملة')
                    if rate < 1.6:
                        probs.append('بطيء جدًا أو فيه كلام زائد')
        row['problems'] = ' · '.join(probs)
        row['status'] = 'check' if probs else 'ok'
        rows.append(row)
    keys = ['id', 'kind', 'speaker', 'file', 'status', 'dur', 'res', 'fps', 'speech_start', 'speech_end', 'voiced', 'longest_gap', 'words_per_sec', 'problems']
    with open(os.path.join(OUTDIR, 'qc_report.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, keys, extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    n = {k: sum(1 for r in rows if r['status'] == k) for k in ('ok', 'check', 'missing')}
    L = ['# تقرير فحص المقاطع', '', f"✅ سليم: {n['ok']} · ⚠️ يحتاج مراجعة: {n['check']} · ❌ ناقص: {n['missing']} (من {len(rows)})", '',
         '> الفحص الآلي يقيس المدة والصوت والوقفات. صحة النطق كلمة بكلمة تحتاج Whisper (أو سماع بشري).', '',
         '| اللقطة | الملف | الحالة | المشكلة |', '|---|---|---|---|']
    for r in rows:
        if r['status'] != 'ok':
            L.append(f"| {r['id']} | {r['file'] or '—'} | {dict(check='⚠️', missing='❌')[r['status']]} | {r['problems'] or 'غير موجود'} |")
    with open(os.path.join(OUTDIR, 'qc_report.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')
    print(f"ok={n['ok']} check={n['check']} missing={n['missing']} → V2/edit/qc_report.md")
    return rows

def edl(clips):
    rows = {r['id']: r for r in qc(clips)}
    out = []
    for s in load_shots():
        r = rows[s['id']]
        if r['status'] == 'missing':
            out.append(dict(id=s['id'], kind=s['kind'], file=None, dur=s['est_seconds'])); continue
        p = os.path.join(clips, r['file'])
        d = r['dur']
        if s['kind'] in ('talk', 'chorus') and r.get('speech_start') not in ('', None):
            a = max(0.0, r['speech_start'] - HEAD)
            b = min(d, r['speech_end'] + TAIL)
            spd = SPEED
        else:
            use = s.get('use') or d
            a = max(0.0, (d - use) / 2) if use < d else 0.0
            b = min(d, a + use)
            spd = 1.0
        ev = dict(id=s['id'], kind=s['kind'], file=p, src_in=round(a, 3), src_out=round(b, 3), speed=spd,
                  dur=round((b - a) / spd, 3))
        if spd != 1.0:      # حدود الكلام نفسه (لحساب الفاصل بين الجمل من الكلام إلى الكلام)
            ev.update(speech_in=r['speech_start'], speech_out=r['speech_end'])
        out.append(ev)
    with open(os.path.join(OUTDIR, 'EDL.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    tot = sum(e['dur'] for e in out)
    print(f'EDL: {len(out)} لقطة · {int(tot // 60)}:{int(tot % 60):02d} (بدون الافتتاحية والختام)')
    return out

def rough(clips, out_mp4):
    E = edl(clips)
    tmp = os.path.join(OUTDIR, 'rough_parts'); os.makedirs(tmp, exist_ok=True)
    parts = []
    for i, e in enumerate(E):
        part = os.path.join(tmp, f'{i:03d}_{e["id"]}.mp4')
        if e['file']:
            vf = (f"trim={e['src_in']}:{e['src_out']},setpts=(PTS-STARTPTS)/{e['speed']},"
                  f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,fps={FPS},format=yuv420p")
            has_a = probe(e['file'])['audio']
            af = (f"atrim={e['src_in']}:{e['src_out']},asetpts=PTS-STARTPTS,atempo={e['speed']},aresample=48000,"
                  "aformat=channel_layouts=stereo") if has_a else None
            cmd = ['ffmpeg', '-y', '-v', 'error', '-i', e['file']]
            if not has_a:
                cmd += ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo']
            cmd += ['-vf', vf]
            cmd += (['-af', af] if af else ['-map', '0:v', '-map', '1:a', '-shortest'])
            cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-c:a', 'aac', '-b:a', '192k', part]
        else:   # مكان فارغ مؤقت بمدة اللقطة المتوقعة
            txt = e['id'].replace(':', r'\:')
            cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', f"color=c=0x2b2b2b:s={W}x{H}:r={FPS}:d={e['dur']}",
                   '-f', 'lavfi', '-i', f"anullsrc=r=48000:cl=stereo", '-t', str(e['dur']),
                   '-vf', f"drawtext=text='{txt} MISSING':fontcolor=white:fontsize=72:x=(w-tw)/2:y=(h-th)/2",
                   '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-c:a', 'aac', part]
        r = sh(cmd)
        if r.returncode:
            print('✗', e['id'], r.stderr[-300:]); continue
        parts.append(part)
    lst = os.path.join(tmp, 'list.txt')
    with open(lst, 'w') as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    r = sh(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
            '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', out_mp4])
    print('✓', out_mp4 if not r.returncode else r.stderr[-400:])

def stage(name, *argv):
    """تشغيل مرحلة من الخط الكامل (كل مرحلة ملف مستقل يقرأ ويكتب في V2/edit و 03_assets/edit_cache)."""
    r = subprocess.run([sys.executable, os.path.join(HERE, f'{name}.py'), *argv])
    if r.returncode:
        sys.exit(f'✗ توقفت المرحلة {name}')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] not in ('qc', 'edl', 'rough', 'lang', 'grade', 'timeline', 'picture', 'mix', 'master', 'all'):
        print(__doc__); sys.exit(1)
    cmd, rest = a[0], a[1:]
    flags = [x for x in rest if x.startswith('--')]
    scale = ['--scale', rest[rest.index('--scale') + 1]] if '--scale' in rest else []
    if cmd in ('qc', 'edl', 'rough'):
        d = rest[0]
        {'qc': lambda: qc(d), 'edl': lambda: edl(d), 'rough': lambda: rough(d, rest[1])}[cmd]()
    elif cmd == 'lang':
        stage('qc_lang', *rest)
    elif cmd != 'all':
        stage(cmd, *rest)
    else:
        d = rest[0]
        if '--lang' in flags:
            stage('qc_lang', d)
        stage('grade', d)
        stage('timeline', d)
        stage('picture', *scale)
        stage('mix')
        stage('master', *scale, *[f for f in flags if f == '--prores'])
