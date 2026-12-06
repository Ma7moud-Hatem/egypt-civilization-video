#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تصيير الصورة من V2/edit/timeline.json (04_MONTAGE_PLAN.md §٢، §٦).

  python3 tools/v2/edit/picture.py [--scale 0.5] [--jobs 2]   ⇒ 03_assets/edit_cache/picture[_s50].mp4 (بلا صوت)

لكل لقطة: قص + تسريع ⇐ LUT اللقطة (grade.py) ⇐ دفع رقمي ناعم (تكبير ٢× ثم zoompan = دقة نصف بكسل) ⇐ تشطيب
(هالة ضوئية حول الإضاءات العالية + حبيبات فيلم + تظليل أطراف). ثم الطبقات: بدائل الموشن واللقطات المغطاة فوق الصورة،
ثم عناصر الموشن الشفافة، ثم الومضات الذهبية. القطع المصيّرة تُخزَّن (الإعادة تصيّر المتغير فقط).
"""
import hashlib, json, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CACHE, OUTDIR, W, H, FPS, sh, load_json  # noqa: E402

GOLD = '0xF5D27A'


def args():
    a = sys.argv[1:]
    scale = float(a[a.index('--scale') + 1]) if '--scale' in a else 1.0
    jobs = int(a[a.index('--jobs') + 1]) if '--jobs' in a else 2
    return scale, jobs


def nframes(ev):
    return int(round(ev['t1'] * FPS)) - int(round(ev['t0'] * FPS))


def finish(ev, w, h, s):
    """هالة + تظليل + حبيبات (لا تُطبق على الموشن جرافيك الكامل)."""
    grain = 11 if ev.get('look') == 'memory' else 5
    sig = max(2, 14 * s)
    return (f"format=gbrp,split[m][h];[h]curves=all='0/0 0.78/0 1/1',gblur=sigma={sig:.1f},"
            f"colorchannelmixer=rr=1:gg=0.38:bb=0.18[hh];[m][hh]blend=all_mode=screen:all_opacity=0.32,"
            f"vignette=angle=PI/5:mode=forward,format=yuv420p,noise=alls={grain}:allf=t")


def seg_filter(ev, w, h, s):
    n = nframes(ev)
    k = ev['kind']
    if k == 'missing':
        txt = f"{ev['id']}  —  MISSING".replace(':', r'\:')
        return None, (f"color=c=0x1d1d1d:s={w}x{h}:r={FPS},drawtext=text='{txt}':fontcolor=0xF5D27A:fontsize={int(64 * s)}:"
                      f"x=(w-tw)/2:y=(h-th)/2")
    if k == 'mg':
        return (f"scale={w}:{h}:flags=lanczos,fps={FPS},format=yuv420p,tpad=stop_mode=clone:stop_duration=30"), None
    lut = os.path.join(CACHE, 'luts', f"{ev.get('lut') or ev['id']}.cube")
    lutf = f"lut3d=file='{lut}':interp=tetrahedral," if os.path.exists(lut) else ''
    if k == 'hold':
        d = 1 - ev.get('dark', 0.3)
        return (f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},{lutf}"
                f"colorchannelmixer=rr={d}:gg={d}:bb={d},fps={FPS},tpad=stop_mode=clone:stop_duration=30,"
                f"{finish(ev, w, h, s)}"), None
    spd = ev.get('speed', 1.0)
    z0, z1 = ev.get('z0', 1.0), ev.get('z1', 1.0)
    zexpr = f"{z0}+({z1 - z0})*on/{max(n - 1, 1)}"
    return (f"setpts=(PTS-STARTPTS)/{spd},fps={FPS},tpad=stop_mode=clone:stop_duration=30,"
            f"scale={2 * w}:{2 * h}:force_original_aspect_ratio=increase:flags=lanczos,crop={2 * w}:{2 * h},{lutf}"
            f"zoompan=z='{zexpr}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={w}x{h}:fps={FPS},"
            f"{finish(ev, w, h, s)}"), None


def render_seg(ev, w, h, s, outdir):
    key = hashlib.sha1(json.dumps([ev, w, h, os.path.getmtime(ev['file']) if ev.get('file') else 0,
                                   os.path.getmtime(os.path.join(CACHE, 'luts', f"{ev.get('lut') or ev['id']}.cube"))
                                   if os.path.exists(os.path.join(CACHE, 'luts', f"{ev.get('lut') or ev['id']}.cube")) else 0],
                                  sort_keys=True, default=str).encode()).hexdigest()[:12]
    out = os.path.join(outdir, f"{ev['id']}_{key}.mp4")
    if os.path.exists(out):
        return out
    vf, src = seg_filter(ev, w, h, s)
    n = nframes(ev)
    cmd = ['ffmpeg', '-y', '-v', 'error']
    if src:
        cmd += ['-f', 'lavfi', '-i', src]
        vf = 'format=yuv420p'
    elif ev['kind'] == 'hold':
        cmd += ['-sseof', '-0.1', '-i', ev['file']]
    elif ev['kind'] == 'mg':
        cmd += ['-i', ev['file']]
    else:
        cmd += ['-ss', f"{ev.get('src_in', 0):.3f}", '-i', ev['file']]
    q = ['-preset', 'veryfast', '-crf', '14'] if s >= 1 else ['-preset', 'ultrafast', '-crf', '20']
    cmd += ['-an', '-vf', vf, '-frames:v', str(n), '-r', str(FPS), '-c:v', 'libx264', *q, '-pix_fmt', 'yuv420p', out + '.tmp.mp4']
    sh(cmd, check=True)
    os.replace(out + '.tmp.mp4', out)
    return out


def main():
    s, jobs = args()
    T = load_json(os.path.join(OUTDIR, 'timeline.json'))
    if not T:
        sys.exit('لا يوجد V2/edit/timeline.json — شغّلوا timeline.py أولًا')
    w, h = int(W * s) // 2 * 2, int(H * s) // 2 * 2
    tag = '' if s == 1 else f'_s{int(s * 100)}'
    segdir = os.path.join(CACHE, f'segments{tag}')
    os.makedirs(segdir, exist_ok=True)

    V = sorted(T['video'], key=lambda e: e['t0'])
    # الثغرات (لا يُفترض وجودها) ⇒ تمديد اللقطة السابقة
    for a, b in zip(V, V[1:]):
        if b['t0'] - a['t1'] > 1e-3 or a['t1'] > b['t0']:
            a['t1'] = b['t0']
    opaque = [o for o in T['overlays'] if o['kind'] != 'mg' or not o.get('alpha')]
    alpha = [o for o in T['overlays'] if o['kind'] == 'mg' and o.get('alpha') and o.get('file')]

    with ThreadPoolExecutor(jobs) as ex:
        base_parts = list(ex.map(lambda e: render_seg(e, w, h, s, segdir), V))
        op_parts = list(ex.map(lambda e: render_seg(e, w, h, s, segdir) if (e.get('file') or e['kind'] == 'missing') else None, opaque))
    print(f'picture: {len(base_parts)} قطعة أساسية · {sum(1 for p in op_parts if p)} بديل/لقطة مغطاة')

    lst = os.path.join(segdir, 'concat.txt')
    with open(lst, 'w') as f:
        f.writelines(f"file '{p}'\n" for p in base_parts)
    base = os.path.join(CACHE, f'base{tag}.mp4')
    sh(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', base], check=True)

    # ── الطبقات: البدائل المعتمة ثم الشفافة ثم الومضات ──
    inputs, chains, last = ['-i', base], [], '0:v'
    k = 1
    for ev, p in [(e, p) for e, p in zip(opaque, op_parts) if p] + [(e, e['file']) for e in alpha]:
        d = ev['t1'] - ev['t0']
        inputs += ['-i', p]
        pre = '' if p in op_parts else f"scale={w}:{h},"
        chains.append(f"[{k}:v]{pre}trim=duration={d:.4f},setpts=PTS-STARTPTS+{ev['t0']:.4f}/TB[o{k}]")
        chains.append(f"[{last}][o{k}]overlay=eof_action=pass:enable='between(t,{ev['t0']:.4f},{ev['t1'] - 0.001:.4f})'[v{k}]")
        last, k = f'v{k}', k + 1
    for i, ft in enumerate(T.get('flashes', [])):
        chains.append(f"color=c={GOLD}:s={w}x{h}:r={FPS}:d=0.34,format=rgba,fade=in:st=0:d=0.06:alpha=1,"
                      f"fade=out:st=0.08:d=0.26:alpha=1,colorchannelmixer=aa=0.55,setpts=PTS-STARTPTS+{max(0, ft - 0.06):.4f}/TB[f{i}]")
        chains.append(f"[{last}][f{i}]overlay=eof_action=pass[fv{i}]")
        last = f'fv{i}'
    chains.append(f'[{last}]format=yuv420p[out]')
    out = os.path.join(CACHE, f'picture{tag}.mp4')
    script = os.path.join(segdir, 'overlay.ffgraph')
    with open(script, 'w') as f:
        f.write(';\n'.join(chains))
    q = ['-preset', 'medium', '-crf', '14'] if s >= 1 else ['-preset', 'veryfast', '-crf', '20']
    sh(['ffmpeg', '-y', '-v', 'error', *inputs, '-filter_complex_script', script, '-map', '[out]', '-t', f"{T['duration']:.4f}",
        '-r', str(FPS), '-c:v', 'libx264', *q, '-pix_fmt', 'yuv420p', '-an', out], check=True)
    print(f'✓ الصورة ⇒ {os.path.relpath(out)} ({len(opaque) + len(alpha)} طبقة · {len(T.get("flashes", []))} ومضة)')
    return out


if __name__ == '__main__':
    main()
