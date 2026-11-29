# 国家队 ETF 三合一资金监测系统（v3.2 实战全自动版）

专为 **Codex / Antigravity + Tushare + 免费东财/腾讯多通道** 打造的零第三方依赖本地化与 GitHub Pages 监测系统（纯 Python 3.9+ 标准库），完整融合 `etf-three-factor`、`etf-quant-dao`、`kitaki_quant_monitor` 与 `Resonance` 核心方法论，并具备以下能力：

1. **尾盘 30 分钟脉冲切片（含 5 日历史回填）**：支持 `14:30` 与 `14:55` 盘中抓拍（Tushare RT 无权限时自动降级至**东财实时+IOPV**与腾讯行情），并可通过 `--mode backfill-intraday` 或 `--with-intraday` 从腾讯分钟接口免费回填近 5 日尾盘切片。
2. **核心研判与四大论据专区 + 10 日分指数迁移矩阵**：自动生成实战研判总纲、顺势/避坑/离场三步纪律、近 10 日沪深300/上证50/500/1000/创业板/科创50 净申购流向矩阵。
3. **统一份额拆分/除权异常防呆**：宽基打分、5 日趋势与行业资金分化共用同一异常规则，同时识别真机构大额申购。
4. **全市场两融余额专区 + 1 年位置分位雷达**：支持近 35 日沪深两融余额趋势（Tushare `margin` + 东财两融兜底）与 1 年价格分位风控闸门。
5. **国家队底牌双通道**：支持 22 只监控 ETF 的官方半年度/年度**机构 vs 个人持有人结构**（东财公开接口）+ 核心权重股 `top10_holders` 汇金/社保/证金季报比对。
6. **自动刷新静态网页（支持 GitHub Pages）& 本地定时任务**：每次运行自动导出 `docs/index.html` + `docs/data/dashboard_data.json`（每 60 秒自动刷新），配套 `.github/workflows/daily_etf_monitor.yml` 与 `scripts/setup_windows_tasks.ps1`。
7. **静默告警推送（含同日防重）**：内置飞书（支持加签）、企业微信 Webhook 及 SMTP 邮件推送，仅在触发阈值时通知。

## 快速上手

```powershell
# 1. 运行自动化测试
python -m unittest discover -s tests -v

# 2. 运行实盘盘后更新 + 5日尾盘切片回填 + 持仓与静态网页导出
python scripts/run_monitor.py --mode sdk-eod --lookback 45 --with-intraday --with-holdings --dry-run-notify

# 3. 盘中抓拍尾盘切片（无 Tushare RT 权限时自动切换东财实时+IOPV）
python scripts/run_monitor.py --mode sdk-intraday --snapshot-time 14:55 --notify

# 4. 启动本地交互式 Web 看板（http://127.0.0.1:8765）
python scripts/run_monitor.py --mode serve --port 8765

# 5. 一键注册 Windows 工作日定时任务（14:30 / 14:55 / 20:00）
powershell -ExecutionPolicy Bypass -File scripts/setup_windows_tasks.ps1
```
