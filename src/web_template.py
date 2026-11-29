"""Unified self-contained Pro Research Terminal HTML template (v4.0) for local server & GitHub Pages."""

import json
from typing import Any, Dict, Optional


DASHBOARD_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>国家队 ETF 申赎×尾盘×底牌 投研决策终端 Pro v4.0</title>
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
    --accent-soft: #DBEAFE;
    --red: #B91C1C;
    --green: #047857;
    --amber: #B45309;
    --purple: #4338CA;
    --danger-bg: #FEE2E2; --danger-bd: #FCA5A5;
    --ok-bg: #D1FAE5;     --ok-bd: #6EE7B7;
    --warn-bg: #FEF3C7;   --warn-bd: #FCD34D;
    --info-bg: #E0F2FE;   --info-bd: #7DD3FC;
    --shadow: 0 4px 16px rgba(28, 36, 48, 0.05);
  }
  body.theme-green {
    --bg: #E3EDE6;
    --surface: #F2F7F4;
    --card: #F2F7F4;
    --subcard: #D9E7DF;
    --pill: #C8DBD0;
    --text: #14241B;
    --text-sec: #263E31;
    --muted: #3B5246;
    --border: #B8CEBF;
    --border-strong: #96B5A2;
    --accent: #0F766E;
    --accent-soft: #CCFBF1;
  }
  body.theme-dark {
    --bg: #090D16;
    --surface: #111827;
    --card: #151E32;
    --subcard: #1E293B;
    --pill: #263349;
    --text: #F1F5F9;
    --text-sec: #CBD5E1;
    --muted: #94A3B8;
    --border: #2D3B52;
    --border-strong: #475569;
    --accent: #3B82F6;
    --accent-soft: rgba(59, 130, 246, 0.18);
    --red: #F87171;
    --green: #34D399;
    --amber: #FBBF24;
    --purple: #818CF8;
    --danger-bg: rgba(239, 68, 68, 0.16); --danger-bd: rgba(248, 113, 113, 0.45);
    --ok-bg: rgba(16, 185, 129, 0.16);    --ok-bd: rgba(52, 211, 153, 0.45);
    --warn-bg: rgba(245, 158, 11, 0.16);  --warn-bd: rgba(251, 191, 36, 0.45);
    --info-bg: rgba(14, 165, 233, 0.16);  --info-bd: rgba(56, 189, 248, 0.45);
    --shadow: 0 6px 22px rgba(0, 0, 0, 0.35);
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    background: var(--bg);
    color: var(--text);
    font-size: calc(14.5px * var(--font-scale));
    line-height: 1.65;
    transition: background-color 0.2s, color 0.2s;
  }
  code { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.92em; }
  a { color: var(--accent); text-decoration: none; font-weight: 700; }
  a:hover { text-decoration: underline; }

  /* Top Sticky Command Bar */
  .topbar {
    position: sticky; top: 0; z-index: 40;
    background: var(--surface);
    border-bottom: 2px solid var(--border);
    padding: 12px 24px;
    box-shadow: var(--shadow);
  }
  .topbar-inner {
    max-width: 1640px; margin: 0 auto;
    display: flex; flex-wrap: wrap; gap: 12px; justify-content: space-between; align-items: center;
  }
  .brand-row { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; }
  .brand-row h1 { margin: 0; font-size: calc(20px * var(--font-scale)); font-weight: 800; letter-spacing: -0.01em; }
  .regime-chip {
    padding: 4px 12px; border-radius: 999px; font-size: calc(12.5px * var(--font-scale)); font-weight: 800;
    background: var(--danger-bg); color: var(--red); border: 1px solid var(--danger-bd);
  }
  .meta-line { font-size: calc(12.5px * var(--font-scale)); color: var(--muted); margin-top: 3px; }
  .controls { display: flex; flex-wrap: wrap; gap: 7px; align-items: center; }
  select, button {
    background: var(--subcard); color: var(--text); border: 1px solid var(--border-strong);
    border-radius: 8px; padding: 6px 11px; cursor: pointer;
    font-size: calc(12.5px * var(--font-scale)); font-weight: 700;
  }
  button:hover, select:hover { border-color: var(--accent); }
  button.btn-active { background: var(--accent); color: #fff; border-color: var(--accent); }
  .btn-group { display: inline-flex; border-radius: 8px; overflow: hidden; border: 1px solid var(--border-strong); }
  .btn-group button { border: none; border-right: 1px solid var(--border); border-radius: 0; padding: 5px 9px; }
  .btn-group button:last-child { border-right: none; }
  .pill { font-size: calc(12px * var(--font-scale)); padding: 4px 10px; border-radius: 999px; background: var(--pill); color: var(--text-sec); font-weight: 700; }

  /* Main Container */
  .wrap { max-width: 1640px; margin: 0 auto; padding: 18px 24px 56px; }

  /* Global 6-KPI Strip */
  .kpi-strip {
    display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 12px; margin-bottom: 18px;
  }
  .kpi-card {
    background: var(--card); border: 1.5px solid var(--border); border-radius: 12px;
    padding: 12px 15px; box-shadow: var(--shadow); display: flex; flex-direction: column; justify-content: space-between;
  }
  .kpi-card .k-label { font-size: calc(12px * var(--font-scale)); color: var(--muted); font-weight: 700; }
  .kpi-card .k-val { font-size: calc(21px * var(--font-scale)); font-weight: 900; margin: 4px 0 2px; font-variant-numeric: tabular-nums; }
  .kpi-card .k-sub { font-size: calc(12px * var(--font-scale)); color: var(--text-sec); }

  /* Navigation Tabs */
  .tabs {
    display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 8px; margin-bottom: 18px;
  }
  .tab {
    padding: 10px 12px; border-radius: 10px; border: 1.5px solid var(--border);
    background: var(--card); color: var(--text-sec); cursor: pointer;
    font-weight: 800; font-size: calc(13.5px * var(--font-scale)); text-align: center;
    box-shadow: var(--shadow); transition: all 0.15s;
  }
  .tab:hover { border-color: var(--accent); color: var(--text); }
  .tab.active { background: var(--accent); color: #fff; border-color: var(--accent); }
  .panel { display: none; }
  .panel.active { display: block; }

  /* Cards, Grids & Banners */
  .section-box {
    background: var(--card); border: 1.5px solid var(--border); border-radius: 14px;
    padding: 16px 20px; margin-bottom: 18px; box-shadow: var(--shadow);
  }
  .section-head {
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px;
    margin-bottom: 12px; padding-bottom: 8px; border-bottom: 1px solid var(--border);
  }
  .section-title { font-size: calc(16px * var(--font-scale)); font-weight: 800; margin: 0; display: flex; align-items: center; gap: 8px; }
  .section-sub { font-size: calc(12.5px * var(--font-scale)); color: var(--muted); }

  .grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; margin-bottom: 18px; }
  .grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin-bottom: 18px; }
  .grid-4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }

  /* Hard Rule Cards */
  .rule-card {
    background: var(--card); border: 1.5px solid var(--border); border-left-width: 5px;
    border-radius: 12px; padding: 14px 16px; box-shadow: var(--shadow);
  }
  .rule-bullish { border-left-color: var(--red); }
  .rule-warning { border-left-color: var(--amber); }
  .rule-danger  { border-left-color: #7C2D12; }
  .rule-neutral { border-left-color: var(--accent); }
  .rule-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 6px; }
  .rule-dim { font-weight: 800; font-size: calc(14.5px * var(--font-scale)); }
  .rule-meta {
    background: var(--subcard); border-radius: 8px; padding: 7px 10px; margin: 8px 0;
    font-size: calc(12.5px * var(--font-scale)); color: var(--text-sec);
  }
  .rule-act { font-size: calc(13.5px * var(--font-scale)); color: var(--text); margin: 0; line-height: 1.6; }

  /* Allocation Bar */
  .alloc-bar {
    display: flex; height: 28px; border-radius: 999px; overflow: hidden; border: 1.5px solid var(--border-strong); margin: 10px 0 14px;
  }
  .alloc-seg { display: flex; align-items: center; justify-content: center; color: #fff; font-weight: 800; font-size: calc(12px * var(--font-scale)); white-space: nowrap; overflow: hidden; }
  .bucket-card {
    background: var(--subcard); border: 1px solid var(--border); border-radius: 11px; padding: 12px 14px;
  }
  .bucket-head { display: flex; justify-content: space-between; align-items: center; font-weight: 800; margin-bottom: 4px; }
  .bucket-w { font-size: calc(18px * var(--font-scale)); font-weight: 900; color: var(--accent); }

  /* Morning Report Cards */
  .report-card {
    background: var(--card); border: 1.5px solid var(--border); border-radius: 14px; padding: 16px 18px; box-shadow: var(--shadow);
  }
  .report-block {
    background: var(--subcard); border-radius: 9px; padding: 10px 13px; margin-top: 10px;
    font-size: calc(13.5px * var(--font-scale)); white-space: pre-line; line-height: 1.68;
  }
  .report-block strong { color: var(--text); }
  .action-list { margin: 8px 0 0; padding-left: 0; list-style: none; }
  .action-list li {
    padding: 7px 10px; border-left: 3px solid var(--accent); background: var(--card);
    margin-bottom: 6px; border-radius: 0 7px 7px 0; font-size: calc(13px * var(--font-scale));
  }

  /* Tables */
  .table-wrap { overflow-x: auto; border-radius: 11px; border: 1px solid var(--border); }
  table { width: 100%; border-collapse: collapse; background: var(--card); font-size: calc(13px * var(--font-scale)); }
  th, td { padding: 9px 10px; border-bottom: 1px solid var(--border); text-align: left; white-space: nowrap; }
  tbody tr:hover { background: var(--subcard); }
  td.wrap-cell { white-space: normal; min-width: 200px; max-width: 340px; line-height: 1.45; }
  th { color: var(--text-sec); font-weight: 800; background: var(--subcard); position: sticky; top: 0; }
  th.sortable { cursor: pointer; user-select: none; }
  th.sortable:hover { color: var(--accent); }
  td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }

  /* Semantic Colors (A-share Red = Up/Inflow, Green = Down/Outflow) */
  .pos { color: var(--red); font-weight: 800; }
  .neg { color: var(--green); font-weight: 800; }
  .badge { display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: calc(11.5px * var(--font-scale)); font-weight: 800; border: 1px solid transparent; }
  .b-bull, .b-high { background: var(--danger-bg); color: var(--red); border-color: var(--danger-bd); }
  .b-warn, .b-med  { background: var(--warn-bg); color: var(--amber); border-color: var(--warn-bd); }
  .b-ok            { background: var(--ok-bg); color: var(--green); border-color: var(--ok-bd); }
  .b-info          { background: var(--info-bg); color: var(--accent); border-color: var(--info-bd); }
  .b-low           { background: var(--subcard); color: var(--muted); border-color: var(--border); }

  /* Progress & Percentile Bars */
  .pctl-track {
    width: 96px; height: 8px; background: var(--subcard); border: 1px solid var(--border-strong);
    border-radius: 999px; display: inline-block; overflow: hidden; vertical-align: middle; margin-right: 6px;
  }
  .pctl-fill { height: 100%; border-radius: 999px; }
  .dual-bar { width: 110px; height: 9px; background: var(--subcard); border-radius: 999px; overflow: hidden; display: inline-flex; vertical-align: middle; margin-right: 6px; border: 1px solid var(--border); }

  /* Heatmap Cell Tints */
  .hm-strong-in { background: rgba(220, 38, 38, 0.16); font-weight: 800; }
  .hm-mild-in   { background: rgba(220, 38, 38, 0.07); }
  .hm-strong-out{ background: rgba(5, 150, 105, 0.16); font-weight: 800; }
  .hm-mild-out  { background: rgba(5, 150, 105, 0.07); }
  .pulse-cell   { background: var(--warn-bg); border: 1px solid var(--warn-bd); border-radius: 6px; padding: 2px 6px; font-weight: 800; color: var(--amber); }

  .toast {
    position: fixed; bottom: 22px; right: 24px; z-index: 99;
    background: var(--accent); color: #fff; padding: 10px 18px; border-radius: 10px;
    font-weight: 800; box-shadow: var(--shadow); display: none;
  }

  @media (max-width: 1180px) {
    .kpi-strip { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    .tabs { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    .grid-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  }
  @media (max-width: 767px) {
    .topbar { padding: 10px 12px; }
    .wrap { padding: 12px 12px 44px; }
    .kpi-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
    .tabs { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px; }
    .grid-2, .grid-3, .grid-4 { grid-template-columns: 1fr; }
  }
</style>
</head>
<body>
<div class="topbar">
  <div class="topbar-inner">
    <div>
      <div class="brand-row">
        <h1>国家队 ETF 申赎×尾盘×底牌 投研决策终端</h1>
        <span class="regime-chip" id="regimeChip">正在加载研判态势...</span>
      </div>
      <div class="meta-line" id="metaLine">正在同步最新一级市场申赎、14:30-14:55尾盘切片、两融与汇金持仓底牌...</div>
    </div>
    <div class="controls">
      <label style="font-size:12px;color:var(--muted);font-weight:700;">历史回溯</label>
      <select id="dateSelect"></select>
      <div class="btn-group" title="字号缩放">
        <button data-scale="0.92">A-</button>
        <button data-scale="1" class="btn-active">标准</button>
        <button data-scale="1.12">A+</button>
      </div>
      <div class="btn-group" title="护眼主题切换">
        <button data-theme="ivory" class="btn-active">暖米纸</button>
        <button data-theme="green">豆沙绿</button>
        <button data-theme="dark">极夜黑</button>
      </div>
      <span class="pill" id="refreshPill">60s 自动刷新</span>
      <button id="refreshBtn">立即刷新</button>
    </div>
  </div>
</div>

<div class="wrap">
  <div class="kpi-strip" id="kpiStrip"></div>

  <div class="tabs">
    <button class="tab active" data-tab="briefing">① 决策总纲与硬规则</button>
    <button class="tab" data-tab="broad">② 宽基护盘与尾盘切片</button>
    <button class="tab" data-tab="regime">③ 行业真伪分化与跨境</button>
    <button class="tab" data-tab="margin">④ 两融杠杆与估值风控</button>
    <button class="tab" data-tab="holdings">⑤ 国家队三层持仓底牌</button>
    <button class="tab" data-tab="guide">⑥ 研判框架与反指纠偏</button>
  </div>

  <div id="tab-briefing" class="panel active"></div>
  <div id="tab-broad" class="panel"></div>
  <div id="tab-regime" class="panel"></div>
  <div id="tab-margin" class="panel"></div>
  <div id="tab-holdings" class="panel"></div>
  <div id="tab-guide" class="panel"></div>
</div>
<div class="toast" id="toastBox">已复制到剪贴板</div>

<script>
const EMBEDDED_FALLBACK = __EMBEDDED_FALLBACK_JSON__;
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
const fmt = (v, s='', sign=false, digits=2) => (v === null || v === undefined || Number.isNaN(Number(v))) ? '待公布' : ((sign && Number(v) > 0 ? '+' : '') + Number(v).toFixed(digits) + s);
const clsNum = (v) => (v === null || v === undefined || Number(v) === 0) ? '' : (Number(v) > 0 ? 'pos' : 'neg');
const hmClass = (v) => (v === null || v === undefined) ? '' : (v >= 20 ? 'hm-strong-in' : (v > 0 ? 'hm-mild-in' : (v <= -20 ? 'hm-strong-out' : (v < 0 ? 'hm-mild-out' : ''))));

let STATIC_STORE = null;
let CURRENT_SNAP = null;
let CURRENT_UPDATED_AT = '';
let CURRENT_MODE_LABEL = '';
let countdown = 60;
let UI_STATE = {
  broadChartMode: 'total',     // 'total' | 'split'
  broadSortKey: 'score',       // 'score' | 'est_net_inflow_yi' | 'inflow_5d_yi' | 'tail_share_pct' | 'amount_yi'
  quadrantHorizon: '1d',       // '1d' | '5d'
  top10Filter: 'all',          // 'all' | 'add' | 'huijin_inv' | 'huijin_amc'
};

function showToast(msg) {
  const el = document.getElementById('toastBox');
  el.textContent = msg;
  el.style.display = 'block';
  setTimeout(() => { el.style.display = 'none'; }, 2000);
}

function copyText(txt, label) {
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(txt).then(() => showToast(`已复制：${label}`));
  } else {
    const ta = document.createElement('textarea');
    ta.value = txt; document.body.appendChild(ta); ta.select();
    document.execCommand('copy'); document.body.removeChild(ta);
    showToast(`已复制：${label}`);
  }
}

// Theme & Font Scale Persistence
(function initPrefs() {
  const savedTheme = localStorage.getItem('etf_term_theme') || 'ivory';
  const savedScale = localStorage.getItem('etf_term_scale') || '1';
  applyTheme(savedTheme);
  applyScale(savedScale);
})();

function applyTheme(theme) {
  document.body.classList.remove('theme-green', 'theme-dark');
  if (theme === 'green') document.body.classList.add('theme-green');
  if (theme === 'dark') document.body.classList.add('theme-dark');
  localStorage.setItem('etf_term_theme', theme);
  document.querySelectorAll('[data-theme]').forEach(b => b.classList.toggle('btn-active', b.dataset.theme === theme));
}

function applyScale(scale) {
  document.documentElement.style.setProperty('--font-scale', scale);
  localStorage.setItem('etf_term_scale', scale);
  document.querySelectorAll('[data-scale]').forEach(b => b.classList.toggle('btn-active', b.dataset.scale === String(scale)));
}

document.querySelectorAll('[data-theme]').forEach(b => { b.onclick = () => applyTheme(b.dataset.theme); });
document.querySelectorAll('[data-scale]').forEach(b => { b.onclick = () => applyScale(b.dataset.scale); });

document.querySelectorAll('.tab').forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('tab-' + btn.dataset.tab).classList.add('active');
  };
});

// Inline Sparkline SVG
function renderSparkSVG(arr, width=84, height=24) {
  if (!arr || arr.length < 2) return '<span style="color:var(--muted)">-</span>';
  const minV = Math.min(...arr), maxV = Math.max(...arr);
  const span = Math.max(1e-6, maxV - minV);
  const pts = arr.map((v, i) => {
    const x = 2 + (i / (arr.length - 1)) * (width - 4);
    const y = 3 + (1 - (v - minV) / span) * (height - 6);
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(' ');
  const up = arr[arr.length - 1] >= arr[0];
  const col = up ? 'var(--red)' : 'var(--green)';
  const lastY = 3 + (1 - (arr[arr.length - 1] - minV) / span) * (height - 6);
  return `<svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" style="vertical-align:middle;overflow:visible;">
    <polyline fill="none" stroke="${col}" stroke-width="1.8" points="${pts}"/>
    <circle cx="${width - 2}" cy="${lastY.toFixed(1)}" r="2.4" fill="${col}"/>
  </svg>`;
}

// Global 6-KPI Strip
function renderKPIStrip(snap) {
  const b = snap.broad || {};
  const r = snap.regime || {};
  const br = snap.briefing || {};
  const trend = b.trend_5d || {};
  const risk = b.risk_gate || {};
  const t20 = snap.trend_20d || {};
  const qGroups = (br.quadrant_summary && br.quadrant_summary.groups) || {};
  const traps = (qGroups.Q3_DIVERGENCE_TRAP || []).length;
  const resCnt = (qGroups.Q1_RESONANCE || []).length;

  const latestRow = ((snap.category_matrix || {}).rows || []).slice(-1)[0] || {};
  const byCat = latestRow.by_category || {};
  const smid = (byCat['中证500'] || 0) + (byCat['中证1000'] || 0);
  const large = (byCat['沪深300'] || 0) + (byCat['上证50'] || 0);

  const hk = (r.cross_border_items || []).find(x => (x.category || '').includes('恒生'));
  const pctl = risk.avg_price_percentile;

  document.getElementById('regimeChip').textContent = br.regime_badge || '实时研判已就绪';
  document.getElementById('kpiStrip').innerHTML = `
    <div class="kpi-card">
      <div class="k-label">① 核心宽基当日净申购</div>
      <div class="k-val ${clsNum(b.total_net_inflow_yi)}">${esc(fmt(b.total_net_inflow_yi, ' 亿', true, 1))}</div>
      <div class="k-sub">5日 ${esc(fmt(trend.cum_net_inflow_yi, '亿', true, 1))} (连买${Number(trend.consecutive_inflow_days||0)}天) ｜ 20日 ${esc(fmt(t20.cum_20d_inflow_yi, '亿', true, 0))}</div>
    </div>
    <div class="kpi-card">
      <div class="k-label">② 宽基护盘加权得分</div>
      <div class="k-val">${b.weighted_avg_score ?? '-'} <span style="font-size:13px;font-weight:700;color:var(--muted)">/ 100</span></div>
      <div class="k-sub">高确信共振 <strong>${Number(b.high_signal_count||0)}</strong> 只 ｜ 尾盘脉冲 <strong>${Number(b.tail_pulse_count||0)}</strong> 只</div>
    </div>
    <div class="kpi-card">
      <div class="k-label">③ 大小盘护盘资金重心</div>
      <div class="k-val ${clsNum(smid - large)}" style="font-size:calc(17.5px * var(--font-scale));">${Math.abs(smid) > Math.abs(large) ? '500/1000 领衔' : '300/50 压舱'}</div>
      <div class="k-sub">500+1000: <strong>${fmt(smid, '亿', true, 1)}</strong> ｜ 300+50: <strong>${fmt(large, '亿', true, 1)}</strong></div>
    </div>
    <div class="kpi-card">
      <div class="k-label">④ 量价×申赎真伪象限</div>
      <div class="k-val ${traps > 0 ? 'pos' : ''}" style="color:${traps > 0 ? 'var(--amber)' : 'var(--green)'}">${traps} 只冲高派发</div>
      <div class="k-sub">真金共振主升 <strong>${resCnt}</strong> 只 ｜ 行业合计 ${esc(fmt(r.total_sector_net_inflow_yi, '亿', true, 1))}</div>
    </div>
    <div class="kpi-card">
      <div class="k-label">⑤ 宽基1年估值分位 & 两融</div>
      <div class="k-val" style="color:${pctl !== null && pctl <= 25 ? 'var(--green)' : 'var(--text)'}">${pctl !== null && pctl !== undefined ? pctl.toFixed(1) + '%' : '-'}</div>
      <div class="k-sub">两融 ${esc(fmt(risk.latest_margin_yi, '亿', false, 0))} (较20日均 <span class="${clsNum(risk.margin_vs_20d_pct)}">${esc(fmt(risk.margin_vs_20d_pct, '%', true))}</span>)</div>
    </div>
    <div class="kpi-card">
      <div class="k-label">⑥ 跨境溢价温度计</div>
      <div class="k-val ${clsNum(r.max_cross_border_premium_pct)}">${esc(fmt(r.max_cross_border_premium_pct, '%', true))}</div>
      <div class="k-sub">港股恒科 ${hk ? esc(fmt(hk.premium_pct, '%', true)) : '-'} (鉴别额度死溢价)</div>
    </div>
  `;
}

// TAB 1: Executive Decision, Allocation, Dual Morning Reports & 6 Hard Rules
function renderBriefing(data) {
  const br = data.briefing || {};
  const alloc = br.allocation_plan || {buckets: []};
  const mr = br.morning_reports || {};
  const rules = br.hard_rules || [];
  const matrix = data.category_matrix || {categories: [], rows: []};

  const segColors = ['#1D4ED8', '#DC2626', '#059669', '#64748B'];
  const allocSegs = (alloc.buckets || []).map((bk, idx) =>
    `<div class="alloc-seg" style="width:${bk.weight}%;background:${segColors[idx % segColors.length]}" title="${esc(bk.bucket)} ${bk.weight}%">${bk.weight >= 12 ? esc(bk.bucket.split('·')[1] || bk.bucket) + ' ' + bk.weight + '%' : bk.weight + '%'}</div>`
  ).join('');

  const bucketCards = (alloc.buckets || []).map((bk, idx) => `
    <div class="bucket-card" style="border-top: 3px solid ${segColors[idx % segColors.length]}">
      <div class="bucket-head"><span>${esc(bk.bucket)}</span><span class="bucket-w">${bk.weight}%</span></div>
      <div style="margin-bottom:6px;"><span class="badge b-info">${esc(bk.tag)}</span></div>
      <div style="font-size:calc(12.5px * var(--font-scale));font-weight:700;margin-bottom:4px;">标的：${esc(bk.candidates)}</div>
      <div style="font-size:calc(12.5px * var(--font-scale));color:var(--muted);">${esc(bk.rationale)}</div>
    </div>
  `).join('');

  const buildReportHtml = (rep, keyLabel) => {
    if (!rep || !rep.title) return '';
    const fullTxt = `${rep.title}\n\n【核心边际变化】\n${rep.core_marginal_change}\n\n【传导与真伪推演】\n${rep.transmission_logic}\n\n【执行纪律】\n${(rep.action_instructions || []).join('\n')}`;
    const encoded = encodeURIComponent(fullTxt);
    return `
      <div class="report-card">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;">
          <div style="font-weight:900;font-size:calc(15px * var(--font-scale));line-height:1.45;">${esc(rep.title)}</div>
          <button onclick="copyText(decodeURIComponent('${encoded}'), '${esc(keyLabel)}')" style="flex-shrink:0;">一键复制</button>
        </div>
        <div class="report-block"><strong>【核心边际变化】</strong>\n${esc(rep.core_marginal_change)}</div>
        <div class="report-block"><strong>【传导逻辑与真伪辨析】</strong>\n${esc(rep.transmission_logic)}</div>
        <ul class="action-list">${(rep.action_instructions || []).map(x => `<li>${esc(x)}</li>`).join('')}</ul>
      </div>
    `;
  };

  const ruleBadgeCls = (st) => st === 'bullish' ? 'b-bull' : (st === 'warning' ? 'b-warn' : (st === 'danger' ? 'b-high' : 'b-info'));
  const rulesHtml = rules.map(r => `
    <div class="rule-card rule-${esc(r.status)}">
      <div class="rule-top">
        <span class="rule-dim">${esc(r.dimension)}</span>
        <span class="badge ${ruleBadgeCls(r.status)}">${esc(r.status_label)}</span>
      </div>
      <div class="rule-meta">
        <div><strong>触发标尺：</strong>${esc(r.trigger_condition)}</div>
        <div><strong>实时读数：</strong><code>${esc(r.current_reading)}</code></div>
      </div>
      <p class="rule-act">${esc(r.action_instruction)}</p>
    </div>
  `).join('');

  const mCols = matrix.categories || [];
  const mRows = [...(matrix.rows || [])].reverse().map(row => {
    const cells = mCols.map(cat => {
      const v = (row.by_category || {})[cat];
      return `<td class="num ${hmClass(v)} ${clsNum(v)}">${esc(fmt(v, '', true, 1))}</td>`;
    }).join('');
    return `<tr><td><code>${esc(row.trade_date)}</code></td><td class="num ${hmClass(row.total_yi)} ${clsNum(row.total_yi)}"><strong>${esc(fmt(row.total_yi, '亿', true, 1))}</strong></td>${cells}</tr>`;
  }).join('');

  document.getElementById('tab-briefing').innerHTML = `
    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">仓位温度计与四篮子配置指令 · <span style="color:var(--accent)">${esc(alloc.stance_label || '')}</span></h2>
          <div class="section-sub">基于【一级市场真申购强度 × 宽基1年估值分位 × 两融杠杆热度 × 行业申赎背离度】动态生成</div>
        </div>
        <span class="badge b-bull" style="font-size:calc(13px * var(--font-scale));padding:5px 12px;">建议权益总仓位：${alloc.equity_target_pct ?? 55}% ｜ 机动现金：${alloc.cash_reserve_pct ?? 45}%</span>
      </div>
      <div class="alloc-bar">${allocSegs}</div>
      <div class="grid-4">${bucketCards}</div>
    </div>

    <div class="grid-2">
      ${buildReportHtml(mr.trading_perspective, '交易实战晨报')}
      ${buildReportHtml(mr.advisory_perspective, '配置与投顾复盘')}
    </div>

    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">六维硬规则信号灯矩阵（定量阈值 × 实时读数 × 实操应对）</h2>
          <div class="section-sub">消除主观臆测：所有看多/排雷观点均绑定明确量化触发线与证伪条件</div>
        </div>
      </div>
      <div class="grid-2" style="margin-bottom:0;">${rulesHtml}</div>
    </div>

    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">近 10 个交易日核心宽基分指数净申购热力矩阵（单位：亿元）</h2>
          <div class="section-sub">自动剔除 ETF 份额折算/拆分异常；红底代表真金净申购锁仓，绿底代表一级市场净赎回派发</div>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>交易日</th><th class="num">核心宽基合计</th>${mCols.map(c => `<th class="num">${esc(c)}</th>`).join('')}</tr></thead>
          <tbody>${mRows || '<tr><td colspan="8">暂无分指数净申购数据</td></tr>'}</tbody>
        </table>
      </div>
    </div>
  `;
}

// 20-Day Broad Resonance Dual-Layer SVG Chart
function renderResonance20dSVG(t20, mode) {
  const series = (t20 && t20.series) || [];
  if (series.length < 2) return '<div style="color:var(--muted)">历史序列不足</div>';
  const w = 1120, h = 250, padL = 58, padR = 58, padT = 22, padB = 34;
  const plotW = w - padL - padR, plotH = h - padT - padB;
  const zeroY = padT + plotH * 0.56;

  const maxBar = Math.max(30, ...series.flatMap(s => [
    Math.abs(s.net_inflow_yi || 0),
    Math.abs(s.large_cap_yi || 0),
    Math.abs(s.smid_growth_yi || 0),
  ]));
  const barScale = (plotH * 0.44) / maxBar;
  const stepX = plotW / series.length;
  const bw = Math.max(10, Math.min(28, stepX * 0.56));

  const benchVals = series.map(s => s.bench_close).filter(Boolean);
  const bMin = Math.min(...benchVals) * 0.992, bMax = Math.max(...benchVals) * 1.008;
  const bSpan = Math.max(0.01, bMax - bMin);
  const yBench = (v) => padT + (1 - (v - bMin) / bSpan) * plotH;

  let barsSvg = '';
  series.forEach((s, i) => {
    const cx = padL + (i + 0.5) * stepX;
    if (mode === 'split') {
      const vL = s.large_cap_yi || 0, vS = s.smid_growth_yi || 0;
      const hL = Math.max(2, Math.abs(vL) * barScale), hS = Math.max(2, Math.abs(vS) * barScale);
      barsSvg += `<rect x="${(cx - bw/2).toFixed(1)}" y="${(vL >= 0 ? zeroY - hL : zeroY).toFixed(1)}" width="${(bw/2 - 1).toFixed(1)}" height="${hL.toFixed(1)}" rx="2" fill="#1D4ED8" opacity="0.85"><title>${s.trade_date} 大盘(300+50): ${fmt(vL,'亿',true,1)}</title></rect>`;
      barsSvg += `<rect x="${(cx + 1).toFixed(1)}" y="${(vS >= 0 ? zeroY - hS : zeroY).toFixed(1)}" width="${(bw/2 - 1).toFixed(1)}" height="${hS.toFixed(1)}" rx="2" fill="#DC2626" opacity="0.85"><title>${s.trade_date} 中小创: ${fmt(vS,'亿',true,1)}</title></rect>`;
    } else {
      const v = s.net_inflow_yi;
      if (v !== null && v !== undefined) {
        const bh = Math.max(3, Math.abs(v) * barScale);
        const y = v >= 0 ? zeroY - bh : zeroY;
        const col = v >= 0 ? 'var(--red)' : 'var(--green)';
        barsSvg += `<rect x="${(cx - bw/2).toFixed(1)}" y="${y.toFixed(1)}" width="${bw.toFixed(1)}" height="${bh.toFixed(1)}" rx="3" fill="${col}" opacity="0.82"><title>${s.trade_date} 净申购: ${fmt(v,'亿',true,1)}</title></rect>`;
        if (Math.abs(v) >= maxBar * 0.28 || i === series.length - 1) {
          const ty = v >= 0 ? y - 5 : y + bh + 12;
          barsSvg += `<text x="${cx.toFixed(1)}" y="${ty.toFixed(1)}" fill="var(--text)" font-size="10.5" font-weight="800" text-anchor="middle">${v>0?'+':''}${v.toFixed(0)}</text>`;
        }
      }
    }
    if (i % Math.max(1, Math.floor(series.length / 8)) === 0 || i === series.length - 1) {
      barsSvg += `<text x="${cx.toFixed(1)}" y="${h - 8}" fill="var(--muted)" font-size="11" text-anchor="middle">${esc(s.trade_date.slice(4))}</text>`;
    }
  });

  const linePts = series.map((s, i) => s.bench_close ? `${(padL + (i + 0.5) * stepX).toFixed(1)},${yBench(s.bench_close).toFixed(1)}` : null).filter(Boolean).join(' ');
  return `
    <svg viewBox="0 0 ${w} ${h}" style="width:100%;display:block;">
      <line x1="${padL}" y1="${zeroY.toFixed(1)}" x2="${w - padR}" y2="${zeroY.toFixed(1)}" stroke="var(--border-strong)" stroke-dasharray="4,4"/>
      <text x="${padL - 6}" y="${zeroY + 4}" fill="var(--muted)" font-size="11" text-anchor="end">0亿</text>
      <text x="${padL - 6}" y="${padT + 10}" fill="var(--muted)" font-size="11" text-anchor="end">+${maxBar.toFixed(0)}亿</text>
      <text x="${w - padR + 6}" y="${padT + 10}" fill="#D97706" font-size="11">300ETF ${bMax.toFixed(2)}</text>
      <text x="${w - padR + 6}" y="${h - padB}" fill="#D97706" font-size="11">${bMin.toFixed(2)}</text>
      ${barsSvg}
      ${linePts ? `<polyline fill="none" stroke="#D97706" stroke-width="2.5" points="${linePts}"/>` : ''}
    </svg>
    <div style="font-size:12px;color:var(--muted);margin-top:4px;">
      ${mode === 'split' ? '蓝柱：大盘宽基(沪深300+上证50)日净申购 ｜ 红柱：中小创宽基(500+1000+双创)日净申购' : '红柱：核心宽基单日净申购(亿元) ｜ 绿柱：单日净赎回(亿元)'} ｜ 橙线：华泰柏瑞沪深300ETF收盘价（右轴，直观验证“逢低托底收集、急涨放缓”节奏）
    </div>
  `;
}

// TAB 2: Broad ETFs + 20D Resonance + 5D Tail Matrix
function renderBroad(snap) {
  const b = snap.broad || {};
  const t20 = snap.trend_20d || {};
  const tailMat = snap.tail_5d_matrix || {dates: [], rows: []};

  const sortedSignals = [...(b.signals || [])].sort((a, z) => {
    const k = UI_STATE.broadSortKey;
    return (Number(z[k] ?? -99999)) - (Number(a[k] ?? -99999));
  });

  const rowsHtml = sortedSignals.map(s => {
    const cls = s.level === '高确信护盘' ? 'b-high' : (s.level === '中等关注' ? 'b-med' : 'b-low');
    const tailStr = s.tail_share_pct !== null && s.tail_share_pct !== undefined
      ? `${s.tail_share_pct.toFixed(1)}% (${s.tail_volume_ratio ? s.tail_volume_ratio.toFixed(1)+'x' : '-'})`
      : '-';
    const tailHtml = s.tail_pulse ? `<span class="pulse-cell">⚡ ${esc(tailStr)}</span>` : esc(tailStr);
    const inflow1d = s.share_anomaly ? '拆分剔除' : fmt(s.est_net_inflow_yi, '亿', true, 1);
    const pctl = s.price_percentile;
    const pCol = (pctl !== null && pctl <= 25) ? 'var(--green)' : ((pctl !== null && pctl >= 85) ? 'var(--red)' : 'var(--accent)');
    const fs = s.factor_scores || {};
    return `<tr>
      <td><code>${esc(s.ts_code)}</code><br/><span style="font-size:11.5px;color:var(--muted)">${esc(s.category)}</span></td>
      <td><strong>${esc(s.name)}</strong><br/><span style="font-size:11.5px;color:var(--muted)">权重 ${(Number(s.weight||0)*100).toFixed(0)}%</span></td>
      <td class="num ${clsNum(s.pct_chg)}"><strong>${esc(fmt(s.pct_chg, '%', true))}</strong><br/><span style="font-size:11.5px;color:var(--muted)">${esc(fmt(s.close, '', false, 3))}</span></td>
      <td>${renderSparkSVG(s.spark_10d)}</td>
      <td class="num">${esc(fmt(s.amount_yi, '亿'))}<br/><span style="font-size:11.5px;color:var(--muted)">量比 ${esc(fmt(s.volume_ratio, 'x'))}</span></td>
      <td class="num">${tailHtml}</td>
      <td class="num ${s.share_anomaly ? '' : clsNum(s.est_net_inflow_yi)}"><strong>${esc(inflow1d)}</strong></td>
      <td class="num ${clsNum(s.inflow_5d_yi)}">${esc(fmt(s.inflow_5d_yi, '亿', true, 1))}</td>
      <td class="num ${clsNum(s.inflow_20d_yi)}">${esc(fmt(s.inflow_20d_yi, '亿', true, 1))}</td>
      <td class="num ${clsNum(s.premium_pct)}">${esc(fmt(s.premium_pct, '%', true))}</td>
      <td>
        <span class="pctl-track"><span class="pctl-fill" style="width:${Math.min(100, pctl||0)}%;background:${pCol}"></span></span>
        <strong>${pctl !== null && pctl !== undefined ? pctl.toFixed(0)+'%' : '-'}</strong>
        <div style="font-size:11px;color:var(--muted)">距高点 ${esc(fmt(s.drawdown_1y_pct, '%', true, 1))}</div>
      </td>
      <td class="num" style="font-size:11.5px;color:var(--muted)">量${fs.volume ?? '-'} / 份${fs.share ?? '-'} / 向${fs.direction ?? '-'}</td>
      <td class="num"><strong>${Number(s.score).toFixed(1)}</strong><br/><span class="badge ${cls}">${esc(s.level)}</span></td>
      <td class="wrap-cell">${esc(s.diagnosis)}</td>
    </tr>`;
  }).join('');

  const tDates = tailMat.dates || [];
  const tailMatrixRows = (tailMat.rows || []).map(r => {
    const cells = (r.cells || []).map(c => {
      if (c.tail_share_pct === null || c.tail_share_pct === undefined) return '<td class="num" style="color:var(--muted)">-</td>';
      const txt = `${c.tail_share_pct.toFixed(1)}% (${c.tail_volume_ratio ? c.tail_volume_ratio.toFixed(1)+'x' : '-'})`;
      return `<td class="num">${c.tail_pulse ? `<span class="pulse-cell">⚡ ${esc(txt)}</span>` : esc(txt)}</td>`;
    }).join('');
    return `<tr><td><code>${esc(r.ts_code)}</code></td><td><strong>${esc(r.name)}</strong></td><td>${esc(r.category)}</td><td class="num"><strong>${r.pulse_days_5d}</strong> 天</td>${cells}</tr>`;
  }).join('');

  document.getElementById('tab-broad').innerHTML = `
    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">近 ${t20.days || 20} 个交易日核心宽基净申购 × 沪深300价格共振图</h2>
          <div class="section-sub">近20日累计净申购 <strong>${esc(fmt(t20.cum_20d_inflow_yi, '亿元', true, 1))}</strong>（${t20.positive_days_20d || 0}/${t20.total_valid_days_20d || 0} 个交易日呈净流入）</div>
        </div>
        <div class="btn-group">
          <button class="${UI_STATE.broadChartMode === 'total' ? 'btn-active' : ''}" onclick="setBroadChart('total')">核心宽基合计</button>
          <button class="${UI_STATE.broadChartMode === 'split' ? 'btn-active' : ''}" onclick="setBroadChart('split')">大盘(300+50) vs 中小创拆分</button>
        </div>
      </div>
      ${renderResonance20dSVG(t20, UI_STATE.broadChartMode)}
    </div>

    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">10 只核心宽基 ETF 三因子 + 尾盘切片 + 多周期申赎全维表</h2>
          <div class="section-sub">点击右侧按钮可切换排序维度；同时展示 1日 / 5日 / 20日净申购，一眼区分“单日脉冲”与“持续锁仓主线”</div>
        </div>
        <div class="btn-group">
          <button class="${UI_STATE.broadSortKey === 'score' ? 'btn-active' : ''}" onclick="setBroadSort('score')">按综合分</button>
          <button class="${UI_STATE.broadSortKey === 'est_net_inflow_yi' ? 'btn-active' : ''}" onclick="setBroadSort('est_net_inflow_yi')">按当日净申购</button>
          <button class="${UI_STATE.broadSortKey === 'inflow_5d_yi' ? 'btn-active' : ''}" onclick="setBroadSort('inflow_5d_yi')">按5日净申购</button>
          <button class="${UI_STATE.broadSortKey === 'tail_share_pct' ? 'btn-active' : ''}" onclick="setBroadSort('tail_share_pct')">按尾盘占比</button>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr>
            <th>代码/指数</th><th>名称/权重</th><th class="num">涨跌幅/收盘</th><th>近10日走势</th>
            <th class="num">成交额/量比</th><th class="num">14:30-14:55尾盘</th>
            <th class="num">当日净申购</th><th class="num">5日累计</th><th class="num">20日累计</th>
            <th class="num">溢价率</th><th>1年价格分位</th><th class="num">因子分(量/份/向)</th><th class="num">综合分</th><th>定性诊断</th>
          </tr></thead>
          <tbody>${rowsHtml}</tbody>
        </table>
      </div>
    </div>

    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">近 5 个交易日 14:30 → 14:55 尾盘 30 分钟脉冲追踪矩阵</h2>
          <div class="section-sub">判定标准：尾盘30分钟成交占全天 ≥ 28% 或较自身历史尾盘均量 ≥ 2.2x（⚡高亮为触发脉冲）</div>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>代码</th><th>名称</th><th>指数</th><th class="num">5日脉冲次数</th>${tDates.map(d => `<th class="num">${esc(d.slice(4))}</th>`).join('')}</tr></thead>
          <tbody>${tailMatrixRows}</tbody>
        </table>
      </div>
    </div>
  `;
}

window.setBroadChart = (m) => { UI_STATE.broadChartMode = m; renderBroad(CURRENT_SNAP); };
window.setBroadSort  = (k) => { UI_STATE.broadSortKey = k; renderBroad(CURRENT_SNAP); };

// 4-Quadrant Price vs Inflow Scatter SVG
function renderQuadrantSVG(points, horizon) {
  const valid = (points || []).filter(p => {
    const x = horizon === '5d' ? p.pct_5d : p.pct_1d;
    const y = horizon === '5d' ? p.inflow_5d_yi : p.inflow_1d_yi;
    return x !== null && x !== undefined && y !== null && y !== undefined;
  });
  if (!valid.length) return '<div style="color:var(--muted)">暂无有效象限坐标数据</div>';

  const w = 680, h = 340, pad = 46;
  const xs = valid.map(p => horizon === '5d' ? p.pct_5d : p.pct_1d);
  const ys = valid.map(p => horizon === '5d' ? p.inflow_5d_yi : p.inflow_1d_yi);
  const maxX = Math.max(4, ...xs.map(Math.abs)) * 1.15;
  const maxY = Math.max(15, ...ys.map(Math.abs)) * 1.15;

  const cx = w / 2, cy = h / 2;
  const xAt = (v) => cx + (v / maxX) * (w / 2 - pad);
  const yAt = (v) => cy - (v / maxY) * (h / 2 - pad);

  const dots = valid.map((p, idx) => {
    const xv = horizon === '5d' ? p.pct_5d : p.pct_1d;
    const yv = horizon === '5d' ? p.inflow_5d_yi : p.inflow_1d_yi;
    const px = xAt(xv), py = yAt(yv);
    const r = Math.max(5, Math.min(13, Math.sqrt(p.amount_yi || 5) * 1.1));
    const col = (yv >= 1 && xv >= 0.3) ? '#DC2626' : ((yv <= -1 && xv >= 2) ? '#D97706' : (yv >= 1 ? '#059669' : '#64748B'));
    const shortName = p.name.replace(/华泰柏瑞|易方达|华夏|南方|嘉实|国泰|国联安|博时|ETF/g, '');
    const dy = (idx % 2 === 0) ? -r - 4 : r + 11;
    return `<g>
      <circle cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="${r.toFixed(1)}" fill="${col}" fill-opacity="0.78" stroke="#fff" stroke-width="1.2">
        <title>${p.name}(${p.ts_code}) 涨幅:${fmt(xv,'%',true)} 净申购:${fmt(yv,'亿',true,1)} 成交:${fmt(p.amount_yi,'亿')}</title>
      </circle>
      <text x="${px.toFixed(1)}" y="${(py + dy).toFixed(1)}" font-size="10.5" font-weight="700" fill="var(--text)" text-anchor="middle">${esc(shortName)}</text>
    </g>`;
  }).join('');

  return `
    <svg viewBox="0 0 ${w} ${h}" style="width:100%;display:block;border:1px solid var(--border);border-radius:10px;background:var(--subcard);">
      <rect x="${cx}" y="${pad/2}" width="${w/2 - pad/2}" height="${cy - pad/2}" fill="rgba(220,38,38,0.06)"/>
      <rect x="${cx}" y="${cy}" width="${w/2 - pad/2}" height="${h/2 - pad/2}" fill="rgba(245,158,11,0.09)"/>
      <rect x="${pad/2}" y="${pad/2}" width="${cx - pad/2}" height="${cy - pad/2}" fill="rgba(5,150,105,0.06)"/>
      <line x1="${pad/2}" y1="${cy}" x2="${w - pad/2}" y2="${cy}" stroke="var(--border-strong)" stroke-width="1.5"/>
      <line x1="${cx}" y1="${pad/2}" x2="${cx}" y2="${h - pad/2}" stroke="var(--border-strong)" stroke-width="1.5"/>
      <text x="${w - pad}" y="${pad}" fill="var(--red)" font-size="11.5" font-weight="800" text-anchor="end">右上 Q1：量价申赎共振（真主升）</text>
      <text x="${pad}" y="${pad}" fill="var(--green)" font-size="11.5" font-weight="800">左上 Q2：逆势逢跌托底（护盘吸筹）</text>
      <text x="${w - pad}" y="${h - 14}" fill="var(--amber)" font-size="11.5" font-weight="800" text-anchor="end">右下 Q3：大涨却净赎回（诱多派发陷阱！）</text>
      <text x="${pad}" y="${h - 14}" fill="var(--muted)" font-size="11.5" font-weight="700">左下 Q4：价跌份额流出（弱势观望）</text>
      ${dots}
    </svg>
  `;
}

// TAB 3: Sector Divergence, 4-Quadrant Scatter & Cross-Border QDII Thermometer
function renderRegime(snap) {
  const r = snap.regime || {};
  const qs = ((snap.briefing || {}).quadrant_summary) || {groups: {}, points: []};
  const g = qs.groups || {};

  const sRows = (r.sector_items || []).map(s => {
    const qCol = s.flow_quadrant === 'Q1_RESONANCE' ? 'b-bull' : (s.flow_quadrant === 'Q3_DIVERGENCE_TRAP' ? 'b-warn' : (s.flow_quadrant === 'Q2_DIP_SUPPORT' ? 'b-ok' : 'b-low'));
    const inflow = s.share_anomaly ? '拆分剔除' : fmt(s.est_net_inflow_yi, '亿', true, 2);
    return `<tr>
      <td><code>${esc(s.ts_code)}</code></td><td><strong>${esc(s.name)}</strong></td><td>${esc(s.category)}</td>
      <td class="num ${clsNum(s.pct_chg)}"><strong>${esc(fmt(s.pct_chg, '%', true))}</strong></td>
      <td class="num ${clsNum(s.pct_5d)}">${esc(fmt(s.pct_5d, '%', true))}</td>
      <td>${renderSparkSVG(s.spark_10d)}</td>
      <td class="num">${esc(fmt(s.amount_yi, '亿'))} (${esc(fmt(s.volume_ratio, 'x'))})</td>
      <td class="num ${s.share_anomaly ? '' : clsNum(s.est_net_inflow_yi)}"><strong>${esc(inflow)}</strong></td>
      <td class="num ${clsNum(s.inflow_5d_yi)}">${esc(fmt(s.inflow_5d_yi, '亿', true, 2))}</td>
      <td class="num ${clsNum(s.inflow_20d_yi)}">${esc(fmt(s.inflow_20d_yi, '亿', true, 2))}</td>
      <td class="num ${clsNum(s.premium_pct)}">${esc(fmt(s.premium_pct, '%', true))}</td>
      <td class="num">${s.price_percentile !== null && s.price_percentile !== undefined ? s.price_percentile.toFixed(0)+'%' : '-'}</td>
      <td><span class="badge ${qCol}">${esc(s.quadrant_label || '-')}</span></td>
    </tr>`;
  }).join('');

  const cRows = (r.cross_border_items || []).map(c => {
    const diff10 = (c.premium_pct !== null && c.avg_10d_premium_pct !== null) ? (c.premium_pct - c.avg_10d_premium_pct) : null;
    const verdict = (c.premium_pct >= 10 && diff10 !== null && diff10 < 3)
      ? '<span class="badge b-warn">QDII额度长期死溢价·禁追高</span>'
      : (c.premium_pct >= 10 ? '<span class="badge b-high">突发抢筹溢价飙升</span>' : '<span class="badge b-ok">折溢价健康·套利顺畅</span>');
    return `<tr>
      <td><code>${esc(c.ts_code)}</code></td><td><strong>${esc(c.name)}</strong></td><td>${esc(c.category)}</td>
      <td class="num ${clsNum(c.pct_chg)}">${esc(fmt(c.pct_chg, '%', true))}</td>
      <td>${renderSparkSVG(c.spark_10d)}</td>
      <td class="num">${esc(fmt(c.amount_yi, '亿'))}</td>
      <td class="num ${clsNum(c.premium_pct)}"><strong>${esc(fmt(c.premium_pct, '%', true))}</strong></td>
      <td class="num">${esc(fmt(c.avg_10d_premium_pct, '%', true))}</td>
      <td class="num ${clsNum(diff10)}">${esc(fmt(diff10, 'pct', true))}</td>
      <td>${c.nav_lag_days ? `T-${c.nav_lag_days} 官方净值` : '当日实时IOPV/净值'}</td>
      <td>${verdict}</td>
    </tr>`;
  }).join('');

  document.getElementById('tab-regime').innerHTML = `
    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">18 只境内宽基+行业 ETF“涨跌幅 × 一级净申购”四象限真伪检验图</h2>
          <div class="section-sub">圆圈大小代表当日成交额；专门抓出“场内暴涨但场外机构大举赎回”的诱多陷阱</div>
        </div>
        <div class="btn-group">
          <button class="${UI_STATE.quadrantHorizon === '1d' ? 'btn-active' : ''}" onclick="setQuadHorizon('1d')">当日 (1D) 象限</button>
          <button class="${UI_STATE.quadrantHorizon === '5d' ? 'btn-active' : ''}" onclick="setQuadHorizon('5d')">近 5 日累计 (5D) 象限</button>
        </div>
      </div>
      <div class="grid-2" style="align-items:center;margin-bottom:0;">
        <div>${renderQuadrantSVG(qs.points, UI_STATE.quadrantHorizon)}</div>
        <div style="display:flex;flex-direction:column;gap:10px;">
          <div class="bucket-card" style="border-left:4px solid var(--red);">
            <div style="font-weight:800;color:var(--red);margin-bottom:4px;">右上 Q1 · 量价申赎共振（真金主升，顺势核心持有）</div>
            <div style="font-size:calc(13px * var(--font-scale));">${esc((g.Q1_RESONANCE || []).join('、') || '今日暂无')}</div>
          </div>
          <div class="bucket-card" style="border-left:4px solid var(--amber);">
            <div style="font-weight:800;color:var(--amber);margin-bottom:4px;">右下 Q3 · 大涨却净赎回（机构趁冲高派发，严禁追高！）</div>
            <div style="font-size:calc(13px * var(--font-scale));">${esc((g.Q3_DIVERGENCE_TRAP || []).join('、') || '今日暂无背离标的')}</div>
          </div>
          <div class="bucket-card" style="border-left:4px solid var(--green);">
            <div style="font-weight:800;color:var(--green);margin-bottom:4px;">左上 Q2 · 逆势逢跌托底（下跌获净申购，左侧关注）</div>
            <div style="font-size:calc(13px * var(--font-scale));">${esc((g.Q2_DIP_SUPPORT || []).join('、') || '今日暂无')}</div>
          </div>
          <div class="bucket-card" style="border-left:4px solid var(--muted);">
            <div style="font-weight:800;color:var(--muted);margin-bottom:4px;">其他 · 存量平衡或走弱流出</div>
            <div style="font-size:calc(13px * var(--font-scale));">${esc([...(g.Q4_WEAK_OUTFLOW||[]), ...(g.NEUTRAL||[])].join('、') || '无')}</div>
          </div>
        </div>
      </div>
    </div>

    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">8 大行业主题 ETF 多周期资金流向与背离核验</h2>
          <div class="section-sub">风格研判：${esc(r.style_signal || '')}</div>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>代码</th><th>名称</th><th>行业</th><th class="num">当日涨跌</th><th class="num">5日涨跌</th><th>10日走势</th><th class="num">成交额(量比)</th><th class="num">当日净申购</th><th class="num">5日净申购</th><th class="num">20日净申购</th><th class="num">溢价率</th><th class="num">1年分位</th><th>真伪象限</th></tr></thead>
          <tbody>${sRows}</tbody>
        </table>
      </div>
    </div>

    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">跨境 QDII 溢价拆解温度计（对比近10日均溢价与港股参照系）</h2>
          <div class="section-sub">核心逻辑：若美股QDII高溢价但较10日均值偏离小、且港股ETF无高溢价，则属外汇额度封顶死溢价而非A股突发失血</div>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>代码</th><th>名称</th><th>市场</th><th class="num">当日涨跌</th><th>10日走势</th><th class="num">成交额</th><th class="num">今日溢价率</th><th class="num">近10日均溢价</th><th class="num">较10日偏离</th><th>净值参考基准</th><th>定性结论</th></tr></thead>
          <tbody>${cRows}</tbody>
        </table>
      </div>
    </div>
  `;
}
window.setQuadHorizon = (h) => { UI_STATE.quadrantHorizon = h; renderRegime(CURRENT_SNAP); };

// TAB 4: Margin Leverage & Valuation Percentile Radar
function renderMarginSVG(marginHist) {
  const series = (marginHist && marginHist.series) || [];
  if (series.length < 2) return '<div style="color:var(--muted)">两融历史样本不足</div>';
  const vals = series.flatMap(x => [x.rzrqye_yi, x.ma20_yi]).filter(v => v !== null && v !== undefined);
  const minV = Math.min(...vals) * 0.994, maxV = Math.max(...vals) * 1.006;
  const span = Math.max(1, maxV - minV);
  const w = 960, h = 220, padL = 68, padR = 26, padT = 18, padB = 30;
  const plotW = w - padL - padR, plotH = h - padT - padB;
  const xAt = (i) => padL + (i / (series.length - 1)) * plotW;
  const yAt = (v) => padT + (1 - (v - minV) / span) * plotH;

  const pts = series.map((s, i) => `${xAt(i).toFixed(1)},${yAt(s.rzrqye_yi).toFixed(1)}`).join(' ');
  const maPts = series.map((s, i) => s.ma20_yi ? `${xAt(i).toFixed(1)},${yAt(s.ma20_yi).toFixed(1)}` : null).filter(Boolean).join(' ');
  const yTicks = [minV, (minV + maxV) / 2, maxV].map(v => {
    const y = yAt(v).toFixed(1);
    return `<line x1="${padL}" y1="${y}" x2="${w-padR}" y2="${y}" stroke="var(--border)" stroke-dasharray="3,3"/><text x="${padL-8}" y="${Number(y)+4}" fill="var(--muted)" font-size="11" text-anchor="end">${v.toFixed(0)}亿</text>`;
  }).join('');
  const step = Math.max(1, Math.floor(series.length / 7));
  const xTicks = series.map((s, i) => (i % step === 0 || i === series.length - 1) ? `<text x="${xAt(i).toFixed(1)}" y="${h-8}" fill="var(--muted)" font-size="11" text-anchor="middle">${esc(s.trade_date.slice(4))}</text>` : '').join('');
  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;display:block;">
    ${yTicks}${xTicks}
    ${maPts ? `<polyline fill="none" stroke="#D97706" stroke-width="2" stroke-dasharray="5,4" points="${maPts}"/>` : ''}
    <polyline fill="none" stroke="var(--accent)" stroke-width="2.8" points="${pts}"/>
  </svg>
  <div style="font-size:12px;color:var(--muted);margin-top:4px;">蓝实线：沪深两融余额合计（亿元） ｜ 橙虚线：20日滚动均值（低于均线代表杠杆出清安全，高于均线+3%叠加高分位触发拥挤预警）</div>`;
}

function renderMargin(snap) {
  const b = snap.broad || {};
  const risk = b.risk_gate || {};
  const mh = snap.margin_history || {};
  const series = [...(mh.series || [])].reverse();

  const pctlRows = (b.signals || []).map(s => {
    const p = s.price_percentile;
    const cls = (p !== null && p <= 25) ? 'b-ok' : ((p !== null && p >= 85) ? 'b-high' : 'b-low');
    const col = (p !== null && p <= 25) ? 'var(--green)' : ((p !== null && p >= 85) ? 'var(--red)' : 'var(--accent)');
    return `<tr>
      <td><code>${esc(s.ts_code)}</code></td><td><strong>${esc(s.name)}</strong></td>
      <td class="num">${esc(fmt(s.close, '', false, 3))}</td>
      <td class="num">${esc(fmt(s.low_1y, '', false, 3))} ~ ${esc(fmt(s.high_1y, '', false, 3))}</td>
      <td class="num ${clsNum(s.drawdown_1y_pct)}">${esc(fmt(s.drawdown_1y_pct, '%', true, 1))}</td>
      <td>
        <span class="pctl-track" style="width:120px;"><span class="pctl-fill" style="width:${Math.min(100, p||0)}%;background:${col}"></span></span>
        <span class="badge ${cls}">${p !== null && p !== undefined ? p.toFixed(1)+'%' : '-'}</span>
      </td>
    </tr>`;
  }).join('');

  const mRows = series.map(m => `<tr>
    <td><code>${esc(m.trade_date)}</code></td>
    <td class="num"><strong>${esc(fmt(m.rzrqye_yi, ' 亿'))}</strong></td>
    <td class="num">${esc(fmt(m.rzye_yi, ' 亿'))}</td>
    <td class="num">${esc(fmt(m.rqye_yi, ' 亿'))}</td>
    <td class="num ${clsNum(m.chg_1d_yi)}">${esc(fmt(m.chg_1d_yi, ' 亿', true))}</td>
    <td class="num">${esc(fmt(m.ma20_yi, ' 亿'))}</td>
  </tr>`).join('');

  document.getElementById('tab-margin').innerHTML = `
    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">全市场沪深两融余额走势 × 20日均线偏离度（近 ${series.length} 个交易日）</h2>
          <div class="section-sub">当前风控总评：<strong>${esc(risk.risk_gate_status || '')}</strong></div>
        </div>
      </div>
      ${renderMarginSVG(mh)}
    </div>

    <div class="grid-2">
      <div class="section-box" style="margin-bottom:0;">
        <div class="section-head"><h2 class="section-title">10 大宽基 1 年价格分位尺与回撤安全垫（≤25%底部安全垫 / ≥85%拥挤区）</h2></div>
        <div class="table-wrap">
          <table><thead><tr><th>代码</th><th>名称</th><th class="num">最新价</th><th class="num">1年区间(低~高)</th><th class="num">距1年高点</th><th>1年分位位置</th></tr></thead><tbody>${pctlRows}</tbody></table>
        </div>
      </div>
      <div class="section-box" style="margin-bottom:0;">
        <div class="section-head"><h2 class="section-title">沪深两市融资融券余额每日明细流水</h2></div>
        <div class="table-wrap" style="max-height:460px;overflow-y:auto;">
          <table><thead><tr><th>交易日</th><th class="num">两融余额</th><th class="num">融资余额</th><th class="num">融券余额</th><th class="num">单日增减</th><th class="num">20日均线</th></tr></thead><tbody>${mRows}</tbody></table>
        </div>
      </div>
    </div>
  `;
}

// TAB 5: 3-Layer National Team Holdings & Huijin Dual-Account Landscape
function renderHoldings(snap) {
  const land = snap.holdings_landscape || {accounts: []};
  const top10 = snap.etf_top10 || {summary_counts: {}, changes: []};
  const st = snap.etf_structure || {items: []};
  const h = snap.holdings || {summary_counts: {}, changes: []};

  const acctCards = (land.accounts || []).map((a, idx) => {
    const colors = ['#1D4ED8', '#DC2626', '#D97706', '#059669'];
    return `<div class="bucket-card" style="border-top:4px solid ${colors[idx % colors.length]}">
      <div style="font-weight:900;font-size:calc(15px * var(--font-scale));margin-bottom:4px;">${esc(a.account_name)}</div>
      <div style="margin-bottom:8px;"><span class="badge b-info">${esc(a.role)}</span></div>
      <div style="display:flex;justify-content:space-between;font-size:calc(13px * var(--font-scale));margin-bottom:4px;">
        <span>覆盖宽基：<strong>${a.etf_count} 只</strong></span>
        <span>估算持仓市值：<strong>${fmt(a.est_mkv_yi, ' 亿元', false, 1)}</strong></span>
      </div>
      <div style="font-size:calc(12.5px * var(--font-scale));color:var(--text-sec);">
        份额变化：${fmt(a.prev_share_yi, '亿份')} → <strong>${fmt(a.curr_share_yi, '亿份')}</strong>
        （<span class="${clsNum(a.delta_share_yi)}">${fmt(a.delta_share_yi, '亿份', true)}</span> ｜ 加仓${a.actions['加仓']||0}/不变${a.actions['不变']||0}/减仓${a.actions['减仓']||0}）
      </div>
    </div>`;
  }).join('');

  const filteredTop10 = (top10.changes || []).filter(c => {
    const f = UI_STATE.top10Filter;
    if (f === 'add') return c.action === '加仓' || c.action === '新进';
    if (f === 'huijin_inv') return (c.holder_name || '').includes('中央汇金投资');
    if (f === 'huijin_amc') return (c.holder_name || '').includes('汇金资管') || (c.holder_name || '').includes('中央汇金资产管理');
    return true;
  });

  const renderHoldTable = (list, isEtf) => list.map(c => {
    const cls = (c.action === '新进' || c.action === '加仓') ? 'b-high' : ((c.action === '减仓' || c.action === '退出') ? 'b-ok' : 'b-low');
    return `<tr>
      <td><code>${esc(c.ts_code)}</code></td><td><strong>${esc(c.target_name)}</strong></td>
      <td>${esc(c.holder_type)}</td><td class="wrap-cell">${esc(c.holder_name)}</td>
      <td><span class="badge ${cls}">${esc(c.action)}</span></td>
      <td class="num">${esc(fmt(c.prev_amount))}</td>
      <td class="num"><strong>${esc(fmt(c.curr_amount))}</strong></td>
      <td class="num ${clsNum(c.delta_amount)}">${esc(fmt(c.delta_amount, '', true))}</td>
      ${isEtf ? `<td class="num"><strong>${esc(fmt(c.hold_ratio, '%'))}</strong></td>` : ''}
      <td class="num">${esc(fmt(c.mkv_yi, ' 亿'))}</td>
    </tr>`;
  }).join('');

  const stRows = (st.items || []).map(x => `<tr>
    <td><code>${esc(x.ts_code)}</code></td><td><strong>${esc(x.name)}</strong></td><td>${esc(x.category)}</td>
    <td>
      <span class="dual-bar">
        <span style="width:${Math.min(100, x.inst_pct||0)}%;background:var(--accent)"></span>
        <span style="width:${Math.min(100, x.retail_pct||0)}%;background:#F59E0B"></span>
      </span>
      <strong>${esc(fmt(x.inst_pct, '%'))}</strong>
    </td>
    <td class="num ${clsNum(x.delta_inst_pct)}">${esc(fmt(x.delta_inst_pct, 'pct', true))}</td>
    <td class="num">${esc(fmt(x.inst_share_yi, ' 亿份'))}</td>
    <td class="num ${clsNum(x.delta_inst_share_yi)}"><strong>${esc(fmt(x.delta_inst_share_yi, ' 亿份', true))}</strong></td>
    <td class="num">${esc(fmt(x.retail_pct, '%'))}</td>
    <td class="num">${esc(fmt(x.total_share_yi, ' 亿份'))}</td>
    <td><a href="${esc(x.report_url)}" target="_blank" rel="noopener">F10核验 ↗</a></td>
  </tr>`).join('');

  document.getElementById('tab-holdings').innerHTML = `
    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">国家队“双账户分工”与三频筹码生命周期全景（核心宽基年报合计约 ${fmt(land.etf_top10_total_mkv_yi, '亿元', false, 0)}）</h2>
          <div class="section-sub">打通【年报前十大明牌 × 中报机构结构迁移 × 日频实时申赎】三层证据链，看懂国家队真实操作规律</div>
        </div>
      </div>
      <div class="report-block" style="margin-top:0;margin-bottom:14px;border-left:4px solid var(--accent);">
        <strong>【三频共振核心结论】</strong>${esc(land.lifecycle_summary || '')}
      </div>
      <div class="grid-3" style="margin-bottom:0;">${acctCards}</div>
    </div>

    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">第一层底牌 · 核心宽基 ETF 官方年报 PDF 前十大“国家队”持有人明牌（${esc(top10.prev_period || '-')} → ${esc(top10.latest_period || '-')}）</h2>
          <div class="section-sub">注：年报每年3月底披露；2026中报新规模板已取消前十名列表，仅保留下方第二层机构占比与≥20%单一持有人附注</div>
        </div>
        <div class="btn-group">
          <button class="${UI_STATE.top10Filter === 'all' ? 'btn-active' : ''}" onclick="setTop10Filter('all')">全部 (${(top10.changes||[]).length})</button>
          <button class="${UI_STATE.top10Filter === 'add' ? 'btn-active' : ''}" onclick="setTop10Filter('add')">仅看加仓</button>
          <button class="${UI_STATE.top10Filter === 'huijin_inv' ? 'btn-active' : ''}" onclick="setTop10Filter('huijin_inv')">汇金投资(底仓)</button>
          <button class="${UI_STATE.top10Filter === 'huijin_amc' ? 'btn-active' : ''}" onclick="setTop10Filter('huijin_amc')">汇金资管(机动)</button>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>代码</th><th>ETF 名称</th><th>阵营</th><th>持有人全称</th><th>变动</th><th class="num">上期持有(万份)</th><th class="num">本期持有(万份)</th><th class="num">增减变动(万份)</th><th class="num">占总份额比</th><th class="num">按最新价估算市值</th></tr></thead>
          <tbody>${renderHoldTable(filteredTop10, true) || '<tr><td colspan="10">暂无符合筛选条件的记录</td></tr>'}</tbody>
        </table>
      </div>
    </div>

    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">第二层底牌 · 22 只监控 ETF 官方定期报告机构 vs 个人筹码迁移（${esc(st.prev_period || '-')} → ${esc(st.latest_period || '-')}）</h2>
          <div class="section-sub">蓝色进度条为机构占比，橙色为个人占比；对比机构持有份额增减可清晰识别半年度级别机构调仓方向</div>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>代码</th><th>名称</th><th>类别</th><th>机构占比(蓝:机构/橙:个人)</th><th class="num">机构占比变化</th><th class="num">本期机构份额</th><th class="num">机构份额增减</th><th class="num">个人占比</th><th class="num">基金总份额</th><th>官方公告</th></tr></thead>
          <tbody>${stRows}</tbody>
        </table>
      </div>
    </div>

    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">第三层底牌 · A 股七大权重股国家队季报持仓比对（${esc(h.prev_period || '-')} → ${esc(h.latest_period || '-')}）</h2>
          <div class="section-sub">季度更新（4月/8月/10月底），合计持仓市值约 ${fmt(land.benchmark_stock_total_mkv_yi, '亿元', false, 0)}</div>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>代码</th><th>标的</th><th>阵营</th><th>机构名称</th><th>变动</th><th class="num">上期持仓(万股)</th><th class="num">本期持仓(万股)</th><th class="num">增减变动(万股)</th><th class="num">期末持仓市值</th></tr></thead>
          <tbody>${renderHoldTable(h.changes || [], false)}</tbody>
        </table>
      </div>
    </div>
  `;
}
window.setTop10Filter = (f) => { UI_STATE.top10Filter = f; renderHoldings(CURRENT_SNAP); };

// TAB 6: Methodology, Scoring Formula & 4 Classic Misjudgments
function renderGuide() {
  document.getElementById('tab-guide').innerHTML = `
    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">一、三因子 + 尾盘脉冲定量打分模型（0 ~ 100 分）</h2>
          <div class="section-sub">为什么单看成交额放量会频繁误判？必须用盘后一级市场份额增量给日内异动“确权”</div>
        </div>
      </div>
      <div class="grid-3" style="margin-bottom:0;">
        <div class="bucket-card">
          <div class="bucket-head"><span>因子 1 · 量能异动度</span><span class="bucket-w">权重 35%</span></div>
          <p style="margin:6px 0 0;font-size:calc(13px * var(--font-scale));">计算当日成交额相对前 20 日均量的量比（Volume Ratio）。量比 ≥ 1.8x 进入活跃区，≥ 3.0x 满分；捕捉国家队盘中密集挂单吸筹痕迹。</p>
        </div>
        <div class="bucket-card">
          <div class="bucket-head"><span>因子 2 · 一级份额净申购</span><span class="bucket-w">权重 45%</span></div>
          <p style="margin:6px 0 0;font-size:calc(13px * var(--font-scale));">核心确权因子！二级市场买卖只换手不增份额；唯有做市商/大机构在一级市场真金白银申购，次日公布的基金总份额才会净增长。自动过滤份额折算/拆分假暴增。</p>
        </div>
        <div class="bucket-card">
          <div class="bucket-head"><span>因子 3 · 溢价抢筹与尾盘脉冲</span><span class="bucket-w">权重 20%</span></div>
          <p style="margin:6px 0 0;font-size:calc(13px * var(--font-scale));">综合评估收盘较 IOPV/NAV 溢价率（买盘主动顶格扫货推升溢价）、下影线承接力度，以及 14:30→14:55 尾盘 30 分钟成交占比/历史尾盘量比脉冲。</p>
        </div>
      </div>
    </div>

    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">二、四大常见实战误判纠偏对照表（如何得出正确观点）</h2>
          <div class="section-sub">避免把游资情绪当国家队护盘、把额度受限当资金外逃、把逆周期稳定器当死多头</div>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>常见表象</th><th>散户典型误判</th><th>一手数据真相（系统检验法）</th><th>正确实操应对</th></tr></thead>
          <tbody>
            <tr>
              <td><strong>芯片/科创 ETF 单日暴涨 +15%~+20%</strong></td>
              <td class="wrap-cell">误以为机构/国家队主攻科技主线，次日开盘重仓追高</td>
              <td class="wrap-cell">查盘后一级市场份额：若净申购为负（如暴涨+17%但份额净赎回-35亿），说明是场内情绪逼空抢筹，机构正在趁溢价大举赎回派发</td>
              <td class="wrap-cell"><span class="badge b-warn">严禁追高</span> 归入右下 Q3 背离陷阱区，等待回踩且份额重新转正后再介入</td>
            </tr>
            <tr>
              <td><strong>尾盘 14:30 后成交额突然放大 2.5 倍</strong></td>
              <td class="wrap-cell">只要看到尾盘放量就无脑跟买，认为必是国家队扫货</td>
              <td class="wrap-cell">区分“真脉冲”与“伪脉冲”：唯有【尾盘脉冲 + 盘后份额净增】才是真扫货；若盘后份额净赎回，实为日内套利盘尾盘平仓对倒</td>
              <td class="wrap-cell"><span class="badge b-bull">双确认跟随</span> 盘中轻仓试错，20:30 盘后核验份额净增后再确认加仓</td>
            </tr>
            <tr>
              <td><strong>美股纳指/标普 ETF 溢价率高达 +20%</strong></td>
              <td class="wrap-cell">恐慌认为国内资金不计成本逃离 A 股，并跟风高溢价买入美股 QDII</td>
              <td class="wrap-cell">横向对照港股恒生科技溢价率（如 -0.59%）及纳指近 10 日均溢价（+19.9%）：高溢价纯属基金公司外汇 QDII 额度用尽停申所致</td>
              <td class="wrap-cell"><span class="badge b-high">双忌原则</span> 既不必因此恐慌看空 A 股，更严禁在场内接盘 +20% 死溢价 QDII</td>
            </tr>
            <tr>
              <td><strong>看到年报汇金持有几千亿宽基 ETF</strong></td>
              <td class="wrap-cell">认为国家队“只买不卖”，在指数 85%+ 高分位依然满仓死扛</td>
              <td class="wrap-cell">对照汇金双账户与中报结构：汇金投资底仓不动，但汇金资管与险资在 2026H1 市场高位曾大幅减持宽基让渡流动性，跌回 11% 分位才重新大买</td>
              <td class="wrap-cell"><span class="badge b-ok">逆周期波段</span> 低分位（≤25%）跟着真申购敢买，高分位（≥85%+两融过热）跟着分批止盈</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="section-box">
      <div class="section-head"><h2 class="section-title">三、云端自动化更新时刻表与官方一手核验源</h2></div>
      <div class="grid-2" style="margin-bottom:0;">
        <div class="bucket-card">
          <div style="font-weight:800;margin-bottom:6px;">GitHub Actions 全自动更新节奏（家里/单位/手机同源同步）</div>
          <div style="font-size:calc(13px * var(--font-scale));line-height:1.75;">
            • <strong>交易日 14:56 CST</strong>：自动拉取东财实时行情+IOPV 与腾讯近5日 14:30/14:55 分钟切片，触发脉冲即时推送飞书<br/>
            • <strong>交易日 20:30 CST</strong>：自动拉取上交所/深交所盘后最新 ETF 份额、沪深两融余额、权重股季报，每周一自动巡检年报/中报 PDF，刷新本网页
          </div>
        </div>
        <div class="bucket-card">
          <div style="font-weight:800;margin-bottom:6px;">一手监管与交易所核验直达</div>
          <div style="font-size:calc(13px * var(--font-scale));line-height:1.85;">
            • <a href="http://www.sse.com.cn/assortment/fund/etf/scale/" target="_blank" rel="noopener">上海证券交易所 · ETF 每日规模原表 ↗</a><br/>
            • <a href="https://fund.szse.cn/marketdata/fundslist/index.html" target="_blank" rel="noopener">深圳证券交易所 · 基金市场规模列表 ↗</a><br/>
            • <a href="https://data.eastmoney.com/rzrq/" target="_blank" rel="noopener">沪深两市融资融券每日汇总 ↗</a> ｜ <a href="http://www.cninfo.com.cn/" target="_blank" rel="noopener">巨潮资讯网 · 基金定期报告原文 ↗</a>
          </div>
        </div>
      </div>
    </div>
  `;
}

function renderSnapshot(snap, updatedAt, modeLabel) {
  if (!snap || !snap.broad) return;
  CURRENT_SNAP = snap;
  CURRENT_UPDATED_AT = updatedAt || '-';
  CURRENT_MODE_LABEL = modeLabel || '静态云端';

  renderKPIStrip(snap);
  renderBriefing(snap);
  renderBroad(snap);
  renderRegime(snap);
  renderMargin(snap);
  renderHoldings(snap);
  renderGuide();

  const stPeriod = (snap.etf_structure || {}).latest_period || '-';
  const pdfPeriod = (snap.etf_top10 || {}).latest_period || '-';
  const stkPeriod = (snap.holdings || {}).latest_period || '-';
  document.getElementById('metaLine').textContent =
    `最新交易日：${snap.trade_date} ｜ 刷新时间：${CURRENT_UPDATED_AT} ｜ 运行通道：${CURRENT_MODE_LABEL} ｜ 底牌期次：年报PDF(${pdfPeriod}) · 中报结构(${stPeriod}) · 权重股季报(${stkPeriod})`;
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
        const snapRes = await fetch('/api/snapshot?date=' + encodeURIComponent(cur));
        const snap = await snapRes.json();
        renderSnapshot(snap, snap.generated_at || '实时计算', '本地 API 引擎');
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
        renderSnapshot(snap, STATIC_STORE.generated_at, 'GitHub Pages 自动同步');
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
      renderSnapshot(STATIC_STORE.snapshots_by_date[cur], STATIC_STORE.generated_at, '本地直开内嵌快照');
      return;
    }
  } else if (EMBEDDED_FALLBACK && EMBEDDED_FALLBACK.broad) {
    const sel = document.getElementById('dateSelect');
    sel.innerHTML = `<option value="${esc(EMBEDDED_FALLBACK.trade_date)}">${esc(EMBEDDED_FALLBACK.trade_date)}</option>`;
    renderSnapshot(EMBEDDED_FALLBACK, EMBEDDED_FALLBACK.generated_at, '离线内嵌快照');
  }
}

document.getElementById('dateSelect').onchange = (e) => {
  const d = e.target.value;
  if (STATIC_STORE && STATIC_STORE.snapshots_by_date && STATIC_STORE.snapshots_by_date[d]) {
    renderSnapshot(STATIC_STORE.snapshots_by_date[d], STATIC_STORE.generated_at, 'GitHub Pages 自动同步');
  } else {
    fetchDataAndRender(d);
  }
};

document.getElementById('refreshBtn').onclick = () => { countdown = 60; fetchDataAndRender(document.getElementById('dateSelect').value); };
setInterval(() => {
  countdown -= 1;
  if (countdown <= 0) {
    countdown = 60;
    fetchDataAndRender(document.getElementById('dateSelect').value);
  }
  document.getElementById('refreshPill').textContent = `${countdown}s 自动刷新`;
}, 1000);

fetchDataAndRender();
</script>
</body>
</html>
"""


def render_dashboard_html(fallback_snapshot: Optional[Dict[str, Any]] = None) -> str:
    embedded = json.dumps(fallback_snapshot or {}, ensure_ascii=False).replace("</", "<\\/")
    return DASHBOARD_TEMPLATE.replace("__EMBEDDED_FALLBACK_JSON__", embedded)
