// Solar-Guard — S07-22 … S07-29 (اللون: أخضر) + مونتاج الختام S08-36
const GRN = '#34d399';
const rcolSolar = (root, extra = '') => rcol(root, 'right:60px;width:420px;' + extra);

// فيديو حقيقي بدل الرسم التوضيحي (إن وُجد)
function videoSlot(c, root, key, fallback, chipsFn) {
  const m = c.media[key];
  if (m && m.kind === 'frames') { const card = mk('<div class="card" style="left:90px;top:90px;width:1740px;height:900px;border-color:#34d399"></div>', root);
    const fr = frameImg(card, m, 'left:0;top:0;width:100%;height:100%;object-fit:cover'); const up = chipsFn ? chipsFn(root) : null;
    return async t => { card.style.opacity = E(t, 0, .4); if (up) up(t); await fr(t); }; }
  return fallback;
}

// تقديم Solar-Guard
SC['S07-22'] = (root, c) => {
  const real = c.media.solar_01 && c.media.solar_01.real;
  let upd;
  if (real) { const card = mk('<div class="card" style="left:90px;top:120px;width:1160px;height:800px"></div>', root);
    mk(`<img src="${c.media.solar_01.url}" style="position:absolute;inset:-40px;width:calc(100% + 80px);height:calc(100% + 80px);object-fit:cover;filter:blur(28px) brightness(.55)">`, card); const im = mk(`<img src="${c.media.solar_01.url}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain">`, card); upd = t => { im.style.transform = `scale(${1 + t * .015})`; card.style.opacity = E(t, 0, .6); }; }
  else { const R = solarRig(root, { x: 120, y: 330, w: 960, h: 520 }); R.setDust(0); upd = t => { R.setCar(.5 + .45 * Math.sin(t * .9 - 1)); R.setBelt(t); R.vis('panel', E(t, 0, .6)); R.vis('rails', E(t, .5, 1.1)); R.vis('belt', E(t, .8, 1.4)); R.vis('car', E(t, 1.2, 1.8)); }; }
  const col = rcolSolar(root, 'right:80px;width:560px;align-items:center;text-align:center');
  const a = mk('<div class="title" style="font-size:84px;white-space:nowrap">Solar-Guard</div>', col), b = mk('<div class="arbig" style="font-size:46px">تنظيف آلي ذكي للألواح الشمسية</div>', col);
  const tg = ['عند الحاجة فقط', 'دون تدخل بشري'].map(x => mk(`<div class="tag" style="font-size:32px;border-color:${GRN}">${x}</div>`, col));
  return t => { upd(t); fi(a, E(t, 2, 2.8), 30); fi(b, E(t, 3.2, 4), 30); tg.forEach((e, i) => fi(e, E(t, 4.6 + i * .5, 5.3 + i * .5), 18)); };
};

// مستشعر التيار: الإنتاج ينخفض مع الغبار ← بدء التنظيف
SC['S07-23'] = (root, c) => {
  const R = solarRig(root, { x: 80, y: 560, w: 640, h: 340, cols: 8, rows: 4 }); R.vis('belt', 0);
  const gx = 800, gy = 170, gw = 1040, gh = 700;
  const pan = mk(`<div class="abs" style="left:${gx}px;top:${gy}px;width:${gw}px;height:${gh}px;border-radius:30px;border:2px solid rgba(255,255,255,.16);background:rgba(255,255,255,.04)"></div>`, root);
  const real = c.media.solar_current && c.media.solar_current.real;
  const cs = mk('<div class="chip" style="position:absolute;left:80px;top:190px;width:640px"><div class="en" style="font-size:46px">Current Sensor</div><div class="ar" style="font-size:32px">يراقب إنتاج اللوح لحظة بلحظة</div></div>', root);
  let upd = () => {};
  if (real) { mk(`<img src="${c.media.solar_current.url}" style="position:absolute;left:${gx + 14}px;top:${gy + 14}px;width:${gw - 28}px;height:${gh - 28}px;object-fit:contain">`, root); }
  else { const s = svgRoot(1920, 1080, root); const x0 = gx + 90, x1 = gx + gw - 50, y0 = gy + 70, y1 = gy + gh - 90, thrY = y0 + (y1 - y0) * .42;
    sv(`<path d="M${x0} ${y0 - 20}V${y1}H${x1}" fill="none" stroke="#94a3b8" stroke-width="4"/><line x1="${x0}" y1="${thrY}" x2="${x1}" y2="${thrY}" stroke="#ef4444" stroke-width="3" stroke-dasharray="12 10"/>`, s);
    mk(`<div class="abs" style="left:${gx + 100}px;top:${thrY - 46}px;font:600 28px 'Noto Kufi Arabic';color:#fca5a5;direction:rtl">حد التنظيف</div>`, root);
    mk(`<div class="abs" style="left:${gx + 100}px;top:${gy + 14}px;font:600 30px 'Noto Kufi Arabic';color:#e2e8f0;direction:rtl">تيار اللوح ←</div>`, root);
    const ln = sv('<path fill="none" stroke="#34d399" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>', s).firstElementChild;
    const dot = sv('<circle r="13" fill="#fff" stroke="#34d399" stroke-width="5"/>', s).firstElementChild;
    const flag = mk('<div class="abs" style="display:flex;gap:14px;align-items:center;background:rgba(5,46,22,.9);border:3px solid #22c55e;border-radius:22px;padding:14px 28px;font:700 40px \'Noto Kufi Arabic\';direction:rtl">▶ بدء التنظيف</div>', root);
    const cur = u => { const down = 1 - .62 * EIO(u, 0, .6); const rec = EIO(u, .78, .95); return clamp(down + (1 - down) * rec * .97, 0, 1); }; // u: 0..1 على المحور الزمني
    upd = t => { const u = clamp((t - .6) / 7.6), N = 90; let d = ''; for (let i = 0; i <= N * u; i++) { const k = i / N, v = cur(k); d += (i ? 'L' : 'M') + (x0 + k * (x1 - x0)).toFixed(1) + ' ' + (y1 - 40 - v * (y1 - y0 - 30)).toFixed(1); }
      ln.setAttribute('d', d || `M${x0} ${y1}`); const vv = cur(u); dot.setAttribute('cx', x0 + u * (x1 - x0)); dot.setAttribute('cy', y1 - 40 - vv * (y1 - y0 - 30));
      const tcross = .6 + .6 * 7.6 * .75; const fp = E(t, tcross, tcross + .5) * (1 - E(t, tcross + 2.2, tcross + 2.6)); fi(flag, fp, 10); flag.style.left = (x0 + .75 * (x1 - x0) - 160) + 'px'; flag.style.top = (thrY - 140) + 'px'; }; }
  return t => { fi(cs, E(t, .2, .8), 16); const dustK = EIO(t, .8, 5.2) , cleanT = 5.4; R.setDust(dustK, t > cleanT ? R.carX(EIO(t, cleanT, cleanT + 2.2)) : null);
    R.setCar(t > cleanT ? EIO(t, cleanT, cleanT + 2.2) : 0); R.car.style.opacity = E(t, cleanT - .2, cleanT + .2); R.setSpray(t, EIO(t, cleanT, cleanT + 2.2), false); upd(t); };
};

// الهيكل: V-Slot ثم الفرشاة ومواسير الرش
SC['S07-24'] = (root, c) => {
  const R = solarRig(root, { x: 160, y: 360, w: 1020, h: 500 }); R.vis('belt', 0); R.setDust(0.25);
  const col = rcolSolar(root, 'justify-content:flex-start;padding-top:170px');
  const cV = chip(col, 'V-Slot', 'قطاعات ألومنيوم سكة فوق إطار اللوح'), cB = chip(col, '', 'الفرشاة تتحرك على السكة', 'dim'), cS = chip(col, '', 'ومواسير رش المياه معها', 'dim');
  return t => { R.vis('panel', E(t, 0, .6)); R.vis('rails', E(t, 1, 2)); R.vis('limits', 0); R.vis('car', E(t, 4.2, 5)); R.setCar(.15 + .06 * Math.sin(t * 1.5) + .35 * E(t, 4.4, 8));
    R.rails.style.transform = `translateY(${(1 - E(t, 1, 2)) * -50}px)`; fi(cV, E(t, 1.2, 2), 20, 40); fi(cB, E(t, 4.4, 5.2), 20, 40); fi(cS, E(t, 6.2, 7), 20, 40); R.setSpray(t, .15 + .35 * E(t, 4.4, 8), t > 6.4); };
};

// الحركة: سير GT2 وبكرات ومحرك 77 RPM، ذهابًا وإيابًا
SC['S07-25'] = (root, c) => videoSlot(c, root, 'solar_brush', null, r => { const ts = [['GT2', 'سير'], ['DC 77 RPM', 'محرك']].map(([a, b], i) => mk(`<div class="tag" style="left:${150 + i * 300}px;top:120px;font-size:36px;border-color:${GRN};background:rgba(10,16,32,.75)">${a}</div>`, r)); return t => ts.forEach((e, i) => fi(e, E(t, .5 + i * .5, 1.1 + i * .5), 10)); }) ||
  (() => { const R = solarRig(root, { x: 130, y: 360, w: 960, h: 500 }); R.setDust(.2);
    const col = rcolSolar(root, 'justify-content:flex-start;padding-top:190px'); const c1 = chip(col, 'GT2', 'سير ناقل مسنّن'), c2 = chip(col, 'Pulleys', 'بكرات'), c3 = chip(col, 'DC 77 RPM', 'محرك تيار مستمر');
    return t => { const u = pingpong(t, 5); R.setCar(u); R.setBelt(t); R.vis('limits', 1); R.limits.children[0].setAttribute('fill', u < .03 ? '#22c55e' : '#ef4444'); R.limits.children[1].setAttribute('fill', u > .97 ? '#22c55e' : '#ef4444');
      R.motorLab.style.opacity = E(t, 4.5, 5.2); fi(c1, E(t, .6, 1.2), 20, 40); fi(c2, E(t, 3, 3.6), 20, 40); fi(c3, E(t, 4.8, 5.4), 20, 40);}; })();

// الإلكترونيات: ESP32 + L298N + مفاتيح النهاية
SC['S07-26'] = (root, c) => {
  const s = svgRoot(1920, 1080, root);
  const box = (x, y, w, h, col, t1, t2) => `<g class="blk"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="24" fill="rgba(255,255,255,.06)" stroke="${col}" stroke-width="5"/><text x="${x + w / 2}" y="${y + h / 2 - 4}" text-anchor="middle" font-family="Noto Sans" font-weight="800" font-size="54" fill="#fff">${t1}</text><text x="${x + w / 2}" y="${y + h / 2 + 50}" text-anchor="middle" font-family="Noto Kufi Arabic" font-size="32" fill="#cbd5e1">${t2}</text></g>`;
  const B = sv(box(200, 300, 420, 230, '#a78bfa', 'ESP32', 'المتحكم') + box(780, 300, 420, 230, '#fbbf24', 'L298N', 'درايفر المحرك') + box(1360, 300, 360, 230, '#94a3b8', 'DC Motor', 'المحرك'), s);
  const blks = [...B.querySelectorAll('.blk')];
  const W = sv(`<path d="M620 415H780" stroke="${GRN}" stroke-width="8" stroke-dasharray="16 12"/><path d="M1200 415H1360" stroke="${GRN}" stroke-width="8" stroke-dasharray="16 12"/>
    <rect x="260" y="760" width="1380" height="36" rx="10" fill="#94a3b8"/><rect x="${260}" y="${690}" width="60" height="70" rx="10" fill="#ef4444" class="ls"/><rect x="1580" y="690" width="60" height="70" rx="10" fill="#ef4444" class="ls"/>
    <path d="M290 690 V530" stroke="#ef4444" stroke-width="6" stroke-dasharray="10 10"/><path d="M1610 690 C1610 620 410 640 410 530" stroke="#ef4444" stroke-width="6" stroke-dasharray="10 10" fill="none"/>
    <rect x="900" y="740" width="30" height="76" rx="8" fill="#475569" class="cr"/>`, s);
  const wl = [...W.querySelectorAll('path')].slice(0, 2), lw = [...W.querySelectorAll('path')].slice(2), ls = [...W.querySelectorAll('.ls')], cr = W.querySelector('.cr');
  const lab = mk(`<div class="abs" style="left:700px;top:850px;width:520px;text-align:center"></div>`, root); chip(lab, 'Limit Switches', 'تحدد حدود المسار وتحميه');
  const hd = mk(`<div class="abs" style="left:200px;top:130px;font:600 40px 'Noto Kufi Arabic';color:#e2e8f0;direction:rtl">إلكترونيا يدير النظام:</div>`, root);
  return t => { blks.forEach((b, i) => fi(b, E(t, .3 + i * .6, 1 + i * .6), 0, 0)); wl.forEach(w => { w.setAttribute('stroke-dashoffset', -t * 50); w.style.opacity = E(t, 1.6, 2.2); });
    const u = pingpong(t, 3.2) ; cr.setAttribute('x', 320 + u * 1260); const showL = E(t, 3.4, 4.2); ls.forEach(l => l.style.opacity = showL); lw.forEach(l => { l.style.opacity = showL; l.setAttribute('stroke-dashoffset', t * 40); });
    ls[0].setAttribute('fill', u < .03 ? '#22c55e' : '#ef4444'); ls[1].setAttribute('fill', u > .97 ? '#22c55e' : '#ef4444'); cr.style.opacity = showL; fi(lab, E(t, 3.8, 4.5), 16); fi(hd, E(t, 0, .6), 10); };
};

// المضخة عبر ريلاي + رش الماء
SC['S07-27'] = (root, c) => videoSlot(c, root, 'solar_spray', null, r => { const e = mk(`<div class="tag" style="left:150px;top:120px;font-size:36px;border-color:${GRN};background:rgba(10,16,32,.75)">Relay · Water Pump</div>`, r); return t => fi(e, E(t, .4, 1), 10); }) ||
  (() => { const R = solarRig(root, { x: 380, y: 300, w: 980, h: 480 }); R.vis('belt', 0); R.vis('limits', 0); R.setDust(.55);
    const s = svgRoot(1920, 1080, root);
    sv(`<rect x="70" y="760" width="170" height="130" rx="18" fill="#0ea5e9" opacity=".85"/><text x="155" y="840" text-anchor="middle" font-family="Noto Sans" font-weight="700" font-size="30" fill="#fff">Water</text>
      <circle cx="155" cy="560" r="46" fill="#334155" stroke="#38bdf8" stroke-width="6"/><text x="155" y="568" text-anchor="middle" font-family="Noto Sans" font-weight="700" font-size="24" fill="#fff">PUMP</text>
      <rect x="95" y="400" width="120" height="70" rx="12" fill="#0f172a" stroke="#fbbf24" stroke-width="5"/><text x="155" y="445" text-anchor="middle" font-family="Noto Sans" font-weight="700" font-size="26" fill="#fbbf24">RELAY</text>
      <path d="M155 760V606M155 514V470" stroke="#38bdf8" stroke-width="8" stroke-dasharray="12 10" fill="none"/>`, s);
    const col = rcolSolar(root, 'right:60px'); const cc = chip(col, 'Relay · Pump', 'مضخة عبر ريلاي'), cd = chip(col, '', 'الفرشاة تزيل الغبار بسهولة', 'dim');
    return t => { const u = E(t, 1.6, 6.2); R.setCar(u); R.setSpray(t, u, t > 1.4 && t < 6.4); R.setDust(.55, R.carX(u)); R.car.style.opacity = E(t, 1, 1.5); R.panel.style.filter = `brightness(${1 + .25 * E(t, 6, 7)})`;
      fi(cc, E(t, .3, 1), 20, 40); fi(cd, E(t, 3, 3.8), 20, 40); }; })();

// تطبيق الويب
SC['S07-28'] = (root, c) => videoSlot(c, root, 'solar_app', null, r => { const e = mk(`<div class="tag" style="left:150px;top:120px;font-size:36px;border-color:${GRN};background:rgba(10,16,32,.75)">Web App</div>`, r); return t => fi(e, E(t, .4, 1), 10); }) ||
  (() => { const R = solarRig(root, { x: 120, y: 480, w: 760, h: 400, cols: 9, rows: 5 }); R.vis('belt', 0); R.vis('limits', 0); R.setDust(.5);
    const win = mk(`<div class="card" style="left:1000px;top:170px;width:840px;height:700px;background:#0f172a;border-color:#34d399"><div style="height:64px;background:#1e293b;display:flex;align-items:center;gap:10px;padding:0 24px;direction:ltr"><i style="width:16px;height:16px;border-radius:50%;background:#ef4444"></i><i style="width:16px;height:16px;border-radius:50%;background:#fbbf24"></i><i style="width:16px;height:16px;border-radius:50%;background:#22c55e"></i><span style="margin-left:18px;font:600 26px 'Noto Sans';color:#94a3b8">Solar-Guard</span></div>
      <div style="padding:60px;display:flex;flex-direction:column;gap:46px;direction:rtl"><div class="bt b1" style="font:700 52px 'Noto Kufi Arabic';padding:34px;border-radius:26px;background:#064e3b;border:3px solid #34d399;text-align:center">تشغيل الحركة ⇄</div><div class="bt b2" style="font:700 52px 'Noto Kufi Arabic';padding:34px;border-radius:26px;background:#0c4a6e;border:3px solid #38bdf8;text-align:center">رش المياه 💧</div></div></div>`, root);
    const b1 = win.querySelector('.b1'), b2 = win.querySelector('.b2'); const cur = mk('<div class="abs" style="font-size:54px;z-index:9">👆</div>', root);
    return t => { const on1 = t > 2.2 && t < 6, on2 = t > 4 && t < 7; fi(win, E(t, 0, .6), 0, 60); b1.style.background = on1 ? '#059669' : '#064e3b'; b2.style.background = on2 ? '#0284c7' : '#0c4a6e';
      const tgt = t < 3.6 ? [1665, 430] : [1665, 570]; const pos = t < 2 ? [1700, 800] : tgt; cur.style.left = lerp(1700, pos[0], E(t, .8, 2)) + 'px'; cur.style.top = lerp(800, pos[1], E(t, .8, 2)) + 'px'; if (t > 3.4) { cur.style.top = lerp(430, 570, E(t, 3.4, 4)) + 'px'; }
      R.setCar(on1 ? pingpong(t - 2.2, 3.4) : 0); R.car.style.opacity = E(t, .4, 1); R.setSpray(t, on1 ? pingpong(t - 2.2, 3.4) : 0, on2); }; })();

// الختام: قبل (مغبر) وبعد (نظيف)
SC['S07-29'] = (root, c) => {
  const be = c.media.solar_before, af = c.media.solar_after;
  const mkSide = (x, label, m, dust) => { const card = mk(`<div class="card" style="left:${x}px;top:150px;width:860px;height:660px"></div>`, root);
    if (m && m.real) mk(`<img src="${m.url}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">`, card);
    else { const s = svgRoot(860, 660, card); const R = null; let g = '<rect width="860" height="660" fill="#0b1f45"/>'; for (let r = 0; r < 5; r++) for (let q = 0; q < 6; q++) g += `<rect x="${40 + q * 130}" y="${50 + r * 110}" width="120" height="100" rx="6" fill="#1e4e8c"/>`;
      if (dust) for (let i = 0; i < 700; i++) g += `<circle cx="${rng() * 860}" cy="${rng() * 660}" r="${2 + rng() * 6}" fill="#b08d57" opacity=".6"/>`; else g += '<rect width="860" height="660" fill="url(#shine)"/><defs><linearGradient id="shine" x1="0" y1="0" x2="1" y2="1"><stop offset=".4" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset=".6" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'; sv(g, s); }
    const tg = mk(`<div class="tag" style="left:${x + 30}px;top:180px;font-size:38px;background:rgba(10,16,32,.8)">${label}</div>`, root); return [card, tg]; };
  const A = mkSide(80, 'قبل — مغبر', be, true), B = mkSide(980, 'بعد — نظيف', af, false);
  const ttl = mk('<div class="abs" style="left:0;top:850px;width:1920px;text-align:center"><div class="title" style="font-size:96px">Solar-Guard</div></div>', root);
  return t => { A.forEach(e => fi(e, E(t, .2, .9), 0, -50)); B.forEach(e => fi(e, E(t, 1.4, 2.1), 0, 50)); fi(ttl, E(t, 3.4, 4.2), 24); };
};

// مونتاج الختام (موسيقى فقط): كل الصور من shared/montage/
SC['S08-36'] = (root, c) => {
  const items = c.media.montage_list || []; const N = Math.max(items.length, 1), per = c.dur / N;
  const ims = items.map(m => mk(`<img src="${m.url}" style="position:absolute;inset:0;width:1920px;height:1080px;object-fit:cover;opacity:0">`, root));
  if (!ims.length) { const P = [['Vasco Bot', 'أسرار الطب', '#38bdf8', c.media.vasco_device], ['FlexiDamp', 'هندسة الثبات', '#fbbf24', c.media.flexi_photo], ['Solar-Guard', 'سادة الشمس', '#34d399', c.media.solar_01]];
    const cards = P.map(([n, a, col, m], i) => { const el = mk(`<div class="card" style="left:${120 + i * 580}px;top:200px;width:520px;height:520px;border-color:${col};background:#0b1222"></div>`, root);
      if (m && m.url) mk(`<img src="${m.url}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">`, el);
      else { const R = solarRig(el, { x: 30, y: 120, w: 460, h: 280, cols: 6, rows: 3, withBelt: false }); R.setDust(0); }
      mk(`<div style="position:absolute;left:0;right:0;bottom:0;padding:22px;background:linear-gradient(transparent,rgba(5,10,20,.92));text-align:center"><div style="font:800 52px 'Noto Sans';color:#fff">${n}</div><div style="font:600 32px 'Noto Kufi Arabic';color:${col}">${a}</div></div>`, el); return el; });
    const q = mk('<div class="abs" style="left:0;top:790px;width:1920px;text-align:center;direction:rtl;font:700 60px \'Noto Kufi Arabic\';color:#fde68a;text-shadow:0 0 30px rgba(250,204,21,.45)">من أجداد صنعوا الحضارة… إلى أحفاد يصنعون المستقبل</div>', root);
    return t => { cards.forEach((e, i) => { fi(e, E(t, .3 + i * .9, 1.2 + i * .9), 60); e.style.transform += ` scale(${1 + .03 * seg(t, 0, 10)})`; }); fi(q, E(t, 4.2, 5.4), 30); }; }
  const vg = mk('<div class="abs" style="inset:0;background:radial-gradient(ellipse at center,transparent 55%,rgba(0,0,0,.55))"></div>', root);
  return t => ims.forEach((im, i) => { const a = i * per, p = (t - a) / (per + .5); const vis = E(t, a, a + .6) * (1 - E(t, a + per, a + per + .6)); im.style.opacity = i === 0 ? Math.min(1, E(t, 0, .6)) * (1 - E(t, per, per + .6)) : vis;
    const z = 1 + .08 * clamp(p, 0, 1); im.style.transform = `scale(${z}) translate(${(i % 2 ? -1 : 1) * clamp(p, 0, 1) * 18}px,0)`; });
};
