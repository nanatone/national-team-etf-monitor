# AGENTS.md — Codex / Antigravity v3.2 实战协作指南

本项目是**国家队 ETF 三合一实战监测系统 v3.2**，零第三方依赖（Python 3.9+ 标准库），专为 **Codex / Antigravity + Tushare + 东财/腾讯免费多通道** 打造，完整覆盖：三因子护盘、尾盘 30 分钟脉冲切片（含 5 日分钟级回填）、核心研判与四大论据、10 日分指数资金迁移矩阵、全市场两融余额与 1 年位置分位雷达、行业/跨境风格切换（含 10 日历史溢价对照）、ETF 机构/个人持有人结构 + 季报汇金/社保/证金持仓比对、自动刷新静态网页（`docs/index.html`）与同日防重静默告警推送。

## 模式一：Tushare MCP 协作流程（当用户让你“跑今天的国家队 ETF 监控”时）

1. **读取三大监控池**（`src/config.py`）：
   - `CORE_ETF_POOL`（10 只核心宽基 ETF）
   - `SECTOR_ETF_POOL`（8 只行业/主题 ETF）
   - `CROSS_BORDER_ETF_POOL`（4 只跨境 ETF）
2. **调用已挂载的 Tushare MCP 拉取一手数据**：
   - **日线行情**：调用 `fund_daily` 拉取上述 22 只 ETF 历史日线（首次冷启动建议拉取 **365 个自然日**约 250 个交易日以计算 1 年价格分位；日常增量拉近 5–10 日即可，`amount` 单位为**千元**）。
   - **一级市场份额与净值**：优先调用 `etf_share_size`（返回 `total_share` 万份、`total_size` 万元、`nav` 元）；若不可用则降级调用 `fund_share`（`fd_share` 万份）+ `fund_nav`（`unit_nav` 元，确保溢价率与跨境温度计有效）。
   - **两融余额（风控闸门）**：调用 `margin` 拉取近 25 个交易日沪深两融数据（支持直接写原始 `rzrqye` 元，导入器会自动按日汇总并换算为 `rzrqye_yi` 亿元）。
   - **尾盘 30 分钟切片（盘中盯盘）**：在 `14:30`（必须 `≤14:35`）和 `14:55` 分别调用 `rt_etf_k`（ETF 实时日线）及 `rt_etf_sz_iopv`（深市实时 IOPV），写入 `intraday_snapshots`（盘中即使尚未拉取当日 `fund_daily`，系统也会自动由实时快照合成当日行情并降级权重打分）。
   - **季报/中报持仓（定期核对底牌）**：
     - **A 股核心权重股底牌**：调用 `top10_holders` / `top10_floatholders`（如 `BENCHMARK_HOLDINGS_STOCKS`），写入 `holdings`。
     - **ETF 基金自身前十大持有人**：Tushare 标准 API 暂无独立 ETF 持有人结构表，需从中报/年报披露或外部基金持有人数据源提取后按 `schemas/mcp_payload.example.json` 的 `holdings` 格式导入。
3. **落盘 JSON 并运行分析**：
   - 写入 `data/mcp_input_<YYYYMMDD>.json`（导入器自动兼容 `total_share` / `unit_nav` / `trade_time` / 原始 `margin` 元单位）。
   - 执行：
     ```bash
     uv run python scripts/run_monitor.py --mode mcp-import --input data/mcp_input_<YYYYMMDD>.json --date <YYYYMMDD> --notify
     ```
     （仅预览告警内容可改用 `--dry-run-notify`）

## 模式二：零依赖直连 Tushare Pro（适合定时任务 / 无人值守）

在项目根目录创建 `.env`（参考 `.env.example`）填入 `TUSHARE_TOKEN` 后即可直接运行，无需安装 `tushare` 或 `pandas`：

```bash
# 1. 盘中 14:30 与 14:55 各跑一次抓尾盘脉冲切片（Tushare RT 无权限时自动切换东财实时+IOPV / 腾讯）
python scripts/run_monitor.py --mode sdk-intraday --date <YYYYMMDD> --snapshot-time 14:30
python scripts/run_monitor.py --mode sdk-intraday --date <YYYYMMDD> --snapshot-time 14:55 --notify

# 2. 盘后 / 次日盘前跑 EOD 份额确权 + 近5日尾盘切片回填 + 静态网页导出
python scripts/run_monitor.py --mode sdk-eod --date <YYYYMMDD> --lookback 45 --with-intraday --notify

# 3. 季报窗口期顺带更新标杆权重股国家队持仓
python scripts/run_monitor.py --mode sdk-eod --date <YYYYMMDD> --lookback 45 --with-holdings --with-intraday
```

## 离线自检命令
```bash
uv run python -m unittest discover -s tests -v
uv run python scripts/run_monitor.py --mode demo --date 20261127 --dry-run-notify
uv run python scripts/run_monitor.py --mode serve --port 8765
```
