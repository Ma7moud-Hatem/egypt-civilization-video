#!/usr/bin/env python3
"""يصنع عناصر المونتاج الثابتة بـ Chromium (عربية سليمة الحروف) — تُصنع مرة واحدة وتُرفع مع المستودع:
  05_edit/cards/OPEN.mp4            العنوان الافتتاحي (٦ث)
  05_edit/cards/CH1.mp4 … CH8.mp4   بطاقات الفصول (٣٫٥ث)
  05_edit/cards/END.mp4             بطاقة الختام بالشعار (٦ث)
  05_edit/overlays/<ID>.png         عناوين سفلية شفافة للقطات المعلَّمة 🔤

  python3 tools/edit/cards.py
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from story import SCENES  # noqa: E402

FPS = 24
OUT = ROOT / '05_edit'
LOGO = ROOT / 'claude-skills/egypt-video-assembly/assets/ejkosen-logo.png'
AR = '٠١٢٣٤٥٦٧٨٩'

PAGE = r'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:'Noto Kufi Arabic';src:url('../../shared/fonts/NotoKufiArabic-Regular.ttf');font-weight:100 550}
@font-face{font-family:'Noto Kufi Arabic';src:url('../../shared/fonts/NotoKufiArabic-Bold.ttf');font-weight:551 900}
@font-face{font-family:'Noto Sans';src:url('../../shared/fonts/NotoSans-Regular.ttf');font-weight:100 550}
@font-face{font-family:'Noto Sans';src:url('../../shared/fonts/NotoSans-Bold.ttf');font-weight:551 900}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden;background:transparent}
#s{position:relative;width:1920px;height:1080px;overflow:hidden;font-family:'Noto Kufi Arabic','Noto Naskh Arabic',sans-serif;color:#fff}
.bg{position:absolute;inset:0;background:radial-gradient(1100px 700px at 50% 45%,#2a1d06 0%,#0d0a04 55%,#000 100%)}
.dust{position:absolute;inset:0}
.gold{background:linear-gradient(180deg,#fff3c4 0%,#f5c542 45%,#b7791f 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.c{position:absolute;left:0;right:0;text-align:center;direction:rtl}
.line{position:absolute;left:50%;height:3px;background:linear-gradient(90deg,transparent,#f5c542,transparent);transform:translateX(-50%)}
.lt{position:absolute;right:110px;bottom:120px;direction:rtl;display:flex;align-items:stretch;gap:0;filter:drop-shadow(0 10px 30px rgba(0,0,0,.6))}
.lt .bar{width:10px;background:linear-gradient(180deg,#fde68a,#d4a017);border-radius:6px 0 0 6px}
.lt .tx{background:rgba(8,10,18,.78);border:2px solid rgba(245,197,66,.55);border-right:none;border-radius:0 22px 22px 0;padding:18px 40px 22px;font:700 52px 'Noto Kufi Arabic';color:#fff;white-space:nowrap;unicode-bidi:plaintext}
</style></head><body><div id="s"></div><script>
const S=document.getElementById('s');const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));const eo=t=>1-Math.pow(1-t,3);const E=(t,a,b)=>eo(cl((t-a)/(b-a)));
let upd=()=>{};
function dust(n){const c=document.createElement('canvas');c.width=1920;c.height=1080;c.className='dust';S.appendChild(c);const g=c.getContext('2d');let r=7;const R=()=>(r=r*16807%2147483647)/2147483647;
 const P=Array.from({length:n},()=>({x:R()*1920,y:R()*1080,s:.6+R()*2.4,v:4+R()*14,a:.15+R()*.5}));
 return t=>{g.clearRect(0,0,1920,1080);P.forEach(p=>{const y=(p.y-p.v*t*3+1080)%1080;g.fillStyle=`rgba(253,224,138,${p.a})`;g.beginPath();g.arc(p.x+Math.sin(t*.7+p.y)*12,y,p.s,0,7);g.fill();});};}
function card(kind,a){S.innerHTML='';
 if(kind==='lt'){S.innerHTML=`<div class="lt"><div class="tx">${a.text}</div><div class="bar"></div></div>`;upd=()=>{};return;}
 S.innerHTML='<div class="bg"></div>';const d=dust(kind==='open'?140:70);
 if(kind==='open'){
  const sub=mk(`<div class="c" style="top:330px;font:500 40px 'Noto Kufi Arabic';color:#e9d8a6;letter-spacing:2px">${a.sub}</div>`);
  const t=mk(`<div class="c gold" style="top:400px;font:800 150px 'Noto Kufi Arabic';line-height:1.35">${a.title}</div>`);
  const ln=mk('<div class="line" style="top:660px;width:0"></div>');
  const by=mk(`<div class="c" style="top:700px;font:500 38px 'Noto Kufi Arabic';color:#cbd5e1">${a.by}</div>`);
  upd=t0=>{d(t0);fade(sub,E(t0,.3,1.3),20);fade(t,E(t0,.9,2.3),40);t.style.letterSpacing=(12-12*E(t0,.9,3))+'px';ln.style.width=(900*E(t0,2,3.2))+'px';fade(by,E(t0,2.8,3.8),20);};
 } else if(kind==='ch'){
  const n=mk(`<div class="c" style="top:360px;font:600 46px 'Noto Kufi Arabic';color:#e9d8a6">${a.n}</div>`);
  const ln=mk('<div class="line" style="top:450px;width:0"></div>');
  const t=mk(`<div class="c gold" style="top:480px;padding:0 140px;font:800 ${a.title.length>34?78:100}px 'Noto Kufi Arabic';line-height:1.5">${a.title}</div>`);
  upd=t0=>{d(t0);fade(n,E(t0,.2,.9),20);ln.style.width=(700*E(t0,.5,1.4))+'px';fade(t,E(t0,.7,1.6),30);};
 } else if(kind==='end'){
  const w=mk('<div style="position:absolute;inset:0;background:#fff"></div>');
  const q=mk(`<div class="c" style="top:250px;font:700 62px 'Noto Kufi Arabic';color:#7c5a10;line-height:1.7;padding:0 160px">${a.quote}</div>`);
  const lg=mk(`<img src="${a.logo}" style="position:absolute;left:50%;top:560px;height:300px;transform:translateX(-50%)">`);
  upd=t0=>{w.style.opacity=1;fade(q,E(t0,.4,1.4),20);fade(lg,E(t0,1.6,2.6),20);};
 }
}
function mk(h){const x=document.createElement('div');x.innerHTML=h;const e=x.firstElementChild;S.appendChild(e);return e;}
function fade(e,p,dy){e.style.opacity=p;e.style.transform=(e.classList.contains('line')?'translateX(-50%) ':'')+`translateY(${dy*(1-p)}px)`;}
function seek(t){upd(t);}
</script></body></html>'''


def anim(page, name, kind, args, dur):
    dst = OUT / 'cards' / f'{name}.mp4'
    page.evaluate('([k,a])=>card(k,a)', [kind, args]); page.evaluate('document.fonts.ready')
    page.wait_for_timeout(200)
    n = int(dur * FPS)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-',
           '-f', 'lavfi', '-t', str(dur), '-i', 'anullsrc=r=48000:cl=stereo',
           '-vf', f'fade=in:st=0:d=0.4,fade=out:st={dur - 0.5}:d=0.5', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
           '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-shortest', str(dst)]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        page.evaluate('t=>seek(t)', i / FPS); pr.stdin.write(page.screenshot(type='jpeg', quality=94))
    pr.stdin.close(); pr.wait(); print('🎬', dst.name)


def main():
    from playwright.sync_api import sync_playwright
    (OUT / 'cards').mkdir(parents=True, exist_ok=True); (OUT / 'overlays').mkdir(parents=True, exist_ok=True)
    html = OUT / 'cards' / '_page.html'; html.write_text(PAGE, encoding='utf-8')
    shots = json.load(open(ROOT / '01_script/shotlist.json', encoding='utf-8'))['shots']
    exe = next((str(x) for x in (Path('/usr/bin/chromium'), Path('/opt/pw-browsers/chromium')) if x.exists()), None)
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=exe, args=['--allow-file-access-from-files'])
        page = br.new_page(viewport={'width': 1920, 'height': 1080}); page.goto(html.as_uri())
        only = set(sys.argv[1:])
        if not only or 'OPEN' in only:
            anim(page, 'OPEN', 'open', {'title': 'حين استيقظ القناع', 'sub': 'رحلة من الحضارة المصرية القديمة إلى ابتكارات الأحفاد', 'by': 'طلاب الكوزن المصرية اليابانية · آيسف'}, 6)
        for sc in SCENES:
            nm = f"CH{sc['n']}"
            if not only or nm in only:
                anim(page, nm, 'ch', {'n': f"المشهد {AR[sc['n']]}", 'title': sc['title']}, 3.5)
        if not only or 'END' in only:
            anim(page, 'END', 'end', {'quote': 'من أجداد صنعوا الحضارة…<br>إلى أحفاد يصنعون المستقبل', 'logo': LOGO.as_uri()}, 6)
        if not only or 'LT' in only:
            for s in shots:
                if s['onscreen_text'] and s['mode'] != 'mg':
                    page.evaluate('([k,a])=>card(k,a)', ['lt', {'text': s['onscreen_text']}]); page.wait_for_timeout(80)
                    page.locator('#s').screenshot(path=str(OUT / 'overlays' / f"{s['id']}.png"), omit_background=True); print('🔤', s['id'])
        br.close()
    html.unlink()


if __name__ == '__main__':
    main()
