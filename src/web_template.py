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

  /* Cloud Auto-Sync Banner & Settings Modal */
  .sync-banner {
    max-width: 1640px; margin: 10px auto 0; padding: 0 20px; display: none;
  }
  .sync-banner-inner {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
    padding: 9px 14px; border-radius: 12px; border: 1.5px solid var(--info-bd);
    background: var(--info-bg); color: var(--text); font-size: calc(13px * var(--font-scale));
  }
  .sync-banner-inner.sync-warn { background: var(--warn-bg); border-color: var(--warn-bd); }
  .sync-banner-inner.sync-ok   { background: var(--ok-bg);   border-color: var(--ok-bd); }
  .sync-banner-inner.sync-err  { background: var(--danger-bg); border-color: var(--danger-bd); }
  .sync-dot {
    display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: var(--accent);
    margin-right: 7px; vertical-align: middle; animation: pulseDot 1.2s infinite ease-in-out;
  }
  @keyframes pulseDot { 0%,100% { opacity: 0.35; transform: scale(0.85); } 50% { opacity: 1; transform: scale(1.2); } }
  .modal-backdrop {
    position: fixed; inset: 0; z-index: 120; background: rgba(15, 23, 42, 0.48);
    display: none; align-items: center; justify-content: center; padding: 16px;
  }
  .modal-backdrop.open { display: flex; }
  .modal-box {
    width: 100%; max-width: 540px; background: var(--card); color: var(--text);
    border: 1.5px solid var(--border-strong); border-radius: 16px; padding: 18px 20px;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.25);
  }
  .modal-box input[type="password"], .modal-box input[type="text"] {
    width: 100%; padding: 8px 11px; border-radius: 9px; border: 1.5px solid var(--border-strong);
    background: var(--subcard); color: var(--text); font-family: ui-monospace, Menlo, Consolas, monospace;
    font-size: 13px; margin: 6px 0;
  }
  .sync-btn-bound { border-color: var(--ok-bd); background: var(--ok-bg); color: var(--green); }
  .dt-tag {
    display: inline-flex; align-items: center; gap: 4px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: calc(11.5px * var(--font-scale)); font-weight: 700;
    color: var(--text-sec); background: var(--subcard); border: 1px solid var(--border-strong);
    border-radius: 7px; padding: 2px 8px; margin-left: 8px; vertical-align: middle; white-space: nowrap;
  }
  .dt-tag-warn { background: var(--warn-bg); border-color: var(--warn-bd); color: var(--amber); }

  /* High-Density KPI Strip & Inline Bar Charts */
  .kpi-strip-6 { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 9px; margin-bottom: 10px; }
  .kpi-tile {
    background: var(--subcard); border: 1px solid var(--border); border-radius: 11px;
    padding: 8px 11px; display: flex; flex-direction: column; justify-content: space-between; min-width: 0;
  }
  .kpi-lbl { font-size: calc(11.5px * var(--font-scale)); font-weight: 800; color: var(--muted); display: flex; justify-content: space-between; align-items: center; gap: 4px; }
  .kpi-val-row { display: flex; justify-content: space-between; align-items: baseline; gap: 6px; margin: 4px 0 3px; }
  .kpi-big { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: calc(18px * var(--font-scale)); font-weight: 900; letter-spacing: -0.02em; }
  .kpi-sub { font-size: calc(11px * var(--font-scale)); color: var(--muted); line-height: 1.35; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .grid-asym { display: grid; grid-template-columns: 1.42fr 1fr; gap: 14px; margin-bottom: 15px; }
  .grid-asym-rev { display: grid; grid-template-columns: 0.95fr 1.05fr; gap: 14px; }
  .hbar-bi {
    display: inline-flex; align-items: center; width: 78px; height: 8px;
    background: var(--pill); border-radius: 4px; position: relative; vertical-align: middle; margin-right: 6px; overflow: hidden;
  }
  .hbar-bi i { position:absolute;height:100%;min-width:3px;z-index:1; }
  .hbar-bi .gain { left:50%;background:var(--red); }
  .hbar-bi .loss { right:50%;background:var(--green); }
  .hbar-bi::after { content: ''; position: absolute; left: 50%; top: 0; bottom: 0; width: 1px; background: var(--border-strong); }
  .flow-scroll { overflow-x:auto;direction:rtl; }
  .flow-scroll svg { display:block;width:100%;min-width:600px;direction:ltr; }
  .flow-values { margin-top:6px;color:var(--text-sec);font-size:calc(12px * var(--font-scale)); }
  .flow-values summary { cursor:pointer;width:fit-content;padding:4px 0;font-weight:700; }
  .flow-values .table-wrap { max-height:275px;margin-top:4px; }
  .flow-values thead th { position:sticky;top:0; }
  .flow-dates { display:flex;flex-wrap:wrap;gap:4px 10px;color:var(--text-sec);font-size:calc(12px * var(--font-scale)); }
  .foot-strip {
    margin-top: 7px; padding-top: 6px; border-top: 1px dashed var(--border);
    font-size: calc(11.5px * var(--font-scale)); color: var(--text-sec);
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 6px;
  }

  /* Policy documents and their ETF observations */
  .panel .section-box, .grid-2 > * { min-width:0; }
  #tab-decision .kpi-strip-6 { margin: 0; }
  #tab-decision .pctl-fill, #tab-broad .pctl-fill { display: block; }
  .policy-box { padding: 13px 16px; }
  .policy-grid { display:grid; grid-template-columns:minmax(0,.85fr) minmax(0,1.15fr); gap:18px; }
  .policy-index, .policy-detail { min-width:0; }
  .policy-colheads,.policy-kicker,.policy-caption { display:flex; gap:8px; align-items:baseline; justify-content:space-between; }
  .policy-colheads,.policy-kicker,.policy-row small,.policy-caption span,.policy-note,.policy-table td small { font-size:calc(11.5px * var(--font-scale)); color:var(--muted); }
  .policy-colheads { padding:0 8px 5px; }
  .policy-row { width:100%;display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:12px;text-align:left;border:0;border-bottom:1px solid var(--border);border-left:3px solid transparent;background:transparent;color:var(--text);padding:6px 8px;cursor:pointer;font:inherit;line-height:1.4; }
  .policy-row:hover { background:var(--subcard); }
  .policy-row[aria-pressed="true"] { border-left-color:var(--accent);background:var(--info-bg); }
  .policy-row small,.policy-table td small { display:block; }
  .policy-title { display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-size:calc(13px * var(--font-scale));font-weight:650; }
  .policy-first { font-size:calc(12px * var(--font-scale));font-weight:700;font-variant-numeric:tabular-nums;white-space:nowrap; }
  .policy-detail { border-left:1px solid var(--border);padding-left:18px; }
  .policy-detail h3 { margin:2px 0 7px;font-size:calc(15px * var(--font-scale));line-height:1.4; }
  .policy-caption { margin:7px 0 5px;font-size:calc(12px * var(--font-scale));font-weight:750;flex-wrap:wrap; }
  .policy-caption span { font-weight:500; }
  .event-strip { display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:4px; }
  .event-cell,.event-empty { background:var(--subcard);border-radius:5px;padding:4px 7px; }
  .event-cell strong,.event-cell small { display:block;font-variant-numeric:tabular-nums; }
  .event-cell small { color:var(--muted);font-size:11px; }
  .event-cell strong { font-size:13px; }
  .event-empty { margin:0;color:var(--muted);font-size:12px; }
  .event-axis { display:block;position:relative;height:6px;margin:4px 0 2px;border-radius:2px; }
  .event-axis::after { content:"";position:absolute;left:50%;height:8px;top:-1px;width:1px;background:var(--border-strong); }
  .event-axis i { position:absolute;height:5px;min-width:3px;z-index:1; }
  .event-axis .gain { left:50%;background:var(--red); }
  .event-axis .loss { right:50%;background:var(--green); }
  .policy-table table { min-width:0;width:100%; }
  .policy-table td,.policy-table th { padding:4px 7px;font-size:calc(12px * var(--font-scale)); }
  .policy-table td:first-child { white-space:normal; }
  .policy-table .change-cell { display:inline-flex;align-items:center;justify-content:flex-end; }
  .policy-table .hbar-bi { width:50px; }
  .policy-table td small { line-height:1.2; }
  .policy-note { margin-top:5px; }
  .tab-market-pair { margin-bottom:14px; }
  .series-legend { display:flex;flex-wrap:wrap;gap:4px 14px;color:var(--muted);font-size:calc(11px * var(--font-scale)); }
  .series-legend span { display:inline-flex;align-items:center;gap:4px; }
  .series-legend i { width:10px;height:6px;border-radius:1px; }
  .tab-market-pair > .section-box { margin:0; }
  @media(max-width:850px) {
    .policy-grid { grid-template-columns:minmax(0,1fr);gap:8px; }
    .policy-index { max-height:190px;overflow-y:auto; }
    .policy-detail { border-left:0;border-top:1px solid var(--border);padding:8px 0 0; }
  }
  @media(max-width:767px) {
    .header-right,.nav-tabs { min-width:0;max-width:100%; }
    #tab-decision .section-box,#tab-broad .section-box { padding:10px; }
    #tab-decision .kpi-sub { white-space:normal; }
    .policy-table .hbar-bi { width:24px;margin-right:3px; }
    .policy-table td,.policy-table th { padding:4px; }
    .section-head > div { min-width:0;max-width:100%; }
    .panel .dt-tag { white-space:normal;max-width:100%;margin-left:0; }
    .panel .btn-group { flex-wrap:wrap; }
  }

  @media (max-width: 1220px) {
    .chain-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .kpi-strip-6 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    .grid-broad-top, .grid-asym, .grid-asym-rev { grid-template-columns: 1fr; }
    .grid-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .grid-3 { grid-template-columns: 1fr; }
  }
  @media (max-width: 767px) {
    .topbar { position:static;padding:8px 10px; }
    .wrap { padding: 10px 10px 42px; }
    .nav-tabs { width: 100%; overflow-x: auto; }
    .kpi-strip-6 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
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
        <div class="meta-line" id="metaLine">正在加载看板…</div>
      </div>
    </div>
    <div class="header-right">
      <nav class="nav-tabs">
        <button class="tab active" data-tab="decision">① 核心判断与政策逻辑</button>
        <button class="tab" data-tab="broad">② 宽基申赎与两融明细</button>
        <button class="tab" data-tab="regime">③ 行业赛道与跨境溢价</button>
        <button class="tab" data-tab="holdings">④ 国家队三层底牌</button>
      </nav>
      <select id="dateSelect" title="回溯近15个交易日快照"></select>
      <button class="tool-btn" id="cloudSyncBtn" onclick="openSyncModal()" title="打开网页自动检测更新 / 一键触发 GitHub Actions 拉取最新数据">🔄 云端更新</button>
      <button class="tool-btn" id="themeCycleBtn" title="循环切换：暖米护眼 ➔ 豆沙绿 ➔ 极夜黑">🌾 暖米</button>
      <button class="tool-btn" onclick="adjustScale(-0.08)" title="缩小字号">A-</button>
      <button class="tool-btn" onclick="adjustScale(0.08)" title="放大字号">A+</button>
      <a href="./guide.html" target="_blank" rel="noopener" class="tool-btn guide-btn">📖 框架手册 ↗</a>
    </div>
  </div>
</header>

<div class="sync-banner" id="syncBanner">
  <div class="sync-banner-inner" id="syncBannerInner">
    <div id="syncBannerMsg"></div>
    <div style="display:flex;gap:8px;align-items:center;" id="syncBannerActions"></div>
  </div>
</div>

<div class="modal-backdrop" id="syncModal" onclick="if(event.target===this) closeSyncModal()">
  <div class="modal-box">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--border);padding-bottom:8px;margin-bottom:12px;">
      <div>
        <div class="eyebrow">Auto-Update on Page Open</div>
        <h3 style="margin:2px 0 0;font-size:16px;">🔄 打开网页自动更新 / 手动唤醒云端</h3>
      </div>
      <button class="tool-btn" onclick="closeSyncModal()">✕</button>
    </div>

    <div style="margin-bottom:12px;">
      <div style="font-weight:800;margin-bottom:6px;">1. 立即触发云端拉取（极速增量约 40 秒，完成后页面自动热刷新）</div>
      <div style="display:flex;flex-wrap:wrap;gap:8px;">
        <button class="tool-btn guide-btn" onclick="manualTriggerCloud('sdk-eod')">🚀 立即更新收盘/份额完整数据</button>
        <button class="tool-btn" onclick="manualTriggerCloud('sdk-intraday')">⚡ 立即抓盘中尾盘切片</button>
        <a class="tool-btn" href="https://github.com/nanatone/national-team-etf-monitor/actions/workflows/daily_etf_monitor.yml" target="_blank" rel="noopener">去 GitHub 手动运行 ↗</a>
      </div>
    </div>

    <div style="padding:10px 12px;background:var(--subcard);border-radius:10px;margin-bottom:12px;">
      <label style="display:flex;align-items:center;gap:8px;cursor:pointer;font-weight:800;">
        <input type="checkbox" id="autoTriggerToggle" onchange="saveAutoTriggerSetting()" />
        <span>打开网页时自动检测数据是否落后，落后则自动唤醒云端更新</span>
      </label>
      <div style="font-size:12px;color:var(--muted);margin-top:4px;">
        智能判断逻辑：① 工作日 15:25 后若未同步当日收盘，自动跑 <code>sdk-eod</code>；② 次日 09:05 后若前一日份额仍待公布，自动补齐份额与两融；③ 工作日 14:35–15:10 自动抓尾盘。内置 15 分钟冷却与防重机制，不会反复刷接口。
      </div>
    </div>

    <div style="border-top:1px solid var(--border);padding-top:10px;">
      <div style="font-weight:800;">2. 绑定一次性 GitHub 最小权限密钥（仅存本机浏览器，不上传代码）</div>
      <input type="password" id="ghPatInput" placeholder="粘贴 github_pat_...（仅需本仓库 Actions: Read and write 权限）" autocomplete="off" />
      <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:6px;">
        <button class="tool-btn guide-btn" onclick="saveGhToken()">💾 保存并测试连通</button>
        <button class="tool-btn" onclick="clearGhToken()">🗑️ 清除本机密钥</button>
        <a class="tool-btn" href="https://github.com/settings/personal-access-tokens/new" target="_blank" rel="noopener">去 GitHub 生成密钥 ↗</a>
      </div>
      <div id="syncModalStatus" style="font-size:12px;color:var(--muted);margin-top:8px;line-height:1.55;"></div>
      <details style="margin-top:8px;font-size:12px;color:var(--muted);">
        <summary style="cursor:pointer;font-weight:700;">怎么生成最小权限密钥？（3 步，1 分钟搞定）</summary>
        <ol style="margin:6px 0 0;padding-left:18px;line-height:1.65;">
          <li>点击上方「去 GitHub 生成密钥 ↗」，名称随便填（如 <code>etf-auto-refresh</code>），Expiration 选 90 天或 1 年。</li>
          <li><strong>Repository access</strong> 选 <code>Only select repositories</code> ➔ 只勾选 <code>national-team-etf-monitor</code>。</li>
          <li>展开 <strong>Permissions → Repository permissions</strong>，只把 <strong>Actions</strong> 改成 <code>Read and write</code>（其余全部保持 No access），点 Generate token 复制贴入上方即可。</li>
        </ol>
      </details>
    </div>
  </div>
</div>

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
const fmtDt = (d) => {
  const s = String(d || '').trim();
  return /^\d{8}$/.test(s) ? `${s.slice(0,4)}-${s.slice(4,6)}-${s.slice(6,8)}` : (s || '-');
};
const dtTag = (txt, warn=false) => `<span class="dt-tag${warn ? ' dt-tag-warn' : ''}">${esc(txt)}</span>`;
function seriesAsOf(rows, field, label) {
  let latest = '';
  for (const row of rows) {
    if (Number.isFinite(row[field]) && row.trade_date > latest) latest = row.trade_date;
  }
  return latest ? `${label}至 ${fmtDt(latest)}` : `${label}暂无数据`;
}

function dailyFlowTag(day, items) {
  const valid = items.filter(s => Number.isFinite(s.est_net_inflow_yi)).length;
  const status = !items.length ? '暂无样本' : valid ? `当日净申购 ${valid}/${items.length} 只有估算值` : '当日净申购待确认';
  return dtTag(`观察日 ${fmtDt(day)} · ${status}`, !valid || valid < items.length);
}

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
  showTextBrief: false,
  policyId: null,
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

function renderBiBar(val, maxAbs=35) {
  if (!Number.isFinite(val)) return '';
  const pct = Math.min(50, Math.abs(val) / (maxAbs || 1) * 50);
  const bar = val === 0 ? '' : `<i class="${val > 0 ? 'gain' : 'loss'}" style="width:${pct}%"></i>`;
  return `<span class="hbar-bi" aria-hidden="true">${bar}</span>`;
}

function policyCodes(item) {
  return [...new Set(String(item.mapped_etfs || '').split(',').map(code => code.trim()).filter(Boolean))];
}

function policyReturnStrip(sessions, members) {
  if (!sessions) return '<p class="event-empty">此快照缺少发布后的日线记录</p>';
  if (!sessions.length) return '<p class="event-empty">等待发布日后的首个交易日收盘</p>';
  const limit = Math.max(.01, ...sessions.map(row => Math.abs(row.avg_pct ?? 0)));
  return `<div class="event-strip">${sessions.map(row => {
    const v = row.avg_pct;
    const title = `${fmtDt(row.trade_date)} · 有行情 ${row.observed}/${members} 只`;
    const bar = !Number.isFinite(v) || v === 0 ? '' : `<i class="${v < 0 ? 'loss' : 'gain'}" style="width:${Math.abs(v) / limit * 48}%"></i>`;
    return `<div class="event-cell" title="${esc(title)}">
      <small>${esc(fmtDt(row.trade_date).slice(5))}</small>
      <strong class="${clsNum(v)}">${v == null ? '样本未齐' : esc(fmt(v, '%', true))}</strong>
      ${v == null ? `<small>${esc(row.observed)}/${members} 只</small>` : `<span class="event-axis">${bar}</span>`}
    </div>`;
  }).join('')}</div>`;
}

function renderPolicyEvidence(snap) {
  const dd = snap.data_dates || {};
  const asOf = fmtDt(dd.daily_dt || snap.trade_date);
  const policies = (snap.policy_radar?.items || []).filter(p => !p.pub_date || String(p.pub_date).slice(0, 10) <= asOf);
  if (!policies.length) return '<section class="section-box"><h2 class="section-title">政策与关联 ETF</h2><p class="section-sub">本期暂无收录文件</p></section>';
  // The state-level document is displayed first, with other reports kept in feed order.
  policies.sort((a, b) => Number(b.tier === 'TOP_STATE') - Number(a.tier === 'TOP_STATE'));
  const selected = policies.find(p => (p.event_id || p.title) === UI.policyId) || policies[0];
  const publication = String(selected.pub_date || '');
  const sameDay = publication.slice(0, 10) === asOf;
  const closeLabel = sameDay && publication.slice(11,16) > '15:00' ? ' · 收盘早于发布' : '';
  const codes = policyCodes(selected);
  const listed = [...(snap.broad?.signals || []), ...(snap.regime?.sector_items || []), ...(snap.regime?.cross_border_items || [])];
  const lookup = new Map(listed.map(etf => [etf.ts_code, etf]));
  const members = codes.map(ts_code => lookup.get(ts_code) || {ts_code});
  const current = members.map(s => s.pct_chg).filter(Number.isFinite);
  const maxPct = Math.max(.01, ...current.map(Math.abs));
  const rowList = policies.map(p => {
    const first = (p.post_sessions || [])[0];
    const id = p.event_id || p.title;
    const date = String(p.pub_date || '');
    return `<button type="button" class="policy-row" data-policy="${esc(id)}" aria-pressed="${p === selected}">
      <span><small>${esc(date.slice(5,16))} · ${esc(p.authority || '来源待核')}</small><span class="policy-title">${esc(p.title)}</span></span>
      <span class="policy-first ${clsNum(first?.avg_pct)}">${first?.avg_pct != null ? esc(fmt(first.avg_pct, '%', true)) : (first ? '样本未齐' : '待观察')}</span>
    </button>`;
  }).join('');
  const rows = members.map(e => `<tr>
      <td><strong>${esc(e.name || e.ts_code)}</strong><small>${esc(e.ts_code)}</small></td>
      <td class="num"><span class="change-cell">${renderBiBar(e.pct_chg, maxPct)}<b class="${clsNum(e.pct_chg)}">${esc(fmt(e.pct_chg, '%', true))}</b></span></td>
      <td class="num ${clsNum(e.est_net_inflow_yi)}">${esc(fmt(e.est_net_inflow_yi, '', true, 2))}</td>
      <td class="num ${clsNum(e.inflow_5d_yi)}">${esc(fmt(e.inflow_5d_yi, '', true, 2))}</td>
    </tr>`).join('');
  const href = /^https?:\/\//i.test(selected.source_url || '') ? selected.source_url : '';
  const sourceName = href.startsWith('https://finance.sina.cn/') ? '新浪财经快讯'
    : href.startsWith('https://finance.eastmoney.com/') ? '东方财富报道' : '查看来源';
  const basketMean = codes.length && current.length === codes.length
    ? fmt(current.reduce((a,b) => a+b, 0)/codes.length, '%', true) : '样本未齐';
  return `<section class="section-box policy-box" aria-label="政策与关联 ETF">
    <div class="section-head"><h2 class="section-title">政策文件与关联 ETF</h2>
      <span class="section-sub">${policies.length} 条记录</span></div>
    <div class="policy-grid"><div class="policy-index" aria-label="政策列表">
      <div class="policy-colheads"><span>发布时间 / 文件或快讯</span><span>发布后首日均涨跌</span></div>${rowList}
    </div><div class="policy-detail" aria-live="polite">
      <div class="policy-kicker"><span>${esc(selected.authority || '')} · ${esc(selected.pub_date || '')}</span>
      ${href ? `<a href="${esc(href)}" target="_blank" rel="noopener noreferrer">${sourceName} ↗</a>` : '<span>未附来源链接</span>'}</div>
      <h3>${esc(selected.title)}</h3>
      <div class="policy-caption">发布日后最多 5 个交易日 <span>关联 ETF 等权日涨跌</span></div>
      ${policyReturnStrip(selected.post_sessions, codes.length)}
      <div class="policy-caption">${esc(asOf)} 行情截面${closeLabel} <span>${current.length}/${codes.length} 只有行情 · 等权 ${esc(basketMean)}</span></div>
      <div class="table-wrap policy-table"><table><thead><tr><th>关联 ETF</th><th class="num">当日涨跌</th><th class="num">当日申赎¹</th><th class="num">近5日申赎¹</th></tr></thead>
      <tbody>${rows || '<tr><td colspan="4">暂无关联 ETF</td></tr>'}</tbody></table></div>
      <div class="policy-note">¹ 申赎为估算净额（亿元），近 5 日按各 ETF 最近有数据的申赎日累计。${dailyFlowTag(dd.daily_dt || snap.trade_date, members)}</div>
    </div></div>
  </section>`;
}

function renderDecision(snap) {
  const b = snap.broad || {};
  const r = snap.regime || {};
  const br = snap.briefing || {};
  const alloc = br.allocation_plan || {};
  const mr = br.morning_reports || {};
  const ma = snap.macro_anchors || {};
  const macd = ma.macd || {};
  const capHistory = capM2History(ma, snap.trade_date);
  const mh = snap.margin_history || {};
  const mLatest = mh.latest || {};
  const t5 = b.trend_5d || {};
  const dd = snap.data_dates || {daily_dt: snap.trade_date};
  const day = dd.daily_dt || snap.trade_date;
  const avgPctl = b.risk_gate?.avg_price_percentile;
  const withTail = (b.signals || []).filter(s => Number.isFinite(s.tail_share_pct));
  const validFlowDays = (t5.daily_series || []).filter(d => d.net_inflow_yi != null).length;
  const segColors = ['#1D4ED8', '#DC2626', '#059669', '#64748B'];
  const allocSegs = (alloc.buckets || []).map((bk, i) =>
    `<div class="alloc-seg" style="width:${bk.weight}%;background:${segColors[i % segColors.length]}" title="${esc(bk.bucket)} ${bk.weight}%"></div>`).join('');
  const bucketCompact = (alloc.buckets || []).map((bk, i) =>
    `<span style="display:inline-flex;align-items:center;gap:3px;"><span style="width:7px;height:7px;border-radius:2px;background:${segColors[i%segColors.length]};display:inline-block;"></span>${esc(bk.bucket.replace(/篮子|配置/g,''))}<strong>${bk.weight}%</strong></span>`
  ).join(' ');

  // Right Top: 7 Sector Themes Horizontal Bar Comparison
  const themes = r.theme_summary || [];
  const themeUse1d = themes.some(t => Number.isFinite(t.total_inflow_yi));
  const tMaxAbs = Math.max(0, ...themes.map(t => Math.abs(themeUse1d ? (t.total_inflow_yi || 0) : (t.total_inflow_5d_yi || 0))));
  const themeBarRows = themes.map(t => {
    const fv = themeUse1d ? t.total_inflow_yi : t.total_inflow_5d_yi;
    return `<tr>
      <td><strong>${esc(t.theme)}</strong> <span style="font-size:11px;color:var(--muted);">(${t.etf_count}只/${esc(fmt(t.total_aum_yi,'亿',false,0))})</span></td>
      <td class="num ${clsNum(t.avg_pct_chg)}"><strong>${esc(fmt(t.avg_pct_chg, '%', true))}</strong></td>
      <td class="num" style="white-space:nowrap;">${renderBiBar(fv, tMaxAbs)}<strong class="${clsNum(fv)}">${esc(fmt(fv, '亿', true, 2))}</strong></td>
      ${themeUse1d ? `<td><span class="badge ${badgeByStatus(t.tone || 'neutral')}">${esc(t.consistency || '—')}</span></td>` : ''}
    </tr>`;
  }).join('');

  const landmarksStr = (ma.landmarks || []).map(l => `${l.label.split(' ')[0]}:<strong>${l.cap_m2_ratio}</strong>`).join(' · ');
  const activeRep = UI.reportView === 'trading' ? (mr.trading_perspective || {}) : (mr.advisory_perspective || {});
  const copyPayload = encodeURIComponent(`${activeRep.title || ''}\n\n${activeRep.core_marginal_change || ''}\n\n${activeRep.transmission_logic || ''}\n\n${(activeRep.action_instructions || []).join('\n')}`).replace(/'/g,'%27');

  document.getElementById('tab-decision').innerHTML = `
    <div class="section-box" style="border-left:5px solid var(--accent);padding:12px 16px;">
      <div class="section-head" style="margin-bottom:9px;padding-bottom:7px;">
        <div>
          <h2 class="section-title">市场判断 · ${esc((alloc.stance_label || br.regime_badge || '市场概览').split('（')[0])}</h2>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:7px;align-items:center;">
          <button class="tool-btn" id="toBroadDetails">查看宽基明细 →</button>
          <button class="tool-btn" onclick="toggleTextBrief()">${UI.showTextBrief ? '▲ 收起文字早报' : '展开早报'}</button>
          <button class="tool-btn guide-btn" onclick="copyText(decodeURIComponent('${copyPayload}'), '今日早报')">复制早报</button>
        </div>
      </div>


      <div class="kpi-strip-6">
        <div class="kpi-tile">
          <div class="kpi-lbl">宽基当日估算净申购</div>
          <div class="kpi-big ${clsNum(b.total_net_inflow_yi)}">${esc(fmt(b.total_net_inflow_yi,'亿',true,1))}</div>
          <div class="kpi-sub">近5日 ${esc(fmt(t5.cum_net_inflow_yi,'亿',true,1))} （${validFlowDays}/${(t5.daily_series || []).length} 日有数据）</div>
          <div class="kpi-sub">${esc(seriesAsOf(t5.daily_series || [], 'net_inflow_yi', '近5日净申购'))}</div>
        </div>
        <div class="kpi-tile">
          <div class="kpi-lbl">尾盘放量 · 宽基</div>
          <div class="kpi-big">${withTail.length ? withTail.filter(s => s.tail_pulse).length + ' / ' + withTail.length + ' 只' : '待公布'}</div>
          <div class="kpi-sub">${withTail.length ? `尾盘行情 ${esc(fmtDt(day))}` : `${esc(fmtDt(day))} 尾盘暂无数据`}</div>
        </div>
        <div class="kpi-tile">
          <div class="kpi-lbl">宽基价格 · 一年分位</div>
          <div class="kpi-big">${esc(fmt(avgPctl, '%', false, 1))}</div>
          <div class="kpi-sub"><span class="pctl-bar"><span class="pctl-fill" style="width:${avgPctl ?? 0}%;background:var(--accent)"></span></span>价格 ${esc(fmtDt(day))}</div>
        </div>
        <div class="kpi-tile">
          <div class="kpi-lbl">沪深总市值 / M2</div>
          <div class="kpi-big">${esc(fmt(ma.cap_m2_ratio,'',false,3))}</div>
          <div class="kpi-sub">${esc(fmt(ma.mkt_cap_trillion,'万亿',false,1))} / ${esc(fmt(ma.m2_trillion,'万亿',false,1))}</div>
        </div>
        <div class="kpi-tile">
          <div class="kpi-lbl">沪深300 股权风险溢价</div>
          <div class="kpi-val-row"><strong class="kpi-big">${esc(fmt(ma.csi300_erp,'%',false,2))}</strong>${renderSparkSVG(ma.erp_spark_10d,48,17)}</div>
          <div class="kpi-sub">PE ${esc(fmt(ma.csi300_pe_ttm,'倍',false,1))} · 国债 ${esc(fmt(ma.cn10y_yield,'%'))}</div>
        </div>
        <div class="kpi-tile">
          <div class="kpi-lbl">沪深两融余额</div>
          <div class="kpi-val-row"><strong class="kpi-big">${esc(fmt(mLatest.rzrqye_yi,'亿',false,0))}</strong>${renderSparkSVG(mh.spark_10d,48,17)}</div>
          <div class="kpi-sub">${esc(fmtDt(dd.margin_dt))} · 较20日均 ${esc(fmt(mh.vs_ma20_pct,'%',true,1))}</div>
        </div>
      </div>

      ${UI.showTextBrief ? `
      <div style="margin-top:10px;padding-top:10px;border-top:1px solid var(--border);">
        <div style="display:flex;justify-content:flex-end;margin-bottom:6px;">
          <div class="btn-group">
            <button class="${UI.reportView === 'trading' ? 'btn-active' : ''}" onclick="setReportView('trading')">交易视角</button>
            <button class="${UI.reportView === 'advisory' ? 'btn-active' : ''}" onclick="setReportView('advisory')">客户白话版</button>
          </div>
        </div>
        <div class="foot-strip"><strong>模型参考配置 · 权益 ${esc(fmt(alloc.equity_target_pct,'%',false,0))} / 现金 ${esc(fmt(alloc.cash_reserve_pct,'%',false,0))}</strong>${bucketCompact}</div>
        <div class="alloc-bar" style="height:6px;margin:5px 0 8px;">${allocSegs}</div>
        <div class="grid-3">
          <div class="sub-card"><div style="font-weight:900;color:var(--accent);margin-bottom:4px;">看到了什么</div>${renderSegmentedPoints(activeRep.core_marginal_change)}</div>
          <div class="sub-card"><div style="font-weight:900;color:var(--amber);margin-bottom:4px;">推导逻辑</div>${renderSegmentedPoints(activeRep.transmission_logic)}</div>
          <div class="sub-card"><div style="font-weight:900;color:var(--green);margin-bottom:4px;">执行与认错红线</div>${renderSegmentedPoints(activeRep.action_instructions)}</div>
        </div>
      </div>` : ''}
    </div>

    ${renderPolicyEvidence(snap)}
    <div class="grid-2 tab-market-pair">
      <div class="section-box" style="margin-bottom:0;">
        <div class="section-head">
          <div>
            <h2 class="section-title">沪深总市值 / M2 · 月度历史${dtTag(seriesAsOf(capHistory, 'cap_m2_ratio', '比值'))}</h2>
          </div>
        </div>
        ${renderCapM2HistorySVG(capHistory)}
        <div class="foot-strip">
          <span>历史底部锚：${landmarksStr || '-'}</span>
          <span>300ETF MACD柱(${esc(fmt(macd.hist, '', true, 3))})：${renderMacdMiniSVG(macd.hist_spark_15d)}</span>
        </div>
      </div>
        <div class="section-box" style="margin-bottom:0;">
          <div class="section-head" style="margin-bottom:8px;">
            <div>
              <h2 class="section-title">行业 ETF · ${themeUse1d ? '当日' : '近5个有效日'}估算净申购${dailyFlowTag(day, r.sector_items || [])}</h2>
            </div>
          </div>
          <div class="table-wrap">
            <table>
              <thead><tr><th>赛道（只数 / 规模）</th><th class="num">当日均涨跌</th><th class="num">${themeUse1d ? '合计当日净申购' : '合计近5日净申购'}</th>${themeUse1d ? '<th>申赎方向一致性</th>' : ''}</tr></thead>
              <tbody>${themeBarRows || '<tr><td colspan="4">暂无赛道数据</td></tr>'}</tbody>
            </table>
          </div>
        </div>
    </div>`;
}
window.setReportView = (v) => { UI.reportView = v; renderDecision(CURRENT_SNAP); };
window.toggleTextBrief = () => { UI.showTextBrief = !UI.showTextBrief; renderDecision(CURRENT_SNAP); };

document.getElementById('tab-decision').addEventListener('click', event => {
  if (event.target.closest('#toBroadDetails')) {
    document.querySelector('.tab[data-tab="broad"]').click();
    return;
  }
  const button = event.target.closest('button[data-policy]');
  if (!button || !CURRENT_SNAP) return;
  const box = button.closest('.policy-box');
  const offset = box.querySelector('.policy-index').scrollTop;
  UI.policyId = button.dataset.policy;
  box.outerHTML = renderPolicyEvidence(CURRENT_SNAP);
  const list = document.querySelector('#tab-decision .policy-index');
  list.scrollTop = offset;
  list.querySelector('[aria-pressed="true"]')?.focus({preventScroll:true});
});

function renderBroadChecks(snap) {
  const br = snap.briefing || {};
  const div = br.divergence_table || {};
  const dd = snap.data_dates || {daily_dt: snap.trade_date};
  const day = dd.daily_dt || snap.trade_date;
  // Left Verification Box: either Real Divergence Table OR Active Intraday/Close Movers Table when shares are pending
  const lvlCls = (l) => (l === '显著' || l === '不可信') ? 'b-warn' : (l === '较可信' ? 'b-bull' : 'b-low');
  let leftVerifyTitle = '';
  let leftVerifySub = '';
  let leftVerifyTable = '';
  if (!(div.shares_pending ?? dd.share_pending)) {
    leftVerifyTitle = `大涨却份额减少排雷表（显著 ${div.n_significant || 0} 只 · 轻微 ${div.n_mild || 0} 只）${dailyFlowTag(day, [...(snap.broad?.signals || []), ...(snap.regime?.sector_items || [])])}`;
    leftVerifySub = `同期量价共振（涨且净申购）：<strong>${esc((div.rising_confirmed || []).slice(0, 6).join('、') || '无')}</strong>`;
    const divRows = (div.rows || []).map(x => `<tr>
      <td><strong>${esc(x.name)}</strong><div style="font-size:11px;color:var(--muted);">${esc(x.group)} · ${esc(x.category || '')}</div></td>
      <td class="num">${esc(fmt(x.aum_yi, '亿', false, 0))}</td>
      <td class="num pos"><strong>${esc(fmt(x.pct_chg, '%', true))}</strong></td>
      <td class="num neg"><strong>${esc(fmt(x.inflow_yi, '亿', true, 2))}</strong><div style="font-size:11px;color:var(--muted);">占规模 ${esc(fmt(x.share_change_pct, '%', true))}</div></td>
      <td class="num">${esc(fmt(Math.abs(x.inflow_over_amount_pct), '%', false, 1))}</td>
      <td class="num ${clsNum(x.inflow_5d_yi)}">${esc(fmt(x.inflow_5d_yi, '亿', true, 1))}</td>
      <td class="wrap-cell" style="font-size:11.5px;">${esc(x.peer_note || '-')}</td>
      <td><span class="badge ${lvlCls(x.level)}">${esc(x.level)}</span></td>
    </tr>`).join('');
    leftVerifyTable = `<table>
      <thead><tr><th>ETF/赛道</th><th class="num">规模</th><th class="num">今日涨幅</th><th class="num">净流出(占规模)</th><th class="num">占成交</th><th class="num">5日累计</th><th>同赛道核验</th><th>级别</th></tr></thead>
      <tbody>${divRows || '<tr><td colspan="8" style="color:var(--muted)">当日无涨幅≥2%且份额减少的 ETF</td></tr>'}</tbody>
    </table>`;
  } else {
    leftVerifyTitle = `当日异动 ETF · 成交与近 5 日申赎${dtTag(`行情 ${fmtDt(day)}`)}`;
    leftVerifySub = `申赎列累计各 ETF 最近 5 个有效申赎日的估算净额。`;
    const pendingMovers = div.pending_movers || [
      ...(snap.broad?.signals || []).map(s => ({...s, group:'宽基'})),
      ...(snap.regime?.sector_items || []).map(s => ({...s, group:'行业'})),
    ].filter(s => s.pct_chg != null).sort((a,b) => Math.abs(b.pct_chg)-Math.abs(a.pct_chg)).slice(0,6);
    const mMax5 = Math.max(1, ...pendingMovers.map(m => Math.abs(m.inflow_5d_yi || 0)));
    const movRows = pendingMovers.map(m => `<tr>
      <td><strong>${esc(m.name)}</strong><div style="font-size:11px;color:var(--muted);">${esc(m.group)} · ${esc(m.category)}</div></td>
      <td class="num">${esc(fmt(m.aum_yi, '亿', false, 0))}</td>
      <td class="num ${clsNum(m.pct_chg)}"><strong>${esc(fmt(m.pct_chg, '%', true))}</strong></td>
      <td>${renderSparkSVG(m.spark_10d, 68, 20)}</td>
      <td class="num">${esc(fmt(m.amount_yi, '亿', false, 1))} <span style="font-size:11px;color:var(--muted);">(${esc(fmt(m.volume_ratio, 'x', false, 1))})</span></td>
      <td class="num" style="white-space:nowrap;">${renderBiBar(m.inflow_5d_yi, mMax5)}<strong class="${clsNum(m.inflow_5d_yi)}">${esc(fmt(m.inflow_5d_yi, '亿', true, 2))}</strong></td>
      <td class="num">${m.price_percentile !== null && m.price_percentile !== undefined ? m.price_percentile.toFixed(0)+'%' : '-'}</td>
    </tr>`).join('');
    leftVerifyTable = `<table>
      <thead><tr><th>ETF/赛道</th><th class="num">规模</th><th class="num">当日涨跌</th><th>10日走势</th><th class="num">成交额(量比)</th><th class="num">近5日净申购</th><th class="num">1Y分位</th></tr></thead>
      <tbody>${movRows || '<tr><td colspan="7">暂无行情数据</td></tr>'}</tbody>
    </table>`;
  }

  // Right Bottom: Closing 30m Top 5 Real Numbers Table
  const topTailList = (snap.broad?.signals || []).filter(s => Number.isFinite(s.tail_share_pct))
    .sort((a,b) => b.tail_share_pct - a.tail_share_pct).slice(0,5);
  const tailTopRows = topTailList.map(x => {
    return `<tr>
      <td><strong>${esc(x.name.replace(/华泰柏瑞|易方达|南方|嘉实/g,''))}</strong></td>
      <td class="num">${esc(fmt(x.tail_share_pct, '%', false, 1))}</td>
      <td class="num">${esc(fmt(x.tail_volume_ratio, 'x', false, 1))} <span style="font-size:10.5px;color:var(--muted);">（${x.tail_baseline_days ?? 0} 日）</span></td>
      <td class="num ${clsNum(x.tail_price_chg_pct)}">${esc(fmt(x.tail_price_chg_pct, '%', true))}</td>

    </tr>`;
  }).join('');


  return `<div class="grid-2 tab-market-pair">
      <div class="section-box" style="margin-bottom:0;">
        <div class="section-head">
          <div>
            <h2 class="section-title">${leftVerifyTitle}</h2>
            <div class="section-sub">${leftVerifySub}</div>
          </div>
        </div>
        <div class="table-wrap">${leftVerifyTable}</div>
      </div>
        <div class="section-box" style="margin-bottom:0;">
          <div class="section-head" style="margin-bottom:8px;">
            <div>
              <h2 class="section-title">宽基 ETF 尾盘成交占比前五${dtTag(topTailList.length ? `尾盘行情 ${fmtDt(day)}` : `${fmtDt(day)} 尾盘暂无数据`, !topTailList.length)}</h2>
            </div>
          </div>
          <div class="table-wrap">
            <table>
              <thead><tr><th>宽基ETF</th><th class="num">尾盘占比</th><th class="num">尾盘量比（基线天数）</th><th class="num">尾盘涨跌</th></tr></thead>
              <tbody>${tailTopRows || '<tr><td colspan="4">暂无尾盘切片数据</td></tr>'}</tbody>
            </table>
          </div>
        </div>
    </div>`;
}

function renderBroadCharts(snap) {
  const t20 = snap.trend_20d || {};
  const series = t20.series || [];
  const split = UI.broadChartMode === 'split';
  const columns = split ? [['large_cap_yi','300+50'], ['smid_growth_yi','中小创']] : [['net_inflow_yi','宽基合计']];
  const flowDates = split
    ? [seriesAsOf(series, 'large_cap_yi', '300+50 '), seriesAsOf(series, 'smid_growth_yi', '中小创')]
    : [seriesAsOf(series, 'net_inflow_yi', '估算净申购')];
  const valueRows = series.slice().reverse().map(s => `<tr><th scope="row">${esc(fmtDt(s.trade_date))}</th>
    ${columns.map(([key]) => `<td class="num ${clsNum(s[key])}">${Number.isFinite(s[key]) ? esc(fmt(s[key],'',true,2)) : '待确认'}</td>`).join('')}
    <td class="num">${Number.isFinite(s.bench_close) ? esc(fmt(s.bench_close,'',false,3)) : '暂无'}</td></tr>`).join('');
  const recent = series.slice(-5);
  const mh = snap.margin_history || {};
  const mLatest = mh.latest || {};
  const r = snap.regime || {};
  const usQdii = (r.cross_border_items || []).find(c => c.ts_code === '513100.SH') || (r.cross_border_items || [])[0] || {};
  const hkTech = (r.cross_border_items || []).find(c => c.ts_code === '513180.SH') || {};

  return `<div class="grid-2 tab-market-pair">
      <div class="section-box" style="margin-bottom:0;">
        <div class="section-head">
          <div>
            <h2 class="section-title">宽基估算净申购与沪深300 ETF 价格</h2>
            <div class="flow-dates">${[seriesAsOf(series, 'bench_close', '价格'), ...flowDates].map(s => `<span>${esc(s)}</span>`).join('')}</div>
          </div>
          <div class="btn-group">
            <button class="${UI.broadChartMode === 'total' ? 'btn-active' : ''}" onclick="setBroadChart('total')">宽基合计</button>
            <button class="${UI.broadChartMode === 'split' ? 'btn-active' : ''}" onclick="setBroadChart('split')">300/50 vs 中小创</button>
          </div>
        </div>
        <div class="series-legend">
          ${UI.broadChartMode === 'split'
            ? '<span><i style="background:#1D4ED8"></i>沪深300＋上证50（亿元）</span><span><i style="background:#DC2626"></i>中证500、1000及双创（亿元）</span>'
            : '<span><i style="background:var(--red)"></i>净申购（亿元）</span><span><i style="background:var(--green)"></i>净赎回（亿元）</span>'}
          <span><i style="height:2px;background:#D97706"></i>510300 价格（元）</span>
        </div>
        ${renderResonance20dSVG(t20, UI.broadChartMode)}
        ${series.length ? `<div class="section-sub">三角标出贴近零轴的非零值，短横线表示零，「待」表示缺少申赎估算。</div>
        <details class="flow-values"><summary>查看逐日数值（${series.length} 个交易日）</summary>
          <div class="table-wrap"><table><thead><tr><th>交易日</th>${columns.map(([,name]) => `<th class="num">${esc(name)}净申购（亿元）</th>`).join('')}<th class="num">510300 价格（元）</th></tr></thead><tbody>${valueRows}</tbody></table></div>
        </details>` : ''}
        <div class="foot-strip">
          <span>5日结构 · 300+50 <strong class="${clsNum(t20.large_cap_5d_yi)}">${esc(fmt(recent.some(s => Number.isFinite(s.large_cap_yi)) ? t20.large_cap_5d_yi : null, '亿', true, 2))}</strong> vs 中小创 <strong class="${clsNum(t20.smid_growth_5d_yi)}">${esc(fmt(recent.some(s => Number.isFinite(s.smid_growth_yi)) ? t20.smid_growth_5d_yi : null, '亿', true, 2))}</strong></span>
          <span>跨境对照：${esc(usQdii.name||'纳指ETF')}溢价 <strong class="${clsNum(usQdii.premium_pct)}">${esc(fmt(usQdii.premium_pct,'%',true))}</strong> ｜ 恒生科技 <strong class="${clsNum(hkTech.premium_pct)}">${esc(fmt(hkTech.premium_pct,'%',true))}</strong></span>
        </div>
      </div>
      <div class="section-box" style="margin-bottom:0;">
        <div class="section-head">
          <div>
            <h2 class="section-title">沪深两融余额与 20 日均线${dtTag(seriesAsOf(mh.series || [], 'rzrqye_yi', '两融余额'))}</h2>
            <div class="section-sub">
              最新 <strong>${esc(fmt(mLatest.rzrqye_yi, '亿', false, 1))}</strong> ｜ 单日 <strong class="${clsNum(mLatest.chg_1d_yi)}">${esc(fmt(mLatest.chg_1d_yi, '亿', true, 1))}</strong> ｜ 5日 <strong class="${clsNum(mh.chg_5d_yi)}">${esc(fmt(mh.chg_5d_yi, '亿', true, 1))}</strong> ｜ 1Y区间 ${esc(fmt(mh.min_1y_yi, '', false, 0))}~${esc(fmt(mh.max_1y_yi, '亿', false, 0))}
            </div>
          </div>
        </div>
        ${renderMarginFullSVG(mh)}
      </div>
    </div>`;
}

// ==================== TAB 2: 宽基申赎与两融脉冲 ====================
function renderResonance20dSVG(t20, mode) {
  const series = t20.series || [];
  if (!series.length) return '<p class="section-sub">所选区间暂无价格或净申购记录</p>';
  const w = 720, h = 246, padL = 54, padR = 52, padT = 18, padB = 28;
  const plotW = w - padL - padR, plotH = h - padT - padB;
  const zeroY = padT + plotH / 2;
  const split = mode === 'split';
  const values = series.flatMap(s => split ? [s.large_cap_yi, s.smid_growth_yi] : [s.net_inflow_yi]);
  const maxBar = Math.max(0, ...values.filter(Number.isFinite).map(Math.abs));
  const barScale = (plotH / 2 - 15) / (maxBar || 1);
  const stepX = plotW / series.length;
  const bw = Math.min(24, stepX * .68);
  const benchVals = series.map(s => s.bench_close).filter(Number.isFinite);
  const bMin = benchVals.length ? Math.min(...benchVals) * .992 : 0;
  const bMax = benchVals.length ? Math.max(...benchVals) * 1.008 : 0;
  const yBench = v => padT + (1 - (v - bMin) / Math.max(.001, bMax - bMin)) * plotH;
  const lastTotal = series.map(s => Number.isFinite(s.net_inflow_yi)).lastIndexOf(true);
  const tickStep = Math.ceil(series.length / 6);
  let bars = '', pricePath = '', priceDots = '', hitAreas = '';
  series.forEach((s, i) => {
    const cx = padL + (i + .5) * stepX;
    const group = split
      ? [[s.large_cap_yi, cx - bw/2, '#1D4ED8', '300+50'], [s.smid_growth_yi, cx + 1, '#DC2626', '中小创']]
      : [[s.net_inflow_yi, cx - bw/2, s.net_inflow_yi < 0 ? 'var(--green)' : 'var(--red)', '宽基合计']];
    const width = split ? bw/2 - 1 : bw;
    const pending = group.every(([v]) => !Number.isFinite(v));
    if (pending) bars += `<text x="${cx}" y="${zeroY-5}" text-anchor="middle" fill="var(--muted)" font-size="12">待</text>`;
    group.forEach(([v, x, fill]) => {
      const center = x + width/2;
      if (!Number.isFinite(v)) {
        if (!pending) bars += `<text x="${center}" y="${zeroY-5}" text-anchor="middle" fill="var(--muted)" font-size="10">待</text>`;
        return;
      }
      if (v === 0) {
        bars += `<line class="flow-zero" x1="${x}" y1="${zeroY}" x2="${x+width}" y2="${zeroY}" stroke="var(--muted)" stroke-width="2.5"/>`;
        return;
      }
      const height = Math.abs(v) * barScale;
      const top = v > 0 ? zeroY - height : zeroY;
      bars += `<rect x="${x}" y="${top}" width="${width}" height="${height}" rx="1" fill="${fill}"/>`;
      if (height < 4) {
        const tip = zeroY - Math.sign(v)*7;
        bars += `<path class="near-zero" d="M${center-3.6} ${zeroY} L${center} ${tip} L${center+3.6} ${zeroY} Z" fill="${fill}"/>`;
      }
      if (!split && (Math.abs(v) === maxBar || i === lastTotal)) {
        const labelY = v > 0 ? zeroY - Math.max(7,height) - 4 : zeroY + Math.max(7,height) + 12;
        bars += `<text x="${cx}" y="${labelY}" fill="var(--text)" font-size="11" font-weight="750" text-anchor="middle">${esc(fmt(v,'',true,2))}</text>`;
      }
    });
    if (Number.isFinite(s.bench_close)) {
      const py = yBench(s.bench_close);
      const connect = Number.isFinite(series[i-1]?.bench_close);
      pricePath += `${connect ? 'L' : 'M'}${cx.toFixed(1)} ${py.toFixed(1)} `;
      if (!connect && !Number.isFinite(series[i+1]?.bench_close)) {
        priceDots += `<circle cx="${cx}" cy="${py}" r="2.8" fill="#D97706"/>`;
      }
    }
    if ((i % tickStep === 0 && i < series.length-2) || i === series.length-1) {
      bars += `<text x="${cx}" y="${h-7}" fill="var(--muted)" font-size="11" text-anchor="middle">${esc(fmtDt(s.trade_date).slice(5))}</text>`;
    }
    const tips = group.map(([v,,,name]) => `${name} ${Number.isFinite(v) ? fmt(v,'亿元',true,2) : '待确认'}`);
    tips.push(`510300 价格 ${Number.isFinite(s.bench_close) ? fmt(s.bench_close,'元',false,3) : '暂无'}`);
    hitAreas += `<rect x="${cx-stepX/2}" y="${padT}" width="${stepX}" height="${plotH}" fill="transparent"><title>${esc([fmtDt(s.trade_date), ...tips].join(' · '))}</title></rect>`;
  });
  const ticks = maxBar ? [-maxBar, 0, maxBar] : [0];
  return `<div class="flow-scroll" tabindex="0" aria-label="宽基趋势，可横向滚动"><svg viewBox="0 0 ${w} ${h}" role="img" aria-label="估算净申购（亿元）与沪深300 ETF 价格（元）">
    <line x1="${padL}" y1="${zeroY}" x2="${w-padR}" y2="${zeroY}" stroke="var(--border-strong)" stroke-dasharray="3,3"/>
    ${ticks.map(v => `<text x="${padL-5}" y="${zeroY-v*barScale+4}" fill="var(--muted)" font-size="11" text-anchor="end">${esc(v)}亿</text>`).join('')}
    ${bars}
    ${benchVals.length ? `<text x="${w-padR+4}" y="${padT+8}" fill="#D97706" font-size="11">${bMax.toFixed(3)}元</text>
    <text x="${w-padR+4}" y="${h-padB}" fill="#D97706" font-size="11">${bMin.toFixed(3)}元</text>
    <path d="${pricePath}" fill="none" stroke="#D97706" stroke-width="2.3"/>${priceDots}` : ''}
    ${hitAreas}
  </svg></div>`;
}

function renderMarginFullSVG(mh) {
  const series = (mh && mh.series) || [];
  if (series.length < 2) return '<div style="color:var(--muted)">两融历史样本不足</div>';
  const vals = series.flatMap(x => [x.rzrqye_yi, x.ma20_yi]).filter(v => v !== null && v !== undefined);
  const minV = Math.min(...vals) * 0.994, maxV = Math.max(...vals) * 1.006, span = Math.max(1, maxV - minV);
  const w = 680, h = 235, padL = 62, padR = 18, padT = 18, padB = 28;
  const plotW = w - padL - padR, plotH = h - padT - padB;
  const xAt = (i) => padL + (i / (series.length - 1)) * plotW;
  const yAt = (v) => padT + (1 - (v - minV) / span) * plotH;
  const pts = series.map((s, i) => `${xAt(i).toFixed(1)},${yAt(s.rzrqye_yi).toFixed(1)}`).join(' ');
  const maPts = series.map((s, i) => s.ma20_yi ? `${xAt(i).toFixed(1)},${yAt(s.ma20_yi).toFixed(1)}` : null).filter(Boolean).join(' ');
  const yTicks = [minV, (minV + maxV) / 2, maxV].map(v => {
    const y = yAt(v).toFixed(1);
    return `<line x1="${padL}" y1="${y}" x2="${w-padR}" y2="${y}" stroke="var(--border)" stroke-dasharray="3,3"/><text x="${padL-6}" y="${Number(y)+4}" fill="var(--muted)" font-size="10.5" text-anchor="end">${v.toFixed(0)}亿</text>`;
  }).join('');
  const step = Math.max(1, Math.floor(series.length / 6));
  const xTicks = series.map((s, i) => (i % step === 0 || i === series.length - 1) ? `<text x="${xAt(i).toFixed(1)}" y="${h-7}" fill="var(--muted)" font-size="10.5" text-anchor="middle">${esc(s.trade_date.slice(4))}</text>` : '').join('');
  const last = series[series.length - 1];
  const lx = xAt(series.length - 1).toFixed(1), ly = yAt(last.rzrqye_yi).toFixed(1);
  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;display:block;">
    ${yTicks}${xTicks}
    ${maPts ? `<polyline fill="none" stroke="#D97706" stroke-width="2" stroke-dasharray="5,4" points="${maPts}"/>` : ''}
    <polyline fill="none" stroke="var(--accent)" stroke-width="2.6" points="${pts}"/>
    <circle cx="${lx}" cy="${ly}" r="3.8" fill="var(--accent)"/>
    <text x="${Number(lx) - 6}" y="${Number(ly) - 7}" fill="var(--accent)" font-size="11" font-weight="800" text-anchor="end">${last.rzrqye_yi.toFixed(0)}亿</text>
  </svg>
  <div style="font-size:11.5px;color:var(--muted);margin-top:4px;">蓝色实线为沪深两融余额（亿元），橙色虚线为 20 日均线。</div>`;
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

function capM2History(ma, asOf) {
  const series = (ma.monthly_cap_m2_series || []).filter(s =>
    s.trade_date && (!asOf || s.trade_date <= asOf) && Number.isFinite(s.cap_m2_ratio));
  const dt = ma.trade_date;
  const last = series[series.length - 1];
  if (dt && (!asOf || dt <= asOf) && Number.isFinite(ma.cap_m2_ratio) && (!last || last.trade_date < dt)) {
    const month = fmtDt(dt).slice(0,7);
    if (last?.ym === month) series.pop();
    series.push({ym:month, trade_date:dt, cap_m2_ratio:ma.cap_m2_ratio});
  }
  return series;
}

function renderCapM2HistorySVG(series) {
  if (!series.length) return '<div class="section-sub">暂无总市值/M2观测值</div>';
  const vals = series.map(x => x.cap_m2_ratio);
  const minV = Math.min(0.20, ...vals) * 0.96, maxV = Math.max(0.45, ...vals) * 1.03, span = maxV - minV;
  const w = 680, h = 215, padL = 46, padR = 20, padT = 18, padB = 28;
  const xAt = (i) => padL + (i / Math.max(1, series.length - 1)) * (w - padL - padR);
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
    <text x="${padL + 6}" y="${Number(y028) - 4}" fill="var(--green)" font-size="10.5" font-weight="800">0.28 参考线（2015.08≈0.278、2022.04≈0.255；2019、2024曾低至≈0.22）</text>
    <line x1="${padL}" y1="${y042}" x2="${w - padR}" y2="${y042}" stroke="var(--red)" stroke-width="1.3" stroke-dasharray="4,3"/>
    <text x="${padL + 6}" y="${Number(y042) - 4}" fill="var(--red)" font-size="10.5" font-weight="700">0.42 参考线（本系统自设，非通用标准）</text>
    <text x="${padL - 5}" y="${y028}" fill="var(--muted)" font-size="10" text-anchor="end">0.28</text>
    <text x="${padL - 5}" y="${y042}" fill="var(--muted)" font-size="10" text-anchor="end">0.42</text>
    ${xTicks}
    <polyline fill="none" stroke="var(--accent)" stroke-width="2.3" points="${pts}"/>
    <circle cx="${lx}" cy="${ly}" r="4" fill="var(--red)"/>
    <text x="${Number(lx) - 8}" y="${Number(ly) - 7}" fill="var(--red)" font-size="11" font-weight="900" text-anchor="end">${esc(fmtDt(last.trade_date))} · ${last.cap_m2_ratio.toFixed(3)}</text>
  </svg>`;
}

function renderMacdMiniSVG(histArr) {
  if (!histArr || histArr.length < 3) return '';
  const values = histArr.filter(Number.isFinite);
  if (!values.length) return '';
  const w = 130, h = 32, midY = 16;
  const maxAbs = Math.max(...values.map(Math.abs)) || 1;
  const step = (w - 6) / histArr.length;
  const bars = histArr.map((v, i) => {
    if (!Number.isFinite(v)) return '';
    const x = 3 + i * step, width = Math.max(1, step - 1.5);
    const tip = `<title>MACD ${esc(v)}</title>`;
    if (v === 0) return `<line x1="${x}" x2="${x+width}" y1="${midY}" y2="${midY}" stroke="var(--muted)" stroke-width="2">${tip}</line>`;
    const height = Math.max(2, Math.abs(v) / maxAbs * 13);
    return `<rect x="${x}" y="${v > 0 ? midY-height : midY}" width="${width}" height="${height}" fill="${v > 0 ? 'var(--red)' : 'var(--green)'}">${tip}</rect>`;
  }).join('');
  return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" style="vertical-align:middle;"><line x1="0" y1="${midY}" x2="${w}" y2="${midY}" stroke="var(--border-strong)"/>${bars}</svg>`;
}

function renderBroad(snap) {
  const b = snap.broad || {};
  const br = snap.briefing || {};
  const gate = br.gate_panel || [];
  const mh = snap.margin_history || {};
  const ma = snap.macro_anchors || {};
  const mLatest = mh.latest || {};
  const mPctl = mh.percentile_1y;

  const sortedSignals = [...(b.signals || [])].sort((a, z) => {
    if (UI.broadSortKey === 'price_percentile') return (Number(a.price_percentile ?? 999)) - (Number(z.price_percentile ?? 999));
    return (Number(z[UI.broadSortKey] ?? -99999)) - (Number(a[UI.broadSortKey] ?? -99999));
  });

  const broadRows = sortedSignals.map(s => {
    const cls = s.level === '高确信护盘' ? 'b-high' : (s.level === '中等关注' ? 'b-med' : 'b-low');
    const tailTxt = s.tail_share_pct !== null && s.tail_share_pct !== undefined
      ? `${s.tail_share_pct.toFixed(1)}% (${s.tail_volume_ratio ? s.tail_volume_ratio.toFixed(1)+'x' : '-'})` : '-';
    const tailHtml = s.tail_pulse ? `<span class="pulse-cell">⚡ ${esc(tailTxt)}</span>` : esc(tailTxt);
    const inflow1d = s.share_anomaly ? '拆分剔除' : fmt(s.est_net_inflow_yi, '亿', true, 2);
    const pPctl = s.price_percentile, aPctl = s.amount_percentile;
    const pCol = (pPctl !== null && pPctl <= 25) ? 'var(--green)' : ((pPctl !== null && pPctl >= 85) ? 'var(--red)' : 'var(--accent)');
    return `<tr>
      <td><code>${esc(s.ts_code)}</code><br/><span style="font-size:11px;color:var(--muted)">${esc(s.category)}</span></td>
      <td><strong>${esc(s.name)}</strong><div style="font-size:11px;color:var(--muted);">规模 ${esc(fmt(s.aum_yi, '亿', false, 0))}</div></td>
      <td class="num ${clsNum(s.pct_chg)}"><strong>${esc(fmt(s.pct_chg, '%', true))}</strong><br/><span style="font-size:11px;color:var(--muted)">${esc(fmt(s.close, '', false, 3))}</span></td>
      <td>${renderSparkSVG(s.spark_10d)}</td>
      <td class="num"><strong>${esc(fmt(s.amount_yi, '亿'))}</strong> (${esc(fmt(s.volume_ratio, 'x'))})<br/><span style="font-size:11px;color:var(--muted)">1Y成交分位 ${aPctl !== null && aPctl !== undefined ? aPctl.toFixed(0)+'%' : '-'}</span></td>
      <td class="num">${tailHtml}</td>
      <td class="num ${s.share_anomaly ? '' : clsNum(s.est_net_inflow_yi)}"><strong>${esc(inflow1d)}</strong><br/><span style="font-size:11px;color:var(--muted)">份额变动 ${esc(fmt(s.share_change_wan, '万份', true))}${Number.isFinite(s.share_change_pct) ? `（${esc(fmt(s.share_change_pct, '%', true))}）` : ''}</span></td>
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

  // Left Heatmap: 10D Category Net Inflow Matrix
  const mat = snap.category_matrix || {categories: [], rows: []};
  const cols = mat.categories || [];
  const catMatrixRows = [...(mat.rows || [])].reverse().map(r => {
    const cells = cols.map(c => {
      const v = (r.by_category || {})[c];
      return `<td class="num ${hmClass(v)} ${clsNum(v)}">${esc(fmt(v, '', true, 2))}</td>`;
    }).join('');
    return `<tr><td><code>${esc(r.trade_date.slice(4))}</code></td><td class="num ${hmClass(r.total_yi)} ${clsNum(r.total_yi)}"><strong>${esc(fmt(r.total_yi, '亿', true, 2))}</strong></td>${cells}</tr>`;
  }).join('');

  // Right Heatmap: 5D Tail-30m Pulse Matrix
  const tm = snap.tail_5d_matrix || {dates: [], rows: []};
  const tDates = tm.dates || [];
  const tailMatrixRows = (tm.rows || []).map(r => {
    const cells = (r.cells || []).map(c => {
      if (c.tail_share_pct === null || c.tail_share_pct === undefined) return '<td class="num" style="color:var(--muted)">-</td>';
      const txt = `${c.tail_share_pct.toFixed(1)}% (${c.tail_volume_ratio ? c.tail_volume_ratio.toFixed(1)+'x' : '-'})`;
      return `<td class="num">${c.tail_pulse ? `<span class="pulse-cell">⚡ ${esc(txt)}</span>` : esc(txt)}</td>`;
    }).join('');
    return `<tr><td><strong>${esc(r.name.replace(/华泰柏瑞|易方达|南方|嘉实/g,''))}</strong></td><td class="num"><strong>${r.pulse_days_5d}</strong>天</td>${cells}</tr>`;
  }).join('');

  // Valuation Benchmark Parameter Reference + 35D Margin Daily Ledger
  const pctlBar = (p, st) => {
    if (p === null || p === undefined) return '<span style="color:var(--muted)">—</span>';
    const col = st === 'bullish' ? 'var(--green)' : (st === 'danger' ? 'var(--red)' : 'var(--accent)');
    return `<span class="pctl-bar" style="width:68px;"><span class="pctl-fill" style="width:${Math.min(100, p)}%;background:${col}"></span></span><strong>${Number(p).toFixed(1)}%</strong>`;
  };
  const gateRefRows = gate.map(g => `<tr>
    <td><strong>${esc(g.name.split('（')[0])}</strong></td>
    <td><strong>${esc(g.value)}</strong></td>
    <td>${pctlBar(g.pctl, g.status)}<div style="font-size:10.5px;color:var(--muted);">${esc(g.window)}</div></td>
    <td><span class="badge ${badgeByStatus(g.status)}">${g.status === 'bullish' ? '偏有利' : (g.status === 'danger' ? '偏不利' : '中性')}</span></td>
  </tr>`).join('');

  const marginSeriesRev = [...(mh.series || [])].reverse();
  const mCapPct = (mLatest.rzrqye_yi && ma.mkt_cap_trillion) ? (mLatest.rzrqye_yi / (ma.mkt_cap_trillion * 10000) * 100) : null;
  const marginLedgerRows = marginSeriesRev.map(m => `<tr>
    <td><code>${esc(m.trade_date)}</code></td>
    <td class="num"><strong>${esc(fmt(m.rzrqye_yi, '亿', false, 1))}</strong></td>
    <td class="num">${esc(fmt(m.rzye_yi, '亿', false, 1))}</td>
    <td class="num">${esc(fmt(m.rqye_yi, '亿', false, 1))}</td>
    <td class="num ${clsNum(m.chg_1d_yi)}">${esc(fmt(m.chg_1d_yi, '亿', true, 1))}</td>
    <td class="num">${esc(fmt(m.ma20_yi, '亿', false, 1))}</td>
  </tr>`).join('');

  const dd = snap.data_dates || { daily_dt: snap.trade_date };
  const day = dd.daily_dt || snap.trade_date;

  document.getElementById('tab-broad').innerHTML = `
    ${renderBroadCharts(snap)}

    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">核心宽基 ETF 明细${dailyFlowTag(day, sortedSignals)}</h2>
          <div class="section-sub">估算净申购（亿元）＝ 份额变化（万份）× 参考净值或收盘价（元）÷ 10,000</div>
        </div>
        <div class="btn-group">
          <button class="${UI.broadSortKey === 'score' ? 'btn-active' : ''}" onclick="setBroadSort('score')">按综合分</button>
          <button class="${UI.broadSortKey === 'est_net_inflow_yi' ? 'btn-active' : ''}" onclick="setBroadSort('est_net_inflow_yi')">按当日净申购</button>
          <button class="${UI.broadSortKey === 'inflow_5d_yi' ? 'btn-active' : ''}" onclick="setBroadSort('inflow_5d_yi')">按5日净申购</button>
          <button class="${UI.broadSortKey === 'tail_share_pct' ? 'btn-active' : ''}" onclick="setBroadSort('tail_share_pct')">按尾盘占比</button>
          <button class="${UI.broadSortKey === 'price_percentile' ? 'btn-active' : ''}" onclick="setBroadSort('price_percentile')">按1Y低分位</button>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr>
            <th>代码/指数</th><th>名称/规模</th><th class="num">涨跌幅/价格</th><th>近10日走势</th>
            <th class="num">成交额(20日量比)</th><th class="num">14:30-14:55尾盘</th>
            <th class="num">当日净申购 / 份额变化</th><th class="num">近5个有效日累计</th><th class="num">近20个有效日累计</th>
            <th class="num">IOPV溢价</th><th>收盘价1Y分位</th><th class="num">护盘分</th><th>一手确权诊断</th>
          </tr></thead>
          <tbody>${broadRows}</tbody>
        </table>
      </div>
    </div>

    ${renderBroadChecks(snap)}

    <div class="grid-2" style="margin-bottom:15px;">
      <div class="section-box" style="margin-bottom:0;">
        <div class="section-head">
          <div>
            <h2 class="section-title">近 10 日六大宽基指数分项净申购矩阵（亿元）${dtTag(seriesAsOf(mat.rows || [], 'total_yi', '估算净申购'))}</h2>
          </div>
        </div>
        <div class="table-wrap">
          <table><thead><tr><th>日期</th><th class="num">宽基合计</th>${cols.map(c => `<th class="num">${esc(c)}</th>`).join('')}</tr></thead><tbody>${catMatrixRows}</tbody></table>
        </div>
      </div>

      <div class="section-box" style="margin-bottom:0;">
        <div class="section-head">
          <div>
            <h2 class="section-title">近 5 个交易日尾盘放量记录${dd.intraday_dt ? dtTag(`尾盘行情 ${fmtDt(dd.intraday_dt)}`) : ''}</h2>
          </div>
        </div>
        <div class="table-wrap">
          <table><thead><tr><th>宽基ETF</th><th class="num">脉冲日</th>${tDates.map(d => `<th class="num">${esc(d.slice(4))}</th>`).join('')}</tr></thead><tbody>${tailMatrixRows}</tbody></table>
        </div>
      </div>
    </div>

    <div class="grid-asym-rev">
      <div class="section-box" style="margin-bottom:0;">
        <div class="section-head">
          <div>
            <h2 class="section-title">估值与杠杆分位${dtTag(`估值 ${fmtDt(ma.trade_date)} ｜ 两融 ${fmtDt(dd.margin_dt)}`)}</h2>
          </div>
        </div>
        <div class="table-wrap">
          <table>
            <thead><tr><th>标尺</th><th>当前实数</th><th>分位与统计窗口</th><th>状态</th></tr></thead>
            <tbody>${gateRefRows || '<tr><td colspan="4">暂无数据</td></tr>'}</tbody>
          </table>
        </div>
      </div>

      <div class="section-box" style="margin-bottom:0;">
        <div class="section-head">
          <div>
            <h2 class="section-title">两融日度明细（近 ${marginSeriesRev.length} 日）${dtTag(seriesAsOf(mh.series || [], 'rzrqye_yi', '两融余额'))}</h2>
            <div class="section-sub">占总市值 ${mCapPct !== null ? mCapPct.toFixed(2)+'%' : '-'} ｜ 1年区间 ${esc(fmt(mh.min_1y_yi, '', false, 0))} ~ ${esc(fmt(mh.max_1y_yi, '亿', false, 0))}（1Y分位 ${mPctl !== null && mPctl !== undefined ? mPctl.toFixed(1)+'%' : '-'}）</div>
          </div>
        </div>
        <div class="table-wrap" style="max-height:310px;overflow-y:auto;">
          <table>
            <thead><tr><th>交易日</th><th class="num">两融余额</th><th class="num">融资余额</th><th class="num">融券余额</th><th class="num">单日增减</th><th class="num">20日均线</th></tr></thead>
            <tbody>${marginLedgerRows || '<tr><td colspan="6">暂无两融明细</td></tr>'}</tbody>
          </table>
        </div>
      </div>
    </div>
  `;
}
window.setBroadChart = (m) => { UI.broadChartMode = m; renderBroad(CURRENT_SNAP); };
window.setBroadSort  = (k) => { UI.broadSortKey = k; renderBroad(CURRENT_SNAP); };
window.setBroadSub   = (s) => { UI.broadSubMatrix = s; renderBroad(CURRENT_SNAP); };

// ==================== TAB 3: 行业真伪与跨境校准 ====================
function renderQuadrantSVG(valid, horizon, emptyMessage) {
  if (!valid.length) return `<p class="section-sub">${esc(emptyMessage)}</p>`;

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
    const col = (yv >= 1 && xv >= 0.3) ? '#DC2626' : ((yv <= -1 && xv >= 2) ? ((horizon === '1d' && p.quadrant === 'Q3_MILD') ? '#94A3B8' : '#D97706') : (yv >= 1 ? '#059669' : '#64748B'));
    const shortName = p.name.replace(/华泰柏瑞|易方达|华夏|南方|嘉实|国泰|国联安|博时|华宝|富国|鹏华|银华|ETF/g, '');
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
    <text x="${w - pad}" y="${pad - 4}" fill="var(--red)" font-size="11" font-weight="800" text-anchor="end">右上 · 上涨、净申购</text>
    <text x="${pad}" y="${pad - 4}" fill="var(--green)" font-size="11" font-weight="800">左上 · 下跌、净申购</text>
    <text x="${w - pad}" y="${h - 12}" fill="var(--amber)" font-size="11" font-weight="800" text-anchor="end">右下 · 上涨、净赎回</text>
    <text x="${pad}" y="${h - 12}" fill="var(--muted)" font-size="11" font-weight="700">左下 · 下跌、净赎回</text>
    ${dots}
  </svg>`;
}

function renderRegime(snap) {
  const r = snap.regime || {};
  const qs = ((snap.briefing || {}).quadrant_summary) || {groups: {}, points: []};
  const g = qs.groups || {};
  const points = qs.points || [];
  const fiveDay = UI.quadrantHorizon === '5d';
  const plotted = points.filter(p => Number.isFinite(fiveDay ? p.pct_5d : p.pct_1d)
    && Number.isFinite(fiveDay ? p.inflow_5d_yi : p.inflow_1d_yi));
  const dailyFlowKnown = points.some(p => Number.isFinite(p.inflow_1d_yi));
  const emptyPlot = !points.length ? '暂无境内 ETF 样本' : !fiveDay && !dailyFlowKnown
    ? '当日净申购待确认，暂无可入图的 ETF。' : '暂无同时具备涨跌幅与估算净申购的 ETF。';
  const emptyDaily = dailyFlowKnown ? '无符合条件的 ETF' : '当日申赎待公布';

  const themeRows = (r.theme_summary || []).map(t => {
    const peerHtml = (t.peers || []).map(p =>
      `<span style="display:inline-block;margin-right:8px;font-size:11.5px;">${esc(p.name.replace(/ETF/g,''))}(${esc(fmt(p.aum_yi,'亿',false,0))})：<strong class="${clsNum(p.est_net_inflow_yi)}">${esc(fmt(p.est_net_inflow_yi,'亿',true,1))}</strong></span>`
    ).join('');
    return `<tr>
      <td><strong>${esc(t.theme)}</strong></td>
      <td class="num">${t.etf_count} 只</td>
      <td class="num"><strong>${esc(fmt(t.total_aum_yi, '亿', false, 0))}</strong></td>
      <td class="num ${clsNum(t.avg_pct_chg)}">${esc(fmt(t.avg_pct_chg, '%', true))}</td>
      <td class="num ${clsNum(t.total_inflow_yi)}"><strong>${esc(fmt(t.total_inflow_yi, '亿', true, 2))}</strong></td>
      <td class="num ${clsNum(t.inflow_pct_aum)}">${esc(fmt(t.inflow_pct_aum, '%', true, 2))}</td>
      <td class="num ${clsNum(t.total_inflow_5d_yi)}">${esc(fmt(t.total_inflow_5d_yi, '亿', true, 1))}</td>
      <td><span class="badge ${badgeByStatus(t.tone || 'neutral')}">${esc(t.consistency || '-')}</span></td>
      <td class="wrap-cell">${peerHtml}</td>
    </tr>`;
  }).join('');

  const sRows = (r.sector_items || []).map(s => {
    const qCol = s.flow_quadrant === 'Q1_RESONANCE' ? 'b-bull' : (s.flow_quadrant === 'Q3_DIVERGENCE_TRAP' ? 'b-warn' : (s.flow_quadrant === 'Q2_DIP_SUPPORT' ? 'b-ok' : 'b-low'));
    const inflow = s.share_anomaly ? '拆分剔除' : fmt(s.est_net_inflow_yi, '亿', true, 2);
    const pPctl = s.price_percentile, aPctl = s.amount_percentile;
    return `<tr>
      <td><code>${esc(s.ts_code)}</code></td><td><strong>${esc(s.name)}</strong></td><td>${esc(s.category)}</td>
      <td class="num">${esc(fmt(s.aum_yi, '亿', false, 0))}</td>
      <td class="num ${clsNum(s.pct_chg)}"><strong>${esc(fmt(s.pct_chg, '%', true))}</strong></td>
      <td class="num ${clsNum(s.pct_5d)}">${esc(fmt(s.pct_5d, '%', true))}</td>
      <td>${renderSparkSVG(s.spark_10d)}</td>
      <td class="num">${esc(fmt(s.amount_yi, '亿'))} (${esc(fmt(s.volume_ratio, 'x'))})<br/><span style="font-size:11px;color:var(--muted)">1Y成交分位 ${aPctl !== null && aPctl !== undefined ? aPctl.toFixed(0)+'%' : '-'}</span></td>
      <td class="num ${s.share_anomaly ? '' : clsNum(s.est_net_inflow_yi)}"><strong>${esc(inflow)}</strong><br/><span style="font-size:11px;color:var(--muted)">份额变动 ${esc(fmt(s.share_change_wan, '万份', true))}${Number.isFinite(s.share_change_pct) ? `（${esc(fmt(s.share_change_pct, '%', true))}）` : ''}</span></td>
      <td class="num ${clsNum(s.inflow_5d_yi)}">${esc(fmt(s.inflow_5d_yi, '亿', true, 2))}</td>
      <td class="num ${clsNum(s.inflow_20d_yi)}">${esc(fmt(s.inflow_20d_yi, '亿', true, 2))}</td>
      <td class="num">${pPctl !== null && pPctl !== undefined ? pPctl.toFixed(0)+'%' : '-'}</td>
      <td><span class="badge ${qCol}">${esc(s.quadrant_label || '-')}</span></td>
    </tr>`;
  }).join('');

  const cRows = (r.cross_border_items || []).map(c => {
    const diff10 = Number.isFinite(c.premium_pct) && Number.isFinite(c.avg_10d_premium_pct) ? (c.premium_pct - c.avg_10d_premium_pct) : null;
    const verdict = !Number.isFinite(c.premium_pct) ? '<span class="badge b-low">缺少溢价数据</span>'
      : c.premium_pct >= 10 && diff10 === null ? '<span class="badge b-warn">溢价达到 10% · 近10日基准缺失</span>'
      : (c.premium_pct >= 10 && diff10 < 3)
      ? '<span class="badge b-warn">QDII外汇额度死溢价·非A股外逃·禁追买</span>'
      : (c.premium_pct >= 10 ? '<span class="badge b-high">突发抢筹溢价跳升·警惕风险</span>' : '<span class="badge b-ok">低于 10% 溢价警示线</span>');
    return `<tr>
      <td><code>${esc(c.ts_code)}</code></td><td><strong>${esc(c.name)}</strong></td><td>${esc(c.category)}</td>
      <td class="num ${clsNum(c.pct_chg)}">${esc(fmt(c.pct_chg, '%', true))}</td>
      <td>${renderSparkSVG(c.spark_10d)}</td>
      <td class="num">${esc(fmt(c.amount_yi, '亿'))}</td>
      <td class="num ${clsNum(c.premium_pct)}"><strong>${esc(fmt(c.premium_pct, '%', true))}</strong></td>
      <td class="num">${esc(fmt(c.avg_10d_premium_pct, '%', true))}</td>
      <td class="num ${clsNum(diff10)}">${esc(fmt(diff10, 'pct', true))}</td>
      <td class="num">${c.price_percentile !== null && c.price_percentile !== undefined ? c.price_percentile.toFixed(0)+'%' : '-'}</td>
      <td>${!Number.isFinite(c.premium_pct) ? '暂无有效基准' : c.nav_lag_days ? `前 ${c.nav_lag_days} 个交易日净值` : (c.nav_lag_days === 0 ? '当日净值' : '日期未记录')}</td>
      <td>${verdict}</td>
    </tr>`;
  }).join('');

  const dd = snap.data_dates || { daily_dt: snap.trade_date };
  const day = dd.daily_dt || snap.trade_date;
  const sectorTag = dailyFlowTag(day, r.sector_items || []);

  document.getElementById('tab-regime').innerHTML = `
    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">境内 ETF · ${fiveDay ? '近5日' : '当日'}涨跌幅与估算净申购${dtTag(`观察日 ${fmtDt(day)} · 入图 ${plotted.length}/${points.length} 只`, !plotted.length)}</h2>
          <div class="section-sub">横轴为涨跌幅，纵轴为估算净申购额（亿元），圆圈大小表示当日成交额。${fiveDay ? '申赎按各 ETF 最近 5 个有效日累计。' : ''}</div>
        </div>
        <div class="btn-group">
          <button class="${UI.quadrantHorizon === '1d' ? 'btn-active' : ''}" onclick="setQuadHorizon('1d')">当日 (1D) 象限</button>
          <button class="${UI.quadrantHorizon === '5d' ? 'btn-active' : ''}" onclick="setQuadHorizon('5d')">近 5 日累计 (5D) 象限</button>
        </div>
      </div>
      <div class="grid-2" style="align-items:center;">
        <div>${renderQuadrantSVG(plotted, UI.quadrantHorizon, emptyPlot)}</div>
        <div style="display:flex;flex-direction:column;gap:8px;">
          <div class="sub-card" style="border-left:4px solid var(--red);">
            <div style="font-weight:900;color:var(--red);margin-bottom:3px;">当日上涨且净申购</div>
            <div style="font-size:calc(12.5px * var(--font-scale));">${esc((g.Q1_RESONANCE || []).join('、') || emptyDaily)}</div>
          </div>
          <div class="sub-card" style="border-left:4px solid var(--amber);">
            <div style="font-weight:900;color:var(--amber);margin-bottom:3px;">当日大涨且明显净赎回</div>
            <div style="font-size:calc(12.5px * var(--font-scale));">${esc((g.Q3_DIVERGENCE_TRAP || []).join('、') || emptyDaily)}</div>
            <div style="font-size:calc(11.5px * var(--font-scale));color:var(--muted);margin-top:4px;">金额很小、仅供参考：${esc((g.Q3_MILD || []).join('、') || '无')}</div>
          </div>
          <div class="sub-card" style="border-left:4px solid var(--green);">
            <div style="font-weight:900;color:var(--green);margin-bottom:3px;">当日下跌且净申购</div>
            <div style="font-size:calc(12.5px * var(--font-scale));">${esc((g.Q2_DIP_SUPPORT || []).join('、') || emptyDaily)}</div>
          </div>
        </div>
      </div>
    </div>

    <div class="section-box">
      <div class="section-head">
        <div>
          <h2 class="section-title">${(r.theme_summary || []).length} 大行业赛道 · ETF 汇总${sectorTag}</h2>
          <div class="section-sub">按行业汇总纳入跟踪的 ETF。涨跌幅取等权平均，净申购额取合计。</div>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>赛道</th><th class="num">跟踪 ETF 数</th><th class="num">合计规模</th><th class="num">均涨跌幅</th><th class="num">合计当日净申购</th><th class="num">占总规模%</th><th class="num">合计近5日</th><th>多家一致性</th><th>各 ETF 明细（规模、当日净申购）</th></tr></thead>
          <tbody>${themeRows || '<tr><td colspan="9">暂无赛道汇总</td></tr>'}</tbody>
        </table>
      </div>
    </div>

    <div class="section-box">
      <div class="section-head"><h2 class="section-title">${(r.sector_items || []).length} 只行业主题 ETF 明细（规模、份额变化与价格分位）${sectorTag}</h2></div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>代码</th><th>名称</th><th>赛道</th><th class="num">总规模</th><th class="num">当日涨跌</th><th class="num">5日涨跌</th><th>10日走势</th><th class="num">成交额(20日量比)</th><th class="num">当日净申购 / 份额变化</th><th class="num">近5个有效日累计</th><th class="num">近20个有效日累计</th><th class="num">价格1Y分位</th><th>当日象限</th></tr></thead>
          <tbody>${sRows}</tbody>
        </table>
      </div>
    </div>

    <div class="section-box" style="margin-bottom:0;">
      <div class="section-head"><h2 class="section-title">${(r.cross_border_items || []).length} 只跨境 ETF 折溢价对比${dtTag(`行情 ${fmtDt(dd.daily_dt)} · 净值基准见各行`)}</h2></div>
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

  const dd = snap.data_dates || {};
  const holdLayerDt = UI.holdingLayer === 'top10'
    ? fmtDt(dd.etf_top10_dt || top10.latest_period)
    : (UI.holdingLayer === 'structure' ? fmtDt(dd.etf_structure_dt || st.latest_period) : fmtDt(dd.stock_holdings_dt || h.latest_period));

  document.getElementById('tab-holdings').innerHTML = `
    <div class="section-box">
      <div class="section-head">
        <div>
          <div class="eyebrow">Huijin Dual-Account Division & Three-Frequency Lifecycle</div>
          <h2 class="section-title">汇金“双账户分工”与三频筹码生命周期规律（宽基年报底牌合计约 ${fmt(land.etf_top10_total_mkv_yi, '亿元', false, 0)}）${dtTag(`年报 ${fmtDt(dd.etf_top10_dt || top10.latest_period)} ｜ 中报 ${fmtDt(dd.etf_structure_dt || st.latest_period)} ｜ 季报 ${fmtDt(dd.stock_holdings_dt || h.latest_period)}`)}</h2>
        </div>
      </div>
      <div style="margin-bottom:12px;">${renderSegmentedPoints(String(land.lifecycle_summary || '').split('；'))}</div>
      <div class="grid-3">${acctCards}</div>
    </div>

    <div class="section-box" style="margin-bottom:0;">
      <div class="section-head">
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;">
          <div class="btn-group">
            <button class="${UI.holdingLayer === 'top10' ? 'btn-active' : ''}" onclick="setHoldingLayer('top10')">📄 层一：宽基年报PDF前十大明牌</button>
            <button class="${UI.holdingLayer === 'structure' ? 'btn-active' : ''}" onclick="setHoldingLayer('structure')">📊 层二：${(st.items || []).length || 22}只ETF中报机构迁移</button>
            <button class="${UI.holdingLayer === 'stocks' ? 'btn-active' : ''}" onclick="setHoldingLayer('stocks')">🏛️ 层三：七大权重股季报压舱</button>
          </div>
          ${dtTag(holdLayerDt)}
        </div>
        <div>${extraControl}</div>
      </div>
      ${layerBody}
    </div>
  `;
}
window.setHoldingLayer  = (l) => { UI.holdingLayer = l; renderHoldings(CURRENT_SNAP); };
window.toggleUnchanged  = () => { UI.showUnchangedHoldings = !UI.showUnchangedHoldings; renderHoldings(CURRENT_SNAP); };

function renderSnapshot(snap, exportedAt, modeLabel) {
  if (!snap || !snap.broad) return;
  if (STATIC_STORE && STATIC_STORE.shared) {
    const sh = STATIC_STORE.shared;
    if (!snap.holdings && sh.holdings) snap.holdings = sh.holdings;
    if (!snap.etf_structure && sh.etf_structure) snap.etf_structure = sh.etf_structure;
    if (!snap.etf_top10 && sh.etf_top10) snap.etf_top10 = sh.etf_top10;
    if (snap.macro_anchors) {
      if (!snap.macro_anchors.monthly_cap_m2_series && sh.monthly_cap_m2_series) snap.macro_anchors.monthly_cap_m2_series = sh.monthly_cap_m2_series;
      if (!snap.macro_anchors.landmarks && sh.landmarks) snap.macro_anchors.landmarks = sh.landmarks;
    }
  }
  CURRENT_SNAP = snap;
  renderDecision(snap);
  renderBroad(snap);
  renderRegime(snap);
  renderHoldings(snap);

  document.getElementById('metaLine').innerHTML =
    `交易日 <strong>${esc(fmtDt(snap.trade_date))}</strong> · 快照生成 ${esc(snap.generated_at || '未记录')}${exportedAt ? ` · 文件导出 ${esc(exportedAt)}` : ''} · ${esc(modeLabel)}`;
}

async function fetchDataAndRender(selectedDate) {
  try {
    const apiRes = await fetch('/api/dates');
    if (apiRes.ok) {
      const datesObj = await apiRes.json();
      const dates = datesObj.dates || [];
      const sel = document.getElementById('dateSelect');
      const cur = selectedDate || sel.value || dates[0];
      sel.innerHTML = dates.map(d => `<option value="${esc(d)}" ${d===cur?'selected':''}>${esc(fmtDt(d))}</option>`).join('');
      if (cur) {
        IS_LOCAL_ENGINE = true;
        const snap = await (await fetch('/api/snapshot?date=' + encodeURIComponent(cur))).json();
        renderSnapshot(snap, null, '本地实时引擎');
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
      sel.innerHTML = dates.map(d => `<option value="${esc(d)}" ${d===cur?'selected':''}>${esc(fmtDt(d))}</option>`).join('');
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
    sel.innerHTML = dates.map(d => `<option value="${esc(d)}" ${d===cur?'selected':''}>${esc(fmtDt(d))}</option>`).join('');
    if (cur && STATIC_STORE.snapshots_by_date[cur]) {
      renderSnapshot(STATIC_STORE.snapshots_by_date[cur], STATIC_STORE.generated_at, '本地直开快照');
      return;
    }
  } else if (EMBEDDED_FALLBACK && EMBEDDED_FALLBACK.broad) {
    renderSnapshot(EMBEDDED_FALLBACK, null, '离线快照');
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

// ==================== 方案A：打开 HTML 自动检测陈旧并触发云端更新 ====================
const GH_OWNER = 'nanatone';
const GH_REPO = 'national-team-etf-monitor';
const GH_WORKFLOW = 'daily_etf_monitor.yml';
const GH_ACTIONS_URL = `https://github.com/${GH_OWNER}/${GH_REPO}/actions/workflows/${GH_WORKFLOW}`;
const SYNC_COOLDOWN_MS = 15 * 60 * 1000;
let IS_LOCAL_ENGINE = false;
let SYNC_POLL_TIMER = null;
let SYNC_CHECKED_ONCE = false;

function getGhToken() { return (localStorage.getItem('etf_gh_pat') || '').trim(); }
function isAutoTriggerOn() { return localStorage.getItem('etf_auto_trigger') !== '0'; }

function refreshSyncButtonBadge() {
  const btn = document.getElementById('cloudSyncBtn');
  if (!btn) return;
  const hasTok = Boolean(getGhToken());
  btn.classList.toggle('sync-btn-bound', hasTok);
  btn.textContent = hasTok ? (isAutoTriggerOn() ? '🔄 自动更新:开' : '🔄 云端更新') : '🔄 云端更新';
}

function showSyncBanner(tone, htmlMsg, actionsHtml='') {
  const wrap = document.getElementById('syncBanner');
  const inner = document.getElementById('syncBannerInner');
  if (!wrap || !inner) return;
  inner.className = 'sync-banner-inner' + (tone ? ` sync-${tone}` : '');
  document.getElementById('syncBannerMsg').innerHTML = htmlMsg;
  document.getElementById('syncBannerActions').innerHTML =
    actionsHtml + '<button class="tool-btn" style="padding:2px 8px;" onclick="hideSyncBanner()">✕</button>';
  wrap.style.display = 'block';
}
function hideSyncBanner() {
  const wrap = document.getElementById('syncBanner');
  if (wrap) wrap.style.display = 'none';
}

function openSyncModal() {
  const modal = document.getElementById('syncModal');
  const inp = document.getElementById('ghPatInput');
  const chk = document.getElementById('autoTriggerToggle');
  const st = document.getElementById('syncModalStatus');
  if (inp) inp.value = getGhToken();
  if (chk) chk.checked = isAutoTriggerOn();
  if (st) {
    const hasTok = Boolean(getGhToken());
    st.innerHTML = hasTok
      ? '<span style="color:var(--green);font-weight:800;">✓ 本机浏览器已绑定密钥</span>（仅保存在本机 localStorage，未写入任何网页源码）'
      : '尚未绑定密钥：绑定后每次打开网页将自动检测并拉取最新数据；不绑定也可直接点上方「去 GitHub 手动运行」。';
  }
  if (modal) modal.classList.add('open');
}
function closeSyncModal() {
  const modal = document.getElementById('syncModal');
  if (modal) modal.classList.remove('open');
}
function saveAutoTriggerSetting() {
  const chk = document.getElementById('autoTriggerToggle');
  localStorage.setItem('etf_auto_trigger', chk && chk.checked ? '1' : '0');
  refreshSyncButtonBadge();
  showToast(chk && chk.checked ? '✅ 已开启：打开网页自动检测更新' : '已关闭打开自动触发（仍可手动点更新）');
}

async function ghApiFetch(path, options={}) {
  const tok = getGhToken();
  const headers = {
    'Accept': 'application/vnd.github+json',
    'X-GitHub-Api-Version': '2022-11-28',
    ...(options.headers || {}),
  };
  if (tok) headers['Authorization'] = `Bearer ${tok}`;
  return fetch(`https://api.github.com${path}`, { ...options, headers });
}

async function saveGhToken() {
  const inp = document.getElementById('ghPatInput');
  const st = document.getElementById('syncModalStatus');
  const val = (inp ? inp.value : '').trim();
  if (!val) {
    if (st) st.innerHTML = '<span style="color:var(--red);">请先粘贴 GitHub Token</span>';
    return;
  }
  localStorage.setItem('etf_gh_pat', val);
  if (localStorage.getItem('etf_auto_trigger') === null) localStorage.setItem('etf_auto_trigger', '1');
  refreshSyncButtonBadge();
  if (st) st.textContent = '正在校验密钥与仓库 Actions 权限...';
  try {
    const res = await ghApiFetch(`/repos/${GH_OWNER}/${GH_REPO}/actions/workflows/${GH_WORKFLOW}`);
    if (res.ok) {
      if (st) st.innerHTML = '<span style="color:var(--green);font-weight:800;">✓ 连通成功！</span>以后打开网页若数据落后将自动唤醒云端更新，也可立即点击上方按钮测试。';
      showToast('✅ 密钥已保存并验证通过');
    } else if (res.status === 401 || res.status === 403) {
      if (st) st.innerHTML = `<span style="color:var(--red);font-weight:800;">✗ 权限不足 (HTTP ${res.status})</span>：请确认已勾选仓库 <code>${GH_REPO}</code> 且 Actions 权限为 <code>Read and write</code>。`;
    } else {
      if (st) st.innerHTML = `<span style="color:var(--amber);">返回状态 HTTP ${res.status}，请稍后再试。</span>`;
    }
  } catch (err) {
    if (st) st.innerHTML = `<span style="color:var(--red);">网络请求失败：${esc(err && err.message || err)}</span>`;
  }
}

function clearGhToken() {
  localStorage.removeItem('etf_gh_pat');
  const inp = document.getElementById('ghPatInput');
  const st = document.getElementById('syncModalStatus');
  if (inp) inp.value = '';
  if (st) st.textContent = '已清除本机保存的密钥。';
  refreshSyncButtonBadge();
  showToast('已清除本机密钥');
}

function getBeijingNow() {
  const now = new Date();
  const cstMs = now.getTime() + (now.getTimezoneOffset() + 480) * 60000;
  const d = new Date(cstMs);
  const y = d.getFullYear(), m = String(d.getMonth() + 1).padStart(2, '0'), day = String(d.getDate()).padStart(2, '0');
  const hh = d.getHours(), mm = d.getMinutes();
  return { ymd: `${y}${m}${day}`, weekday: d.getDay(), hh, mm, hhmm: hh * 100 + mm, ms: now.getTime() };
}

function parseGeneratedAtMs(genStr) {
  if (!genStr) return 0;
  const clean = String(genStr).replace(' CST', '+08:00').replace(' ', 'T');
  const t = Date.parse(clean);
  return Number.isNaN(t) ? 0 : t;
}

function detectStaleState(store) {
  if (!store || !store.latest_date) return null;
  const latestDt = String(store.latest_date);
  const latestSnap = (store.snapshots_by_date || {})[latestDt];
  if (!latestSnap) return null;
  const now = getBeijingNow();
  const isWeekday = now.weekday >= 1 && now.weekday <= 5;
  const genMs = parseGeneratedAtMs(store.generated_at);
  const ageMin = genMs ? (now.ms - genMs) / 60000 : 9999;
  const sharesPending = (latestSnap.broad || {}).total_net_inflow_yi === null || (latestSnap.broad || {}).total_net_inflow_yi === undefined;
  const marginLatestDt = ((latestSnap.margin_history || {}).latest || {}).trade_date || '';

  // 1. Weekday intraday tail window (14:35 - 15:10 CST)
  if (isWeekday && now.hhmm >= 1435 && now.hhmm <= 1510 && ageMin >= 20) {
    return { mode: 'sdk-intraday', reason: `盘中尾盘窗口(${String(now.hh).padStart(2,'0')}:${String(now.mm).padStart(2,'0')})，可刷新实时尾盘脉冲` };
  }
  // 2. Weekday post-close (15:25+ CST): today's closing prices not synced yet
  if (isWeekday && now.hhmm >= 1525 && latestDt < now.ymd) {
    return { mode: 'sdk-eod', reason: `今日(${now.ymd})收盘行情尚未同步（当前显示 ${latestDt}）` };
  }
  // 3. Next morning 09:05+ (Mon-Sat): previous trading day's ETF shares still pending
  if (now.weekday >= 1 && now.weekday <= 6 && now.hhmm >= 905 && sharesPending && latestDt < now.ymd) {
    return { mode: 'sdk-eod', reason: `上一交易日(${latestDt})ETF份额已到公布时间，补齐真实申赎与两融` };
  }
  // 4. Weekday 09:10+: previous trading day's margin balance arrived (margin lags 1 day)
  if (isWeekday && now.hhmm >= 910 && latestDt < now.ymd && marginLatestDt && marginLatestDt < latestDt && ageMin >= 180) {
    return { mode: 'sdk-eod', reason: `上一交易日(${latestDt})两融余额已公布，补齐完整风控数据` };
  }
  return null;
}

function pollCloudRunAndHotReload(baselineGenAt, mode, triggerStartMs) {
  if (SYNC_POLL_TIMER) clearInterval(SYNC_POLL_TIMER);
  const started = triggerStartMs || Date.now();

  const tick = async () => {
    const elapsedSec = Math.max(1, Math.round((Date.now() - started) / 1000));
    const elStr = elapsedSec >= 60 ? `${Math.floor(elapsedSec/60)}分${elapsedSec%60}秒` : `${elapsedSec}秒`;
    try {
      const res = await ghApiFetch(`/repos/${GH_OWNER}/${GH_REPO}/actions/workflows/${GH_WORKFLOW}/runs?per_page=3`);
      if (res.ok) {
        const data = await res.json();
        const runs = data.workflow_runs || [];
        const active = runs.find(r => r.status === 'in_progress' || r.status === 'queued' || r.status === 'waiting');
        if (active) {
          showSyncBanner('', `<span class="sync-dot"></span><strong>云端正在更新最新数据</strong>（模式 <code>${esc(mode)}</code> · 状态 ${esc(active.status)} · 已耗时 ${elStr}），完成后网页将自动热刷新…`,
            `<a class="tool-btn" href="${esc(active.html_url)}" target="_blank" rel="noopener">查看日志 ↗</a>`);
          return;
        }
        const recent = runs[0];
        if (recent && recent.status === 'completed' && Date.parse(recent.created_at) >= started - 120000) {
          if (recent.conclusion !== 'success') {
            clearInterval(SYNC_POLL_TIMER); SYNC_POLL_TIMER = null;
            showSyncBanner('err', `<strong>云端更新未成功</strong>（状态：${esc(recent.conclusion)}），请点击右侧查看日志。`,
              `<a class="tool-btn" href="${esc(recent.html_url)}" target="_blank" rel="noopener">查看错误日志 ↗</a>`);
            return;
          }
          // Run succeeded: wait for GitHub Pages JSON to refresh
          if (location.protocol.startsWith('http')) {
            const jRes = await fetch('./data/dashboard_data.json?t=' + Date.now());
            if (jRes.ok) {
              const fresh = await jRes.json();
              if (!baselineGenAt || fresh.generated_at !== baselineGenAt) {
                clearInterval(SYNC_POLL_TIMER); SYNC_POLL_TIMER = null;
                STATIC_STORE = fresh;
                const latest = fresh.latest_date || (fresh.dates || [])[0];
                const sel = document.getElementById('dateSelect');
                if (sel) sel.innerHTML = (fresh.dates || []).map(d => `<option value="${esc(d)}" ${d===latest?'selected':''}>${esc(fmtDt(d))}</option>`).join('');
                if (latest && fresh.snapshots_by_date[latest]) {
                  renderSnapshot(fresh.snapshots_by_date[latest], fresh.generated_at, 'GitHub Pages 云端最新');
                }
                showSyncBanner('ok', `<strong>✅ 已自动更新至最新数据！</strong>交易日：<code>${esc(latest)}</code> ｜ 更新时间：${esc(fresh.generated_at)}`);
                showToast(`✅ 已自动刷新至 ${latest}`);
                setTimeout(hideSyncBanner, 12000);
                return;
              }
            }
            showSyncBanner('', `<span class="sync-dot"></span>云端拉取已完成，正在等待 GitHub Pages CDN 生效（已耗时 ${elStr}）…`);
          } else {
            clearInterval(SYNC_POLL_TIMER); SYNC_POLL_TIMER = null;
            showSyncBanner('ok', `<strong>✅ 云端已更新完成！</strong>你当前是本地文件打开，点击右侧直达在线最新页面：`,
              `<a class="tool-btn guide-btn" href="https://${GH_OWNER}.github.io/${GH_REPO}/" target="_blank" rel="noopener">打开在线最新版 ↗</a>`);
          }
          return;
        }
      }
    } catch (_) {}
    if (elapsedSec > 600) {
      clearInterval(SYNC_POLL_TIMER); SYNC_POLL_TIMER = null;
      showSyncBanner('warn', `云端同步耗时较长（超过10分钟），请直接前往 GitHub Actions 查看进度。`,
        `<a class="tool-btn" href="${GH_ACTIONS_URL}" target="_blank" rel="noopener">查看 GitHub Actions ↗</a>`);
    }
  };
  tick();
  SYNC_POLL_TIMER = setInterval(tick, 6000);
}

async function triggerCloudWorkflow(mode, reasonText, isAuto=false) {
  const tok = getGhToken();
  const baselineGenAt = STATIC_STORE ? STATIC_STORE.generated_at : '';
  if (!tok) {
    if (isAuto) {
      showSyncBanner('warn', `⚠️ <strong>数据待更新：</strong>${esc(reasonText)} — 绑定一次性密钥后即可打开网页自动更新。`,
        `<button class="tool-btn guide-btn" onclick="openSyncModal()">⚙️ 1分钟开启自动更新</button><a class="tool-btn" href="${GH_ACTIONS_URL}" target="_blank" rel="noopener">手动去 GitHub 跑 ↗</a>`);
    } else {
      openSyncModal();
      showToast('请先在下方粘贴 GitHub 最小权限密钥');
    }
    return;
  }
  const nowMs = Date.now();
  const lastTs = Number(localStorage.getItem('etf_last_trigger_ts') || '0');
  if (isAuto && (nowMs - lastTs) < SYNC_COOLDOWN_MS) {
    // Cooldown active; still check if an action is currently running so we can display progress
    try {
      const rCheck = await ghApiFetch(`/repos/${GH_OWNER}/${GH_REPO}/actions/workflows/${GH_WORKFLOW}/runs?per_page=2`);
      if (rCheck.ok) {
        const runs = (await rCheck.json()).workflow_runs || [];
        if (runs.some(r => r.status === 'in_progress' || r.status === 'queued' || r.status === 'waiting')) {
          pollCloudRunAndHotReload(baselineGenAt, mode, lastTs || nowMs);
        }
      }
    } catch (_) {}
    return;
  }

  // First check whether a workflow run is already queued/in_progress or just finished < 12 min ago
  try {
    const rCheck = await ghApiFetch(`/repos/${GH_OWNER}/${GH_REPO}/actions/workflows/${GH_WORKFLOW}/runs?per_page=3`);
    if (rCheck.ok) {
      const runs = (await rCheck.json()).workflow_runs || [];
      const active = runs.find(r => r.status === 'in_progress' || r.status === 'queued' || r.status === 'waiting');
      if (active) {
        showSyncBanner('', `<span class="sync-dot"></span>检测到云端任务已在运行中，正在跟踪进度，完成后将自动刷新…`,
          `<a class="tool-btn" href="${esc(active.html_url)}" target="_blank" rel="noopener">查看日志 ↗</a>`);
        pollCloudRunAndHotReload(baselineGenAt, mode, Date.parse(active.created_at) || nowMs);
        return;
      }
      if (isAuto && runs[0] && runs[0].event !== 'push' && (nowMs - Date.parse(runs[0].created_at)) < 12 * 60 * 1000) {
        return;
      }
    }
  } catch (_) {}

  showSyncBanner('', `<span class="sync-dot"></span>正在唤醒云端 GitHub Actions（${esc(reasonText || mode)}）…`);
  try {
    const disp = await ghApiFetch(`/repos/${GH_OWNER}/${GH_REPO}/actions/workflows/${GH_WORKFLOW}/dispatches`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ref: 'main', inputs: { mode: mode || 'sdk-eod' } }),
    });
    if (disp.status === 204 || disp.ok) {
      localStorage.setItem('etf_last_trigger_ts', String(nowMs));
      showToast('🚀 已唤醒云端拉取最新数据');
      pollCloudRunAndHotReload(baselineGenAt, mode, nowMs);
    } else if (disp.status === 401 || disp.status === 403) {
      showSyncBanner('err', `<strong>无法自动触发 (HTTP ${disp.status})</strong>：本机密钥已过期或缺少 <code>Actions: Read and write</code> 权限。`,
        `<button class="tool-btn" onclick="openSyncModal()">重新配置密钥</button>`);
    } else {
      showSyncBanner('err', `唤醒云端失败（HTTP ${disp.status}），请点击右侧手动运行。`,
        `<a class="tool-btn" href="${GH_ACTIONS_URL}" target="_blank" rel="noopener">去 GitHub 手动跑 ↗</a>`);
    }
  } catch (err) {
    showSyncBanner('err', `连接 GitHub 失败：${esc(err && err.message || err)}`,
      `<a class="tool-btn" href="${GH_ACTIONS_URL}" target="_blank" rel="noopener">去 GitHub 手动跑 ↗</a>`);
  }
}

window.openSyncModal = openSyncModal;
window.closeSyncModal = closeSyncModal;
window.saveAutoTriggerSetting = saveAutoTriggerSetting;
window.saveGhToken = saveGhToken;
window.clearGhToken = clearGhToken;
window.hideSyncBanner = hideSyncBanner;
window.manualTriggerCloud = (mode) => { closeSyncModal(); triggerCloudWorkflow(mode, `手动触发 ${mode}`, false); };

async function maybeAutoTriggerOnOpen() {
  if (SYNC_CHECKED_ONCE || IS_LOCAL_ENGINE || !STATIC_STORE) return;
  SYNC_CHECKED_ONCE = true;
  const stale = detectStaleState(STATIC_STORE);
  if (!stale) return;
  if (getGhToken() && isAutoTriggerOn()) {
    await triggerCloudWorkflow(stale.mode, stale.reason, true);
  } else if (!getGhToken()) {
    showSyncBanner('warn', `⚠️ <strong>发现数据待更新：</strong>${esc(stale.reason)}`,
      `<button class="tool-btn guide-btn" onclick="openSyncModal()">⚙️ 开启打开自动更新</button><a class="tool-btn" href="${GH_ACTIONS_URL}" target="_blank" rel="noopener">手动更新 ↗</a>`);
  }
}

refreshSyncButtonBadge();
setInterval(() => { fetchDataAndRender(document.getElementById('dateSelect').value); }, 60000);
fetchDataAndRender().then(() => { maybeAutoTriggerOnOpen(); });
</script>
</body>
</html>
"""


def render_dashboard_html(fallback_snapshot: Optional[Dict[str, Any]] = None) -> str:
    embedded = json.dumps(fallback_snapshot or {}, ensure_ascii=False).replace("</", "<\\/")
    return DASHBOARD_TEMPLATE.replace("__EMBEDDED_FALLBACK_JSON__", embedded)
