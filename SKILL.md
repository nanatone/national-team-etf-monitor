---
name: national-team-etf-monitor
description: 国家队 ETF 三合一实战监测 Skill v3.2（三因子护盘 + 尾盘30分钟脉冲及5日分钟回填 + 核心研判与四大论据 + 两融风控专区 + 行业/跨境历史对比 + ETF机构持有人结构与季报持仓 + 自动刷新网页与静默告警），适配 Tushare MCP 与多通道直连。
---

# 国家队 ETF 实战监测 Skill（v3.2）

## 触发场景
- “跑一下今天国家队 ETF 监控”
- “盘中 14:55 看看核心宽基有没有尾盘脉冲护盘”
- “复盘今天宽基 5 日净申购趋势、风格切换和汇金季报/中报持仓”

## 标准执行步骤
1. 从 `src/config.py` 读取 `ALL_ETF_POOL`（10 宽基 + 8 行业 + 4 跨境）。
2. **若已挂载 Tushare MCP**：拉取 `fund_daily`、`etf_share_size`（降级则 `fund_share` + `fund_nav`）、`margin`；盘中在 `14:30`/`14:55` 拉取 `rt_etf_k` / `rt_etf_sz_iopv` 写入 `intraday_snapshots`；季报/中报按需写入 `holdings`。按 `schemas/mcp_payload.example.json` 保存至 `data/mcp_input_<YYYYMMDD>.json`，执行：
   `python scripts/run_monitor.py --mode mcp-import --input data/mcp_input_<YYYYMMDD>.json --date <YYYYMMDD> --notify`
3. **直连多通道（Tushare + 东财/腾讯免费降级）**：
   - 盘中切片：`python scripts/run_monitor.py --mode sdk-intraday --date <YYYYMMDD> --notify`
   - 盘后确权（含 5 日尾盘切片回填与 22 只 ETF 持有人结构）：`python scripts/run_monitor.py --mode sdk-eod --date <YYYYMMDD> --lookback 45 --with-intraday --notify`
4. 读取并汇报 `reports/report_<YYYYMMDD>.md` 的核心结论，或打开 `docs/index.html` / `--mode serve` 看板查看 5 大专区。
