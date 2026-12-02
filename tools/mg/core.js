// نواة الموشن جرافيك: دوال مساعدة + إطار التحميل/التقدم + قوالب مشتركة.
// كل مشهد = دالة (root, ctx) => update(t)  وتُسجَّل في SC['S05-20'] …
const NS = 'http://www.w3.org/2000/svg';
const PI2 = Math.PI * 2;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const eout = t => 1 - Math.pow(1 - t, 3);
const eio = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const seg = (t, a, b) => clamp((t - a) / (b - a));
const E = (t, a, b) => eout(seg(t, a, b));          // دخول ناعم a→b
const EIO = (t, a, b) => eio(seg(t, a, b));
const rng = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(7);
const SC = {};

function mk(html, parent) { const d = document.createElement('div'); d.innerHTML = html.trim(); const e = d.firstElementChild; if (parent) parent.appendChild(e); return e; }
function sv(markup, parent) { const g = document.createElementNS(NS, 'g'); g.innerHTML = markup; parent.appendChild(g); return g; }
function svgRoot(w, h, parent, css = '') { const s = document.createElementNS(NS, 'svg'); s.setAttribute('width', w); s.setAttribute('height', h); s.setAttribute('viewBox', `0 0 ${w} ${h}`); s.style.cssText = 'position:absolute;left:0;top:0;' + css; parent.appendChild(s); return s; }
function fi(el, p, dy = 26, dx = 0) { el.style.opacity = p; el.style.transform = `translate(${dx * (1 - p)}px,${dy * (1 - p)}px)`; }
function chip(parent, en, ar, cls = '') { const rtl = /[\u0600-\u06FF]/.test(en || '') ? ' style="direction:rtl;text-align:right"' : ''; return mk(`<div class="chip ${cls}">${en ? `<div class="en"${rtl}>${en}</div>` : ''}${ar ? `<div class="ar">${ar}</div>` : ''}</div>`, parent); }
function rcol(root, extra = '') { return mk(`<div class="rcol" style="${extra}"></div>`, root); }
function placeholder(root, x, y, w, h, title, file, note = '') {
  return mk(`<div class="ph" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px"><b>${title}</b><code>${file}</code><span>${note}</span></div>`, root);
}
function realMedia(ctx, key) { return ctx.media[key] && ctx.media[key].real; }

// ---------- موجة اهتزاز ----------
function wave(parent, { x, y, w, h, color, label }) {
  const box = mk(`<div class="wbox" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px"><svg width="${w}" height="${h}"><path fill="none" stroke="${color}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg><div class="wlab">${label}</div></div>`, parent);
  const p = box.querySelector('path');
  return { box, set(t, amp, f = 2.2, op = 1) {
    let d = ''; for (let px = 0; px <= w; px += 6) { const u = px / w;
      const yy = h / 2 + 14 - amp * h * .33 * (Math.sin(PI2 * (f * u - t * 1.8)) + .35 * Math.sin(PI2 * (3.1 * f * u - t * 2.9))) / 1.35;
      d += (px ? 'L' : 'M') + px + ' ' + yy.toFixed(1); }
    p.setAttribute('d', d); box.style.opacity = op; } };
}

// ---------- فيديو/صورة حيّة من مجلد إطارات ----------
function frameImg(parent, m, css) {
  const im = mk(`<img style="position:absolute;${css}">`, parent);
  return async t => { const i = Math.min(m.n - 1, Math.floor(t * m.fps)); const src = m.dir + String(i + 1).padStart(5, '0') + '.jpg';
    if (im.dataset.s !== src) { im.dataset.s = src; im.src = src; try { await im.decode(); } catch (e) {} } };
}

// ---------- لوحة صورة مع تكبير وإبراز (Spotlight) ----------
// o: {key, iw, ih, steps:[{at, rects:[[x,y,w,h]], en, ar}], list:true|false, extra(cam,card,root)->fn(t)}
function photoSpot(root, ctx, o) {
  const m = ctx.media[o.key], iw = o.iw, ih = o.ih;
  const CX = 60, CY = 70, CW = 1180, CH = 940, b = Math.min(CW / iw, CH / ih);
  const card = mk(`<div class="card" style="left:${CX}px;top:${CY}px;width:${CW}px;height:${CH}px"></div>`, root);
  const cam = mk(`<div class="cam" style="width:${iw}px;height:${ih}px"><img src="${m.url}" width="${iw}" height="${ih}"></div>`, card);
  const ov = svgRoot(iw, ih, cam);
  const holes = [], outs = [];
  let defs = '', body = '';
  o.steps.forEach((s, i) => s.rects.forEach((r, j) => {
    defs += `<rect id="h${i}_${j}" x="${r[0]}" y="${r[1]}" width="${r[2]}" height="${r[3]}" rx="16" fill="#000" fill-opacity="0"/>`;
    body += `<rect id="o${i}_${j}" x="${r[0]}" y="${r[1]}" width="${r[2]}" height="${r[3]}" rx="16" fill="none" stroke="var(--acc)" stroke-width="7" opacity="0"/>`; }));
  const g = sv(`<defs><mask id="mk"><rect width="${iw}" height="${ih}" fill="#fff"/>${defs}</mask></defs><rect id="dim" width="${iw}" height="${ih}" fill="#040a16" opacity="0" mask="url(#mk)"/>${body}`, ov);
  const q = id => g.querySelector('#' + id);
  const dim = q('dim');
  // كاميرا
  const frames = o.steps.map(s => { const xs = s.rects.map(r => r[0]), ys = s.rects.map(r => r[1]), xe = s.rects.map(r => r[0] + r[2]), ye = s.rects.map(r => r[1] + r[3]);
    const x0 = Math.min(...xs), y0 = Math.min(...ys), x1 = Math.max(...xe), y1 = Math.max(...ye), full = (x1 - x0) > iw * .9;
    const pw = (x1 - x0) * 1.55, ph = (y1 - y0) * 1.55; const sc = full ? b : clamp(Math.min(CW / pw, CH / ph), b, b * 3.2);
    return { s: sc, cx: full ? iw / 2 : (x0 + x1) / 2, cy: full ? ih / 2 : (y0 + y1) / 2 }; });
  const place = (s, cx, cy) => { let tx = CW / 2 - s * cx, ty = CH / 2 - s * cy;
    tx = s * iw <= CW ? (CW - s * iw) / 2 : clamp(tx, CW - s * iw, 0); ty = s * ih <= CH ? (CH - s * ih) / 2 : clamp(ty, CH - s * ih, 0); return [tx, ty]; };
  // التسميات
  const col = rcol(root, o.list ? 'gap:30px' : 'justify-content:center');
  const stack = o.list ? col : mk(`<div style="position:relative;height:420px"></div>`, col);
  const labs = o.steps.map((s, i) => { const c = chip(stack, s.en, s.ar, o.list ? 'dim' : ''); if (!o.list) c.style.cssText = 'position:absolute;left:0;right:0;top:40px'; return c; });
  const extra = o.extra ? o.extra(cam, card, root, col) : null;
  const at = o.steps.map(s => s.at);
  return async t => {
    let i = 0; at.forEach((a, k) => { if (t >= a - .3) i = k; });
    const prev = i ? frames[i - 1] : { s: b, cx: iw / 2, cy: ih / 2 }, cur = frames[i];
    const p = EIO(t, at[i] - .3, at[i] + .9);
    const s = lerp(prev.s, cur.s, p), cx = lerp(prev.cx, cur.cx, p), cy = lerp(prev.cy, cur.cy, p);
    const [tx, ty] = place(s, cx, cy); cam.style.transform = `translate(${tx}px,${ty}px) scale(${s})`;
    let anyDim = 0;
    o.steps.forEach((st, k) => { const end = o.steps[k + 1] ? o.steps[k + 1].at : 1e9;
      const a = E(t, st.at, st.at + .5) * (1 - E(t, end - .2, end + .2)) * (k === o.steps.length - 1 ? 1 : 1);
      const fullStep = st.rects.length === 1 && st.rects[0][2] > iw * .9;
      st.rects.forEach((r, j) => { q(`h${k}_${j}`).setAttribute('fill-opacity', a); q(`o${k}_${j}`).setAttribute('opacity', fullStep ? 0 : a); });
      if (!fullStep) anyDim = Math.max(anyDim, a);
      if (o.list) { labs[k].classList.toggle('dim', a < .5); fi(labs[k], .45 + .55 * E(t, st.at - .2, st.at + .4), 18, 30); }
      else { const lp = E(t, st.at, st.at + .5) * (1 - E(t, end - .35, end)); fi(labs[k], lp, 24, 40); } });
    dim.setAttribute('opacity', .74 * anyDim);
    if (extra) await extra(t);
  };
}

// ---------- مكتبة الألواح الشمسية (رسم توضيحي) ----------
function solarRig(root, { x = 140, y = 250, w = 1200, h = 600, cols = 12, rows = 6, withBelt = true } = {}) {
  const s = svgRoot(1920, 1080, root); const R = {};
  const cell = (w - 40) / cols, rh = (h - 40) / rows;
  let cells = ''; for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) cells += `<rect x="${x + 20 + c * cell + 3}" y="${y + 20 + r * rh + 3}" width="${cell - 6}" height="${rh - 6}" rx="5" fill="url(#cellg)"/>`;
  R.panel = sv(`<defs><linearGradient id="cellg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1e4e8c"/><stop offset="1" stop-color="#0f2f63"/></linearGradient>
    <linearGradient id="alu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e5e7eb"/><stop offset="1" stop-color="#94a3b8"/></linearGradient></defs>
    <rect x="${x}" y="${y}" width="${w}" height="${h}" rx="14" fill="#cbd5e1"/><rect x="${x + 10}" y="${y + 10}" width="${w - 20}" height="${h - 20}" rx="8" fill="#0b1f45"/>${cells}`, s);
  // الغبار
  let dust = ''; const specks = []; for (let i = 0; i < 520; i++) { const px = x + 14 + rng() * (w - 28), py = y + 14 + rng() * (h - 28), r = 2 + rng() * 5; specks.push({ px, thr: rng() }); dust += `<circle data-i="${i}" cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="${r.toFixed(1)}" fill="#b08d57" opacity="0"/>`; }
  R.dust = sv(dust, s); const dEls = [...R.dust.querySelectorAll('circle')];
  R.setDust = (level, cleanX = null) => dEls.forEach((e, i) => { const sp = specks[i]; let o = sp.thr < level ? .75 : 0; if (cleanX !== null && sp.px < cleanX) o = 0; e.setAttribute('opacity', o); });
  // السكك V-Slot
  const rail = (yy) => `<rect x="${x - 30}" y="${yy}" width="${w + 60}" height="34" rx="6" fill="url(#alu)" stroke="#64748b" stroke-width="2"/>` +
    Array.from({ length: 4 }, (_, i) => `<rect x="${x - 20}" y="${yy + 8 + i * 6}" width="${w + 40}" height="2" fill="#94a3b8" opacity=".6"/>`).join('');
  R.rails = sv(rail(y - 52) + rail(y + h + 18), s);
  // سير GT2 + بكرات + محرك
  R.belt = sv(`<line x1="${x - 40}" y1="${y - 58}" x2="${x + w + 40}" y2="${y - 58}" stroke="#111827" stroke-width="6" stroke-dasharray="6 6"/>
    <circle cx="${x - 55}" cy="${y - 35}" r="30" fill="#334155" stroke="#94a3b8" stroke-width="5"/><circle cx="${x + w + 55}" cy="${y - 35}" r="30" fill="#334155" stroke="#94a3b8" stroke-width="5"/>
    <line x1="${x - 55}" y1="${y - 35}" x2="${x - 55}" y2="${y - 62}" stroke="#e2e8f0" stroke-width="5" class="spk"/>
    <rect x="${x + w + 95}" y="${y - 70}" width="110" height="70" rx="10" fill="#facc15" stroke="#a16207" stroke-width="4"/><circle cx="${x + w + 95}" cy="${y - 35}" r="16" fill="#e2e8f0"/>`, s);
  R.beltLine = R.belt.querySelector('line'); R.spoke = R.belt.querySelector('.spk');
  R.motorLab = mk(`<div class="tag" style="left:${x + w + 80}px;top:${y - 128}px;opacity:0">DC 77 RPM</div>`, root);
  // مفاتيح النهاية
  R.limits = sv(`<rect x="${x - 4}" y="${y - 86}" width="26" height="30" rx="5" fill="#ef4444"/><rect x="${x + w - 22}" y="${y - 86}" width="26" height="30" rx="5" fill="#ef4444"/>`, s);
  // العربة: فرشاة + أنبوب رش
  R.car = sv(`<rect x="-9" y="${y - 56}" width="18" height="${h + 112}" rx="6" fill="#475569" stroke="#cbd5e1" stroke-width="2"/>
    <rect x="-18" y="${y + 6}" width="36" height="${h - 12}" rx="10" fill="#1f2937" stroke="#fbbf24" stroke-width="3"/>
    <rect x="12" y="${y + 6}" width="12" height="${h - 12}" rx="5" fill="#38bdf8" opacity=".9" class="pipe"/>`, s);
  R.setCar = (u) => R.car.setAttribute('transform', `translate(${x + 40 + u * (w - 80)},0)`);
  R.carX = u => x + 40 + u * (w - 80);
  // رذاذ الماء
  let drops = ''; for (let i = 0; i < 26; i++) drops += `<circle r="${3 + rng() * 4}" fill="#7dd3fc" opacity="0"/>`; R.spray = sv(drops, s); const dr = [...R.spray.querySelectorAll('circle')];
  R.setSpray = (t, u, on) => dr.forEach((e, i) => { if (!on) return e.setAttribute('opacity', 0); const ph = (t * 1.6 + i / dr.length) % 1, yy = y + 20 + (i / dr.length) * (h - 40), cx = R.carX(u) + 24 + ph * 70; e.setAttribute('cx', cx); e.setAttribute('cy', yy + Math.sin(ph * 9 + i) * 8); e.setAttribute('opacity', (1 - ph) * .9); });
  R.setBelt = (t, on = true) => { R.beltLine.setAttribute('stroke-dashoffset', -t * 40); R.spoke.setAttribute('transform', `rotate(${t * 200} ${x - 55} ${y - 35})`); };
  R.geom = { x, y, w, h };
  R.vis = (g, p) => { R[g].style.opacity = p; };
  return R;
}
// حركة ذهاب وإياب 0→1→0 بزمن دورة
const pingpong = (t, period) => { const u = (t % period) / period; return u < .5 ? EIO(u * 2, 0, 1) : 1 - EIO((u - .5) * 2, 0, 1); };

// ---------- مشغل المشهد ----------
let _upd = null, _ctx = null;
async function load(id, ctx) {
  _ctx = ctx; const st = document.getElementById('stage');
  [...st.children].forEach(c => { if (c.id !== 'fade') c.remove(); });
  document.documentElement.style.setProperty('--acc', ctx.accent || '#38bdf8');
  mk('<div class="bg"></div>', st); mk('<div class="grid"></div>', st);
  const root = mk('<div class="abs" style="inset:0"></div>', st);
  if (!SC[id]) throw new Error('no scene ' + id);
  _upd = SC[id](root, ctx);
  if (ctx.missing.length && !ctx.final) mk(`<div id="draft">مسودة · ${id} · ينقص: ${ctx.missing.map(x => `<bdi>${x}</bdi>`).join(' ، ')}</div>`, st);
  await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
  await document.fonts.ready;
}
async function seek(t) {
  const d = _ctx.dur; document.querySelector('.bg').style.setProperty('--gx', (30 + 8 * Math.sin(t * .5)) + '%');
  await _upd(t);
  document.getElementById('fade').style.opacity = Math.max(1 - seg(t, 0, .25), seg(t, d - .25, d));
}
