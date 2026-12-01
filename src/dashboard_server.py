"""Zero-dependency interactive local Web dashboard & static GitHub Pages exporter (v3.2)."""

import json
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs, urlparse

from .briefing import build_briefing
from .briefing_plain import build_plain_layers
from .config import CORE_ETF_POOL, DOCS_DIR
from .guide_template import render_guide_html
from .holdings import (
    compare_etf_holder_structure,
    compare_etf_top10_holdings,
    compare_latest_holdings,
    synthesize_holdings_landscape,
)
from .macro_policy import evaluate_macro_bottom_anchors, evaluate_policy_radar
from .market_regime import evaluate_market_regime
from .scoring import (
    _calc_tail_30m_metrics,
    evaluate_category_flow_matrix,
    evaluate_date,
    evaluate_margin_history,
    evaluate_tail_5d_matrix,
    evaluate_trend_20d_resonance,
)
from .storage import ETFStorage
from .web_template import render_dashboard_html


def _collect_recent_tail_events(
    storage: ETFStorage, end_date: str, days: int = 5
) -> List[Dict[str, Any]]:
    clean_end = end_date.replace("-", "")
    dates = [d for d in storage.get_recent_signal_dates(limit=15) if d <= clean_end][:days]
    events: List[Dict[str, Any]] = []
    for dt in dates:
        for inst in CORE_ETF_POOL:
            hist = storage.get_daily_history(inst.ts_code, dt, limit=1)
            amt = hist[-1].get("amount") if (hist and hist[-1]["trade_date"] == dt) else None
            tail = _calc_tail_30m_metrics(storage, inst.ts_code, dt, amt)
            if tail.get("tail_pulse") and tail.get("tail_share_pct") is not None:
                events.append({
                    "trade_date": dt,
                    "ts_code": inst.ts_code,
                    "name": inst.name,
                    "tail_share_pct": tail["tail_share_pct"],
                    "tail_volume_ratio": tail.get("tail_volume_ratio"),
                })
    events.sort(key=lambda x: (x["trade_date"], x["tail_share_pct"]), reverse=True)
    return events


def build_full_snapshot(
    storage: ETFStorage,
    trade_date: str,
    persist: bool = True,
    precomputed_static: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    with storage.batch_session():
        return _build_full_snapshot_impl(storage, trade_date, persist=persist, precomputed_static=precomputed_static)


def _build_full_snapshot_impl(
    storage: ETFStorage,
    trade_date: str,
    persist: bool = True,
    precomputed_static: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    broad = evaluate_date(storage, trade_date, persist=persist)
    eval_dt = broad["trade_date"]
    regime = evaluate_market_regime(storage, eval_dt, broad["total_net_inflow_yi"])
    holdings = precomputed_static["holdings"] if precomputed_static and "holdings" in precomputed_static else compare_latest_holdings(storage)
    etf_structure = precomputed_static["etf_structure"] if precomputed_static and "etf_structure" in precomputed_static else compare_etf_holder_structure(storage)
    etf_top10 = precomputed_static["etf_top10"] if precomputed_static and "etf_top10" in precomputed_static else compare_etf_top10_holdings(storage)
    margin_history = evaluate_margin_history(storage, eval_dt, limit=35)
    category_matrix = evaluate_category_flow_matrix(storage, eval_dt, days=10)
    trend_20d = evaluate_trend_20d_resonance(storage, eval_dt, days=20)
    tail_5d_matrix = evaluate_tail_5d_matrix(storage, eval_dt, days=5)
    holdings_landscape = synthesize_holdings_landscape(
        holdings=holdings,
        etf_structure=etf_structure,
        etf_top10=etf_top10,
        broad_inflow_5d_yi=(broad.get("trend_5d") or {}).get("cum_net_inflow_yi"),
    )
    macro_anchors = evaluate_macro_bottom_anchors(storage, eval_dt)
    policy_radar = evaluate_policy_radar(
        storage, eval_dt, broad_signals=broad.get("signals", []), sector_items=regime.get("sector_items", [])
    )
    recent_tail = _collect_recent_tail_events(storage, eval_dt, days=5)
    briefing = build_briefing(
        broad=broad,
        regime=regime,
        category_matrix=category_matrix,
        margin_history=margin_history,
        holdings=holdings,
        etf_structure=etf_structure,
        recent_tail_events=recent_tail,
        etf_top10=etf_top10,
        trend_20d=trend_20d,
        holdings_landscape=holdings_landscape,
        macro_anchors=macro_anchors,
        policy_radar=policy_radar,
    )
    briefing.update(
        build_plain_layers(
            broad=broad,
            regime=regime,
            margin_history=margin_history,
            macro_anchors=macro_anchors,
            policy_radar=policy_radar,
            trend_20d=trend_20d,
            base_rules=briefing.get("hard_rules", []),
            allocation_plan=briefing.get("allocation_plan", {}),
            category_matrix=category_matrix,
        )
    )
    cst_tz = timezone(timedelta(hours=8))

    # Build explicit per-source data_dt timestamps so every table/chart shows exact freshness
    valid_cat_rows = [r for r in (category_matrix.get("rows") or []) if r.get("total_yi") is not None]
    share_dt = valid_cat_rows[-1]["trade_date"] if valid_cat_rows else None
    if not share_dt:
        sh_rec = storage.get_recent_shares("510300.SH", eval_dt, limit=1)
        share_dt = sh_rec[-1]["trade_date"] if sh_rec else None
    tail_dates = tail_5d_matrix.get("dates") or []
    intraday_dt = None
    for idx in range(len(tail_dates) - 1, -1, -1):
        if any(
            (row.get("cells") or [])[idx].get("tail_share_pct") is not None
            for row in (tail_5d_matrix.get("rows") or [])
            if idx < len(row.get("cells") or [])
        ):
            intraday_dt = tail_dates[idx]
            break
    data_dates = {
        "daily_dt": eval_dt,
        "share_dt": share_dt,
        "share_pending": broad.get("total_net_inflow_yi") is None,
        "intraday_dt": intraday_dt,
        "margin_dt": (margin_history.get("latest") or {}).get("trade_date"),
        "macro_dt": macro_anchors.get("trade_date"),
        "policy_dt": ((policy_radar.get("items") or [{}])[0]).get("pub_date"),
        "etf_top10_dt": etf_top10.get("latest_period"),
        "etf_structure_dt": etf_structure.get("latest_period"),
        "stock_holdings_dt": holdings.get("latest_period"),
    }

    return {
        "trade_date": eval_dt,
        "generated_at": datetime.now(cst_tz).strftime("%Y-%m-%d %H:%M:%S CST"),
        "data_dates": data_dates,
        "broad": broad,
        "regime": regime,
        "holdings": holdings,
        "etf_structure": etf_structure,
        "etf_top10": etf_top10,
        "holdings_landscape": holdings_landscape,
        "macro_anchors": macro_anchors,
        "policy_radar": policy_radar,
        "margin_history": margin_history,
        "category_matrix": category_matrix,
        "trend_20d": trend_20d,
        "tail_5d_matrix": tail_5d_matrix,
        "briefing": briefing,
    }


def export_static_site(
    storage: ETFStorage,
    docs_dir: Path = DOCS_DIR,
    history_days: int = 15,
) -> Dict[str, Path]:
    """Exports static index.html and data/dashboard_data.json for GitHub Pages / zero-server browsing."""
    docs_dir = Path(docs_dir)
    data_dir = docs_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    dates = storage.get_recent_signal_dates(limit=history_days)
    with storage.batch_session():
        pre_static = {
            "holdings": compare_latest_holdings(storage),
            "etf_structure": compare_etf_holder_structure(storage),
            "etf_top10": compare_etf_top10_holdings(storage),
        }
        snapshots_by_date: Dict[str, Any] = {}
        for dt in dates:
            snapshots_by_date[dt] = _build_full_snapshot_impl(
                storage, dt, persist=False, precomputed_static=pre_static
            )

    shared_bundle: Dict[str, Any] = {}
    if dates:
        lat_snap = snapshots_by_date[dates[0]]
        lat_ma = lat_snap.get("macro_anchors") or {}
        shared_bundle = {
            "holdings": pre_static["holdings"],
            "etf_structure": pre_static["etf_structure"],
            "etf_top10": pre_static["etf_top10"],
            "monthly_cap_m2_series": lat_ma.get("monthly_cap_m2_series") or [],
            "landmarks": lat_ma.get("landmarks") or [],
        }
        # Strip identical static tables from older historical dates (latest_date retains full copy for compatibility)
        for older_dt in dates[1:]:
            osnap = snapshots_by_date[older_dt]
            osnap.pop("holdings", None)
            osnap.pop("etf_structure", None)
            osnap.pop("etf_top10", None)
            if isinstance(osnap.get("macro_anchors"), dict):
                osnap["macro_anchors"] = {
                    k: v
                    for k, v in osnap["macro_anchors"].items()
                    if k not in ("monthly_cap_m2_series", "landmarks")
                }

    cst_tz = timezone(timedelta(hours=8))
    generated_at = datetime.now(cst_tz).strftime("%Y-%m-%d %H:%M:%S CST")
    full_bundle = {
        "generated_at": generated_at,
        "latest_date": dates[0] if dates else None,
        "dates": dates,
        "shared": shared_bundle,
        "snapshots_by_date": snapshots_by_date,
    }
    json_path = data_dir / "dashboard_data.json"
    json_path.write_text(
        json.dumps(full_bundle, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # Embed latest 1 day inside index.html so direct file:// opening also renders immediately without bloating HTML
    fallback_dates = dates[:1]
    fallback_bundle = {
        "generated_at": generated_at,
        "latest_date": dates[0] if dates else None,
        "dates": fallback_dates,
        "shared": shared_bundle,
        "snapshots_by_date": {dt: snapshots_by_date[dt] for dt in fallback_dates},
    }
    html_path = docs_dir / "index.html"
    html_path.write_text(render_dashboard_html(fallback_bundle), encoding="utf-8")
    guide_path = docs_dir / "guide.html"
    guide_path.write_text(render_guide_html(), encoding="utf-8")
    return {"html": html_path, "guide": guide_path, "json": json_path}


def start_dashboard_server(db_path: Path, host: str = "127.0.0.1", port: int = 8765) -> None:
    storage = ETFStorage(db_path)

    class Handler(BaseHTTPRequestHandler):
        def _send_json(self, obj: Any, status: int = 200) -> None:
            raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if parsed.path in ("/", "/index.html"):
                raw = render_dashboard_html().encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return

            if parsed.path == "/guide.html":
                raw = render_guide_html().encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return

            if parsed.path == "/api/dates":
                self._send_json({"dates": storage.get_recent_signal_dates(30)})
                return

            if parsed.path == "/api/snapshot":
                qs = parse_qs(parsed.query)
                dt = (qs.get("date") or [storage.get_latest_trade_date() or ""])[0]
                if not dt:
                    self._send_json({"error": "数据库暂无行情数据"}, status=404)
                    return
                # Read-only evaluation so concurrent HTTP GETs never contend on SQLite writes
                self._send_json(build_full_snapshot(storage, dt, persist=False))
                return

            self.send_error(404, "Not Found")

        def log_message(self, format: str, *args: Any) -> None:
            return

    server = ThreadingHTTPServer((host, port), Handler)
    print(f"国家队 ETF 三合一看板 v3.2 已启动：http://{host}:{port} （按 Ctrl+C 停止）")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
