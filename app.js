/* US Housing vs. Equities Observatory — Interactive Client Engine */
(() => {
  'use strict';

  let lang = 'zh';
  let latest = null;
  let historyData = {};
  let vintagesIndex = { vintages: [], latest: '2026-12' };
  let activePillar = 'all';
  let searchQuery = '';

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => [...document.querySelectorAll(sel)];

  const fmtVal = (v, unit, prec = 1) => {
    if (v === null || v === undefined || Number.isNaN(Number(v))) return '—';
    const num = Number(v);
    const str = prec === 0 ? Math.round(num).toLocaleString('en-US') : num.toFixed(prec);
    if (unit === '$T' || unit === '$k') return `$${str}${unit.slice(1)}`;
    if (unit === 'idx' || unit === 'pts') return str;
    if (unit === 'mos') return `${str} 月`;
    return `${str}${unit || ''}`;
  };

  const fmtSigned = (v, unit, prec = 1) => {
    if (v === null || v === undefined || Number.isNaN(Number(v))) return '—';
    const num = Number(v);
    const sign = num > 0 ? '+' : '';
    const str = prec === 0 ? Math.round(num).toLocaleString('en-US') : num.toFixed(prec);
    if (unit === '$T' || unit === '$k') return `${sign}${str} ${unit}`;
    if (unit === 'idx' || unit === 'pts') return `${sign}${str}`;
    if (unit === 'mos') return `${sign}${str} mos`;
    return `${sign}${str}${unit || ''}`;
  };

  function surpriseTag(ind) {
    const z = Number(ind.z_surprise || 0);
    const absZ = Math.abs(z);
    if (absZ >= 1.2) return { cls: z >= 0 ? 'tag-warn' : 'tag-neg', lbl: `Z=${z >= 0 ? '+' : ''}${z.toFixed(2)}` };
    if (absZ >= 0.6) return { cls: 'tag-neutral', lbl: `Z=${z >= 0 ? '+' : ''}${z.toFixed(2)}` };
    return { cls: 'tag-pos', lbl: `Z=${z >= 0 ? '+' : ''}${z.toFixed(2)}` };
  }

  function makeSparklineSVG(pts, color = '#d4af37', width = 220, height = 44) {
    if (!pts || pts.length < 2) return '';
    const vals = pts.map((p) => Number(p.value));
    const min = Math.min(...vals);
    const max = Math.max(...vals);
    const rng = max - min || 1;
    const X = (i) => 4 + (i * (width - 10)) / (vals.length - 1);
    const Y = (v) => height - 5 - ((v - min) / rng) * (height - 12);
    const path = vals.map((v, i) => `${i === 0 ? 'M' : 'L'}${X(i).toFixed(1)},${Y(v).toFixed(1)}`).join('');
    const area = `${path} L${X(vals.length - 1).toFixed(1)},${height} L${X(0).toFixed(1)},${height} Z`;
    const lx = X(vals.length - 1).toFixed(1);
    const ly = Y(vals[vals.length - 1]).toFixed(1);
    return `
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}" style="overflow:visible;">
        <path d="${area}" fill="${color}" fill-opacity="0.14"></path>
        <path d="${path}" fill="none" stroke="${color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></path>
        <circle cx="${lx}" cy="${ly}" r="3.2" fill="${color}"></circle>
      </svg>
    `;
  }

  function renderRatioHistoryChart() {
    const host = $('#ratio-history-chart');
    const pts = latest?.ratio_history || [];
    if (!host || !pts.length) return;
    const W = 1280, H = 250, m = { t: 24, r: 68, b: 36, l: 54 };
    const pw = W - m.l - m.r, ph = H - m.t - m.b;
    const X = (i) => m.l + (i * pw) / (pts.length - 1);
    const Y = (v) => m.t + (1 - v / 26) * ph;
    const path = pts.map((p, i) => `${i === 0 ? 'M' : 'L'}${X(i).toFixed(1)},${Y(p.ratio).toFixed(1)}`).join('');
    const area = `${path} L${X(pts.length - 1).toFixed(1)},${Y(0).toFixed(1)} L${X(0).toFixed(1)},${Y(0).toFixed(1)} Z`;

    const gridLines = [0, 5, 10, 15, 20, 25].map((v) => `
      <line x1="${m.l}" x2="${W - m.r}" y1="${Y(v)}" y2="${Y(v)}" stroke="rgba(148,163,184,0.12)" stroke-width="1" />
      <text x="${m.l - 10}" y="${Y(v) + 4}" fill="#64748b" font-size="11" text-anchor="end" class="mono">${v}×</text>
    `).join('');

    const xTicks = [0, 3, 7, 10, 13, 16, 19, 23].map((idx) => {
      if (!pts[idx]) return '';
      return `<text x="${X(idx)}" y="${H - 10}" fill="#94a3b8" font-size="11" text-anchor="middle" class="mono">${pts[idx].year}</text>`;
    }).join('');

    const callouts = [
      { idx: 7, txt: '2000 科网峰值 15.0×', dy: -16, col: '#38bdf8' },
      { idx: 10, txt: '2006 地产顶 7.0×', dy: 20, col: '#10b981' },
      { idx: 11, txt: '2009 次贷底 5.1×', dy: 20, col: '#ef4444' },
      { idx: 18, txt: '2021 ZIRP 17.1×', dy: -14, col: '#a78bfa' },
      { idx: 23, txt: `${pts[23].ratio.toFixed(2)}×`, dy: -14, col: '#d4af37' }
    ].map((c) => {
      const p = pts[c.idx];
      if (!p) return '';
      return `
        <circle cx="${X(c.idx)}" cy="${Y(p.ratio)}" r="4.5" fill="${c.col}" stroke="#070b12" stroke-width="2" />
        <text x="${X(c.idx)}" y="${Y(p.ratio) + c.dy}" fill="${c.col}" font-size="11.5" font-weight="700" text-anchor="middle">${c.txt}</text>
      `;
    }).join('');

    host.innerHTML = `
      <svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}" style="display:block;">
        ${gridLines}
        <line x1="${m.l}" x2="${W - m.r}" y1="${Y(10.5)}" y2="${Y(10.5)}" stroke="#64748b" stroke-dasharray="5 5" />
        <text x="${W - m.r + 6}" y="${Y(10.5) + 4}" fill="#94a3b8" font-size="10.5">均值 ~10.5×</text>
        <line x1="${m.l}" x2="${W - m.r}" y1="${Y(15.0)}" y2="${Y(15.0)}" stroke="#38bdf8" stroke-dasharray="4 4" opacity="0.7" />
        <text x="${W - m.r + 6}" y="${Y(15.0) + 4}" fill="#38bdf8" font-size="10.5">2000 15.0×</text>
        <path d="${area}" fill="#d4af37" fill-opacity="0.14" />
        <path d="${path}" fill="none" stroke="#d4af37" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
        ${xTicks}
        ${callouts}
      </svg>
    `;
  }

  function renderHeroAndOverview() {
    const inds = latest.indicators;
    const byId = Object.fromEntries(inds.map((i) => [i.id, i]));
    $('#live-status-text').textContent = `Vintage ${latest.meta.vintage} · Cutoff ${latest.meta.cutoff_date} · ${latest.meta.indicator_count} Indicators`;

    const heroStats = [
      { l: lang === 'zh' ? 'S&P 500 / Case-Shiller 比值' : 'S&P 500 / Case-Shiller Ratio', v: `${byId.sp_hpi_ratio.actual.toFixed(2)}×`, s: lang === 'zh' ? '标普 7,401 vs 房价 335.75 · 历史极值' : 'SPX 7,401 vs HPI 335.75 · Record High', col: 'var(--gold)' },
      { l: lang === 'zh' ? 'CPI 平减实际房价同比' : 'Real Home Price YoY', v: `${byId.cs_yoy_real.actual.toFixed(1)}%`, s: lang === 'zh' ? '名义 +2.1% · 连续 16 个月实际阴跌' : 'Nominal +2.1% · 16th straight negative mo.', col: 'var(--ruby)' },
      { l: lang === 'zh' ? '30Y 固定按揭利率' : '30Y Fixed Mortgage Rate', v: `${byId.mortgage_30y.actual.toFixed(2)}%`, s: lang === 'zh' ? '65.6% 存量 <5% · 二手房 3.75M 冰点' : '65.6% below 5% · Existing sales 3.75M', col: 'var(--amber)' },
      { l: lang === 'zh' ? 'Z.1 股票 / 房产市值比' : 'Z.1 Equities / Real Estate', v: `${byId.hh_eq_re_ratio.actual.toFixed(2)}×`, s: lang === 'zh' ? '持股 $74.0T vs 房产 $49.8T (LTV 28.1%)' : '$74.0T equities vs $49.8T RE (28.1% LTV)', col: 'var(--sky)' }
    ];
    $('#hero-metrics').innerHTML = heroStats.map((st) => `
      <div class="hero-stat">
        <div class="hero-stat-label">${st.l}</div>
        <div class="hero-stat-val mono" style="color:${st.col}">${st.v}</div>
        <div class="hero-stat-sub">${st.s}</div>
      </div>
    `).join('');

    renderRatioHistoryChart();

    // Top 5 surprises
    const topIds = latest.top_surprises || [];
    $('#top-surprises-grid').innerHTML = topIds.map((id) => {
      const ind = byId[id];
      if (!ind) return '';
      const tg = surpriseTag(ind);
      const pts = historyData[id] || [];
      return `
        <div class="card card-clickable" data-open-ind="${id}">
          <div class="card-top">
            <div>
              <div class="card-title">${lang === 'zh' ? ind.name_zh : ind.name_en}</div>
              <div class="card-meta mono">${ind.series_id} · ${ind.actual_date}</div>
            </div>
            <span class="tag ${tg.cls} mono">${tg.lbl}</span>
          </div>
          <div class="kpi-row">
            <div class="kpi-actual mono">${fmtVal(ind.actual, ind.unit, ind.precision)}</div>
            <div class="kpi-forecast mono">${lang === 'zh' ? '预期' : 'Est'}: ${fmtVal(ind.prior_forecast, ind.unit, ind.precision)}</div>
          </div>
          <div class="reason-snippet">${lang === 'zh' ? ind.reason_zh : ind.reason_en}</div>
          <div class="sparkline-wrap">${makeSparklineSVG(pts, '#d4af37')}</div>
        </div>
      `;
    }).join('');

    // 10-pillar dashboard
    const dashIds = ['sp500', 'cs_hpi', 'sp_hpi_ratio', 'existing_sales', 'mortgage_30y', 'ust_10y', 'lockin_lt5', 'hh_equities', 'home_equity_share', 'vnq_reits'];
    $('#kpi-sparkline-grid').innerHTML = dashIds.map((id) => {
      const ind = byId[id];
      if (!ind) return '';
      const pts = historyData[id] || [];
      const col = ind.variance >= 0 ? '#10b981' : '#38bdf8';
      return `
        <div class="card card-clickable" data-open-ind="${id}">
          <div class="card-top">
            <div>
              <div class="card-title">${lang === 'zh' ? ind.name_zh : ind.name_en}</div>
              <div class="card-meta mono">${ind.source_agency}</div>
            </div>
            <span class="tag tag-gold mono">${fmtSigned(ind.variance, ind.unit, ind.precision)}</span>
          </div>
          <div class="kpi-row">
            <div class="kpi-actual mono">${fmtVal(ind.actual, ind.unit, ind.precision)}</div>
            <div class="kpi-forecast mono">${lang === 'zh' ? '下期锚' : 'Next'}: ${fmtVal(ind.next_forecast, ind.unit, ind.precision)}</div>
          </div>
          <div class="sparkline-wrap">${makeSparklineSVG(pts, col)}</div>
        </div>
      `;
    }).join('');
  }

  function renderIndicatorsTab() {
    const pillars = latest.pillars || [];
    const pillsHTML = [
      `<button class="filter-pill ${activePillar === 'all' ? 'active' : ''}" data-pillar="all">${lang === 'zh' ? '全部 (24)' : 'All (24)'}</button>`,
      ...pillars.map((p) => `<button class="filter-pill ${activePillar === p.id ? 'active' : ''}" data-pillar="${p.id}">${lang === 'zh' ? p.name_zh : p.name_en}</button>`)
    ].join('');
    $('#pillar-filters').innerHTML = pillsHTML;

    $$('#pillar-filters .filter-pill').forEach((btn) => {
      btn.addEventListener('click', () => {
        activePillar = btn.dataset.pillar;
        renderIndicatorsTab();
      });
    });

    const cols = lang === 'zh'
      ? ['指标名称', '所属支柱', '最新实值', '上期预期', '预期差', 'Z-Score', '下期锚定', '更新日期', '数据源']
      : ['Indicator', 'Pillar', 'Actual', 'Prior Est', 'Variance', 'Z-Score', 'Next Est', 'Date', 'Source'];
    $('#indicators-thead').innerHTML = cols.map((c, i) => `<th class="${i >= 2 && i <= 6 ? 'num-col' : ''}">${c}</th>`).join('');

    const pillarMap = Object.fromEntries(pillars.map((p) => [p.id, lang === 'zh' ? p.name_zh : p.name_en]));
    const q = searchQuery.trim().toLowerCase();
    const filtered = latest.indicators.filter((ind) => {
      if (activePillar !== 'all' && ind.pillar !== activePillar) return false;
      if (!q) return true;
      return (
        ind.name_zh.toLowerCase().includes(q) ||
        ind.name_en.toLowerCase().includes(q) ||
        ind.series_id.toLowerCase().includes(q) ||
        ind.source_agency.toLowerCase().includes(q)
      );
    });

    $('#indicators-tbody').innerHTML = filtered.map((ind) => {
      const tg = surpriseTag(ind);
      return `
        <tr class="clickable-row" data-open-ind="${ind.id}">
          <td>
            <div style="font-weight:600;">${lang === 'zh' ? ind.name_zh : ind.name_en}</div>
            <div class="mono" style="font-size:11px;color:var(--text-muted);">${ind.series_id}</div>
          </td>
          <td><span class="tag tag-neutral">${pillarMap[ind.pillar] || ind.pillar}</span></td>
          <td class="num-col mono" style="font-weight:700;">${fmtVal(ind.actual, ind.unit, ind.precision)}</td>
          <td class="num-col mono" style="color:var(--text-secondary);">${fmtVal(ind.prior_forecast, ind.unit, ind.precision)}</td>
          <td class="num-col mono" style="color:${ind.variance >= 0 ? 'var(--emerald)' : 'var(--ruby)'};">${fmtSigned(ind.variance, ind.unit, ind.precision)}</td>
          <td class="num-col"><span class="tag ${tg.cls} mono">${tg.lbl}</span></td>
          <td class="num-col mono" style="color:var(--gold);">${fmtVal(ind.next_forecast, ind.unit, ind.precision)}</td>
          <td class="mono" style="font-size:12px;color:var(--text-secondary);">${ind.actual_date}</td>
          <td style="font-size:12px;color:var(--text-secondary);">${ind.source_agency}</td>
        </tr>
      `;
    }).join('');
  }

  function renderResearchTab() {
    const cycles = [
      ['1973–1982 (大滞胀)', '两次石油危机 + 通胀预期失控', '名义平滞 / 实际 -50%+', '名义大涨 / 实际稳健微升', '30Y 房贷冲至 18.4%', '<span class="tag tag-gold">实物房产 & 大宗商品</span>'],
      ['1990–1991 (储贷危机)', '海湾战争 + S&L 商业地产坏账', '快速回撤 -20% 后V反', '名义平盘 / 东北加州下跌', '联储降息至 3.0%', '<span class="tag tag-neutral">美股快速夺回领先</span>'],
      ['2000–2003 (科网破裂)', 'TMT 估值刺破 + 格林斯潘降息', '最大回撤 -49%', '名义 +35% / 实际 +24%', '房贷 8.5% → 5.2%', '<span class="tag tag-pos">住宅房产完胜 (跷跷板)</span>'],
      ['2006–2011 (次贷危机)', '高 LTV 次贷违约 + 银行去杠杆', '2007–09 腰斩 -57%', '名义 -27% / 实际 -34%', '0% 利率 + QE1/2', '<span class="tag tag-neg">系统双杀 (美债唯一避险)</span>'],
      ['2012–2021 (QE长牛)', '去杠杆完成 + ZIRP + $5T 刺激', '十年翻近 4 倍 (1,258→4,766)', '2012–21 翻倍 (134→279)', '房贷跌至 2.65% 新低', '<span class="tag tag-pos">股房全面共振大牛市</span>'],
      ['2022–2026 (当下范式)', '+525bp 加息 + 油价 + AI 开支', '22跌-19%后狂飙至 7,401', '名义+20% / 25–26实际 -1.6%', '房贷 7.21% (65.6%锁仓)', '<span class="tag tag-gold">AI 美股 & 算力 REITs</span>']
    ];
    $('#cycles-tbody').innerHTML = cycles.map((r) => `<tr>${r.map((c, idx) => `<td style="${idx === 0 ? 'font-weight:700;' : ''}">${c}</td>`).join('')}</tr>`).join('');

    const mechs = [
      { tag: 'MECHANISM 01', title: '贴现率与现金流久期非对称', body: '5.06% 美债令中位住宅月供从 3% 时的 $1,406 暴增 +85% 至 $2,267；而标普巨头锁低息长债且享有 $230B/季 AI Capex 盈利分子端爆发。', eq: 'uc = (i_m + τ_p)(1 − τ_y) + δ + m − E[π_h]' },
      { tag: 'MECHANISM 02', title: '30年固定按揭“金手铐”效应', body: 'FHFA 显示 65.6% 存量房贷低于 5%（49.1% < 4%），面对 7.21% 市价形成 +321bp 锁定楔子。供需双杀造就 3.75M 冰点销量与名义价格僵持。', eq: 'Wedge = 7.21% − 4.00% = +321bp' },
      { tag: 'MECHANISM 03', title: '双向财富效应与 MPC 非对称', body: 'Z.1 显示家庭持股 $74.0T vs 自住房 $49.8T（1.49× 新高）。房产边际消费倾向 5–9¢/$1 高于股票的 2–3¢/$1，但 AI 股回撤会打击豪宅买盘。', eq: 'MPC_Housing (5–9¢) > MPC_Equity (2–3¢)' },
      { tag: 'MECHANISM 04', title: '71.9% 净值厚垫 vs 沃什缩久期', body: '$35.8T 房屋净值（LTV 仅 28.1%）彻底排除了 2008 式断供；但沃什 SOMA 减少 MBS 持仓使按揭利差维持 ~215bp（常态 ~170bp）。', eq: 'LTV = 14.0 / 49.8 = 28.1% (No Forced Selling)' },
      { tag: 'MECHANISM 05', title: '供给冲击通胀与物理重置成本', body: '11.2%→13.9% 有效关税与建筑人工短缺推高造价，2026 下半年独栋许可下滑自动收缩供应，构筑实体房价长期硬地板。', eq: 'Replacement Cost Floor ↑ → Permits ↓' },
      { tag: 'MECHANISM 06', title: '区域与商业地产 (CRE) 裂变', body: '芝加哥 (+6.9%)、纽约 (+5.8%) 跑赢西雅图 (-1.9%)；AI 数据中心与医疗 REITs 高歌猛进，而老旧 B/C 级写字楼仍在 -42% 深度出清。', eq: 'AI Data Centers (+24%) vs Office CRE (-42%)' }
    ];
    $('#mechanisms-grid').innerHTML = mechs.map((m) => `
      <div class="card">
        <div class="eyebrow">${m.tag}</div>
        <h3 style="font-size:15.5px;margin-bottom:6px;">${m.title}</h3>
        <p style="font-size:13px;color:var(--text-secondary);">${m.body}</p>
        <div class="formula-box mono">${m.eq}</div>
      </div>
    `).join('');

    const forensic = [
      ['S&P / Case-Shiller 比值', '15.0× (股市偏高)', '7.0× (房市泡沫极值)', '<span class="mono" style="color:var(--gold);font-weight:700;">22.04× (现代金融史新高)</span>'],
      ['股市龙头融资结构', '无盈利高PE + 电信举债', '金融与周期高杠杆', '<span style="color:var(--emerald);font-weight:600;">Big-5 科技巨头充沛自由现金流</span>'],
      ['居民房屋净值垫 (LTV)', '~58% 净值 (42% LTV)', '次贷泛滥；09年跌至 ~46%', '<span style="color:var(--emerald);font-weight:700;">71.9% 超厚安全垫 (28.1% LTV)</span>'],
      ['存量按揭利率结构', '7.5–8.5% 浮动/高息重贷', '大量 2/28 ARM 跳息毒贷', '<span style="color:var(--sky);font-weight:600;">65.6% 锁定 &lt;5% 30年固定利率</span>'],
      ['联储与财政政策约束', '通胀温和，降息空间充裕', '通胀回落，可火速降息至0%', '<span style="color:var(--ruby);font-weight:600;">核心PCE &gt;3% + 6.2% 赤字制约宽松</span>'],
      ['随后跨资产演变宿命', '<span class="tag tag-neutral">剧烈跷跷板 (股跌房涨)</span>', '<span class="tag tag-neg">系统性双杀 (股-57%/房-27%)</span>', '<span class="tag tag-gold">温和收敛 / 条件轮动 (非崩盘)</span>']
    ];
    $('#forensic-tbody').innerHTML = forensic.map((r) => `<tr>${r.map((c, i) => `<td style="${i === 0 ? 'font-weight:700;color:var(--text-secondary);' : ''}">${c}</td>`).join('')}</tr>`).join('');

    const stages = [
      { st: 'STAGE 01 · 当下窗口 (2026Q4–27Q1)', t: '公募 REITs & 机构 MBS', d: '高股息与高票息双重保护，同时吃下 P/FFO 估值修复与 AI 算力基建红利（领先实体 9–18 月）。', cls: 'var(--gold)' },
      { st: 'STAGE 02 · 右侧信号 (30Y房贷破6.5%)', t: '住宅建筑商 (XHB) & 家居链', d: '一旦 30Y 房贷向 6.25% 回落，建筑商享受新房替代缺口 + 销量弹性双击（领先实体 6–12 月）。', cls: 'var(--sky)' },
      { st: 'STAGE 03 · 实体解冻 (2027末–2028+)', t: '精选低库存实体优质住宅', d: '待挂牌库存升破 5.5–6.0 个月、月供缺口收窄后，切入正现金流低库存都市圈直投物业。', cls: 'var(--emerald)' }
    ];
    $('#sequence-grid').innerHTML = stages.map((sg) => `
      <div class="card" style="border-top:3px solid ${sg.cls};">
        <div class="eyebrow" style="color:${sg.cls};">${sg.st}</div>
        <h3 style="font-size:16px;margin-bottom:6px;">${sg.t}</h3>
        <p style="font-size:13px;color:var(--text-secondary);">${sg.d}</p>
      </div>
    `).join('');
  }

  function initUnfreezeLab() {
    const presets = [
      { n: '2026-12 冻结现状', u: 5.06, s: 215, inc: 3.8, pe: 22.5 },
      { n: '2027 温和收敛 (45%)', u: 4.35, s: 185, inc: 3.8, pe: 20.5 },
      { n: '2000式 AI 交棒 (18%)', u: 3.75, s: 175, inc: 3.2, pe: 17.5 },
      { n: '高 r* 滞胀高压 (37%)', u: 5.35, s: 225, inc: 4.1, pe: 21.0 }
    ];
    const pBar = $('#sim-presets');
    if (pBar && !pBar.children.length) {
      pBar.innerHTML = presets.map((pr, idx) => `<button type="button" class="preset-btn ${idx === 0 ? 'active' : ''}" data-pidx="${idx}">${pr.n}</button>`).join('');
      $$('#sim-presets .preset-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
          $$('#sim-presets .preset-btn').forEach((b) => b.classList.remove('active'));
          btn.classList.add('active');
          const pr = presets[Number(btn.dataset.pidx)];
          $('#sl-ust').value = pr.u;
          $('#sl-spr').value = pr.s;
          $('#sl-inc').value = pr.inc;
          $('#sl-pe').value = pr.pe;
          drawSim();
        });
      });
      ['#sl-ust', '#sl-spr', '#sl-inc', '#sl-pe'].forEach((id) => $(id).addEventListener('input', drawSim));
    }

    function drawSim() {
      const ust = Number($('#sl-ust').value);
      const spr = Number($('#sl-spr').value);
      const inc = Number($('#sl-inc').value);
      const pe = Number($('#sl-pe').value);
      $('#sl-ust-val').textContent = `${ust.toFixed(2)}%`;
      $('#sl-spr-val').textContent = `${spr}bp`;
      $('#sl-inc-val').textContent = `${inc.toFixed(1)}%`;
      $('#sl-pe-val').textContent = `${pe.toFixed(1)}×`;

      const mtg = ust + spr / 100;
      const wedge = (mtg - 4.0) * 100;
      const unlockPct = Math.max(4, Math.min(48, 36 - (mtg - 5.2) * 11.5));
      const sales = Math.max(3.35, Math.min(5.55, 3.75 + (7.21 - mtg) * 0.72 + (inc - 3.8) * 0.12));
      const realHpi12m = Math.max(-3.5, Math.min(7.5, -1.6 + (7.21 - mtg) * 2.1 + (inc - 3.8) * 0.8));
      const erp = (100 / pe) - ust;
      const spx12m = Math.max(-14, Math.min(18, 6.0 + (erp - 0.5) * 4.5 + (pe < 19 ? 4 : -(pe - 22.5) * 2.2)));
      const reit12m = realHpi12m * 1.4 + 6.5;
      const xhb12m = realHpi12m * 2.1 + 4.5;

      $('#sim-kpis').innerHTML = `
        <div class="hero-stat"><div class="hero-stat-label">隐含 30Y 房贷</div><div class="hero-stat-val mono" style="color:${mtg < 6.25 ? 'var(--emerald)' : 'var(--ruby)'}">${mtg.toFixed(2)}%</div></div>
        <div class="hero-stat"><div class="hero-stat-label">解锁存量比例</div><div class="hero-stat-val mono" style="color:${unlockPct > 18 ? 'var(--emerald)' : 'var(--gold)'}">${unlockPct.toFixed(1)}%</div></div>
        <div class="hero-stat"><div class="hero-stat-label">预测二手房销量</div><div class="hero-stat-val mono" style="color:var(--sky)">${sales.toFixed(2)}M</div></div>
        <div class="hero-stat"><div class="hero-stat-label">股债 ERP 利差</div><div class="hero-stat-val mono" style="color:${erp >= 0 ? 'var(--emerald)' : 'var(--ruby)'}">${erp >= 0 ? '+' : ''}${erp.toFixed(2)}%</div></div>
      `;

      const W = 560, H = 205, m = { t: 22, r: 20, b: 36, l: 46 };
      const pw = W - m.l - m.r, ph = H - m.t - m.b;
      const Y = (v) => m.t + (1 - (v + 15) / 35) * ph;
      const y0 = Y(0);
      const bars = [
        { l: '标普 500', v: spx12m, c: spx12m >= 0 ? '#10b981' : '#ef4444' },
        { l: '公募 REITs', v: reit12m, c: '#d4af37' },
        { l: '建筑商 XHB', v: xhb12m, c: '#a78bfa' },
        { l: '实际房价', v: realHpi12m, c: '#38bdf8' }
      ];
      const slot = pw / bars.length, bw = 56;
      const grid = [-10, 0, 10, 20].map((v) => `
        <line x1="${m.l}" x2="${W - m.r}" y1="${Y(v)}" y2="${Y(v)}" stroke="${v === 0 ? 'rgba(255,255,255,0.35)' : 'rgba(148,163,184,0.12)'}" />
        <text x="${m.l - 8}" y="${Y(v) + 4}" fill="#64748b" font-size="10.5" text-anchor="end" class="mono">${v > 0 ? '+' : ''}${v}%</text>
      `).join('');
      const barSVGs = bars.map((b, i) => {
        const cx = m.l + slot * i + slot / 2;
        const ty = Y(b.v);
        const y = b.v >= 0 ? ty : y0;
        const h = Math.max(3, Math.abs(ty - y0));
        return `
          <rect x="${cx - bw / 2}" y="${y}" width="${bw}" height="${h}" rx="5" fill="${b.c}" fill-opacity="0.88" />
          <text x="${cx}" y="${b.v >= 0 ? ty - 7 : ty + 15}" fill="${b.c}" font-size="11.5" font-weight="700" text-anchor="middle" class="mono">${b.v > 0 ? '+' : ''}${b.v.toFixed(1)}%</text>
          <text x="${cx}" y="${H - 12}" fill="#94a3b8" font-size="11" text-anchor="middle">${b.l}</text>
        `;
      }).join('');
      $('#sim-bar-chart').innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}">${grid}${barSVGs}</svg>`;

      $('#sim-readout').innerHTML = mtg < 6.25
        ? `<strong style="color:var(--emerald);">解冻开关触发：</strong> 30Y 房贷降至 <b>${mtg.toFixed(2)}%</b>（锁息楔子 +${wedge.toFixed(0)}bp），解锁约 <b>${unlockPct.toFixed(0)}%</b> 锁定房源，销量回升至 <b>${sales.toFixed(2)}M</b>，地产链全面跑赢。`
        : `<strong style="color:var(--amber);">锁定僵持状态：</strong> 30Y 房贷 <b>${mtg.toFixed(2)}%</b> 高于 6.25% 解冻阈值（锁息楔子 +${wedge.toFixed(0)}bp），二手房销量承压于 <b>${sales.toFixed(2)}M</b>，优先配置先行的公募 REITs。`;
    }
    drawSim();
  }

  function renderLabTab() {
    initUnfreezeLab();

    const scns = latest.telemetry?.scenarios_2027_2029 || [];
    $('#scenarios-grid').innerHTML = scns.map((sc) => `
      <div class="card">
        <div class="card-top">
          <div class="card-title" style="font-size:15.5px;">${lang === 'zh' ? sc.name_zh : sc.name_en}</div>
          <span class="tag tag-gold mono">${sc.prob}%</span>
        </div>
        <div class="prob-bar-bg"><div class="prob-bar-fill" style="width:${sc.prob}%"></div></div>
        <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:10px 0;font-size:12px;">
          <div><span style="color:var(--text-muted);">2029比值</span><div class="mono" style="font-weight:700;color:var(--gold);">${sc.ratio_2029}</div></div>
          <div><span style="color:var(--text-muted);">3Y标普</span><div class="mono" style="font-weight:700;">${sc.spx_3y}</div></div>
          <div><span style="color:var(--text-muted);">3Y房价</span><div class="mono" style="font-weight:700;">${sc.hpi_3y}</div></div>
          <div><span style="color:var(--text-muted);">28E房贷</span><div class="mono" style="font-weight:700;">${sc.mtg_2028}</div></div>
        </div>
        <p style="font-size:13px;color:var(--text-secondary);">${lang === 'zh' ? sc.playbook_zh : sc.playbook_en}</p>
      </div>
    `).join('');

    const hm = [
      ['标普 500 指数 (宽基)', ['+4% 至 +8%', 'hm-cell-p'], ['+16% 至 +24%', 'hm-cell-pp'], ['-18% 至 -25%', 'hm-cell-m'], ['-8% 至 -15%', 'hm-cell-m'], '<span class="tag tag-gold">3/5 中性 · 减持高PE</span>'],
      ['AI 数据中心 / 基建 REITs', ['+10% 至 +15%', 'hm-cell-pp'], ['+18% 至 +26%', 'hm-cell-pp'], ['-10% 至 -16%', 'hm-cell-m'], ['-2% 至 +4%', 'hm-cell-0'], '<span class="tag tag-pos">5/5 超配 · 跨界桥梁</span>'],
      ['核心公募 REITs (工业/医疗)', ['+10% 至 +14%', 'hm-cell-pp'], ['+5% 至 +9%', 'hm-cell-p'], ['+12% 至 +18%', 'hm-cell-pp'], ['-3% 至 +3%', 'hm-cell-0'], '<span class="tag tag-pos">4/5 超配 · 估值重估</span>'],
      ['住宅建筑商股票 (XHB/ITB)', ['+8% 至 +14%', 'hm-cell-p'], ['-2% 至 +5%', 'hm-cell-0'], ['+18% 至 +28%', 'hm-cell-pp'], ['-12% 至 -18%', 'hm-cell-m'], '<span class="tag tag-gold">3/5 右侧 (盯6.5%)</span>'],
      ['实体住宅地产 (直投/独栋)', ['+3% 至 +6%', 'hm-cell-p'], ['0% 至 +3%', 'hm-cell-0'], ['+8% 至 +13%', 'hm-cell-pp'], ['名义+2% / 实际-2%', 'hm-cell-0'], '<span class="tag tag-gold">3/5 精选低库存区</span>'],
      ['机构 MBS / 5Y–10Y 美债', ['+6% 至 +9%', 'hm-cell-p'], ['+2% 至 +4%', 'hm-cell-0'], ['+14% 至 +20%', 'hm-cell-pp'], ['-4% 至 -8%', 'hm-cell-m'], '<span class="tag tag-pos">4/5 超配 · 高息+凸性</span>'],
      ['传统 B/C 级写字楼 CRE', ['-8% 至 -15%', 'hm-cell-m'], ['-10% 至 -18%', 'hm-cell-m'], ['-15% 至 -25%', 'hm-cell-mm'], ['-15% 至 -28%', 'hm-cell-mm'], '<span class="tag tag-neg">1/5 坚决规避</span>']
    ];
    $('#heatmap-tbody').innerHTML = hm.map((row) => `
      <tr>
        <td style="font-weight:700;">${row[0]}</td>
        <td class="${row[1][1]} mono">${row[1][0]}</td>
        <td class="${row[2][1]} mono">${row[2][0]}</td>
        <td class="${row[3][1]} mono">${row[3][0]}</td>
        <td class="${row[4][1]} mono">${row[4][0]}</td>
        <td>${row[5]}</td>
      </tr>
    `).join('');

    const signposts = [
      ['01', '30Y 房贷利率连续 4 周跌破 6.25%', '金手铐批量解锁；将住宅建筑商 (XHB) 与家居建材股调至最高超配。'],
      ['02', '二手房库存月数升破 6.0 个月 (目前 5.1 月)', '买方市场回归前兆；实体购房谈价权与成交放量窗口正式打开。'],
      ['03', 'Big-5 云巨头中任两家下调 2027 AI Capex 指引', '“2000式交棒 (18%)”触发器；减持科技权重，切入 5Y–10Y 美债与 REITs。'],
      ['04', '沃什 SOMA 放缓 MBS 减持或利差 < 180bp', '按揭融资摩擦消除；房贷可望在不依赖剧烈降息下独立回落 ~40bp。'],
      ['05', '10Y 美债突破 5.35% 且核心 PCE 滞留 > 3.2%', '滞胀红线警报；削减高PE成长股与建筑商，重仓黄金 ($3,567+)、能源与 TIPS。']
    ];
    $('#signposts-grid').innerHTML = signposts.map((sp) => `
      <div class="signpost-item">
        <div class="signpost-num mono">${sp[0]}</div>
        <div>
          <div style="font-weight:700;font-size:14px;">${sp[1]}</div>
          <div style="font-size:12.5px;color:var(--text-secondary);margin-top:3px;">${sp[2]}</div>
        </div>
      </div>
    `).join('');

    $('#models-grid').innerHTML = (latest.models || []).map((md) => `
      <div class="card">
        <div class="eyebrow">${md.id.toUpperCase()}</div>
        <h3 style="font-size:15px;margin-bottom:6px;">${lang === 'zh' ? md.name_zh : md.name_en}</h3>
        <div class="formula-box mono">${md.formula}</div>
        <p style="font-size:12.5px;color:var(--text-secondary);">${lang === 'zh' ? md.summary_zh : md.summary_en}</p>
      </div>
    `).join('');
  }

  async function renderVintageAudit(vid) {
    let data = latest;
    if (vid && vid !== latest.meta.vintage) {
      const resp = await fetch(`./data/vintages/${vid}.json`);
      if (resp.ok) data = await resp.json();
    }
    $('#vintage-meta-badge').textContent = `Cutoff: ${data.meta.cutoff_date} · Updated: ${data.meta.updated_at_utc}`;
    const inds = data.indicators || [];
    const beats = inds.filter((i) => i.variance > 0).length;
    const misses = inds.filter((i) => i.variance < 0).length;
    const liveCnt = inds.filter((i) => i.source_mode.includes('live')).length;
    const maxZ = inds.reduce((a, b) => (Math.abs(b.z_surprise) > Math.abs(a.z_surprise) ? b : a), inds[0]);
    const ratioInd = inds.find((i) => i.id === 'sp_hpi_ratio');

    $('#vintage-summary-cards').innerHTML = [
      { l: '总跟踪指标', v: `${inds.length}`, s: '5 大跨资产支柱' },
      { l: 'FRED 实时直连', v: `${liveCnt}`, s: 'GitHub Actions 自动拉取' },
      { l: '偏强 / 偏弱', v: `${beats} / ${misses}`, s: 'Actual vs Prior Forecast' },
      { l: '最大 Z-Score 偏离', v: maxZ ? `${maxZ.z_surprise >= 0 ? '+' : ''}${maxZ.z_surprise.toFixed(2)}` : '—', s: maxZ ? maxZ.name_zh : '' },
      { l: 'S&P/房价快照', v: ratioInd ? `${ratioInd.actual.toFixed(2)}×` : '—', s: '核心估值锚' }
    ].map((c) => `
      <div class="card">
        <div class="card-meta">${c.l}</div>
        <div class="kpi-actual mono" style="margin:6px 0;">${c.v}</div>
        <div style="font-size:12px;color:var(--text-secondary);">${c.s}</div>
      </div>
    `).join('');

    const cols = ['指标名称', '实际值', '前期模型预期', '预期差', 'Z-Score', '归因摘要'];
    $('#vintage-thead').innerHTML = cols.map((c, i) => `<th class="${i >= 1 && i <= 4 ? 'num-col' : ''}">${c}</th>`).join('');
    $('#vintage-tbody').innerHTML = inds.map((ind) => {
      const tg = surpriseTag(ind);
      return `
        <tr class="clickable-row" data-open-ind="${ind.id}">
          <td style="font-weight:600;">${lang === 'zh' ? ind.name_zh : ind.name_en}</td>
          <td class="num-col mono" style="font-weight:700;">${fmtVal(ind.actual, ind.unit, ind.precision)}</td>
          <td class="num-col mono">${fmtVal(ind.prior_forecast, ind.unit, ind.precision)}</td>
          <td class="num-col mono" style="color:${ind.variance >= 0 ? 'var(--emerald)' : 'var(--ruby)'};">${fmtSigned(ind.variance, ind.unit, ind.precision)}</td>
          <td class="num-col"><span class="tag ${tg.cls} mono">${tg.lbl}</span></td>
          <td style="font-size:12px;color:var(--text-secondary);max-width:460px;">${lang === 'zh' ? ind.reason_zh : ind.reason_en}</td>
        </tr>
      `;
    }).join('');
  }

  function renderHubTab() {
    const sel = $('#vintage-select');
    if (sel && !sel.children.length) {
      const list = vintagesIndex.vintages?.length ? vintagesIndex.vintages : [latest.meta.vintage];
      sel.innerHTML = list.map((v) => `<option value="${v}">${v}</option>`).join('');
      sel.addEventListener('change', () => renderVintageAudit(sel.value));
    }
    renderVintageAudit(sel?.value || latest.meta.vintage);
  }

  function openIndicatorModal(id) {
    const ind = latest.indicators.find((i) => i.id === id);
    if (!ind) return;
    const mod = (latest.models || []).find((m) => m.id === ind.forecast_method_id);
    const pts = historyData[id] || [];

    $('#modal-eyebrow').textContent = `${ind.series_id} · ${ind.source_agency}`;
    $('#modal-title').textContent = lang === 'zh' ? ind.name_zh : ind.name_en;
    $('#modal-subtitle').textContent = `${lang === 'zh' ? ind.name_en : ind.name_zh} · ${lang === 'zh' ? ind.frequency_zh : ind.frequency_en}`;
    $('#modal-stats').innerHTML = [
      { l: '最新实值', v: fmtVal(ind.actual, ind.unit, ind.precision) },
      { l: '上期模型预期', v: fmtVal(ind.prior_forecast, ind.unit, ind.precision) },
      { l: '预期差', v: fmtSigned(ind.variance, ind.unit, ind.precision) },
      { l: '下期定量锚', v: fmtVal(ind.next_forecast, ind.unit, ind.precision) }
    ].map((s) => `
      <div class="hero-stat"><div class="hero-stat-label">${s.l}</div><div class="hero-stat-val mono" style="font-size:18px;">${s.v}</div></div>
    `).join('');

    $('#modal-chart').innerHTML = pts.length >= 2
      ? `<div style="font-size:11.5px;color:var(--text-muted);margin-bottom:6px;" class="mono">HISTORICAL TRAJECTORY (${pts[0].date} → ${pts[pts.length - 1].date})</div>${makeSparklineSVG(pts, '#d4af37', 740, 130)}`
      : '<div style="color:var(--text-muted);font-size:12px;">No multi-period series available.</div>';

    $('#modal-reason').textContent = lang === 'zh' ? ind.reason_zh : ind.reason_en;
    $('#modal-model-box').innerHTML = mod
      ? `<strong>${lang === 'zh' ? mod.name_zh : mod.name_en}</strong><div class="formula-box mono">${mod.formula}</div><div>${lang === 'zh' ? mod.summary_zh : mod.summary_en}</div>`
      : '—';
    $('#modal-source-mode').textContent = `Mode: ${ind.source_mode} · Date: ${ind.actual_date}`;
    $('#modal-source-link').href = ind.source_url || '#';
    $('#indicator-modal').classList.add('open');
  }

  function renderAll() {
    renderHeroAndOverview();
    renderIndicatorsTab();
    renderResearchTab();
    renderLabTab();
    renderHubTab();
  }

  async function boot() {
    try {
      const [latRes, histRes, vinRes] = await Promise.all([
        fetch('./data/latest.json'),
        fetch('./data/history.json'),
        fetch('./data/vintages/index.json')
      ]);
      latest = await latRes.json();
      historyData = await histRes.json();
      vintagesIndex = await vinRes.json();
      renderAll();
    } catch (err) {
      $('#live-status-text').textContent = 'Data load failed — serve via HTTP/GitHub Pages';
      console.error(err);
    }
  }

  // Tab switching
  $$('#main-tabs .tab-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      $$('#main-tabs .tab-btn').forEach((b) => b.classList.remove('active'));
      $$('.tab-panel').forEach((p) => p.classList.remove('active'));
      btn.classList.add('active');
      $(`#panel-${btn.dataset.tab}`)?.classList.add('active');
    });
  });

  // Search input
  $('#indicator-search')?.addEventListener('input', (e) => {
    searchQuery = e.target.value;
    renderIndicatorsTab();
  });

  // Language toggle
  $('#lang-toggle')?.addEventListener('click', () => {
    lang = lang === 'zh' ? 'en' : 'zh';
    if (latest) renderAll();
  });

  // Delegate indicator modal clicks
  document.addEventListener('click', (e) => {
    const el = e.target.closest('[data-open-ind]');
    if (el) openIndicatorModal(el.dataset.openInd);
  });
  $('#modal-close')?.addEventListener('click', () => $('#indicator-modal').classList.remove('open'));
  $('#indicator-modal')?.addEventListener('click', (e) => {
    if (e.target.id === 'indicator-modal') $('#indicator-modal').classList.remove('open');
  });

  boot();
})();
