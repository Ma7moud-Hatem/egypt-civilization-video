// Vasco Bot — S05-20 … S05-31  (اللون: أزرق سماوي)

// تقديم الجهاز
SC['S05-20'] = (root, c) => {
  const wrap = mk('<div class="abs" style="left:110px;top:140px;width:800px;height:800px;perspective:1800px"></div>', root);
  const glow = mk('<div class="abs" style="left:60px;top:200px;width:700px;height:700px;border-radius:50%;background:radial-gradient(circle,rgba(56,189,248,.35),transparent 65%)"></div>', wrap);
  const dev = mk(`<img src="${c.media.vasco_device.url}" style="position:absolute;left:0;top:0;width:800px;height:800px;object-fit:cover;border-radius:44px;box-shadow:0 40px 90px rgba(0,0,0,.6),0 0 0 2px rgba(255,255,255,.15)">`, wrap);
  const box = mk('<div class="abs" style="left:1000px;top:0;width:860px;height:1080px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:26px;text-align:center"></div>', root);
  const t1 = mk('<div class="title">Vasco Bot</div>', box), t2 = mk('<div class="sub">Smart Vein Locator · NIR</div>', box), t3 = mk('<div class="arbig">جهاز محمول للكشف عن الأوردة</div>', box);
  return t => {
    const p = E(t, .2, 1.8); dev.style.transform = `rotateY(${lerp(-38, 0, p) + Math.sin(t * .8) * 6}deg) scale(${lerp(.88, 1, p)}) translateY(${Math.sin(t * 1.1) * 8}px)`; dev.style.opacity = E(t, .1, 1);
    glow.style.opacity = .6 + .4 * Math.sin(t * 2); fi(t1, E(t, 2.0, 2.7), 30); fi(t2, E(t, 3.0, 3.7), 30); fi(t3, E(t, 4.2, 5), 30);
  };
};

// مبدأ الأشعة تحت الحمراء القريبة (رسم توضيحي)
SC['S05-22'] = (root, c) => {
  const s = svgRoot(1920, 1080, root);
  const X0 = 120, X1 = 1250, veins = [380, 690, 1010], VY = 770, VR = 48;
  sv(`<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f0c9a8"/><stop offset=".35" stop-color="#d99a78"/><stop offset="1" stop-color="#b9694f"/></linearGradient></defs>
    <rect x="${X0}" y="590" width="${X1 - X0}" height="330" rx="22" fill="url(#sk)"/>
    <rect x="${X0}" y="590" width="${X1 - X0}" height="36" rx="18" fill="#f2d3b8" opacity=".9"/>
    ${veins.map(v => `<circle cx="${v}" cy="${VY}" r="${VR}" fill="#5b0f1a" stroke="#3b0a12" stroke-width="5"/>`).join('')}
    <rect x="${X0 + 300}" y="150" width="${X1 - X0 - 600}" height="120" rx="26" fill="#e2e8f0" stroke="#94a3b8" stroke-width="4"/>
    <rect x="${X0 + 320}" y="255" width="${X1 - X0 - 640}" height="26" rx="10" fill="#1e3a8a"/>`, s);
  const rays = [], N = 34; let rm = '';
  for (let i = 0; i < N; i++) { const x = X0 + 70 + i * ((X1 - X0 - 140) / (N - 1)), v = veins.find(v => Math.abs(x - v) < VR - 6);
    const bot = v ? 722 : 640; rays.push({ x, v: !!v, bot });
    rm += `<line x1="${x}" y1="282" x2="${x}" y2="${bot}" stroke="#ef4444" stroke-width="5" stroke-linecap="round" stroke-dasharray="14 18" opacity="0"/>`; }
  const dn = sv(rm, s), dl = [...dn.querySelectorAll('line')];
  // الأشعة المنعكسة (لغير الأوردة)
  const rf = sv(rays.map(r => r.v ? '' : `<line x1="${r.x}" y1="620" x2="${r.x + 18}" y2="296" stroke="#fca5a5" stroke-width="4" stroke-linecap="round" stroke-dasharray="10 16" opacity="0"/>`).join(''), s), fl = [...rf.querySelectorAll('line')];
  const abs = sv(veins.map(v => `<circle cx="${v}" cy="${VY}" r="${VR + 12}" fill="none" stroke="#fbbf24" stroke-width="6" opacity="0"/>`).join(''), s), al = [...abs.querySelectorAll('circle')];
  // شريط الصورة الناتجة (الأوردة داكنة)
  const sx = X0 + 40, sw = X1 - X0 - 80;
  const strip = mk(`<div class="abs" style="left:${sx}px;top:960px;width:${sw}px;height:56px;border-radius:14px;overflow:hidden;opacity:0;background:linear-gradient(90deg,${(() => { let g = ['#fca5a5 0%']; veins.forEach(v => { const u = (v - sx) / sw * 100; g.push(`#fca5a5 ${(u - 5).toFixed(1)}%`, `#2b0a10 ${(u - 2.6).toFixed(1)}%`, `#2b0a10 ${(u + 2.6).toFixed(1)}%`, `#fca5a5 ${(u + 5).toFixed(1)}%`); }); g.push('#fca5a5 100%'); return g.join(','); })()})"></div>`, root);
  const cap = mk('<div class="abs" style="left:1270px;top:955px;white-space:nowrap;font:600 32px \'Noto Kufi Arabic\';direction:rtl;color:#e2e8f0;opacity:0">الصورة: أوردة داكنة</div>', root);
  const lab1 = mk('<div class="tag" style="left:450px;top:70px;opacity:0;border-color:#ef4444">أشعة تحت حمراء قريبة</div>', root);
  const lab2 = mk('<div class="tag" style="left:560px;top:850px;opacity:0;border-color:#fbbf24;color:#fde68a">الدم يمتصها أكثر</div>', root);
  const col = rcol(root, 'top:-250px'); const ch = chip(col, 'Near Infrared — NIR', 'الأشعة تحت الحمراء القريبة'); const ch2 = chip(col, '', 'تمتصها الأوردة أكثر من الأنسجة المحيطة', 'dim');
  return t => {
    fi(ch, E(t, .3, 1), 20, 40); fi(ch2, E(t, 3.6, 4.4), 20, 40);
    const on = E(t, 1.2, 1.8);
    dl.forEach((e, i) => { const r = rays[i]; e.setAttribute('stroke-dashoffset', -t * 70); e.setAttribute('opacity', on * (r.v ? 1 - .55 * E(t, 3.6, 5) : 1)); });
    fl.forEach((e, i) => { e.setAttribute('stroke-dashoffset', t * 60); e.setAttribute('opacity', E(t, 2.6, 3.4) * .9); });
    al.forEach(e => e.setAttribute('opacity', E(t, 3.6, 4.2) * (.55 + .45 * Math.sin(t * 5))));
    fi(lab1, E(t, 1.4, 2.1), 14); fi(lab2, E(t, 3.8, 4.5), 14);
    strip.style.opacity = E(t, 5.8, 6.6); fi(cap, E(t, 6, 6.8), 10);
  };
};

// كاميرا الجهاز
SC['S05-23'] = (root, c) => {
  const card = mk('<div class="card" style="left:360px;top:130px;width:1200px;height:820px"></div>', root);
  const im = mk(`<img src="${c.media.vasco_camera.url}" style="position:absolute;left:-40px;top:-30px;width:1280px;height:880px;object-fit:cover">`, card);
  const s = svgRoot(1200, 820, card);
  sv(`<g stroke="#38bdf8" stroke-width="8" fill="none" stroke-linecap="round"><path d="M40 110V40h70"/><path d="M1090 40h70v70"/><path d="M40 710v70h70"/><path d="M1160 710v70h-70"/></g>
    <circle cx="90" cy="86" r="11" fill="#ef4444" class="rec"/><text x="116" y="96" font-family="Noto Sans" font-weight="700" font-size="30" fill="#fff">NIR CAM</text>`, s);
  const scan = sv('<rect x="30" width="1140" height="6" rx="3" fill="#38bdf8" opacity=".85"/>', s).firstElementChild; const rec = s.querySelector('.rec');
  const chipEsp = mk('<div class="abs" style="left:70px;top:420px;width:250px"></div>', root); chip(chipEsp, 'ESP', 'المعالج');
  const arr = svgRoot(1920, 1080, root); const ln = sv('<path d="M320 470 H360" stroke="#38bdf8" stroke-width="8" stroke-linecap="round" fill="none" stroke-dasharray="10 12"/>', arr).firstElementChild;
  const chipCam = mk('<div class="abs" style="left:1600px;top:420px;width:260px"></div>', root); chip(chipCam, 'Camera', 'كاميرا NIR');
  return t => {
    card.style.opacity = E(t, 0, .6); card.style.transform = `scale(${lerp(.94, 1, E(t, 0, .8))})`;
    im.style.transform = `scale(${1 + t * .018})`; scan.setAttribute('y', 40 + 740 * ((t * .35) % 1)); rec.setAttribute('opacity', Math.sin(t * 6) > 0 ? 1 : .2);
    fi(chipEsp, E(t, 1, 1.7), 0, -40); ln.setAttribute('stroke-dashoffset', -t * 30); ln.setAttribute('opacity', E(t, 1.5, 2)); fi(chipCam, E(t, 1.6, 2.3), 0, 40);
  };
};

// معالجة الصورة: تباين ← مسارات ← إبراز (الصور تُحسب في render.py من الصورة الخام)
SC['S05-25'] = (root, c) => {
  const m = ['vein_raw', 'vein_contrast', 'vein_ridge', 'vein_overlay'].map(k => c.media[k]);
  const card = mk('<div class="card" style="left:70px;top:120px;width:1140px;height:790px"></div>', root);
  const ims = m.map(x => mk(`<img src="${x.url}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0">`, card));
  const col = rcol(root, 'right:70px;width:560px'); const ch = chip(col, 'AI Analysis', 'معالجة الصور والذكاء الاصطناعي');
  const steps = ['تحسين التباين', 'تحديد مسارات الأوردة', 'إبراز الأوردة'].map((a, i) => chip(col, '', `${['١', '٢', '٣'][i]}. ${a}`, 'dim'));
  const T = [0, 1.3, 3.1, 4.9, 7.1];
  // عقد شبكة عصبية زخرفية
  const net = svgRoot(520, 160, col); net.style.position = 'relative'; const nodes = [3, 4, 4, 2].map((n, l) => Array.from({ length: n }, (_, i) => [40 + l * 150, 80 + (i - (n - 1) / 2) * 34]));
  let nm = ''; for (let l = 0; l < 3; l++) nodes[l].forEach(a => nodes[l + 1].forEach(b => nm += `<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="#38bdf8" stroke-width="1.5" opacity=".35"/>`));
  nodes.flat().forEach(n => nm += `<circle cx="${n[0]}" cy="${n[1]}" r="8" fill="#38bdf8"/>`); const ng = sv(nm, net); const nc = [...ng.querySelectorAll('circle')];
  return t => {
    fi(ch, E(t, .2, .8), 20, 40);
    let st = 0; for (let i = 0; i < 4; i++) if (t >= T[i]) st = i;
    ims.forEach((im, i) => im.style.opacity = i === st ? 1 : (i === st - 1 ? 1 - E(t, T[st], T[st] + .5) : 0));
    ims[st].style.opacity = E(t, T[st], T[st] + (st ? .6 : .01));
    steps.forEach((e, i) => { const a = t >= T[i + 1]; e.classList.toggle('dim', !(a && st >= i + 1 && (st === i + 1 || st > i + 1))); fi(e, E(t, T[i + 1] - .1, T[i + 1] + .5) * .6 + .4, 14, 30); });
    nc.forEach((n, i) => n.setAttribute('opacity', .35 + .65 * Math.max(0, Math.sin(t * 4 - i * .7))));
    card.style.transform = `scale(${1 + t * .004})`;
  };
};

// خريطة الأوردة على شاشة الجهاز في ثوان، بلا حاسوب
SC['S05-26'] = (root, c) => {
  const card = mk('<div class="card" style="left:90px;top:150px;width:1060px;height:780px;border-color:#38bdf8"></div>', root);
  const im = mk(`<img src="${c.media.vasco_screen.url}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">`, card);
  const col = rcol(root, 'right:80px;width:600px;align-items:center;gap:40px');
  const ring = mk('<div style="position:relative;width:330px;height:330px"></div>', col); const rs = svgRoot(330, 330, ring);
  const arc = sv('<circle cx="165" cy="165" r="140" fill="none" stroke="rgba(255,255,255,.15)" stroke-width="22"/><circle cx="165" cy="165" r="140" fill="none" stroke="#38bdf8" stroke-width="22" stroke-linecap="round" stroke-dasharray="880" stroke-dashoffset="880" transform="rotate(-90 165 165)"/>', rs).children[1];
  const num = mk('<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;font:800 96px \'Noto Sans\'">0.0<span style="font:500 34px \'Noto Kufi Arabic\';color:#cbd5e1">ثانية</span></div>', ring);
  const range = chip(col, '', '١–٣ ثوانٍ', ''); range.style.textAlign = 'center';
  const lap = mk('<div style="display:flex;align-items:center;gap:26px;direction:rtl"></div>', col);
  const li = svgRoot(150, 120, lap); li.style.position = 'relative';
  const slash = sv('<rect x="25" y="14" width="100" height="66" rx="8" fill="none" stroke="#e2e8f0" stroke-width="7"/><path d="M8 96h134" stroke="#e2e8f0" stroke-width="9" stroke-linecap="round"/><path d="M14 112 L136 6" stroke="#ef4444" stroke-width="10" stroke-linecap="round" stroke-dasharray="170" stroke-dashoffset="170"/>', li).lastElementChild;
  const lt = mk('<div style="font:700 50px \'Noto Kufi Arabic\'">بلا حاسوب</div>', lap);
  return t => {
    card.style.opacity = E(t, 0, .6); im.style.transform = `scale(${1 + t * .012})`;
    const p = seg(t, 1.2, 4.2); arc.setAttribute('stroke-dashoffset', 880 * (1 - eio(p))); num.firstChild.nodeValue = (3 * eio(p)).toFixed(1);
    fi(ring, E(t, 1, 1.6), 20, 40); fi(range, E(t, 4.4, 5), 14, 40);
    fi(lap, E(t, 5.6, 6.3), 0, 40); slash.setAttribute('stroke-dashoffset', 170 * (1 - E(t, 6.2, 7.2)));
  };
};


// عرض حي توضيحي (عند غياب الفيديو الحقيقي): الجهاز يمسح الذراع فتظهر الأوردة تحته وعلى شاشته
const VEINS = ['M60 210 C 260 190, 420 150, 640 160 S 1000 120, 1180 90', 'M300 196 C 380 140, 430 100, 520 60', 'M640 160 C 720 200, 820 250, 980 260 S 1120 250, 1180 270',
  'M820 140 C 880 100, 940 70, 1040 40', 'M150 205 C 230 240, 300 280, 420 300', 'M980 260 C 1030 300, 1080 320, 1180 330'];
function vascoIllu(root, mode) {
  const AX = 90, AY = 520, AW = 1180, AH = 400;
  const s = svgRoot(1920, 1080, root);
  const vp = (st, w, op, extra = '') => VEINS.map(d => `<path d="${d}" fill="none" stroke="${st}" stroke-width="${w}" stroke-linecap="round" opacity="${op}" ${extra}/>`).join('');
  sv(`<defs><linearGradient id="arm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f1c9a5"/><stop offset=".55" stop-color="#dba07c"/><stop offset="1" stop-color="#b9785a"/></linearGradient>
    <radialGradient id="nir"><stop offset="0" stop-color="#a78bfa" stop-opacity=".75"/><stop offset=".6" stop-color="#7c3aed" stop-opacity=".25"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>
    <clipPath id="lens"><circle id="lensC" cx="0" cy="0" r="170"/></clipPath><filter id="gl"><feGaussianBlur stdDeviation="6"/></filter></defs>
    <g transform="translate(${AX},${AY})"><rect width="${AW}" height="${AH}" rx="200" fill="url(#arm)"/>${vp('#7a4a5a', 16, .18)}
    <g clip-path="url(#lens)"><ellipse id="glowE" cx="0" cy="0" rx="230" ry="190" fill="url(#nir)"/>${vp('#38bdf8', 22, .5, 'filter="url(#gl)"')}${vp('#7dd3fc', 11, 1)}</g></g>`, s);
  const lensC = s.querySelector('#lensC'), glowE = s.querySelector('#glowE');
  const dev = mk(`<div class="abs" style="width:300px;height:250px;z-index:5"><div style="position:absolute;inset:0;border-radius:44px;background:linear-gradient(160deg,#f8fafc,#cbd5e1);box-shadow:0 40px 70px rgba(0,0,0,.55)"></div>
    <div style="position:absolute;left:24px;top:22px;right:24px;height:130px;border-radius:24px;background:#0b1530;border:5px solid #1e3a8a;overflow:hidden"><svg viewBox="0 0 1180 400" style="width:100%;height:100%" preserveAspectRatio="xMidYMid slice">${vp('#38bdf8', 26, 1)}</svg></div>
    <div style="position:absolute;left:90px;bottom:-26px;width:120px;height:44px;border-radius:0 0 30px 30px;background:#1e293b;box-shadow:0 18px 40px rgba(167,139,250,.9)"></div>
    <div style="position:absolute;left:0;right:0;bottom:44px;text-align:center;font:800 30px 'Noto Sans';color:#1e3a8a">Vasco Bot</div></div>`, root);
  // شاشة كبيرة تعرض الخريطة
  const scr = mk(`<div class="card" style="left:1330px;top:250px;width:520px;height:420px;background:#0b1530;border-color:#38bdf8"></div>`, root);
  const ss = svgRoot(520, 420, scr); const map = sv(`<g transform="translate(-20,40) scale(.47)">${vp('#38bdf8', 30, .45, 'filter="url(#gl)"')}${vp('#bae6fd', 13, 1)}</g>`, ss);
  const wipe = mk('<div style="position:absolute;inset:0;background:#0b1530"></div>', scr);
  const lab = mk('<div class="tag" style="left:1330px;top:180px;font-size:32px;border-color:#38bdf8;background:rgba(10,16,32,.75)">شاشة الجهاز</div>', root);
  const vf = mk('<div class="abs" style="left:1330px;top:700px;width:520px;display:flex;align-items:center;justify-content:center;gap:16px;direction:rtl;font:700 40px \'Noto Kufi Arabic\';color:#bbf7d0"><span style="color:#22c55e;font-size:52px">✓</span>الأوردة ظاهرة</div>', root);
  const cap = mk('<div class="abs" style="left:110px;top:950px;font:600 32px \'Noto Kufi Arabic\';color:#cbd5e1;direction:rtl">أوردة لا تراها العين… يكشفها الجهاز</div>', root);
  return t => {
    let u; if (mode === 'a') u = clamp(.05 + .9 * EIO(t, .6, 7.2)); else u = .5 + .06 * Math.sin(t * .8);
    const cx = 80 + u * (AW - 160), cy = 210; lensC.setAttribute('cx', cx); lensC.setAttribute('cy', cy); glowE.setAttribute('cx', cx); glowE.setAttribute('cy', cy);
    lensC.setAttribute('r', mode === 'a' ? 170 : lerp(170, 420, EIO(t, 1, 3.5)));
    dev.style.left = (AX + cx - 150) + 'px'; dev.style.top = (AY - 300 + Math.sin(t * 2.2) * 6) + 'px'; dev.style.opacity = E(t, 0, .5);
    wipe.style.transform = `translateX(${-520 * (mode === 'a' ? u : 1)}px)`; fi(scr, E(t, .3, .9), 0, 40); fi(lab, E(t, .5, 1.1), 10);
    fi(vf, mode === 'a' ? E(t, 6.6, 7.2) : 0, 14); fi(cap, mode === 'a' ? E(t, 1.2, 1.9) : 0, 14);
  };
}

// العرض الحي (فيديو حقيقي) — مشترك بين S05-30 و S05-31
function liveDemo(key, fileHint, tagText, doneAt) {
  return (root, c) => {
    const m = c.media[key]; const X = 90, Y = 90, W = 1740, H = 900;
    let frame = null, ph = null;
    const card = mk(`<div class="card" style="left:${X}px;top:${Y}px;width:${W}px;height:${H}px;border-color:#38bdf8"></div>`, root);
    if (m && m.kind === 'frames') frame = frameImg(card, m, 'left:0;top:0;width:100%;height:100%;object-fit:cover');
    else { card.remove(); const ill = vascoIllu(root, key.endsWith('_a') ? 'a' : 'b'); const tag = mk(`<div class="tag" style="left:110px;top:110px;font-size:34px;border-color:#38bdf8;background:rgba(10,16,32,.7)">${tagText}</div>`, root);
      let ok = null; if (doneAt) ok = mk('<div class="abs" style="left:1350px;top:700px;display:flex;align-items:center;gap:20px;background:rgba(5,46,22,.88);border:3px solid #22c55e;border-radius:26px;padding:16px 30px;direction:rtl;font:700 44px \'Noto Kufi Arabic\'"><span style="color:#22c55e;font-size:56px">✓</span>تم تحديد الوريد</div>', root);
      return t => { ill(t); fi(tag, E(t, .3, .9), 10); if (ok) fi(ok, E(t, doneAt, doneAt + .6), 20, -30); }; }
    const tag = mk(`<div class="tag" style="right:130px;top:130px;font-size:34px;border-color:#38bdf8;background:rgba(10,16,32,.7)">${tagText}</div>`, root);
    let ok = null; if (doneAt) { ok = mk('<div class="abs" style="left:170px;top:760px;display:flex;align-items:center;gap:20px;background:rgba(5,46,22,.88);border:3px solid #22c55e;border-radius:26px;padding:20px 34px;direction:rtl;font:700 46px \'Noto Kufi Arabic\'"><span style="color:#22c55e;font-size:60px">✓</span>تم تحديد الوريد</div>', root); }
    return async t => { card.style.opacity = E(t, 0, .4); fi(tag, E(t, .3, .9), 10); if (ok) fi(ok, E(t, doneAt, doneAt + .6), 20, -30); if (frame) await frame(t); };
  };
}
SC['S05-30'] = liveDemo('vasco_demo_a', 'vasco_bot_demo.mp4', 'العرض الحي', 0);
SC['S05-31'] = liveDemo('vasco_demo_b', 'vasco_bot_demo.mp4', 'العرض الحي', 5);
