// FlexiDamp — S06-23 … S06-31  (اللون: كهرماني). الإحداثيات بمقاس الصورة flexidamp_labeled.jpg (1402×1122)
const FD = { iw: 1402, ih: 1122, key: 'flexi_photo' };
const FR = {
  all:    [[0, 0, 1402, 1122]],
  motor:  [[480, 145, 350, 190]],
  springs:[[312, 385, 195, 315], [1030, 385, 180, 320]],
  mpuTop: [[878, 238, 160, 105]],
  mpuBot: [[1082, 688, 175, 108]],
  nano:   [[412, 598, 192, 190]],
  servo:  [[130, 345, 205, 375]],
};
const AMB = '#fbbf24';

SC['S06-23'] = (root, c) => photoSpot(root, c, { ...FD, list: false,
  steps: [{ at: 0, rects: FR.all, en: 'FlexiDamp', ar: 'نظام تكيّفي لعزل الاهتزازات' }],
  extra: (cam, card, r, col) => { const tags = ['نوابض', 'مطاط', 'تحكم إلكتروني'].map((x, i) => mk(`<div class="tag" style="font-size:34px;border-color:${AMB}">${x}</div>`, col));
    col.style.gap = '16px'; return t => tags.forEach((e, i) => fi(e, E(t, 2.2 + i * .5, 2.9 + i * .5), 18, 40)); } });

SC['S06-26'] = (root, c) => photoSpot(root, c, { ...FD, list: false,
  steps: [{ at: .4, rects: FR.motor, en: 'DC Motor', ar: 'يولّد الاهتزاز كمحرك السيارة' },
          { at: 3.6, rects: FR.springs, en: 'Springs', ar: 'نوابض تحمل المنصة فوق القاعدة' }] });

SC['S06-27'] = (root, c) => photoSpot(root, c, { ...FD, list: false,
  steps: [{ at: .4, rects: FR.mpuTop, en: 'MPU6050', ar: 'مستشعر على المنصة العلوية' },
          { at: 2.9, rects: FR.mpuBot, en: 'MPU6050', ar: 'مستشعر على القاعدة' },
          { at: 5.4, rects: [...FR.mpuTop, ...FR.mpuBot], en: 'MPU6050 × 2', ar: 'يقيسان الاهتزاز لحظة بلحظة' }],
  extra: (cam, card, r) => { const a = wave(r, { x: 1380, y: 700, w: 470, h: 150, color: AMB, label: 'المنصة' }), b = wave(r, { x: 1380, y: 870, w: 470, h: 150, color: '#22d3ee', label: 'القاعدة' });
    return t => { a.set(t, 1, 2.2, E(t, .8, 1.4)); b.set(t, .8, 2.2, E(t, 3.3, 3.9)); }; } });

SC['S06-28'] = (root, c) => photoSpot(root, c, { ...FD, list: false,
  steps: [{ at: .4, rects: FR.nano, en: 'Arduino Nano', ar: 'وحدة التحكم' },
          { at: 3.4, rects: [...FR.nano, ...FR.mpuTop, ...FR.mpuBot], en: 'مقارنة القراءتين', ar: 'كم يعبر من الاهتزاز إلى القاعدة؟' }],
  extra: (cam, card, r) => {
    const s = svgRoot(FD.iw, FD.ih, cam); const mkp = (d, col) => sv(`<path d="${d}" fill="none" stroke="${col}" stroke-width="9" stroke-linecap="round" stroke-dasharray="22 20" opacity="0"/>`, s).firstElementChild;
    const p1 = mkp('M960 340 C 960 480, 700 520, 560 598', AMB), p2 = mkp('M1170 690 C 1100 640, 800 600, 600 650', '#22d3ee');
    const a = wave(r, { x: 1380, y: 700, w: 470, h: 150, color: AMB, label: 'المنصة' }), b = wave(r, { x: 1380, y: 870, w: 470, h: 150, color: '#22d3ee', label: 'القاعدة' });
    return t => { [p1, p2].forEach(p => { p.setAttribute('stroke-dashoffset', -t * 70); p.setAttribute('opacity', E(t, 3.4, 4.2)); });
      const e = E(t, 4.4, 5.2); a.set(t, 1, 2.2, e); b.set(t, .35, 2.2, e); }; } });

SC['S06-29'] = (root, c) => photoSpot(root, c, { ...FD, list: false,
  steps: [{ at: .4, rects: FR.servo, en: 'Servo Motor', ar: 'يحرك ذراعًا تعدّل التثبيت' }],
  extra: (cam, card, r, col) => {
    const s = svgRoot(FD.iw, FD.ih, cam);
    const arc = sv('<path d="M120 470 A 120 120 0 0 0 190 600" fill="none" stroke="#fbbf24" stroke-width="10" stroke-linecap="round" stroke-dasharray="220" stroke-dashoffset="220"/><path d="M190 600 l-8 -28 m8 28 l28 -8" stroke="#fbbf24" stroke-width="10" stroke-linecap="round" fill="none" opacity="0"/>', s);
    const a0 = arc.children[0], a1 = arc.children[1];
    const meter = mk(`<div style="margin-top:34px;direction:rtl"><div style="font:600 32px 'Noto Kufi Arabic';color:#e2e8f0;margin-bottom:12px">ما ينتقل إلى الهيكل</div><div style="height:30px;border-radius:15px;background:rgba(255,255,255,.12);overflow:hidden"><div class="mb" style="height:100%;width:100%;border-radius:15px;background:linear-gradient(90deg,#22c55e,#fbbf24)"></div></div></div>`, col);
    const mb = meter.querySelector('.mb');
    return t => { a0.setAttribute('stroke-dashoffset', 220 * (1 - E(t, 1.8, 3))); a1.setAttribute('opacity', E(t, 2.8, 3.2));
      fi(meter, E(t, 3.6, 4.2), 14, 30); mb.style.width = lerp(100, 42, EIO(t, 4.6, 7.2)) + '%'; }; } });

// قبل / بعد: فيديو حقيقي + رسم بياني
SC['S06-30'] = (root, c) => {
  const m = c.media.flexi_demo, g = c.media.flexi_graph;
  const card = mk('<div class="card" style="left:70px;top:150px;width:960px;height:720px;border-color:#fbbf24"></div>', root);
  let frame = null; if (m && m.kind === 'frames') frame = frameImg(card, m, 'left:0;top:0;width:100%;height:100%;object-fit:cover');
  let shake = null; if (!frame) { const ph = c.media.flexi_photo; const im = mk(`<img src="${ph.url}" style="position:absolute;left:-60px;top:-40px;width:1080px;height:864px;object-fit:cover">`, card);
    shake = t => { const a = t < 3.6 ? 1 : lerp(1, .18, EIO(t, 3.6, 4.6)); im.style.transform = `translate(${(Math.sin(t * 47) * 7 + Math.sin(t * 31) * 4) * a}px,${(Math.sin(t * 53) * 9) * a}px)`; }; }
  const gp = mk('<div class="abs" style="left:1080px;top:150px;width:770px;height:720px;border-radius:30px;border:2px solid rgba(255,255,255,.16);background:rgba(255,255,255,.04)"></div>', root);
  let wv = null, lb = null, la = null;
  if (g && g.real) mk(`<img src="${g.url}" style="position:absolute;inset:14px;width:calc(100% - 28px);height:calc(100% - 28px);object-fit:contain;border-radius:18px">`, gp);
  else { wv = wave(root, { x: 1110, y: 360, w: 710, h: 330, color: '#ef4444', label: '' });
    lb = mk('<div class="abs" style="left:1110px;top:200px;width:710px;text-align:center;font:800 70px \'Noto Kufi Arabic\'"></div>', root); }
  const tg = mk('<div class="tag" style="left:110px;top:190px;font-size:38px;border-color:#fbbf24;background:rgba(10,16,32,.75)">قبل ← بعد</div>', root);
  return async t => {
    card.style.opacity = E(t, 0, .4); fi(gp, E(t, .1, .6), 10); fi(tg, E(t, .3, .8), 10);
    if (wv) { const before = t < 3.6, e = E(t, .6, 1.2);
      lb.textContent = before ? 'قبل تشغيل النظام' : 'بعد تشغيل النظام'; lb.style.color = before ? '#ef4444' : '#22c55e'; fi(lb, e, 10);
      wv.set(t, before ? 1 : lerp(1, .26, EIO(t, 3.6, 4.6)), 2.4, e); wv.box.querySelector('path').setAttribute('stroke', before ? '#ef4444' : '#22c55e'); }
    if (shake) shake(t);
    if (frame) await frame(t); };
};

// يستشعر ← يحلل ← يعدّل
SC['S06-31'] = (root, c) => photoSpot(root, c, { ...FD, list: true,
  steps: [{ at: .4, rects: [...FR.mpuTop, ...FR.mpuBot], en: 'يستشعر', ar: 'مستشعران يقيسان الاهتزاز' },
          { at: 2.9, rects: FR.nano, en: 'يحلل', ar: 'وحدة التحكم تقارن القراءتين' },
          { at: 5.4, rects: FR.servo, en: 'يعدّل', ar: 'السيرفو يعدّل التثبيت' }] });
