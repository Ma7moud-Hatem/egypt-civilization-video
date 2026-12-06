# -*- coding: utf-8 -*-
"""أدوات مشتركة لمراحل المونتاج (grade · timeline · picture · mix · master)."""
import json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
V2 = os.path.join(ROOT, 'V2')
OUTDIR = os.environ.get('EDIT_OUT') or os.path.join(V2, 'edit')   # EDIT_OUT=… لتجارب لا تكتب في المستودع
CACHE = os.path.join(ROOT, '03_assets', 'edit_cache')       # ملفات وسيطة (خارج git)
MG_DIR = os.path.join(ROOT, '03_assets', 'mg_v2')
MG_META = os.path.join(ROOT, 'tools', 'v2', 'remotion', 'src', 'mg_meta.json')
AUDIO = os.path.join(ROOT, '04_audio')
W, H, FPS, SR = 1920, 1080, 24, 48000


def sh(cmd, check=False):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(' '.join(map(str, cmd[:6])) + ' …\n' + r.stderr[-1500:])
    return r


def q(t):
    """تقريب إلى أقرب إطار."""
    return round(round(t * FPS) / FPS, 4)


def load_json(p, default=None):
    if not os.path.exists(p):
        return default
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def save_json(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def shotlist():
    return load_json(os.path.join(V2, 'shotlist.json'))


def mg_meta():
    return load_json(MG_META, {})


def mg_file(mid, final_only=False):
    """ملف عنصر الموشن: النهائي أولًا ثم المسودة."""
    m = mg_meta().get(mid, {})
    ext = 'mov' if m.get('alpha') else 'mp4'
    for d in ([MG_DIR] if final_only else [MG_DIR, os.path.join(MG_DIR, 'draft')]):
        p = os.path.join(d, f'{mid}.{ext}')
        if os.path.exists(p):
            return p
    return None


# المكان (لسرير الصوت ولمرجع اللون) من بادئة الإعداد أو الخلفية
LOC_BY_PREFIX = [
    (r'^(A|X)-', 'museum'), (r'^(B|B2|C)-', 'maskhall'), (r'^D-', 'demo'), (r'^(E|F)-', 'road'),
    (r'^(G|GH)-', 'kosen'), (r'^BG-0[1-4]', 'museum'), (r'^BG-05', 'maskhall'), (r'^BG-1[3-5]', 'outdoor'),
    (r'^BG-1[6-7]', 'road'),
]


def location(shot, setups_by_id=None):
    key = shot.get('setup') or shot.get('start') or ''
    if key.startswith('LAST:') and setups_by_id is not None:
        key = setups_by_id.get(key[5:], '')
    for pat, loc in LOC_BY_PREFIX:
        if re.match(pat, key):
            return loc
    return {0: 'museum', 1: 'museum', 2: 'maskhall', 3: 'maskhall', 4: 'maskhall', 5: 'demo', 6: 'demo', 7: 'demo', 8: 'kosen'}[shot['scene']]


def resolve_setups(shots):
    """setup لكل لقطة، مع تتبع الجمل المقسومة (LAST:)."""
    by = {}
    for s in shots:
        st = s.get('setup')
        if not st and (s.get('start') or '').startswith('LAST:'):
            st = by.get(s['start'][5:])
        by[s['id']] = st or s.get('start') or ''
    return by


MALE = {'الدكتور', 'أنس', 'المهندس', 'الملك'}


_MG_JSON = os.path.join(ROOT, 'tools', 'v2', 'remotion', 'src', 'generated', 'mg.json')


def mg_dur(mid):
    """مدة عنصر الموشن كما يصيّره Remotion (نفس قاعدة registry.ts)."""
    m = mg_meta().get(mid, {})
    return float(m.get('dur') or (load_json(_MG_JSON, {}).get(m.get('list'), {}) or {}).get('dur') or 3)
