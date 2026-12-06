#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يولّد كل ملفات المجلد V2/ من tools/v2/story.py
    python3 tools/v2/build.py          ← يولّد ويتحقق (يتوقف عند أي خطأ في السيناريو)
"""
import csv, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from story import CH, STUDENTS, BG, LOC, SETUPS, SCENES, MG, look  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'V2')

# ------------------------------------------------------------------ أدوات النص
DIAC = re.compile('[ً-ْٰـ]')
PUNCT = re.compile(r'[«»"،؛:؟!?.,…\-—()\[\]]')
def plain(s): return DIAC.sub('', s)
def toks(s): return [t for t in PUNCT.sub(' ', plain(s)).split() if t]
def words(s): return len(toks(s))
AD = str.maketrans('0123456789.', '٠١٢٣٤٥٦٧٨٩٫')
def ar(x): return str(x).translate(AD)
def mmss(sec):
    sec = int(round(sec)); return f'{sec // 60}:{sec % 60:02d}'
FUNC = {'في', 'من', 'على', 'إلى', 'عن', 'لا', 'ما', 'يا', 'أن', 'إن'}

# ------------------------------------------------------------------ التوقيت (تقدير — يُستبدل بالقياس الفعلي بعد التجربة)
WPS = 2.5      # كلمة/ثانية لكلام فلو «سريع وواضح» (يُقاس في التجربة)
SPEED = 1.07   # تسريع مقاطع الحوار في المونتاج (صورة + صوت معًا)
PAD = 0.32     # ٠٫١٢ قبل أول كلمة + ٠٫٢٠ بعد آخر كلمة
GAP = 0.17     # ٤ إطارات بين الجمل
OVERLAP = {'S5-11': 1.0, 'S5-21': 0.5, 'S6-05': 0.6, 'S6-06': 1.0, 'S6-11': 0.5, 'S8-06': 1.0}
OPEN_EXTRA = 2.5 + 3.0 + 4.0   # ظلام + نبض · ومضات تشويقية · تكوين الشعار والعنوان الثالث
END_EXTRA = 8.0 + 6.0          # مونتاج الختام MG-E1 + بطاقة النهاية MG-E2
CAP = 590                      # ٩:٥٠ حد أقصى صارم (الحد المطلوب ١٠:٠٠)

def est(sh, wps=WPS):
    k = sh['kind']
    if k in ('talk', 'chorus'):
        return max(1.3, words(sh['line']) / wps / SPEED + PAD + GAP)
    if k == 'xform':
        return sh['use']
    return sh['use'] * (1 - OVERLAP.get(sh['id'], 0))

# ------------------------------------------------------------------ تجميع اللقطات + التحقق
OWN = {0: 'P1', 1: 'P1', 2: 'P2', 3: 'P2', 4: 'P3', 5: 'P4', 6: 'P5', 7: 'P3', 8: 'P6'}
SU = {s['id']: s for s in SETUPS}
SHOTS = []
for sc in SCENES:
    for sh in sc['shots']:
        sh = dict(sh)
        sh['scene'] = sc['n']
        sh['owner'] = sh.get('owner') or OWN[sc['n']]
        SHOTS.append(sh)
SHOT = {s['id']: s for s in SHOTS}
ELDERS = {'الدكتور', 'الملك', 'المهندس'}

errors, warns = [], []
ids = [s['id'] for s in SHOTS]
if len(ids) != len(set(ids)):
    errors.append('أرقام لقطات مكررة')
for su in SETUPS:
    if su['base'] and su['base'] not in SU:
        errors.append(f"{su['id']}: الإعداد الأساسي {su['base']} غير موجود")
    for n in su['who']:
        if n not in CH:
            errors.append(f"{su['id']}: شخصية غير معروفة {n}")
for sh in SHOTS:
    k = sh['kind']
    if k in ('talk', 'chorus', 'act'):
        if sh['setup'] not in SU:
            errors.append(f"{sh['id']}: الإعداد {sh['setup']} غير موجود")
            continue
    if k == 'talk':
        if sh['who'] not in SU[sh['setup']]['who']:
            errors.append(f"{sh['id']}: المتحدث {sh['who']} غير موجود في {sh['setup']}")
        w = words(sh['line'])
        if w > 16:
            errors.append(f"{sh['id']}: {w} كلمة (الحد ١٦)")
    if k in ('talk', 'chorus'):
        t = toks(sh['line'])
        for a, b in zip(t, t[1:]):
            if a == b:
                errors.append(f"{sh['id']}: كلمة مكررة متتالية «{a}»")
        seen = {}
        for x in t:
            if x in FUNC:
                continue
            seen[x] = seen.get(x, 0) + 1
        for x, c in seen.items():
            if c > 1:
                errors.append(f"{sh['id']}: كلمة مكررة في الجملة «{x}»")
        if sh.get('start') and not sh['start'].startswith('LAST:'):
            errors.append(f"{sh['id']}: start غير صالح")
        if sh.get('start') and sh['start'][5:] not in SHOT:
            errors.append(f"{sh['id']}: {sh['start']} غير موجود")
    if k == 'broll' and sh['start'] and sh['start'] not in BG and sh['start'] not in SU:
        errors.append(f"{sh['id']}: صورة البداية {sh['start']} غير موجودة")
    if k == 'xform':
        for x in (sh['start'], sh['end']):
            if x not in SU:
                errors.append(f"{sh['id']}: {x} غير موجود")
used = set()
for sh in SHOTS:
    for key in ('setup', 'start', 'end'):
        v = sh.get(key)
        if v and v in SU:
            used.add(v)
if errors:
    print('\n'.join('✗ ' + e for e in errors))
    sys.exit(1)

# ------------------------------------------------------------------ نصوص ثابتة
VOICE_BLOCK = ('[الصوت والنطق — إلزامي] الكلام بالعربية الفصحى، يُنطق حرفيًا كما هو مكتوب بالتشكيل دون أي تغيير: بلا إضافة كلمة أو حذف كلمة أو تكرار كلمة، '
               'وبلا تلعثم أو همهمة أو أصوات زائدة قبل الكلام أو بعده. النطق صحيح لغويًا ونحويًا وواضح لكل حرف (مع إخراج صحيح للضاد والظاء والقاف والعين والحاء)، '
               'والإيقاع سريع قدر الإمكان مع بقاء كل كلمة مفهومة تمامًا، بلا وقفات طويلة بين الكلمات. الصوت نقي وقريب وواضح، مع صدى خفيف جدًا للمكان فقط.')
TIME_BLOCK = ('[المدة والتوقيت — إلزامي] مدة المقطع ٨ ثوانٍ كاملة (8 seconds). يبدأ الكلام عند ٠٫٣ ثانية تقريبًا وينتهي قبل الثانية ٧٫٣، '
              'ولا ينتهي المقطع أبدًا قبل نطق آخر كلمة كاملة. بعد آخر كلمة يثبت المتحدث على تعبيره وفمه مغلق حتى نهاية المقطع.')
STABLE = ('[الثبات] نفس الوجوه والملابس والأماكن والإضاءة الموجودة في صورة البداية تمامًا؛ لا يتغير أي وجه ولا لون طرحة ولا نظارة ولا زي؛ '
          'كل شخص يبقى في مكانه في الكادر طوال المقطع؛ لا يظهر أي شخص إضافي.')
NO = ('[ممنوعات] لا ترجمة ولا كتابة ولا نص على الشاشة؛ لا موسيقى خلفية؛ لا شعارات ولا علامات مائية؛ لا قطع ولا انتقال داخل المقطع؛ '
      'لا تشوه في الأيدي أو الأصابع أو الوجوه؛ لا أشخاص إضافيون؛ لا حركة شفاه لغير المتحدث.')
NO_SILENT = ('[ممنوعات] لا كلام ولا حوار ولا حركة شفاه لأي شخص؛ لا ترجمة ولا كتابة ولا نص على الشاشة؛ لا موسيقى؛ لا شعارات ولا علامات مائية؛ '
             'لا قطع ولا انتقال داخل المقطع؛ لا تشوه في الأيدي أو الوجوه؛ لا أشخاص إضافيون.')
STYLE = ('[الأسلوب] تصوير سينمائي واقعي (photorealistic cinematic film still)، كاميرا سينما رقمية، عمق ميدان سينمائي ناعم، ألوان طبيعية متوازنة غير مشبعة زيادة، '
         'تفاصيل جلد ونسيج واقعية بلا مظهر بلاستيكي، 16:9.')
FLOW_STYLE = '[الأسلوب] فيديو سينمائي واقعي، حركة طبيعية ناعمة، 24 إطار/ث، ألوان طبيعية متوازنة.'

def settings_line(dur, mode, start=None, end=None):
    s = f'⚙️ **فلو:** {mode}'
    if start:
        s += f' · إطار البداية: `{start}`'
    if end:
        s += f' · إطار النهاية: `{end}`'
    s += f' · **المدة: {ar(dur)} ثوانٍ (اضبطها من الإعدادات — إلزامي)** · 16:9 · ٤ نسخ (x4) · تنزيل 1080p'
    return s

def setup_file(sid): return f'SET_{sid}.png'
def bg_file(b): return f'{b}.png' if not BG[b].get('old') else f'{b}.jpeg'

def pos_ar(su, name):
    who, k = su['who'], su['kind']
    i = who.index(name)
    if k == 'ots' and len(who) == 3:
        return 'في منتصف الكادر يواجه الكاميرا' if i == 1 else ('ظهره للكاميرا في مقدمة الكادر، خارج التركيز' if name == 'أنس' or name in ELDERS
                                                            else 'ظهرها للكاميرا في مقدمة الكادر، خارج التركيز')
    if len(who) == 1:
        return 'في يسار الكادر' if name in ELDERS else 'في يمين الكادر'
    if len(who) == 2:
        return 'في يسار الكادر' if i == 0 else 'في يمين الكادر'
    return f'الشخص رقم {ar(i + 1)} من يسار الكادر'

def pos_en(su, name):
    who, k = su['who'], su['kind']
    i = who.index(name)
    if k == 'ots' and len(who) == 3:
        return 'center, facing camera'
    if len(who) == 1:
        return 'frame-left' if name in ELDERS else 'frame-right'
    if len(who) == 2:
        return 'frame-left' if i == 0 else 'frame-right'
    return f'number {i + 1} from frame-left'

SHORT = {
 'الدكتور': 'بدلة رمادية، قميص لافندر مغلق حتى الزر العلوي، كرافتة كاروهات رمادي وأسود ولافندر، شعر أسود قصير جدًا مع انحسار في المقدمة، شارب قصير',
 'المهندس': 'أصلع حليق، رداء كتاني أوف وايت، حزام مزخرف بني وذهبي، عقد خرز لازوردي وفيروزي، صندل قش، يحمل لفافة بردي، صامت دائمًا',
 'أنس': 'شعر أسود مجعد قصير كثيف، حاجبان أسودان كثيفان، وجه مستدير، شامة صغيرة يمين الذقن، الهودي مفتوح بالكامل',
 'فاطمة': 'بلا نظارة، طرحة رخامية مائية بالأزرق السماوي والأصفر الليموني والكريمي، الهودي مفتوح على شكل V',
 'رقية': 'نظارة فضية رفيعة بعدسات كبيرة، طرحة بني كاكاو بطيات حول الرقبة، شامة فوق يمين الفم، الهودي مفتوح جزئيًا',
 'مريم': 'نظارة ذهبية دائرية رفيعة، طرحة بيضاء ناصعة بطرفين طويلين عليهما أزهار باستيل مائية، الهودي مفتوح بالكامل',
 'روضة': 'بلا نظارة، وجه مستدير ووجنتان ممتلئتان، طرحة كريب موف رمادي دخاني بطرفين طويلين، الهودي مفتوح بالكامل',
 'خديجة': 'نظارة بلاستيكية شفافة مربعة، طرحة أزرق رمادي باهت بدبوسين فضيين، الهودي مغلق حتى أعلى الصدر',
}
UNI_SHORT = 'زي المعهد: هودي كحلي داكن جدًا، بولو أصفر كناري بزر أبيض، شروال ميلتون أسود سادة واسع مستقيم بنفس لون الهودي بالضبط، حذاء رياضي أسود'

def person_line(su, name, full):
    if name == 'الملك' or full:
        d = look(name)
    else:
        d = SHORT[name] + ('؛ ' + UNI_SHORT if name in STUDENTS else '')
    return f'- {name} — {pos_ar(su, name)} — {d}'

def pron_notes(line):
    p = plain(line)
    n = []
    if 'هندس' in p:
        n.append('«هَنْدَسَة» ومشتقاتها بفتح الهاء (هَـ) لا بكسرها')
    if 'بالضبط' in p:
        n.append('«بِالضَّبْطِ»: ضاد عربية فصيحة واضحة (ليست دالًا ولا ظاءً)')
    if 'فاسكو' in p:
        n.append('«فَاسْكُو بُوت» = Vascu Bot: كلمتان واضحتان «فاسكو» ثم «بوت»')
    if 'سولار' in p:
        n.append('«سُولَار جَارْد» = Solar Guard: كلمتان واضحتان')
    if 'آيسف' in p:
        n.append('«آيْسِف» = ISEF: تُنطق «آي-سِف»')
    if 'كوزن' in p:
        n.append('«كُوزِن» = KOSEN: كاف مضمومة ثم «زِن»')
    if 'عنخ' in p:
        n.append('«تُوت عَنْخ آمُون»: ثلاث كلمات واضحة، العين في «عَنْخ» واضحة')
    if 'المهم' in p:
        n.append('«فَالْمُهِمُّ» وليست «فالأهم»')
    if 'الميكاترونكس' in p:
        n.append('«الْمِيكَاتْرُونِكْس» كلمة واحدة متصلة')
    return n

def tag(name): return CH[name]['en']

# ------------------------------------------------------------------ برومبت صورة الإعداد (جيمني)
def setup_attach(su):
    """المرفقات بالترتيب: الإعداد الأساسي/الخلفية أولًا، ثم أوراق الشخصيات من يسار الكادر إلى يمينه."""
    L = []
    k = su['kind']
    if su['base']:
        L.append((setup_file(su['base']), 'صورة الإعداد الأساسية — نفس المكان والإضاءة والأزياء ومواضع الأشخاص'))
        base_bg = SU[su['base']]['bg'] or LOC[SU[su['base']]['loc']]['bg']
        if su['bg'] and su['bg'] != base_bg:
            L.append((bg_file(su['bg']), 'الخلفية الجديدة لهذا الإعداد'))
    else:
        b = su['bg'] or LOC[su['loc']]['bg']
        L.append((bg_file(b), 'الخلفية (المكان)'))
    if k == 'swap':
        L.append((CH['الملك']['sheet'], 'ورقة شخصية «الملك» — الوجه والجسم والزي'))
        return L
    for n in su['who']:
        L.append((CH[n]['sheet'], f'ورقة شخصية «{n}»'))
    return L

def setup_prompt(su):
    k = su['kind']
    loc = LOC[su['loc']]
    att = setup_attach(su)
    out = ['[المرفقات بالترتيب]']
    for i, (f, d) in enumerate(att, 1):
        out.append(f'{ar(i)}) {f} — {d}')
    if k == 'relight':
        out += ['', f'[المطلوب] عدّل الصورة المرفقة الأولى في الإضاءة فقط: {su["frame"]}',
                'لا تغيّر أي وجه أو ملامح أو ملابس أو وضع جسم أو حركة يد أو كادر أو مكان. الوجوه تبقى مطابقة للأوراق المرجعية المرفقة.',
                f'[الإضاءة الجديدة] {loc["light"]}']
    elif k == 'swap':
        out += ['', f'[المطلوب] {su["frame"]}',
                '[الشخص الجديد]', '- ' + look('الملك'),
                '[قواعد] نفس المكان والكادر والإضاءة والحجم في الصورة الأولى تمامًا؛ وقفة الملك وزاوية جسمه ورأسه مطابقة لوقفة الدكتور؛ '
                'وجه الملك ذهب معدني مصقول بالكامل مطابق لورقته المرجعية؛ لا يبقى أي أثر من وجه الدكتور أو شعره أو بدلته أو كرافتته.']
    else:
        out += ['', '[المطلوب] صورة بداية لمقطع فيديو: صورة فوتوغرافية سينمائية واقعية 16:9 بدقة عالية.',
                f'[التكوين] {su["frame"]}', f'[العدسة] {su["lens"]} · الكاميرا على مستوى العين ما لم يُذكر غير ذلك.']
        if su['who']:
            out.append('[الأشخاص — من يسار الكادر إلى يمينه]')
            for i, n in enumerate(su['who'], 1):
                out.append(f'{ar(i)}) {n} — {pos_ar(su, n)} — {look(n)}. وجهه/وجهها مطابق تمامًا لورقته المرجعية المرفقة.')
        out += [f'[المكان] {loc["name"]} — مطابق للمرفق الأول تمامًا.', f'[الإضاءة] {loc["light"]}']
    if su['who']:
        out.append('[قواعد ثابتة] الكبير (الدكتور أو الملك) في يسار الكادر وينظر يمينًا، والطلاب في يمين الكادر وينظرون يسارًا. '
                   'الأفواه مغلقة أو بابتسامة هادئة مغلقة (الصورة ستتحرك وتتكلم لاحقًا). الأيدي طبيعية بخمس أصابع. '
                   'الطلاب بأعمارهم الحقيقية وملامحهم كما في أوراقهم المرجعية بلا أي تكبير في السن.')
    out.append(STYLE)
    out.append('[ممنوعات] لا نص ولا كتابة ولا شعارات ولا علامات مائية؛ لا أشخاص إضافيون؛ لا تغيير في ملامح أي وجه أو عمره أو لون طرحته أو نظارته أو زيه؛ لا تشوه في الأيدي.')
    return '\n'.join(out)

def two_pass(su):
    n = [x for x in su['who']]
    if su['kind'] in ('relight', 'swap') or len(n) <= 5:
        return ''
    a, b = n[:4], n[4:]
    return ('> ⚠️ **أكثر من ٥ أشخاص — اصنعها على مرورين** (جيمني يحافظ على ٥ وجوه بحد أقصى في المرة):\n'
            f'> **المرور ١:** أرفق الخلفية + أوراق ({"، ".join(a)}) فقط، واستخدم البرومبت كما هو مع إضافة: «اترك أماكن ({"، ".join(b)}) فارغة».\n'
            f'> **المرور ٢:** أرفق نتيجة المرور ١ + أوراق ({"، ".join(b)}) واكتب: «أضف هؤلاء في أماكنهم المحددة في البرومبت دون تغيير أي شيء آخر في الصورة»، ثم الصق قسم [الأشخاص] كاملًا.\n'
            '> إن تغيّر وجه في المرور ٢: أعد المرور ٢ فقط.\n')

def setup_check(su):
    c = ['كل الوجوه مطابقة للأوراق المرجعية (قارن جنبًا إلى جنب)', 'الأماكن من اليسار لليمين كما في القائمة بالضبط',
         'الأفواه مغلقة', 'الأيدي سليمة بخمس أصابع', 'لا نص ولا شعارات']
    if any(n in STUDENTS for n in su['who']):
        c.insert(1, 'الزي: هودي كحلي + بولو أصفر + شروال بنفس لون الهودي + حذاء أسود؛ النظارات والطرح مطابقة')
    if 'الملك' in su['who'] or su['kind'] == 'swap':
        c.insert(1, 'الملك: ذهب مصقول بالكامل، نمس مخطط ذهبي/أزرق داكن، كوبرا ونسر، قلادة عريضة، نقبة ذهبية ومئزر أحمر/أزرق — بلا أي ملمح بشري')
    return c

# ------------------------------------------------------------------ برومبت فلو لكل لقطة
PARTS = {}

def shot_md(sh):
    k = sh['kind']
    L = []
    if k in ('talk', 'chorus'):
        su = SU[sh['setup']]
        loc = LOC[su['loc']]
        w = words(sh['line'])
        spk = sh['who']
        start = (f"آخر إطار من {sh['start'][5:]}.mp4 (`{sh['start'][5:]}_last.png`)" if sh.get('start') else setup_file(su['id']))
        flag = ' 🟡 احتياطي' if sh.get('cut') else ''
        head = f"### {sh['id']} · {spk} · كلمات: {ar(w)} · ٨ث{flag}"
        L += [head, '', settings_line(8, 'Frames to Video', start=start.split(' (')[0] if sh.get('start') else start)]
        if sh.get('start'):
            L.append(f"🔗 **جملة مقسومة:** إطار البداية = آخر إطار من `{sh['start'][5:]}.mp4` المقبول "
                     f"(في فلو: افتح المقطع ← Save frame عند آخر إطار، أو: `ffmpeg -sseof -0.05 -i {sh['start'][5:]}.mp4 -frames:v 1 {sh['start'][5:]}_last.png`).")
        att = [setup_file(su['id']) if not sh.get('start') else f"{sh['start'][5:]}_last.png"]
        if spk in CH:
            att.append(CH[spk]['sheet'])
            others = [n for n in su['who'] if n != spk]
            if others:
                att.append(CH[others[0]]['sheet'])
        L.append('**ترتيب الإضافة في فلو:** الوضع الأساسي Frames to Video ← ضع `' + att[0] + '` في «إطار البداية» فقط واترك «إطار النهاية» فارغًا. '
                 '· بديل Ingredients (فقط إن فشل الأساسي مرتين): ' + ' ← '.join(f'{ar(i)}) `{f}`' for i, f in enumerate(att, 1)))
        body = [f"[المشهد] {loc['name']}. المقطع يبدأ من صورة البداية المرفقة بالضبط (نفس الكادر والأشخاص والإضاءة).",
                '[الأشخاص في الكادر — من اليسار إلى اليمين]']
        for n in su['who']:
            body.append(person_line(su, n, full=(n == spk)))
        if k == 'talk':
            rest = ('كل الآخرين في الكادر صامتون وشفاههم مغلقة وينظرون نحو المتحدث.' if len(su['who']) > 1 else 'لا يوجد أحد غيره/غيرها في الكادر.')
            body.append(f"[من يتكلم] {spk} فقط — {pos_ar(su, spk)} ({tag(spk)}). {rest}")
            body.append(f"[الحوار] {spk} تقول: «{sh['line']}»" if spk in ('فاطمة', 'رقية', 'مريم', 'روضة', 'خديجة')
                        else f"[الحوار] {spk} يقول: «{sh['line']}»")
        else:
            body.append('[من يتكلم] الطلاب الستة معًا في وقت واحد بصوت جماعي واحد متزامن (كورال)، الشفاه كلها تتحرك معًا.')
            body.append(f"[الحوار] الطلاب جميعًا يقولون معًا: «{sh['line']}»")
        body.append(f"[الأداء] {sh['act']} — النبرة: {sh['tone']}.")
        pn = pron_notes(sh['line'])
        if pn:
            body.append('[نطق خاص] ' + '؛ '.join(pn) + '.')
        body.append(f"[الكاميرا] {sh['cam']}.")
        body.append(f"[الإضاءة] {loc['light']}.")
        if k == 'talk' and CH[spk]['voice']:
            body.append(f"[صوت المتحدث] {CH[spk]['voice'][0]} — نفس الصوت تمامًا في كل لقطات {spk}.")
        else:
            body.append('[صوت المتحدثين] أصوات الطلاب الستة (٥ فتيات وفتى) معًا بإيقاع واحد.')
        body += [VOICE_BLOCK, TIME_BLOCK, STABLE, NO]
        if k == 'talk':
            ctl = (f"Control: 8-second clip. Only {tag(spk)} ({pos_en(su, spk)}) speaks; everyone else is silent with closed lips. "
                   f"Voice: {CH[spk]['voice'][1]}. Speak the exact Arabic dialogue as written, fast but perfectly clear, no extra or repeated words, "
                   "finish the last word before 7.3 s then hold with mouth closed. Keep faces, outfits and positions identical to the start frame. "
                   "No subtitles, no on-screen text, no music.")
        else:
            ctl = ("Control: 8-second clip. All six students say the line together in perfect unison, one short chant, then hold with mouths closed. "
                   "Keep faces, outfits and positions identical to the start frame. No subtitles, no on-screen text, no music.")
        body.append(ctl)
        L += ['', '```text', '\n'.join(body), '```']
        chk = ['المدة ٨ ثوانٍ', 'الجملة كاملة حرفيًا: بلا كلمة زائدة أو ناقصة أو مكررة',
               'آخر كلمة تنتهي قبل ٧٫٥ث والمتحدث يثبت بعدها',
               'المتحدث الصحيح فقط يحرك شفتيه' if k == 'talk' else 'الستة يتكلمون معًا (لا أحد منفردًا)',
               'الشفاه متزامنة مع الكلام', 'الوجوه والطرح والنظارات والزي مطابقة لصورة البداية', 'لا ترجمة ولا كتابة ولا موسيقى']
        chk += pn
        PARTS[sh['id']] = dict(mode='Frames to Video', dur=8, start=att[0], end=None, att=att, body='\n'.join(body), checks=chk)
        L.append('**فحص القبول:** ' + ' · '.join(f'☐ {c}' for c in chk))
    elif k in ('act', 'broll', 'xform'):
        if k == 'act':
            su = SU[sh['setup']]
            loc = LOC[su['loc']]
            start = setup_file(su['id'])
            who = su['who']
        elif k == 'broll':
            s0 = sh['start']
            if s0 and s0 in SU:
                su = SU[s0]; loc = LOC[su['loc']]; start = setup_file(s0); who = su['who']
            else:
                su = None; loc = None; who = []
                start = bg_file(s0) if s0 else None
        else:
            su = SU[sh['start']]; loc = LOC[su['loc']]; start = setup_file(sh['start']); who = ['الملك']
        dur = 8 if (k == 'xform' or sh['use'] > 3.5) else 6
        mode = 'Frames to Video' if start else 'Text to Video'
        typ = {'act': 'حركة بلا كلام', 'broll': 'لقطة مكان / قطع', 'xform': 'التحول'}[k]
        L += [f"### {sh['id']} · {typ} · يُستخدم ≈{ar(sh['use'])}ث · فلو {ar(dur)}ث", '',
              settings_line(dur, mode, start=start, end=setup_file(sh['end']) if k == 'xform' else None)]
        if k == 'xform':
            L.append(f"**ترتيب الإضافة في فلو:** Frames to Video ← «إطار البداية» `{setup_file(sh['start'])}` ← «إطار النهاية» `{setup_file(sh['end'])}`.")
        elif start:
            L.append(f"**ترتيب الإضافة في فلو:** Frames to Video ← ضع `{start}` في «إطار البداية» فقط.")
        body = []
        if loc:
            body.append(f"[المشهد] {loc['name']}. المقطع يبدأ من صورة البداية المرفقة بالضبط.")
        if k == 'xform':
            body.append('[في إطار البداية] ' + look('الدكتور') + '؛ في يسار الكادر.')
            body.append('[في إطار النهاية] ' + look('الملك') + '؛ في المكان نفسه وبالوقفة نفسها.')
        elif who:
            body.append('[الأشخاص في الكادر — من اليسار إلى اليمين]')
            for n in who:
                body.append(person_line(su, n, full=False))
        elif sh.get('desc'):
            body.append(f"[المحتوى] {sh['desc']}.")
        body.append(f"[الحدث] {sh['act']}")
        body.append(f"[الكاميرا] {sh['cam']}.")
        if loc:
            body.append(f"[الإضاءة] {loc['light']}.")
        body.append(f"[الصوت] مؤثرات طبيعية فقط: {sh.get('sfx', '')}. لا كلام ولا موسيقى.")
        body.append(FLOW_STYLE)
        if who:
            body.append(STABLE if k != 'xform' else
                        '[الثبات] المكان والكادر والإضاءة ثابتة؛ في النهاية يكون الملك مطابقًا لإطار النهاية تمامًا، ذهبًا مصقولًا بالكامل بلا أي أثر من وجه الدكتور أو بدلته.')
        body.append(NO_SILENT if who else NO_SILENT.replace('؛ لا أشخاص إضافيون.', '.'))
        body.append(f"Control: {dur}-second clip. No dialogue, nobody speaks, no lip movement. "
                    + ('Keep faces, outfits and positions identical to the start frame. ' if who else '')
                    + 'No subtitles, no on-screen text, no music.')
        L += ['', '```text', '\n'.join(body), '```']
        chk = [f'المدة {ar(dur)}ث', 'لا كلام ولا كتابة', 'حركة طبيعية بلا تشوه']
        if who:
            chk.append('الوجوه والأزياء مطابقة لصورة البداية')
        if k == 'xform':
            chk += ['التحول مستمر بلا قفزة', 'الملك في النهاية بلا أي ملمح من الدكتور']
        if sh['id'] == 'S5-11':
            chk += ['ورقة البردي متصلة غير مقطوعة', 'تنفتح فيزيائيًا بشكل صحيح بلا تمزق أو انقطاع', 'الأصابع سليمة وتمسك الورقة من حوافها']
        PARTS[sh['id']] = dict(mode=mode, dur=dur, start=start, end=setup_file(sh['end']) if k == 'xform' else None,
                               att=[x for x in (start,) if x], body='\n'.join(body), checks=chk)
        L.append('**فحص القبول:** ' + ' · '.join(f'☐ {c}' for c in chk))
    if sh.get('edit'):
        L.append(f"**المونتاج:** {sh['edit']}")
    L.append('')
    return '\n'.join(L)

# ------------------------------------------------------------------ ملفات المخرجات
def write(rel, text):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(text.rstrip() + '\n')

EXEC = {
 'P0': 'المنسق: أوراق الشخصيات التسع، الخلفيات الجديدة، صور الماستر للأماكن A وB وB2 وD',
 'P1': 'الافتتاحية + المشهد ١ (قاعة الكنوز)',
 'P2': 'المشهد ٢ (سر القناع) + المشهد ٣ (المعجزة والتحول)',
 'P3': 'المشهد ٤ (الملك يتحدث) + المشهد ٧ (رسالة المستقبل)',
 'P4': 'المشهد ٥ (Vascu Bot) + إعدادات ركن العرض D الأساسية',
 'P5': 'المشهد ٦ (أبو سمبل · بنبان · Solar Guard) + إعدادات D-M6',
 'P6': 'المشهد ٨ (١): الدعوة · العجلات الحربية · الوصول للمعهد · البهو',
 'P7': 'المشهد ٨ (٢): المعامل · القاعة الرئيسية · الختام',
}
PEOPLE = list(EXEC)

def shots_of(p): return [s for s in SHOTS if s['owner'] == p]
def setups_of(p): return [s for s in SETUPS if s['owner'] == p]
def setups_needed(p):
    need = []
    for sh in shots_of(p):
        for key in ('setup', 'start', 'end'):
            v = sh.get(key)
            if v and v in SU and v not in need:
                need.append(v)
    for su in setups_of(p):
        if su['base'] and su['base'] not in need:
            need.append(su['base'])
    return need
def setup_users(sid):
    return [s['id'] for s in SHOTS if sid in (s.get('setup'), s.get('start'), s.get('end'))]

def chars_of(p):
    names = []
    for sid in setups_needed(p) + [s['id'] for s in setups_of(p)]:
        for n in SU[sid]['who'] + (['الملك'] if SU[sid]['kind'] == 'swap' else []):
            if n not in names:
                names.append(n)
    return names
def bgs_of(p):
    b = []
    for su in setups_of(p):
        x = su['bg'] or (None if su['base'] else LOC[su['loc']]['bg'])
        if x and x not in b:
            b.append(x)
    for sh in shots_of(p):
        if sh['kind'] == 'broll' and sh['start'] in BG and sh['start'] not in b:
            b.append(sh['start'])
    return b

# ---------- shotlist.json
js = []
for sh in SHOTS:
    d = {k: v for k, v in sh.items()}
    if sh['kind'] in ('talk', 'chorus'):
        d['words'] = words(sh['line'])
        d['flow_seconds'] = 8
    else:
        d['flow_seconds'] = 8 if (sh['kind'] == 'xform' or sh['use'] > 3.5) else 6
    d['est_seconds'] = round(est(sh), 2)
    js.append(d)
write('shotlist.json', json.dumps(dict(setups=SETUPS, shots=js, mg=MG), ensure_ascii=False, indent=1))

# ---------- 01_SCRIPT.md
tot = OPEN_EXTRA + END_EXTRA + sum(est(s) for s in SHOTS)
L = ['# ٠١ — السيناريو النهائي المشكول (V2)', '',
     '> المرجع الوحيد لنص الحوار. أي نص في برومبتات فلو منسوخ من هنا حرفيًا. لا تعدّل جملة في برومبت دون تعديلها هنا (في `tools/v2/story.py`) وإعادة التوليد.', '',
     f'**إجمالي الكلمات المنطوقة:** {ar(sum(words(s["line"]) for s in SHOTS if s["kind"] in ("talk", "chorus")))} · '
     f'**جمل الحوار:** {ar(sum(1 for s in SHOTS if s["kind"] in ("talk", "chorus")))} · **المدة المتوقعة:** {ar(mmss(tot))} (الحد الأقصى ٩:٥٠)', '',
     '**قواعد اللغة المطبّقة:** «بِالضَّبْطِ» بضاد واضحة · «فَالْمُهِمُّ» بدل «الأهم» · «هَنْدَسَة» بفتح الهاء · لا كلمة مكررة داخل أي جملة · '
     'لا أرقام موديلات في الكلام (ESP32 وL298N وV-Slot تظهر كتابة في الموشن جرافيك فقط) · أسماء المشروعات تُنطق «فَاسْكُو بُوت» و«سُولَار جَارْد».', '',
     '🟡 = جملة احتياطية: تُصوَّر، ويقرر المونتاج حذفها إن تجاوزنا الوقت.', '']
for sc in SCENES:
    L += [f"## المشهد {ar(sc['n'])} — {sc['title']}", '', '| اللقطة | النوع | المتحدث | النص | كلمات | ث | الإعداد |', '|---|---|---|---|---|---|---|']
    for sh in sc['shots']:
        s = SHOT[sh['id']]
        if s['kind'] in ('talk', 'chorus'):
            L.append(f"| {s['id']} | {'حوار' if s['kind'] == 'talk' else 'جماعي'}{' 🟡' if s.get('cut') else ''} | **{s['who']}** | {s['line']} | {ar(words(s['line']))} | {ar(round(est(s), 1))} | {s['setup']} |")
        else:
            st = s.get('setup') or s.get('start') or '—'
            L.append(f"| {s['id']} | {dict(act='حركة', broll='لقطة مكان', xform='تحول')[s['kind']]} | — | _{s['act']}_ | — | {ar(round(est(s), 1))} | {st} |")
    L.append('')
write('01_SCRIPT.md', '\n'.join(L))

# ---------- 03_TIMING.md
L = ['# ٠٣ — ميزانية الوقت', '',
     f'الافتراضات: سرعة كلام فلو {ar(WPS)} كلمة/ث (تُقاس في التجربة) · تسريع الحوار ×{ar(SPEED)} في المونتاج (صورة وصوت معًا، بحد أقصى ×١٫١٢) · '
     f'{ar(PAD)}ث هوامش لكل جملة · {ar(GAP)}ث (٤ إطارات) بين الجمل · اللقطات المغطاة بصوت لا تُحسب.', '',
     '| المشهد | العنوان | لقطات | كلمات | المدة |', '|---|---|---|---|---|']
grand = 0
for sc in SCENES:
    ss = [SHOT[x['id']] for x in sc['shots']]
    d = sum(est(s) for s in ss) + (OPEN_EXTRA if sc['n'] == 0 else 0) + (END_EXTRA if sc['n'] == 8 else 0)
    grand += d
    L.append(f"| {ar(sc['n'])} | {sc['title']} | {ar(len(ss))} | {ar(sum(words(s['line']) for s in ss if s['kind'] in ('talk', 'chorus')))} | {ar(mmss(d))} |")
L.append(f"| | **المجموع** | **{ar(len(SHOTS))}** | | **{ar(mmss(grand))}** |")
L += ['', '### الحساسية لسرعة كلام فلو', '', '| كلمة/ث | المدة الكلية | الحالة |', '|---|---|---|']
for w in (2.2, 2.3, 2.4, 2.5, 2.6, 2.8):
    t = OPEN_EXTRA + END_EXTRA + sum(est(s, w) for s in SHOTS)
    L.append(f"| {ar(w)} | {ar(mmss(t))} | {'✅' if t <= CAP else '⚠️ احذف من الاحتياطي'} |")
res = [s for s in SHOTS if s.get('cut')]
L += ['', '### الاحتياطي (يُحذف بالترتيب إن تجاوزنا ٩:٥٠)', '']
extra = [('S6-12', 'فاطمة: «فلم نعد نوجه الضوء...»'), ('S4-07', 'الملك: «ورأيت في أعينكم...»'), ('S5-06', 'الملك: «ألا تعلمان...»'),
         ('S1-06', 'روضة: «وأكثر ما يدهشني...»'), ('S6-20', 'أنس: «أنتم علمتم العالم...»'), ('S6-21', 'فاطمة: «ونحن نوظف العلم...»'),
         ('S8-10', 'الملك: «عربة طويلة...» (يمكن الإبقاء عليها لطرافتها)')]
acc = 0
for sid, d in extra:
    acc += est(SHOT[sid])
    L.append(f"{ar(extra.index((sid, d)) + 1)}. `{sid}` {d} — يوفّر {ar(round(est(SHOT[sid]), 1))}ث (تراكمي {ar(round(acc, 1))}ث)")
L += ['', '**بعد استلام المقاطع:** `qc.py` يقيس مدة كل جملة فعليًا ويحدّث هذا الجدول. القرار النهائي بالحذف يكون على الأرقام الحقيقية.']
write('03_TIMING.md', '\n'.join(L))
TOTAL = grand

# ---------- 02_CHARACTERS_AND_BACKGROUNDS.md
SRC = {'الدكتور': 'doctor.jpg', 'الملك': 'king.jpg', 'المهندس': 'engineer.jpg', 'أنس': 'anas.jpg', 'فاطمة': 'fatma.jpg', 'رقية': 'ruqaya.jpg',
       'مريم': 'mariam.jpg', 'روضة': 'rawda.jpg', 'خديجة': 'khadija.jpg'}
L = ['# ٠٢ — الشخصيات والخلفيات وخرائط المواضع', '',
     '## ١) أوراق الشخصيات (يصنعها P0 في جيمني — Nano Banana Pro)', '',
     'كل ورقة = صورة واحدة 16:9 على خلفية رمادية فاتحة: **جسم كامل من الأمام · جسم كامل بزاوية ٣/٤ · جسم كامل من الخلف · وجه قريب من الأمام**. '
     'الاسم: `CH_<name>.png` في `shared/characters/`. كل صور الإعدادات تُبنى من هذه الأوراق، فهي أهم ملفات المشروع.', '']
def sheet_prompt(n):
    return '\n'.join([
        '[المطلوب] ورقة مرجعية لشخصية (character reference sheet) بصورة واحدة 16:9 على خلفية رمادية فاتحة محايدة سادة: '
        'من اليسار إلى اليمين: (١) جسم كامل من الأمام، (٢) جسم كامل بزاوية ثلاثة أرباع، (٣) جسم كامل من الخلف، (٤) لقطة قريبة للوجه والكتفين من الأمام. '
        'نفس الشخص تمامًا في الصور الأربع، واقفًا بوضع محايد والذراعان بجانب الجسم.',
        f'[الشخص] {look(n)}',
        ('[قواعد الوجه] احتفظ بملامح الوجه وشكل النظارة ولون الطرحة ولفّتها كما في الصورة المرفقة تمامًا، وبالعمر الحقيقي نفسه بلا أي تكبير؛ غيّر الملابس فقط إلى الزي الموصوف.'
         if n in STUDENTS else '[قواعد الوجه] مطابق للصورة المرفقة تمامًا.'),
        '[الإضاءة] إضاءة استوديو ناعمة ومتساوية من الأمام، ظلال خفيفة.',
        '[الأسلوب] صورة فوتوغرافية واقعية عالية الدقة، تفاصيل جلد ونسيج حقيقية.' if n != 'الملك' else
        '[الأسلوب] تصوير واقعي عالي الدقة لتمثال حي من الذهب الخالص المصقول، انعكاسات معدنية حقيقية.',
        '[ممنوعات] لا نص ولا أسماء ولا شعارات على الصورة؛ لا إكسسوارات غير مذكورة؛ لا تغيير في الملامح.'])

def sheet_checks(n):
    if n in STUDENTS:
        return ['الوجه هو الطالب الحقيقي', 'العمر الحقيقي', 'النظارة/الطرحة مطابقة', 'الشروال بنفس لون الهودي تمامًا وواسع مستقيم ومفتوح من تحت', 'لا شعارات']
    if n == 'الملك':
        return ['ذهب مصقول بالكامل', 'نمس مخطط ذهبي/أزرق داكن', 'كوبرا ونسر', 'قلادة فيروز/أحمر/أزرق', 'أساور على العضدين والمعصمين',
                'نقوش الجذع', 'نقبة ومئزر', 'صندل ذهبي', 'لا ملمح بشري']
    return ['مطابق للصورة الأصلية', 'لا نص ولا شعارات']

def bg_prompt(b):
    return BG[b]['prompt'] + '\nالأسلوب: صورة فوتوغرافية واقعية 16:9 عالية الدقة، بلا أشخاص، بلا نص ولا شعارات ولا علامات مائية.'

def bg_attach(b):
    d = BG[b]
    a = [bg_file(d['base'])] if d.get('base') else []
    return a + list(d.get('refs', []))

for n, c in CH.items():
    L += [f"### {n} → `{c['sheet']}`", '', f"**المرفقات بالترتيب:** ١) `03_assets/refs/{SRC[n]}` (أو الصورة الأصلية بأعلى دقة متاحة)", '', '```text',
          sheet_prompt(n), '```', '', '**فحص القبول:** ' + ' · '.join(f'☐ {x}' for x in sheet_checks(n)), '']
L += ['## ٢) الخلفيات', '', '| الخلفية | العنوان | الحالة |', '|---|---|---|']
for b, d in BG.items():
    st = 'موجودة `03_assets/backgrounds/' + b + '.jpeg`' if d.get('old') else ('**جديدة — تحتاج صورًا حقيقية من المعهد**' if d.get('real') else '**جديدة**')
    L.append(f"| {b} | {d['title']} | {st} |")
L.append('')
for b, d in BG.items():
    if d.get('old'):
        continue
    att = []
    if d.get('base'):
        att.append(f"`{bg_file(d['base'])}`")
    att += [f'`shared/real/{r}`' for r in d.get('refs', [])]
    L += [f"### {b} — {d['title']} → `{b}.png`", '', f"**المرفقات بالترتيب:** {' ← '.join(att) if att else '—'}", '', '```text', d['prompt'],
          'الأسلوب: صورة فوتوغرافية واقعية 16:9 عالية الدقة، بلا أشخاص، بلا نص ولا شعارات ولا علامات مائية.', '```', '', f"**فحص القبول:** {d['check']}", '']
L += ['## ٣) خرائط المواضع (قاعدة ١٨٠° — ثابتة في كل الفيديو)', '',
      'الكاميرا دائمًا في الجهة نفسها من «خط الحوار» بين الكبير والطلاب، لذلك: **الكبير يسار الكادر ينظر يمينًا · الطلاب يمين الكادر ينظرون يسارًا** — في كل لقطة.',
      'ترتيب الطلاب (من الأقرب للكبير إلى الأبعد): **خديجة ← روضة ← مريم ← رقية ← فاطمة ← أنس**. في اللقطات الثنائية: (خديجة | روضة) · (مريم | رقية) · (فاطمة | أنس).', '',
      '```text',
      'A / B / B2 / C  (قاعات المتحف)                       D  (ركن العرض)',
      '',
      '   [فاترينة]                                   [شاشة رأسية]',
      ' الدكتور/الملك  →   خديجة روضة                 المهندس  الملك → [طاولة+نموذج]  مريم رقية',
      '                        مريم رقية                                                خديجة روضة',
      '                           فاطمة أنس                                         فاطمة أنس',
      '      ▲ الكاميرا (دائمًا في هذه الجهة)                ▲ الكاميرا',
      '',
      'في المشهد ٦ (D-M6): فاطمة وأنس عند الطاولة، ومريم ورقية في العمق.',
      'GH (الختام): الملك في المنتصف · يساره خديجة روضة مريم · يمينه رقية فاطمة أنس.',
      '```', '',
      '**لماذا هذا مهم؟** لأن كل لقطة حوار تُقطع على لقطة رد فعل: إذا كان المتحدث ينظر يمينًا فالمستمع يجب أن ينظر يسارًا. هكذا يبدو القطع سلسًا وطبيعيًا بدل «القطع الحاد» في النسخة الأولى.']
write('02_CHARACTERS_AND_BACKGROUNDS.md', '\n'.join(L))

# ---------- flow/SETUPS_INDEX.md
KIND = dict(master='ماستر', single='فردية', two='ثنائية', ots='فوق الكتف', group='جماعية', insert='قريبة جدًا', relight='إعادة إضاءة', swap='استبدال', plate='بلا أشخاص')
L = ['# فهرس الإعدادات (صور البداية) — ' + ar(len(SETUPS)) + ' إعدادًا', '',
     'الإعداد = صورة بداية ثابتة من جيمني تُستخدم لكل الجمل المصوّرة من الزاوية نفسها. اسم الملف: `SET_<ID>.png` في `shared/setups/`.',
     'الإعداد الذي يعتمد على «أساس» يُصنع **بعد** الأساس ويُرفق الأساس أولًا.', '',
     '| الإعداد | المكان | النوع | الأشخاص (يسار ← يمين) | الأساس | يصنعه | تستخدمه اللقطات |', '|---|---|---|---|---|---|---|']
for su in SETUPS:
    L.append(f"| `{su['id']}` | {su['loc']} | {KIND[su['kind']]} | {'، '.join(su['who']) or '—'} | {su['base'] or (su['bg'] or LOC[su['loc']]['bg'])} | {su['owner']} | "
             f"{'، '.join(setup_users(su['id'])) or '(أساس لغيره)'} |")
write('flow/SETUPS_INDEX.md', '\n'.join(L))

# ---------- flow/Px/*
for p in PEOPLE:
    my = shots_of(p)
    mys = setups_of(p)
    need = [x for x in setups_needed(p) if SU[x]['owner'] != p]
    R = [f'# {p} — {EXEC[p]}', '']
    if my:
        R += [f'**اللقطات:** {ar(len(my))} ({my[0]["id"]} ← {my[-1]["id"]}) · **حوار:** {ar(sum(1 for s in my if s["kind"] in ("talk", "chorus")))} · '
              f'**إعدادات تصنعها:** {ar(len(mys))}', '']
    else:
        R += [f'**إعدادات تصنعها:** {ar(len(mys))} + أوراق الشخصيات التسع + الخلفيات الجديدة', '']
    R += ['## الملفات اللازمة (ضعها في مجلدك قبل البدء)', '']
    ch = chars_of(p)
    if p == 'P0':
        R.append('- صور الشخصيات الأصلية: `03_assets/refs/*.jpg` (التسعة).')
        R.append('- الخلفيات القديمة: `03_assets/backgrounds/*.jpeg` · صور المعهد ومشروعاتهم الحقيقية: `shared/real/` (من الفريق — راجع `V2/05_NEEDS.md`).')
    else:
        R.append('- **أوراق الشخصيات** (من P0): ' + ' · '.join(f'`{CH[n]["sheet"]}` ({n})' for n in ch))
    b = bgs_of(p)
    if b:
        R.append('- **الخلفيات:** ' + ' · '.join(f'`{bg_file(x)}`' for x in b))
    if need:
        R.append('- **إعدادات من زملائك (انتظرها):** ' + ' · '.join(f'`{setup_file(x)}` ← {SU[x]["owner"]}' for x in need))
    R.append('')
    if my: R += ['## خطوات العمل', '',
          '1. اقرأ `V2/flow/README.md` مرة واحدة كاملة (القواعد الإلزامية).',
          '2. اصنع إعداداتك من `SETUPS.md` بالترتيب (الأساس أولًا)، وطابق كل صورة بقائمة الفحص. أرسلها فورًا لمن يحتاجها (العمود «تستخدمه» في `SETUPS_INDEX.md`).' if mys else
          '2. لا توجد إعدادات تصنعها — انتظر صورك من زملائك (القائمة بالأعلى).',
          '3. صوّر اللقطات من `SHOTS.md` بالترتيب. لكل لقطة: انسخ صندوق البرومبت كما هو، اضبط المدة، ولّد ٤ نسخ، واختر الأفضل حسب «فحص القبول».',
          '4. سمِّ الملف المقبول `<رقم اللقطة>.mp4` (مثل `S5-07.mp4`)، والنسخ الأخرى الجيدة `S5-07_t2.mp4`. ارفعها في `03_assets/clips_v2/`.',
          '5. حدّث `checklist.csv` (الحالة: todo / done / redo).', '']
    if p == 'P0':
        R += ['## الترتيب الإلزامي لـ P0 (الكل ينتظرك)', '',
              '1. أوراق الشخصيات التسع (`V2/02_CHARACTERS_AND_BACKGROUNDS.md` §١) — راجع كل ورقة مع صاحبها قبل التوزيع.',
              '2. الخلفيات الجديدة BG-05E وBG-08E وBG-16 وBG-17 (§٢). BG-18 ← BG-24 تنتظر صور المعهد الحقيقية.',
              '3. الماستر: A-M ثم B-M ثم B2-M ثم D-M5 (`SETUPS.md`).',
              '4. وزّع: أوراق + خلفيات + ماستر لكل منفذ حسب قائمة «الملفات اللازمة» في مجلده.',
              '5. **التجربة (قبل بدء الجميع):** صوّر S1-08 وS4-03/S4-04 (جملة مقسومة) وS6-14 بنموذجين (Veo 3.1 Fast و Omni Flash 1.2) — '
              'اختر النموذج الأفضل في النطق والثبات، وقِس سرعة الكلام (كلمة/ث)، وأعلن النتيجة للجميع.', '']
    if my: R += ['## لقطاتك', '', '| اللقطة | النوع | المتحدث | الإعداد/البداية | فلو |', '|---|---|---|---|---|']
    for s in my:
        st = s.get('setup') or s.get('start') or '—'
        if s['kind'] in ('talk', 'chorus') and s.get('start'):
            st = s['start'].replace('LAST:', 'آخر إطار ')
        sec = 8 if s['kind'] in ('talk', 'chorus', 'xform') else (8 if s['use'] > 3.5 else 6)
        R.append(f"| {s['id']} | {dict(talk='حوار', chorus='جماعي', act='حركة', broll='مكان', xform='تحول')[s['kind']]}{' 🟡' if s.get('cut') else ''} | {s.get('who', '—') if s['kind'] in ('talk', 'chorus') else '—'} | {st} | {ar(sec)}ث |")
    write(f'flow/{p}/README.md', '\n'.join(R))

    S_ = [f'# {p} — الإعدادات (صور البداية في جيمني)', '',
          'لكل إعداد: أرفق الملفات **بالترتيب المكتوب** (الأساس/الخلفية أولًا ثم أوراق الشخصيات من يسار الكادر إلى يمينه)، ثم الصق البرومبت كما هو. '
          'ولّد ٤ نسخ واختر الأفضل. احفظه باسم `SET_<ID>.png` بدقة 16:9.', '']
    if not mys:
        S_.append('_لا توجد إعدادات مطلوبة منك. كل صور البداية تصلك من زملائك._')
    for su in mys:
        S_ += [f"## `{su['id']}` · {KIND[su['kind']]} · {LOC[su['loc']]['name']}", '',
               f"**تستخدمه اللقطات:** {'، '.join(setup_users(su['id'])) or '(أساس لإعدادات أخرى)'}", '']
        tp = two_pass(su)
        if tp:
            S_ += [tp]
        S_ += ['```text', setup_prompt(su), '```', '', '**فحص القبول:** ' + ' · '.join(f'☐ {c}' for c in setup_check(su)), '']
    write(f'flow/{p}/SETUPS.md', '\n'.join(S_))

    if my:
        H = [f'# {p} — برومبتات فلو', '',
             '> كل صندوق = برومبت لقطة كاملًا. انسخه كما هو بلا تعديل. **المدة تُضبط من إعدادات فلو** (البرومبت وحده لا يكفي).', '',
             '> في حالة رفض فلو للبرومبت بسبب الطول: احذف أوصاف الأشخاص **الصامتين** فقط من قسم [الأشخاص] (صورة البداية تحملهم). '
             'لا تحذف أبدًا: وصف الملك، الحوار، [الصوت والنطق]، [المدة والتوقيت]، سطر Control.', '']
        cur = None
        for s in my:
            if s['scene'] != cur:
                cur = s['scene']
                sc = [x for x in SCENES if x['n'] == cur][0]
                H += [f"## المشهد {ar(cur)} — {sc['title']}", '']
            H.append(shot_md(s))
        write(f'flow/{p}/SHOTS.md', '\n'.join(H))

    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['id', 'type', 'speaker', 'words', 'setup_or_start', 'flow_seconds', 'status', 'best_take', 'notes'])
    for su in mys:
        w.writerow([f"SET_{su['id']}", 'setup', '', '', su['base'] or su['bg'] or LOC[su['loc']]['bg'], '', 'todo', '', ''])
    for s in my:
        sec = 8 if s['kind'] in ('talk', 'chorus', 'xform') else (8 if s['use'] > 3.5 else 6)
        w.writerow([s['id'], s['kind'], s.get('who', '') if s['kind'] in ('talk', 'chorus') else '',
                    words(s['line']) if s['kind'] in ('talk', 'chorus') else '',
                    s.get('setup') or s.get('start') or '', sec, 'todo', '', '🟡 reserve' if s.get('cut') else ''])
    write(f'flow/{p}/checklist.csv', buf.getvalue())

# ---------- 04a_MG_LIST.md
L = ['# ٠٤أ — قائمة الموشن جرافيك (Remotion)', '',
     'كل العناصر تُبنى في `tools/v2/remotion/` بلغة تصميم واحدة (راجع `04_MONTAGE_PLAN.md` §٦). المواد الحقيقية المطلوبة في العمود الأخير — تفاصيلها في `05_NEEDS.md`.', '',
     '> ✅ **مبنية كلها** في [`tools/v2/remotion/`](../tools/v2/remotion/README.md). الحالة الحالية (ما ينقصه مادة حقيقية): [`edit/MG_STATUS.md`](edit/MG_STATUS.md) · التصيير: `node tools/v2/remotion/scripts/render.mjs`', '',
     '| الرمز | فوق | المدة | الوصف | مواد مطلوبة |', '|---|---|---|---|---|']
for m in MG:
    L.append(f"| {m['id']} | {m['at']} | {ar(m['dur'])}ث | {m['what']} | {m['assets']} |")
write('04a_MG_LIST.md', '\n'.join(L))

# ---------- flow/README.md
L = ['# مجلد فلو — النسخة الثانية', '',
     f'**{ar(len(SHOTS))} لقطة** · **{ar(len(SETUPS))} إعدادًا** (صور بداية) · **٨ منفذين (P0 ← P7)** · المدة المتوقعة **{ar(mmss(TOTAL))}** (الحد ٩:٥٠)', '',
     '## الطريقة الجديدة في سطرين', '',
     '1. **جيمني** يصنع «صورة إعداد» ثابتة لكل زاوية كاميرا: الأشخاص في أماكنهم الصحيحة وبملامحهم وأزيائهم الصحيحة.',
     '2. **فلو** يحرّك صورة الإعداد بوضع **Frames to Video**: نفس الصورة لكل الجمل من الزاوية نفسها ⇒ الوجوه والمواضع والإضاءة لا تتغير بين اللقطات.', '',
     '## القواعد الإلزامية (لا استثناء)', '',
     '| القاعدة | التفصيل |', '|---|---|',
     '| ٨ ثوانٍ لكل حوار | تُضبط من إعدادات فلو + مكتوبة في البرومبت. أي مقطع حوار أقصر من ٨ث مرفوض. |',
     '| الصوت من فلو | لا تسجيل بشري. الجملة تُنطق حرفيًا بالتشكيل: لا زيادة ولا نقص ولا تكرار، سريعة وواضحة. أي خطأ لغوي = إعادة. |',
     '| متحدث واحد | في كل لقطة شخص واحد يتكلم (عدا لقطتي الكورال S4-02 وS8-27). الباقون شفاههم مغلقة. |',
     '| لا تنتهي الجملة مقطوعة | آخر كلمة قبل ٧٫٥ث. المونتاج يقص الصمت الزائد آليًا، لذلك لا تقلق من الثواني الأخيرة الصامتة. |',
     '| المواضع ثابتة | الكبير يسار الكادر ينظر يمينًا · الطلاب يمين الكادر ينظرون يسارًا · ترتيب الطلاب: خديجة، روضة، مريم، رقية، فاطمة، أنس. |',
     '| وصف الملك حرفي | يظهر كاملًا في كل برومبت فيه الملك. لا تختصره. |',
     '| الزي | هودي كحلي + بولو أصفر + **شروال ميلتون سادة بنفس لون الهودي تمامًا، واسع مستقيم ومفتوح من تحت** + حذاء أسود. |',
     '| لا كتابة | لا ترجمة ولا نصوص في فلو. كل النصوص والعناوين تُضاف في المونتاج. |',
     '| الجمل المقسومة | الجزء الثاني يبدأ من **آخر إطار** في الجزء الأول المقبول (مكتوب عند كل لقطة). صوّر الجزء الأول أولًا. |', '',
     '## خطوات كل لقطة حوار', '',
     '1. فلو ← مشروع جديد ← **Frames to Video**.',
     '2. ضع صورة الإعداد في «إطار البداية» فقط (المكتوبة بجوار ⚙️).',
     '3. الإعدادات: **المدة 8s** · 16:9 · ٤ نسخ · النموذج الذي اختاره P0 في التجربة.',
     '4. الصق صندوق البرومبت كاملًا ← ولّد.',
     '5. اسمع كل نسخة بسماعة: الجملة كاملة؟ النطق صحيح؟ المتحدث الصحيح؟ لا تكرار؟ ← اختر الأفضل. إن فشلت النسخ الأربع: ولّد ٤ أخرى؛ وإن فشلت مرة ثانية استخدم بديل Ingredients المكتوب.',
     '6. نزّل 1080p ← سمِّ الملف برقم اللقطة.', '',
     '## إن فشل النطق مرارًا', '',
     '- أعد التوليد كما هو (العشوائية تختلف). لا تغيّر نص الحوار أبدًا.',
     '- إن تكرر الخطأ في كلمة واحدة، أبلغ المونتير برقم اللقطة والكلمة: يمكن استبدال كلمة واحدة من نسخة أخرى في المونتاج.',
     '- **انحراف الصوت** (تغيّر صوت الشخصية بين اللقطات) معروف في فلو: اختر النسخة الأقرب لصوت الشخصية في لقطاتها السابقة. المونتاج يوحّد الطبقة بعد ذلك.', '',
     '## المنفذون', '', '| المنفذ | المهمة | لقطات | إعدادات |', '|---|---|---|---|']
for p in PEOPLE:
    L.append(f"| [{p}]({p}/README.md) | {EXEC[p]} | {ar(len(shots_of(p)))} | {ar(len(setups_of(p)))} |")
L += ['', '## ترتيب التنفيذ والاعتماديات', '',
      '```text',
      'P0: أوراق الشخصيات ← الخلفيات الجديدة ← الماستر (A-M, B-M, B2-M, D-M5) ← التجربة (٣ لقطات بنموذجين)',
      ' ├─ P1  (A)        يبدأ فور وصول A-M',
      ' ├─ P2  (B, C)     يبدأ فور وصول B-M   ← يرسل B-KH+RW إلى P3',
      ' ├─ P4  (D)        يبدأ فور وصول D-M5  ← يرسل D-* إلى P3 وP5 وP6  (أولوية: اصنع الإعدادات قبل التصوير)',
      ' ├─ P5  (D-M6)     يبدأ بعد D-M5       ← يرسل D-M6 وD-FT+AN وD-AN وD-FT إلى P3',
      ' ├─ P3  (B2, D)    المشهد ٤ فور وصول B2-M · المشهد ٧ بعد وصول إعدادات D',
      ' ├─ P6  (F, G)     يحتاج BG-16 وBG-17 وBG-18 وBG-19 (صور المعهد الحقيقية)',
      ' └─ P7  (G, GH)    يحتاج BG-20 ← BG-24 (صور المعهد الحقيقية)',
      '```', '',
      '## أين تذهب الملفات', '', '| الملف | المكان |', '|---|---|',
      '| أوراق الشخصيات `CH_*.png` | `shared/characters/` |', '| الخلفيات `BG-*.png` | `shared/backgrounds/` |',
      '| صور الإعداد `SET_*.png` | `shared/setups/` |', '| المقاطع `S*-*.mp4` | `03_assets/clips_v2/` |',
      '| صور ومقاطع حقيقية (المعهد، المشروعات) | `shared/real/` |']
write('flow/README.md', '\n'.join(L))

# ---------- ملخص
print(f'✓ {len(SHOTS)} لقطة · {len(SETUPS)} إعداد · المدة المتوقعة {mmss(TOTAL)}')
for p in PEOPLE:
    print(f'  {p}: {len(shots_of(p))} لقطة · {len(setups_of(p))} إعداد')
unused = [s['id'] for s in SETUPS if s['id'] not in used and not any(x['base'] == s['id'] for x in SETUPS)]
if unused:
    print('  إعدادات غير مستخدمة:', ', '.join(unused))
if TOTAL > CAP:
    print('⚠ المدة تتجاوز ٩:٥٠')
