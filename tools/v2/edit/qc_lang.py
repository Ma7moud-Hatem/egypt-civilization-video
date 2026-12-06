#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص النطق: هل قال كل شخص جملته حرفيًا؟ (04_MONTAGE_PLAN.md §٢ qc.py · §٩ البوابة ١)

  python3 tools/v2/edit/qc_lang.py CLIPS_DIR [--model large-v3|PATH] [--device cpu|cuda]
  python3 tools/v2/edit/qc_lang.py --transcripts DIR      ← تفريغات جاهزة: <ID>.txt أو <ID>.json (من أي جهاز)

يفرّغ كل لقطة كلام بـ Whisper عربي (faster-whisper) **بلا تلقين النص** حتى لا يخفي الأخطاء، ثم يقارن كلمة بكلمة
مع النص المشكول بعد التطبيع (حذف التشكيل · أ/إ/آ ⇐ ا · ى ⇐ ي · ة ⇐ ه · بلا علامات ترقيم).
⇒ V2/edit/lang_report.md + lang_report.csv: كلمة ناقصة/زائدة/مختلفة · نسبة الخطأ (WER) · آخر كلمة بعد ٧٫٥ث.
وأيضًا V2/edit/transcripts/<ID>.json (للإعادة دون تفريغ).

لا يوجد نموذج؟ شغّلوه على جهاز فيه إنترنت:  pip install faster-whisper  ثم الأمر الأول بالأعلى، وارفعوا
مجلد V2/edit/transcripts/ — أو ضعوا مسار نموذج منزّل يدويًا في --model.

الحكم: ✅ مطابق · 🟡 كل الفروق كلمات متشابهة حرفيًا (غالبًا خطأ تفريغ — اسمعوه) · ❌ إعادة (كلمة ناقصة/زائدة/مختلفة).
"""
import csv, difflib, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUTDIR, load_json, save_json, shotlist  # noqa: E402

TASHKEEL = re.compile('[ؐ-ًؚ-ٰٟۖ-ۭـ]')
PUNCT = re.compile(r'[^\w\s]|_', re.UNICODE)
# كلمات تكتبها Whisper بطرق مختلفة — تُوحَّد قبل المقارنة
SAME = {'فاسكو': 'فاسكو', 'فاسكوا': 'فاسكو', 'سولار': 'سولار', 'سولر': 'سولار', 'جارد': 'جارد', 'غارد': 'جارد', 'كوزن': 'كوزن', 'كوزين': 'كوزن'}


def norm_word(w):
    w = unicodedata.normalize('NFKC', w)
    w = TASHKEEL.sub('', w)
    w = re.sub('[أإآٱ]', 'ا', w)
    w = w.replace('ى', 'ي').replace('ة', 'ه').replace('ؤ', 'و').replace('ئ', 'ي')
    w = PUNCT.sub('', w)
    return SAME.get(w, w)


def words(text):
    return [x for x in (norm_word(w) for w in text.split()) if x]


def compare(ref, hyp):
    """⇒ (wer, [(نوع، المتوقع، المسموع)])"""
    sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
    diffs, errs = [], 0
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == 'equal':
            continue
        e, h = ' '.join(ref[a0:a1]), ' '.join(hyp[b0:b1])
        diffs.append(({'replace': 'مختلفة', 'delete': 'ناقصة', 'insert': 'زائدة'}[op], e, h))
        errs += max(a1 - a0, b1 - b0)
    return errs / max(len(ref), 1), diffs


def close(a, b):
    """تشابه حرفي (٠–١) بين المتوقع والمسموع — «ابتكرتم/اتكرتم» ≈ ٠٫٩: غالبًا خطأ تفريغ لا خطأ نطق."""
    return difflib.SequenceMatcher(a=a.replace(' ', ''), b=b.replace(' ', ''), autojunk=False).ratio()


def verdict(wer, diffs):
    """✅ لا فرق · 🟡 كل الفروق استبدالات متشابهة حرفيًا (≥ ٠٫٦) والخطأ ≤ ٢٥٪ — اسمعوه · ❌ ما عدا ذلك."""
    if not diffs:
        return 'ok'
    if wer <= 0.25 and all(k == 'مختلفة' and close(e, h) >= 0.6 for k, e, h in diffs):
        return 'minor'
    return 'redo'


def audio16k(path):
    """الصوت بـ ffmpeg مباشرة (16 kHz أحادي) — بلا اعتماد على PyAV الذي تختلف نسخه."""
    import subprocess
    import numpy as np
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)


def load_model(model_name, device):
    from faster_whisper import WhisperModel
    return WhisperModel(model_name, device=device, compute_type='int8' if device == 'cpu' else 'float16')


def transcribe_all(clips, model_name, device):
    from cut import find_clip
    try:
        m = load_model(model_name, device)
    except ImportError:
        sys.exit('faster-whisper غير مثبت: pip install faster-whisper')
    except Exception as e:   # النموذج غير متاح (الشبكة) أو غيره
        sys.exit(f'تعذّر تحميل النموذج «{model_name}»: {str(e)[:300]}\n'
                 'الحل: شغّلوه على جهاز فيه إنترنت وارفعوا V2/edit/transcripts/، أو --model بمسار نموذج منزّل.')
    tdir = os.path.join(OUTDIR, 'transcripts')
    os.makedirs(tdir, exist_ok=True)
    for s in shotlist()['shots']:
        if s['kind'] not in ('talk', 'chorus'):
            continue
        out = os.path.join(tdir, f"{s['id']}.json")
        p = find_clip(clips, s['id'])
        if not p or (os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(p)):
            continue
        segs, _ = m.transcribe(audio16k(p), language='ar', beam_size=5, word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
        ws = [dict(w=w.word, s=round(w.start, 2), e=round(w.end, 2), p=round(w.probability, 2)) for sg in segs for w in (sg.words or [])]
        save_json(out, dict(id=s['id'], file=os.path.basename(p), text=' '.join(w['w'].strip() for w in ws), words=ws))
        print(s['id'], '·', ' '.join(w['w'].strip() for w in ws)[:80])
    return tdir


def load_transcript(tdir, sid):
    j = os.path.join(tdir, f'{sid}.json')
    if os.path.exists(j):
        return load_json(j)
    t = os.path.join(tdir, f'{sid}.txt')
    if os.path.exists(t):
        with open(t, encoding='utf-8') as f:
            return dict(id=sid, text=f.read().strip(), words=[])
    return None


def report(tdir):
    rows = []
    for s in shotlist()['shots']:
        if s['kind'] not in ('talk', 'chorus'):
            continue
        tr = load_transcript(tdir, s['id'])
        if not tr:
            rows.append(dict(id=s['id'], who=s.get('who', ''), status='missing', wer='', diffs='', heard='', last_word=''))
            continue
        wer, diffs = compare(words(s['line']), words(tr['text']))
        st = verdict(wer, diffs)
        last = max((w['e'] for w in tr.get('words', [])), default=None)
        probs = ' · '.join(f"{k}: «{e}»" + (f" ⇐ «{h}»" if h else '') if k != 'زائدة' else f"زائدة: «{h}»" for k, e, h in diffs)
        if last is not None and last > 7.5:
            probs = (probs + ' · ' if probs else '') + f'آخر كلمة عند {last:.1f}ث (قد تُقطع)'
            st = 'redo' if st == 'ok' and last > 7.85 else st if st != 'ok' else 'minor'
        rows.append(dict(id=s['id'], who=s.get('who', ''), status=st, wer=round(wer, 3), diffs=probs, heard=tr['text'], last_word=last or ''))
    keys = ['id', 'who', 'status', 'wer', 'diffs', 'heard', 'last_word']
    with open(os.path.join(OUTDIR, 'lang_report.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, keys); w.writeheader(); w.writerows(rows)
    n = {k: sum(r['status'] == k for r in rows) for k in ('ok', 'minor', 'redo', 'missing')}
    L = ['# فحص النطق — يُولَّد آليًا', '',
         f"✅ مطابق: {n['ok']} · 🟡 فرق بسيط (اسمعوه): {n['minor']} · ❌ إعادة: {n['redo']} · ⬜ بلا تفريغ: {n['missing']} (من {len(rows)})", '',
         '> المقارنة بعد حذف التشكيل وتوحيد الهمزات والتاء المربوطة. الفرق البسيط غالبًا خطأ تفريغ لا خطأ نطق — القرار بالسماع.', '',
         '| اللقطة | المتحدث | الحكم | الفرق |', '|---|---|---|---|']
    for r in rows:
        if r['status'] in ('minor', 'redo'):
            L.append(f"| {r['id']} | {r['who']} | {'🟡' if r['status'] == 'minor' else '❌'} | {r['diffs']} |")
    with open(os.path.join(OUTDIR, 'lang_report.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')
    print(f"lang: ok={n['ok']} minor={n['minor']} redo={n['redo']} missing={n['missing']} ⇒ {os.path.join(OUTDIR, 'lang_report.md')}")
    return rows


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(1)
    if '--transcripts' in a:
        report(a[a.index('--transcripts') + 1])
        sys.exit(0)
    model = a[a.index('--model') + 1] if '--model' in a else 'large-v3'
    device = a[a.index('--device') + 1] if '--device' in a else 'cpu'
    report(transcribe_all(a[0], model, device))
