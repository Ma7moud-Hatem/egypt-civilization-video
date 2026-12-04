#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني فولدر الفريق FLOW_TEAM/ (لا يحتاج GitHub): لكل منفذ فولدر فيه كل ما يحتاجه بالظبط + مكان يسلّم فيه.
    python3 tools/v2/pack.py            ← يبني FLOW_TEAM/
    python3 tools/v2/pack.py --zip DIR  ← ويضغط FLOW_TEAM.zip + ملف مضغوط لكل منفذ في DIR
"""
import html, os, shutil, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B  # noqa: E402  (يولّد V2/ ويجهز البيانات)

ROOT = B.ROOT
OUT = os.path.join(ROOT, 'FLOW_TEAM')
REFS = os.path.join(ROOT, '03_assets', 'refs')
BGS = os.path.join(ROOT, '03_assets', 'backgrounds')
DELIVER = '4_DELIVER_HERE'
CHAR_FILE = {n: B.SRC[n] for n in B.CH}

# ------------------------------------------------------------------ مواد الفريق الحقيقية
TEAM = {
 'kosen_photos': ('صور المعهد الحقيقية (أفقية، أعلى دقة، نهار، بلا أشخاص قدر الإمكان)', [
    ('kosen_ext_01.jpg', 'الواجهة والمدخل — زاوية واسعة ١'), ('kosen_ext_02.jpg', 'الواجهة — زاوية واسعة ٢'),
    ('kosen_lobby.jpg', 'البهو: الحائط الرئيسي (مكان الصورتين الرسميتين)'), ('kosen_corridor.jpg', 'ممر المعامل'),
    ('kosen_lab_3d.jpg', 'معمل الميكاترونيكس والطابعات ثلاثية الأبعاد'), ('kosen_lab_sci.jpg', 'معمل العلوم'),
    ('kosen_lab_pc.jpg', 'معمل الحاسب'), ('kosen_hall.jpg', 'القاعة الرئيسية (مكان الختام)'),
    ('kosen_extra_01.jpg …', '١٠–١٥ صورة إضافية للطلاب في المعهد والمعامل (لمونتاج الختام)')]),
 'vascu_bot': ('مشروع Vascu Bot (مريم ورقية)', [
    ('vascu_bot_01.jpg / _02 / _03', 'الجهاز من ٣ زوايا على خلفية سادة'), ('vascu_bot_demo.mp4', 'الجهاز فوق الساعد وهو يُظهر الأوردة (١٠–٢٠ث، أفقي)'),
    ('vascu_camera_raw.jpg', 'لقطة خام من كاميرا الأشعة تحت الحمراء'), ('vascu_screen.png', 'لقطة شاشة لنتيجة التحليل')]),
 'solar_guard': ('مشروع Solar Guard (أنس وفاطمة)', [
    ('solar_guard_01.jpg', 'النموذج كاملًا'), ('solar_guard_rails.jpg', 'القضبان والفرشاة والمواسير عن قرب'),
    ('solar_guard_board.jpg', 'اللوحة الإلكترونية عن قرب'), ('solar_guard_brush.mp4', 'الفرشاة تتحرك (٥–١٥ث)'),
    ('solar_guard_spray.mp4', 'الرش يعمل (٥–١٥ث)'), ('solar_guard_app.mp4', 'تسجيل شاشة لتطبيق الويب'),
    ('solar_current.png', '(اختياري) رسم حقيقي لقراءات مستشعر التيار')]),
 'lrt': ('القطار الكهربائي الخفيف', [('lrt_01.jpg', 'صورة حقيقية لمسار القطار قرب العاشر من رمضان'), ('lrt_02.jpg', 'صورة ثانية من زاوية أخرى')]),
 'official_portraits': ('الصورتان الرسميتان (من المصادر الرسمية — لا تُولَّد بالذكاء الاصطناعي أبدًا)', [
    ('portrait_eg.jpg', 'رئيس الجمهورية'), ('portrait_jp.jpg', 'إمبراطور اليابان')]),
 'logo_and_names': ('الشعار والأسماء', [('kosen_logo.png', 'شعار المعهد (PNG شفاف أو SVG)'),
    ('names.txt', 'الأسماء الكاملة للطلاب والدكتور ولقبه + أسماء فريق العمل للتترات')]),
 'draft_video': ('الدرافت القديم', [('final_draft.mp4', 'الفيديو النهائي للنسخة الأولى (لقطة زوم القناع 2:08–2:30 وغيرها)'),
    ('raw_clips/', 'مقاطع فلو الخام القديمة (اختياري)')]),
 'music': ('الموسيقى المرخّصة (٧ مقاطع — التفاصيل في V2/04_MONTAGE_PLAN.md)', [
    ('music_01_opening.wav', 'الافتتاحية: ملحمي، طبول، BRAAM، ٩٠–١٠٠ BPM'), ('music_02_wonder.wav', 'الدهشة: أوتار شرقية ناعمة'),
    ('music_03_mystery.wav', 'الغموض: توتر ونبض'), ('music_04_royal.wav', 'الثيمة الملكية: أوركسترا مهيبة'),
    ('music_05_innovation.wav', 'الابتكار: إلكتروني أوركسترالي متفائل'), ('music_06_ride.wav', 'الانطلاق: طبول مغامرة'),
    ('music_07_anthem.wav', 'النشيد: ملحمي متصاعد ملهم')]),
 'sfx': ('المؤثرات الصوتية (WAV 48kHz)', [('*.wav', 'whooshes · ضربات · risers · BRAAM · نبض قلب · بريق ذهبي · توهج سحري · انطفاء أضواء · خطوات متحف · خيول وعجلات · رياح · قطار · طابعة 3D · لوحة مفاتيح · صفير مسح · نقرات HUD · رش ماء · محرك')]),
}
def team_dir(fname):
    f = fname.split(' ')[0]
    for k, pre in (('kosen_photos', 'kosen_'), ('vascu_bot', 'vascu_'), ('solar_guard', 'solar_'), ('lrt', 'lrt_'), ('official_portraits', 'portrait_')):
        if f.startswith(pre) and f != 'kosen_logo.png':
            return k
    return 'logo_and_names' if f == 'kosen_logo.png' else None

# ------------------------------------------------------------------ أين أجد كل ملف؟
def where(fname, me):
    """مسار الملف من داخل فولدر المنفذ me + من يصنعه."""
    f = fname.split(' ')[0]
    if f.startswith('CH_'):
        return ('P0', f'P0/{DELIVER}/characters/{f}')
    if f.startswith('SET_'):
        sid = f[4:-4]
        own = B.SU[sid]['owner']
        return (own, f'{own}/{DELIVER}/setups/{f}' if own != me else f'{DELIVER}/setups/{f}')
    if f.startswith('BG-'):
        b = f.rsplit('.', 1)[0]
        if B.BG[b].get('old'):
            return ('—', f'3_inputs/backgrounds/{f}')
        return ('P0', f'P0/{DELIVER}/backgrounds/{f}')
    if f in CHAR_FILE.values():
        return ('—', f'3_inputs/characters_original/{f}')
    if f.endswith('_last.png'):
        return (me, f'استخرجه من {f[:-9]}.mp4 (آخر إطار)')
    t = team_dir(f)
    if t:
        return ('الفريق', f'TEAM_MATERIALS/{t}/{f}')
    return ('—', f)

def rel_to_me(path, me):
    """مسار قابل للفتح من فولدر المنفذ."""
    return path if path.startswith(('3_inputs', DELIVER, 'استخرجه')) else '../' + path

# ------------------------------------------------------------------ ما يحتاجه كل منفذ
def needs(p):
    sheets, newbgs, oldbgs, setups, origs, real = [], [], [], [], [], []
    def add(L, x):
        if x not in L:
            L.append(x)
    for n in B.chars_of(p):
        add(origs, CHAR_FILE[n])
        if p != 'P0':
            add(sheets, B.CH[n]['sheet'])
    for b in B.bgs_of(p):
        (add(oldbgs, b) if B.BG[b].get('old') else add(newbgs, b))
    for sid in B.setups_needed(p):
        if B.SU[sid]['owner'] != p:
            add(setups, sid)
    if p == 'P0':
        origs[:] = list(CHAR_FILE.values())
        for b, d in B.BG.items():
            if not d.get('old'):
                for a in B.bg_attach(b):
                    a0 = a.split(' ')[0]
                    if a0.startswith('BG-'):
                        add(oldbgs, a0.rsplit('.', 1)[0]) if B.BG[a0.rsplit('.', 1)[0]].get('old') else None
                    elif team_dir(a0):
                        add(real, a0)
        newbgs[:] = []
    return dict(sheets=sheets, newbgs=newbgs, oldbgs=oldbgs, setups=setups, origs=origs, real=real)

# ------------------------------------------------------------------ HTML
CSS = """
:root{--gold:#c9a227;--ink:#1c1c1c;--bg:#f7f4ec;--card:#fff;--mut:#6b6b6b;--ok:#2e7d32;--warn:#b26a00}
*{box-sizing:border-box}body{margin:0;font-family:"Segoe UI",Tahoma,"Noto Naskh Arabic","Noto Sans Arabic",Arial,sans-serif;background:var(--bg);color:var(--ink);line-height:1.7}
header{position:sticky;top:0;z-index:5;background:#14213d;color:#fff;padding:10px 16px;box-shadow:0 2px 8px #0003}
header h1{margin:0;font-size:1.15rem}header .sub{font-size:.85rem;opacity:.85}
.bar{height:8px;background:#ffffff33;border-radius:4px;margin-top:6px;overflow:hidden}.bar i{display:block;height:100%;background:var(--gold);width:0}
main{max-width:980px;margin:0 auto;padding:14px}
h2{border-right:5px solid var(--gold);padding-right:10px;margin-top:28px}
.card{background:var(--card);border-radius:10px;padding:12px 14px;margin:12px 0;box-shadow:0 1px 4px #0001;border-right:5px solid #ddd}
.card.done{border-right-color:var(--ok);opacity:.7}
.card h3{margin:0 0 6px;font-size:1.05rem;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.tag{display:inline-block;font-size:.78rem;padding:1px 8px;border-radius:20px;background:#eee}
.t8{background:#b71c1c;color:#fff;font-weight:bold}.t6{background:#455a64;color:#fff}.res{background:#fff3cd}
.line{font-size:1.25rem;background:#fbf7e8;border-radius:8px;padding:8px 12px;margin:6px 0;font-family:"Traditional Arabic","Amiri","Noto Naskh Arabic",serif}
ol,ul{margin:4px 0;padding-right:22px}
.steps li{margin:2px 0}code{background:#eef;padding:0 5px;border-radius:4px;direction:ltr;unicode-bidi:embed;font-size:.88em}
details{margin:6px 0}summary{cursor:pointer;color:#14213d;font-weight:bold}
pre{white-space:pre-wrap;background:#1e1e1e;color:#eee;padding:10px;border-radius:8px;font-size:.85rem;max-height:340px;overflow:auto}
button.copy{background:var(--gold);border:0;color:#000;font-weight:bold;padding:7px 14px;border-radius:8px;cursor:pointer;font-size:.95rem}
button.copy.ok{background:var(--ok);color:#fff}
.chk label{display:block;font-size:.92rem}.save{color:var(--ok);font-weight:bold}
.note{background:#fff3cd;border-radius:8px;padding:6px 10px;font-size:.92rem}
.done-box{font-weight:bold;margin-top:6px}table{border-collapse:collapse;width:100%;font-size:.92rem}td,th{border:1px solid #ddd;padding:4px 6px;text-align:right}
.filter{margin:8px 0}
"""
JS = """
const KEY=document.body.dataset.key;let st=JSON.parse(localStorage.getItem(KEY)||'{}');
function save(){localStorage.setItem(KEY,JSON.stringify(st));prog()}
document.querySelectorAll('input[type=checkbox][data-id]').forEach(c=>{c.checked=!!st[c.dataset.id];c.onchange=()=>{st[c.dataset.id]=c.checked;save();mark()}});
function mark(){document.querySelectorAll('.card[data-done]').forEach(k=>{k.classList.toggle('done',!!st[k.dataset.done])})}
function prog(){const a=[...document.querySelectorAll('.card[data-done]')];const d=a.filter(k=>st[k.dataset.done]).length;
 const b=document.querySelector('.bar i');if(b)b.style.width=(a.length?100*d/a.length:0)+'%';const t=document.getElementById('cnt');if(t)t.textContent=d+' / '+a.length}
function cp(id,btn){const t=document.getElementById(id).textContent;const ok=()=>{btn.classList.add('ok');btn.textContent='✓ اتنسخ';setTimeout(()=>{btn.classList.remove('ok');btn.textContent='📋 انسخ البرومبت'},1500)};
 if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok,()=>fb(t,ok))}else fb(t,ok)}
function fb(t,ok){const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove();ok()}
function onlyTodo(c){document.querySelectorAll('.card[data-done]').forEach(k=>{k.style.display=(c.checked&&st[k.dataset.done])?'none':''})}
mark();prog();
"""
def esc(x): return html.escape(str(x))

def page(title, sub, key, body):
    return (f'<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(title)}</title><style>{CSS}</style></head><body data-key="{esc(key)}">'
            f'<header><h1>{esc(title)}</h1><div class="sub">{sub} · خلصت: <b id="cnt"></b></div><div class="bar"><i></i></div></header>'
            f'<main>{body}</main><script>{JS}</script></body></html>')

def chk_list(prefix, items):
    return '<div class="chk">' + ''.join(f'<label><input type="checkbox" data-id="{esc(prefix)}#{i}"> {esc(c)}</label>' for i, c in enumerate(items)) + '</div>'

def prompt_block(pid, text, fname):
    return (f'<button class="copy" onclick="cp(\'{pid}\',this)">📋 انسخ البرومبت</button> '
            f'<span class="tag">أو افتح الملف <code>{esc(fname)}</code></span>'
            f'<details><summary>اعرض البرومبت</summary><pre id="{pid}">{esc(text)}</pre></details>')

def file_li(f, me):
    who, path = where(f, me)
    src = f' — يصنعه <b>{esc(who)}</b>' if who not in ('—', me) else ''
    return f'<li><code>{esc(f)}</code>{src} ← <code>{esc(rel_to_me(path, me))}</code></li>'

RULES = [
 'كل لقطة كلام مدتها <b>٨ ثواني</b> — اضبطها من إعدادات فلو (البرومبت لوحده مش كفاية).',
 'انسخ البرومبت <b>كامل زي ما هو</b>. ممنوع تغيّر ولا حرف في الحوار.',
 'ولّد <b>٤ نسخ</b> واسمعها بسماعة: الجملة كاملة؟ النطق صح؟ مفيش كلمة متكررة؟ الشخص الصح بس هو اللي بيتكلم؟',
 'الكبير (الدكتور/الملك) دايمًا <b>شمال الكادر</b> والطلاب <b>يمين الكادر</b> بالترتيب: خديجة، روضة، مريم، رقية، فاطمة، أنس.',
 'لو فلو رفض البرومبت لأنه طويل: امسح أوصاف الناس <b>الساكتين</b> بس. ممنوع تمسح وصف الملك أو الحوار أو فقرات الصوت والمدة.',
 'لو النسخ الـ٤ فشلوا: ولّد ٤ تانيين. لو فشلوا تاني: جرّب «بديل Ingredients» المكتوب تحت اللقطة.',
 'سمّي الملف <b>برقم اللقطة بالظبط</b> (<code>S5-07.mp4</code>) وحطه في <code>4_DELIVER_HERE/clips</code>. نسخة تانية كويسة: <code>S5-07_t2.mp4</code>.',
 'علّم ✓ على اللقطة هنا لما تخلص — الصفحة بتفتكر شغلك على نفس الجهاز.',
]

def setup_card(p, su):
    sid = su['id']
    att = B.setup_attach(su)
    tp = B.two_pass(su).replace('> ', '').replace('**', '').strip()
    body = [f'<div class="card" data-done="SET_{esc(sid)}"><h3>🖼️ <code>SET_{esc(sid)}.png</code> <span class="tag">{esc(B.KIND[su["kind"]])}</span>'
            f'<span class="tag">{esc(B.LOC[su["loc"]]["name"])}</span></h3>',
            f'<div>بيستخدمه: {esc("، ".join(B.setup_users(sid)) or "أساس لإعدادات تانية")}</div>',
            '<b>في جيمني — ارفع الصور دي بالترتيب ده بالظبط:</b><ol>' + ''.join(file_li(f, p) for f, _ in att) + '</ol>']
    if tp:
        body.append('<div class="note">' + '<br>'.join(esc(x) for x in tp.split('\n')) + '</div>')
    body.append(prompt_block(f'set_{sid}', B.setup_prompt(su), f'1_gemini_setups/SET_{sid}.txt'))
    body.append('<b>اتأكد قبل ما تحفظ:</b>' + chk_list(f'chk_SET_{sid}', B.setup_check(su)))
    body.append(f'<div class="save">💾 احفظ أحسن صورة باسم <code>SET_{esc(sid)}.png</code> في <code>{DELIVER}/setups/</code></div>')
    body.append(f'<label class="done-box"><input type="checkbox" data-id="SET_{esc(sid)}"> ✅ خلصت الإعداد ده</label></div>')
    return ''.join(body)

def shot_card(p, sh):
    sid = sh['id']
    P = B.PARTS[sid]
    k = sh['kind']
    tags = f'<span class="tag t{P["dur"]}">{P["dur"]} ثواني</span>'
    if sh.get('cut'):
        tags += '<span class="tag res">🟡 احتياطي</span>'
    title = {'talk': f'🎙️ {sh.get("who", "")}', 'chorus': '🎙️ الطلاب مع بعض', 'act': '🎬 حركة من غير كلام', 'broll': '🎬 لقطة مكان', 'xform': '✨ التحول'}[k]
    out = [f'<div class="card" data-done="{esc(sid)}"><h3><code>{esc(sid)}</code> {esc(title)} {tags}</h3>']
    if k in ('talk', 'chorus'):
        out.append(f'<div class="line">«{esc(sh["line"])}»</div>')
    steps = [f'افتح فلو ← <b>{esc(P["mode"])}</b>']
    if P['start']:
        w = where(P['start'], p)
        steps.append(f'«إطار البداية»: <code>{esc(P["start"])}</code> ← من <code>{esc(rel_to_me(w[1], p))}</code>')
    if P['end']:
        w = where(P['end'], p)
        steps.append(f'«إطار النهاية»: <code>{esc(P["end"])}</code> ← من <code>{esc(rel_to_me(w[1], p))}</code>')
    elif P['start']:
        steps.append('سيب «إطار النهاية» فاضي')
    steps.append(f'المدة <b>{P["dur"]} ثواني</b> · 16:9 · ٤ نسخ (x4)')
    steps.append('انسخ البرومبت والصقه ← ولّد')
    out.append('<ol class="steps">' + ''.join(f'<li>{s}</li>' for s in steps) + '</ol>')
    if k in ('talk', 'chorus') and sh.get('start'):
        prev = sh['start'][5:]
        out.append(f'<div class="note">🔗 جملة مقسومة: صوّر <code>{esc(prev)}</code> الأول. بعد ما تقبله، افتحه في فلو ← وقّف على <b>آخر إطار</b> ← Save frame ← '
                   f'سمّيه <code>{esc(prev)}_last.png</code> واستخدمه «إطار البداية» هنا.</div>')
    if k in ('talk', 'chorus') and len(P['att']) > 1:
        out.append('<details><summary>بديل Ingredients (لو الطريقة الأساسية فشلت مرتين)</summary><ol>' + ''.join(file_li(f, p) for f in P['att']) + '</ol></details>')
    out.append(prompt_block(f'p_{sid}', P['body'], f'2_flow_shots/{sid}.txt'))
    out.append('<b>اسمع واتأكد:</b>' + chk_list(f'chk_{sid}', P['checks']))
    out.append(f'<div class="save">💾 احفظ أحسن نسخة باسم <code>{esc(sid)}.mp4</code> في <code>{DELIVER}/clips/</code></div>')
    out.append(f'<label class="done-box"><input type="checkbox" data-id="{esc(sid)}"> ✅ خلصت اللقطة دي</label></div>')
    return ''.join(out)

def p0_cards():
    out = ['<h2>١) أوراق الشخصيات التسعة (أهم حاجة في المشروع كله)</h2>',
           '<p>كل ورقة = صورة واحدة 16:9 على خلفية رمادية: جسم كامل من قدام · ٣/٤ · من ورا · الوش قريب. <b>راجع كل ورقة مع صاحبها قبل ما توزّع.</b></p>']
    for n, c in B.CH.items():
        f = c['sheet']
        out.append(f'<div class="card" data-done="{esc(f)}"><h3>👤 <code>{esc(f)}</code> {esc(n)}</h3>'
                   f'<b>في جيمني ارفع:</b><ol><li><code>3_inputs/characters_original/{esc(CHAR_FILE[n])}</code></li></ol>'
                   + prompt_block(f'ch_{f}', B.sheet_prompt(n), f'1_gemini_characters/{f[:-4]}.txt')
                   + '<b>اتأكد:</b>' + chk_list(f'chk_{f}', B.sheet_checks(n))
                   + f'<div class="save">💾 احفظ باسم <code>{esc(f)}</code> في <code>{DELIVER}/characters/</code></div>'
                   f'<label class="done-box"><input type="checkbox" data-id="{esc(f)}"> ✅ خلصت</label></div>')
    out.append('<h2>٢) الخلفيات الجديدة</h2><p>BG-18 لحد BG-24 مستنيين صور المعهد الحقيقية في <code>TEAM_MATERIALS/kosen_photos</code>. ممنوع نخترع شكل المعهد.</p>')
    for b, d in B.BG.items():
        if d.get('old'):
            continue
        f = f'{b}.png'
        out.append(f'<div class="card" data-done="{esc(f)}"><h3>🏛️ <code>{esc(f)}</code> {esc(d["title"])}</h3>'
                   '<b>في جيمني ارفع بالترتيب:</b><ol>' + ''.join(file_li(a, 'P0') for a in B.bg_attach(b)) + '</ol>'
                   + prompt_block(f'bg_{b}', B.bg_prompt(b), f'1_gemini_backgrounds/{b}.txt')
                   + f'<div><b>اتأكد:</b> {esc(d["check"])}</div>'
                   + f'<div class="save">💾 احفظ باسم <code>{esc(f)}</code> في <code>{DELIVER}/backgrounds/</code></div>'
                   f'<label class="done-box"><input type="checkbox" data-id="{esc(f)}"> ✅ خلصت</label></div>')
    return ''.join(out)

def guide_html(p):
    my, mys, nd = B.shots_of(p), B.setups_of(p), needs(p)
    sub = f'{esc(B.EXEC[p])}'
    b = []
    b.append('<h2>مهمتك</h2><p>' + esc(B.EXEC[p]) + f'</p><p>لقطات: <b>{len(my)}</b> · صور إعداد تعملها: <b>{len(mys)}</b></p>')
    b.append('<p class="note">الشغل كله من الفولدر ده: <b>خُد</b> الملفات من الأماكن المكتوبة، و<b>حط</b> شغلك في <code>4_DELIVER_HERE</code>. '
             'زمايلك هياخدوا من فولدرك، وانت هتاخد من فولدراتهم.</p>')
    b.append('<h2>جهّز ملفاتك</h2>')
    inside = [f'3_inputs/characters_original/{x}' for x in nd['origs']] + [f'3_inputs/backgrounds/{B.bg_file(x)}' for x in nd['oldbgs']]
    b.append('<b>موجودة عندك جاهزة:</b><ul>' + ''.join(f'<li><code>{esc(x)}</code></li>' for x in inside) + '</ul>')
    get = [s for s in nd['sheets']] + [B.bg_file(x) for x in nd['newbgs']] + [B.setup_file(x) for x in nd['setups']] + nd['real']
    if get:
        b.append('<b>هاتها من زمايلك أو من الفريق (أول ما تجهز):</b><ul>'
                 + ''.join(f'<li><label><input type="checkbox" data-id="get#{esc(f)}"> </label>{file_li(f, p)[4:]}' for f in get) + '</ul>')
    b.append('<h2>القواعد الذهبية</h2><ol>' + ''.join(f'<li>{r}</li>' for r in RULES) + '</ol>')
    b.append('<div class="filter"><label><input type="checkbox" onchange="onlyTodo(this)"> اعرض اللي لسه ما خلصش بس</label></div>')
    if p == 'P0':
        b.append(p0_cards())
        b.append('<h2>٣) صور الماستر (كل الناس في أماكنهم)</h2>')
    elif mys:
        b.append('<h2>الخطوة ١: صور الإعداد (جيمني) — اعملها الأول وابعتها لزمايلك</h2>')
    for su in mys:
        b.append(setup_card(p, su))
    if p == 'P0':
        b.append('<h2>٤) التجربة — قبل ما الكل يبدأ</h2><div class="card"><p>صوّر <code>S1-08</code> و<code>S4-03</code> + <code>S4-04</code> و<code>S6-14</code> '
                 '(برومبتاتهم في فولدرات P1 وP3 وP5) على نموذجين: <b>Veo 3.1 Fast</b> و<b>Omni Flash 1.2</b>. اختار الأحسن في النطق العربي والثبات، '
                 f'وحط المقاطع في <code>{DELIVER}/pilot/</code>، وقول للكل يستخدموا أنهي نموذج.</p></div>')
    if my:
        b.append(f'<h2>{"الخطوة ٢: " if mys else ""}اللقطات (فلو)</h2>')
        cur = None
        for sh in my:
            if sh['scene'] != cur:
                cur = sh['scene']
                sc = [x for x in B.SCENES if x['n'] == cur][0]
                b.append(f'<h3>المشهد {B.ar(cur)} — {esc(sc["title"])}</h3>')
            b.append(shot_card(p, sh))
    b.append('<h2>التسليم</h2><ul>'
             + (f'<li>صور الإعداد ← <code>{DELIVER}/setups/</code></li>' if mys else '')
             + (f'<li>المقاطع ← <code>{DELIVER}/clips/</code></li>' if my else '')
             + ('<li>أوراق الشخصيات ← <code>4_DELIVER_HERE/characters/</code> · الخلفيات ← <code>4_DELIVER_HERE/backgrounds/</code></li>' if p == 'P0' else '')
             + '<li>حدّث <code>checklist.csv</code> لو بتستخدمه (اختياري — الصفحة دي بتعلّم شغلك).</li></ul>')
    return page(f'{p} — دليل الشغل', sub, f'flowteam_{p}', ''.join(b))

# ------------------------------------------------------------------ نسخة نصية (للموبايل/جوجل درايف)
def guide_txt(p):
    my, mys, nd = B.shots_of(p), B.setups_of(p), needs(p)
    L = [f'{p} — {B.EXEC[p]}', '=' * 40, '',
         'افتح GUIDE_' + p + '.html على الكمبيوتر (فيه زرار نسخ لكل برومبت). الملف ده نسخة نصية لنفس الدليل.', '',
         'القواعد:']
    import re
    L += [f'{i}. ' + re.sub('<[^>]+>', '', r) for i, r in enumerate(RULES, 1)]
    L += ['', 'ملفات هاتها من زمايلك:']
    for f in nd['sheets'] + [B.bg_file(x) for x in nd['newbgs']] + [B.setup_file(x) for x in nd['setups']] + nd['real']:
        L.append(f'  - {f}  ←  {rel_to_me(where(f, p)[1], p)}')
    if mys:
        L += ['', 'صور الإعداد (جيمني) — البرومبت في 1_gemini_setups/:']
        for su in mys:
            L.append(f'  ■ SET_{su["id"]}.png  — ارفع بالترتيب: ' + ' ، '.join(f for f, _ in B.setup_attach(su)))
            tp = B.two_pass(su)
            if tp:
                L.append('    ⚠ أكتر من ٥ أشخاص: اعملها على مرتين (التفاصيل في الدليل).')
    if my:
        L += ['', 'اللقطات (فلو) — البرومبت في 2_flow_shots/:']
        for sh in my:
            P = B.PARTS[sh['id']]
            s = f'  ■ {sh["id"]}  [{P["dur"]} ثواني · {P["mode"]}]'
            if P['start']:
                s += f'  بداية: {P["start"]}'
            if P['end']:
                s += f'  نهاية: {P["end"]}'
            if sh['kind'] in ('talk', 'chorus'):
                s += f'\n      {sh["who"]}: «{sh["line"]}»'
            if sh.get('cut'):
                s += '  (احتياطي)'
            L.append(s)
    L += ['', f'التسليم: كل حاجة في {DELIVER}/ (setups/ و clips/) بالاسم بالظبط.']
    return '\n'.join(L)

def readme_deliver(kind, names):
    head = {'setups': 'حط هنا صور الإعداد بالأسماء دي بالظبط (PNG):', 'clips': 'حط هنا المقاطع المقبولة بالأسماء دي بالظبط (MP4 1080p). نسخة تانية كويسة: _t2:',
            'characters': 'حط هنا أوراق الشخصيات:', 'backgrounds': 'حط هنا الخلفيات الجديدة:', 'pilot': 'مقاطع التجربة: S1-08_veo.mp4 و S1-08_omni.mp4 … إلخ'}[kind]
    return head + '\n' + '\n'.join('  ' + n for n in names) + '\n'

# ------------------------------------------------------------------ البناء
def wtxt(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text.rstrip() + '\n')

def build():
    if os.path.isdir(OUT):
        # نحافظ على أي شغل اتسلّم أو مواد اتضافت
        for root, _, files in os.walk(OUT):
            for f in files:
                fp = os.path.join(root, f)
                r = os.path.relpath(fp, OUT)
                keep = (f'/{DELIVER}/' in '/' + r or r.startswith('TEAM_MATERIALS/')) and not f.endswith('README.txt')
                if not keep:
                    os.remove(fp)
    for p in B.PEOPLE:
        d = os.path.join(OUT, p)
        nd = needs(p)
        wtxt(os.path.join(d, f'GUIDE_{p}.html'), guide_html(p))
        wtxt(os.path.join(d, f'GUIDE_{p}.txt'), guide_txt(p))
        shutil.copy(os.path.join(B.OUT, 'flow', p, 'checklist.csv'), os.path.join(d, 'checklist.csv'))
        for su in B.setups_of(p):
            wtxt(os.path.join(d, '1_gemini_setups', f'SET_{su["id"]}.txt'), B.setup_prompt(su))
        for sh in B.shots_of(p):
            wtxt(os.path.join(d, '2_flow_shots', f'{sh["id"]}.txt'), B.PARTS[sh['id']]['body'])
        if p == 'P0':
            for n, c in B.CH.items():
                wtxt(os.path.join(d, '1_gemini_characters', c['sheet'][:-4] + '.txt'), B.sheet_prompt(n))
            for b, x in B.BG.items():
                if not x.get('old'):
                    wtxt(os.path.join(d, '1_gemini_backgrounds', f'{b}.txt'), B.bg_prompt(b))
        os.makedirs(os.path.join(d, '3_inputs', 'characters_original'), exist_ok=True)
        for f in nd['origs']:
            shutil.copy(os.path.join(REFS, f), os.path.join(d, '3_inputs', 'characters_original', f))
        for b in nd['oldbgs']:
            os.makedirs(os.path.join(d, '3_inputs', 'backgrounds'), exist_ok=True)
            shutil.copy(os.path.join(BGS, f'{b}.jpeg'), os.path.join(d, '3_inputs', 'backgrounds', f'{b}.jpeg'))
        get = nd['sheets'] + [B.bg_file(x) for x in nd['newbgs']] + [B.setup_file(x) for x in nd['setups']] + nd['real']
        wtxt(os.path.join(d, '3_inputs', 'GET_FROM_TEAM.txt'),
             'الملفات دي هتجهز عند زمايلك — خدها من المكان المكتوب (أو اطلبها منهم):\n'
             + '\n'.join(f'  {f}  ←  {where(f, p)[1]}' for f in get) if get else 'مش محتاج حاجة من حد — كله جاهز عندك.')
        dv = os.path.join(d, DELIVER)
        if B.setups_of(p):
            wtxt(os.path.join(dv, 'setups', 'README.txt'), readme_deliver('setups', [f'SET_{s["id"]}.png' for s in B.setups_of(p)]))
        if B.shots_of(p):
            wtxt(os.path.join(dv, 'clips', 'README.txt'), readme_deliver('clips', [f'{s["id"]}.mp4' for s in B.shots_of(p)]))
        if p == 'P0':
            wtxt(os.path.join(dv, 'characters', 'README.txt'), readme_deliver('characters', [c['sheet'] for c in B.CH.values()]))
            wtxt(os.path.join(dv, 'backgrounds', 'README.txt'), readme_deliver('backgrounds', [f'{b}.png' for b, x in B.BG.items() if not x.get('old')]))
            wtxt(os.path.join(dv, 'pilot', 'README.txt'), readme_deliver('pilot', []))
    for k, (title, files) in TEAM.items():
        wtxt(os.path.join(OUT, 'TEAM_MATERIALS', k, 'README.txt'),
             f'{title}\nحطوا هنا الملفات دي بالأسماء دي بالظبط:\n' + '\n'.join(f'  {f}  —  {d}' for f, d in files))
    wtxt(os.path.join(OUT, '00_START_HERE.html'), start_html())
    wtxt(os.path.join(OUT, '00_START_HERE.txt'), start_txt())

FLOWTXT = [
 'P0 يعمل أوراق الشخصيات + الخلفيات الجديدة + صور الماستر (A-M, B-M, B2-M, D-M5) + التجربة',
 'P1 يبدأ أول ما SET_A-M يجهز · P2 أول ما SET_B-M يجهز (ويبعت SET_B-KH+RW لـ P3)',
 'P4 أول ما SET_D-M5 يجهز — يعمل إعدادات D الأول لأن P3 وP5 وP6 مستنيينها',
 'P5 بعد SET_D-M5 — يعمل D-M6 وD-FT+AN وD-AN وD-FT ويبعتهم لـ P3',
 'P3: المشهد ٤ أول ما SET_B2-M يجهز · المشهد ٧ بعد إعدادات D',
 'P6 وP7 مستنيين صور المعهد الحقيقية في TEAM_MATERIALS/kosen_photos (عشان P0 يعمل BG-18 لحد BG-24)',
]

def start_html():
    rows = ''.join(f'<tr><td><a href="{p}/GUIDE_{p}.html"><b>{p}</b></a></td><td>{esc(B.EXEC[p])}</td><td>{len(B.shots_of(p))}</td><td>{len(B.setups_of(p))}</td></tr>' for p in B.PEOPLE)
    team = ''.join(f'<li><code>TEAM_MATERIALS/{k}</code> — {esc(t)}</li>' for k, (t, _) in TEAM.items())
    body = (f'<h2>إيه الفولدر ده؟</h2><p>كل واحد في الفريق له فولدر باسمه (P0 لحد P7) فيه <b>كل اللي محتاجه بالظبط</b>: الدليل، والبرومبتات جاهزة للنسخ، وصوره، ومكان يسلّم فيه شغله. '
            'مش محتاجين GitHub خالص.</p>'
            '<h2>إزاي نشتغل؟</h2><ol>'
            '<li>المنسق يرفع الفولدر ده كله على <b>Google Drive</b> (أو أي فولدر مشترك) ويشاركه مع الفريق بصلاحية «محرر».</li>'
            '<li>كل واحد يفتح فولدره ← <code>GUIDE_Px.html</code> (على الكمبيوتر) أو <code>GUIDE_Px.txt</code> (على الموبايل).</li>'
            '<li><b>خُد</b> من: فولدرك (<code>3_inputs</code>) أو فولدرات زمايلك (<code>Px/4_DELIVER_HERE</code>) — مكتوب جنب كل ملف هتلاقيه فين.</li>'
            '<li><b>سلّم</b> في: <code>4_DELIVER_HERE</code> جوه فولدرك بالأسماء المكتوبة بالظبط.</li>'
            '<li>المواد الحقيقية (صور المعهد، المشروعين، الموسيقى…) تتحط في <code>TEAM_MATERIALS</code>.</li></ol>'
            '<p class="note">⚠️ على Google Drive ملف الـ HTML مش بيتفتح جوه الدرايف: نزّله وافتحه بالمتصفح. ملفات البرومبت <code>.txt</code> بتتفتح في أي مكان.</p>'
            f'<h2>الفريق</h2><table><tr><th>الفولدر</th><th>المهمة</th><th>لقطات</th><th>صور إعداد</th></tr>{rows}</table>'
            '<h2>مين مستني مين؟</h2><ol>' + ''.join(f'<li>{esc(x)}</li>' for x in FLOWTXT) + '</ol>'
            f'<h2>مواد الفريق الحقيقية</h2><ul>{team}</ul>'
            '<h2>القواعد الذهبية للكل</h2><ol>' + ''.join(f'<li>{r}</li>' for r in RULES) + '</ol>')
    return page('حين استيقظ القناع — فولدر الفريق', f'{len(B.SHOTS)} لقطة · {len(B.SETUPS)} صورة إعداد · ٨ أشخاص', 'flowteam_start', body)

def start_txt():
    L = ['حين استيقظ القناع — فولدر الفريق', '=' * 40, '',
         'كل واحد له فولدر باسمه (P0 … P7) فيه كل اللي محتاجه. افتح GUIDE_Px.html على الكمبيوتر أو GUIDE_Px.txt على الموبايل.',
         'خُد من: 3_inputs في فولدرك، أو Px/4_DELIVER_HERE عند زمايلك.  ·  سلّم في: 4_DELIVER_HERE في فولدرك.',
         'المواد الحقيقية (صور المعهد، المشروعين، الموسيقى) في TEAM_MATERIALS.', '', 'الفريق:']
    L += [f'  {p}: {B.EXEC[p]} — {len(B.shots_of(p))} لقطة، {len(B.setups_of(p))} صورة إعداد' for p in B.PEOPLE]
    L += ['', 'مين مستني مين:'] + [f'  - {x}' for x in FLOWTXT]
    return '\n'.join(L)

def zip_all(dest):
    os.makedirs(dest, exist_ok=True)
    def z(name, base):
        zp = os.path.join(dest, name)
        with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as zf:
            for root, _, files in os.walk(base):
                for f in files:
                    fp = os.path.join(root, f)
                    zf.write(fp, os.path.relpath(fp, os.path.dirname(OUT)))
        return zp
    out = [z('FLOW_TEAM.zip', OUT)]
    for p in B.PEOPLE:
        out.append(z(f'FLOW_TEAM_{p}.zip', os.path.join(OUT, p)))
    return out

if __name__ == '__main__':
    build()
    print('✓ FLOW_TEAM/ جاهز')
    if '--zip' in sys.argv:
        for z in zip_all(sys.argv[sys.argv.index('--zip') + 1]):
            print(z, round(os.path.getsize(z) / 1e6, 1), 'MB')
