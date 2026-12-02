"""Comprehensive unit & integration tests for the v3.1 National Team ETF Monitor."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from src.dashboard_server import build_full_snapshot, export_static_site
from src.data_provider import (
    TushareHTTPClient,
    _fetch_intraday_from_eastmoney_spot,
    fetch_recent_intraday_from_tencent,
    generate_demo_dataset,
    load_from_mcp_json,
    normalize_mcp_payload,
)
from src.env_loader import load_dotenv
from src.holdings import compare_etf_top10_holdings, compare_latest_holdings
from src.market_regime import evaluate_market_regime
from src.notifier import build_alert_message, dispatch_alerts, should_alert
from src.pdf_holdings import fetch_etf_top10_holdings_from_pdfs, parse_top10_holders_from_pdf_bytes
from src.reporter import write_reports
from src.storage import ETFStorage


class TestV31Pipeline(unittest.TestCase):
    def test_policy_window_uses_completed_sessions_after_publication(self) -> None:
        from src.macro_policy import evaluate_policy_radar

        with tempfile.TemporaryDirectory() as directory:
            storage = ETFStorage(Path(directory) / "policy.db")
            codes = ["510300.SH", "510500.SH"]
            storage.upsert_policy_signals([{
                "event_id": "test-policy", "pub_date": "2026-11-27 19:00",
                "title": "政策文件", "mapped_etfs": ",".join(codes),
            }])
            storage.upsert_daily_rows([
                {"ts_code": code, "trade_date": dt, "pct_chg": value}
                for code, dt, value in [
                    (codes[0], "20261127", 10.0), (codes[1], "20261127", 10.0),
                    (codes[0], "20261130", -2.0), (codes[1], "20261130", 2.0),
                    (codes[0], "20261201", 3.0), (codes[1], "20261202", -9.0),
                ]
            ])
            def window(as_of):
                items = evaluate_policy_radar(storage, as_of, [], [])["items"]
                return next(item["post_sessions"] for item in items if item["event_id"] == "test-policy")

            self.assertEqual(window("20261127"), [])
            self.assertEqual(window("20261201"), [
                {"trade_date": "20261130", "observed": 2, "avg_pct": 0.0},
                {"trade_date": "20261201", "observed": 1, "avg_pct": None},
            ])

    def test_flow_charts_distinguish_zero_from_an_unobserved_group(self) -> None:
        from src.scoring import evaluate_trend_20d_resonance

        with tempfile.TemporaryDirectory() as directory:
            storage = ETFStorage(Path(directory) / "coverage.db")
            dates = ["20261130", "20261201", "20261202"]
            storage.upsert_daily_rows([
                {"ts_code": "510300.SH", "trade_date": d, "close": 4.0} for d in dates
            ])
            storage.upsert_share_rows([
                {"ts_code": "510300.SH", "trade_date": d, "fd_share": 10000} for d in dates[:2]
            ])
            trend = evaluate_trend_20d_resonance(storage, dates[-1])
            monday, tuesday, wednesday = trend["series"]
            self.assertIsNone(monday["net_inflow_yi"])
            self.assertEqual(tuesday["large_cap_yi"], 0.0)
            self.assertIsNone(tuesday["smid_growth_yi"])
            self.assertIsNone(wednesday["net_inflow_yi"])
            self.assertEqual(trend["large_cap_5d_yi"], 0.0)
            self.assertIsNone(trend["smid_growth_5d_yi"])
            storage.upsert_share_rows([
                {"ts_code": "510300.SH", "trade_date": dates[-1], "fd_share": 10100}
            ])
            observed = evaluate_trend_20d_resonance(storage, dates[-1])
            self.assertEqual([s["cum_inflow_yi"] for s in observed["series"]], [None, 0.0, 0.04])
            self.assertEqual(observed["cum_20d_inflow_yi"], 0.04)
            brief = build_full_snapshot(storage, dates[-1])["briefing"]
            rule = next(r for r in brief["hard_rules"] if r["id"] == "RULE_SIZE_ROTATION")
            self.assertIn("待", rule["current_reading"])
            self.assertEqual(rule["status_label"], "分组申赎待确认")
            self.assertIn("中证500+1000待确认", brief["morning_reports"]["trading_perspective"]["core_marginal_change"])

    def test_missing_reference_price_keeps_share_change_but_no_flow_estimate(self) -> None:
        from src.scoring import evaluate_date, evaluate_trend_20d_resonance

        with tempfile.TemporaryDirectory() as directory:
            storage = ETFStorage(Path(directory) / "no-price.db")
            for code in ("510300.SH", "512480.SH"):
                storage.upsert_daily_rows([
                    {"ts_code": code, "trade_date": "20261201", "close": 4.0, "amount": 100000},
                    {"ts_code": code, "trade_date": "20261202", "amount": 100000, "pct_chg": 0.0},
                ])
                storage.upsert_share_rows([
                    {"ts_code": code, "trade_date": d, "fd_share": count}
                    for d, count in [("20261201", 10000), ("20261202", 10100)]
                ])
            broad = evaluate_date(storage, "20261202")
            sector = evaluate_market_regime(storage, "20261202", broad["total_net_inflow_yi"])
            for item in (broad["signals"][0], sector["sector_items"][0]):
                self.assertEqual(item["share_change_wan"], 100.0)
                self.assertIsNone(item["est_net_inflow_yi"])
                self.assertIsNone(item["inflow_5d_yi"])
            self.assertIsNone(broad["total_net_inflow_yi"])
            self.assertIsNone(evaluate_trend_20d_resonance(storage, "20261202")["series"][-1]["net_inflow_yi"])

    def test_flow_date_can_be_later_than_the_benchmark_price(self) -> None:
        from src.scoring import evaluate_trend_20d_resonance

        with tempfile.TemporaryDirectory() as directory:
            storage = ETFStorage(Path(directory) / "mixed-dates.db")
            storage.upsert_daily_rows([
                {"ts_code": code, "trade_date": d, "close": 4.0}
                for code, d in [
                    ("510300.SH", "20261201"), ("510300.SH", "20261203"),
                    ("510500.SH", "20261201"), ("510500.SH", "20261202"),
                ]
            ])
            storage.upsert_share_rows([
                {"ts_code": "510500.SH", "trade_date": "20261201", "fd_share": 10000},
                {"ts_code": "510500.SH", "trade_date": "20261202", "fd_share": 10100},
            ])
            rows = evaluate_trend_20d_resonance(storage, "20261202", days=2)["series"]
            self.assertEqual([s["trade_date"] for s in rows], ["20261201", "20261202"])
            self.assertIsNone(rows[-1]["bench_close"])
            self.assertEqual(rows[-1]["net_inflow_yi"], 0.04)
            self.assertEqual(storage.get_recent_signal_dates(limit=1, end_date="20261201"), ["20261201"])

    def test_full_features_and_anomaly_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            storage = ETFStorage(tmp / "test.db")
            bundle = generate_demo_dataset("20261127")

            storage.upsert_daily_rows(bundle["daily"])
            storage.upsert_share_rows(bundle["shares"])
            storage.upsert_intraday_snapshots(bundle["intraday_snapshots"])
            storage.upsert_margin_rows(bundle["margin"])
            storage.upsert_holding_rows(bundle["holdings"])
            storage.upsert_etf_holder_structure(bundle["etf_holder_structure"])
            storage.upsert_etf_top10_holdings(bundle["etf_top10_holdings"])
            storage.upsert_macro_anchors(bundle["macro_anchors"])
            storage.upsert_policy_signals(bundle["policy_signals"])

            snapshot = build_full_snapshot(storage, "20261127")
            broad = snapshot["broad"]

            # Verify v4.2 5-link chain, macro anchors (MktCap/M2 & ERP), policy radar, and standalone guide.html
            self.assertEqual(len(snapshot["briefing"]["logic_chain"]), 5)
            self.assertEqual(len(snapshot["briefing"]["evidence_cards"]), 4)
            self.assertEqual(len(snapshot["briefing"]["hard_rules"]), 6)
            self.assertTrue(snapshot["macro_anchors"]["available"])
            self.assertAlmostEqual(snapshot["macro_anchors"]["cap_m2_ratio"], 0.27, delta=0.03)
            self.assertGreaterEqual(len(snapshot["policy_radar"]["items"]), 3)
            self.assertTrue(snapshot["policy_radar"]["has_top_state_policy"])
            self.assertGreaterEqual(len(snapshot["briefing"]["gate_panel"]), 3)
            self.assertIn("rows", snapshot["briefing"]["divergence_table"])
            self.assertIn("rows", snapshot["briefing"]["tail_check"])
            self.assertNotIn("资金底", json.dumps(snapshot["briefing"], ensure_ascii=False))
            self.assertNotIn("必须晚上看份额", json.dumps(snapshot["briefing"], ensure_ascii=False))
            self.assertNotIn("一级市场申赎强度与连买趋势", json.dumps(snapshot["briefing"], ensure_ascii=False))
            self.assertTrue(any(r["dimension"] == "宽基 ETF 资金进出与连续性" for r in snapshot["briefing"]["hard_rules"]))
            self.assertTrue(all(s.get("aum_yi") is not None for s in broad["signals"]))
            self.assertIn("theme_summary", snapshot["regime"])
            self.assertGreaterEqual(len(snapshot["regime"]["theme_summary"]), 5)
            self.assertIn("theme_cards", snapshot["briefing"]["divergence_table"])
            margin_gate = next(g for g in snapshot["briefing"]["gate_panel"] if "两融" in g["name"])
            self.assertIn("区间", margin_gate["window"])
            self.assertIn("并非历史零杠杆", margin_gate["verdict"])
            from src.scoring import classify_flow_quadrant
            self.assertEqual(classify_flow_quadrant(10.0, -34.8, 186.0)["code"], "Q3_DIVERGENCE_TRAP")
            self.assertEqual(classify_flow_quadrant(19.6, -2.7, 63.6)["code"], "Q3_MILD")
            self.assertIn("allocation_plan", snapshot["briefing"])
            self.assertEqual(len(snapshot["briefing"]["allocation_plan"]["buckets"]), 4)
            self.assertIn("trading_perspective", snapshot["briefing"]["morning_reports"])
            self.assertGreaterEqual(len(snapshot["briefing"]["quadrant_summary"]["points"]), 15)
            self.assertGreaterEqual(len(snapshot["trend_20d"]["series"]), 15)
            self.assertEqual(len(snapshot["tail_5d_matrix"]["rows"]), 10)
            self.assertGreaterEqual(len(snapshot["holdings_landscape"]["accounts"]), 1)
            self.assertGreaterEqual(len(snapshot["margin_history"]["series"]), 20)
            self.assertGreaterEqual(len(snapshot["category_matrix"]["rows"]), 5)
            self.assertEqual(snapshot["etf_structure"]["latest_period"], "20260630")
            self.assertEqual(len(snapshot["etf_structure"]["items"]), 2)
            self.assertEqual(snapshot["etf_top10"]["latest_period"], "20251231")
            self.assertEqual(snapshot["etf_top10"]["prev_period"], "20241231")
            self.assertEqual(len(snapshot["etf_top10"]["changes"]), 2)
            self.assertTrue(
                any(c["ts_code"] == "510300.SH" and c["action"] == "加仓" for c in snapshot["etf_top10"]["changes"])
            )

            web_files = export_static_site(storage, docs_dir=tmp / "docs", history_days=5)
            self.assertTrue(web_files["html"].exists())
            self.assertTrue(web_files["guide"].exists())
            self.assertTrue(web_files["json"].exists())
            html_txt = web_files["html"].read_text(encoding="utf-8")
            self.assertIn("cloudSyncBtn", html_txt)
            self.assertIn("maybeAutoTriggerOnOpen", html_txt)
            embedded, _ = json.JSONDecoder().raw_decode(html_txt.split("const EMBEDDED_FALLBACK = ", 1)[1])
            self.assertEqual(embedded["snapshots_by_date"]["20261127"]["data_dates"], snapshot["data_dates"])
            self.assertIn("data_dates", snapshot)
            self.assertEqual(snapshot["data_dates"]["daily_dt"], "20261127")
            self.assertNotIn("ghp_", html_txt)
            dash_json = json.loads(web_files["json"].read_text(encoding="utf-8"))
            self.assertEqual(dash_json["latest_date"], "20261127")
            self.assertIn("20261127", dash_json["snapshots_by_date"])

            # 1. Tail-30m pulse detection & weighted average score
            self.assertGreaterEqual(broad["tail_pulse_count"], 4)
            self.assertIsNotNone(broad["weighted_avg_score"])
            by_code = {s["ts_code"]: s for s in broad["signals"]}
            self.assertTrue(by_code["510300.SH"]["tail_pulse"])
            self.assertIn("尾盘脉冲", by_code["510300.SH"]["diagnosis"])

            # 2. Share split/dividend anomaly filter (159845.SZ had +31.7% share jump on 1.4x vol)
            self.assertEqual(broad["share_anomaly_count"], 1)
            self.assertTrue(by_code["159845.SZ"]["share_anomaly"])
            self.assertIsNone(by_code["159845.SZ"]["est_net_inflow_yi"])
            self.assertIn("拆分", by_code["159845.SZ"]["diagnosis"])

            # 3. 5-day cumulative net inflow matches today's bar exactly
            trend = broad["trend_5d"]
            self.assertEqual(len(trend["daily_series"]), 5)
            self.assertEqual(trend["daily_series"][-1]["net_inflow_yi"], broad["total_net_inflow_yi"])
            self.assertGreaterEqual(trend["consecutive_inflow_days"], 2)

            # 4. Resonance risk gate always shows margin info even in low percentile branch
            risk = broad["risk_gate"]
            self.assertIsNotNone(risk["avg_price_percentile"])
            self.assertIsNotNone(risk["latest_margin_yi"])
            self.assertIsNotNone(risk["margin_vs_20d_pct"])
            self.assertIn("两融", risk["risk_gate_status"])

            # 5. Silent alert dry-run check
            triggered, reasons = should_alert(snapshot)
            self.assertTrue(triggered)
            self.assertGreaterEqual(len(reasons), 2)
            dry = dispatch_alerts(snapshot, dry_run=True, storage=storage)
            self.assertTrue(dry["dry_run"])
            self.assertIn("国家队 ETF 监测告警", dry["preview"])
            self.assertNotIn("None", dry["preview"])

            # 6. Reports render cleanly with SVG trend chart & price percentile column in HTML
            files = write_reports(snapshot, tmp / "reports")
            html_txt = files["html"].read_text(encoding="utf-8")
            self.assertIn("<svg", html_txt)
            self.assertIn("价位分位", html_txt)
            self.assertIn("风控闸门", files["md"].read_text(encoding="utf-8"))

    def test_intraday_only_without_daily_row_and_clean_alert_formatting(self) -> None:
        """Verifies intraday evaluation works even when today's EOD daily bar has not arrived yet."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            bundle = generate_demo_dataset("20261127")
            # Remove today's daily rows so engine must synthesize from intraday_snapshots
            prior_daily = [r for r in bundle["daily"] if r["trade_date"] != "20261127"]
            mcp_file = tmp / "mcp.json"
            mcp_file.write_text(
                json.dumps(
                    {
                        "daily": prior_daily,
                        "shares": [],
                        "intraday_snapshots": bundle["intraday_snapshots"],
                        "margin": bundle["margin"],
                        "holdings": bundle["holdings"],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            loaded = load_from_mcp_json(mcp_file)
            storage = ETFStorage(tmp / "intraday.db")
            storage.upsert_daily_rows(loaded["daily"])
            storage.upsert_intraday_snapshots(loaded["intraday_snapshots"])
            storage.upsert_margin_rows(loaded["margin"])
            storage.upsert_holding_rows(loaded["holdings"])

            snapshot = build_full_snapshot(storage, "20261127")
            self.assertEqual(snapshot["broad"]["etf_count"], 10)
            self.assertEqual(snapshot["broad"]["intraday_synthesized_count"], 10)
            self.assertIsNone(snapshot["broad"]["total_net_inflow_yi"])
            self.assertGreaterEqual(snapshot["broad"]["tail_pulse_count"], 4)
            self.assertIn("尾盘30分钟脉冲", snapshot["broad"]["market_verdict"])

            # Alert message must never print literal "None" when shares/inflows are pending
            _, reasons = should_alert(snapshot)
            msg = build_alert_message(snapshot, reasons)
            self.assertIn("待公布", msg)
            self.assertNotIn("None", msg)

    def test_tail_window_strict_baseline_and_tail_volume_ratio(self) -> None:
        """Missing <=14:35 baseline must not trigger pulse; >=2.2x historical tail turnover triggers pulse."""
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = ETFStorage(Path(tmpdir) / "tail.db")
            # Insert 6 days of daily bars for 510300.SH
            dates = ["20261120", "20261123", "20261124", "20261125", "20261126", "20261127"]
            for dt in dates:
                storage.upsert_daily_rows([{
                    "ts_code": "510300.SH", "trade_date": dt,
                    "open": 4.0, "high": 4.1, "low": 3.95, "close": 4.05,
                    "pre_close": 4.0, "pct_chg": 1.25, "vol": 100000.0, "amount": 500000.0, "nav": 4.04,
                }])
            # Historical tail turnover = 50,000 thousand (10% of day) on prior 4 days
            for dt in dates[:-2]:
                storage.upsert_intraday_snapshots([
                    {"ts_code": "510300.SH", "trade_date": dt, "snapshot_time": "14:30", "cum_amount": 450000.0, "price": 4.02},
                    {"ts_code": "510300.SH", "trade_date": dt, "snapshot_time": "14:55", "cum_amount": 500000.0, "price": 4.05},
                ])
            # On 20261126: only late snapshots (14:40 & 14:55) -> invalid baseline, must NOT trigger pulse
            storage.upsert_intraday_snapshots([
                {"ts_code": "510300.SH", "trade_date": "20261126", "snapshot_time": "14:40", "cum_amount": 200000.0, "price": 4.01},
                {"ts_code": "510300.SH", "trade_date": "20261126", "snapshot_time": "14:55", "cum_amount": 500000.0, "price": 4.05},
            ])
            snap_bad = build_full_snapshot(storage, "20261126")
            self.assertFalse(snap_bad["broad"]["signals"][0]["tail_pulse"])
            self.assertIsNone(snap_bad["broad"]["signals"][0]["tail_share_pct"])

            # On 20261127: tail turnover = 120,000 (24% < 28% share threshold, BUT 2.4x >= 2.2x historical tail!)
            storage.upsert_intraday_snapshots([
                {"ts_code": "510300.SH", "trade_date": "20261127", "snapshot_time": "14:30", "cum_amount": 380000.0, "price": 4.02},
                {"ts_code": "510300.SH", "trade_date": "20261127", "snapshot_time": "14:55", "cum_amount": 500000.0, "price": 4.05},
            ])
            snap_ratio = build_full_snapshot(storage, "20261127")
            sig = snap_ratio["broad"]["signals"][0]
            self.assertAlmostEqual(sig["tail_volume_ratio"], 2.4, places=1)
            self.assertTrue(sig["tail_pulse"])

    def test_anomaly_consistency_between_daily_trend_and_sector_regime(self) -> None:
        """High-volume (>=3.0x) >=25% share surge is genuine in BOTH daily and 5-day trend; sector split is filtered."""
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = ETFStorage(Path(tmpdir) / "anom.db")
            dates = ["20261125", "20261126", "20261127"]
            for i, dt in enumerate(dates):
                amt_300 = 100000.0 if i < 2 else 350000.0  # 3.5x volume ratio on 20261127
                amt_semi = 100000.0 if i < 2 else 120000.0  # 1.2x volume ratio on 20261127
                storage.upsert_daily_rows([
                    {"ts_code": "510300.SH", "trade_date": dt, "open": 4.0, "high": 4.1, "low": 3.9, "close": 4.0, "pre_close": 4.0, "pct_chg": 0.0, "vol": 1000.0, "amount": amt_300, "nav": 4.0},
                    {"ts_code": "512480.SH", "trade_date": dt, "open": 1.0, "high": 1.05, "low": 0.98, "close": 1.0, "pre_close": 1.0, "pct_chg": 0.0, "vol": 1000.0, "amount": amt_semi, "nav": 1.0},
                ])
            # 510300.SH: +30% share jump WITH 3.5x volume -> genuine!
            # 512480.SH: +40% share jump WITH 1.2x volume & tiny 1.2亿 turnover vs 4亿 inflow -> split anomaly!
            # 159845.SZ: +70% share jump on 2.2x volume BUT backed by 50亿 matched turnover & normal NAV -> genuine National Team buy!
            storage.upsert_daily_rows([
                {"ts_code": "159845.SZ", "trade_date": "20261125", "open": 2.3, "high": 2.35, "low": 2.25, "close": 2.3, "pre_close": 2.3, "pct_chg": 0.0, "vol": 1000.0, "amount": 2200000.0, "nav": 2.3},
                {"ts_code": "159845.SZ", "trade_date": "20261126", "open": 2.3, "high": 2.35, "low": 2.25, "close": 2.3, "pre_close": 2.3, "pct_chg": 0.0, "vol": 1000.0, "amount": 2200000.0, "nav": 2.3},
                {"ts_code": "159845.SZ", "trade_date": "20261127", "open": 2.3, "high": 2.53, "low": 2.3, "close": 2.52, "pre_close": 2.3, "pct_chg": 9.57, "vol": 2000.0, "amount": 5000000.0, "nav": 2.5},
            ])
            storage.upsert_share_rows([
                {"ts_code": "510300.SH", "trade_date": "20261126", "fd_share": 100000.0},
                {"ts_code": "510300.SH", "trade_date": "20261127", "fd_share": 130000.0},
                {"ts_code": "159845.SZ", "trade_date": "20261126", "fd_share": 230000.0},
                {"ts_code": "159845.SZ", "trade_date": "20261127", "fd_share": 400000.0},  # +42.5亿 vs 50亿 turnover -> genuine!
                {"ts_code": "512480.SH", "trade_date": "20261126", "fd_share": 1000000.0},
                {"ts_code": "512480.SH", "trade_date": "20261127", "fd_share": 1400000.0},  # +40亿 vs 1.2亿 turnover -> split anomaly!
            ])
            snap = build_full_snapshot(storage, "20261127")
            self.assertEqual(snap["broad"]["share_anomaly_count"], 0)
            self.assertAlmostEqual(snap["broad"]["total_net_inflow_yi"], 54.5, places=1)
            self.assertAlmostEqual(snap["broad"]["trend_5d"]["daily_series"][-1]["net_inflow_yi"], 54.5, places=1)

            regime = snap["regime"]
            self.assertEqual(regime["sector_anomaly_count"], 1)
            self.assertTrue(regime["sector_items"][0]["share_anomaly"])
            self.assertIsNone(regime["sector_items"][0]["est_net_inflow_yi"])
            self.assertIsNone(regime["total_sector_net_inflow_yi"])

    def test_high_risk_gate_style_rotation_cross_border_alert_and_holdings_exit(self) -> None:
        """Exercises high-percentile+margin heat gate, style rotation, >=10% cross-border alert, and holdings 退出/不变."""
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = ETFStorage(Path(tmpdir) / "edge.db")
            dates = [f"202611{d:02d}" for d in range(10, 20)]
            for idx, dt in enumerate(dates):
                # Uptrend so final day is 100th percentile
                px = round(3.0 + idx * 0.2, 2)
                storage.upsert_daily_rows([
                    {"ts_code": "510300.SH", "trade_date": dt, "open": px, "high": px, "low": px, "close": px, "pre_close": px, "pct_chg": 1.0, "vol": 1000.0, "amount": 200000.0, "nav": px},
                    {"ts_code": "512480.SH", "trade_date": dt, "open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "pre_close": 1.0, "pct_chg": 2.0, "vol": 1000.0, "amount": 200000.0, "nav": 1.0},
                    {"ts_code": "513100.SH", "trade_date": dt, "open": 1.12, "high": 1.12, "low": 1.12, "close": 1.12, "pre_close": 1.10, "pct_chg": 1.8, "vol": 1000.0, "amount": 100000.0, "nav": 1.00},
                ])
                # Margin heating sharply on last day (+6%)
                rzrq = 18000.0 if idx < len(dates) - 1 else 19100.0
                storage.upsert_margin_rows([{"trade_date": dt, "rzrqye_yi": rzrq}])

            # Broad outflow -20亿 + Sector inflow +15亿 -> 典型风格切换
            storage.upsert_share_rows([
                {"ts_code": "510300.SH", "trade_date": "20261118", "fd_share": 1000000.0},
                {"ts_code": "510300.SH", "trade_date": "20261119", "fd_share": 958333.0},  # ~ -20亿
                {"ts_code": "512480.SH", "trade_date": "20261118", "fd_share": 1000000.0},
                {"ts_code": "512480.SH", "trade_date": "20261119", "fd_share": 1150000.0},  # +15亿
            ])
            # Holdings: one 不变, one 退出
            storage.upsert_holding_rows([
                {"report_period": "20260630", "ts_code": "510300.SH", "target_name": "300ETF", "holder_name": "中央汇金投资有限责任公司", "holder_type": "中央汇金", "hold_amount": 100.0, "mkv_yi": 10.0},
                {"report_period": "20260930", "ts_code": "510300.SH", "target_name": "300ETF", "holder_name": "中央汇金投资有限责任公司", "holder_type": "中央汇金", "hold_amount": 100.0, "mkv_yi": 10.0},
                {"report_period": "20260630", "ts_code": "601398.SH", "target_name": "工商银行", "holder_name": "中国证券金融股份有限公司", "holder_type": "中国证金", "hold_amount": 50.0, "mkv_yi": 5.0},
            ])

            snap = build_full_snapshot(storage, "20261119")
            self.assertIn("高位拥挤预警", snap["broad"]["risk_gate"]["risk_gate_status"])
            self.assertIn("典型风格切换", snap["regime"]["style_signal"])
            self.assertIn("高溢价警示", snap["regime"]["cross_border_status"])
            triggered, reasons = should_alert(snap)
            self.assertTrue(triggered)
            self.assertTrue(any("跨境ETF最高溢价" in r for r in reasons))

            hold = compare_latest_holdings(storage)
            self.assertEqual(hold["summary_counts"]["不变"], 1)
            self.assertEqual(hold["summary_counts"]["退出"], 1)

    def test_mcp_raw_alias_normalization_and_readonly_snapshot(self) -> None:
        """Verifies raw Tushare field aliases normalize cleanly and persist=False does not write signals_log."""
        raw_payload = {
            "daily": [
                {"ts_code": "510300.SH", "trade_date": "2026-11-27", "open": 4.0, "high": 4.1, "low": 3.9, "close": 4.08, "pre_close": 4.0, "pct_chg": 2.0, "amount": 500000.0}
            ],
            "shares": [
                {"ts_code": "510300.SH", "trade_date": "20261127", "total_share": 8500000.0, "nav": 4.05}
            ],
            "intraday_snapshots": [
                {"ts_code": "510300.SH", "trade_date": "20261127", "trade_time": "2026-11-27 14:30:05", "amount": 320000.0, "close": 4.04}
            ],
            "margin": [
                {"trade_date": "20261126", "exchange_id": "SSE", "rzrqye": 9500e8, "rzye": 9450e8, "rqye": 50e8},
                {"trade_date": "20261126", "exchange_id": "SZSE", "rzrqye": 8500e8, "rzye": 8450e8, "rqye": 50e8},
                # Partial-exchange day (SSE only) must be skipped with warning
                {"trade_date": "20261127", "exchange_id": "SSE", "rzrqye": 9600e8, "rzye": 9550e8, "rqye": 50e8},
            ],
            "holdings": [
                {"end_date": "20260930", "ts_code": "601398.SH", "holder_name": "中央汇金资产管理有限责任公司", "holder_type": "投资公司", "hold_amount": 50000.0, "mkv": 350e8},
                # Non-national-team entity with Tushare's own holder_type must be filtered OUT
                {"end_date": "20260930", "ts_code": "601398.SH", "holder_name": "中华人民共和国财政部", "holder_type": "国资局", "hold_amount": 90000.0},
            ],
        }
        norm = normalize_mcp_payload(raw_payload)
        self.assertEqual(norm["daily"][0]["nav"], 4.05)
        self.assertEqual(norm["shares"][0]["fd_share"], 8500000.0)
        self.assertEqual(norm["intraday_snapshots"][0]["snapshot_time"], "14:30")
        self.assertEqual(len(norm["margin"]), 1)
        self.assertEqual(norm["margin"][0]["trade_date"], "20261126")
        self.assertEqual(norm["margin"][0]["rzrqye_yi"], 18000.0)
        self.assertTrue(any("20261127" in w for w in norm["warnings"]))
        self.assertEqual(len(norm["holdings"]), 1)
        self.assertEqual(norm["holdings"][0]["holder_type"], "中央汇金")
        self.assertEqual(norm["holdings"][0]["mkv_yi"], 350.0)

        with tempfile.TemporaryDirectory() as tmpdir:
            storage = ETFStorage(Path(tmpdir) / "ro.db")
            storage.upsert_daily_rows(norm["daily"])
            build_full_snapshot(storage, "20261127", persist=False)
            self.assertEqual(storage.get_stats()["signal_rows"], 0)
            build_full_snapshot(storage, "20261127", persist=True)
            self.assertEqual(storage.get_stats()["signal_rows"], 1)

    def test_alert_deduplication_dotenv_and_tushare_http_client(self) -> None:
        """Verifies same-day alert dedup, .env parsing, and stdlib TushareHTTPClient response decoding."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            env_file = tmp / ".env"
            env_file.write_text(
                '# comment\nTEST_ETF_KEY="hello_v31"\nexport TEST_ETF_PORT=587\n',
                encoding="utf-8",
            )
            os.environ.pop("TEST_ETF_KEY", None)
            os.environ.pop("TEST_ETF_PORT", None)
            loaded = load_dotenv(env_file)
            self.assertEqual(loaded["TEST_ETF_KEY"], "hello_v31")
            self.assertEqual(os.environ.get("TEST_ETF_PORT"), "587")

            storage = ETFStorage(tmp / "dedup.db")
            bundle = generate_demo_dataset("20261127")
            storage.upsert_daily_rows(bundle["daily"])
            storage.upsert_share_rows(bundle["shares"])
            storage.upsert_intraday_snapshots(bundle["intraday_snapshots"])
            snap = build_full_snapshot(storage, "20261127")

            with patch.dict(os.environ, {"FEISHU_WEBHOOK_URL": "https://example.test/hook"}, clear=False):
                with patch("src.notifier._post_json") as mock_post:
                    r1 = dispatch_alerts(snap, storage=storage)
                    self.assertTrue(r1["sent"])
                    self.assertEqual(mock_post.call_count, 1)
                    # Second call on same day with identical reasons is deduplicated
                    r2 = dispatch_alerts(snap, storage=storage)
                    self.assertFalse(r2["sent"])
                    self.assertTrue(r2["deduplicated"])
                    self.assertEqual(mock_post.call_count, 1)
                    # Force bypasses dedup
                    r3 = dispatch_alerts(snap, force=True, storage=storage)
                    self.assertTrue(r3["sent"])
                    self.assertEqual(mock_post.call_count, 2)

            # TushareHTTPClient stdlib JSON parser test
            mock_resp = MagicMock()
            mock_resp.read.return_value = json.dumps({
                "code": 0,
                "msg": "",
                "data": {"fields": ["ts_code", "trade_date", "close"], "items": [["510300.SH", "20261127", 4.15]]},
            }).encode("utf-8")
            mock_resp.__enter__.return_value = mock_resp
            with patch("urllib.request.urlopen", return_value=mock_resp):
                client = TushareHTTPClient("dummy-token")
                rows = client.query("fund_daily", ts_code="510300.SH")
                self.assertEqual(rows, [{"ts_code": "510300.SH", "trade_date": "20261127", "close": 4.15}])

            # Eastmoney real-time IOPV + Tencent 5-day minute backfill parser checks
            em_payload = {
                "data": {
                    "diff": [
                        {
                            "f12": "510300", "f2": 4.162, "f3": 5.13, "f5": 30280345,
                            "f6": 12369926692.0, "f15": 4.162, "f16": 3.958,
                            "f17": 3.973, "f18": 3.959, "f297": 20261127, "f441": 4.1276,
                        }
                    ]
                }
            }
            with patch("src.data_provider._http_get_json", return_value=em_payload):
                d_rows, i_rows = _fetch_intraday_from_eastmoney_spot(["510300.SH"], "20261129", "14:55")
                self.assertEqual(i_rows[0]["trade_date"], "20261127")
                self.assertAlmostEqual(i_rows[0]["iopv"], 4.1276, places=4)
                self.assertAlmostEqual(d_rows[0]["amount"], 12369926.69, places=1)

            qq_payload = {
                "data": {
                    "sh510300": {
                        "data": [
                            {
                                "date": "20261125",
                                "data": [
                                    "1430 3.980 9653302 3852115529.00",
                                    "1455 3.987 18927426 7552485519.14",
                                    "1530 3.970 19830746 7911780425.14",
                                ],
                            }
                        ]
                    }
                }
            }
            with patch("src.data_provider._http_get_json", return_value=qq_payload):
                snaps, warns = fetch_recent_intraday_from_tencent(["510300.SH"])
                self.assertEqual(warns, [])
                self.assertEqual(len(snaps), 2)
                self.assertEqual(snaps[0]["snapshot_time"], "14:30")
                self.assertEqual(snaps[1]["snapshot_time"], "14:55")
                self.assertAlmostEqual(snaps[1]["cum_amount"], 7552485.52, places=1)

    def test_etf_pdf_top10_parser_and_missing_pypdf(self) -> None:
        class _FakePage:
            def __init__(self, text: str) -> None:
                self._text = text

            def extract_text(self) -> str:
                return self._text

        class _FakeReader:
            def __init__(self, _bio: object) -> None:
                self.pages = [
                    _FakePage(
                        "9.2 期末上市基金前十名持有人\n"
                        "序号 持有人名称 持有份额(份) 占上市总份额比例(%)\n"
                        "1 中央汇金资产管理有限责任公司 8,928,108,700.00 56.04\n"
                        "华夏中证1000交易型开放式指数证券投资基金 2025年年度报告\n"
                        "第 48 页 共 55 页\n"
                        "48\n"
                    ),
                    _FakePage(
                        "华夏中证1000交易型开放式指数证券投资基金 2025年年度报告\n"
                        "2 中央汇金投资有限责任公司 4,797,801,600.00 30.11\n"
                        "3\n"
                        "某保险资产管理产品 120,000,000.00 0.75\n"
                        "注：以上信息摘自2025年年度报告。\n"
                    ),
                ]

        fake_mod = MagicMock()
        fake_mod.PdfReader = _FakeReader
        with patch.dict("sys.modules", {"pypdf": fake_mod}):
            parsed = parse_top10_holders_from_pdf_bytes(b"%PDF-mock")
        self.assertEqual(len(parsed), 3)
        self.assertEqual(parsed[0]["holder_name"], "中央汇金资产管理有限责任公司")
        self.assertAlmostEqual(parsed[0]["hold_amount_wan"], 892810.87, places=2)
        self.assertAlmostEqual(parsed[1]["hold_amount_wan"], 479780.16, places=2)
        self.assertEqual(parsed[1]["holder_name"], "中央汇金投资有限责任公司")
        self.assertAlmostEqual(parsed[1]["hold_ratio"], 30.11, places=2)

        with tempfile.TemporaryDirectory() as tmpdir:
            storage = ETFStorage(Path(tmpdir) / "pdf_top10.db")
            n = storage.upsert_etf_top10_holdings([
                {"report_period": "20241231", "ts_code": "159845.SZ", "target_name": "华夏中证1000ETF", "holder_name": "中央汇金资产管理有限责任公司", "hold_amount": 512327.56, "hold_ratio": 43.31, "mkv_yi": 122.96},
                {"report_period": "20251231", "ts_code": "159845.SZ", "target_name": "华夏中证1000ETF", "holder_name": "中央汇金资产管理有限责任公司", "hold_amount": 892810.87, "hold_ratio": 56.04, "mkv_yi": 214.27},
                {"report_period": "20251231", "ts_code": "159845.SZ", "target_name": "华夏中证1000ETF", "holder_name": "中央汇金投资有限责任公司", "hold_amount": 479780.16, "hold_ratio": 30.11, "mkv_yi": 115.15},
            ])
            self.assertEqual(n, 3)
            comp = compare_etf_top10_holdings(storage)
            self.assertEqual(comp["latest_period"], "20251231")
            self.assertEqual(comp["prev_period"], "20241231")
            self.assertEqual(comp["summary_counts"]["加仓"], 1)
            self.assertEqual(comp["summary_counts"]["新进"], 1)

        with patch.dict("sys.modules", {"pypdf": None}):
            rows, warns = fetch_etf_top10_holdings_from_pdfs()
            self.assertEqual(rows, [])
            self.assertEqual(len(warns), 1)
            self.assertIn("pypdf", warns[0])


if __name__ == "__main__":
    unittest.main()
