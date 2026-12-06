#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""التايملاين الكامل (04_MONTAGE_PLAN.md §٣–٥) ⇒ V2/edit/timeline.json + V2/edit/timeline_report.md

  python3 tools/v2/edit/timeline.py CLIPS_DIR

القواعد المطبّقة آليًا:
  · الافتتاحية ثانية بثانية (§٤): ظلام + خط ذهبي ⇐ S0-01 ⇐ درون ⇐ مونتاج الطبول بومضات تشويقية ⇐ العنوان ١ ⇐ القناع ⇐ العنوان ٢ ⇐ ٣
  · كل جملة مقصوصة على أول وآخر صوت (EDL) ومسرّعة ×١٫٠٧ (صورة وصوت معًا) · ٤ إطارات بين الجمل
  · J-cut: صوت الجملة التالية يبدأ قبل صورتها بـ ٨ إطارات (عند تغيّر المتحدث أو بعد لقطة صامتة)
  · دفع رقمي بطيء ١٠٠٪ ⇐ ١٠٤٪ لكل لقطة · Punch-in ١١٥٪ لجملتين متتاليتين من الإعداد نفسه (ما عدا الجمل المقسومة)
  · اللقطات «المغطاة» (مدتها ٠) تُدرج فوق صوت الجملة السابقة
  · الموشن جرافيك في أماكنه (mg_meta.json ← place): طبقات فوق الصورة أو بدائل للصورة والكلام مستمر
  · مونتاج الختام MG-E1 بعد S8-28 ثم S8-29 ثم بطاقة النهاية MG-E2
  · الموسيقى (٧ مقاطع) · سرير صوتي لكل مكان · المؤثرات من إشارات الموشن جرافيك
  · إن تجاوزت المدة ٩:٥٠ تُحذف جمل الاحتياطي بالترتيب (03_TIMING.md) — أو حددوها في V2/edit/timeline_overrides.json
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUTDIR, FPS, q, load_json, save_json, shotlist, mg_meta, mg_file, mg_dur, location, resolve_setups  # noqa: E402
from cut import edl as build_edl, find_clip, probe  # noqa: E402

GAP = 4 / FPS
JCUT = 8 / FPS
PUSH = 1.04
PUNCH = 1.15
SPEED = 1.07
MAX_TOTAL = 590.0   # ٩:٥٠
RESERVE = ['S6-12', 'S4-07', 'S5-06', 'S1-06', 'S6-20', 'S6-21', 'S8-10']

# الموسيقى: (لقطة البداية أو 'open', رقم المقطع, مستوى dB)
MUSIC = [('open', 1, 0), ('S1-01', 2, -2), ('S2-08', 3, -1), ('S3-09', 4, 0), ('S5-02', 5, -2),
         ('S7-01', 4, -4), ('S8-01', 6, -1), ('S8-11', 7, 0)]


def opening(clips):
    """الافتتاحية (§٤) — قائمة أحداث صورة بأوقات مطلقة. تعيد (video, overlays, flashes, المدة)."""
    V, O, FL = [], [], []
    t = 0.0

    def clip(sid, dur, src_in=0.0, speed=1.0, z0=1.0, z1=PUSH, look=None):
        nonlocal t
        p = find_clip(clips, sid)
        V.append(dict(t0=q(t), t1=q(t + dur), kind='clip' if p else 'missing', id=sid, file=p, src_in=src_in, speed=speed,
                      z0=z0, z1=z1, lut=sid, look=look))
        t = q(t + dur)

    def mg(mid, dur):
        nonlocal t
        V.append(dict(t0=q(t), t1=q(t + dur), kind='mg', id=mid, file=mg_file(mid)))
        t = q(t + dur)

    def ov(mid, at, dur=None):
        m = mg_meta().get(mid, {})
        d = dur or mg_dur(mid)
        O.append(dict(t0=q(at), t1=q(at + d), kind='mg', id=mid, file=mg_file(mid), alpha=m.get('alpha', True)))

    mg('MG-T0', 2.5)                                   # ٠:٠٠–٠:٠٢٫٥ ظلام + خط ذهبي
    clip('S0-01', 2.5)                                 # غبار ⇐ عين القناع
    ov('MG-LOC-gem', t + 0.3, 3.5)
    clip('S0-02', 4.0, speed=1.35)                     # الدرون (تسريع)
    for sid, d, src, tease in [('S0-03', 1.2, 0, False), ('S3-07', 0.3, 1.2, True), ('S0-04', 1.0, 0, False), ('S3-09', 0.3, 1.0, True),
                               ('S0-06', 1.0, 0, False), ('S5-21', 0.3, 0.5, True), ('S0-05', 1.2, 0, False), ('S6-11', 0.3, 0.5, True),
                               ('S8-03', 0.4, 0.8, True)]:
        FL.append(q(t))                                # وميض ذهبي مع كل ضربة
        clip(sid, d, src_in=src)
    ov('MG-T1', t)
    clip('S0-05', 6.0, src_in=0.0, speed=0.85)         # ماكرو بطيء + العنوان ١
    s7 = t
    clip('S0-07', 8.0, z0=1.0, z1=1.12)                # دفع بطيء جدًا نحو القناع
    ov('MG-T2', s7 + 5.5)                              # لمعة العينين ⇐ العنوان ٢
    V[-1]['t1'] = q(s7 + 8.0)
    # ٠:٢٩–٠:٣٣ تجميد آخر إطار (معتم) تحت العنوان ٣
    V.append(dict(t0=q(t), t1=q(t + 4.0), kind='hold', id='S0-07', file=find_clip(clips, 'S0-07'), dark=0.35, lut='S0-07'))
    ov('MG-T3', t)
    t = q(t + 4.0)
    FL.append(q(t))                                    # مسح ضوئي ذهبي ⇐ S1-01
    return V, O, FL, t


def build(clips, write=True):
    data = shotlist()
    shots = data['shots']
    setups = resolve_setups(shots)
    meta = mg_meta()
    over = load_json(os.path.join(OUTDIR, 'timeline_overrides.json'), {})
    E = {e['id']: e for e in build_edl(clips)}

    drop = set(over.get('drop', []))
    V, O, FL, t = opening(clips)
    dialogue, items, notes = [], [], []

    def layout(drop):
        """يرتب المشاهد ١–٨ ويعيد العناصر بأوقاتها."""
        cur = t
        its = []
        prev = None
        speech_end = cur
        for s in shots:
            if s['scene'] == 0 or s['id'] in drop:
                continue
            e = E.get(s['id'], {})
            p = e.get('file')
            talk = s['kind'] in ('talk', 'chorus')
            if not talk and float(s.get('est_seconds') or 0) == 0:
                its.append(dict(kind='cutaway', id=s['id'], file=p, dur=float(s.get('use') or 2.0)))
                continue
            it = dict(id=s['id'], scene=s['scene'], who=s.get('who'), talk=talk, file=p, setup=setups[s['id']],
                      cont=(s.get('start') or '').startswith('LAST:'))
            if talk:
                head = tail = 0.0
                if p and e.get('src_in') is not None:
                    it.update(src_in=e['src_in'], src_out=e['src_out'], speed=e.get('speed', SPEED))
                    dur = (e['src_out'] - e['src_in']) / it['speed']
                    if e.get('speech_in') is not None:
                        head = max(0.0, e['speech_in'] - e['src_in']) / it['speed']
                        tail = max(0.0, e['src_out'] - e['speech_out']) / it['speed']
                else:
                    dur = float(s['est_seconds'])
                    it.update(src_in=0.0, speed=SPEED)
                # الفاصل ٤ إطارات من نهاية الكلام إلى بداية الكلام (الهوامش الصامتة تتداخل تحت السرير)
                a0 = speech_end + GAP - head if prev is not None and prev['talk'] else cur
                it['a0'] = q(max(a0, prev['p0'] + 0.5) if prev is not None else a0)
                it['a1'] = q(it['a0'] + dur)
                j = 0.0
                if prev is not None and not it['cont'] and (not prev['talk'] or prev.get('who') != it['who']):
                    j = JCUT
                it['p0'] = q(it['a0'] + j)
                speech_end = it['a1'] - tail
                cur = it['a1'] + GAP
            else:
                d = float(s.get('use') or s.get('est_seconds') or 2.5)
                it.update(src_in=0.3 if s['kind'] == 'act' else 0.0, speed=1.0, p0=q(cur))
                cur = q(cur + d)
            its.append(it)
            prev = it
            if s['id'] == 'S8-28':
                its.append(dict(id='MG-E1', kind='mg', talk=False, p0=q(cur + 0.3), file=mg_file('MG-E1'), dur=meta['MG-E1'].get('dur', 8.0), scene=8))
                cur = q(cur + 0.3 + 8.0)
        its.append(dict(id='MG-E2', kind='mg', talk=False, p0=q(cur), file=mg_file('MG-E2'), dur=6.0, scene=8))
        cur = q(cur + 6.0)
        # نهاية كل صورة = بداية الصورة التالية
        main = [i for i in its if i.get('kind') != 'cutaway']
        for a, b in zip(main, main[1:]):
            a['p1'] = b['p0']
        main[-1]['p1'] = q(main[-1]['p0'] + main[-1]['dur'])
        return its, main[-1]['p1']

    its, total = layout(drop)
    auto = []
    if over.get('auto_trim', True):
        for rid in RESERVE:
            if total <= MAX_TOTAL:
                break
            if rid in drop:
                continue
            drop.add(rid)
            auto.append(rid)
            its, total = layout(drop)
    if total > MAX_TOTAL:
        notes.append(f'المدة {total:.1f}ث ما زالت أطول من ٩:٥٠ بعد حذف كل الاحتياطي — اختصروا يدويًا (timeline_overrides.json ← drop)')
    if auto:
        notes.append(f"المدة تجاوزت ٩:٥٠ ⇒ حُذفت جمل الاحتياطي: {'، '.join(auto)}")

    # ── الصورة: اللقطات الأساسية ──
    prev_setup = None
    for i, it in enumerate(its):
        if it.get('kind') == 'cutaway':
            continue
        if it.get('kind') == 'mg':
            V.append(dict(t0=it['p0'], t1=it['p1'], kind='mg', id=it['id'], file=it['file']))
            prev_setup = None
            continue
        punch = it['talk'] and prev_setup and it['setup'] == prev_setup and not it['cont']
        z0 = PUNCH if punch else 1.0
        src_in = it['src_in'] + ((it['p0'] - it['a0']) * it['speed'] if it['talk'] else 0.0)
        ev = dict(t0=it['p0'], t1=it['p1'], kind='clip' if it['file'] else 'missing', id=it['id'], file=it['file'],
                  src_in=round(src_in, 3), speed=it['speed'], z0=z0, z1=round(z0 * PUSH, 4), lut=it['id'])
        if it['file']:
            avail = probe(it['file'])['dur'] - src_in
            need = (it['p1'] - it['p0']) * it['speed']
            if need > avail + 0.02:
                ev['freeze_tail'] = round(need - avail, 3)
                if need - avail > 0.3:
                    notes.append(f"{it['id']}: المقطع أقصر من المطلوب بـ {need - avail:.2f}ث (يُجمَّد آخر إطار)")
        if it['id'] == 'S8-06':
            ev['look'] = 'memory'
        V.append(ev)
        prev_setup = it['setup']
        if it['talk']:
            dialogue.append(dict(t0=it['a0'], t1=it['a1'], id=it['id'], who=it['who'], file=it['file'], src_in=it['src_in'], speed=it['speed']))

    # ── اللقطات المغطاة فوق الجملة السابقة ──
    main_by = {i['id']: i for i in its if i.get('kind') != 'cutaway'}
    last_talk = None
    for it in its:
        if it.get('kind') == 'cutaway':
            if last_talk:
                a = last_talk['p0'] + (last_talk['p1'] - last_talk['p0']) * 0.4
                b = min(last_talk['p1'], a + it['dur'])
                O.append(dict(t0=q(a), t1=q(b), kind='clip' if it['file'] else 'missing', id=it['id'], file=it['file'], src_in=0.5, speed=1.0,
                              z0=1.0, z1=PUSH, lut=it['id'], alpha=False, look='memory' if it['id'] == 'S8-06' else None))
        elif it.get('talk'):
            last_talk = it

    # ── الموشن جرافيك ──
    def anchor_time(it, at):
        p0, p1 = it['p0'], it['p1']
        if at in (None, 'start'):
            return p0
        if at == 'half':
            return p0 + (p1 - p0) / 2
        at = float(at)
        return p0 + (p1 - p0) * at if at < 1 else p0 + at

    inserts = []
    for mid, m in meta.items():
        pl = m.get('place', {})
        mode = pl.get('mode')
        if mode in ('opening', 'append', 'end', None):
            continue
        it = None
        if pl.get('shot'):
            it = main_by.get(pl['shot'])
        elif pl.get('first_of'):
            it = next((i for i in its if i.get('talk') and i.get('who') in pl['first_of'] and (not pl.get('scene') or i['scene'] == pl['scene'])), None)
        if not it:
            notes.append(f'{mid}: لقطة الارتكاز غير موجودة في التايملاين (محذوفة؟) — لم يُوضع')
            continue
        d = float(pl.get('dur') or mg_dur(mid))
        a = anchor_time(it, pl.get('at'))
        b = it['p1'] if pl.get('fit') else a + d
        ev = dict(t0=q(a), t1=q(min(b, total)), kind='mg', id=mid, file=mg_file(mid), alpha=bool(m.get('alpha')), mode=mode,
                  anchor=it['p0'], need=d)
        inserts.append(ev)
    # البدائل (insert) لا تتداخل مع أي عنصر موشن تالٍ: تُسحب للخلف داخل لقطتها أولًا، ثم تُقص إن لزم
    inserts.sort(key=lambda e: e['t0'])
    prev_end = 0.0
    for i, x in enumerate(inserts):
        nxt = next((y['t0'] for y in inserts[i + 1:] if y['t0'] >= x['t0']), None)
        if x['mode'] == 'insert' and nxt is not None and x['t1'] > nxt:
            back = min(x['t1'] - nxt, max(0.0, x['t0'] - max(x['anchor'], prev_end)))
            x['t0'], x['t1'] = q(x['t0'] - back), q(x['t1'] - back)
            if x['t1'] > nxt:
                x['t1'] = q(nxt)
                notes.append(f"{x['id']}: قُصّ إلى {x['t1'] - x['t0']:.1f}ث من {x['need']:.1f}ث (يتداخل مع العنصر التالي) — راجعوه")
        if x['mode'] == 'insert':
            prev_end = x['t1']
        x.pop('anchor'); x.pop('need')
    O.extend(inserts)
    O.sort(key=lambda e: e['t0'])

    # ── الموسيقى ──
    music = []
    starts = []
    for anchor, n, gain in MUSIC:
        t0 = 0.0 if anchor == 'open' else (main_by[anchor]['p0'] if anchor in main_by else None)
        if t0 is not None:
            starts.append((t0, n, gain))
    for (t0, n, g), nxt in zip(starts, starts[1:] + [(total, None, None)]):
        music.append(dict(t0=q(t0), t1=q(nxt[0]), track=n, gain=g))

    # ── سرير المكان ──
    beds = []
    shot_by = {s['id']: s for s in shots}
    for ev in V:
        if ev['t0'] < 33 - 1e-6 or ev['kind'] == 'mg':
            continue
        loc = location(shot_by[ev['id']], setups) if ev['id'] in shot_by else 'kosen'
        if beds and beds[-1]['loc'] == loc and abs(beds[-1]['t1'] - ev['t0']) < 0.05:
            beds[-1]['t1'] = ev['t1']
        else:
            beds.append(dict(t0=ev['t0'], t1=ev['t1'], loc=loc))

    # ── المؤثرات من إشارات الموشن ──
    sfx = []
    for ev in V + O:
        if ev['kind'] == 'mg':
            for off, name in meta.get(ev['id'], {}).get('sfx', []):
                if name != 'music_only':
                    sfx.append(dict(t=q(ev['t0'] + off), name=name, src=ev['id']))
    for f in FL:
        sfx.append(dict(t=q(max(0, f - 0.05)), name='hit', src='opening'))
    sfx.sort(key=lambda x: x['t'])

    T = dict(fps=FPS, duration=total, video=V, overlays=O, flashes=FL, dialogue=dialogue, music=music, beds=beds, sfx=sfx,
             dropped=sorted(drop), notes=notes)
    if write:
        save_json(os.path.join(OUTDIR, 'timeline.json'), T)
        report(T, shots)
    return T


def mmss(t):
    return f'{int(t // 60)}:{t % 60:04.1f}'


def report(T, shots):
    scene_of = {s['id']: s['scene'] for s in shots}
    per = {}
    for ev in T['video']:
        sc = 0 if ev['t0'] < 33 - 1e-6 else scene_of.get(ev['id'], 8)
        a, b = per.get(sc, (1e9, 0))
        per[sc] = (min(a, ev['t0']), max(b, ev['t1']))
    ok = T['duration'] <= MAX_TOTAL
    L = ['# التايملاين — يُولَّد آليًا', '',
         f"**المدة الكلية: {mmss(T['duration'])}** {'✅' if ok else '❌ أطول من ٩:٥٠'} · لقطات الصورة: {len(T['video'])} · طبقات وبدائل: {len(T['overlays'])} · جمل: {len(T['dialogue'])}", '',
         '| المشهد | من | إلى | المدة |', '|---|---|---|---|']
    for sc in sorted(per):
        a, b = per[sc]
        L.append(f'| {sc} | {mmss(a)} | {mmss(b)} | {b - a:.1f}ث |')
    L += ['', '## الموشن جرافيك في التايملاين', '', '| العنصر | من | إلى | النوع | الملف |', '|---|---|---|---|---|']
    for ev in sorted([e for e in T['video'] + T['overlays'] if e['kind'] == 'mg'], key=lambda e: e['t0']):
        f = ev.get('file') or ''
        L.append(f"| {ev['id']} | {mmss(ev['t0'])} | {mmss(ev['t1'])} | {ev.get('mode', 'صورة')} | {'مسودة' if '/draft/' in f else ('نهائي' if f else '❌ غير مُصيَّر')} |")
    L += ['', '## الموسيقى', '', '| من | إلى | المقطع |', '|---|---|---|'] + [f"| {mmss(m['t0'])} | {mmss(m['t1'])} | music_0{m['track']} |" for m in T['music']]
    if T['dropped']:
        L += ['', f"**محذوف:** {'، '.join(T['dropped'])}"]
    if T['notes']:
        L += ['', '## ملاحظات', ''] + [f'- {n}' for n in T['notes']]
    with open(os.path.join(OUTDIR, 'timeline_report.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')
    print(f"timeline: {mmss(T['duration'])} · {len(T['video'])} لقطة · {len(T['overlays'])} طبقة · {len(T['sfx'])} مؤثر ⇒ {os.path.join(OUTDIR, "timeline.json")}")


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    build(sys.argv[1])
