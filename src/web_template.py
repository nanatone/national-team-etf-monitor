"""Focused 4-Tab First-Hand Data Research Terminal HTML template (v4.2) with zero duplication."""

import json
from typing import Any, Dict, Optional


DASHBOARD_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>国家队 ETF 一手申赎 × 尾盘脉冲 × 汇金底牌 投研终端</title>
<style>
  :root {
    --font-scale: 1;
    /* 默认：暖米羊皮纸护眼配色（Warm Ivory Eye-Care） */
    --bg: #F4F1EA;
    --surface: #FCFBF7;
    --card: #FCFBF7;
    --subcard: #EFECE3;
    --pill: #E4DFD3;
    --text: #1C2430;
    --text-sec: #334155;
    --muted: #526071;
    --border: #D6CFC0;
    --border-strong: #BFB6A4;
    --accent: #1D4ED8;
    --red: #B91C1C;
    --green: #047857;
    --amber: #B45309;
    --purple: #5B21B6;
    --danger-bg: #FEE2E2; --danger-bd: #FCA5A5;
    --ok-bg: #D1FAE5;     --ok-bd: #6EE7B7;
    --warn-bg: #FEF3C7;   --warn-bd: #FCD34D;
    --info-bg: #E0F2FE;   --info-bd: #7DD3FC;
    --shadow: 0 4px 16px rgba(28, 36, 48, 0.05);
  }
  body.theme-green {
    --bg: #E3EDE6; --surface: #F2F7F4; --card: #F2F7F4; --subcard: #D9E7DF; --pill: #C8DBD0;
    --text: #14241B; --text-sec: #263E31; --muted: #3B5246;
    --border: #B8CEBF; --border-strong: #96B5A2; --accent: #0F766E;
  }
  body.theme-dark {
    --bg: #090D16; --surface: #111827; --card: #151E32; --subcard: #1E293B; --pill: #263349;
    --text: #F1F5F9; --text-sec: #CBD5E1; --muted: #94A3B8;
    --border: #2D3B52; --border-strong: #475569; --accent: #3B82F6;
    --red: #F87171; --green: #34D399; --amber: #FBBF24; --purple: #A78BFA;
    --danger-bg: rgba(239,68,68,0.16); --danger-bd: rgba(248,113,113,0.45);
    --ok-bg: rgba(16,185,129,0.16);    --ok-bd: rgba(52,211,153,0.45);
    --warn-bg: rgba(245,158,11,0.16);  --warn-bd: rgba(251,191,36,0.45);
    --info-bg: rgba(14,165,233,0.16);  --info-bd: rgba(56,189,248,0.45);
    --shadow: 0 6px 22px rgba(0, 0, 0, 0.35);
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    background: var(--bg); color: var(--text);
    font-size: calc(14.5px * var(--font-scale)); line-height: 1.6;
    transition: background-color 0.2s, color 0.2s;
  }
  code { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.92em; }
  a { color: var(--accent); text-decoration: none; font-weight: 700; }
  a:hover { text-decoration: underline; }

  /* Compact Unified Sticky Header (Modeled on macro-capex-terminal) */
  .topbar {
    position: sticky; top: 0; z-index: 40;
    background: var(--surface); border-bottom: 2px solid var(--border);
    padding: 9px 20px; box-shadow: var(--shadow);
  }
  .topbar-inner {
    max-width: 1640px; margin: 0 auto;
    display: flex; flex-wrap: wrap; gap: 10px; justify-content: space-between; align-items: center;
  }
  .brand-left { display: flex; align-items: center; gap: 10px; min-width: 0; }
  .live-dot { width: 9px; height: 9px; border-radius: 50%; background: var(--green); flex-shrink: 0; }
  .brand-title { margin: 0; font-size: calc(17.5px * var(--font-scale)); font-weight: 900; letter-spacing: -0.01em; }
  .meta-line { font-size: calc(12px * var(--font-scale)); color: var(--muted); margin-top: 1px; }

  .header-right { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
  .nav-tabs {
    display: inline-flex; background: var(--subcard); padding: 3px;
    border-radius: 11px; border: 1.5px solid var(--border); gap: 3px;
  }
  .tab {
    padding: 6px 13px; border-radius: 8px; border: none; background: transparent;
    color: var(--text-sec); cursor: pointer; font-weight: 800;
    font-size: calc(13px * var(--font-scale)); white-space: nowrap; transition: all 0.15s;
  }
  .tab:hover { color: var(--text); background: var(--pill); }
  .tab.active { background: var(--accent); color: #fff; box-shadow: 0 2px 8px rgba(29,78,216,0.25); }

  select, .tool-btn {
    background: var(--subcard); color: var(--text); border: 1.5px solid var(--border-strong);
    border-radius: 9px; padding: 5px 10px; cursor: pointer;
    font-size: calc(12.5px * var(--font-scale)); font-weight: 700; text-decoration: none; display: inline-flex; align-items: center;
  }
  select:hover, .tool-btn:hover { border-color: var(--accent); text-decoration: none; }
  .guide-btn { background: var(--info-bg); color: var(--accent); border-color: var(--info-bd); }
  .btn-group { display: inline-flex; border-radius: 8px; overflow: hidden; border: 1.5px solid var(--border-strong); }
  .btn-group button {
    border: none; border-right: 1px solid var(--border); background: var(--subcard);
    color: var(--text-sec); padding: 5px 10px; cursor: pointer; font-weight: 700; font-size: calc(12px * var(--font-scale));
  }
  .btn-group button:last-child { border-right: none; }
  .btn-group button.btn-active { background: var(--accent); color: #fff; }

  /* Main Container */
  .wrap { max-width: 1640px; margin: 0 auto; padding: 14px 20px 52px; }
  .panel { display: none; }
  .panel.active { display: block; }

  /* Single-line Formula / Spec Bar (Marked ONCE per page, zero repetition) */
  .spec-bar {
    background: var(--card); border: 1.5px solid var(--border); border-radius: 12px;
    padding: 8px 14px; margin-bottom: 14px; font-size: calc(12.5px * var(--font-scale));
    color: var(--text-sec); display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px;
  }

  /* Cards & Grids */
  .section-box {
    background: var(--card); border: 1.5px solid var(--border); border-radius: 15px;
    padding: 15px 18px; margin-bottom: 15px; box-shadow: var(--shadow);
  }
  .section-head {
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px;
    margin-bottom: 12px; padding-bottom: 8px; border-bottom: 1px solid var(--border);
  }
  .eyebrow { font-size: calc(11.5px * var(--font-scale)); font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; color: var(--accent); }
  .section-title { font-size: calc(16px * var(--font-scale)); font-weight: 900; margin: 2px 0 0; }
  .section-sub { font-size: calc(12px * var(--font-scale)); color: var(--muted); }

  .grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
  .grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
  .grid-4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }
  .grid-broad-top { display: grid; grid-template-columns: 1.55fr 1fr; gap: 14px; margin-bottom: 15px; }

  /* 5-Link Logic Chain Strip */
  .chain-grid {
    display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 9px; margin-bottom: 14px;
  }
  .chain-node {
    background: var(--subcard); border: 1.5px solid var(--border); border-radius: 12px;
    padding: 10px 12px; position: relative;
  }
  .chain-step-lbl { font-size: calc(12px * var(--font-scale)); font-weight: 900; color: var(--accent); }
  .chain-q { font-size: calc(11.5px * var(--font-scale)); color: var(--muted); margin: 2px 0 5px; }
  .chain-read { font-family: ui-monospace, Menlo, Consolas, monospace; font-size: calc(12px * var(--font-scale)); font-weight: 700; margin-bottom: 6px; }

  /* Allocation Bar & Buckets */
  .alloc-bar {
    display: flex; height: 18px; border-radius: 999px; overflow: hidden;
    background: var(--subcard); border: 1px solid var(--border-strong); margin: 8px 0 12px; gap: 2px; padding: 2px;
  }
  .alloc-seg { border-radius: 999px; height: 100%; }
  .sub-card {
    background: var(--subcard); border: 1px solid var(--border); border-radius: 11px; padding: 11px 13px;
  }
  .sub-head { display: flex; justify-content: space-between; align-items: center; gap: 6px; margin-bottom: 4px; }

  /* Segmented Morning Briefing Points (macro-capex-terminal style, zero wall of text) */
  .seg-point {
    background: var(--card); border: 1px solid var(--border); border-radius: 9px;
    padding: 8px 11px; margin-bottom: 7px; font-size: calc(13px * var(--font-scale)); line-height: 1.55;
  }
  .seg-point:last-child { margin-bottom: 0; }
  .seg-head { font-weight: 900; color: var(--accent); }

  /* 6-Dim Hard Rule Cards */
  .rule-card {
    background: var(--subcard); border: 1.5px solid var(--border); border-left-width: 4px;
    border-radius: 12px; padding: 12px 14px; display: flex; flex-direction: column; justify-content: space-between;
  }
  .rule-bullish { border-left-color: var(--red); }
  .rule-warning { border-left-color: var(--amber); }
  .rule-danger  { border-left-color: #7C2D12; }
  .rule-neutral { border-left-color: var(--accent); }
  .rule-reading {
    font-family: ui-monospace, Menlo, Consolas, monospace; font-size: calc(12px * var(--font-scale));
    background: var(--card); border: 1px solid var(--border); border-radius: 7px; padding: 5px 8px; margin: 6px 0; font-weight: 700;
  }

  /* Tables */
  .table-wrap { overflow-x: auto; border-radius: 11px; border: 1px solid var(--border); }
  table { width: 100%; border-collapse: collapse; background: var(--card); font-size: calc(13px * var(--font-scale)); }
  th, td { padding: 8px 10px; border-bottom: 1px solid var(--border); text-align: left; white-space: nowrap; }
  tbody tr:hover { background: var(--subcard); }
  td.wrap-cell { white-space: normal; min-width: 190px; max-width: 320px; line-height: 1.45; }
  th { color: var(--text-sec); font-weight: 800; background: var(--subcard); }
  td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }

  /* Semantic Colors */
  .pos { color: var(--red); font-weight: 800; }
  .neg { color: var(--green); font-weight: 800; }
  .badge { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: calc(11.5px * var(--font-scale)); font-weight: 800; border: 1px solid transparent; }
  .b-bull, .b-high { background: var(--danger-bg); color: var(--red); border-color: var(--danger-bd); }
  .b-warn, .b-med  { background: var(--warn-bg); color: var(--amber); border-color: var(--warn-bd); }
  .b-ok            { background: var(--ok-bg); color: var(--green); border-color: var(--ok-bd); }
  .b-info          { background: var(--info-bg); color: var(--accent); border-color: var(--info-bd); }
  .b-low           { background: var(--card); color: var(--muted); border-color: var(--border); }

  /* Percentile Bars */
  .pctl-bar {
    width: 72px; height: 6px; background: var(--pill); border-radius: 999px;
    display: inline-block; overflow: hidden; vertical-align: middle; margin-right: 5px;
  }
  .pctl-fill { height: 100%; border-radius: 999px; }
  .dual-bar { width: 96px; height: 8px; background: var(--pill); border-radius: 999px; overflow: hidden; display: inline-flex; vertical-align: middle; margin-right: 6px; }

  .hm-strong-in  { background: rgba(220, 38, 38, 0.16); font-weight: 800; }
  .hm-mild-in    { background: rgba(220, 38, 38, 0.07); }
  .hm-strong-out { background: rgba(5, 150, 105, 0.16); font-weight: 800; }
  .hm-mild-out   { background: rgba(5, 150, 105, 0.07); }
  .pulse-cell    { background: var(--warn-bg); border: 1px solid var(--warn-bd); border-radius: 6px; padding: 1px 6px; font-weight: 800; color: var(--amber); }

  .toast {
    position: fixed; bottom: 20px; right: 22px; z-index: 99;
    background: var(--accent); color: #fff; padding: 9px 16px; border-radius: 10px;
    font-weight: 800; box-shadow: var(--shadow); display: none;
  }

  @media (max-width: 1220px) {
    .chain-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .grid-broad-top { grid-template-columns: 1fr; }
    .grid-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .grid-3 { grid-template-columns: 1fr; }
  }
  @media (max-width: 767px) {
    .topbar { padding: 8px 10px; }
    .wrap { padding: 10px 10px 42px; }
    .nav-tabs { width: 100%; overflow-x: auto; }
    .chain-grid, .grid-2, .grid-4 { grid-template-columns: 1fr; }
  }
</style>
</head>
<body>
<header class="topbar">
  <div class="topbar-inner">
    <div class="brand-left">
      <div class="live-dot"></div>
      <div>
        <h1 class="brand-title">国家队 ETF 一手申赎 × 尾盘脉冲 × 汇金底牌 投研终端</h1>
        <div class="meta-line" id="metaLine">正在核验上交所/深交所份额、沪深两融及巨潮定期报告一手数据...</div>
      </div>
    </div>
    <div class="header-right">
      <nav class="nav-tabs">
        <button class="tab active" data-tab="decision">① 核心判断与政策逻辑</button>
        <button class="tab" data-tab="broad">② 宏观测底与宽基申赎</button>
        <button class="tab" data-tab="regime">③ 行业真伪与跨境</button>
        <button class="tab" data-tab="holdings">④ 国家队三层底牌</button>
      </nav>
      <select id="dateSelect" title="回溯近15个交易日快照"></select>
      <button class="tool-btn" id="themeCycleBtn" title="循环切换：暖米护眼 ➔ 豆沙绿 ➔ 极夜黑">🌾 暖米</button>
      <button class="tool-btn" onclick="adjustScale(-0.08)" title="缩小字号">A-</button>
      <button class="tool-btn" onclick="adjustScale(0.08)" title="放大字号">A+</button>
      <a href="./guide.html" target="_blank" rel="noopener" class="tool-btn guide-btn">📖 框架手册 ↗</a>
    </div>
  </div>
</header>

<main class="wrap">
  <div id="tab-decision" class="panel active"></div>
  <div id="tab-broad" class="panel"></div>
  <div id="tab-regime" class="panel"></div>
  <div id="tab-holdings" class="panel"></div>
</main>
<div class="toast" id="toastBox">已复制</div>

<script>
const EMBEDDED_FALLBACK = __EMBEDDED_FALLBACK_JSON__;
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
const fmt = (v, s='', sign=false, digits=2) => (v === null || v === undefined || Number.isNaN(Number(v))) ? '待公布' : ((sign && Number(v) > 0 ? '+' : '') + Number(v).toFixed(digits) + s);
const clsNum = (v) => (v === null || v === undefined || Number(v) === 0) ? '' : (Number(v) > 0 ? 'pos' : 'neg');
const hmClass = (v) => (v === null || v === undefined) ? '' : (v >= 20 ? 'hm-strong-in' : (v > 0 ? 'hm-mild-in' : (v <= -20 ? 'hm-strong-out' : (v < 0 ? 'hm-mild-out' : ''))));
const badgeByStatus = (st) => st === 'bullish' ? 'b-bull' : (st === 'warning' ? 'b-warn' : (st === 'danger' ? 'b-high' : 'b-info'));

let STATIC_STORE = null;
let CURRENT_SNAP = null;
const THEMES = ['ivory', 'green', 'dark'];
const THEME_LABELS = { ivory: '🌾 暖米', green: '🌿 豆沙绿', dark: '🌙 极夜' };

let UI = {
  reportView: 'trading',      // 'trading' | 'advisory'
  broadChartMode: 'total',    // 'total' | 'split'
  broadSortKey: 'score',
  broadSubMatrix: 'cat10d',   // 'cat10d' | 'tail5d'
  quadrantHorizon: '1d',      // '1d' | '5d'
  holdingLayer: 'top10',      // 'top10' | 'structure' | 'stocks'
  showUnchangedHoldings: false,
};

function showToast(msg) {
  const el = document.getElementById('toastBox');
  el.textContent = msg; el.style.display = 'block';
  setTimeout(() => { el.style.display = 'none'; }, 2000);
}

function copyText(txt, label) {
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(txt).then(() => showToast(`✅ 已复制：${label}`));
  } else {
    const ta = document.createElement('textarea');
    ta.value = txt; document.body.appendChild(ta); ta.select();
    document.execCommand('copy'); document.body.removeChild(ta);
    showToast(`✅ 已复制：${label}`);
  }
}

function applyTheme(t) {
  document.body.classList.remove('theme-green', 'theme-dark');
  if (t === 'green') document.body.classList.add('theme-green');
  if (t === 'dark') document.body.classList.add('theme-dark');
  localStorage.setItem('etf_term_theme', t);
  document.getElementById('themeCycleBtn').textContent = THEME_LABELS[t] || '🌾 暖米';
}

window.adjustScale = (delta) => {
  const cur = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--font-scale')) || 1;
  const next = Math.min(1.3, Math.max(0.82, +(cur + delta).toFixed(2)));
  document.documentElement.style.setProperty('--font-scale', next);
  localStorage.setItem('etf_term_scale', next);
};

(function initPrefs() {
  applyTheme(localStorage.getItem('etf_term_theme') || 'ivory');
  const s = localStorage.getItem('etf_term_scale');
  if (s) document.documentElement.style.setProperty('--font-scale', s);
})();

document.getElementById('themeCycleBtn').onclick = () => {
  const cur = localStorage.getItem('etf_term_theme') || 'ivory';
  applyTheme(THEMES[(THEMES.indexOf(cur) + 1) % THEMES.length]);
};

document.querySelectorAll('.tab').forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('tab-' + btn.dataset.tab).classList.add('active');
  };
});

// Segmented point splitter (splits at '：' into bold header + concise evidence, matching macro-capex-terminal)
function renderSegmentedPoints(input) {
  const lines = Array.isArray(input) ? input : String(input || '').split(/\n+/).map(s => s.trim()).filter(Boolean);
  return lines.map(line => {
    const idx = line.indexOf('：');
    if (idx > 0 && idx <= 26) {
      return `<div class="seg-point"><span class="seg-head">${esc(line.slice(0, idx))}：</span>${esc(line.slice(idx + 1))}</div>`;
    }
    return `<div class="seg-point">${esc(line)}</div>`;
  }).join('');
}

function renderSparkSVG(arr, width=82, height=24) {
  if (!arr || arr.length < 2) return '<span style="color:var(--muted)">-</span>';
  const minV = Math.min(...arr), maxV = Math.max(...arr), span = Math.max(1e-6, maxV - minV);
  const pts = arr.map((v, i) => `${(2 + (i / (arr.length - 1)) * (width - 4)).toFixed(1)},${(3 + (1 - (v - minV) / span) * (height - 6)).toFixed(1)}`).join(' ');
  const firstY = 3 + (1 - (arr[0] - minV) / span) * (height - 6);
  const lastY = 3 + (1 - (arr[arr.length - 1] - minV) / span) * (height - 6);
  const col = arr[arr.length - 1] >= arr[0] ? 'var(--red)' : 'var(--green)';
  return `<svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" style="vertical-align:middle;overflow:visible;">
    <line x1="2" y1="${firstY.toFixed(1)}" x2="${width-2}" y2="${firstY.toFixed(1)}" stroke="var(--border-strong)" stroke-dasharray="2,2" stroke-width="1"/>
    <polyline fill="none" stroke="${col}" stroke-width="1.8" points="${pts}"/>
    <circle cx="${width - 2}" cy="${lastY.toFixed(1)}" r="2.3" fill="${col}"/>
  </svg>`;
}

// ==================== TAB 1: 核心判断与四环逻辑链 ====================
function renderDecision(snap) {
  const br = snap.briefing || {};
  const chain = br.logic_chain || [];
  const alloc = br.allocation_plan || {buckets: []};
  const mr = br.morning_reports || {};
  const rules = br.hard_rules || [];

  const chainHtml = chain.map(c => `
    <div class="chain-node">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">
        <span class="chain-step-lbl">${esc(c.step)}</span>
        <span class="badge ${badgeByStatus(c.status)}">${esc(c.conclusion)}</span>
      </div>
      <div class="chain-q">${esc(c.question)}</div>
      <div class="chain-read">${esc(c.reading)}</div>
    </div>
  `).join('');

  const segColors = ['#1D4ED8', '#DC2626', '#059669', '#64748B'];
  const allocSegs = (alloc.buckets || []).map((bk, i) =>
    `<div class="alloc-seg" style="width:${bk.weight}%;background:${segColors[i % segColors.length]}" title="${esc(bk.bucket)} ${bk.weight}%"></div>`
  ).join('');

  const bucketCards = (alloc.buckets || []).map((bk, i) => `
    <div class="sub-card" style="border-top:3px solid ${segColors[i % segColors.length]}">
      <div class="sub-head">
        <span style="font-size:calc(11.5px * var(--font-scale));color:var(--muted);font-weight:800;">${esc(bk.tag)}</span>
        <span style="font-weight:900;font-family:monospace;font-size:calc(15px * var(--font-scale));color:var(--accent);">${bk.weight}%</span>
      </div>
      <div style="font-weight:900;margin-bottom:3px;">${esc(bk.bucket)}</div>
      <div style="font-size:calc(12px * var(--font-scale));font-weight:700;margin-bottom:3px;">标的：${esc(bk.candidates)}</div>
      <div style="font-size:calc(12px * var(--font-scale));color:var(--muted);">${esc(bk.rationale)}</div>
    </div>
  `).join('');

  const activeRep = UI.reportView === 'trading' ? (mr.trading_perspective || {}) : (mr.advisory_perspective || {});
  const copyPayload = encodeURIComponent(
    `${activeRep.title || ''}\n\n【今日一手边际增量】\n${activeRep.core_marginal_change || ''}\n\n【逻辑链推导与表态】\n${activeRep.transmission_logic || ''}\n\n【落地纪律】\n${(activeRep.action_instructions || []).join('\n')}`
  );

  const rulesHtml = rules.map(r => `
    <div class="rule-card rule-${esc(r.status)}">
      <div>
        <div class="sub-head">
          <span style="font-weight:900;font-size:calc(14px * var(--font-scale));">${esc(r.dimension)}</span>
          <span class="badge ${badgeByStatus(r.status)}">${esc(r.status_label)}</span>
        </div>
        <div style="font-size:calc(11.5px * var(--font-scale));color:var(--muted);">触发阈值：<code>${esc(r.trigger_condition)}</code></div>
        <div class="rule-reading">当前读数：${esc(r.current_reading)}</div>
      </div>
      <div style="font-size:calc(12.5px * var(--font-scale));color:var(--text-sec);border-top:1px solid var(--border);padding-top:6px;">
        ${esc(r.action_instruction)}
      </div>
    </div>
  `).join('');

  const pr = snap.policy_radar || {items: []};
  const policyCards = (pr.items || []).slice(0, 4).map(p => {
    const tCls = p.tier === 'TOP_STATE' ? 'b-bull' : (p.tier === 'MINISTRY_TOOL' ? 'b-info' : 'b-ok');
    const fCls = badgeByStatus(p.flow_status);
    return `<div class="sub-card" style="display:flex;flex-direction:column;justify-content:space-between;border-left:4px solid ${p.tier === 'TOP_STATE' ? 'var(--red)' : 'var(--accent)'}">
      <div>
        <div class="sub-head">
          <span class="badge ${tCls}">${esc(p.tier_label || p.authority)}</span>
          <span style="font-size:11.5px;color:var(--muted);font-family:monospace;">${esc(p.pub_date)} ${p.source_url ? `<a href="${esc(p.source_url)}" target="_blank" rel="noopener">原文↗</a>` : ''}</span>
        </div>
        <div style="font-weight:900;font-size:calc(14px * var(--font-scale));margin:4px 0 5px;line-height:1.45;">${esc(p.title)}</div>
        <div style="font-size:calc(12.5px * var(--font-scale));color:var(--text-sec);line-height:1.55;">${esc(p.core_signal)}</div>
      </div>
      <div style="margin-top:8px;padding-top:6px;border-top:1px dashed var(--border);display:flex;justify-content:space-between;align-items:center;gap:6px;">
        <span style="font-size:11.5px;color:var(--muted);font-weight:700;">盘后ETF一级份额实锤核验：</span>
        <span class="badge ${fCls}">${esc(p.flow_verification || '')}</span>
      </div>
    </div>`;
  }).join('');

  document.getElementById('tab-decision').innerHTML = `
    <div class="section-box" style="border-left:5px solid var(--accent);">
      <div class="section-head">
        <div>
          <div class="eyebrow">Five-Link First-Hand Logic Chain ➔ Position Sizing</div>
          <h2 class="section-title">五环一手证据推导链 · 最终仓位判定：<span style="color:var(--red)">权益 ${alloc.equity_target_pct ?? 55}%</span> : <span style="color:var(--muted)">机动现金 ${alloc.cash_reserve_pct ?? 45}%</span>（${esc(alloc.stance_label || '')}）</h2>
        </div>
      </div>
      <div class="chain-grid">${chainHtml}</div>
      <div class="alloc-bar">${allocSegs}</div>
      <div class="grid-4">${bucketCards}</div>
    </div>

    <div class="section-box">
      <div class="section-head">
        <div>
          <div class="eyebrow">Major State Policy & Regulatory Signal Radar × ETF Creation Verification</div>
          <h2 class="section-title">国家重大政策与高层定调雷达（交叉核验：政策出炉后真金去哪了？）</h2>
        </div>
        <span class="section-sub">${esc(pr.summary || '')}</span>
      </div>
      <div class="grid-2">${policyCards || '<div style="color:var(--muted)">暂无近期重大政策记录</div>'}</div>
    </div>

    <div class="section-box">
      <div class="section-head">
        <div>
          <div class="eyebrow">Dynamic First-Hand Morning Synthesis</div>
          <h2 class="section-title">${esc(activeRep.title || '今日一手数据核心判断')}</h2>
        </div>
        <div style="display:flex;gap:8px;align-items:center;">
          <div class="btn-group">
            <button class="${UI.reportView === 'trading' ? 'btn-active' : ''}" onclick="setReportView('trading')">📈 交易实战视角</button>
            <button class="${UI.reportView === 'advisory' ? 'btn-active' : ''}" onclick="setReportView('advisory')">🏛️ 周期与投顾视角</button>
          </div>
          <button class="tool-btn" onclick="copyText(decodeURIComponent('${copyPayload}'), '今日核心判断全文')">📋 复制全文</button>
        </div>
      </div>
      <div class="grid-3">
        <div class="sub-card">
          <div style="font-weight:900;color:var(--accent);margin-bottom:8px;">📌 1. 三大一手边际增量（只看实锤变化）</div>
          ${renderSegmentedPoints(activeRep.core_marginal_change)}
        </div>
        <div class="sub-card">
          <div style="font-weight:900;color:var(--amber);margin-bottom:8px;">🧭 2. 因果传导链与鲜明多空表态</div>
          ${renderSegmentedPoints(activeRep.transmission_logic)}
        </div>
        <div class="sub-card">
          <div style="font-weight:900;color:var(--green);margin-bottom:8px;">⚡ 3. 三步落地纪律（买谁·避谁·何时取消）</div>
          ${renderSegmentedPoints(activeRep.action_instructions)}
        </div>
      </div>
    </div>

    <div class="section-box" style="margin-bottom:0;">
      <div class="section-head">
        <div>
          <div class="eyebrow">6-Dimension Quantitative Trigger Engine</div>
          <h2 class="section-title">六维硬逻辑量化触发器（明确统计窗口与百分位标尺）</h2>
        </div>
        <span class="section-sub">注：总市值/M2、ERP、三因子公式与微观套利原理见右上角《📖 框架手册》</span>
      </div>
      <div class="grid-3">${rulesHtml}</div>
    </div>
  `;
}
window.setReportView = (v) => { UI.reportView = v; renderDecision(CURRENT_SNAP); };

// ==================== TAB 2: 宽基申赎与两融脉冲 ====================
function renderResonance20dSVG(t20, mode) {
  const series = (t20 && t20.series) || [];
  if (series.length < 2) return '<div style="color:var(--muted)">历史序列不足</div>';
  const w = 720, h = 215, padL = 48, padR = 46, padT = 18, padB = 28;
  const plotW = w - padL - padR, plotH = h - padT - padB;
  const zeroY = padT + plotH * 0.56;
  const maxBar = Math.max(30, ...series.flatMap(s => [Math.abs(s.net_inflow_yi || 0), Math.abs(s.large_cap_yi || 0), Math.abs(s.smid_growth_yi || 0)]));
  const barScale = (plotH * 0.44) / maxBar;
  const stepX = plotW / series.length;
  const bw = Math.max(8, Math.min(22, stepX * 0.58));

  const benchVals = series.map(s => s.bench_close).filter(Boolean);
  const bMin = Math.min(...benchVals) * 0.992, bMax = Math.max(...benchVals) * 1.008, bSpan = Math.max(0.01, bMax - bMin);
  const yBench = (v) => padT + (1 - (v - bMin) / bSpan) * plotH;

  let barsSvg = '';
  series.forEach((s, i) => {
    const cx = padL + (i + 0.5) * stepX;
    if (mode === 'split') {
      const vL = s.large_cap_yi || 0, vS = s.smid_growth_yi || 0;
      const hL = Math.max(2, Math.abs(vL) * barScale), hS = Math.max(2, Math.abs(vS) * barScale);
      barsSvg += `<rect x="${(cx - bw/2).toFixed(1)}" y="${(vL >= 0 ? zeroY - hL : zeroY).toFixed(1)}" width="${(bw/2 - 1).toFixed(1)}" height="${hL.toFixed(1)}" rx="2" fill="#1D4ED8"><title>${s.trade_date} 300+50: ${fmt(vL,'亿',true,1)}</title></rect>`;
      barsSvg += `<rect x="${(cx + 1).toFixed(1)}" y="${(vS >= 0 ? zeroY - hS : zeroY).toFixed(1)}" width="${(bw/2 - 1).toFixed(1)}" height="${hS.toFixed(1)}" rx="2" fill="#DC2626"><title>${s.trade_date} 500/1000/双创: ${fmt(vS,'亿',true,1)}</title></rect>`;
    } else {
      const v = s.net_inflow_yi;
      if (v !== null && v !== undefined) {
        const bh = Math.max(3, Math.abs(v) * barScale), y = v >= 0 ? zeroY - bh : zeroY;
        barsSvg += `<rect x="${(cx - bw/2).toFixed(1)}" y="${y.toFixed(1)}" width="${bw.toFixed(1)}" height="${bh.toFixed(1)}" rx="2.5" fill="${v >= 0 ? 'var(--red)' : 'var(--green)'}" opacity="0.84"><title>${s.trade_date} 净申购: ${fmt(v,'亿',true,1)}</title></rect>`;
        if (Math.abs(v) >= maxBar * 0.32 || i === series.length - 1) {
          barsSvg += `<text x="${cx.toFixed(1)}" y="${(v >= 0 ? y - 4 : y + bh + 11).toFixed(1)}" fill="var(--text)" font-size="10" font-weight="800" text-anchor="middle">${v>0?'+':''}${v.toFixed(0)}</text>`;
        }
      }
    }
    if (i % Math.max(1, Math.floor(series.length / 6)) === 0 || i === series.length - 1) {
      barsSvg += `<text x="${cx.toFixed(1)}" y="${h - 7}" fill="var(--muted)" font-size="10.5" text-anchor="middle">${esc(s.trade_date.slice(4))}</text>`;
    }
  });

  const linePts = series.map((s, i) => s.bench_close ? `${(padL + (i + 0.5) * stepX).toFixed(1)},${yBench(s.bench_close).toFixed(1)}` : null).filter(Boolean).join(' ');
  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;display:block;">
    <line x1="${padL}" y1="${zeroY.toFixed(1)}" x2="${w - padR}" y2="${zeroY.toFixed(1)}" stroke="var(--border-strong)" stroke-dasharray="3,3"/>
    <text x="${padL - 5}" y="${zeroY + 4}" fill="var(--muted)" font-size="10.5" text-anchor="end">0亿</text>
    <text x="${padL - 5}" y="${padT + 9}" fill="var(--muted)" font-size="10.5" text-anchor="end">+${maxBar.toFixed(0)}亿</text>
    <text x="${w - padR + 4}" y="${padT + 9}" fill="#D97706" font-size="10.5">300ETF ${bMax.toFixed(2)}</text>
    <text x="${w - padR + 4}" y="${h - padB}" fill="#D97706" font-size="10.5">${bMin.toFixed(2)}</text>
    ${barsSvg}
    ${linePts ? `<polyline fill="none" stroke="#D97706" stroke-width="2.3" points="${linePts}"/>` : ''}
  </svg>`;
}

function renderMarginCompactSVG(mh) {
  const series = (mh && mh.series) || [];
  if (series.length < 2) return '';
  const vals = series.flatMap(x => [x.rzrqye_yi, x.ma20_yi]).filter(Boolean);
  const minV = Math.min(...vals) * 0.996, maxV = Math.max(...vals) * 1.004, span = Math.max(1, maxV - minV);
  const w = 440, h = 115, padL = 46, padR = 10, padT = 10, padB = 20;
  const xAt = (i) => padL + (i / (series.length - 1)) * (w - padL - padR);
  const yAt = (v) => padT + (1 - (v - minV) / span) * (h - padT - padB);
  const pts = series.map((s, i) => `${xAt(i).toFixed(1)},${yAt(s.rzrqye_yi).toFixed(1)}`).join(' ');
  const maPts = series.map((s, i) => s.ma20_yi ? `${xAt(i).toFixed(1)},${yAt(s.ma20_yi).toFixed(1)}` : null).filter(Boolean).join(' ');
  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;display:block;margin-top:6px;">
    <line x1="${padL}" y1="${padT}" x2="${w-padR}" y2="${padT}" stroke="var(--border)" stroke-dasharray="2,2"/>
    <line x1="${padL}" y1="${h-padB}" x2="${w-padR}" y2="${h-padB}" stroke="var(--border)" stroke-dasharray="2,2"/>
    <text x="${padL-4}" y="${padT+8}" fill="var(--muted)" font-size="10" text-anchor="end">${maxV.toFixed(0)}</text>
    <text x="${padL-4}" y="${h-padB}" fill="var(--muted)" font-size="10" text-anchor="end">${minV.toFixed(0)}</text>
    ${maPts ? `<polyline fill="none" stroke="#D97706" stroke-width="1.8" stroke-dasharray="4,3" points="${maPts}"/>` : ''}
    <polyline fill="none" stroke="var(--accent)" stroke-width="2.2" points="${pts}"/>
  </svg>`;
}

function renderCapM2HistorySVG(ma) {
  const series = (ma && ma.monthly_cap_m2_series) || [];
  if (series.length < 6) return '<div style="color:var(--muted)">暂无长周期总市值/M2序列</div>';
  const vals = series.map(x => x.cap_m2_ratio);
  const minV = Math.min(0.20, ...vals) * 0.96, maxV = Math.max(0.45, ...vals) * 1.03, span = maxV - minV;
  const w = 680, h = 215, padL = 46, padR = 20, padT = 18, padB = 28;
  const xAt = (i) => padL + (i / (series.length - 1)) * (w - padL - padR);
  const yAt = (v) => padT + (1 - (v - minV) / span) * (h - padT - padB);

  const pts = series.map((s, i) => `${xAt(i).toFixed(1)},${yAt(s.cap_m2_ratio).toFixed(1)}`).join(' ');
  const y028 = yAt(0.28).toFixed(1), y042 = yAt(0.42).toFixed(1);
  const step = Math.max(1, Math.floor(series.length / 7));
  const xTicks = series.map((s, i) => (i % step === 0 || i === series.length - 1) ? `<text x="${xAt(i).toFixed(1)}" y="${h-7}" fill="var(--muted)" font-size="10.5" text-anchor="middle">${esc(s.ym)}</text>` : '').join('');
  const last = series[series.length - 1];
  const lx = xAt(series.length - 1).toFixed(1), ly = yAt(last.cap_m2_ratio).toFixed(1);

  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;display:block;">
    <rect x="${padL}" y="${y028}" width="${w - padL - padR}" height="${Math.max(4, h - padB - Number(y028)).toFixed(1)}" fill="rgba(5,150,105,0.10)"/>
    <line x1="${padL}" y1="${y028}" x2="${w - padR}" y2="${y028}" stroke="var(--green)" stroke-width="1.5" stroke-dasharray="4,3"/>
    <text x="${padL + 6}" y="${Number(y028) - 4}" fill="var(--green)" font-size="10.5" font-weight="800">0.28 历史铁底带（2015救市B反0.278 / 2022.04底0.255 / 2024汇金底0.224）</text>
    <line x1="${padL}" y1="${y042}" x2="${w - padR}" y2="${y042}" stroke="var(--red)" stroke-width="1.3" stroke-dasharray="4,3"/>
    <text x="${padL + 6}" y="${Number(y042) - 4}" fill="var(--red)" font-size="10.5" font-weight="700">0.42 货币估值过热警戒线</text>
    <text x="${padL - 5}" y="${y028}" fill="var(--muted)" font-size="10" text-anchor="end">0.28</text>
    <text x="${padL - 5}" y="${y042}" fill="var(--muted)" font-size="10" text-anchor="end">0.42</text>
    ${xTicks}
    <polyline fill="none" stroke="var(--accent)" stroke-width="2.3" points="${pts}"/>
    <circle cx="${lx}" cy="${ly}" r="4" fill="var(--red)"/>
    <text x="${Number(lx) - 8}" y="${Number(ly) - 7}" fill="var(--red)" font-size="11" font-weight="900" text-anchor="end">当前 ${last.cap_m2_ratio.toFixed(3)}</text>
  </svg>`;
}

function renderMacdMiniSVG(histArr) {
  if (!histArr || histArr.length < 3) return '';
  const w = 130, h = 32, midY = 16;
  const maxAbs = Math.max(0.01, ...histArr.map(Math.abs));
  const bw = (w - 6) / histArr.length;
  const bars = histArr.map((v, i) => {
    const bh = Math.max(2, Math.abs(v) / maxAbs * 13);
    const y = v >= 0 ? midY - bh : midY;
    return `<rect x="${(3 + i * bw).toFixed(1)}" y="${y.toFixed(1)}" width="${Math.max(2, bw - 1.5).toFixed(1)}" height="${bh.toFixed(1)}" fill="${v >= 0 ? 'var(--red)' : 'var(--green)'}"/>`;
  }).join('');
  return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" style="vertical-align:middle;"><line x1="0" y1="${midY}" x2="${w}" y2="${midY}" stroke="var(--border-strong)"/>${bars}</svg>`;
}

function renderBroad(snap) {
  const b = snap.broad || {};
  const t20 = snap.trend_20d || {};
  const mh = snap.margin_history || {};
  const ma = snap.macro_anchors || {};
  const macd = ma.macd || {};
  const mLatest = mh.latest || {};
  const mPctl = mh.percentile_1y;
  const mCol = (mPctl !== null && mPctl <= 30) ? 'var(--green)' : ((mPctl !== null && mPctl >= 85) ? 'var(--red)' : 'var(--accent)');

  const sortedSignals = [...(b.signals || [])].sort((a, z) => (Number(z[UI.broadSortKey] ?? -99999)) - (Number(a[UI.broadSortKey] ?? -99999)));

  const broadRows = sortedSignals.map(s => {
    const cls = s.level === '高确信护盘' ? 'b-high' : (s.level === '中等关注' ? 'b-med' : 'b-low');
    const tailTxt = s.tail_share_pct !== null && s.tail_share_pct !== undefined
      ? `${s.tail_share_pct.toFixed(1)}% (${s.tail_volume_ratio ? s.tail_volume_ratio.toFixed(1)+'x' : '-'})` : '-';
    const tailHtml = s.tail_pulse ? `<span class="pulse-cell">⚡ ${esc(tailTxt)}</span>` : esc(tailTxt);
    const inflow1d = s.share_anomaly ? '拆分剔除' : fmt(s.est_net_inflow_yi, '亿', true, 1);
    const pPctl = s.price_percentile, aPctl = s.amount_percentile;
    const pCol = (pPctl !== null && pPctl <= 25) ? 'var(--green)' : ((pPctl !== null && pPctl >= 85) ? 'var(--red)' : 'var(--accent)');
    return `<tr>
      <td><code>${esc(s.ts_code)}</code><br/><span style="font-size:11px;color:var(--muted)">${esc(s.category)}</span></td>
      <td><strong>${esc(s.name)}</strong></td>
      <td class="num ${clsNum(s.pct_chg)}"><strong>${esc(fmt(s.pct_chg, '%', true))}</strong><br/><span style="font-size:11px;color:var(--muted)">${esc(fmt(s.close, '', false, 3))}</span></td>
      <td>${renderSparkSVG(s.spark_10d)}</td>
      <td class="num"><strong>${esc(fmt(s.amount_yi, '亿'))}</strong> (${esc(fmt(s.volume_ratio, 'x'))})<br/><span style="font-size:11px;color:var(--muted)">1Y成交分位 ${aPctl !== null && aPctl !== undefined ? aPctl.toFixed(0)+'%' : '-'}</span></td>
      <td class="num">${tailHtml}</td>
      <td class="num ${s.share_anomaly ? '' : clsNum(s.est_net_inflow_yi)}"><strong>${esc(inflow1d)}</strong></td>
      <td class="num ${clsNum(s.inflow_5d_yi)}">${esc(fmt(s.inflow_5d_yi, '亿', true, 1))}</td>
      <td class="num ${clsNum(s.inflow_20d_yi)}">${esc(fmt(s.inflow_20d_yi, '亿', true, 1))}</td>
      <td class="num ${clsNum(s.premium_pct)}">${esc(fmt(s.premium_pct, '%', true))}</td>
      <td>
        <span class="pctl-bar"><span class="pctl-fill" style="width:${Math.min(100, pPctl||0)}%;background:${pCol}"></span></span>
        <strong>${pPctl !== null && pPctl !== undefined ? pPctl.toFixed(0)+'%' : '-'}</strong>
        <div style="font-size:11px;color:var(--muted)">距1Y高点 ${esc(fmt(s.drawdown_1y_pct, '%', true, 1))}</div>
      </td>
      <td class="num"><strong>${Number(s.score).toFixed(1)}</strong><br/><span class="badge ${cls}">${esc(s.level)}</span></td>
      <td class="wrap-cell">${esc(s.diagnosis)}</td>
    </tr>`;
  }).join('');

  // Auxiliary matrix switch (10d category flow vs 5d tail pulse) — zero duplicate bloat
  let subMatrixHtml = '';
  if (UI.broadSubMatrix === 'cat10d') {
    const mat = snap.category_matrix || {categories: [], rows: []};
    const cols = mat.categories || [];
    const mRows = [...(mat.rows || [])].reverse().map(r => {
      const cells = cols.map(c => {
        const v = (r.by_category || {})[c];
        return `<td class="num ${hmClass(v)} ${clsNum(v)}">${esc(fmt(v, '', true, 1))}</td>`;
      }).join('');
      return `<tr><td><code>${esc(r.trade_date)}</code></td><td class="num ${hmClass(r.total_yi)} ${clsNum(r.total_yi)}"><strong>${esc(fmt(r.total_yi, '亿', true, 1))}</strong></td>${cells}</tr>`;
    }).join('');
    subMatrixHtml = `<table><thead><tr><th>交易日</th><th class="num">核心宽基合计</th>${cols.map(c => `<th class="num">${esc(c)}</th>`).join('')}</tr></thead><tbody>${mRows}</tbody></table>`;
  } else {
    const tm = snap.tail_5d_matrix || {dates: [], rows: []};
    const tDates = tm.dates || [];
    const tRows = (tm.rows || []).map(r => {
      const cells = (r.cells || []).map(c => {
        if (c.tail_share_pct === null || c.tail_share_pct === undefined) return '<td class="num" style="color:var(--muted)">-</td>';
        const txt = `${c.tail_share_pct.toFixed(1)}% (${c.tail_volume_ratio ? c.tail_volume_ratio.toFixed(1)+'x' : '-'})`;
        return `<td class="num">${c.tail_pulse ? `<span class="pulse-cell">⚡ ${esc(txt)}</span>` : esc(txt)}</td>`;
      }).join('');
      return `<tr><td><code>${esc(r.ts_code)}</code></td><td><strong>${esc(r.name)}</strong></td><td>${esc(r.category)}</td><td class="num"><strong>${r.pulse_days_5d}</strong> 天</td>${cells}</tr>`;
    }).join('');
    subMatrixHtml = `<table><thead><tr><th>代码</th><th>名称</th><th>指数</th><th class="num">5日脉冲次数</th>${tDates.map(d => `<th class="num">${esc(d.slice(4))}</th>`).join('')}</tr></thead><tbody>${tRows}</tbody></table>`;
  }

  const landmarksStr = (ma.landmarks || []).map(l => `${l.label}:${l.cap_m2_ratio}`).join(' ｜ ');

  document.getElementById('tab-broad').innerHTML = `
    <div class="spec-bar">
      <span>📐 <strong>百分位统计窗口全透明：</strong><code>总市值/M2</code> = 近12年(${ma.cap_m2_window_days || 2892}日)分位 ｜ <code>沪深300 ERP</code> = 近3年(${ma.erp_window_days || 728}日)分位 ｜ <code>价格/成交/两融</code> = 近1年(243~250日)分位</span>
      <span>🔬 <strong>一级确权公式：</strong><code>净申购(亿) = Δ交易所份额 × 单位净值NAV</code></span>
    </div>

    <div class="grid-4" style="margin-bottom:15px;">
      <div class="sub-card" style="border-top:3px solid var(--green);">
        <div class="sub-head">
          <span style="font-weight:900;">① 沪深总市值 / M2（货币铁底尺）</span>
          <span class="badge b-ok">12Y分位 ${ma.cap_m2_percentile_12y ?? '-'}%</span>
        </div>
        <div style="font-size:calc(21px * var(--font-scale));font-weight:900;font-family:monospace;margin:3px 0;">
          ${ma.cap_m2_ratio ?? '-'} <span style="font-size:12px;color:var(--muted);font-weight:700;">(近5日低 ${ma.min_5d_cap_m2_ratio ?? '-'} ｜ 流通/M2 ${ma.float_m2_ratio ?? '-'})</span>
        </div>
        <div style="font-size:calc(11.5px * var(--font-scale));color:var(--muted);line-height:1.5;">
          沪深主指市值 ${ma.mkt_cap_trillion ?? '-'}万亿 ÷ 央行M2 ${ma.m2_trillion ?? '-'}万亿。<br/>
          <strong>历史大底坐标：</strong>${esc(landmarksStr || '2015.08:0.278 ｜ 2022.04:0.255')}
        </div>
      </div>

      <div class="sub-card" style="border-top:3px solid var(--red);">
        <div class="sub-head">
          <span style="font-weight:900;">② 沪深300 股债风险溢价 ERP</span>
          <span class="badge b-bull">3Y分位 ${ma.erp_percentile_3y ?? '-'}%</span>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;margin:3px 0;">
          <span style="font-size:calc(21px * var(--font-scale));font-weight:900;font-family:monospace;">${ma.csi300_erp !== null && ma.csi300_erp !== undefined ? ma.csi300_erp.toFixed(2)+'%' : '-'}</span>
          ${renderSparkSVG(ma.erp_spark_10d, 78, 24)}
        </div>
        <div style="font-size:calc(11.5px * var(--font-scale));color:var(--muted);line-height:1.5;">
          公式：<code>1/PE(${ma.csi300_pe_ttm ?? '-'}x) - 10Y国债(${ma.cn10y_yield ?? '-'}%)</code>（PB ${ma.csi300_pb ?? '-'}x）。<br/>
          含义：<code>≥5.7%</code> 为险资与汇金大举锁仓赔率线，<code>≤3.8%</code> 止盈。
        </div>
      </div>

      <div class="sub-card" style="border-top:3px solid var(--amber);">
        <div class="sub-head">
          <span style="font-weight:900;">③ 沪深300 磨底技术结构 (MACD)</span>
          <span class="badge ${Number(macd.hist || 0) > 0 ? 'b-bull' : 'b-info'}">${esc((macd.status_label || '').split('·')[0])}</span>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;margin:4px 0;">
          <span style="font-family:monospace;font-weight:900;font-size:calc(14px * var(--font-scale));">MACD柱: <span class="${clsNum(macd.hist)}">${macd.hist ?? '-'}</span></span>
          ${renderMacdMiniSVG(macd.hist_spark_15d)}
        </div>
        <div style="font-size:calc(11.5px * var(--font-scale));color:var(--muted);line-height:1.5;">
          <code>DIFF:${macd.diff ?? '-'} / DEA:${macd.dea ?? '-'}</code> ｜ 自由换手 ${ma.csi300_turnover_f ?? '-'}% (3Y分位 ${ma.turnover_percentile_3y ?? '-'}%)。<br/>
          解答“磨底墨迹”：大底必经缩量二次回踩+绿柱缩短翻红确认市场底。
        </div>
      </div>

      <div class="sub-card" style="border-top:3px solid var(--accent);">
        <div class="sub-head">
          <span style="font-weight:900;">④ 两融杠杆 & M1-M2 活化锚</span>
          <span class="badge ${mPctl !== null && mPctl <= 35 ? 'b-ok' : 'b-info'}">两融1Y分位 ${mPctl !== null && mPctl !== undefined ? mPctl.toFixed(0)+'%' : '-'}</span>
        </div>
        <div style="font-size:calc(19px * var(--font-scale));font-weight:900;font-family:monospace;margin:3px 0;">
          ${esc(fmt(mLatest.rzrqye_yi, '亿', false, 0))} <span style="font-size:12px;" class="${clsNum(mh.vs_ma20_pct)}">(较20日均 ${esc(fmt(mh.vs_ma20_pct, '%', true))})</span>
        </div>
        <div style="font-size:calc(11.5px * var(--font-scale));color:var(--muted);line-height:1.5;">
          1Y区间 ${mh.min_1y_yi ?? '-'}~${mh.max_1y_yi ?? '-'}亿 ｜ 央行 <code>M1-M2剪刀差 ${ma.m1_m2_scissors ?? '-'}%</code>。<br/>
          含义：两融负乖离=杠杆浮筹已清洗；M1-M2收窄=定期存款向活期活化。
        </div>
      </div>
    </div>

    <div class="grid-2" style="margin-bottom:15px;">
      <div class="section-box" style="margin-bottom:0;">
        <div class="section-head">
          <div>
            <h2 class="section-title">2015–2026（12年）沪深总市值 / M2 历史铁底坐标图</h2>
            <div class="section-sub">${esc(ma.cap_m2_verdict || '')}</div>
          </div>
        </div>
        ${renderCapM2HistorySVG(ma)}
      </div>

      <div class="section-box" style="margin-bottom:0;">
        <div class="section-head">
          <div>
            <h2 class="section-title">近 ${t20.days || 20} 日宽基一级净申购(柱) × 沪深300价格(橙线)共振图</h2>
            <div class="section-sub">20日累计 <strong>${esc(fmt(t20.cum_20d_inflow_yi, '亿元', true, 1))}</strong>（${t20.positive_days_20d || 0}/${t20.total_valid_days_20d || 0} 天净流入）</div>
          </div>
          <div class="btn-group">
            <button class="${UI.broadChartMode === 'total' ? 'btn-active' : ''}" onclick="setBroadChart('total')">宽基合计</button>
            <button class="${UI.broadChartMode === 'split' ? 'btn-active' : ''}" onclick="setBroadChart('split')">300/50 vs 中小创</button>
          </div>
        </div>
        ${renderResonance20dSVG(t20, UI.broadChartMode)}
      </div>
    </div>

    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">10 只核心宽基 ETF 一手申赎、尾盘脉冲与 1 年分位全维表</h2>
          <div class="section-sub">右侧近10日曲线虚线为10日前基准价；收盘1Y分位 ≤25% 绿条代表底部高赔率安全垫</div>
        </div>
        <div class="btn-group">
          <button class="${UI.broadSortKey === 'score' ? 'btn-active' : ''}" onclick="setBroadSort('score')">按综合分</button>
          <button class="${UI.broadSortKey === 'est_net_inflow_yi' ? 'btn-active' : ''}" onclick="setBroadSort('est_net_inflow_yi')">按当日净申购</button>
          <button class="${UI.broadSortKey === 'inflow_5d_yi' ? 'btn-active' : ''}" onclick="setBroadSort('inflow_5d_yi')">按5日净申购</button>
          <button class="${UI.broadSortKey === 'tail_share_pct' ? 'btn-active' : ''}" onclick="setBroadSort('tail_share_pct')">按尾盘占比</button>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr>
            <th>代码/指数</th><th>名称</th><th class="num">涨跌幅/收盘</th><th>近10日走势</th>
            <th class="num">成交额(20日量比)</th><th class="num">14:30-14:55尾盘</th>
            <th class="num">当日净申购</th><th class="num">5日累计</th><th class="num">20日累计</th>
            <th class="num">IOPV溢价</th><th>收盘价1Y分位</th><th class="num">护盘分</th><th>一手确权诊断</th>
          </tr></thead>
          <tbody>${broadRows}</tbody>
        </table>
      </div>
    </div>

    <div class="section-box" style="margin-bottom:0;">
      <div class="section-head">
        <div>
          <h2 class="section-title">多日轮动与尾盘切片辅助核验矩阵</h2>
          <div class="section-sub">按需切换查看【近10日六大宽基指数资金迁移】或【近5日 14:30→14:55 尾盘脉冲明细】</div>
        </div>
        <div class="btn-group">
          <button class="${UI.broadSubMatrix === 'cat10d' ? 'btn-active' : ''}" onclick="setBroadSub('cat10d')">近10日分指数净申购(亿)</button>
          <button class="${UI.broadSubMatrix === 'tail5d' ? 'btn-active' : ''}" onclick="setBroadSub('tail5d')">近5日尾盘30分钟切片</button>
        </div>
      </div>
      <div class="table-wrap">${subMatrixHtml}</div>
    </div>
  `;
}
window.setBroadChart = (m) => { UI.broadChartMode = m; renderBroad(CURRENT_SNAP); };
window.setBroadSort  = (k) => { UI.broadSortKey = k; renderBroad(CURRENT_SNAP); };
window.setBroadSub   = (s) => { UI.broadSubMatrix = s; renderBroad(CURRENT_SNAP); };

// ==================== TAB 3: 行业真伪与跨境校准 ====================
function renderQuadrantSVG(points, horizon) {
  const valid = (points || []).filter(p => {
    const x = horizon === '5d' ? p.pct_5d : p.pct_1d;
    const y = horizon === '5d' ? p.inflow_5d_yi : p.inflow_1d_yi;
    return x !== null && x !== undefined && y !== null && y !== undefined;
  });
  if (!valid.length) return '<div style="color:var(--muted)">暂无有效象限数据</div>';

  const w = 660, h = 300, pad = 42;
  const maxX = Math.max(4, ...valid.map(p => Math.abs(horizon === '5d' ? p.pct_5d : p.pct_1d))) * 1.15;
  const maxY = Math.max(15, ...valid.map(p => Math.abs(horizon === '5d' ? p.inflow_5d_yi : p.inflow_1d_yi))) * 1.15;
  const cx = w / 2, cy = h / 2;
  const xAt = (v) => cx + (v / maxX) * (w / 2 - pad);
  const yAt = (v) => cy - (v / maxY) * (h / 2 - pad);

  const dots = valid.map((p, idx) => {
    const xv = horizon === '5d' ? p.pct_5d : p.pct_1d;
    const yv = horizon === '5d' ? p.inflow_5d_yi : p.inflow_1d_yi;
    const px = xAt(xv), py = yAt(yv);
    const r = Math.max(4.5, Math.min(12, Math.sqrt(p.amount_yi || 5) * 1.05));
    const col = (yv >= 1 && xv >= 0.3) ? '#DC2626' : ((yv <= -1 && xv >= 2) ? '#D97706' : (yv >= 1 ? '#059669' : '#64748B'));
    const shortName = p.name.replace(/华泰柏瑞|易方达|华夏|南方|嘉实|国泰|国联安|博时|ETF/g, '');
    const dy = (idx % 2 === 0) ? -r - 4 : r + 11;
    return `<g>
      <circle cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="${r.toFixed(1)}" fill="${col}" fill-opacity="0.8" stroke="#fff" stroke-width="1.2">
        <title>${p.name}(${p.ts_code}) 涨跌:${fmt(xv,'%',true)} 净申购:${fmt(yv,'亿',true,1)}</title>
      </circle>
      <text x="${px.toFixed(1)}" y="${(py + dy).toFixed(1)}" font-size="10" font-weight="700" fill="var(--text)" text-anchor="middle">${esc(shortName)}</text>
    </g>`;
  }).join('');

  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;display:block;border:1px solid var(--border);border-radius:10px;background:var(--subcard);">
    <rect x="${cx}" y="${pad/2}" width="${w/2 - pad/2}" height="${cy - pad/2}" fill="rgba(220,38,38,0.06)"/>
    <rect x="${cx}" y="${cy}" width="${w/2 - pad/2}" height="${h/2 - pad/2}" fill="rgba(245,158,11,0.10)"/>
    <rect x="${pad/2}" y="${pad/2}" width="${cx - pad/2}" height="${cy - pad/2}" fill="rgba(5,150,105,0.06)"/>
    <line x1="${pad/2}" y1="${cy}" x2="${w - pad/2}" y2="${cy}" stroke="var(--border-strong)" stroke-width="1.4"/>
    <line x1="${cx}" y1="${pad/2}" x2="${cx}" y2="${h - pad/2}" stroke="var(--border-strong)" stroke-width="1.4"/>
    <text x="${w - pad}" y="${pad - 4}" fill="var(--red)" font-size="11" font-weight="800" text-anchor="end">右上 Q1：量价申赎共振（真主升）</text>
    <text x="${pad}" y="${pad - 4}" fill="var(--green)" font-size="11" font-weight="800">左上 Q2：逆势逢跌托底（护盘吸筹）</text>
    <text x="${w - pad}" y="${h - 12}" fill="var(--amber)" font-size="11" font-weight="800" text-anchor="end">右下 Q3：大涨却净赎回（诱多派发陷阱！）</text>
    <text x="${pad}" y="${h - 12}" fill="var(--muted)" font-size="11" font-weight="700">左下 Q4：价跌份额流出（观望）</text>
    ${dots}
  </svg>`;
}

function renderRegime(snap) {
  const r = snap.regime || {};
  const qs = ((snap.briefing || {}).quadrant_summary) || {groups: {}, points: []};
  const g = qs.groups || {};

  const sRows = (r.sector_items || []).map(s => {
    const qCol = s.flow_quadrant === 'Q1_RESONANCE' ? 'b-bull' : (s.flow_quadrant === 'Q3_DIVERGENCE_TRAP' ? 'b-warn' : (s.flow_quadrant === 'Q2_DIP_SUPPORT' ? 'b-ok' : 'b-low'));
    const inflow = s.share_anomaly ? '拆分剔除' : fmt(s.est_net_inflow_yi, '亿', true, 2);
    const pPctl = s.price_percentile, aPctl = s.amount_percentile;
    return `<tr>
      <td><code>${esc(s.ts_code)}</code></td><td><strong>${esc(s.name)}</strong></td><td>${esc(s.category)}</td>
      <td class="num ${clsNum(s.pct_chg)}"><strong>${esc(fmt(s.pct_chg, '%', true))}</strong></td>
      <td class="num ${clsNum(s.pct_5d)}">${esc(fmt(s.pct_5d, '%', true))}</td>
      <td>${renderSparkSVG(s.spark_10d)}</td>
      <td class="num">${esc(fmt(s.amount_yi, '亿'))} (${esc(fmt(s.volume_ratio, 'x'))})<br/><span style="font-size:11px;color:var(--muted)">1Y成交分位 ${aPctl !== null && aPctl !== undefined ? aPctl.toFixed(0)+'%' : '-'}</span></td>
      <td class="num ${s.share_anomaly ? '' : clsNum(s.est_net_inflow_yi)}"><strong>${esc(inflow)}</strong></td>
      <td class="num ${clsNum(s.inflow_5d_yi)}">${esc(fmt(s.inflow_5d_yi, '亿', true, 2))}</td>
      <td class="num ${clsNum(s.inflow_20d_yi)}">${esc(fmt(s.inflow_20d_yi, '亿', true, 2))}</td>
      <td class="num">${pPctl !== null && pPctl !== undefined ? pPctl.toFixed(0)+'%' : '-'}</td>
      <td><span class="badge ${qCol}">${esc(s.quadrant_label || '-')}</span></td>
    </tr>`;
  }).join('');

  const cRows = (r.cross_border_items || []).map(c => {
    const diff10 = (c.premium_pct !== null && c.avg_10d_premium_pct !== null) ? (c.premium_pct - c.avg_10d_premium_pct) : null;
    const verdict = (c.premium_pct >= 10 && diff10 !== null && diff10 < 3)
      ? '<span class="badge b-warn">QDII外汇额度死溢价·非A股外逃·禁追买</span>'
      : (c.premium_pct >= 10 ? '<span class="badge b-high">突发抢筹溢价跳升·警惕风险</span>' : '<span class="badge b-ok">额度充裕·折溢价正常</span>');
    return `<tr>
      <td><code>${esc(c.ts_code)}</code></td><td><strong>${esc(c.name)}</strong></td><td>${esc(c.category)}</td>
      <td class="num ${clsNum(c.pct_chg)}">${esc(fmt(c.pct_chg, '%', true))}</td>
      <td>${renderSparkSVG(c.spark_10d)}</td>
      <td class="num">${esc(fmt(c.amount_yi, '亿'))}</td>
      <td class="num ${clsNum(c.premium_pct)}"><strong>${esc(fmt(c.premium_pct, '%', true))}</strong></td>
      <td class="num">${esc(fmt(c.avg_10d_premium_pct, '%', true))}</td>
      <td class="num ${clsNum(diff10)}">${esc(fmt(diff10, 'pct', true))}</td>
      <td class="num">${c.price_percentile !== null && c.price_percentile !== undefined ? c.price_percentile.toFixed(0)+'%' : '-'}</td>
      <td>${c.nav_lag_days ? `T-${c.nav_lag_days} 官方NAV` : '当日净值'}</td>
      <td>${verdict}</td>
    </tr>`;
  }).join('');

  document.getElementById('tab-regime').innerHTML = `
    <div class="spec-bar">
      <span>🧭 <strong>真伪主线判定准则：</strong>二级大涨仅代表场内情绪，必须配合一级份额净增（右上Q1）才确认机构锁仓；暴涨却净赎回（右下Q3）一律定性为拉高派发</span>
      <span>🌐 <strong>跨境溢价校准：</strong>对比美股QDII【较10日均溢价偏离度】与【港股恒生科技折溢价】证伪资金外流假象</span>
    </div>

    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">18 只境内宽基+行业 ETF“涨跌幅 × 一级净申购”四象限真伪检验</h2>
          <div class="section-sub">${esc(r.style_signal || '')}（圆圈面积代表当日成交额）</div>
        </div>
        <div class="btn-group">
          <button class="${UI.quadrantHorizon === '1d' ? 'btn-active' : ''}" onclick="setQuadHorizon('1d')">当日 (1D) 象限</button>
          <button class="${UI.quadrantHorizon === '5d' ? 'btn-active' : ''}" onclick="setQuadHorizon('5d')">近 5 日累计 (5D) 象限</button>
        </div>
      </div>
      <div class="grid-2" style="align-items:center;">
        <div>${renderQuadrantSVG(qs.points, UI.quadrantHorizon)}</div>
        <div style="display:flex;flex-direction:column;gap:8px;">
          <div class="sub-card" style="border-left:4px solid var(--red);">
            <div style="font-weight:900;color:var(--red);margin-bottom:3px;">右上 Q1 · 量价申赎共振（真金锁仓，顺势持有）</div>
            <div style="font-size:calc(12.5px * var(--font-scale));">${esc((g.Q1_RESONANCE || []).join('、') || '今日暂无')}</div>
          </div>
          <div class="sub-card" style="border-left:4px solid var(--amber);">
            <div style="font-weight:900;color:var(--amber);margin-bottom:3px;">右下 Q3 · 大涨却净赎回（场内抢筹、机构派发，严禁追高！）</div>
            <div style="font-size:calc(12.5px * var(--font-scale));">${esc((g.Q3_DIVERGENCE_TRAP || []).join('、') || '今日无背离陷阱')}</div>
          </div>
          <div class="sub-card" style="border-left:4px solid var(--green);">
            <div style="font-weight:900;color:var(--green);margin-bottom:3px;">左上 Q2 · 逆势逢跌托底（下跌获净申购，左侧低吸）</div>
            <div style="font-size:calc(12.5px * var(--font-scale));">${esc((g.Q2_DIP_SUPPORT || []).join('、') || '今日暂无')}</div>
          </div>
        </div>
      </div>
    </div>

    <div class="section-box">
      <div class="section-head"><h2 class="section-title">8 大行业主题 ETF 多周期申赎与 1 年分位核验表</h2></div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>代码</th><th>名称</th><th>行业</th><th class="num">当日涨跌</th><th class="num">5日涨跌</th><th>10日走势</th><th class="num">成交额(20日量比)</th><th class="num">当日净申购</th><th class="num">5日累计</th><th class="num">20日累计</th><th class="num">价格1Y分位</th><th>真伪象限判定</th></tr></thead>
          <tbody>${sRows}</tbody>
        </table>
      </div>
    </div>

    <div class="section-box" style="margin-bottom:0;">
      <div class="section-head"><h2 class="section-title">4 只跨境 ETF 折溢价拆解与外汇额度校准表</h2></div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>代码</th><th>名称</th><th>标的</th><th class="num">当日涨跌</th><th>10日走势</th><th class="num">成交额</th><th class="num">今日溢价率</th><th class="num">近10日均溢价</th><th class="num">较10日偏离</th><th class="num">价格1Y分位</th><th>净值基准</th><th>校准结论</th></tr></thead>
          <tbody>${cRows}</tbody>
        </table>
      </div>
    </div>
  `;
}
window.setQuadHorizon = (h) => { UI.quadrantHorizon = h; renderRegime(CURRENT_SNAP); };

// ==================== TAB 4: 国家队三层持仓底牌 ====================
function renderHoldings(snap) {
  const land = snap.holdings_landscape || {accounts: []};
  const top10 = snap.etf_top10 || {changes: []};
  const st = snap.etf_structure || {items: []};
  const h = snap.holdings || {changes: []};

  const colors = ['#1D4ED8', '#DC2626', '#D97706', '#059669'];
  const acctCards = (land.accounts || []).map((a, i) => `
    <div class="sub-card" style="border-top:3px solid ${colors[i % colors.length]}">
      <div style="font-weight:900;font-size:calc(14.5px * var(--font-scale));">${esc(a.account_name)}</div>
      <div style="margin:4px 0 7px;"><span class="badge b-info">${esc(a.role)}</span></div>
      <div style="display:flex;justify-content:space-between;font-size:calc(12.5px * var(--font-scale));">
        <span>覆盖宽基：<strong>${a.etf_count} 只</strong></span>
        <span>估算持仓市值：<strong>${fmt(a.est_mkv_yi, ' 亿元', false, 1)}</strong></span>
      </div>
      <div style="font-size:calc(12px * var(--font-scale));color:var(--text-sec);margin-top:3px;">
        份额：${fmt(a.prev_share_yi, '亿份')} ➔ <strong>${fmt(a.curr_share_yi, '亿份')}</strong>
        （<span class="${clsNum(a.delta_share_yi)}">${fmt(a.delta_share_yi, '亿份', true)}</span> ｜ 加仓${a.actions['加仓']||0} / 不变${a.actions['不变']||0} / 减仓${a.actions['减仓']||0}）
      </div>
    </div>
  `).join('');

  let layerBody = '';
  let extraControl = '';

  if (UI.holdingLayer === 'top10') {
    const allList = top10.changes || [];
    const changedOnly = allList.filter(c => c.action !== '不变');
    const shown = UI.showUnchangedHoldings ? allList : (changedOnly.length ? changedOnly : allList);
    extraControl = `<button class="tool-btn" onclick="toggleUnchanged()">${UI.showUnchangedHoldings ? '折叠 0变动底仓行' : `展开全部 ${allList.length} 条（含 ${allList.length - changedOnly.length} 条汇金投资锁死底仓）`}</button>`;
    const rows = shown.map(c => {
      const cls = (c.action === '新进' || c.action === '加仓') ? 'b-high' : ((c.action === '减仓' || c.action === '退出') ? 'b-ok' : 'b-low');
      return `<tr>
        <td><code>${esc(c.ts_code)}</code></td><td><strong>${esc(c.target_name)}</strong></td>
        <td class="wrap-cell">${esc(c.holder_name)}</td><td><span class="badge ${cls}">${esc(c.action)}</span></td>
        <td class="num">${esc(fmt(c.prev_amount))}</td><td class="num"><strong>${esc(fmt(c.curr_amount))}</strong></td>
        <td class="num ${clsNum(c.delta_amount)}">${esc(fmt(c.delta_amount, '', true))}</td>
        <td class="num"><strong>${esc(fmt(c.hold_ratio, '%'))}</strong></td>
        <td class="num">${esc(fmt(c.mkv_yi, ' 亿'))}</td>
      </tr>`;
    }).join('');
    layerBody = `<div class="section-sub" style="margin-bottom:8px;">报告期：<strong>${esc(top10.prev_period || '-')} ➔ ${esc(top10.latest_period || '-')}</strong>（巨潮年报PDF原文解析，一年披露1次；2026中报新规已取消前十名列表，改看层二机构结构）</div>
      <div class="table-wrap"><table><thead><tr><th>代码</th><th>ETF名称</th><th>持有人全称</th><th>变动</th><th class="num">上期持有(万份)</th><th class="num">本期持有(万份)</th><th class="num">增减变动(万份)</th><th class="num">占总份额比</th><th class="num">按现价估算市值</th></tr></thead><tbody>${rows}</tbody></table></div>`;
  } else if (UI.holdingLayer === 'structure') {
    const stRows = (st.items || []).map(x => `<tr>
      <td><code>${esc(x.ts_code)}</code></td><td><strong>${esc(x.name)}</strong></td><td>${esc(x.category)}</td>
      <td><span class="dual-bar"><span style="width:${Math.min(100, x.inst_pct||0)}%;background:var(--accent)"></span><span style="width:${Math.min(100, x.retail_pct||0)}%;background:#F59E0B"></span></span><strong>${esc(fmt(x.inst_pct, '%'))}</strong></td>
      <td class="num ${clsNum(x.delta_inst_pct)}">${esc(fmt(x.delta_inst_pct, 'pct', true))}</td>
      <td class="num">${esc(fmt(x.inst_share_yi, ' 亿份'))}</td>
      <td class="num ${clsNum(x.delta_inst_share_yi)}"><strong>${esc(fmt(x.delta_inst_share_yi, ' 亿份', true))}</strong></td>
      <td class="num">${esc(fmt(x.retail_pct, '%'))}</td>
      <td class="num">${esc(fmt(x.total_share_yi, ' 亿份'))}</td>
      <td><a href="${esc(x.report_url)}" target="_blank" rel="noopener">F10原表 ↗</a></td>
    </tr>`).join('');
    layerBody = `<div class="section-sub" style="margin-bottom:8px;">报告期：<strong>${esc(st.prev_period || '-')} ➔ ${esc(st.latest_period || '-')}</strong>（年报/中报一年披露2次；蓝条=机构占比，橙条=散户占比，直接验证2026H1宽基高位顺势兑现规律）</div>
      <div class="table-wrap"><table><thead><tr><th>代码</th><th>名称</th><th>类别</th><th>机构占比(蓝:机构/橙:个人)</th><th class="num">占比变化</th><th class="num">本期机构份额</th><th class="num">机构份额增减</th><th class="num">个人占比</th><th class="num">总份额</th><th>核验</th></tr></thead><tbody>${stRows}</tbody></table></div>`;
  } else {
    const allStk = h.changes || [];
    const changedStk = allStk.filter(c => c.action !== '不变');
    const shownStk = UI.showUnchangedHoldings ? allStk : (changedStk.length ? changedStk : allStk);
    extraControl = `<button class="tool-btn" onclick="toggleUnchanged()">${UI.showUnchangedHoldings ? '仅看边际变动行' : `展开全部 ${allStk.length} 条（含 ${allStk.length - changedStk.length} 条银行险资长期锁死底仓）`}</button>`;
    const rows = shownStk.map(c => {
      const cls = (c.action === '新进' || c.action === '加仓') ? 'b-high' : ((c.action === '减仓' || c.action === '退出') ? 'b-ok' : 'b-low');
      return `<tr>
        <td><code>${esc(c.ts_code)}</code></td><td><strong>${esc(c.target_name)}</strong></td><td>${esc(c.holder_type)}</td>
        <td class="wrap-cell">${esc(c.holder_name)}</td><td><span class="badge ${cls}">${esc(c.action)}</span></td>
        <td class="num">${esc(fmt(c.prev_amount))}</td><td class="num"><strong>${esc(fmt(c.curr_amount))}</strong></td>
        <td class="num ${clsNum(c.delta_amount)}">${esc(fmt(c.delta_amount, '', true))}</td>
        <td class="num">${esc(fmt(c.mkv_yi, ' 亿'))}</td>
      </tr>`;
    }).join('');
    layerBody = `<div class="section-sub" style="margin-bottom:8px;">报告期：<strong>${esc(h.prev_period || '-')} ➔ ${esc(h.latest_period || '-')}</strong>（A股季报一年披露4次，合计压舱市值约 ${fmt(land.benchmark_stock_total_mkv_yi, '亿元', false, 0)}）</div>
      <div class="table-wrap"><table><thead><tr><th>代码</th><th>权重股</th><th>阵营</th><th>机构名称</th><th>变动</th><th class="num">上期持仓(万股)</th><th class="num">本期持仓(万股)</th><th class="num">增减变动(万股)</th><th class="num">期末持仓市值</th></tr></thead><tbody>${rows}</tbody></table></div>`;
  }

  document.getElementById('tab-holdings').innerHTML = `
    <div class="section-box">
      <div class="section-head">
        <div>
          <div class="eyebrow">Huijin Dual-Account Division & Three-Frequency Lifecycle</div>
          <h2 class="section-title">汇金“双账户分工”与三频筹码生命周期规律（宽基年报底牌合计约 ${fmt(land.etf_top10_total_mkv_yi, '亿元', false, 0)}）</h2>
        </div>
      </div>
      <div style="margin-bottom:12px;">${renderSegmentedPoints(String(land.lifecycle_summary || '').split('；'))}</div>
      <div class="grid-3">${acctCards}</div>
    </div>

    <div class="section-box" style="margin-bottom:0;">
      <div class="section-head">
        <div class="btn-group">
          <button class="${UI.holdingLayer === 'top10' ? 'btn-active' : ''}" onclick="setHoldingLayer('top10')">📄 层一：宽基年报PDF前十大明牌</button>
          <button class="${UI.holdingLayer === 'structure' ? 'btn-active' : ''}" onclick="setHoldingLayer('structure')">📊 层二：22只ETF中报机构迁移</button>
          <button class="${UI.holdingLayer === 'stocks' ? 'btn-active' : ''}" onclick="setHoldingLayer('stocks')">🏛️ 层三：七大权重股季报压舱</button>
        </div>
        <div>${extraControl}</div>
      </div>
      ${layerBody}
    </div>
  `;
}
window.setHoldingLayer  = (l) => { UI.holdingLayer = l; renderHoldings(CURRENT_SNAP); };
window.toggleUnchanged  = () => { UI.showUnchangedHoldings = !UI.showUnchangedHoldings; renderHoldings(CURRENT_SNAP); };

function renderSnapshot(snap, updatedAt, modeLabel) {
  if (!snap || !snap.broad) return;
  CURRENT_SNAP = snap;
  renderDecision(snap);
  renderBroad(snap);
  renderRegime(snap);
  renderHoldings(snap);

  const br = snap.briefing || {};
  document.getElementById('metaLine').innerHTML =
    `交易日: <strong>${esc(snap.trade_date)}</strong> ｜ 更新: ${esc(updatedAt || '-')} ｜ 态势: <strong style="color:var(--red)">${esc(br.regime_badge || '')}</strong> ｜ <span style="color:var(--green)">✓ 一手源已核验 (${esc(modeLabel)})</span>`;
}

async function fetchDataAndRender(selectedDate) {
  try {
    const apiRes = await fetch('/api/dates');
    if (apiRes.ok) {
      const datesObj = await apiRes.json();
      const dates = datesObj.dates || [];
      const sel = document.getElementById('dateSelect');
      const cur = selectedDate || sel.value || dates[0];
      sel.innerHTML = dates.map(d => `<option value="${esc(d)}" ${d===cur?'selected':''}>${esc(d)}</option>`).join('');
      if (cur) {
        const snap = await (await fetch('/api/snapshot?date=' + encodeURIComponent(cur))).json();
        renderSnapshot(snap, snap.generated_at, '本地实时引擎');
      }
      return;
    }
  } catch (_) {}

  try {
    const jsonRes = await fetch('./data/dashboard_data.json?t=' + Date.now());
    if (jsonRes.ok) {
      STATIC_STORE = await jsonRes.json();
      const dates = STATIC_STORE.dates || [];
      const sel = document.getElementById('dateSelect');
      const cur = selectedDate || sel.value || STATIC_STORE.latest_date || dates[0];
      sel.innerHTML = dates.map(d => `<option value="${esc(d)}" ${d===cur?'selected':''}>${esc(d)}</option>`).join('');
      const snap = (STATIC_STORE.snapshots_by_date || {})[cur];
      if (snap) {
        renderSnapshot(snap, STATIC_STORE.generated_at, 'GitHub Pages 云端同步');
        return;
      }
    }
  } catch (_) {}

  if (EMBEDDED_FALLBACK && EMBEDDED_FALLBACK.snapshots_by_date) {
    STATIC_STORE = EMBEDDED_FALLBACK;
    const dates = STATIC_STORE.dates || [];
    const sel = document.getElementById('dateSelect');
    const cur = selectedDate || sel.value || STATIC_STORE.latest_date || dates[0];
    sel.innerHTML = dates.map(d => `<option value="${esc(d)}" ${d===cur?'selected':''}>${esc(d)}</option>`).join('');
    if (cur && STATIC_STORE.snapshots_by_date[cur]) {
      renderSnapshot(STATIC_STORE.snapshots_by_date[cur], STATIC_STORE.generated_at, '本地直开快照');
      return;
    }
  } else if (EMBEDDED_FALLBACK && EMBEDDED_FALLBACK.broad) {
    renderSnapshot(EMBEDDED_FALLBACK, EMBEDDED_FALLBACK.generated_at, '离线快照');
  }
}

document.getElementById('dateSelect').onchange = (e) => {
  const d = e.target.value;
  if (STATIC_STORE && STATIC_STORE.snapshots_by_date && STATIC_STORE.snapshots_by_date[d]) {
    renderSnapshot(STATIC_STORE.snapshots_by_date[d], STATIC_STORE.generated_at, 'GitHub Pages 云端同步');
  } else {
    fetchDataAndRender(d);
  }
};

setInterval(() => { fetchDataAndRender(document.getElementById('dateSelect').value); }, 60000);
fetchDataAndRender();
</script>
</body>
</html>
"""


def render_dashboard_html(fallback_snapshot: Optional[Dict[str, Any]] = None) -> str:
    embedded = json.dumps(fallback_snapshot or {}, ensure_ascii=False).replace("</", "<\\/")
    return DASHBOARD_TEMPLATE.replace("__EMBEDDED_FALLBACK_JSON__", embedded)
