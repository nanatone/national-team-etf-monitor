#!/usr/bin/env python3
"""CLI entry point for the v3.1 Production National Team ETF Monitor."""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import CORE_ETF_POOL, DEFAULT_DB_PATH, DEFAULT_LOOKBACK_DAYS, DOCS_DIR, REPORTS_DIR
from src.dashboard_server import build_full_snapshot, export_static_site, start_dashboard_server
from src.data_provider import (
    fetch_etf_holder_structure,
    fetch_from_tushare_sdk,
    fetch_intraday_from_tushare_sdk,
    fetch_recent_intraday_from_tencent,
    generate_demo_dataset,
    load_from_mcp_json,
)
from src.env_loader import load_dotenv
from src.notifier import dispatch_alerts
from src.reporter import write_reports
from src.storage import ETFStorage


def main() -> int:
    parser = argparse.ArgumentParser(
        description="国家队 ETF 三合一监测系统 v3.1（含尾盘切片、5日趋势、拆分过滤、两融风控、零依赖Tushare直连与静默告警）"
    )
    parser.add_argument(
        "--mode",
        choices=["mcp-import", "sdk-eod", "sdk-intraday", "backfill-intraday", "sync-etf-pdf", "export-web", "demo", "serve", "stats"],
        default="mcp-import",
        help="运行模式: mcp-import / sdk-eod / sdk-intraday / backfill-intraday / sync-etf-pdf / export-web / demo / serve / stats",
    )
    parser.add_argument("--input", type=Path, help="mcp-import 模式下输入的 JSON 文件路径")
    parser.add_argument("--date", type=str, default=datetime.now().strftime("%Y%m%d"), help="目标交易日 YYYYMMDD")
    parser.add_argument("--lookback", type=int, default=DEFAULT_LOOKBACK_DAYS, help=f"sdk-eod 历史回看自然日（默认 {DEFAULT_LOOKBACK_DAYS}）")
    parser.add_argument("--with-holdings", action="store_true", help="sdk-eod 模式下额外拉取标杆权重股 top10_holders 国家队季报持仓")
    parser.add_argument("--with-intraday", action="store_true", help="sdk-eod 模式下同时回填近 5 日 14:30/14:55 尾盘快照")
    parser.add_argument("--with-etf-pdf", action="store_true", help="sdk-eod 模式下额外解析 10 只核心宽基 ETF 官方年报/中报 PDF 前十名持有人（需 pypdf）")
    parser.add_argument("--snapshot-time", type=str, default=None, help="sdk-intraday 模式下自定义快照时间 HH:MM（默认当前时刻）")
    parser.add_argument("--env-file", type=Path, default=PROJECT_ROOT / ".env", help="环境变量配置文件路径（默认项目根目录 .env）")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH, help=f"SQLite 路径（默认 {DEFAULT_DB_PATH}）")
    parser.add_argument("--out", type=Path, default=REPORTS_DIR, help=f"报告目录（默认 {REPORTS_DIR}）")
    parser.add_argument("--docs-dir", type=Path, default=DOCS_DIR, help=f"静态网页输出目录（默认 {DOCS_DIR}）")
    parser.add_argument("--no-export-web", action="store_true", help="跳过自动导出静态网页 docs/index.html + data/dashboard_data.json")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="serve 模式监听地址")
    parser.add_argument("--port", type=int, default=8765, help="serve 模式监听端口")
    parser.add_argument("--notify", action="store_true", help="启用静默告警推送（仅触发阈值时发飞书/企微/邮件，自动同日去重）")
    parser.add_argument("--force-notify", action="store_true", help="强制推送测试消息（忽略静默阈值与同日去重）")
    parser.add_argument("--dry-run-notify", action="store_true", help="仅预览告警内容，不发外部网络请求")
    args = parser.parse_args()

    load_dotenv(args.env_file)
    storage = ETFStorage(args.db)

    if args.mode == "stats":
        print(json.dumps(storage.get_stats(), ensure_ascii=False, indent=2))
        return 0

    if args.mode == "serve":
        start_dashboard_server(args.db, host=args.host, port=args.port)
        return 0

    if args.mode == "export-web":
        web_out = export_static_site(storage, docs_dir=args.docs_dir)
        print(json.dumps({"status": "ok", "mode": "export-web", "web": {k: str(v) for k, v in web_out.items()}}, ensure_ascii=False, indent=2))
        return 0

    target_date = args.date.replace("-", "")

    if args.mode == "demo":
        bundle = generate_demo_dataset(target_date)
    elif args.mode == "mcp-import":
        if not args.input or not args.input.exists():
            print("错误：mcp-import 模式必须通过 --input 指定有效的 JSON 文件路径。", file=sys.stderr)
            return 2
        bundle = load_from_mcp_json(args.input)
    elif args.mode == "sdk-eod":
        stats_now = storage.get_stats()
        need_full_macro = stats_now.get("macro_anchor_rows", 0) < 1000
        need_struct = stats_now.get("etf_structure_rows", 0) < 40 or args.with_holdings
        bundle = fetch_from_tushare_sdk(
            target_date,
            lookback_days=args.lookback,
            include_holdings=args.with_holdings,
            include_etf_structure=need_struct,
            include_intraday_backfill=args.with_intraday,
            include_etf_pdf=args.with_etf_pdf,
            full_macro_history=need_full_macro,
            storage=storage,
        )
    elif args.mode == "sdk-intraday":
        bundle = fetch_intraday_from_tushare_sdk(
            target_date,
            snapshot_time=args.snapshot_time,
        )
    elif args.mode == "backfill-intraday":
        snaps, warns = fetch_recent_intraday_from_tencent()
        structs, st_warns = fetch_etf_holder_structure()
        bundle = {
            "backend": "tencent-minute-backfill",
            "daily": [],
            "shares": [],
            "intraday_snapshots": snaps,
            "margin": [],
            "holdings": [],
            "etf_holder_structure": structs,
            "etf_top10_holdings": [],
            "warnings": warns + st_warns,
        }
    elif args.mode == "sync-etf-pdf":
        from src.pdf_holdings import fetch_etf_top10_holdings_from_pdfs
        latest_px = {}
        for inst in CORE_ETF_POOL:
            hist = storage.get_daily_history(inst.ts_code, target_date, limit=1)
            if hist and hist[-1].get("close"):
                latest_px[inst.ts_code] = float(hist[-1]["close"])
        pdf_rows, pdf_warns = fetch_etf_top10_holdings_from_pdfs(latest_prices=latest_px)
        bundle = {
            "backend": "eastmoney-pdf-top10",
            "daily": [],
            "shares": [],
            "intraday_snapshots": [],
            "margin": [],
            "holdings": [],
            "etf_holder_structure": [],
            "etf_top10_holdings": pdf_rows,
            "warnings": pdf_warns,
        }
    else:
        return 2

    with storage.batch_session():
        ingested = {
            "daily_rows": storage.upsert_daily_rows(bundle.get("daily", [])),
            "share_rows": storage.upsert_share_rows(bundle.get("shares", [])),
            "intraday_snapshot_rows": storage.upsert_intraday_snapshots(bundle.get("intraday_snapshots", [])),
            "margin_rows": storage.upsert_margin_rows(bundle.get("margin", [])),
            "holding_rows": storage.upsert_holding_rows(bundle.get("holdings", [])),
            "etf_structure_rows": storage.upsert_etf_holder_structure(bundle.get("etf_holder_structure", [])),
            "etf_top10_rows": storage.upsert_etf_top10_holdings(bundle.get("etf_top10_holdings", [])),
            "macro_anchor_rows": storage.upsert_macro_anchors(bundle.get("macro_anchors", [])),
            "policy_signal_rows": storage.upsert_policy_signals(bundle.get("policy_signals", [])),
        }

        eval_date = target_date
        latest = storage.get_latest_trade_date()
        if latest and eval_date > latest:
            eval_date = latest

        snapshot = build_full_snapshot(storage, eval_date, persist=True)
        outputs = write_reports(snapshot, args.out)
        web_outputs = None
        if not args.no_export_web:
            web_outputs = export_static_site(storage, docs_dir=args.docs_dir)

    alert_result = None
    if args.notify or args.force_notify or args.dry_run_notify:
        alert_result = dispatch_alerts(
            snapshot,
            force=args.force_notify,
            dry_run=args.dry_run_notify,
            storage=storage,
        )

    print(
        json.dumps(
            {
                "status": "ok",
                "mode": args.mode,
                "backend": bundle.get("backend"),
                "ingested": ingested,
                "warnings": bundle.get("warnings", []),
                "trade_date": snapshot["trade_date"],
                "broad_verdict": snapshot["broad"]["market_verdict"],
                "weighted_avg_score": snapshot["broad"]["weighted_avg_score"],
                "trend_5d": {
                    "cum_net_inflow_yi": snapshot["broad"]["trend_5d"]["cum_net_inflow_yi"],
                    "consecutive_inflow_days": snapshot["broad"]["trend_5d"]["consecutive_inflow_days"],
                },
                "risk_gate": snapshot["broad"]["risk_gate"]["risk_gate_status"],
                "tail_pulse_count": snapshot["broad"]["tail_pulse_count"],
                "share_anomaly_count": snapshot["broad"]["share_anomaly_count"],
                "style_signal": snapshot["regime"]["style_signal"],
                "cross_border_status": snapshot["regime"]["cross_border_status"],
                "holdings_summary": snapshot["holdings"]["summary_counts"],
                "alert": alert_result,
                "reports": {k: str(v) for k, v in outputs.items()},
                "web": {k: str(v) for k, v in web_outputs.items()} if web_outputs else None,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
