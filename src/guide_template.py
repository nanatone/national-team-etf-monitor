"""Standalone Eye-Care Framework & First-Hand Data Knowledge Manual (guide.html)."""


GUIDE_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>国家队 ETF 一手数据监测框架与传导原理手册（护眼大字版）</title>
  <style>
    :root {
      --bg-body: #F4F1EA;
      --bg-card: #FCFBF7;
      --bg-card-alt: #EFECE3;
      --bg-code: #E6E1D5;
      --text-main: #1C2430;
      --text-muted: #475569;
      --border-color: #DCD6C8;

      --c-red: #B91C1C;    --c-red-bg: #FEE2E2;    --c-red-border: #FCA5A5;
      --c-green: #047857;  --c-green-bg: #D1FAE5;  --c-green-border: #6EE7B7;
      --c-amber: #B45309;  --c-amber-bg: #FEF3C7;  --c-amber-border: #FCD34D;
      --c-blue: #0369A1;   --c-blue-bg: #E0F2FE;   --c-blue-border: #7DD3FC;
      --c-purple: #6D28D9; --c-purple-bg: #EDE9FE; --c-purple-border: #C4B5FD;

      --font-scale: 1;
    }
    body.theme-green {
      --bg-body: #E3EDE6; --bg-card: #F2F7F4; --bg-card-alt: #D7E5DC;
      --bg-code: #C8DBD0; --text-main: #16261E; --text-muted: #3B5246;
      --border-color: #BDD1C5;
    }
    body.theme-dark {
      --bg-body: #090D16; --bg-card: #151E32; --bg-card-alt: #0F172A;
      --bg-code: #1E293B; --text-main: #F1F5F9; --text-muted: #CBD5E1;
      --border-color: #2D3B52;
      --c-red: #FDA4AF;    --c-red-bg: rgba(244,63,94,0.16);   --c-red-border: rgba(244,63,94,0.45);
      --c-green: #6EE7B7;  --c-green-bg: rgba(16,185,129,0.16);--c-green-border: rgba(16,185,129,0.45);
      --c-amber: #FCD34D;  --c-amber-bg: rgba(245,158,11,0.16);--c-amber-border: rgba(245,158,11,0.45);
      --c-blue: #7DD3FC;   --c-blue-bg: rgba(56,189,248,0.16); --c-blue-border: rgba(56,189,248,0.45);
      --c-purple: #D8B4FE; --c-purple-bg: rgba(168,85,247,0.16);--c-purple-border: rgba(168,85,247,0.45);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: var(--bg-body); color: var(--text-main);
      font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", -apple-system, sans-serif;
      font-size: calc(18px * var(--font-scale)); line-height: 1.8;
      transition: background-color 0.2s, color 0.2s;
    }
    a { color: var(--c-blue); text-decoration: none; font-weight: 700; }
    a:hover { text-decoration: underline; }

    .topbar {
      position: sticky; top: 0; z-index: 50;
      background: var(--bg-card); border-bottom: 2px solid var(--border-color);
      padding: 12px 24px; box-shadow: 0 4px 16px rgba(0,0,0,0.05);
    }
    .topbar-inner {
      max-width: 1560px; margin: 0 auto;
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;
    }
    .brand-title { font-size: calc(21px * var(--font-scale)); font-weight: 900; display: flex; align-items: center; gap: 10px; }
    .brand-badge {
      font-size: calc(13px * var(--font-scale)); padding: 3px 12px; border-radius: 999px;
      background: var(--c-green-bg); color: var(--c-green); border: 1.5px solid var(--c-green-border); font-weight: 800;
    }
    .toolbar-btns { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
    .btn {
      cursor: pointer; font-size: calc(14px * var(--font-scale)); font-weight: 700;
      padding: 7px 14px; border-radius: 10px; border: 1.5px solid var(--border-color);
      background: var(--bg-card-alt); color: var(--text-main);
    }
    .btn:hover { border-color: var(--c-blue); color: var(--c-blue); text-decoration: none; }
    .btn-primary { background: #047857; color: #fff; border-color: #065F46; }
    .btn-primary:hover { background: #065F46; color: #fff; }

    .layout {
      max-width: 1560px; margin: 26px auto 72px; padding: 0 24px;
      display: grid; grid-template-columns: 300px 1fr; gap: 28px; align-items: start;
    }
    .sidebar {
      position: sticky; top: 84px; background: var(--bg-card);
      border: 2px solid var(--border-color); border-radius: 18px; padding: 20px;
    }
    .sidebar-title {
      font-size: calc(15px * var(--font-scale)); color: var(--c-blue); font-weight: 900;
      margin-bottom: 12px; padding-bottom: 8px; border-bottom: 2px solid var(--border-color);
    }
    .toc-list { list-style: none; display: flex; flex-direction: column; gap: 6px; }
    .toc-list a {
      display: block; font-size: calc(15px * var(--font-scale)); color: var(--text-main);
      padding: 8px 12px; border-radius: 10px; font-weight: 700;
    }
    .toc-list a:hover { background: var(--c-blue-bg); color: var(--c-blue); text-decoration: none; }

    .content { display: flex; flex-direction: column; gap: 28px; }
    .section-card {
      background: var(--bg-card); border: 2px solid var(--border-color);
      border-radius: 20px; padding: 28px 32px; box-shadow: 0 4px 16px rgba(0,0,0,0.04);
    }
    .section-header { border-bottom: 2px solid var(--border-color); padding-bottom: 14px; margin-bottom: 20px; }
    .section-eyebrow { font-size: calc(13px * var(--font-scale)); font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; color: var(--c-blue); }
    .section-title { font-size: calc(25px * var(--font-scale)); font-weight: 900; margin-top: 4px; }
    h3 { font-size: calc(19.5px * var(--font-scale)); font-weight: 800; margin: 22px 0 10px; color: var(--text-main); }
    p, li { font-size: calc(16.5px * var(--font-scale)); line-height: 1.8; }
    ul, ol { padding-left: 24px; display: flex; flex-direction: column; gap: 9px; }
    code {
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 0.9em; font-weight: 700; background: var(--bg-code);
      padding: 2px 8px; border-radius: 6px; color: var(--c-blue);
    }

    .t-red { color: var(--c-red); font-weight: 800; }
    .t-green { color: var(--c-green); font-weight: 800; }
    .t-amber { color: var(--c-amber); font-weight: 800; }
    .t-blue { color: var(--c-blue); font-weight: 800; }
    .t-purple { color: var(--c-purple); font-weight: 800; }

    .legend-grid, .signal-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 14px; margin-top: 12px; }
    .card-red    { background: var(--c-red-bg);    border: 2px solid var(--c-red-border);    border-radius: 14px; padding: 16px 18px; }
    .card-green  { background: var(--c-green-bg);  border: 2px solid var(--c-green-border);  border-radius: 14px; padding: 16px 18px; }
    .card-amber  { background: var(--c-amber-bg);  border: 2px solid var(--c-amber-border);  border-radius: 14px; padding: 16px 18px; }
    .card-blue   { background: var(--c-blue-bg);   border: 2px solid var(--c-blue-border);   border-radius: 14px; padding: 16px 18px; }
    .card-purple { background: var(--c-purple-bg); border: 2px solid var(--c-purple-border); border-radius: 14px; padding: 16px 18px; }

    .formula-box {
      background: var(--bg-card-alt); border: 2px solid var(--c-blue-border); border-left: 7px solid var(--c-blue);
      border-radius: 14px; padding: 18px 22px; margin: 16px 0;
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: calc(16px * var(--font-scale)); font-weight: 700; line-height: 1.75; overflow-x: auto;
    }
    .formula-title {
      font-size: calc(14px * var(--font-scale)); font-weight: 900; color: var(--c-blue);
      margin-bottom: 6px; font-family: "PingFang SC", "Microsoft YaHei", sans-serif;
    }

    .chain-flow {
      display: flex; flex-wrap: wrap; align-items: center; gap: 10px;
      background: var(--bg-card-alt); border: 2px dashed var(--c-blue-border);
      padding: 16px 20px; border-radius: 14px; margin: 14px 0; font-weight: 700;
      font-size: calc(15.5px * var(--font-scale));
    }
    .chain-step { padding: 8px 14px; border-radius: 10px; background: var(--bg-card); border: 1.5px solid var(--border-color); }
    .chain-arrow { color: var(--c-red); font-weight: 900; font-size: 1.2em; }

    .table-wrap { overflow-x: auto; margin: 16px 0; border-radius: 14px; border: 2px solid var(--border-color); }
    table { width: 100%; border-collapse: collapse; font-size: calc(15px * var(--font-scale)); text-align: left; }
    th { background: var(--bg-card-alt); font-weight: 800; padding: 13px 15px; border-bottom: 2px solid var(--border-color); }
    td { padding: 13px 15px; border-bottom: 1px solid var(--border-color); vertical-align: top; line-height: 1.65; }
    tr:last-child td { border-bottom: none; }

    @media (max-width: 1080px) {
      .layout { grid-template-columns: 1fr; }
      .sidebar { position: static; }
    }
    @media (max-width: 767px) {
      body { font-size: calc(15px * var(--font-scale)); }
      .topbar { padding: 10px 12px; }
      .layout { padding: 0 12px; margin: 14px auto 44px; }
      .section-card { padding: 18px 16px; }
    }
    @media print {
      .topbar, .sidebar { display: none !important; }
      .layout { display: block; margin: 0; padding: 0; }
      .section-card { break-inside: avoid; margin-bottom: 20px; box-shadow: none; }
    }
  </style>
  <script>
    (function init() {
      const savedTheme = localStorage.getItem('etf_term_theme') || 'ivory';
      const savedScale = localStorage.getItem('etf_term_scale') || '1';
      if (savedTheme === 'green') document.body.classList.add('theme-green');
      if (savedTheme === 'dark') document.body.classList.add('theme-dark');
      document.documentElement.style.setProperty('--font-scale', savedScale);
    })();
    function setTheme(t) {
      document.body.classList.remove('theme-green', 'theme-dark');
      if (t === 'green') document.body.classList.add('theme-green');
      if (t === 'dark') document.body.classList.add('theme-dark');
      localStorage.setItem('etf_term_theme', t || 'ivory');
    }
    function adjustFont(d) {
      const root = document.documentElement;
      const cur = parseFloat(getComputedStyle(root).getPropertyValue('--font-scale')) || 1;
      const next = Math.min(1.4, Math.max(0.75, +(cur + d).toFixed(2)));
      root.style.setProperty('--font-scale', next);
      localStorage.setItem('etf_term_scale', next);
    }
  </script>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <div class="brand-title">
        <span>🧭 国家队 ETF 一手数据监测框架与传导原理手册</span>
        <span class="brand-badge">方法论与数据口径字典</span>
      </div>
      <div class="toolbar-btns">
        <a href="./index.html" class="btn btn-primary">📊 返回实时投研终端</a>
        <button class="btn" onclick="setTheme('ivory')">🌾 暖米纸</button>
        <button class="btn" onclick="setTheme('green')">🌿 豆沙绿</button>
        <button class="btn" onclick="setTheme('dark')">🌙 极夜黑</button>
        <button class="btn" onclick="adjustFont(-0.08)">A-</button>
        <button class="btn" onclick="adjustFont(0.08)">A+</button>
        <button class="btn" onclick="window.print()">🖨️ 打印 / PDF</button>
      </div>
    </div>
  </header>

  <div class="layout">
    <aside class="sidebar">
      <div class="sidebar-title">📖 手册目录导航</div>
      <ul class="toc-list">
        <li><a href="#sec-chain">一、 核心分析框架与五环逻辑链</a></li>
        <li><a href="#sec-bottom">二、 “底”的通用说法与估值尺子</a></li>
        <li><a href="#sec-ap">三、 ETF 一二级申赎微观传导原理</a></li>
        <li><a href="#sec-dict">四、 一手指标字典与百分位口径全表</a></li>
        <li><a href="#sec-formula">五、 三因子打分与拆分异常过滤算法</a></li>
        <li><a href="#sec-huijin">六、 汇金双账户分工与政策平准共振</a></li>
        <li><a href="#sec-traps">七、 六大实战误判纠偏与更新时刻表</a></li>
      </ul>
    </aside>

    <main class="content">
      <!-- 第一章 -->
      <section id="sec-chain" class="section-card">
        <div class="section-header">
          <div class="section-eyebrow">Section 01 · Analytical Framework & Logic Chain</div>
          <h2 class="section-title">一、 核心宗旨：用一手监管/交易所数据走通“四环因果推导链”</h2>
        </div>
        <p>本系统的唯一宗旨是：<strong>拒绝财经自媒体二手解读与单维度看图说话，直接调取上交所/深交所份额原表、沪深两融汇总、东财实时 IOPV 及巨潮定期报告 PDF 原文，按严密因果链推导出可执行仓位与多空结论。</strong></p>
        <div class="chain-flow">
          <div class="chain-step"><span class="t-green">① 位置与杠杆赔率锚</span><br/>宽基1Y价格分位 × 两融1Y分位</div>
          <span class="chain-arrow">➔</span>
          <div class="chain-step"><span class="t-amber">② 日内盘口先导异动</span><br/>20日量比 × 14:30尾盘脉冲 × IOPV溢价</div>
          <span class="chain-arrow">➔</span>
          <div class="chain-step"><span class="t-red">③ 盘后一级市场确权</span><br/>交易所基金份额净增减 (真金 vs 对倒)</div>
          <span class="chain-arrow">➔</span>
          <div class="chain-step"><span class="t-purple">④ 结构背离与跨境证伪</span><br/>暴涨赎回排雷 × 港美溢价差校准</div>
          <span class="chain-arrow">➔</span>
          <div class="chain-step"><span class="t-blue">🎯 最终核心判断</span><br/>总仓位 + 宽基配比 + 取消条件</div>
        </div>
        <div class="legend-grid">
          <div class="card-red">
            <div class="t-red">🔴 红色（A股语义：净申购锁仓 / 多头强共振）</div>
            <p style="margin-top:6px;">遵循国内看盘习惯，红色代表<strong>一级市场真金净申购、高确信护盘共振或量价同向主升</strong>（但若分位≥85%高拥挤则转入止盈预警）。</p>
          </div>
          <div class="card-green">
            <div class="t-green">🟢 绿色（低位安全垫 / 一级净赎回流出）</div>
            <p style="margin-top:6px;">在估值分位中代表<strong>≤25%低位高赔率安全垫</strong>；在资金流向数值中代表<strong>一级市场份额净赎回（筹码派发）</strong>。</p>
          </div>
          <div class="card-amber">
            <div class="t-amber">🟡 琥珀色（量价×申赎背离警告 / 待确权脉冲）</div>
            <p style="margin-top:6px;">专门标记<strong>“二级市场暴涨、但一级市场净赎回”的诱多陷阱</strong>，或盘中触发尾盘脉冲尚待晚间份额确权的状态。</p>
          </div>
        </div>
      </section>

      <!-- 估值位置与"底"的通用说法（修订版：去掉夸大表述） -->
      <section id="sec-bottom" class="section-card">
        <div class="section-header">
          <div class="section-eyebrow">Section 02 · Valuation Anchors & What "Bottom" Means</div>
          <h2 class="section-title">二、 “底”到底指什么？本系统用的几把尺子（含局限）</h2>
        </div>
        <h3>1. 市场通用说法：政策底 ➔ 市场底 ➔ 经济底</h3>
        <p>A股常见的说法是“<strong>政策底</strong>（官方开始明确托底）→ <strong>市场底</strong>（股价真正止跌）→ <strong>经济底</strong>（基本面企稳）”。<strong>“资金底”不是通用术语</strong>，本站不再使用这个词，而是直接写“ETF有没有净流入”这个可核对的事实。</p>
        <h3>2. 本系统用到的尺子，以及各自能说明什么、不能说明什么</h3>
        <div class="table-wrap"><table>
          <thead><tr><th>尺子</th><th>怎么算</th><th>能说明</th><th>不能说明 / 局限</th></tr></thead>
          <tbody>
            <tr><td><strong>价格分位</strong></td><td>今天收盘价在过去约250个交易日里排第几</td><td>现在在一年里是高位还是低位</td><td>只看自身一年，不代表便宜；行情单边时分位会长期很低或很高</td></tr>
            <tr><td><strong>沪深总市值 ÷ M2</strong></td><td>上证指数+深证成指总市值 ÷ 央行M2（月度，取最近一期）</td><td>股市相对货币总量大不大；2015年8月≈0.278、2022年4月≈0.255，2019年1月≈0.226、2024年≈0.22</td><td><strong>不是“越过0.28就见底”</strong>：2019、2024年更低；本口径是近似全A，和别家的数字可能不同；M2是月度数据，当月会滞后</td></tr>
            <tr><td><strong>ERP（股债性价比）</strong></td><td>沪深300：1÷PE − 10年期国债收益率</td><td>买股票相对买国债划不划算</td><td>PE会随盈利波动；“多少算高”没有通用标准，本站只给分位，不设买卖线</td></tr>
            <tr><td><strong>两融余额分位</strong></td><td>沪深融资融券余额在近250个交易日的位置，并附“占沪深总市值比”</td><td>借钱炒股的人相比过去一年多不多（是否去杠杆）</td><td><strong>近1年分位0%只代表比过去一年低，不代表10年零杠杆</strong>；两融数据晚行情1天公布，且需结合 Tab 2 走势图与每日流水看</td></tr>
            <tr><td><strong>ETF净申购与同行核验</strong></td><td>基金份额变化 × 净值（交易所公布），行业赛道汇总2–3家头部基金公司</td><td>资金整体是净流入还是净流出，以及同赛道多家是否一致</td><td><strong>是所有买家合计，分不清谁是国家队</strong>；单只小体量ETF易受偶然申赎干扰，所以必须同时看总规模、占规模%及同行对照</td></tr>
            <tr><td><strong>MACD</strong></td><td>12/26日均线差与9日平滑</td><td>近期涨跌动能方向</td><td>滞后指标，单日翻红不等于趋势反转</td></tr>
          </tbody>
        </table></div>
        <p><strong>怎么把它们串起来用：</strong>先用价格分位、市值/M2、ERP、两融回答“<strong>现在贵不贵、拥不拥挤</strong>”；再用ETF净申购回答“<strong>有没有新钱进来</strong>”；最后用核验表排除“大涨但有人赎回”“尾盘放量但没有新钱”这两类假信号。前两步给方向，第三步防被骗。</p>
      </section>

      <!-- 原第二章顺延 -->
      <section id="sec-ap" class="section-card">
        <div class="section-header">
          <div class="section-eyebrow">Section 02 · Primary vs Secondary Market Micro-Mechanics</div>
          <h2 class="section-title">二、 为什么单看成交额会频繁受骗？ETF 一二级市场申赎微观原理</h2>
        </div>
        <p>普通股票的总股本在日内是固定的，无论成交额放多大，每一笔买单都对应一笔卖单（纯二级换手）。<strong>唯独 ETF 拥有“二级市场场内交易”与“一级市场申购赎回”双轨机制，这是我们能够精准识别国家队与机构底牌的制度根基：</strong></p>

        <h3>1. 国家队/大机构真护盘的完整传导链（量价申赎正共振 Q1 / Q2）</h3>
        <div class="chain-flow">
          <div class="chain-step">国家队在场内大笔扫货买 ETF</div>
          <span class="chain-arrow">➔</span>
          <div class="chain-step">ETF 市价高于实时净值 (<code>Price &gt; IOPV</code> 产生正溢价)</div>
          <span class="chain-arrow">➔</span>
          <div class="chain-step">做市商(AP)在场内买入一篮子成分股，向基金公司<strong>一级申购</strong>新 ETF 份额抛给买盘</div>
          <span class="chain-arrow">➔</span>
          <div class="chain-step"><span class="t-red">盘后交易所总份额净增加 (ΔShare &gt; 0)</span>，真金白银流入成分股！</div>
        </div>

        <h3>2. 游资情绪逼空、机构趁机派发的诱多链（大涨赎回背离陷阱 Q3）</h3>
        <div class="chain-flow">
          <div class="chain-step">题材大热，散户/游资在场内追涨某行业 ETF (+10%~+20%)</div>
          <span class="chain-arrow">➔</span>
          <div class="chain-step">原持有 ETF 的大机构或套利盘趁高价在场内卖出，或提交<strong>一级市场赎回</strong>换回股票变现</div>
          <span class="chain-arrow">➔</span>
          <div class="chain-step"><span class="t-amber">K线暴涨放巨量，但盘后交易所总份额反而大幅缩水 (ΔShare &lt; 0)</span></div>
          <span class="chain-arrow">➔</span>
          <div class="chain-step">次日情绪退潮极易高开低走闷杀追高盘！</div>
        </div>
      </section>

      <!-- 第三章 -->
      <section id="sec-dict" class="section-card">
        <div class="section-header">
          <div class="section-eyebrow">Section 03 · First-Hand Data Dictionary & Percentile Definitions</div>
          <h2 class="section-title">三、 全量一手指标字典：数据含义、计算口径与百分位窗口全表</h2>
        </div>
        <p>看板上每一个指标与百分位都严格限定统计窗口，绝不混用不同长度样本：</p>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>指标名称</th>
                <th>一手数据源与更新时刻</th>
                <th>精确计算公式与百分位窗口</th>
                <th>实战经济含义与临界阈值</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>估算一级净申购</strong><br/><code>est_net_inflow_yi</code></td>
                <td>上交所/深交所每日基金规模表（T日 20:00 后完备）</td>
                <td><code>(今日总份额 - 昨日总份额) × 当日单位净值NAV</code>（单位：亿元）。同步汇总近 5 日、近 20 日滚动净申购。</td>
                <td><strong>全场最核心确权指标。</strong>核心宽基合计单日 <code>≥ +100亿</code> 为强力托底确认；<code>≥ +30亿</code> 为温和增持；<code>≤ -30亿</code> 为集中赎回兑现警示。</td>
              </tr>
              <tr>
                <td><strong>收盘价近1年分位</strong><br/><code>price_percentile</code></td>
                <td>交易所日线行情（滚动回看近 <strong>250 个交易日 ≈ 1个完整自然年</strong>）</td>
                <td>过去 250 个交易日中，收盘价低于或等于今日收盘价的天数占比（0% ~ 100%）。核心宽基均分位取 10 只宽基均值。</td>
                <td>衡量指数估值与价格赔率位置：<code>≤ 25%</code> 为底部安全垫（护盘信号胜率赔率双高）；<code>≥ 85%</code> 为高位拥挤区（防机构顺势让渡筹码）。</td>
              </tr>
              <tr>
                <td><strong>成交额近1年分位 &amp; 20日量比</strong><br/><code>amount_percentile</code> / <code>volume_ratio</code></td>
                <td>交易所日线成交额（1Y分位回看 <strong>250 交易日</strong>；量比回看 <strong>前 20 交易日</strong>）</td>
                <td>• 1Y成交分位：今日成交额在过去250日的排名百分位<br/>• 20日量比：<code>今日成交额 ÷ 前20日均成交额</code></td>
                <td>量比反映短期突发异动（<code>≥ 1.8x</code> 显著放量，<code>≥ 3.0x</code> 巨量）；1Y成交分位反映全年维度交投热度（低价位+高成交分位+正申购 = 恐慌盘被大资金全盘承接）。</td>
              </tr>
              <tr>
                <td><strong>沪深两融近1年分位 &amp; 20日乖离</strong><br/><code>margin_percentile_1y</code> / <code>vs_ma20_pct</code></td>
                <td>沪深交易所融资融券每日汇总（T+1日早间公布 T 日余额，回看 <strong>250 交易日</strong>）</td>
                <td>• 两融余额 = 沪市融资融券 + 深市融资融券（亿元）<br/>• 1Y分位：在近250个交易日中的百分位<br/>• 20日乖离：<code>(最新两融 - 前20日均值) / 前20日均值</code></td>
                <td>衡量全市场散户与游资杠杆拥挤度。当两融较 20 日均线 <code>&lt; 0%</code> 且价格处低分位时代表去杠杆出清；当宽基价格分位 <code>≥ 85%</code> 且两融较20日均飙升 <code>≥ +3%</code> 时触发<strong>高位高杠杆逃顶闸门</strong>。</td>
              </tr>
              <tr>
                <td><strong>尾盘 30 分钟占比 &amp; 尾盘量比</strong><br/><code>tail_share_pct</code> / <code>tail_volume_ratio</code></td>
                <td>14:30 与 14:55 实时行情快照 / 5日分钟K线回填</td>
                <td>• 尾盘成交 = <code>14:55累计成交额 - 14:30累计成交额</code><br/>• 尾盘占比 = <code>尾盘成交 ÷ 全天成交额</code><br/>• 尾盘量比 = <code>今日尾盘成交 ÷ 历史同窗口均量</code></td>
                <td>正常交易日最后30分钟成交占比约 10%~16%。若 <code>尾盘占比 ≥ 28%</code> 或 <code>尾盘量比 ≥ 2.2x</code> 触发 ⚡ 尾盘脉冲；<strong>必须结合晚间份额是否净增区分“真扫货”与“套利日内平仓”</strong>。</td>
              </tr>
              <tr>
                <td><strong>二级市场折溢价率</strong><br/><code>premium_pct</code></td>
                <td>盘中东财实时 IOPV（基金份额参考净值）/ 盘后官方单位净值 NAV</td>
                <td><code>(二级市场市价 - 参考净值IOPV或NAV) / 参考净值 × 100%</code>。跨境 QDII 同步计算近 10 日均溢价作锚。</td>
                <td>境内宽基正溢价 <code>≥ +0.15%</code> 代表场内买盘急迫主动扫货；跨境美股 QDII 若溢价 <code>≥ +10%</code> 须对比近10日均值与港股ETF溢价，鉴别外汇额度封顶死溢价。</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- 第四章 -->
      <section id="sec-formula" class="section-card">
        <div class="section-header">
          <div class="section-eyebrow">Section 04 · Quantitative Scoring & Split Anomaly Guard</div>
          <h2 class="section-title">四、 核心宽基三因子定量打分模型与份额折算过滤算法</h2>
        </div>
        <div class="formula-box">
          <div class="formula-title">宽基护盘综合分（0 ~ 100 分）计算公式</div>
          综合分 Score = 0.35 × 量能异动分(Volume) + 0.45 × 一级份额申赎分(Share) + 0.20 × 盘口方向与尾盘脉冲分(Direction)<br/>
          • 等级划分：Score ≥ 70 分 ➔ 【高确信护盘】 ｜ 45 ≤ Score &lt; 70 分 ➔ 【中等关注】 ｜ Score &lt; 45 分 ➔ 【常规波动】<br/>
          • 盘中降级自适应：14:55 盘中尚未公布当日份额时，自动按 Volume(64%) + Direction(36%) 归一化先行预警，20:30 盘后份额到位后重算确权。
        </div>

        <h3>关键防坑机制：ETF 份额拆分/合并/除权假暴增自动剔除算法</h3>
        <p>实盘中，当某只 ETF 实施“1拆2”或“1拆3”份额折算时，次日总份额会突然暴增 <code>+100% ~ +200%</code>，若直接乘以净值会产生数百亿“假净申购”污染全市场结论。系统内置三重硬过滤条件，满足任一即自动标记为<strong>拆分异常并从净申购汇总中剔除</strong>：</p>
        <ul>
          <li><strong>净值跳变检验</strong>：相邻两日单位净值变动超过 <code>35%</code> 且份额同向反比例剧变（100% 精准捕获拆分与合并）；</li>
          <li><strong>低量巨幅跳变检验</strong>：单日份额变动绝对值 <code>≥ 25%</code>，但二级市场 20 日量比却 <code>&lt; 3.0x</code>（真申购百亿必然伴随场内巨量交投）；</li>
          <li><strong>物理上限检验</strong>：估算单日净申赎绝对规模超过当日二级市场全天成交额的 <code>3.5 倍</code> 且超过 10 亿元。</li>
        </ul>
      </section>

      <!-- 第五章 -->
      <section id="sec-huijin" class="section-card">
        <div class="section-header">
          <div class="section-eyebrow">Section 05 · Huijin Dual-Account Architecture & Chip Lifecycle</div>
          <h2 class="section-title">五、 国家队“汇金双账户分工”与三频筹码生命周期规律</h2>
        </div>
        <p>通过全量解析 10 只核心宽基官方年报 PDF《期末上市基金前十名持有人》与半年报《持有人结构》，可以清晰穿透国家队内部两个核心主体的明确分工：</p>
        <div class="signal-grid">
          <div class="card-blue">
            <h4 class="t-blue">🏛️ 中央汇金投资有限责任公司（战略压舱底仓）</h4>
            <p style="margin-top:8px;">在华泰柏瑞300、易方达300、华夏300、嘉实300、华夏上证50、南方500、南方1000、华夏1000、易方达创业板等 9 只核心宽基上，<strong>2024 年底至 2025 年底持有份额精确到个位数 0 变动</strong>。定位为长期不动如山的“压舱定海神针”。</p>
          </div>
          <div class="card-red">
            <h4 class="t-red">⚡ 中央汇金资产管理有限责任公司（救市机动主力）</h4>
            <p style="margin-top:8px;">配合旗下单一资管计划，承担<strong>逆周期波段稳定器</strong>职能：在市场非理性急跌、价格分位跌破 25% 时全线大举申购增持；而在市场情绪修复、估值与杠杆回到高位后（如 2026H1 中报所示），顺势赎回让渡流动性，为下一次护盘腾挪弹药。</p>
          </div>
        </div>
        <p style="margin-top:16px;"><strong>定期报告披露日历与制度变化提醒：</strong>① <strong>年报（每年 3 月底披露上年底 1231）</strong>必含完整前十名持有人名单；② <strong>中报（每年 8 月底披露 0630）</strong>自 2026 年起新模板已取消前十名列表，仅披露“机构/个人持有占比”及“单一持有 ≥20% 持有人附注”；③ <strong>一季报/三季报</strong>仅披露前十大重仓股，不披露 ETF 持有人结构，因此日常跟踪必须依靠<strong>交易所每日份额确权</strong>。</p>
      </section>

      <!-- 第六章 -->
      <section id="sec-qdii" class="section-card">
        <div class="section-header">
          <div class="section-eyebrow">Section 06 · Cross-Border QDII Calibration & Margin Resonance</div>
          <h2 class="section-title">六、 跨境 QDII 死溢价证伪法则与两融共振风控</h2>
        </div>
        <ul>
          <li><strong>为什么不能看到纳指 ETF 溢价 +20% 就恐慌认为 A 股资金外逃？</strong><br/>
            境内美股 ETF 受制于基金公司获批的外汇局 QDII 总额度。当外汇额度用尽暂停一级市场申购后，上文第二章所述的“AP 一级申购平抑溢价”通道被物理切断，场内少量存量筹码很容易维持 <code>+15% ~ +22%</code> 的常驻死溢价。<strong>科学证伪法：</strong>同时看①该美股 ETF 今日溢价较自身近 10 日均溢价是否跳升（若偏离仅 ±1pct 说明无新增抢筹）；②看外汇/港股通额度充裕的<strong>港股恒生科技 ETF（513180）</strong>是否同步高溢价（若恒科折价 <code>-0.5%</code>，即 100% 证伪国内资金恐慌外流！）。</li>
          <li><strong>为什么严禁在二级市场买溢价 ≥10% 的美股 QDII？</strong><br/>
            高溢价买入意味着先垫付 15%~20% 的纯情绪税；一旦外汇局新批额度恢复申购，或外盘出现常规回调，场内价格会遭遇“净值下跌 + 溢价瞬间抹平”双杀。</li>
        </ul>
      </section>

      <!-- 第七章 -->
      <section id="sec-traps" class="section-card">
        <div class="section-header">
          <div class="section-eyebrow">Section 07 · Anti-Misjudgment Playbook & Automation Schedule</div>
          <h2 class="section-title">七、 实战高频误判纠偏手册与自动更新时刻表</h2>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>盘面现象</th><th>错误直觉判断</th><th>一手数据核验方法</th><th>标准应对纪律</th></tr>
            </thead>
            <tbody>
              <tr>
                <td>行业/科创 ETF 暴涨 +10% 以上</td>
                <td>主线确立，次日开盘满仓追进</td>
                <td>查盘后净申购：若为负值（右下 Q3 象限），属散户抢筹、机构顺势赎回派发</td>
                <td><strong>严禁追高</strong>，等回调至5/10日线且份额重回净申购再买</td>
              </tr>
              <tr>
                <td>14:30 后某宽基尾盘突然放量</td>
                <td>必是国家队进场，收盘前无脑抢</td>
                <td>次日/当晚 20:30 核对份额：若尾盘放量但全天净赎回，实为套利盘尾盘平仓</td>
                <td>尾盘放量只当线索；晚上看到<strong>当天份额增加</strong>才算有新钱，份额减少则不算</td>
              </tr>
              <tr>
                <td>某 ETF 次日份额突然暴增 +100%</td>
                <td>国家队单日狂买几百亿</td>
                <td>核对单位净值是否同步减半且量比极低（基金份额折算/拆分）</td>
                <td>系统已自动识别并剔除拆分异常，切勿被未经清洗软件误导</td>
              </tr>
              <tr>
                <td>只买沪深300，忽略500/1000</td>
                <td>国家队只买大盘蓝筹权重</td>
                <td>对比分指数净申购：多轮底部反弹中，中证500与中证1000净申购规模常超越300</td>
                <td>当 <code>500+1000 净申购 &gt; 300+50</code> 时，进攻仓位优先配 500/1000 获取更高弹性</td>
              </tr>
              <tr>
                <td>指数涨到1年 85%+ 分位仍满仓死守</td>
                <td>汇金拿了几千亿不会卖</td>
                <td>复盘 2026H1 中报：汇金投资底仓不动，但汇金资管与险资在高位大幅减持宽基</td>
                <td>当宽基 1Y 分位 <code>≥ 85%</code> 且两融较20日均 <code>≥ +3%</code> 时果断分批止盈</td>
              </tr>
              <tr>
                <td>纳指 ETF 溢价 +21%</td>
                <td>A股要崩、赶紧买纳指避险</td>
                <td>对照 10 日均溢价与港股恒科折溢价，识别 QDII 外汇额度锁死</td>
                <td>不恐慌看空 A 股，更绝不接盘 +10% 以上高溢价 QDII</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p><strong>云端自动化时刻表（GitHub Actions）：</strong>每个交易日 <code>14:56 CST</code> 自动抓取盘中实时行情+IOPV与尾盘脉冲；<code>20:30 CST</code> 自动拉取盘后最新份额、沪深两融及季报（每周一巡检年报/中报 PDF），达到阈值自动推送飞书并同步更新网页看板。</p>
      </section>
    </main>
  </div>
</body>
</html>
"""


def render_guide_html() -> str:
    return GUIDE_HTML
