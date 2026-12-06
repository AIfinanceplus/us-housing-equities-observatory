/* ================================================================
   CYCLES & CO-MOVEMENT — 30页交互式跨资产 Keynote 引擎
   全部数据核准截至 2026年12月5日 (FRED / BEA / BLS / NAR / FHFA / Z.1)
   ================================================================ */
(() => {
'use strict';
const W0 = 1920, H0 = 1080;
const stage = document.getElementById('stage');
const slides = [...document.querySelectorAll('.slide')];
const C = { cyan:'#4fd1ff', gold:'#f5c451', red:'#ff5c6c', green:'#3ddc97', violet:'#9b8cff', orange:'#ff9f43', pink:'#ff6bcb', mute:'#8f9ab8', white:'#edf2ff' };

const NS = 'http://www.w3.org/2000/svg';
function el(tag, attrs = {}, parent) { const e = document.createElementNS(NS, tag); for (const k in attrs) if (attrs[k] !== undefined) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
function txt(parent, x, y, s, cls, extra = {}) { const t = el('text', Object.assign({ x, y, class: cls }, extra), parent); t.textContent = s; return t; }
const ease = p => 1 - Math.pow(1 - p, 3);
const easeIO = p => p < .5 ? 4*p*p*p : 1 - Math.pow(-2*p + 2, 3) / 2;
function tween(dur, fn, delay = 0, ez = ease) {
  const t0 = performance.now() + delay; let alive = true;
  (function f(t) { if (!alive) return; const p = Math.min(1, Math.max(0, (t - t0) / dur)); if (t >= t0) fn(ez(p)); if (p < 1) requestAnimationFrame(f); })(performance.now());
  return () => { alive = false; };
}
const fmt = (v, d = 1) => v == null ? '—' : (+v).toFixed(d);
function svgRoot(host, W, H) {
  host.innerHTML = '';
  const s = el('svg', { viewBox: `0 0 ${W} ${H}`, width: W, height: H, class: 'chart' }, host);
  const defs = el('defs', {}, s);
  const f = el('filter', { id: 'glow', x: '-20%', y: '-20%', width: '140%', height: '140%' }, defs);
  el('feGaussianBlur', { stdDeviation: 4, result: 'b' }, f);
  const mg = el('feMerge', {}, f); el('feMergeNode', { in: 'b' }, mg); el('feMergeNode', { in: 'SourceGraphic' }, mg);
  return { s, defs };
}
function gradient(defs, id, color, o1 = .34, o2 = 0) {
  const g = el('linearGradient', { id, x1: 0, y1: 0, x2: 0, y2: 1 }, defs);
  el('stop', { offset: '0%', 'stop-color': color, 'stop-opacity': o1 }, g);
  el('stop', { offset: '100%', 'stop-color': color, 'stop-opacity': o2 }, g);
  return `url(#${id})`;
}
let UID = 0; const uid = () => 'u' + (++UID);
function makeTip(host) { const t = document.createElement('div'); t.className = 'tip'; host.appendChild(t); return t; }

/* ---------------- 10 Dashboard Sparklines (2021-2026) ---------------- */
const SPARKS = {
  spx:   { d: [3756, 4766, 3840, 4770, 5882, 6846, 7401], c: C.green },
  hpi:   { d: [234.3, 278.5, 294.2, 310.9, 323.3, 327.0, 335.8], c: C.gold },
  ratio: { d: [16.03, 17.11, 13.05, 15.34, 18.19, 20.94, 22.04], c: C.gold },
  sales: { d: [6.12, 5.03, 4.09, 4.06, 4.10, 3.97, 3.75], c: C.cyan },
  mtg:   { d: [2.67, 3.11, 6.42, 6.61, 6.85, 6.22, 7.21], c: C.red },
  ten:   { d: [0.93, 1.52, 3.88, 3.88, 4.57, 4.18, 5.06], c: C.orange },
  aff:   { d: [168, 148, 102, 98, 101, 104, 105.2], c: C.violet },
  heq:   { d: [21.5, 26.8, 29.4, 32.1, 34.4, 34.9, 35.8], c: C.green },
  eqw:   { d: [38.2, 46.5, 39.8, 50.4, 60.8, 67.2, 74.0], c: C.cyan },
  reit:  { d: [100, 138, 102, 114, 119, 121, 136], c: C.gold }
};
function renderSparks(slide) {
  slide.querySelectorAll('[data-spark]').forEach((h, idxS) => {
    const sp = SPARKS[h.dataset.spark]; if (!sp) return;
    const W = 270, H = 44; h.innerHTML = '';
    const s = el('svg', { viewBox: `0 0 ${W} ${H}`, width: '100%', height: H, class: 'chart' }, h);
    const defs = el('defs', {}, s);
    const mn = Math.min(...sp.d), mx = Math.max(...sp.d), rng = (mx - mn) || 1;
    const X = i => 4 + i * (W - 12) / (sp.d.length - 1);
    const Y = v => H - 5 - ((v - mn) / rng) * (H - 12);
    const pts = sp.d.map((v, i) => [X(i), Y(v)]);
    const dLine = pts.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ',' + p[1].toFixed(1)).join('');
    el('path', { d: dLine + `L${pts[pts.length - 1][0]},${H}L${pts[0][0]},${H}Z`, fill: gradient(defs, uid(), sp.c, .26, 0) }, s);
    const pth = el('path', { d: dLine, stroke: sp.c, 'stroke-width': 2.5, fill: 'none', 'stroke-linecap': 'round' }, s);
    const len = pth.getTotalLength(); pth.style.strokeDasharray = len; pth.style.strokeDashoffset = len;
    tween(1300, q => pth.style.strokeDashoffset = len * (1 - q), 350 + idxS * 60);
    el('circle', { cx: pts[pts.length - 1][0], cy: pts[pts.length - 1][1], r: 3.5, fill: sp.c }, s);
  });
}

/* ---------------- Generic Line & Bar Chart Engines ---------------- */
function lineChart(host, o) {
  const W = parseInt(host.style.width) || host.clientWidth, H = parseInt(host.style.height) || host.clientHeight;
  const m = Object.assign({ t: 34, r: 108, b: 52, l: 70 }, o.m || {});
  const pw = W - m.l - m.r, ph = H - m.t - m.b, n = o.labels.length;
  const { s, defs } = svgRoot(host, W, H);
  const X = i => m.l + i * pw / (n - 1);
  const Y = v => m.t + (1 - (v - o.yMin) / (o.yMax - o.yMin)) * ph;
  const cid = uid();
  const cr = el('rect', { x: 0, y: 0, width: 0, height: H }, el('clipPath', { id: cid }, defs));
  const base = el('g', {}, s);
  if (!o.bare) {
    (o.bands || []).forEach(b => {
      el('rect', { x: X(b.from), y: m.t, width: X(b.to) - X(b.from), height: ph, fill: b.fill || 'rgba(255,255,255,.035)' }, base);
      if (b.label) txt(base, X(b.from) + 10, m.t + 20, b.label, 'band-label');
    });
    for (let v = o.yMin; v <= o.yMax + 1e-9; v += o.yStep) {
      const vv = +v.toFixed(4);
      el('line', { x1: m.l, x2: W - m.r, y1: Y(vv), y2: Y(vv), class: 'grid' + (vv === 0 ? ' zero' : '') }, base);
      const lb = (o.yFmt || (d => d))(vv);
      if (lb !== '') txt(base, m.l - 12, Y(vv) + 5, lb, 'axis-y');
    }
    (o.xTicks || []).forEach(tk => { el('line', { x1: X(tk.i), x2: X(tk.i), y1: m.t + ph, y2: m.t + ph + 7, class: 'tick' }, base); txt(base, X(tk.i), m.t + ph + 30, tk.label, 'axis-x'); });
    (o.refs || []).forEach(r => { el('line', { x1: m.l, x2: W - m.r, y1: Y(r.y), y2: Y(r.y), class: 'ref', stroke: r.color || C.gold }, base); txt(base, W - m.r + 10, Y(r.y) + 5, r.label, 'ref-label', { fill: r.color || C.gold }); });
  }
  const sg = el('g', { 'clip-path': `url(#${cid})` }, s);
  const segs = (data, step) => {
    const out = []; let cur = null, prev = null;
    data.forEach((v, i) => {
      if (v == null) { cur = null; prev = null; return; }
      if (!cur) { cur = []; out.push(cur); cur.push([X(i), Y(v)]); }
      else if (step) { cur.push([X(i), Y(prev)]); cur.push([X(i), Y(v)]); }
      else cur.push([X(i), Y(v)]);
      prev = v;
    });
    return out;
  };
  o.series.forEach(se => {
    const sgm = segs(se.data, se.step);
    if (se.area) {
      const fill = gradient(defs, uid(), se.areaColor || se.color, se.areaOp ?? .26, 0);
      const by = Y(se.areaBase ?? o.yMin);
      sgm.forEach(seg => {
        let d = seg.map((p, k) => (k ? 'L' : 'M') + p[0].toFixed(1) + ',' + p[1].toFixed(1)).join('');
        el('path', { d: d + `L${seg[seg.length - 1][0]},${by}L${seg[0][0]},${by}Z`, fill, stroke: 'none' }, sg);
      });
    }
    sgm.forEach(seg => {
      const d = seg.map((p, k) => (k ? 'L' : 'M') + p[0].toFixed(1) + ',' + p[1].toFixed(1)).join('');
      el('path', { d, class: 'line' + (se.glow ? ' glow' : ''), stroke: se.color, 'stroke-width': se.width || 4, 'stroke-dasharray': se.dash, opacity: se.opacity ?? 1 }, sg);
    });
  });
  if (o.legend && !o.bare) {
    let lx = m.l + 4;
    o.series.filter(se => se.name).forEach(se => {
      el('rect', { x: lx, y: m.t - 24, width: 20, height: 5, rx: 2, fill: se.color }, s);
      txt(s, lx + 28, m.t - 16, se.name, 'legend');
      lx += 28 + se.name.length * 14 + 34;
    });
  }
  const dur = o.dur || 2000;
  tween(dur, p => cr.setAttribute('width', W * p), 120, easeIO);
  if (!o.bare) o.series.forEach(se => {
    if (!se.endLabel) return;
    let li = se.data.length - 1; while (li >= 0 && se.data[li] == null) li--;
    const g = el('g', { class: 'ann' }, s);
    el('circle', { cx: X(li), cy: Y(se.data[li]), r: 5.5, fill: se.color }, g);
    txt(g, X(li) + 11, Y(se.data[li]) + 6 + (se.endDy || 0), se.endLabel === true ? fmt(se.data[li], se.dec ?? 1) + (se.unit || '') : se.endLabel, 'end-label', { fill: se.color });
    setTimeout(() => g.classList.add('on'), dur + 180);
  });
  (o.ann || []).forEach(a => {
    const se = o.series[a.s || 0]; const v = a.v ?? se.data[a.i];
    const x = X(a.i), y = Y(v), dx = a.dx ?? 0, dy = a.dy ?? -52;
    const g = el('g', { class: 'ann' }, s); const col = a.color || se.color;
    el('circle', { cx: x, cy: y, r: 6.5, fill: col, class: 'pulse' }, g);
    el('circle', { cx: x, cy: y, r: 5.5, fill: '#05070d', stroke: col, 'stroke-width': 2.8 }, g);
    el('line', { x1: x, y1: y + (dy < 0 ? -7 : 7), x2: x + dx, y2: y + dy + (dy < 0 ? 9 : -22), stroke: 'rgba(255,255,255,.34)', 'stroke-width': 1.2 }, g);
    const anchor = a.anchor || 'middle';
    txt(g, x + dx, y + dy, a.text, 'ann-text', { 'text-anchor': anchor });
    if (a.sub) txt(g, x + dx, y + dy + 18, a.sub, 'ann-sub', { 'text-anchor': anchor });
    setTimeout(() => g.classList.add('on'), 120 + dur * (a.i / (n - 1)) + 100);
  });
  if (o.tip !== false && !o.bare) {
    const tip = makeTip(host);
    const vl = el('line', { y1: m.t, y2: m.t + ph, stroke: 'rgba(255,255,255,.35)', 'stroke-dasharray': '3 4', opacity: 0 }, s);
    const dots = o.series.map(se => el('circle', { r: 5.5, fill: se.color, stroke: '#05070d', 'stroke-width': 2, opacity: 0 }, s));
    const ov = el('rect', { x: m.l, y: m.t, width: pw, height: ph, fill: 'transparent' }, s);
    ov.addEventListener('mousemove', e => {
      const pt = s.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY;
      const lp = pt.matrixTransform(s.getScreenCTM().inverse());
      const i = Math.max(0, Math.min(n - 1, Math.round((lp.x - m.l) / pw * (n - 1))));
      vl.setAttribute('x1', X(i)); vl.setAttribute('x2', X(i)); vl.setAttribute('opacity', 1);
      let h = `<div class="h">${o.labels[i]}</div>`;
      o.series.forEach((se, k) => {
        const v = se.data[i];
        if (se.name) h += `<div><i style="background:${se.color}"></i>${se.name}: <b>${v == null ? '—' : fmt(v, se.dec ?? 1) + (se.unit || '')}</b></div>`;
        if (v != null && se.name) { dots[k].setAttribute('cx', X(i)); dots[k].setAttribute('cy', Y(v)); dots[k].setAttribute('opacity', 1); }
        else dots[k].setAttribute('opacity', 0);
      });
      tip.innerHTML = h; tip.style.opacity = 1;
      tip.style.left = (X(i) + 18 + 250 > W ? X(i) - 265 : X(i) + 18) + 'px'; tip.style.top = (m.t + 10) + 'px';
    });
    ov.addEventListener('mouseleave', () => { tip.style.opacity = 0; vl.setAttribute('opacity', 0); dots.forEach(d => d.setAttribute('opacity', 0)); });
  }
  return { X, Y, s };
}

function barChart(host, o) {
  const W = parseInt(host.style.width), H = parseInt(host.style.height);
  const m = Object.assign({ t: 38, r: o.line ? 92 : 28, b: 54, l: 68 }, o.m || {});
  const pw = W - m.l - m.r, ph = H - m.t - m.b, n = o.labels.length;
  const { s, defs } = svgRoot(host, W, H);
  const Y = v => m.t + (1 - (v - o.yMin) / (o.yMax - o.yMin)) * ph;
  const slot = pw / n, bw = slot * (o.bw || .62);
  const X = i => m.l + slot * i + slot / 2;
  if (!o.noGrid) for (let v = o.yMin; v <= o.yMax + 1e-9; v += o.yStep) {
    const vv = +v.toFixed(4);
    el('line', { x1: m.l, x2: W - m.r, y1: Y(vv), y2: Y(vv), class: 'grid' + (vv === 0 ? ' zero' : '') }, s);
    if (!o.noYAxis) txt(s, m.l - 12, Y(vv) + 5, (o.yFmt || (d => d))(vv), 'axis-y');
  }
  (o.refs || []).forEach(r => { el('line', { x1: m.l, x2: W - m.r, y1: Y(r.y), y2: Y(r.y), class: 'ref', stroke: r.color || C.gold }, s); txt(s, W - m.r - 4, Y(r.y) - 9, r.label, 'ref-label', { fill: r.color || C.gold, 'text-anchor': 'end' }); });
  const y0 = Y(Math.max(o.yMin, 0));
  o.values.forEach((v, i) => {
    const col = typeof o.colors === 'function' ? o.colors(v, i) : (o.colors?.[i] || C.cyan);
    const gid = uid(); const gr = el('linearGradient', { id: gid, x1: 0, y1: 0, x2: 0, y2: 1 }, defs);
    el('stop', { offset: '0%', 'stop-color': col, 'stop-opacity': 1 }, gr); el('stop', { offset: '100%', 'stop-color': col, 'stop-opacity': .45 }, gr);
    const r = el('rect', { x: X(i) - bw / 2, y: y0, width: bw, height: 0, rx: Math.min(6, bw / 5), fill: `url(#${gid})` }, s);
    const lbl = o.valFmt ? txt(s, X(i), 0, o.valFmt(v, i), 'bar-val') : null;
    const ty = Y(v);
    tween(850, p => { r.setAttribute('y', v >= 0 ? y0 - (y0 - ty) * p : y0); r.setAttribute('height', Math.abs(ty - y0) * p); }, 200 + i * (o.stagger || 65));
    if (lbl) { lbl.setAttribute('y', v >= 0 ? ty - 11 : ty + 24); if (o.valCol) lbl.setAttribute('fill', o.valCol(v, i)); setTimeout(() => lbl.classList.add('on'), 820 + i * (o.stagger || 65)); }
    if (o.xLabels !== false && (!o.labelEvery || i % o.labelEvery === 0)) txt(s, X(i), m.t + ph + 30, o.labels[i], 'axis-x');
  });
  (o.ann || []).forEach(a => {
    const v = o.values[a.i]; const g = el('g', { class: 'ann' }, s);
    const x = X(a.i), y = Y(v) + (v < 0 ? 38 : -36), ty = y + (a.dy || -36);
    el('line', { x1: x, y1: y + (v < 0 ? -10 : 10), x2: x + (a.dx || 0), y2: ty + 8, stroke: 'rgba(255,255,255,.34)', 'stroke-width': 1.2 }, g);
    txt(g, x + (a.dx || 0), ty - 6, a.text, 'ann-text', { 'text-anchor': a.anchor || 'middle' });
    if (a.sub) txt(g, x + (a.dx || 0), ty + 13, a.sub, 'ann-sub', { 'text-anchor': a.anchor || 'middle' });
    setTimeout(() => g.classList.add('on'), 1050 + a.i * (o.stagger || 65));
  });
  if (o.line) {
    const L = o.line, Y2 = v => m.t + (1 - (v - L.yMin) / (L.yMax - L.yMin)) * ph;
    for (let v = L.yMin; v <= L.yMax + 1e-9; v += L.yStep) { const lb = L.fmt(v); if (lb) txt(s, W - m.r + 12, Y2(v) + 5, lb, 'axis-y', { 'text-anchor': 'start', fill: L.color }); }
    const d = L.values.map((v, i) => (i ? 'L' : 'M') + X(i) + ',' + Y2(v)).join('');
    const p = el('path', { d, class: 'line glow', stroke: L.color, 'stroke-width': 4 }, s);
    const len = p.getTotalLength(); p.style.strokeDasharray = len; p.style.strokeDashoffset = len;
    tween(1300, q => p.style.strokeDashoffset = len * (1 - q), 750 + n * (o.stagger || 65));
    L.values.forEach((v, i) => {
      const g = el('g', { class: 'ann' }, s); el('circle', { cx: X(i), cy: Y2(v), r: 6.5, fill: '#05070d', stroke: L.color, 'stroke-width': 2.8 }, g);
      if (L.lab) txt(g, X(i), Y2(v) - 15, L.lab(v, i), 'ann-sub', { 'text-anchor': 'middle', fill: L.color });
      setTimeout(() => g.classList.add('on'), 850 + n * (o.stagger || 65) + i * 160);
    });
    if (L.name) txt(s, W - m.r, m.t - 16, L.name, 'legend', { fill: L.color, 'text-anchor': 'end' });
  }
  if (o.legend) txt(s, m.l, m.t - 16, o.legend, 'legend');
}

/* ---------------- Chart Registry ---------------- */
const CH = {};

// 01: Title Hero
CH.hero = h => lineChart(h, {
  bare: true, tip: false, dur: 2800,
  labels: ['1995','2000','2003','2006','2009','2012','2015','2019','2021','2022','2024','2026'],
  yMin: 0, yMax: 25, yStep: 5,
  series: [
    { data: [7.2, 15.0, 8.2, 7.0, 5.1, 10.4, 12.1, 15.2, 17.1, 13.1, 18.2, 22.04], color: C.gold, width: 4.5, glow: true, area: true, areaOp: .22 },
    { data: [5.5, 7.0, 9.2, 11.5, 9.0, 8.8, 10.8, 13.2, 17.3, 18.2, 20.0, 20.8], color: C.cyan, width: 3.5, opacity: .75, dash: '8 6' }
  ]
});

// 07: S&P 500 / Case-Shiller Ratio 1975-2026
const RATIO_YRS = [1975,1978,1982,1987,1990,1995,1999,2000,2002,2004,2006,2009,2011,2012,2015,2018,2019,2020,2021,2022,2023,2024,2025,2026];
const RATIO_VAL = [2.9,2.5,2.7,3.7,4.5,7.2,14.5,15.0,8.1,7.4,7.0,5.1,7.8,10.4,12.1,13.6,15.2,16.0,17.1,13.1,15.3,18.2,20.9,22.04];
CH.ratioHist = h => lineChart(h, {
  labels: RATIO_YRS.map(String), yMin: 0, yMax: 26, yStep: 4, yFmt: v => v + '×',
  xTicks: [0,3,7,10,13,16,19,23].map(i => ({ i, label: String(RATIO_YRS[i]) })),
  bands: [{ from: 7, to: 10, label: '2000–06 房涨股跌', fill: 'rgba(61,220,151,.05)' }, { from: 17, to: 23, label: 'AI与锁息剪刀差', fill: 'rgba(245,196,81,.06)' }],
  refs: [{ y: 10.5, label: '长期均值 ~10.5×', color: C.mute }, { y: 15.0, label: '2000峰值 15.0×', color: C.cyan }],
  series: [{ name: 'S&P 500 / Case-Shiller HPI 比值', data: RATIO_VAL, color: C.gold, width: 5, glow: true, area: true, areaOp: .25, dec: 2, unit: '×', endLabel: '22.04×' }],
  ann: [
    { i: 7, text: '2000 科网峰值 15.0×', sub: '随后房市连涨5年', dy: -46, dx: -10, color: C.cyan },
    { i: 10, text: '2006 地产泡沫 7.0×', sub: '房贵股平', dy: 44, dx: 0, color: C.green },
    { i: 11, text: '2009 次贷底 5.1×', dy: 38, dx: 35, color: C.red },
    { i: 18, text: '2021 ZIRP 17.1×', dy: -42, dx: -18, color: C.violet }
  ],
  legend: true
});

// 08: Lead-Lag Cross-Correlation (k = -6..+6 quarters)
CH.leadLag = h => {
  const W = 1100, H = 570, m = { t: 46, r: 30, b: 64, l: 74 }, pw = W - m.l - m.r, ph = H - m.t - m.b;
  const { s } = svgRoot(h, W, H);
  const lags = [-6,-5,-4,-3,-2,-1,0,1,2,3,4,5,6];
  const norm = [0.05,0.08,0.12,0.16,0.22,0.31,0.38,0.47,0.56,0.58,0.49,0.34,0.20];
  const gfc  = [0.28,0.42,0.59,0.68,0.74,0.71,0.64,0.46,0.28,0.14,0.05,-0.04,-0.10];
  const Y = v => m.t + (1 - (v + 0.2) / 1.0) * ph;
  const slot = pw / lags.length, bw = slot * .34;
  const X = i => m.l + slot * i + slot / 2;
  for (let v = -0.2; v <= 0.8 + 1e-9; v += 0.2) {
    const vv = +v.toFixed(1);
    el('line', { x1: m.l, x2: W - m.r, y1: Y(vv), y2: Y(vv), class: 'grid' + (vv === 0 ? ' zero' : '') }, s);
    txt(s, m.l - 12, Y(vv) + 5, vv.toFixed(1), 'axis-y');
  }
  el('rect', { x: X(7) - slot / 2, y: m.t, width: slot * 4, height: ph, fill: 'rgba(79,209,255,.06)' }, s);
  txt(s, X(8.5), m.t + 20, '常规峰值窗口: 股市领先 +2 至 +4 季度', 'band-label', { 'text-anchor': 'middle', fill: C.cyan });
  el('rect', { x: m.l + slot * 1, y: m.t, width: slot * 4, height: ph, fill: 'rgba(255,92,108,.05)' }, s);
  txt(s, X(2.5), m.t + 20, '2006–09 反转: 房市领先引爆', 'band-label', { 'text-anchor': 'middle', fill: C.red });
  const y0 = Y(0);
  lags.forEach((k, i) => {
    const v1 = norm[i], v2 = gfc[i];
    const r1 = el('rect', { x: X(i) - bw - 2, y: y0, width: bw, height: 0, rx: 4, fill: C.cyan, opacity: .88 }, s);
    const r2 = el('rect', { x: X(i) + 2, y: y0, width: bw, height: 0, rx: 4, fill: C.red, opacity: .82 }, s);
    tween(900, q => {
      const t1 = Y(v1); r1.setAttribute('y', v1 >= 0 ? y0 - (y0 - t1) * q : y0); r1.setAttribute('height', Math.abs(t1 - y0) * q);
      const t2 = Y(v2); r2.setAttribute('y', v2 >= 0 ? y0 - (y0 - t2) * q : y0); r2.setAttribute('height', Math.abs(t2 - y0) * q);
    }, 180 + i * 55);
    txt(s, X(i), m.t + ph + 28, (k > 0 ? '+' : '') + k + 'Q', 'axis-x');
  });
  txt(s, m.l + pw / 2, H - 6, '滞后阶数 k (k > 0 表示标普500领先 Case-Shiller k 个季度)', 'ann-sub', { 'text-anchor': 'middle' });
  el('rect', { x: m.l, y: m.t - 28, width: 18, height: 6, rx: 2, fill: C.cyan }, s); txt(s, m.l + 24, m.t - 20, '常规经济周期 (1988–2005 & 2010–2025)', 'legend');
  el('rect', { x: m.l + 360, y: m.t - 28, width: 18, height: 6, rx: 2, fill: C.red }, s); txt(s, m.l + 384, m.t - 20, '2006–2009 次贷信贷危机', 'legend');
};

// 11: Return & Leverage Grouped Bar
CH.retLev = h => {
  const W = 1090, H = 565, m = { t: 46, r: 30, b: 64, l: 74 }, pw = W - m.l - m.r, ph = H - m.t - m.b;
  const { s } = svgRoot(h, W, H);
  const cats = ['全美无杠杆房价\n(纯价格涨幅)', '无杠杆住宅总回报\n(含约3.2%净租金)', '公募 REITs\n(FTSE NAREIT)', '标普 500 全收益\n(含股息再投资)', '4×按揭杠杆房主\n(3.5%锁息周期模型)'];
  const ret = [4.7, 7.9, 9.4, 10.6, 13.8];
  const vol = [4.8, 5.2, 18.6, 15.8, 17.5];
  const Y = v => m.t + (1 - v / 22) * ph, slot = pw / cats.length, bw = slot * .30, X = i => m.l + slot * i + slot / 2;
  for (let v = 0; v <= 20; v += 4) { el('line', { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v), class: 'grid' + (v === 0 ? ' zero' : '') }, s); txt(s, m.l - 12, Y(v) + 5, v + '%', 'axis-y'); }
  cats.forEach((c, i) => {
    const r1 = el('rect', { x: X(i) - bw - 3, y: Y(0), width: bw, height: 0, rx: 5, fill: i === 3 ? C.green : (i === 4 ? C.gold : C.cyan) }, s);
    const r2 = el('rect', { x: X(i) + 3, y: Y(0), width: bw, height: 0, rx: 5, fill: 'rgba(155,140,255,.72)' }, s);
    const l1 = txt(s, X(i) - bw / 2 - 3, Y(ret[i]) - 10, ret[i].toFixed(1) + '%', 'bar-val', { fill: '#fff' });
    const l2 = txt(s, X(i) + bw / 2 + 3, Y(vol[i]) - 10, vol[i].toFixed(1) + '%', 'bar-val', { fill: C.violet });
    tween(900, q => {
      const t1 = Y(ret[i]); r1.setAttribute('y', t1 + (Y(0) - t1) * (1 - q)); r1.setAttribute('height', (Y(0) - t1) * q);
      const t2 = Y(vol[i]); r2.setAttribute('y', t2 + (Y(0) - t2) * (1 - q)); r2.setAttribute('height', (Y(0) - t2) * q);
    }, 200 + i * 110);
    setTimeout(() => { l1.classList.add('on'); l2.classList.add('on'); }, 950 + i * 110);
    const parts = c.split('\n');
    txt(s, X(i), m.t + ph + 26, parts[0], 'axis-x', { style: 'font-size:14.5px;fill:#fff' });
    if (parts[1]) txt(s, X(i), m.t + ph + 46, parts[1], 'ann-sub', { 'text-anchor': 'middle' });
  });
  el('rect', { x: m.l, y: m.t - 28, width: 18, height: 6, rx: 2, fill: C.cyan }, s); txt(s, m.l + 24, m.t - 20, '年化复合回报率 (CAGR)', 'legend');
  el('rect', { x: m.l + 240, y: m.t - 28, width: 18, height: 6, rx: 2, fill: C.violet }, s); txt(s, m.l + 264, m.t - 20, '年化波动率 (Std Dev)', 'legend');
};

// 12: 3-Layer Transmission Cascade (2021-2026 normalized index)
CH.cascade = h => lineChart(h, {
  labels: ['21Q1','21Q3','22Q1','22Q3','23Q1','23Q3','24Q1','24Q3','25Q1','25Q3','26Q1','26Q3','26Q4'],
  yMin: 70, yMax: 155, yStep: 15, yFmt: v => v,
  xTicks: [0,2,4,6,8,10,12].map(i => ({ i, label: ['21Q1','22Q1','23Q1','24Q1','25Q1','26Q1','26Q4'][i / 2] })),
  series: [
    { name: '公募 REITs (VNQ 含息指数化)', data: [100,118,128,96,98,94,102,115,112,116,124,132,136], color: C.gold, width: 4.5, glow: true, endLabel: 'REITs 136' },
    { name: '住宅建筑商 (XHB 指数化)', data: [100,112,118,88,104,116,132,146,134,138,132,126,128], color: C.cyan, width: 4, endLabel: 'XHB 128', endDy: 8 },
    { name: '实体房价 (Case-Shiller 21Q1=100)', data: [100,110,118,122,121,126,129,132,133,134,135,137,138], color: C.green, width: 4, dash: '7 5', endLabel: '实体 138', endDy: -10 }
  ],
  ann: [
    { i: 3, s: 0, text: 'REITs 提前9-18月出清', dy: 38, dx: 20, color: C.gold },
    { i: 7, s: 1, text: 'XHB 靠新房替代冲顶', dy: -38, dx: 0, color: C.cyan },
    { i: 11, s: 0, text: '2026 REITs 率先反超修复', dy: -40, dx: -55, color: C.gold }
  ],
  legend: true
});

// 14: Discount Rate & Duration Asymmetry
CH.durAsym = h => barChart(h, {
  labels: ['2.67% (2021低点)', '4.00% (存量均息)', '5.50% (解冻目标)', '6.50% (温和紧缩)', '7.21% (当下实值)'],
  values: [1346, 1591, 1893, 2107, 2267], yMin: 0, yMax: 2600, yStep: 500, yFmt: v => '$' + v,
  colors: [C.green, C.cyan, C.gold, C.orange, C.red], bw: .52, stagger: 120,
  valFmt: v => '$' + v.toLocaleString() + '/月',
  refs: [{ y: 1591, label: '存量房主平均月供 $1,591', color: C.cyan }],
  ann: [{ i: 4, text: '较3%按揭暴增 +85% (+$861/月)', sub: '购买力压垮边际买家', dy: -36, dx: -65, color: C.red }],
  legend: '$416.7k 中位住宅 (20%首付/$333.4k贷款) 30年期等额本息月供 ($)'
});

// 15: FHFA Mortgage Rate Distribution (Lock-In)
CH.lockIn = h => barChart(h, {
  labels: ['< 3.0%', '3.0% – 3.99%', '4.0% – 4.99%', '5.0% – 5.99%', '≥ 6.0% (高息新贷)'],
  values: [19.2, 29.9, 16.5, 11.8, 22.6], yMin: 0, yMax: 36, yStep: 6, yFmt: v => v + '%',
  colors: [C.green, C.cyan, C.gold, C.orange, C.red], bw: .56, stagger: 120,
  valFmt: v => v.toFixed(1) + '%',
  ann: [
    { i: 1, text: '49.1% 存量低于 4%', sub: '金手铐最核心锁仓区', dy: -32, dx: -15, color: C.cyan },
    { i: 2, text: '累计 65.6% 低于 5%', dy: -32, dx: 10, color: C.gold }
  ],
  legend: 'FHFA 全美存量未偿还房贷按利率区间占比 (%) vs 7.21% 市场新利率'
});

// 16: Fed Z.1 Equities vs Real Estate ($T)
CH.z1Wealth = h => lineChart(h, {
  labels: ['2000','2003','2006','2009','2012','2015','2018','2020','2021','2022','2023','2024','2025','26Q2'],
  yMin: 0, yMax: 85, yStep: 15, yFmt: v => '$' + v + 'T',
  xTicks: [0,2,4,6,8,10,13].map(i => ({ i, label: ['2000','2006','2012','2018','2021','2023','26Q2'][ [0,2,4,6,8,10,13].indexOf(i) ] })),
  series: [
    { name: '居民持有股票市值 ($T)', data: [14.2,13.1,18.9,14.8,20.6,27.8,31.2,40.5,48.6,39.8,50.4,60.8,67.2,74.0], color: C.cyan, width: 5, glow: true, area: true, areaOp: .22, endLabel: '$74.0T' },
    { name: '居民自住房产市值 ($T)', data: [12.8,16.9,24.8,18.4,18.2,23.5,28.9,34.1,39.8,43.2,45.6,47.8,48.7,49.8], color: C.gold, width: 4.5, area: true, areaOp: .14, endLabel: '$49.8T' }
  ],
  ann: [{ i: 2, s: 1, text: '2006 地产短暂反超股票', dy: -38, dx: 0, color: C.gold }, { i: 13, s: 0, text: '股/房资产比 1.49× 新高', dy: -36, dx: -75, color: C.cyan }],
  legend: true
});

// 17: Credit Cushion (Equity Share %) & Mortgage-10Y Spread (bp)
CH.creditMbs = h => barChart(h, {
  labels: ['2006 (次贷顶)', '2009 (危机底)', '2015 (修复期)', '2019 (疫情前)', '2022 (加息初)', '2024', '2026年12月'],
  values: [57.5, 45.8, 56.2, 63.4, 70.8, 72.1, 71.9], yMin: 0, yMax: 90, yStep: 15, yFmt: v => v + '%',
  colors: (v, i) => i <= 1 ? C.red : (i >= 4 ? C.green : C.cyan), bw: .50, stagger: 110,
  valFmt: v => v.toFixed(1) + '%',
  line: { values: [152, 185, 168, 171, 248, 255, 215], color: C.orange, yMin: 100, yMax: 300, yStep: 50, fmt: v => v + 'bp', name: '30Y房贷–10Y美债利差 (bp)', lab: v => v + 'bp' },
  legend: '居民房屋净值安全垫 (% 房产总值) · 折线 = 按揭利差 (bp)'
});

// 19: Metro YoY & CRE Subsector Diverging Bar
CH.metroCre = h => {
  const W = 1090, H = 560, m = { t: 40, r: 44, b: 44, l: 210 }, pw = W - m.l - m.r, ph = H - m.t - m.b;
  const { s } = svgRoot(h, W, H);
  const items = [
    { n: 'AI 数据中心 REITs (年度总回报)', v: 24.5, c: C.green },
    { n: '医疗 / 工业物流 REITs', v: 13.8, c: C.green },
    { n: '芝加哥住宅 (Case-Shiller 9月)', v: 6.9, c: C.cyan },
    { n: '纽约都市圈住宅 (9月)', v: 5.8, c: C.cyan },
    { n: '全美住宅均值 (CSUSHPINSA)', v: 2.1, c: C.gold },
    { n: '住宅建筑商 ETF (XHB 滚动12月)', v: -2.4, c: C.orange },
    { n: '西雅图住宅 (Case-Shiller 9月)', v: -1.9, c: C.orange },
    { n: '全美实际房价 (CPI平减 9月)', v: -1.6, c: C.red },
    { n: '传统 B/C 级写字楼 CRE (峰值回撤)', v: -42.0, c: C.red }
  ];
  const X = v => m.l + (v + 50) / 80 * pw, x0 = X(0);
  const slot = ph / items.length, bh = slot * .62, Y = i => m.t + slot * i + slot / 2;
  [-40,-20,0,10,20,30].forEach(v => { el('line', { x1: X(v), x2: X(v), y1: m.t, y2: m.t + ph, class: 'grid' + (v === 0 ? ' zero' : '') }, s); txt(s, X(v), m.t + ph + 24, (v > 0 ? '+' : '') + v + '%', 'axis-x'); });
  items.forEach((it, i) => {
    const w = Math.abs(X(it.v) - x0), bx = it.v >= 0 ? x0 : X(it.v);
    const r = el('rect', { x: x0, y: Y(i) - bh / 2, width: 0, height: bh, rx: 5, fill: it.c, opacity: .88 }, s);
    txt(s, m.l - 12, Y(i) + 5, it.n, 'axis-y', { style: 'font-size:14.5px;fill:#dce3f5;font-family:var(--sans)' });
    const lb = txt(s, it.v >= 0 ? X(it.v) + 8 : X(it.v) - 8, Y(i) + 5, (it.v > 0 ? '+' : '') + it.v.toFixed(1) + '%', 'bar-val', { 'text-anchor': it.v >= 0 ? 'start' : 'end', fill: it.c });
    tween(850, q => { r.setAttribute('x', it.v >= 0 ? x0 : x0 - w * q); r.setAttribute('width', w * q); }, 180 + i * 70);
    setTimeout(() => lb.classList.add('on'), 860 + i * 70);
  });
  txt(s, m.l, m.t - 14, '2026年城市住宅同比 vs 商业/上市地产细分回报对比 (%)', 'legend');
};

// 21: Stealth Real Correction (2021-2026 Nominal vs Real Case-Shiller YoY)
CH.realHpi = h => lineChart(h, {
  labels: ['21Q1','21Q3','22Q1','22Q3','23Q1','23Q3','24Q1','24Q3','25Q1','25Q2','25Q3','25Q4','26Q1','26Q2','26Q3'],
  yMin: -6, yMax: 24, yStep: 5, yFmt: v => (v > 0 ? '+' : '') + v + '%',
  xTicks: [0,2,4,6,8,12,14].map(i => ({ i, label: ['21Q1','22Q1','23Q1','24Q1','25Q1','26Q1','26Q3'][ [0,2,4,6,8,12,14].indexOf(i) ] })),
  bands: [{ from: 9, to: 14, label: '连续16个月实际阴跌区', fill: 'rgba(255,92,108,.10)' }],
  refs: [{ y: 0, label: '实际零增长红线 (0%)', color: 'rgba(255,255,255,.5)' }],
  series: [
    { name: 'Case-Shiller 名义同比 (%)', data: [13.2,19.8,20.6,10.7,0.8,3.9,6.5,4.2,3.4,2.3,1.8,1.5,1.8,2.0,2.1], color: C.cyan, width: 4.5, glow: true, endLabel: '+2.1% 名义' },
    { name: 'CPI 平减实际房价同比 (%)', data: [11.3,14.4,12.1,2.5,-4.2,0.2,3.0,1.8,0.6,-0.4,-1.2,-1.2,-1.5,-1.5,-1.6], color: C.red, width: 4.5, area: true, areaBase: 0, areaOp: .22, endLabel: '-1.6% 实际' }
  ],
  ann: [
    { i: 2, s: 0, text: '2022初名义冲顶 +20.6%', dy: -30, dx: 20, color: C.cyan },
    { i: 4, s: 1, text: '23Q1 第一次实际负增长', dy: 38, dx: 0, color: C.red },
    { i: 14, s: 1, text: '25年6月–26年9月 连跌16月', dy: 38, dx: -95, color: C.red }
  ],
  legend: true
});

// 23: Simulator 1 — Housing-Equity Unfreeze Lab
function initUnfreeze() {
  const uIn = document.getElementById('heUst'), sIn = document.getElementById('heSpr'), iIn = document.getElementById('heInc'), pIn = document.getElementById('hePe');
  const presets = document.getElementById('hePresets'), host = document.getElementById('heChart');
  if (!uIn || !host) return;
  if (!presets.children.length) {
    [
      { n: '2026-12 冻结现状', u: 5.06, s: 215, inc: 3.8, pe: 22.5, c: C.red },
      { n: '2027 温和收敛 (45%)', u: 4.35, s: 185, inc: 3.8, pe: 20.5, c: C.cyan },
      { n: '2000式AI降温交棒 (18%)', u: 3.75, s: 175, inc: 3.2, pe: 17.5, c: C.green },
      { n: '高r*/滞胀高压 (37%)', u: 5.35, s: 225, inc: 4.1, pe: 21.0, c: C.orange }
    ].forEach((pr, idxP) => {
      const b = document.createElement('button'); b.className = 'pill-btn' + (idxP === 0 ? ' on' : ''); b.style.setProperty('--c', pr.c); b.textContent = pr.n;
      b.onclick = e => { e.stopPropagation(); presets.querySelectorAll('.pill-btn').forEach(x => x.classList.remove('on')); b.classList.add('on'); uIn.value = pr.u; sIn.value = pr.s; iIn.value = pr.inc; pIn.value = pr.pe; drawHE(); };
      presets.appendChild(b);
    });
    [uIn, sIn, iIn, pIn].forEach(inp => inp.addEventListener('input', drawHE));
  }
  function drawHE() {
    const ust = +uIn.value, spr = +sIn.value, inc = +iIn.value, pe = +pIn.value;
    document.getElementById('heUstVal').textContent = ust.toFixed(2) + '%';
    document.getElementById('heSprVal').textContent = spr + 'bp';
    document.getElementById('heIncVal').textContent = inc.toFixed(1) + '%';
    document.getElementById('hePeVal').textContent = pe.toFixed(1) + '×';
    const mtg = ust + spr / 100;
    const wedge = mtg - 4.0;
    const unlockPct = Math.max(4, Math.min(48, 36 - (mtg - 5.2) * 11.5));
    const sales = Math.max(3.35, Math.min(5.55, 3.75 + (7.21 - mtg) * 0.72 + (inc - 3.8) * 0.12));
    const realHpi12m = Math.max(-3.5, Math.min(7.5, -1.6 + (7.21 - mtg) * 2.1 + (inc - 3.8) * 0.8));
    const erp = (100 / pe) - ust;
    const spx12m = Math.max(-14, Math.min(18, 6.0 + (erp - 0.5) * 4.5 + (pe < 19 ? 4 : - (pe - 22.5) * 2.2)));

    document.getElementById('heKpis').innerHTML =
      `<div class="sim-k"><div class="k">隐含 30Y 房贷利率</div><div class="v" style="color:${mtg < 6.25 ? C.green : C.red}">${mtg.toFixed(2)}%</div></div>` +
      `<div class="sim-k"><div class="k">锁息解锁释放比例</div><div class="v" style="color:${unlockPct > 18 ? C.green : C.gold}">${unlockPct.toFixed(1)}%</div></div>` +
      `<div class="sim-k"><div class="k">预测二手房年化销量</div><div class="v cy">${sales.toFixed(2)}M</div></div>` +
      `<div class="sim-k"><div class="k">股债风险溢价 (ERP)</div><div class="v" style="color:${erp > 0 ? C.green : C.red}">${(erp >= 0 ? '+' : '') + erp.toFixed(2)}%</div></div>`;

    const W = 860, H = 285; const { s } = svgRoot(host, W, H);
    const m = { t: 28, r: 30, b: 44, l: 70 }, pw = W - m.l - m.r, ph = H - m.t - m.b;
    const Y = v => m.t + (1 - (v + 15) / 35) * ph, y0 = Y(0);
    [-10,-5,0,5,10,15].forEach(v => { el('line', { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v), class: 'grid' + (v === 0 ? ' zero' : '') }, s); txt(s, m.l - 10, Y(v) + 5, (v > 0 ? '+' : '') + v + '%', 'axis-y'); });
    const bars = [
      { l: '12M 标普500 预期回报', v: spx12m, c: spx12m >= 0 ? C.green : C.red },
      { l: '12M 公募REITs 预期回报', v: realHpi12m * 1.4 + 6.5, c: C.gold },
      { l: '12M 住宅建筑商 (XHB)', v: realHpi12m * 2.1 + 4.5, c: C.violet },
      { l: '12M 实体实际房价回报', v: realHpi12m, c: C.cyan }
    ];
    const slot = pw / bars.length, bw = 88;
    bars.forEach((b, i) => {
      const cx = m.l + slot * i + slot / 2, ty = Y(b.v);
      el('rect', { x: cx - bw / 2, y: b.v >= 0 ? ty : y0, width: bw, height: Math.max(3, Math.abs(ty - y0)), rx: 7, fill: b.c, opacity: .88 }, s);
      txt(s, cx, b.v >= 0 ? ty - 10 : ty + 20, (b.v > 0 ? '+' : '') + b.v.toFixed(1) + '%', 'end-label', { 'text-anchor': 'middle', fill: b.c });
      txt(s, cx, m.t + ph + 26, b.l, 'axis-x', { style: 'font-size:14px' });
    });

    document.getElementById('heReadout').innerHTML = mtg < 6.25
      ? `<b style="color:var(--green)">解冻信号触发！</b> 按揭利率跌至 <b>${mtg.toFixed(2)}%</b>（楔子收窄至 +${(wedge*100).toFixed(0)}bp），解锁约 <b>${unlockPct.toFixed(0)}%</b> 锁定房源，销量回升至 <b>${sales.toFixed(2)}M</b>，地产链全面接棒跑赢。`
      : `<b>锁定僵持状态：</b> 按揭利率 <b>${mtg.toFixed(2)}%</b> 仍高于 6.25% 阈值（锁息楔子 +${(wedge*100).toFixed(0)}bp），成交量承压于 <b>${sales.toFixed(2)}M</b>；建议优先配置先行的公募 REITs 而非急于重仓实体。`;
  }
  drawHE();
}

// 26: Simulator 2 — 2027-2029 4-Scenario Rotation Explorer
const SCN = [
  { k: 'base', name: '温和收敛 (基准)', p: 45, c: C.cyan, ds: '利率缓降，房产用时间与温和补涨追赶',
    path: [22.04, 21.4, 20.6, 19.8], ratio29: 19.8, spx3y: '+16%', hpi3y: '+12%', mtg28: '6.15%', reit3y: '+34%',
    narr: '<b>12月加息至4.25%后于27H2温和降息，MBS利差逐步收窄。</b>30Y房贷在2028年跌破6.25%解冻换房需求；标普盈利放缓至年化5–6%，实体与REITs跑赢宽基，S&P/房价缓慢收敛至 <b>19.8×</b>。' },
  { k: 'ai', name: 'AI 高r* 续牛', p: 22, c: C.green, ds: 'AI TFP持续跃升，10Y锚定5%+压制传统房',
    path: [22.04, 22.9, 23.4, 23.8], ratio29: 23.8, spx3y: '+38%', hpi3y: '+5%', mtg28: '7.10%', reit3y: '+28%',
    narr: '<b>生产率繁荣推动企业盈利与r*双升。</b>5%+长端美债使普通住宅继续量缩横盘；AI科技股与数据中心REITs持续吸金，股房剪刀差进一步走阔至 <b>23.8×</b>。' },
  { k: 'crack', name: '2000式AI交棒', p: 18, c: C.violet, ds: 'AI Capex放缓逼出急降息，房产全面接棒',
    path: [22.04, 18.2, 16.4, 15.5], ratio29: 15.5, spx3y: '-12%', hpi3y: '+18%', mtg28: '5.55%', reit3y: '+38%',
    narr: '<b>云巨头削减2027资本开支引发美股估值回撤，但居民28.1%低LTV安然无恙。</b>联储快速降息至3.0%带动房贷降至5.5%附近，重演2000–03年剧烈跷跷板，实体与建筑商大胜。' },
  { k: 'stag', name: '能源滞胀重压', p: 15, c: C.red, ds: '油价冲$125+加息至5%，股房双弱逊于黄金',
    path: [22.04, 20.5, 19.6, 19.2], ratio29: 19.2, spx3y: '-6%', hpi3y: '+4%', mtg28: '7.85%', reit3y: '+6%',
    narr: '<b>霍尔木兹危机升级逼迫沃什加息至5.0%，8%房贷彻底冰封交易。</b>股市杀估值，名义房价靠重置成本撑住但实际购买力继续萎缩；黄金、能源与TIPS为唯一大赢家。' }
];
let scnSel = 0;
function renderScn(animate) {
  const bt = document.getElementById('scnBtns'); if (!bt) return;
  bt.querySelectorAll('.scn-btn').forEach((b, i) => b.classList.toggle('sel', i === scnSel));
  const S = SCN[scnSel];
  const box = (k, v, c) => `<div class="m-box"><div class="k">${k}</div><div class="v" style="color:${c || '#fff'}">${v}</div></div>`;
  document.getElementById('scnMetrics').innerHTML =
    box('2029E 股房比值', S.ratio29.toFixed(1) + '×', S.c) +
    box('3年标普累计回报', S.spx3y, S.spx3y.startsWith('-') ? C.red : C.green) +
    box('3年名义房价涨幅', S.hpi3y, C.cyan) +
    box('2028E 30Y房贷', S.mtg28, parseFloat(S.mtg28) < 6.3 ? C.green : C.orange) +
    box('3年REITs总回报', S.reit3y, C.gold) +
    box('主导轮动方向', `<span style="font-size:17px;font-family:var(--sans);line-height:1.25;display:block">${scnSel === 1 ? '股市 &amp; 算力继续领跑' : scnSel === 3 ? '实物资源 &amp; 黄金避险' : '地产链跑赢宽基'}</span>`);
  document.getElementById('scnNarr').innerHTML = S.narr;
  lineChart(document.querySelector('[data-chart="rotFan"]'), {
    labels: ['2026-12','2027E','2028E','2029E'], yMin: 14, yMax: 25, yStep: 2,
    yFmt: v => v + '×', dur: animate ? 1500 : 600,
    xTicks: ['2026-12','2027E','2028E','2029E'].map((l, i) => ({ i, label: l })), m: { t: 24, r: 108, b: 46, l: 68 },
    refs: [{ y: 15.0, label: '2000峰值 15×', color: 'rgba(255,255,255,.35)' }],
    series: SCN.map((x, i) => ({ name: x.name, data: x.path, color: x.c, width: i === scnSel ? 6 : 2.5, opacity: i === scnSel ? 1 : .32, glow: i === scnSel, dash: i === scnSel ? undefined : '6 6', unit: '×', dec: 2, endLabel: i === scnSel ? true : undefined }))
  });
}
function initScn() {
  const bt = document.getElementById('scnBtns'); if (!bt || bt.children.length) return;
  SCN.forEach((S, i) => {
    const b = document.createElement('button'); b.className = 'scn-btn'; b.style.setProperty('--c', S.c); b.style.setProperty('--w', S.p + '%');
    b.innerHTML = `<div class="p">${S.p}%</div><div class="nm">${S.name}</div><div class="ds">${S.ds}</div><div class="pb"></div>`;
    b.addEventListener('click', e => { e.stopPropagation(); scnSel = i; renderScn(false); });
    bt.appendChild(b);
  });
  const eRatio = SCN.reduce((a, S) => a + S.p / 100 * S.ratio29, 0);
  document.getElementById('wavg').innerHTML = `<b>概率加权期望 E[2029E]：</b>S&amp;P / Case-Shiller 比值由当前 <b>22.04×</b> 收敛至 <b>${eRatio.toFixed(2)}×</b>——下行收敛（均值回归）概率权重高达 <b>78%</b>（情景1+3+4）。`;
}
CH.rotFan = () => { initScn(); renderScn(true); };

// 27: BoE Fan Charts
function boeChart(host, o) {
  const W = 780, H = 440, m = { t: 24, r: 72, b: 48, l: 62 }, pw = W - m.l - m.r, ph = H - m.t - m.b;
  const { s, defs } = svgRoot(host, W, H);
  const n = o.qtrs.length, X = i => m.l + i * pw / (n - 1), Y = v => m.t + (1 - (v - o.yMin) / (o.yMax - o.yMin)) * ph;
  const cid = uid(); const cr = el('rect', { x: 0, y: 0, width: 0, height: H }, el('clipPath', { id: cid }, defs));
  for (let v = o.yMin; v <= o.yMax + 1e-9; v += o.yStep) { el('line', { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v), class: 'grid' + (v === 0 ? ' zero' : '') }, s); txt(s, m.l - 10, Y(v) + 5, o.yFmt(v), 'axis-y'); }
  o.qtrs.forEach((q, i) => { if (i % 2 === 0 || i === n - 1) txt(s, X(i), m.t + ph + 28, q, 'axis-x', { style: 'font-size:14px' }); });
  el('line', { x1: X(o.fStart), x2: X(o.fStart), y1: m.t, y2: m.t + ph, stroke: 'rgba(255,255,255,.3)', 'stroke-dasharray': '4 4' }, s);
  txt(s, X(o.fStart) + 8, m.t + 18, '预测区间 →', 'band-label');
  if (o.ref != null) el('line', { x1: m.l, x2: W - m.r, y1: Y(o.ref), y2: Y(o.ref), class: 'ref', stroke: C.gold }, s);
  const g = el('g', { 'clip-path': `url(#${cid})` }, s);
  [[o.lo90, o.hi90, .14], [o.lo70, o.hi70, .24], [o.lo50, o.hi50, .36]].forEach(([lo, hi, op]) => {
    const topPts = hi.map((v, k) => `${k ? 'L' : 'M'}${X(o.fStart + k).toFixed(1)},${Y(v).toFixed(1)}`).join('');
    const botPts = [...lo].reverse().map((v, k) => `L${X(n - 1 - k).toFixed(1)},${Y(v).toFixed(1)}`).join('');
    el('path', { d: topPts + botPts + 'Z', fill: o.color, 'fill-opacity': op }, g);
  });
  el('path', { d: o.hist.map((v, i) => (i ? 'L' : 'M') + X(i).toFixed(1) + ',' + Y(v).toFixed(1)).join(''), stroke: '#fff', 'stroke-width': 4, fill: 'none', class: 'glow' }, g);
  el('path', { d: o.mode.map((v, k) => (k ? 'L' : 'M') + X(o.fStart + k).toFixed(1) + ',' + Y(v).toFixed(1)).join(''), stroke: o.color, 'stroke-width': 4, 'stroke-dasharray': '8 6', fill: 'none' }, g);
  txt(s, X(n - 1) + 8, Y(o.mode[o.mode.length - 1]) + 5, o.yFmt(o.mode[o.mode.length - 1]), 'end-label', { fill: o.color });
  tween(1900, p => cr.setAttribute('width', W * p), 200, easeIO);
}

CH.boeRatio = h => boeChart(h, {
  qtrs: ['2019','2020','2021','2022','2023','2024','2025','2026','2027E','2028E','2029E'],
  hist: [15.2, 16.0, 17.1, 13.1, 15.3, 18.2, 20.9, 22.04], fStart: 7, color: C.gold, yMin: 12, yMax: 26, yStep: 2, ref: 15.0,
  yFmt: v => v.toFixed(1) + '×',
  mode: [22.04, 21.4, 20.6, 19.8], lo50: [22.04, 20.4, 19.0, 18.2], hi50: [22.04, 22.2, 22.0, 21.6],
  lo70: [22.04, 19.3, 17.6, 16.6], hi70: [22.04, 22.8, 23.0, 23.0], lo90: [22.04, 17.8, 15.8, 14.8], hi90: [22.04, 23.5, 24.0, 24.5]
});

CH.boeRealHpi = h => boeChart(h, {
  qtrs: ['21Q4','22Q4','23Q4','24Q4','25Q4','26Q3','27Q2E','27Q4E','28Q4E','29Q4E'],
  hist: [11.8, -0.5, 2.2, 1.5, -1.2, -1.6], fStart: 5, color: C.cyan, yMin: -6, yMax: 14, yStep: 2, ref: 0,
  yFmt: v => (v > 0 ? '+' : '') + v.toFixed(1) + '%',
  mode: [-1.6, -0.6, 0.8, 2.1, 2.4], lo50: [-1.6, -1.5, -0.4, 0.8, 1.1], hi50: [-1.6, 0.2, 1.9, 3.2, 3.6],
  lo70: [-1.6, -2.3, -1.4, -0.3, 0.0], hi70: [-1.6, 0.9, 2.8, 4.3, 4.8], lo90: [-1.6, -3.4, -2.6, -1.6, -1.2], hi90: [-1.6, 1.8, 4.0, 5.8, 6.2]
});

/* ---------------- Count-ups, Thermometers, Pills ---------------- */
function countUps(slide) {
  slide.querySelectorAll('[data-count]').forEach((e, k) => {
    const tgt = parseFloat(e.dataset.count), dec = +e.dataset.dec || 0, sep = e.dataset.sep;
    e.textContent = (0).toFixed(dec);
    tween(1550, p => { const v = tgt * p; e.textContent = sep ? Math.round(v).toLocaleString('en-US') : v.toFixed(dec); }, 380 + k * 60);
  });
  slide.querySelectorAll('.tri-bar i').forEach((e, k) => {
    e.style.transition = 'none'; e.style.left = '0%'; void e.offsetWidth; e.style.transition = '';
    setTimeout(() => e.style.left = e.dataset.pos + '%', 380 + Math.floor(k / 3) * 90);
  });
  slide.querySelectorAll('.pill').forEach((e, k) => {
    if (!e.children.length) for (let i = 0; i < 5; i++) e.appendChild(document.createElement('span'));
    [...e.children].forEach(sp => sp.className = '');
    [...e.children].forEach((sp, i) => { if (i < +e.dataset.v) setTimeout(() => sp.className = 'on ' + e.dataset.c, 420 + k * 90 + i * 70); });
  });
  renderSparks(slide);
  if (slide.querySelector('#heChart')) initUnfreeze();
}

/* ---------------- Ticker & Topbar ---------------- */
const TICK = [
  ['标普500','7,401 (12/2)','up'], ['Case-Shiller','335.75 (+2.1% 名义)','gd'], ['实际房价同比','−1.6% (连跌16月)','dn'],
  ['S&P/房价比值','22.04× 历史极值','gd'], ['二手房销量','3.75M (2010年新低)','cy'], ['中位房价','$416,700',''],
  ['30Y房贷','7.21%','dn'], ['10Y美债','5.06%','dn'], ['MBS利差','~215bp','or'],
  ['<5%存量按揭','65.6% (49.1% <4%)','gd'], ['家庭房屋净值','$35.8T (LTV 28.1%)','up'], ['家庭股票','$74.0T (1.49×房产)','cy'],
  ['AI Capex','$230B/季','up'], ['沃什联储','3.75–4.00% (12月~96%加息)','gd']
];
const tk = document.getElementById('ticker');
if (tk) { const one = TICK.map(t => `<span><b>${t[0]}</b><em class="${t[2]}" style="font-style:normal">${t[1]}</em></span>`).join(''); tk.innerHTML = one + one; }

const CHAPTERS = [
  { label: '00 · 开篇', idx: 0 },
  { label: '一 · 历史实证', idx: 5 },
  { label: '二 · 底层逻辑', idx: 12 },
  { label: '三 · 周期诊断', idx: 19 },
  { label: '四 · 轮动剧本', idx: 24 },
  { label: '收官顺序', idx: 29 }
];
const topbar = document.getElementById('topbar');
CHAPTERS.forEach(ch => {
  const b = document.createElement('button'); b.className = 'ch-pill'; b.textContent = ch.label;
  b.onclick = e => { e.stopPropagation(); go(ch.idx); };
  topbar.appendChild(b);
});
document.querySelectorAll('[data-jump]').forEach(elJ => elJ.addEventListener('click', e => { e.stopPropagation(); go(+elJ.dataset.jump); }));

/* ---------------- Notes, Presenter, Overview, Laser ---------------- */
let notesMode = 'zh';
const modeNames = { zh: '模式：仅中文讲稿 [Z]', both: '模式：中英双语 (中文 + EN) [Z]', en: 'Mode: English Only [Z]' };
function updateNotesDOM() {
  const sl = slides[cur]; if (!sl) return;
  const en = sl.querySelector('.notes')?.innerHTML || '';
  const zh = sl.querySelector('.notes-zh')?.innerHTML || '';
  document.getElementById('notesSlideTitle').textContent = `${cur + 1}/${slides.length} · ${sl.dataset.title || ''}`;
  document.getElementById('notesLangToggle').textContent = modeNames[notesMode];
  const body = document.getElementById('notesBody');
  if (notesMode === 'zh') body.innerHTML = `<div style="color:#bfe7ff">${zh}</div>`;
  else if (notesMode === 'en') body.innerHTML = `<div>${en}</div>`;
  else body.innerHTML = `<div style="color:#bfe7ff">${zh}</div><div class="zh-note">${en}</div>`;
  syncPresenter();
}
function cycleLang() { notesMode = notesMode === 'zh' ? 'both' : notesMode === 'both' ? 'en' : 'zh'; updateNotesDOM(); }
document.getElementById('notesLangToggle')?.addEventListener('click', e => { e.stopPropagation(); cycleLang(); });
document.getElementById('btnNotes')?.addEventListener('click', e => { e.stopPropagation(); document.getElementById('notes').classList.toggle('on'); });
document.getElementById('btnLang')?.addEventListener('click', e => { e.stopPropagation(); document.getElementById('notes').classList.add('on'); cycleLang(); });

const laser = document.getElementById('laser');
function toggleLaser() { document.body.classList.toggle('laser-on'); }
document.getElementById('btnLaser')?.addEventListener('click', e => { e.stopPropagation(); toggleLaser(); });
addEventListener('mousemove', e => { if (document.body.classList.contains('laser-on')) { laser.style.left = e.clientX + 'px'; laser.style.top = e.clientY + 'px'; } });

let cur = -1, t0 = null, presenter = null;
slides.forEach(sl => { sl.querySelectorAll('.rv').forEach((e, i) => e.style.setProperty('--i', i)); sl._frags = [...sl.querySelectorAll('.frag')]; sl._fi = 0; });
function fit() { const k = Math.min(innerWidth / W0, innerHeight / H0); stage.style.transform = `translate(-50%,-50%) scale(${k})`; }
addEventListener('resize', fit); fit();

function activate(sl) {
  sl.querySelectorAll('.rv').forEach(e => { e.style.animation = 'none'; void e.offsetWidth; e.style.animation = ''; });
  sl.querySelectorAll('[data-chart]').forEach(hst => { const f = CH[hst.dataset.chart]; if (f) setTimeout(() => f(hst), 280); });
  countUps(sl);
}

function go(n, fromBack) {
  n = Math.max(0, Math.min(slides.length - 1, n)); if (n === cur) return;
  if (t0 === null && n > 0) t0 = Date.now();
  slides.forEach((s, i) => { s.classList.toggle('active', i === n); s.classList.toggle('past', i < n); });
  const sl = slides[n];
  if (fromBack) { sl._frags.forEach(f => f.classList.add('on')); sl._fi = sl._frags.length; }
  else { sl._frags.forEach(f => f.classList.remove('on')); sl._fi = 0; }
  cur = n; activate(sl);
  document.getElementById('progress').style.width = ((n + 1) / slides.length * 100) + '%';
  document.getElementById('hudNum').textContent = String(n + 1).padStart(2, '0') + ' / ' + slides.length;
  document.getElementById('hudSec').textContent = sl.dataset.section || '';
  updateNotesDOM();
  history.replaceState(null, '', '#' + (n + 1));
  BG.setHue(n);
  document.querySelectorAll('.ov').forEach((o, i) => o.classList.toggle('cur', i === n));
  let activeCh = 0; CHAPTERS.forEach((c, i) => { if (n >= c.idx) activeCh = i; });
  topbar.querySelectorAll('.ch-pill').forEach((b, i) => b.classList.toggle('on', i === activeCh));
}
function next() { const sl = slides[cur]; if (sl._fi < sl._frags.length) { sl._frags[sl._fi++].classList.add('on'); syncPresenter(); } else go(cur + 1); }
function prev() { const sl = slides[cur]; if (sl._fi > 0) { sl._frags[--sl._fi].classList.remove('on'); syncPresenter(); } else go(cur - 1, true); }

const ov = document.getElementById('overview');
slides.forEach((s, i) => {
  const d = document.createElement('div'); d.className = 'ov';
  d.innerHTML = `<div class="on2">${String(i + 1).padStart(2, '0')}</div><div class="os">${s.dataset.section || ''}</div><div class="ot">${s.dataset.title || ''}</div>`;
  d.onclick = () => { ov.classList.remove('on'); go(i); };
  ov.appendChild(d);
});

function openPresenter() {
  presenter = window.open('', 'presenter', 'width=1080,height=800');
  if (!presenter) return;
  presenter.document.write(`<html><head><title>演讲者双屏提词器 (中文 · EN)</title><style>
    body{background:#05070d;color:#edf2ff;font:18px/1.6 "PingFang SC",-apple-system,sans-serif;padding:28px 34px;margin:0}
    #clk{font:700 60px Menlo,monospace;color:#f5c451} #num{color:#4fd1ff;font:700 15px Menlo,monospace;letter-spacing:.12em}
    #t{font:700 30px "PingFang SC",sans-serif;margin:6px 0 16px}
    .box{font-size:20px;line-height:1.65;background:#0a1020;border:1px solid #1e2b4d;border-radius:14px;padding:20px 24px;margin-bottom:14px}
    .zh{color:#bfe7ff;border-color:#26496e} #nx{margin-top:14px;color:#8f9ab8;font-size:16px}
    button{background:#13203d;color:#fff;border:1px solid #2a3a66;border-radius:10px;padding:10px 18px;font-size:15px;margin-right:8px;cursor:pointer}
  </style></head><body>
    <div style="display:flex;justify-content:space-between;align-items:center"><div><div id="num"></div><div id="t"></div></div><div id="clk">00:00</div></div>
    <div class="box zh" id="nZh"></div><div class="box" id="nEn"></div><div id="nx"></div>
    <div style="margin-top:16px"><button id="bp">◀ 上一页</button><button id="bn">下一页 ▶</button><button id="br">重置计时</button></div>
  </body></html>`);
  presenter.document.close();
  presenter.document.getElementById('bp').onclick = () => prev();
  presenter.document.getElementById('bn').onclick = () => next();
  presenter.document.getElementById('br').onclick = () => { t0 = Date.now(); };
  presenter.addEventListener('keydown', onKey);
  syncPresenter();
}
function syncPresenter() {
  if (!presenter || presenter.closed || cur < 0) return;
  const d = presenter.document, sl = slides[cur], nx = slides[cur + 1];
  d.getElementById('num').textContent = `第 ${cur + 1} / ${slides.length} 页 · ${sl.dataset.section || ''}`;
  d.getElementById('t').textContent = sl.dataset.title || '';
  d.getElementById('nZh').innerHTML = sl.querySelector('.notes-zh')?.innerHTML || '';
  d.getElementById('nEn').innerHTML = sl.querySelector('.notes')?.innerHTML || '';
  d.getElementById('nx').textContent = nx ? '下一页 → ' + (nx.dataset.title || '') : '演讲结束';
}
setInterval(() => {
  const s = t0 ? Math.floor((Date.now() - t0) / 1000) : 0;
  const str = String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0');
  document.getElementById('hudClk').textContent = str;
  if (presenter && !presenter.closed) presenter.document.getElementById('clk').textContent = str;
}, 1000);

function onKey(e) {
  if (e.target.tagName === 'INPUT') return;
  const k = e.key;
  if (['ArrowRight','PageDown',' ','Enter','ArrowDown'].includes(k)) { e.preventDefault(); next(); }
  else if (['ArrowLeft','PageUp','ArrowUp','Backspace'].includes(k)) { e.preventDefault(); prev(); }
  else if (k === 'Home') go(0); else if (k === 'End') go(slides.length - 1);
  else if (k === 'o' || k === 'O' || k === 'Escape') { if (k === 'Escape') { ov.classList.remove('on'); document.body.classList.remove('laser-on'); } else ov.classList.toggle('on'); }
  else if (k === 'n' || k === 'N') document.getElementById('notes').classList.toggle('on');
  else if (k === 'z' || k === 'Z') { document.getElementById('notes').classList.add('on'); cycleLang(); }
  else if (k === 'p' || k === 'P') openPresenter();
  else if (k === 'l' || k === 'L') toggleLaser();
  else if (k === 't' || k === 'T') t0 = Date.now();
  else if (k === 'f' || k === 'F') { if (!document.fullscreenElement) document.documentElement.requestFullscreen?.(); else document.exitFullscreen?.(); }
  else if (/^[1-4]$/.test(k) && slides[cur].querySelector('#scnBtns')) { scnSel = +k - 1; renderScn(false); }
}
addEventListener('keydown', onKey);
stage.addEventListener('click', e => { if (e.target.closest('button,input,.chart-host,a,.ov,.ag,.scn-btn')) return; if (e.clientX > innerWidth * 0.25) next(); else prev(); });
let tsx = null; addEventListener('touchstart', e => { tsx = e.touches[0].clientX; }); addEventListener('touchend', e => { if (tsx == null) return; const dx = e.changedTouches[0].clientX - tsx; if (Math.abs(dx) > 50) dx < 0 ? next() : prev(); tsx = null; });

const BG = (() => {
  const cv = document.getElementById('bg'), cx = cv.getContext('2d'); let w, h, dpr = Math.min(2, devicePixelRatio || 1);
  const P = []; let hue = 205, hueT = 205;
  function rs() { w = cv.width = innerWidth * dpr; h = cv.height = innerHeight * dpr; }
  rs(); addEventListener('resize', rs);
  for (let i = 0; i < 64; i++) P.push({ x: Math.random(), y: Math.random(), vx: (Math.random() - .5) * .00022, vy: (Math.random() - .5) * .00022, r: Math.random() * 1.5 + .4 });
  const orbs = [{ x: .2, y: .25, r: .45, s: .00012, a: 0 }, { x: .8, y: .7, r: .5, s: .0001, a: 2 }, { x: .6, y: .15, r: .35, s: .00015, a: 4 }];
  function frame(t) {
    hue += (hueT - hue) * .025; cx.fillStyle = '#04060c'; cx.fillRect(0, 0, w, h);
    orbs.forEach((o, i) => {
      const ox = (o.x + Math.sin(t * o.s + o.a) * .08) * w, oy = (o.y + Math.cos(t * o.s * 1.3 + o.a) * .08) * h, R = o.r * Math.max(w, h);
      const g = cx.createRadialGradient(ox, oy, 0, ox, oy, R); g.addColorStop(0, `hsla(${hue + i * 38},90%,55%,0.105)`); g.addColorStop(1, 'hsla(0,0%,0%,0)');
      cx.fillStyle = g; cx.fillRect(0, 0, w, h);
    });
    cx.strokeStyle = 'rgba(255,255,255,0.024)'; cx.lineWidth = 1; const gs = 80 * dpr;
    cx.beginPath(); for (let x = 0; x < w; x += gs) { cx.moveTo(x, 0); cx.lineTo(x, h); } for (let y = 0; y < h; y += gs) { cx.moveTo(0, y); cx.lineTo(w, y); } cx.stroke();
    P.forEach(p => { p.x += p.vx; p.y += p.vy; if (p.x < 0 || p.x > 1) p.vx *= -1; if (p.y < 0 || p.y > 1) p.vy *= -1; });
    for (let i = 0; i < P.length; i++) {
      const a = P[i]; cx.fillStyle = `hsla(${hue},90%,75%,0.52)`; cx.beginPath(); cx.arc(a.x * w, a.y * h, a.r * dpr, 0, 7); cx.fill();
      for (let j = i + 1; j < P.length; j++) { const b = P[j], dx = (a.x - b.x) * w, dy = (a.y - b.y) * h, d = Math.hypot(dx, dy); if (d < 155 * dpr) { cx.strokeStyle = `hsla(${hue},90%,70%,${0.11 * (1 - d / (155 * dpr))})`; cx.beginPath(); cx.moveTo(a.x * w, a.y * h); cx.lineTo(b.x * w, b.y * h); cx.stroke(); } }
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
  return { setHue(n) { const sec = slides[n].dataset.section || ''; hueT = sec.startsWith('一') ? 196 : sec.startsWith('二') ? 262 : sec.startsWith('三') ? 38 : sec.startsWith('四') ? 45 : sec === '收官' ? 158 : 208; } };
})();

const startAt = parseInt(location.hash.slice(1), 10) - 1;
go(isNaN(startAt) ? 0 : startAt);
})();
