#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""المكساج من V2/edit/timeline.json (04_MONTAGE_PLAN.md §٨) ⇒ 03_assets/edit_cache/mix.wav + V2/edit/mix_report.md

  python3 tools/v2/edit/mix.py

الطبقات:
  · الحوار: سلسلة واحدة لكل شخصية في كل لقطاتها — HPF ٨٠ (رجال) / ١٠٠ (فتيات) هرتز · de-ess · ضغط ٣:١ · +٢dB عند ٤ ك.هرتز
    · كل جملة على −٢٠ LUFS (loudnorm بمرورين). الملك: دفء + صدى قاعة ثابت ١٫٢ث بنسبة ١١٪.
  · سرير المكان: 04_audio/beds/<museum|maskhall|demo|road|kosen|outdoor>.wav، وإن غاب يُولَّد سرير هادئ مؤقت.
  · الموسيقى: 04_audio/music/music_0N*.{wav,mp3,flac,m4a} بتداخل ١٫٥ث، وخفض آلي −٩dB تحت الكلام.
    إن غاب مقطع يُوضع «بساط» نغمي مؤقت (للمراجعة فقط — يظهر في التقرير).
  · المؤثرات: 04_audio/sfx/<الاسم>*.{wav,mp3,flac} في أوقاتها من إشارات الموشن جرافيك والومضات؛ وإن غاب الملف
    يُستخدم بديل مولَّد بالكود (sfx_synth.py) ويُذكر في التقرير.
  · النهائي: loudnorm بمرورين ⇒ −١٤ LUFS متكامل · −١ dBTP.
"""
import glob, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import AUDIO, CACHE, OUTDIR, SR, MALE, sh, load_json  # noqa: E402
import sfx_synth  # noqa: E402

DUCK_DB = -9.0
XF = 1.5
LINE_LUFS = -20
BED_DB = -40          # RMS السرير
MUSIC_DB = -24        # RMS الموسيقى قبل الخفض (يُضاف كسب كل مقطع من التايملاين)
SFX_PEAK_DB = -10
KING = 'الملك'


def db(x):
    return 10 ** (x / 20)


def decode(path, start=0.0, dur=None, af=None):
    """أي ملف صوت ⇒ مصفوفة (n, 2) float32 بتردد 48k."""
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{start:.3f}', '-i', path]
    if dur:
        cmd += ['-t', f'{dur:.3f}']
    if af:
        cmd += ['-af', af]
    cmd += ['-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    import subprocess
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode()[-600:])
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


def find(dirname, stem):
    for ext in ('wav', 'flac', 'mp3', 'm4a', 'aif', 'aiff', 'ogg'):
        hits = sorted(glob.glob(os.path.join(AUDIO, dirname, f'{stem}*.{ext}')))
        if hits:
            return hits[0]
    return None


def fade(x, a=0.01, b=0.01):
    n = len(x)
    ia, ib = min(n, int(a * SR)), min(n, int(b * SR))
    if ia:
        x[:ia] *= np.linspace(0, 1, ia)[:, None]
    if ib:
        x[n - ib:] *= np.linspace(1, 0, ib)[:, None]
    return x


def put(bus, x, t, gain=1.0):
    i = int(round(t * SR))
    if i >= len(bus):
        return
    x = x[:len(bus) - i]
    bus[i:i + len(x)] += x * gain


def fft_filter(x, f_lo=None, f_hi=None, tilt=0.0):
    """ترشيح بسيط بالـFFT (للأسرّة المولّدة فقط)."""
    X = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(len(x), 1 / SR)[:, None]
    g = np.ones_like(f)
    if f_lo:
        g *= 1 / np.sqrt(1 + (f_lo / np.maximum(f, 1)) ** 4)
    if f_hi:
        g *= 1 / np.sqrt(1 + (f / f_hi) ** 4)
    if tilt:
        g *= (np.maximum(f, 20) / 1000) ** tilt
    return np.fft.irfft(X * g, n=len(x), axis=0).astype(np.float32)


def rms_norm(x, target_db):
    r = np.sqrt(np.mean(x ** 2) + 1e-12)
    return x * (db(target_db) / r)


# ───────────── الحوار ─────────────
def dialogue_chain(who):
    hp = 80 if who in MALE else 100
    ch = [f'highpass=f={hp}:poles=2', 'deesser=i=0.4:f=0.55', 'acompressor=threshold=0.125:ratio=3:attack=8:release=120:makeup=1.6',
          'equalizer=f=4000:t=q:w=1.2:g=2']
    if who == KING:
        ch.append('equalizer=f=280:t=q:w=1.0:g=2.5')
    return ','.join(ch)


def loudnorm2(path_in, path_out, lufs, tp=-3.0, lra=9):
    r = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', path_in, '-af', f'loudnorm=I={lufs}:TP={tp}:LRA={lra}:print_format=json',
            '-f', 'null', '-'])
    m = json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1])
    if float(m['input_i']) < -70:          # صمت تام
        sh(['ffmpeg', '-y', '-v', 'error', '-i', path_in, path_out], check=True)
        return m
    sh(['ffmpeg', '-y', '-v', 'error', '-i', path_in, '-af',
        f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
        f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", '-ar', str(SR), path_out], check=True)
    return m


def hall_ir(rt=1.2, seed=7):
    rng = np.random.default_rng(seed)
    n = int(rt * SR)
    t = np.arange(n) / SR
    env = np.exp(-6.91 * t / rt)
    ir = rng.standard_normal((n, 2)).astype(np.float32) * env[:, None]
    ir = fft_filter(ir, f_lo=200, f_hi=5000)
    ir[:int(0.012 * SR)] = 0                         # ما قبل الانعكاس الأول
    return ir / np.sqrt(np.sum(ir ** 2, axis=0, keepdims=True))


def convolve(x, ir):
    n = len(x) + len(ir) - 1
    N = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, N, axis=0) * np.fft.rfft(ir, N, axis=0), N, axis=0)[:n].astype(np.float32)


def line_audio(d, tmp, ir):
    """جملة واحدة: قص + تسريع + سلسلة الشخصية + −٢٠ LUFS."""
    if not d.get('file'):
        return None
    dur = d['t1'] - d['t0']
    raw = os.path.join(tmp, f"{d['id']}_raw.wav")
    out = os.path.join(tmp, f"{d['id']}.wav")
    sh(['ffmpeg', '-y', '-v', 'error', '-ss', f"{d['src_in']:.3f}", '-t', f"{dur * d['speed'] + 0.05:.3f}", '-i', d['file'], '-vn',
        '-af', f"atempo={d['speed']},{dialogue_chain(d['who'])}", '-ac', '1', '-ar', str(SR), raw], check=True)
    loudnorm2(raw, out, LINE_LUFS)
    x = decode(out)[:int(dur * SR)]
    if d['who'] == KING:
        wet = convolve(x, ir)
        x = np.pad(x, ((0, len(wet) - len(x)), (0, 0))) * 0.89 + wet * 0.11 * 2.2
    return fade(x, 0.008, 0.03)


# ───────────── الأسرّة ─────────────
BED_SYNTH = {   # (لون الضوضاء tilt, منخفض, مرتفع, طنين هرتز, تموج)
    'museum': (-0.5, 60, 1500, 0, 0.05), 'maskhall': (-0.9, 40, 600, 50, 0.03), 'demo': (-0.5, 80, 2500, 100, 0.02),
    'road': (-1.0, 30, 900, 0, 0.35), 'kosen': (-0.5, 70, 2000, 50, 0.02), 'outdoor': (-1.0, 30, 1200, 0, 0.3),
}


def bed_audio(loc, dur, seed):
    p = find('beds', loc)
    n = int(dur * SR)
    if p:
        x = decode(p)
        reps = int(np.ceil(n / max(len(x), 1)))
        return rms_norm(np.tile(x, (reps, 1))[:n], BED_DB), True
    tilt, lo, hi, hum, wob = BED_SYNTH[loc]
    rng = np.random.default_rng(seed)
    x = fft_filter(rng.standard_normal((n, 2)).astype(np.float32), f_lo=lo, f_hi=hi, tilt=tilt)
    t = np.arange(n) / SR
    if wob:
        x *= (1 + wob * np.sin(2 * np.pi * 0.13 * t + rng.uniform(0, 6)))[:, None]
    if hum:
        x += 0.08 * np.std(x) * np.sin(2 * np.pi * hum * t)[:, None]
    return rms_norm(x, BED_DB), False


# ───────────── الموسيقى ─────────────
PAD_CHORDS = {1: [55, 82.4, 110, 164.8], 2: [146.8, 220, 293.7, 370], 3: [61.7, 92.5, 123.5], 4: [65.4, 98, 130.8, 196],
              5: [110, 164.8, 220, 277.2], 6: [73.4, 110, 146.8, 220], 7: [87.3, 130.8, 174.6, 220, 261.6]}


def pad(track, dur):
    """بساط نغمي مؤقت إن غاب ملف الموسيقى."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n, np.float32)
    for i, f in enumerate(PAD_CHORDS[track]):
        x += np.sin(2 * np.pi * f * t * (1 + 0.0015 * np.sin(2 * np.pi * 0.2 * t + i))).astype(np.float32) / (i + 1.5)
    if track in (1, 5, 6):  # نبض
        bpm = {1: 95, 5: 105, 6: 115}[track]
        x *= (0.6 + 0.4 * np.exp(-((t * bpm / 60) % 1) * 6)).astype(np.float32)
    return np.stack([x, np.roll(x, 240)], 1)


def music_audio(m, total):
    p = find('music', f"music_0{m['track']}")
    start = max(0.0, m['t0'] - (XF if m['t0'] > 0 else 0))
    end = min(total, m['t1'] + (XF if m['t1'] < total else 0))
    dur = end - start
    if p:
        x = decode(p)
        reps = int(np.ceil(dur * SR / max(len(x), 1)))
        x = np.tile(x, (reps, 1))[:int(dur * SR)]
        real = True
    else:
        x, real = pad(m['track'], dur), False
    x = rms_norm(x, MUSIC_DB + m.get('gain', 0))
    return start, fade(x, XF if start > 0 else 0.01, XF if end < total else 2.0), real


def duck_env(dlg, n):
    """غلاف الخفض من طاقة الحوار (نوافذ ١٠ م.ث، هجوم ٨٠ م.ث، تحرير ٤٠٠ م.ث)."""
    hop = SR // 100
    m = len(dlg) // hop
    e = np.sqrt(np.mean(dlg[:m * hop].reshape(m, hop, 2) ** 2, axis=(1, 2)))
    act = (e > db(-45)).astype(np.float32)
    g = np.zeros(m, np.float32)
    a, r = 1 - np.exp(-1 / 8), 1 - np.exp(-1 / 40)
    v = 0.0
    for i in range(m):          # حلقة بسيطة (~٦٠٠٠٠ خطوة)
        v += (a if act[i] > v else r) * (act[i] - v)
        g[i] = v
    gain = 1 - g * (1 - db(DUCK_DB))
    return np.interp(np.arange(n) / hop, np.arange(m), gain).astype(np.float32)


def main():
    T = load_json(os.path.join(OUTDIR, 'timeline.json'))
    if not T:
        sys.exit('لا يوجد V2/edit/timeline.json — شغّلوا timeline.py أولًا')
    total = T['duration']
    n = int(np.ceil(total * SR))
    tmp = os.path.join(CACHE, 'audio')
    os.makedirs(tmp, exist_ok=True)
    dlg, beds, mus, fx = (np.zeros((n, 2), np.float32) for _ in range(4))
    rep = dict(missing_lines=[], beds_synth=set(), music_pad=[], sfx_missing={}, sfx_synth={}, sfx_ok=0)

    ir = hall_ir()
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        lines = list(ex.map(lambda d: line_audio(d, tmp, ir), T['dialogue']))
    for d, x in zip(T['dialogue'], lines):
        if x is None:
            rep['missing_lines'].append(d['id'])
        else:
            put(dlg, x, d['t0'])

    for i, b in enumerate(T['beds']):
        a0, a1 = max(0, b['t0'] - 0.5), min(total, b['t1'] + 0.5)
        x, real = bed_audio(b['loc'], a1 - a0, i)
        if not real:
            rep['beds_synth'].add(b['loc'])
        put(beds, fade(x, 0.5, 0.5), a0)

    for m in T['music']:
        st, x, real = music_audio(m, total)
        if not real:
            rep['music_pad'].append(m['track'])
        put(mus, x, st)
    mus *= duck_env(dlg, n)[:, None]

    cache, synth = {}, set()
    for s in T['sfx']:
        name = s['name']
        if name not in cache:
            p = find('sfx', name)
            if not p:                        # بديل مولَّد بالكود حتى تصل الحزمة الحقيقية
                p = sfx_synth.get(name)
                if p:
                    synth.add(name)
            cache[name] = None if not p else decode(p)
            if cache[name] is not None:
                pk = np.max(np.abs(cache[name])) + 1e-9
                cache[name] = fade(cache[name] * (db(SFX_PEAK_DB) / pk), 0.002, 0.05)
        if cache[name] is None:
            rep['sfx_missing'].setdefault(name, []).append(s['src'])
        else:
            put(fx, cache[name], s['t'])
            rep['sfx_ok'] += 1
            if name in synth:
                rep['sfx_synth'].setdefault(name, []).append(s['src'])

    mix = dlg + beds + mus + fx
    stems = os.path.join(CACHE, 'stems')
    os.makedirs(stems, exist_ok=True)
    raw = os.path.join(stems, 'mix_raw.wav')
    write_wav(raw, mix)
    for name, x in [('dialogue', dlg), ('beds', beds), ('music', mus), ('sfx', fx)]:
        write_wav(os.path.join(stems, f'{name}.wav'), x)
    out = os.path.join(CACHE, 'mix.wav')
    m = loudnorm2(raw, out, -14, tp=-2.0, lra=11)   # −٢ لا −١: هامش لترميز AAC الذي يرفع الذروة الحقيقية
    report(T, rep, m)
    print(f"✓ المكساج ⇒ {os.path.relpath(out)} (قبل التطبيع {m['input_i']} LUFS) · مؤثرات: {rep['sfx_ok']} موضوعة، "
          f"{len(rep['sfx_synth'])} مولَّدًا مؤقتًا، {len(rep['sfx_missing'])} ناقصًا · موسيقى مؤقتة: {sorted(set(rep['music_pad']))}")
    return out


def write_wav(path, x):
    import wave
    y = np.clip(x, -1, 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
        i = (y * 8388607).astype('<i4').tobytes()
        b = np.frombuffer(i, np.uint8).reshape(-1, 4)[:, :3].tobytes()
        w.writeframes(b)


def report(T, rep, m):
    L = ['# تقرير المكساج — يُولَّد آليًا', '',
         f"المستوى قبل التطبيع النهائي: {m['input_i']} LUFS · ذروة {m['input_tp']} dBTP ⇒ الهدف −١٤ LUFS / −١ dBTP", '',
         f"- جمل الحوار: {len(T['dialogue']) - len(rep['missing_lines'])} من {len(T['dialogue'])}"
         + (f" (ناقص: {'، '.join(rep['missing_lines'])})" if rep['missing_lines'] else ''),
         f"- الموسيقى: {'كل المقاطع حقيقية ✅' if not rep['music_pad'] else '⚠️ بساط مؤقت بدل: ' + '، '.join(f'music_0{t}' for t in sorted(set(rep['music_pad'])))}"
         ' — ضعوا الملفات في `04_audio/music/` بأسماء `music_01…music_07`',
         f"- أسرّة المكان: {'حقيقية ✅' if not rep['beds_synth'] else '⚠️ مولّدة مؤقتًا: ' + '، '.join(sorted(rep['beds_synth']))}"
         ' — `04_audio/beds/<المكان>.wav` (museum · maskhall · demo · road · kosen · outdoor)',
         f"- المؤثرات: {rep['sfx_ok']} موضوعة"
         + (f" — ⚠️ منها {sum(map(len, rep['sfx_synth'].values()))} من {len(rep['sfx_synth'])} اسمًا **مولَّدة بالكود مؤقتًا** (`sfx_synth.py`)" if rep['sfx_synth'] else ''), '']
    if rep['sfx_synth']:
        L += ['## مؤثرات مولَّدة مؤقتًا — تُستبدل بملف حقيقي `04_audio/sfx/<الاسم>.wav`', '', '| الاسم | عدد المرات | يستخدمه |', '|---|---|---|']
        for k, v in sorted(rep['sfx_synth'].items()):
            L.append(f"| `{k}` | {len(v)} | {'، '.join(sorted(set(v)))} |")
        L.append('')
    if rep['sfx_missing']:
        L += ['## مؤثرات ناقصة (`04_audio/sfx/<الاسم>.wav`)', '', '| الاسم | عدد المرات | يستخدمه |', '|---|---|---|']
        for k, v in sorted(rep['sfx_missing'].items()):
            L.append(f"| `{k}` | {len(v)} | {'، '.join(sorted(set(v)))} |")
    with open(os.path.join(OUTDIR, 'mix_report.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
