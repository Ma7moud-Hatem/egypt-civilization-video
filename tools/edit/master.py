#!/usr/bin/env python3
"""المونتاج الآلي الكامل — يعمل على ويندوز/ماك/لينكس (يحتاج Python 3.9+ و ffmpeg فقط).

  python tools/edit/master.py inventory --src "C:\\Users\\kosen\\Desktop\\ai video"
  python tools/edit/master.py build     --src "C:\\Users\\kosen\\Desktop\\ai video" [--draft] [--music FILE]

يبحث في --src (وكل مجلداته الفرعية) عن:
  • مقاطع الفيديو: أي ملف فيديو في اسمه رقم لقطة  S05-06 / s5_6 / S05 06 …
  • أصوات الطلاب:  أي ملف صوت في اسمه رقم لقطة (wav/m4a/mp3/aac/ogg/opus)
  • الموسيقى:      أي ملف صوت بلا رقم لقطة (أو --music)
ومن المستودع: مقاطع الموشن 03_assets/clips/S0x-xx.mp4، والبطاقات 05_edit/cards، والعناوين 05_edit/overlays.

قواعد المونتاج:
  • لقطة فيها حوار + صوت مسجَّل ← يُكتم صوت فلو تمامًا ويوضع الصوت الحقيقي (+٠٫٢٥ث)، وتُقص اللقطة على طول الجملة (+٠٫٧ث).
    إن كان الصوت أطول من المقطع يُجمَّد آخر إطار حتى ينتهي الكلام.
  • لقطة بلا حوار ← مدتها من السيناريو، وصوت فلو (المؤثرات) بمستوى منخفض.
  • لقطة ناقصة لها صوت ← آخر إطار من اللقطة السابقة مع تقريب بطيء، فلا تضيع الجملة.
  • لقطة ناقصة بلا صوت ← تُحذف بهدوء.
  • بطاقة عنوان قبل كل مشهد، وعنوان افتتاحي، وبطاقة الختام بالشعار، وموسيقى تنخفض تلقائيًا تحت الكلام، وضبط الصوت على −14 LUFS.
"""
import argparse, csv, json, os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VIDEO_EXT = {'.mp4', '.mov', '.m4v', '.webm', '.mkv', '.avi'}
AUDIO_EXT = {'.wav', '.m4a', '.mp3', '.aac', '.ogg', '.opus', '.flac', '.wma', '.amr', '.3gp'}
ID_RE = re.compile(r'(?<![A-Za-z0-9])[Ss]\s*0?([1-8])\s*[-_ .]\s*(\d{1,2})(?!\d)')
FPS = 24
FF = 'ffmpeg'; FP = 'ffprobe'


def sid_of(name):
    m = ID_RE.search(name)
    return f'S0{int(m.group(1))}-{int(m.group(2)):02d}' if m else None


def run(cmd, quiet=True):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        raise RuntimeError(' '.join(map(str, cmd[:6])) + ' …\n' + r.stderr[-1500:])
    return r.stdout


def dur(p):
    try: return float(run([FP, '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).strip() or 0)
    except Exception: return 0.0


def has_audio(p):
    try: return 'audio' in run([FP, '-v', 'error', '-show_entries', 'stream=codec_type', '-of', 'csv=p=0', p])
    except Exception: return False


def pick(paths):
    """أفضل نسخة عند التكرار: فيها final/نهائي، ثم الأحدث."""
    return sorted(paths, key=lambda p: (('final' in p.name.lower()) or ('نهائي' in p.name), p.stat().st_mtime))[-1]


def scan(src, music_arg):
    vids, auds, music = {}, {}, []
    for dp, dn, fn in os.walk(src):
        if any(x in dp.lower() for x in ('05_edit', '.git', 'node_modules', '_build')): continue
        for f in fn:
            p = Path(dp) / f; ext = p.suffix.lower(); s = sid_of(p.stem)
            if ext in VIDEO_EXT and s: vids.setdefault(s, []).append(p)
            elif ext in AUDIO_EXT and s: auds.setdefault(s, []).append(p)
            elif ext in AUDIO_EXT and not s: music.append(p)
    vids = {k: pick(v) for k, v in vids.items()}; auds = {k: pick(v) for k, v in auds.items()}
    m = Path(music_arg) if music_arg else (max(music, key=lambda p: p.stat().st_size) if music else None)
    return vids, auds, m


def load():
    sys.path.insert(0, str(ROOT / 'tools'))
    from story import SCENES
    shots = json.load(open(ROOT / '01_script/shotlist.json', encoding='utf-8'))['shots']
    return shots, {sc['n']: sc['title'] for sc in SCENES}


def plan(src, music_arg):
    shots, titles = load()
    vids, auds, music = scan(src, music_arg)
    rows = []
    for s in shots:
        sid = s['id']; dlg = bool(s['audio'].get('dialogue'))
        v = vids.get(sid)
        if s['mode'] == 'mg':  # المستودع أولًا (أحدث تصيير)، ثم مجلد المستخدم
            rv = ROOT / '03_assets/clips' / f'{sid}.mp4'; v = rv if rv.exists() else v
        a = auds.get(sid) if dlg else None
        rows.append(dict(id=sid, scene=s['scene'], mode=s['mode'], dur=s['duration'], dlg=dlg, video=v, voice=a,
                         who=(s['audio']['dialogue'][0]['who'] if dlg else ''), tr=s.get('transition_in', 'cut')))
    return rows, titles, music, vids, auds


def inventory(a):
    rows, titles, music, vids, auds = plan(a.src, a.music)
    out = ROOT / '05_edit'; out.mkdir(exist_ok=True)
    with open(out / 'inventory.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['shot', 'mode', 'speaker', 'video', 'voice', 'video_sec', 'voice_sec', 'note'])
        for r in rows:
            vs = dur(r['video']) if r['video'] else 0; as_ = dur(r['voice']) if r['voice'] else 0
            note = []
            if not r['video']: note.append('NO VIDEO' + (' → freeze prev' if r['voice'] else ' → skipped'))
            if r['dlg'] and not r['voice']: note.append('NO VOICE → Flow audio kept')
            if r['video'] and as_ > vs + .05: note.append(f'voice longer by {as_ - vs:.1f}s → freeze tail')
            r['vs'], r['as'], r['note'] = vs, as_, '; '.join(note)
            w.writerow([r['id'], r['mode'], r['who'], r['video'] or '', r['voice'] or '', f'{vs:.2f}', f'{as_:.2f}', r['note']])
    nv = sum(1 for r in rows if r['video']); nd = sum(1 for r in rows if r['dlg']); na = sum(1 for r in rows if r['voice'])
    print(f'\nلقطات لها فيديو: {nv}/{len(rows)}   ·   أصوات الحوار: {na}/{nd}   ·   موسيقى: {music or "— لا يوجد"}')
    print(f'ملفات فيديو بأرقام لقطات في المجلد: {len(vids)}   ·   ملفات صوت: {len(auds)}')
    miss_v = [r['id'] for r in rows if not r['video']]; miss_a = [r['id'] for r in rows if r['dlg'] and not r['voice']]
    if miss_v: print('ينقص فيديو:', ' '.join(miss_v))
    if miss_a: print('ينقص صوت:', ' '.join(miss_a))
    longv = [f"{r['id']}(+{r['as'] - r['vs']:.1f})" for r in rows if r['video'] and r['as'] > r['vs'] + .05]
    if longv: print('صوت أطول من الفيديو (سيُجمَّد آخر إطار):', ' '.join(longv))
    print(f'\nالتفاصيل: {out / "inventory.csv"}')


# ---------------------------------------------------------------- build
def vf_base(W, H, extra=''):
    return f'scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,fps={FPS}{extra},format=yuv420p'


def enc(W, draft):
    return ['-c:v', 'libx264', '-preset', 'ultrafast' if draft else 'medium', '-crf', '26' if draft else '18', '-pix_fmt', 'yuv420p',
            '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2']


def segment(job, W, H, draft):
    """يصنع مقطعًا موحدًا (W×H، 24fps، صوت ستيريو 48k) لكل عنصر في الخط الزمني."""
    k, dst = job['kind'], job['dst']
    if k == 'card':
        run([FF, '-y', '-v', 'error', '-i', job['file'], '-vf', vf_base(W, H), '-af', 'aresample=48000', *enc(W, draft), dst]); return
    T = job['T']; fin = job.get('fin', 0); fout = job.get('fout', 0)
    fades = (f',fade=in:st=0:d={fin}' if fin else '') + (f',fade=out:st={T - fout:.3f}:d={fout}' if fout else '')
    cmd = [FF, '-y', '-v', 'error']
    if k == 'freeze':  # إطار ثابت من اللقطة السابقة + تقريب بطيء
        cmd += ['-loop', '1', '-framerate', str(FPS), '-t', f'{T:.3f}', '-i', job['still']]
        vchain = f'[0:v]scale={W * 2}:{H * 2},zoompan=z=\'min(1.0+0.0007*on,1.12)\':x=\'iw/2-(iw/zoom/2)\':y=\'ih/2-(ih/zoom/2)\':d=1:s={W}x{H}:fps={FPS},setsar=1,format=yuv420p{fades}[v]'
        has_clip_audio = False
    else:
        cmd += ['-i', job['file']]
        pad = max(0.0, T - job['vdur'] + .05)
        vchain = f'[0:v]trim=start={job.get("in", 0)}:duration={T:.3f},setpts=PTS-STARTPTS,' + vf_base(W, H, (f',tpad=stop_mode=clone:stop_duration={pad:.3f}' if pad > .04 else '')) + f',trim=duration={T:.3f}{fades}[v]'
        has_clip_audio = job['clip_audio']
    idx = 1
    if job.get('overlay'):
        cmd += ['-loop', '1', '-t', f'{T:.3f}', '-i', job['overlay']]; o = idx; idx += 1
        st, en = .4, min(T - .4, 4.6)
        vchain += f';[{o}:v]scale={W}:{H},format=rgba,fade=in:st={st}:d=0.4:alpha=1,fade=out:st={max(st + .5, en - .4):.2f}:d=0.4:alpha=1[ov];[v][ov]overlay=0:0:shortest=1[v2]'
        vout = '[v2]'
    else:
        vout = '[v]'
    achains = []
    if job.get('voice'):
        cmd += ['-i', job['voice']]; vi = idx; idx += 1
        achains.append(f'[{vi}:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,adelay=250|250,volume=1.0[vo]')
    if has_clip_audio and job.get('clip_vol', 0) > 0:
        achains.append(f'[0:a]atrim=start={job.get("in", 0)}:duration={T:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,volume={job["clip_vol"]}[ca]')
    cmd += ['-f', 'lavfi', '-t', f'{T:.3f}', '-i', 'anullsrc=r=48000:cl=stereo']; si = idx
    labels = [x.split('[')[-1].rstrip(']') for x in achains]
    amix = ''.join(f'[{l}]' for l in labels) + f'[{si}:a]'
    achain = ';'.join(achains + [f'{amix}amix=inputs={len(labels) + 1}:normalize=0:duration=longest,atrim=duration={T:.3f}' + (f',afade=t=in:d={fin}' if fin else '') + (f',afade=t=out:st={T - fout:.3f}:d={fout}' if fout else '') + '[a]'])
    cmd += ['-filter_complex', vchain + ';' + achain, '-map', vout, '-map', '[a]', '-t', f'{T:.3f}', *enc(W, draft), dst]
    run(cmd)


def build(a):
    t0 = time.time()
    rows, titles, music, *_ = plan(a.src, a.music)
    W, H = (1280, 720) if a.draft else (1920, 1080)
    out = ROOT / '05_edit'; seg_dir = out / ('_seg_draft' if a.draft else '_seg'); seg_dir.mkdir(parents=True, exist_ok=True)
    cards = out / 'cards'; ovl = out / 'overlays'
    jobs, last_still, prev_scene = [], None, None
    def add(**j):
        j['dst'] = str(seg_dir / f'{len(jobs):03d}_{j["name"]}.mp4'); jobs.append(j)
    if (cards / 'OPEN.mp4').exists(): add(kind='card', name='OPEN', file=str(cards / 'OPEN.mp4'))
    scene_rows = {}
    for r in rows: scene_rows.setdefault(r['scene'], []).append(r)
    for sc, rs in scene_rows.items():
        if (cards / f'CH{sc}.mp4').exists(): add(kind='card', name=f'CH{sc}', file=str(cards / f'CH{sc}.mp4'))
        present = [r for r in rs if r['video'] or r['voice']]
        for i, r in enumerate(present):
            if r['mode'] == 'card': continue
            first, lastr = i == 0, i == len(present) - 1
            fin = .4 if first or r['tr'] in ('fadeblack', 'dissolve') else 0
            fout = .5 if lastr or (i + 1 < len(present) and present[i + 1]['tr'] in ('fadeblack', 'dissolve')) else 0
            vo = str(r['voice']) if r['voice'] else None; vo_len = dur(r['voice']) if vo else 0
            ov = ovl / f'{r["id"]}.png'; ov = str(ov) if ov.exists() else None
            if r['video']:
                vd = dur(r['video']) or r['dur']
                if r['mode'] == 'mg': T = min(vd, r['dur']) if not vo else max(min(vd, r['dur']), vo_len + .45)
                elif vo: T = max(2.6, vo_len + .7)   # قص اللقطة على طول الجملة
                else: T = min(vd, r['dur'])
                T = max(T, fin + fout + .5)
                clip_vol = 0 if vo or r['mode'] == 'mg' else (.0 if r['dlg'] else .55)
                add(kind='clip', name=r['id'], file=str(r['video']), vdur=vd, T=T, voice=vo, clip_audio=has_audio(r['video']),
                    clip_vol=clip_vol if not (r['dlg'] and not vo) else 1.0, overlay=ov, fin=fin, fout=fout)
                # آخر إطار لاستخدامه بديلًا للقطات الناقصة
                still = seg_dir / f'still_{r["id"]}.jpg'
                if not still.exists():
                    try: run([FF, '-y', '-v', 'error', '-sseof', '-0.3', '-i', str(r['video']), '-frames:v', '1', '-q:v', '3', str(still)])
                    except Exception: still = None
                last_still = str(still) if still else last_still
            elif vo and last_still:
                add(kind='freeze', name=r['id'] + '_freeze', still=last_still, T=max(2.6, vo_len + .7), voice=vo, overlay=ov, fin=fin, fout=fout)
    if (cards / 'END.mp4').exists(): add(kind='card', name='END', file=str(cards / 'END.mp4'))

    print(f'الخط الزمني: {len(jobs)} عنصرًا — جاري التصيير ({"مسودة 720p" if a.draft else "نهائي 1080p"}) …', flush=True)
    done = [0]
    def work(j):
        if Path(j['dst']).exists() and not a.force: done[0] += 1; return
        segment(j, W, H, a.draft); done[0] += 1
        if done[0] % 10 == 0: print(f'  {done[0]}/{len(jobs)}', flush=True)
    errs = []
    with ThreadPoolExecutor(max_workers=a.jobs or max(2, (os.cpu_count() or 4) // 2)) as ex:
        for j, f in [(j, ex.submit(work, j)) for j in jobs]:
            try: f.result()
            except Exception as e: errs.append((j['name'], str(e)))
    for n, e in errs: print('✗', n, e[:400])
    good = [j for j in jobs if Path(j['dst']).exists() and Path(j['dst']).stat().st_size > 1000]
    lst = seg_dir / 'list.txt'
    lst.write_text(''.join(f"file '{Path(j['dst']).as_posix()}'\n" for j in good), encoding='utf-8')
    prog = out / ('program_draft.mp4' if a.draft else 'program.mp4')
    run([FF, '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', prog])
    total = dur(prog)
    final = Path(a.out) if a.out else out / ('final_draft.mp4' if a.draft else 'final.mp4')
    # الموسيقى: حلقة تحت البرنامج كله، تنخفض تلقائيًا تحت الكلام، ثم ضبط الصوت −14 LUFS
    if music and Path(music).exists():
        fc = (f'[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={a.music_vol},afade=t=in:d=2,afade=t=out:st={max(0, total - 4):.2f}:d=4[m];'
              f'[0:a]asplit=2[p][key];[m][key]sidechaincompress=threshold=0.02:ratio=8:attack=30:release=600[md];'
              f'[p][md]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]')
        run([FF, '-y', '-v', 'error', '-i', prog, '-stream_loop', '-1', '-i', music, '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
             '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{total:.3f}', '-movflags', '+faststart', final])
    else:
        run([FF, '-y', '-v', 'error', '-i', prog, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', final])
    m, s = divmod(int(total), 60)
    print(f'\n✅ {final}   المدة {m}:{s:02d}   ({len(good)} عنصرًا، {len(errs)} خطأ)   في {int(time.time() - t0)} ث')


def main():
    global FF, FP
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['inventory', 'build'])
    ap.add_argument('--src', required=True); ap.add_argument('--music'); ap.add_argument('--music-vol', type=float, default=.22)
    ap.add_argument('--draft', action='store_true'); ap.add_argument('--force', action='store_true'); ap.add_argument('--jobs', type=int)
    ap.add_argument('--out'); ap.add_argument('--ffmpeg', default='ffmpeg')
    a = ap.parse_args()
    FF = a.ffmpeg; FP = str(Path(a.ffmpeg).with_name('ffprobe' + Path(a.ffmpeg).suffix)) if a.ffmpeg != 'ffmpeg' else 'ffprobe'
    if not shutil.which(FF) and not Path(FF).exists(): sys.exit('ffmpeg غير مثبت. على ويندوز: winget install Gyan.FFmpeg ثم افتح نافذة جديدة.')
    inventory(a) if a.cmd == 'inventory' else build(a)


if __name__ == '__main__':
    main()
