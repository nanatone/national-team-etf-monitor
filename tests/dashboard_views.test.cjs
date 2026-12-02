const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const path = require('node:path');
const { test } = require('node:test');
const vm = require('node:vm');

function dashboard() {
  const template = readFileSync(path.join(__dirname, '../src/web_template.py'), 'utf8');
  const script = template.match(/<script>([\s\S]*?)<\/script>/)[1].replace('__EMBEDDED_FALLBACK_JSON__', '{}');
  const panels = new Map();
  const document = {
    body: { classList: { add() {}, remove() {} } },
    querySelectorAll: () => [],
    getElementById(id) {
      if (!panels.has(id)) panels.set(id, { addEventListener() {}, classList: { toggle() {} } });
      return panels.get(id);
    },
  };
  const ctx = vm.createContext({
    document, window: {}, localStorage: { getItem: () => null, setItem() {} },
    setInterval() {}, fetch: () => new Promise(() => {}),
  });
  vm.runInContext(script, ctx);
  return ctx;
}

const series = [
  { trade_date: '20261127', net_inflow_yi: 650, large_cap_yi: 650, smid_growth_yi: null, bench_close: 4.10 },
  { trade_date: '20261130', net_inflow_yi: 0, large_cap_yi: null, smid_growth_yi: 0, bench_close: 4.12 },
  { trade_date: '20261201', net_inflow_yi: 1.70, large_cap_yi: 1.70, smid_growth_yi: null, bench_close: null },
  { trade_date: '20261202', net_inflow_yi: null, large_cap_yi: null, smid_growth_yi: null, bench_close: 4.158 },
];
const snapshot = {
  trade_date: '20261202', data_dates: { daily_dt: '20261202', share_dt: '20261125', share_pending: true },
  trend_20d: { days: 4, series }, broad: {}, regime: {},
};

test('price and each flow series report their own last observation, including a genuine zero', () => {
  const ctx = dashboard();
  const total = ctx.renderBroadCharts(snapshot);
  assert.match(total, /价格至 2026-12-02/);
  assert.match(total, /净申购至 2026-12-01/);
  assert.doesNotMatch(total, /2026-11-25/);
  vm.runInContext("UI.broadChartMode = 'split'", ctx);
  const split = ctx.renderBroadCharts(snapshot);
  assert.match(split, /300\+50 至 2026-12-01/);
  assert.match(split, /中小创至 2026-11-30/);
  const empty = ctx.renderBroadCharts({ ...snapshot, trend_20d: { series: [] } });
  assert.doesNotMatch(empty, /(?:价格|净申购|中小创)至 2026/);
});

test('small signed values, zero and missing have different marks and exact daily readings', () => {
  const ctx = dashboard();
  const days = [...series, { trade_date: '20261203', net_inflow_yi: -0.01, bench_close: null }];
  const chart = ctx.renderBroadCharts({ ...snapshot, trend_20d: { series: days } });
  assert.equal((chart.match(/class="near-zero"/g) || []).length, 2);
  assert.equal((chart.match(/class="flow-zero"/g) || []).length, 1);
  const table = chart.match(/<details[^>]*>[\s\S]*?<\/details>/)?.[0] || '';
  assert.match(table, /2026-12-01[\s\S]*?\+1\.70/);
  assert.match(table, /2026-12-02[\s\S]*?待确认[\s\S]*?4\.158/);
  assert.match(table, /2026-12-03[\s\S]*?-0\.01/);
});

test('a daily quadrant counts drawable pairs and explains a missing flow', () => {
  const ctx = dashboard();
  const points = [{ name: '测试ETF', ts_code: '510300.SH', pct_1d: 1, inflow_1d_yi: null, pct_5d: 2, inflow_5d_yi: 0 }];
  const snap = { ...snapshot, briefing: { quadrant_summary: { points } } };
  ctx.renderRegime(snap);
  const panel = ctx.document.getElementById('tab-regime');
  assert.match(panel.innerHTML, /入图 0\/1 只/);
  assert.match(panel.innerHTML, /当日净申购待确认/);
  vm.runInContext("UI.quadrantHorizon = '5d'", ctx);
  ctx.renderRegime(snap);
  assert.match(panel.innerHTML, /入图 1\/1 只/);
  assert.doesNotMatch(panel.innerHTML, /2026-11-25/);
});

test('the category matrix keeps a hundredth of a yi distinct from zero', () => {
  const ctx = dashboard();
  const mat = { categories: ['中证500'], rows: [{ trade_date: '20261202', total_yi: -0.01, by_category: { '中证500': -0.01 } }] };
  ctx.renderBroad({ ...snapshot, category_matrix: mat });
  const html = ctx.document.getElementById('tab-broad').innerHTML;
  assert.match(html, /<strong>-0\.01亿<\/strong><\/td><td[^>]*>-0\.01<\/td>/);
});

test('the monthly ratio caption uses the end of the visible curve when today is missing', () => {
  const ctx = dashboard();
  const monthly = ['20260630','20260731','20260831','20260930','20261030','20261201','20261231'].map(d => ({
    trade_date: d, ym: d.slice(0,4) + '-' + d.slice(4,6), cap_m2_ratio: 0.28,
  }));
  ctx.renderDecision({ ...snapshot, macro_anchors: { trade_date: '20261202', cap_m2_ratio: null, monthly_cap_m2_series: monthly } });
  const panel = ctx.document.getElementById('tab-decision').innerHTML;
  assert.match(panel, /比值至 2026-12-01/);
  assert.doesNotMatch(panel, /比值暂无数据|2026-12-31/);
});

test('a historical snapshot keeps its generation time when a newer file is exported', () => {
  const ctx = dashboard();
  ctx.renderSnapshot({ ...snapshot, generated_at: '2026-12-02 10:00 CST' }, '2026-12-03 08:30 CST', '静态网页');
  const meta = ctx.document.getElementById('metaLine').innerHTML;
  assert.match(meta, /快照生成 2026-12-02 10:00 CST/);
  assert.match(meta, /文件导出 2026-12-03 08:30 CST/);
});
