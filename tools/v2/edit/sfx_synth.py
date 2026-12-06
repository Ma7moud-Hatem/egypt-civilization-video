#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مؤثرات صوتية مولَّدة بالكود — بديل مؤقت لكل اسم في إشارات الموشن جرافيك حتى تصل الحزمة الحقيقية.

  python3 tools/v2/edit/sfx_synth.py [OUT_DIR]        ⇒ WAV 48kHz لكل اسم (الافتراضي 03_assets/edit_cache/sfx_synth/)

mix.py يستخدمها آليًا لكل اسم لا يوجد له ملف في 04_audio/sfx/ ويذكر ذلك في mix_report.md.
الملف الحقيقي (04_audio/sfx/<الاسم>.wav) يتقدم دائمًا. كل الأصوات حتمية (البذرة = الاسم).
"""
import hashlib, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CACHE, SR  # noqa: E402

TAU = 2 * np.pi


def rng(name):
    return np.random.default_rng(int(hashlib.md5(name.encode()).hexdigest()[:8], 16))


def t_(d):
    return np.arange(int(d * SR)) / SR


def env_ad(n, a, d, curve=4.0):
    """صعود خطي a ثانية ثم هبوط أُسّي حتى النهاية."""
    t = np.arange(n) / SR
    up = np.clip(t / max(a, 1e-4), 0, 1)
    down = np.exp(-curve * np.clip(t - a, 0, None) / max(d, 1e-4))
    return up * down


def band_sweep(r, d, f0, f1, q=1.5, color=0.0):
    """ضوضاء بنطاق يتحرك من f0 إلى f1 (كتل FFT متداخلة)."""
    n = int(d * SR)
    N, hop = 2048, 512
    x = r.standard_normal(n + N)
    out = np.zeros(n + N)
    win = np.hanning(N)
    f = np.fft.rfftfreq(N, 1 / SR)
    for i in range(0, n, hop):
        c = f0 * (f1 / f0) ** (i / max(n, 1))
        g = np.exp(-0.5 * (np.log2(np.maximum(f, 1) / c) * q) ** 2)
        if color:
            g = g * (np.maximum(f, 20) / 1000) ** color
        out[i:i + N] += np.fft.irfft(np.fft.rfft(x[i:i + N] * win) * g, N) * win
    return out[:n] / (np.max(np.abs(out[:n])) + 1e-9)


def lowpass(x, fc):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 4), len(x))


def highpass(x, fc):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (fc / np.maximum(f, 1)) ** 4), len(x))


def saw(freq_t):
    ph = np.cumsum(freq_t) / SR
    return 2 * (ph % 1) - 1


def bell(f, d, partials=((1, 1), (2.76, 0.5), (5.4, 0.28), (8.93, 0.14))):
    t = t_(d)
    return sum(a * np.sin(TAU * f * k * t) * np.exp(-t * (2.5 + 1.6 * k)) for k, a in partials)


def thump(f0, f1, d=0.35, click=0.3, r=None):
    t = t_(d)
    fr = f1 + (f0 - f1) * np.exp(-t * 18)
    x = np.sin(np.cumsum(TAU * fr) / SR) * np.exp(-t * 9)
    if r is not None and click:
        x[:240] += click * r.standard_normal(240) * np.linspace(1, 0, 240)
    return x


def pings(r, d, n, f_lo, f_hi, rise=False, decay=30):
    out = np.zeros(int(d * SR))
    for _ in range(n):
        u = r.random() ** (0.6 if rise else 1.4)
        i = int(u * (len(out) - 4000))
        f = r.uniform(f_lo, f_hi) * (1 + (u if rise else 0))
        t = t_(0.25)
        place(out, np.sin(TAU * f * t) * np.exp(-t * decay) * r.uniform(0.3, 1), i / SR)
    return out


def place(out, x, at):
    i = int(at * SR)
    m = min(len(x), len(out) - i)
    if m > 0:
        out[i:i + m] += x[:m]
    return out


def stereo(x, pan=0.0, width=0.0, r=None):
    """pan ∈ [-1,1] ثابت أو مصفوفة؛ width يضيف تأخيرًا صغيرًا للقناة اليمنى."""
    p = (np.asarray(pan) + 1) / 2
    L, R = x * np.cos(p * np.pi / 2), x * np.sin(p * np.pi / 2)
    if width:
        R = np.roll(R, int(width * SR))
    return np.stack([L, R], 1)


def whoosh(r, d, f0, f1, q=1.2, peak=0.55, pan=(-0.6, 0.6), color=0.0):
    x = band_sweep(r, d, f0, f1, q, color)
    n = len(x)
    t = np.linspace(0, 1, n)
    e = np.where(t < peak, (t / peak) ** 2, np.exp(-(t - peak) / (1 - peak) * 4))
    return stereo(x * e, np.linspace(*pan, n))


def S(name):
    r = rng(name)
    if name in ('soft_swoosh',):
        return whoosh(r, 0.6, 600, 2400, 1.0, 0.45)
    if name == 'gold_whoosh':
        return whoosh(r, 1.0, 400, 5000, 1.0, 0.5) + stereo(pings(r, 1.0, 25, 3500, 7000, True), 0, 0.006)
    if name == 'dust_whoosh':
        return whoosh(r, 1.3, 3000, 500, 0.8, 0.3, (0.5, -0.7), color=-0.3)
    if name == 'map_whoosh':
        return whoosh(r, 0.9, 300, 3000, 1.3, 0.6, (-0.8, 0.2))
    if name == 'mech_whoosh':
        w = whoosh(r, 0.8, 250, 1800, 1.6, 0.6)
        return w + stereo(0.25 * np.sin(TAU * 90 * t_(0.8)) * env_ad(len(t_(0.8)), 0.3, 0.5), 0)
    if name == 'hud_sweep':
        t = t_(0.7)
        x = np.sin(TAU * np.cumsum(800 + 2400 * (t / t[-1])) / SR) * env_ad(len(t), 0.05, 0.6, 3)
        return stereo(0.5 * x, np.linspace(-0.7, 0.7, len(t))) + 0.5 * whoosh(r, 0.7, 1500, 6000, 2)
    if name in ('sparkle', 'gold_sparkle'):
        return stereo(pings(r, 1.2, 40 if name == 'sparkle' else 28, 4000, 9000), 0, 0.004)
    if name == 'shimmer':
        x = pings(r, 1.6, 70, 3000, 8000, decay=18)
        return stereo(x + 0.3 * band_sweep(r, 1.6, 7000, 7000, 2) * env_ad(len(x), 0.4, 1.2), 0, 0.007)
    if name == 'shimmer_rise':
        x = pings(r, 2.5, 120, 1500, 4500, rise=True, decay=14)
        return stereo(x + 0.4 * band_sweep(r, 2.5, 1500, 9000, 1.5) * np.linspace(0, 1, len(x)) ** 2, 0, 0.008)
    if name == 'gold_ring':
        return stereo(bell(1318.5, 2.2) + 0.5 * bell(1975.5, 2.2), 0, 0.011)
    if name == 'success_chime':
        out = np.zeros(int(1.6 * SR))
        place(out, bell(1046.5, 1.2), 0)
        place(out, bell(1568, 1.3), 0.14)
        return stereo(out, 0, 0.009)
    if name == 'pin_drop':
        out = np.zeros(int(0.9 * SR))
        place(out, 0.7 * bell(2637, 0.8), 0)
        place(out, 0.6 * thump(140, 70, 0.2), 0)
        return stereo(out, 0.2)
    if name == 'heartbeat':
        out = np.zeros(int(0.8 * SR))
        place(out, thump(70, 42, 0.3, 0, r), 0)
        place(out, 0.7 * thump(64, 40, 0.3, 0, r), 0.24)
        return stereo(lowpass(out, 180), 0)
    if name == 'hit':
        x = thump(110, 48, 1.2, 0.6, r) + 0.3 * lowpass(r.standard_normal(int(1.2 * SR)), 900) * env_ad(int(1.2 * SR), 0.002, 0.25)
        return stereo(x, 0, 0.01)
    if name == 'low_boom':
        n = int(2.6 * SR)
        x = thump(75, 32, 2.6, 0.2, r) + 0.5 * lowpass(r.standard_normal(n), 300) * env_ad(n, 0.005, 1.2, 3)
        return stereo(x, 0, 0.012)
    if name == 'braam':
        t = t_(3.0)
        x = sum(a * saw(np.full(len(t), f) * (1 + 0.003 * np.sin(TAU * 0.7 * t + k)))
                for k, (f, a) in enumerate([(49, 1), (73.4, 0.7), (98, 0.6), (146.8, 0.3)]))
        x = np.tanh(1.8 * lowpass(x, 900)) * env_ad(len(t), 0.06, 2.6, 2.2)
        return stereo(x, 0, 0.015)
    if name == 'low_drone_rise':
        t = t_(2.8)
        x = saw(45 + 30 * (t / t[-1]) ** 2) + 0.5 * saw(45.4 + 30.3 * (t / t[-1]) ** 2)
        x = lowpass(x, 400) * (t / t[-1]) ** 1.5 * np.exp(-np.clip(t - 2.6, 0, None) * 30)
        return stereo(x, 0, 0.02)
    if name == 'stone_rumble':
        n = int(2.2 * SR)
        x = lowpass(np.cumsum(r.standard_normal(n)), 180)
        x = x / (np.max(np.abs(x)) + 1e-9) * (0.6 + 0.4 * lowpass(r.standard_normal(n), 6) * 20).clip(0.2, 1.4) * env_ad(n, 0.3, 1.9, 2)
        return stereo(x, 0, 0.02)
    if name == 'dust_crumble':
        n = int(1.4 * SR)
        out = np.zeros(n)
        for _ in range(260):
            u = r.random() ** 1.8
            i = int(u * (n - 600))
            out[i:i + 400] += r.standard_normal(400) * np.exp(-np.arange(400) / 60) * r.uniform(0.2, 1)
        return stereo(highpass(out, 1500), 0, 0.005)
    if name == 'dust_wind':
        x = band_sweep(r, 1.8, 400, 1400, 0.7, -0.5)
        n = len(x)
        return stereo(x * (0.7 + 0.3 * np.sin(TAU * 1.3 * t_(1.8))) * env_ad(n, 0.6, 1.2, 2), np.linspace(0.6, -0.6, n))
    if name in ('hud_click', 'ui_tap'):
        n = int(0.08 * SR)
        x = np.zeros(n)
        x[:60] = r.standard_normal(60) * np.linspace(1, 0, 60)
        f = 3200 if name == 'hud_click' else 2200
        x += 0.6 * np.sin(TAU * f * t_(0.08)) * np.exp(-t_(0.08) * 90)
        return stereo(x, 0.15)
    if name == 'data_blip':
        out = np.zeros(int(0.35 * SR))
        for k, f in enumerate([1200, 1600, 1900]):
            t = t_(0.04)
            place(out, np.sign(np.sin(TAU * f * t)) * 0.4 * env_ad(len(t), 0.002, 0.04, 3), k * 0.09)
        return stereo(lowpass(out, 6000), 0.2)
    if name == 'scan_beep':
        t = t_(0.18)
        return stereo(np.sin(TAU * 2000 * t) * env_ad(len(t), 0.01, 0.17, 3), 0)
    if name == 'alert_beep':
        out = np.zeros(int(0.7 * SR))
        for at in (0, 0.28):
            t = t_(0.18)
            place(out, lowpass(np.sign(np.sin(TAU * 880 * t)), 4000) * 0.5 * env_ad(len(t), 0.005, 0.18, 2), at)
        return stereo(out, 0)
    if name == 'hud_glitch':
        n = int(0.35 * SR)
        x = np.zeros(n)
        for _ in range(7):
            i, m = r.integers(0, n - 3000), r.integers(500, 3000)
            seg = np.round(r.standard_normal(m) * 3) / 3 * r.uniform(0.3, 1)
            x[i:i + m] += np.repeat(seg[::8], 8)[:m]
        return stereo(highpass(x, 400), r.uniform(-0.5, 0.5))
    if name == 'ir_hum':
        t = t_(2.0)
        x = sum(np.sin(TAU * 120 * k * t) / k ** 1.3 for k in range(1, 6)) + 0.15 * r.standard_normal(len(t))
        return stereo(lowpass(x, 2500) * env_ad(len(t), 0.4, 1.6, 2) * 0.6, 0)
    if name == 'relay_click':
        out = np.zeros(int(0.2 * SR))
        for at, a in ((0, 1), (0.012, 0.6)):
            place(out, a * (r.standard_normal(200) * np.exp(-np.arange(200) / 30)), at)
        place(out, 0.5 * thump(300, 180, 0.05), 0)
        return stereo(out, 0.1)
    if name in ('motor', 'motor_start'):
        d = 2.0
        t = t_(d)
        f = 180 * (1 - np.exp(-t * 3)) + 30 if name == 'motor_start' else np.full(len(t), 180.0)
        x = 0.5 * lowpass(saw(f) + 0.4 * saw(f * 2.01), 2500) + 0.15 * lowpass(r.standard_normal(len(t)), 3000)
        x *= (1 + 0.15 * np.sin(np.cumsum(TAU * f / 6) / SR)) * env_ad(len(t), 0.05 if name == 'motor' else 0.3, 1.8, 1)
        return stereo(x, -0.2)
    if name == 'water_spray':
        n = int(2.0 * SR)
        x = highpass(r.standard_normal(n), 1800) * (0.75 + 0.25 * lowpass(r.standard_normal(n), 25) * 15).clip(0.3, 1.2)
        return stereo(x * env_ad(n, 0.08, 1.9, 1.5), 0, 0.01)
    if name == 'hooves':
        out = np.zeros(int(2.2 * SR))
        for c in range(5):
            for k, off in enumerate((0, 0.09, 0.18)):
                place(out, (0.7 + 0.3 * k / 2) * thump(160, 90, 0.12, 0.5, r), c * 0.42 + off)
        return stereo(lowpass(out, 2500), np.linspace(-0.4, 0.4, len(out)))
    if name == 'magic_glow':
        t = t_(2.2)
        x = sum(np.sin(TAU * f * t * (1 + 0.002 * np.sin(TAU * 0.5 * t + i))) for i, f in enumerate([523, 659, 784, 1046]))
        x = 0.4 * x * env_ad(len(t), 0.7, 1.5, 2.5) + pings(r, 2.2, 30, 3000, 7000, decay=20)
        return stereo(x, 0, 0.012)
    if name == 'sun_beam':
        t = t_(2.0)
        x = 0.5 * band_sweep(r, 2.0, 500, 6000, 1.2) * (t / t[-1]) + 0.3 * sum(np.sin(TAU * f * t) for f in (440, 660, 880)) * (t / t[-1]) ** 2
        return stereo(x * np.exp(-np.clip(t - 1.8, 0, None) * 25), 0, 0.01)
    if name == 'sun_flare':
        n = int(1.5 * SR)
        x = band_sweep(r, 1.5, 6000, 2000, 1.0) * env_ad(n, 0.01, 1.2, 3) + pings(r, 1.5, 40, 4000, 9000)
        return stereo(x, 0, 0.008)
    if name == 'sun_swell':
        t = t_(2.8)
        x = sum(np.sin(TAU * f * t) / (i + 1) for i, f in enumerate([220, 277.2, 330, 440, 554.4]))
        return stereo(x * np.sin(np.pi * t / t[-1]) ** 2, 0, 0.015)
    return None


def write(path, x):
    import wave
    y = np.clip(x / (np.max(np.abs(x)) + 1e-9) * 0.89, -1, 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((y * 32767).astype('<i2').tobytes())


def get(name, outdir=None):
    """مسار ملف مولَّد (يُنشأ مرة ويُخزَّن) أو None إن لم يكن للاسم وصفة."""
    outdir = outdir or os.path.join(CACHE, 'sfx_synth')
    p = os.path.join(outdir, f'{name}.wav')
    if os.path.exists(p):
        return p
    x = S(name)
    if x is None:
        return None
    os.makedirs(outdir, exist_ok=True)
    write(p, x)
    return p


NAMES = ['alert_beep', 'braam', 'data_blip', 'dust_crumble', 'dust_whoosh', 'dust_wind', 'gold_ring', 'gold_sparkle', 'gold_whoosh',
         'heartbeat', 'hit', 'hooves', 'hud_click', 'hud_glitch', 'hud_sweep', 'ir_hum', 'low_boom', 'low_drone_rise', 'magic_glow',
         'map_whoosh', 'mech_whoosh', 'motor', 'motor_start', 'pin_drop', 'relay_click', 'scan_beep', 'shimmer', 'shimmer_rise',
         'soft_swoosh', 'sparkle', 'stone_rumble', 'success_chime', 'sun_beam', 'sun_flare', 'sun_swell', 'ui_tap', 'water_spray']

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else None
    made = [n for n in NAMES if get(n, out)]
    print(f'✓ {len(made)} مؤثرًا مولَّدًا ⇒ {out or os.path.join(CACHE, "sfx_synth")}')
