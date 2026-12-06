#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مقاطع تجريبية مزيفة لكل اللقطات الـ١٣٩ — لاختبار خط المونتاج كاملًا قبل وصول مقاطع فلو.

  python3 tools/v2/edit/fake_clips.py OUT_DIR [--res 1280x720]

لكل لقطة: صورة اختبار بلون المشهد + انحراف عشوائي في التعريض والحرارة (لاختبار مطابقة اللون)،
ورقم اللقطة والمتحدث. لقطات الحوار: «كلام» صناعي (ضوضاء بنطاق الصوت البشري بإيقاع مقاطع) يبدأ بعد
٠٫٤–٠٫٩ث ويستمر بالمدة المقدّرة. لا تُستخدم أبدًا في النسخة الحقيقية.
"""
import os, random, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import sh, shotlist  # noqa: E402

HUES = [40, 30, 210, 45, 35, 190, 30, 45, 200]


def make(s, out, res):
    rnd = random.Random(s['id'])
    w, h = res
    talk = s['kind'] in ('talk', 'chorus')
    dur = 8.0 if talk else max(3.0, float(s.get('flow_seconds') or 6))
    expo = rnd.uniform(-0.12, 0.12)
    temp = rnd.uniform(-0.10, 0.10)
    hue = HUES[s['scene']] + rnd.uniform(-8, 8)
    txt = f"{s['id']} {s['kind']}".replace(':', r'\:')
    vf = (f"hue=h={hue:.0f}:s=0.8,eq=brightness={expo:.3f}:contrast=1.05,"
          f"colorchannelmixer=rr={1 + temp:.3f}:bb={1 - temp:.3f},"
          f"drawtext=text='{txt}':fontcolor=white:fontsize={h // 12}:x=(w-tw)/2:y=h*0.42:box=1:boxcolor=black@0.4")
    if talk:
        st = rnd.uniform(0.4, 0.9)
        ln = min(7.0 - st, float(s['est_seconds']) * 1.07)
        # ضوضاء بنطاق الصوت × غلاف مقاطع (٤–٥ مقاطع/ث) — صمت قبل وبعد
        a = (f"anoisesrc=d={dur}:c=pink:r=48000:a=0.5,highpass=f=200,lowpass=f=3500,"
             f"volume='if(between(t,{st:.2f},{st + ln:.2f}),0.25+0.75*abs(sin(PI*4.5*t)),0)':eval=frame,"
             f"volume=0.9")
    else:
        a = f"anoisesrc=d={dur}:c=brown:r=48000:a=0.01"
    sh(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', f'testsrc2=s={w}x{h}:r=24:d={dur}', '-f', 'lavfi', '-i', a,
        '-vf', vf, '-shortest', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '26', '-c:a', 'aac', '-b:a', '128k',
        os.path.join(out, f"{s['id']}.mp4")], check=True)
    return s['id']


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    out = sys.argv[1]
    res = (1280, 720)
    if '--res' in sys.argv:
        res = tuple(map(int, sys.argv[sys.argv.index('--res') + 1].split('x')))
    os.makedirs(out, exist_ok=True)
    shots = shotlist()['shots']
    with ThreadPoolExecutor(4) as ex:
        for i, sid in enumerate(ex.map(lambda s: make(s, out, res), shots)):
            if i % 20 == 0:
                print(f'{i + 1}/{len(shots)} {sid}')
    print(f'✓ {len(shots)} مقطعًا تجريبيًا ⇒ {out}')
