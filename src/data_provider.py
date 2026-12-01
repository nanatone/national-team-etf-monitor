"""Data ingestion adapters (v3.1): Tushare Pro (SDK or zero-dep HTTP API), MCP JSON normalizer, and offline demo."""

import json
import os
import re
import sys
import time
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from .config import (
    ALL_ETF_POOL,
    BENCHMARK_HOLDINGS_STOCKS,
    CORE_ETF_POOL,
    DEFAULT_LOOKBACK_DAYS,
    DEFAULT_TUSHARE_RETRIES,
    DEFAULT_TUSHARE_SLEEP_SEC,
    ETF_MAP,
)
from .env_loader import load_dotenv
from .holdings import filter_national_team_holdings


TUSHARE_HTTP_ENDPOINT = "http://api.tushare.pro"


def _to_float(val: Any) -> Optional[float]:
    if val is None or val == "":
        return None
    try:
        f = float(val)
        return None if f != f else f  # reject NaN
    except (TypeError, ValueError):
        return None


def _norm_date(val: Any) -> str:
    return str(val or "").strip().replace("-", "")[:8]


def _norm_hhmm(val: Any) -> str:
    s = str(val or "").strip()
    if " " in s:
        s = s.split(" ")[-1]
    if len(s) >= 5 and ":" in s:
        return s[:5]
    if len(s) == 6 and s.isdigit():
        return f"{s[:2]}:{s[2:4]}"
    return s


class TushareHTTPClient:
    """Zero-dependency Tushare Pro HTTP JSON client (used automatically if tushare SDK is not installed)."""

    def __init__(self, token: str, endpoint: str = TUSHARE_HTTP_ENDPOINT, timeout: int = 12):
        self.token = token.strip()
        self.endpoint = endpoint
        self.timeout = timeout

    def query(
        self, api_name: str, fields: str = "", **params: Any
    ) -> List[Dict[str, Any]]:
        clean_params = {k: v for k, v in params.items() if v is not None and v != ""}
        body = json.dumps(
            {
                "api_name": api_name,
                "token": self.token,
                "params": clean_params,
                "fields": fields,
            },
            ensure_ascii=False,
        ).encode("utf-8")
        req = urllib.request.Request(
            self.endpoint,
            data=body,
            headers={"Content-Type": "application/json; charset=utf-8"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        code = payload.get("code", 0)
        if code != 0:
            raise RuntimeError(f"Tushare API {api_name} error ({code}): {payload.get('msg', 'unknown')}")
        data = payload.get("data") or {}
        cols = data.get("fields") or []
        items = data.get("items") or []
        return [dict(zip(cols, row)) for row in items]


def _build_tushare_caller(token: str) -> Tuple[Callable[..., List[Dict[str, Any]]], str]:
    """Returns (query_fn, backend_name). Prefers installed tushare SDK, falls back to stdlib HTTP client."""
    try:
        import tushare as ts  # type: ignore

        pro = ts.pro_api(token)

        def _sdk_query(api_name: str, fields: str = "", **params: Any) -> List[Dict[str, Any]]:
            fn = getattr(pro, api_name)
            kwargs = {k: v for k, v in params.items() if v is not None and v != ""}
            if fields:
                kwargs["fields"] = fields
            df = fn(**kwargs)
            if df is None or getattr(df, "empty", True):
                return []
            return df.to_dict(orient="records")

        return _sdk_query, "tushare-sdk"
    except ImportError:
        client = TushareHTTPClient(token)
        return client.query, "tushare-http-stdlib"


def _call_with_retry(
    query_fn: Callable[..., List[Dict[str, Any]]],
    api_name: str,
    retries: int = DEFAULT_TUSHARE_RETRIES,
    sleep_sec: float = DEFAULT_TUSHARE_SLEEP_SEC,
    **params: Any,
) -> List[Dict[str, Any]]:
    last_exc: Optional[Exception] = None
    for attempt in range(max(1, retries)):
        try:
            if sleep_sec > 0:
                time.sleep(sleep_sec)
            return query_fn(api_name, **params)
        except Exception as exc:
            last_exc = exc
            msg = str(exc)
            # Fail fast on permission errors (no point retrying 40203)
            if "40203" in msg or "没有接口" in msg:
                raise
            if attempt + 1 < retries:
                # If rate-limited per minute, back off slightly longer before one retry
                backoff = 5.0 if ("每分钟" in msg or "频率" in msg) else max(0.5, sleep_sec * (2 ** (attempt + 1)))
                time.sleep(backoff)
    assert last_exc is not None
    raise last_exc


def normalize_mcp_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Normalizes both canonical schema JSON and raw Tushare MCP records into storage-ready rows."""
    warnings: List[str] = []

    # 1. Daily rows (+ nav alias unit_nav)
    daily_map: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for r in payload.get("daily", []):
        code = str(r.get("ts_code") or "").strip()
        dt = _norm_date(r.get("trade_date"))
        if not code or not dt:
            continue
        daily_map[(code, dt)] = {
            "ts_code": code,
            "trade_date": dt,
            "open": _to_float(r.get("open")),
            "high": _to_float(r.get("high")),
            "low": _to_float(r.get("low")),
            "close": _to_float(r.get("close")),
            "pre_close": _to_float(r.get("pre_close")),
            "pct_chg": _to_float(r.get("pct_chg")),
            "vol": _to_float(r.get("vol")),
            "amount": _to_float(r.get("amount")),
            "nav": _to_float(r.get("nav") if r.get("nav") is not None else r.get("unit_nav")),
        }

    # Optional separate nav rows (e.g. raw Tushare fund_nav records)
    for r in payload.get("navs", []):
        code = str(r.get("ts_code") or "").strip()
        dt = _norm_date(r.get("nav_date") or r.get("trade_date") or r.get("end_date"))
        nav_val = _to_float(r.get("unit_nav") if r.get("unit_nav") is not None else r.get("nav"))
        if code and dt and nav_val is not None and (code, dt) in daily_map:
            daily_map[(code, dt)]["nav"] = nav_val

    # 2. Share rows (supports fd_share or etf_share_size.total_share, and backfills nav into daily)
    share_rows: List[Dict[str, Any]] = []
    for r in payload.get("shares", []):
        code = str(r.get("ts_code") or "").strip()
        dt = _norm_date(r.get("trade_date") or r.get("ann_date"))
        fd_share = _to_float(r.get("fd_share") if r.get("fd_share") is not None else r.get("total_share"))
        if not code or not dt or fd_share is None:
            continue
        total_size = _to_float(r.get("total_size"))
        share_rows.append({
            "ts_code": code,
            "trade_date": dt,
            "fd_share": fd_share,
            "total_size": total_size,
        })
        nav_val = _to_float(r.get("nav") if r.get("nav") is not None else r.get("unit_nav"))
        if nav_val is not None and (code, dt) in daily_map and daily_map[(code, dt)].get("nav") is None:
            daily_map[(code, dt)]["nav"] = nav_val

    # 3. Intraday snapshots (supports trade_time / amount aliases)
    intraday_rows: List[Dict[str, Any]] = []
    for r in payload.get("intraday_snapshots", []):
        code = str(r.get("ts_code") or "").strip()
        dt = _norm_date(r.get("trade_date"))
        snap_t = _norm_hhmm(r.get("snapshot_time") or r.get("trade_time"))
        cum_amt = _to_float(r.get("cum_amount") if r.get("cum_amount") is not None else r.get("amount"))
        if not code or not dt or not snap_t or cum_amt is None:
            continue
        intraday_rows.append({
            "ts_code": code,
            "trade_date": dt,
            "snapshot_time": snap_t,
            "cum_amount": cum_amt,
            "price": _to_float(r.get("price") if r.get("price") is not None else r.get("close")),
            "iopv": _to_float(r.get("iopv")),
        })

    # 4. Margin rows (supports pre-converted *_yi OR raw Tushare margin rows in yuan aggregated across exchanges)
    margin_rows: List[Dict[str, Any]] = []
    raw_margin_by_date: Dict[str, Dict[str, Any]] = defaultdict(
        lambda: {"rzrqye": 0.0, "rzye": 0.0, "rqye": 0.0, "exchanges": set()}
    )
    for r in payload.get("margin", []):
        dt = _norm_date(r.get("trade_date"))
        if not dt:
            continue
        if r.get("rzrqye_yi") is not None:
            margin_rows.append({
                "trade_date": dt,
                "rzrqye_yi": _to_float(r.get("rzrqye_yi")),
                "rzye_yi": _to_float(r.get("rzye_yi")),
                "rqye_yi": _to_float(r.get("rqye_yi")),
            })
        elif r.get("rzrqye") is not None:
            raw_margin_by_date[dt]["rzrqye"] += _to_float(r.get("rzrqye")) or 0.0
            raw_margin_by_date[dt]["rzye"] += _to_float(r.get("rzye")) or 0.0
            raw_margin_by_date[dt]["rqye"] += _to_float(r.get("rqye")) or 0.0
            ex = str(r.get("exchange_id") or "").upper()
            if ex:
                raw_margin_by_date[dt]["exchanges"].add(ex)
    for dt, vals in sorted(raw_margin_by_date.items()):
        exchanges = vals["exchanges"]
        if exchanges and not {"SSE", "SZSE"}.issubset(exchanges):
            warnings.append(f"margin {dt} 仅含 {sorted(exchanges)} 交易所（数据未齐），已跳过以防两融骤降误报")
            continue
        margin_rows.append({
            "trade_date": dt,
            "rzrqye_yi": round(vals["rzrqye"] / 1e8, 2),
            "rzye_yi": round(vals["rzye"] / 1e8, 2),
            "rqye_yi": round(vals["rqye"] / 1e8, 2),
        })

    # 5. Holdings rows
    holdings_rows = filter_national_team_holdings(payload.get("holdings", []))

    # 6. ETF holder structure rows (institutional vs retail split)
    struct_rows: List[Dict[str, Any]] = []
    for r in payload.get("etf_holder_structure", []):
        code = str(r.get("ts_code") or "").strip()
        period = _norm_date(r.get("report_period") or r.get("FSRQ"))
        if code and period:
            struct_rows.append({
                "report_period": period,
                "ts_code": code,
                "inst_pct": _to_float(r.get("inst_pct") if r.get("inst_pct") is not None else r.get("JGBL")),
                "retail_pct": _to_float(r.get("retail_pct") if r.get("retail_pct") is not None else r.get("GRBL")),
                "internal_pct": _to_float(r.get("internal_pct") if r.get("internal_pct") is not None else r.get("NBBL")),
                "total_share_yi": _to_float(r.get("total_share_yi")),
            })

    daily_rows = sorted(daily_map.values(), key=lambda x: (x["ts_code"], x["trade_date"]))
    if not daily_rows and not intraday_rows:
        warnings.append("输入 JSON 中既无 daily 也无 intraday_snapshots 行情数据")

    return {
        "daily": daily_rows,
        "shares": share_rows,
        "intraday_snapshots": intraday_rows,
        "margin": margin_rows,
        "holdings": holdings_rows,
        "etf_holder_structure": struct_rows,
        "etf_top10_holdings": filter_national_team_holdings(payload.get("etf_top10_holdings", [])),
        "warnings": warnings,
    }


def load_from_mcp_json(json_path: Path) -> Dict[str, Any]:
    """Loads & normalizes daily, share, intraday_snapshots, margin, and holdings rows from Tushare MCP JSON."""
    payload = json.loads(Path(json_path).read_text(encoding="utf-8-sig"))
    return normalize_mcp_payload(payload)


def _http_get_json(url: str, headers: Optional[Dict[str, str]] = None, timeout: int = 8) -> Any:
    req = urllib.request.Request(
        url,
        headers=headers or {"User-Agent": "Mozilla/5.0", "Referer": "https://fund.eastmoney.com/"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _eastmoney_secid(ts_code: str) -> str:
    num, market = ts_code.split(".")
    return f"{'1' if market.upper() == 'SH' else '0'}.{num}"


def _fetch_daily_from_eastmoney_kline(ts_code: str, lookback_days: int = 40) -> List[Dict[str, Any]]:
    """Zero-dependency free daily OHLCV fallback via Eastmoney K-line API."""
    lmt = max(25, int(lookback_days * 0.78) + 10)
    url = (
        "https://push2his.eastmoney.com/api/qt/stock/kline/get"
        f"?secid={_eastmoney_secid(ts_code)}"
        "&fields1=f1,f2,f3,f4,f5,f6"
        "&fields2=f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61"
        f"&klt=101&fqt=0&end=20500101&lmt={lmt}"
    )
    data = _http_get_json(url, timeout=8)
    klines = (data.get("data") or {}).get("klines") or []
    rows: List[Dict[str, Any]] = []
    prev_close: Optional[float] = None
    for line in klines:
        parts = str(line).split(",")
        if len(parts) < 9:
            continue
        dt = _norm_date(parts[0])
        open_px = _to_float(parts[1])
        close_px = _to_float(parts[2])
        high_px = _to_float(parts[3])
        low_px = _to_float(parts[4])
        vol = _to_float(parts[5])
        amt_yuan = _to_float(parts[6])
        pct_chg = _to_float(parts[8])
        amt_thousand = round(amt_yuan / 1000.0, 2) if amt_yuan is not None else None
        rows.append({
            "ts_code": ts_code,
            "trade_date": dt,
            "open": open_px,
            "high": high_px,
            "low": low_px,
            "close": close_px,
            "pre_close": prev_close,
            "pct_chg": pct_chg,
            "vol": vol,
            "amount": amt_thousand,
            "nav": None,
        })
        if close_px is not None:
            prev_close = close_px
    return rows


def _fetch_nav_from_eastmoney(ts_code: str, page_size: int = 15) -> Dict[str, float]:
    """Zero-dependency free ETF official NAV fallback via Eastmoney lsjz API."""
    code = ts_code.split(".")[0]
    url = f"https://api.fund.eastmoney.com/f10/lsjz?fundCode={code}&pageIndex=1&pageSize={page_size}"
    data = _http_get_json(
        url,
        headers={"User-Agent": "Mozilla/5.0", "Referer": "https://fundf10.eastmoney.com/"},
        timeout=8,
    )
    items = ((data.get("Data") or {}).get("LSJZList")) or []
    out: Dict[str, float] = {}
    for rec in items:
        dt = _norm_date(rec.get("FSRQ"))
        nav = _to_float(rec.get("DWJZ"))
        if dt and nav is not None and nav > 0:
            out[dt] = nav
    return out


def _fetch_margin_from_eastmoney(limit: int = 250) -> List[Dict[str, Any]]:
    """Zero-dependency free market-wide SSE+SZSE margin balance fallback via Eastmoney DataCenter."""
    url = (
        "https://datacenter-web.eastmoney.com/api/data/v1/get"
        "?reportName=RPTA_WEB_MARGIN_DAILYTRADE&columns=ALL"
        f"&sortColumns=STATISTICS_DATE&sortTypes=-1&pageSize={limit}"
    )
    data = _http_get_json(url, timeout=8)
    items = ((data.get("result") or {}).get("data")) or []
    rows: List[Dict[str, Any]] = []
    for rec in reversed(items):
        dt = _norm_date(rec.get("STATISTICS_DATE"))
        total_yi = _to_float(rec.get("MARGIN_BALANCE"))
        if not dt or total_yi is None:
            continue
        rows.append({
            "trade_date": dt,
            "rzrqye_yi": round(total_yi, 2),
            "rzye_yi": round(_to_float(rec.get("FIN_BALANCE")) or 0.0, 2) if rec.get("FIN_BALANCE") is not None else None,
            "rqye_yi": round(_to_float(rec.get("LOAN_BALANCE")) or 0.0, 2) if rec.get("LOAN_BALANCE") is not None else None,
        })
    return rows


def fetch_etf_holder_structure(
    all_codes: Optional[List[str]] = None,
) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Fetches semi-annual/annual institutional vs retail holder structure concurrently."""
    codes = all_codes or [inst.ts_code for inst in ALL_ETF_POOL]
    rows: List[Dict[str, Any]] = []
    warnings: List[str] = []

    def _one(ts_code: str) -> Tuple[List[Dict[str, Any]], Optional[str]]:
        code = ts_code.split(".")[0]
        url = (
            f"https://fundmobapi.eastmoney.com/FundMApi/FundHolderStructure.ashx"
            f"?FCODE={code}&deviceid=Wap&plat=Wap&product=EFund&version=2.0.0"
        )
        try:
            data = _http_get_json(url, timeout=8)
            out: List[Dict[str, Any]] = []
            for rec in (data.get("Datas") or [])[:4]:
                period = _norm_date(rec.get("FSRQ"))
                zfe = _to_float(rec.get("ZFE"))
                if not period:
                    continue
                out.append({
                    "report_period": period,
                    "ts_code": ts_code,
                    "inst_pct": _to_float(rec.get("JGBL")),
                    "retail_pct": _to_float(rec.get("GRBL")),
                    "internal_pct": _to_float(rec.get("NBBL")),
                    "total_share_yi": round(zfe / 1e8, 2) if zfe is not None else None,
                })
            return out, None
        except Exception as exc:
            return [], f"{ts_code} ETF持有人结构拉取失败: {exc}"

    with ThreadPoolExecutor(max_workers=min(8, max(1, len(codes)))) as pool:
        for part_rows, warn in pool.map(_one, codes):
            rows.extend(part_rows)
            if warn:
                warnings.append(warn)
    return rows, warnings


def fetch_recent_intraday_from_tencent(
    all_codes: Optional[List[str]] = None,
    pre_cutoff: str = "14:35",
    end_target: str = "14:55",
) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Backfills recent 5 trading days' 14:30 & 14:55 cumulative turnover snapshots concurrently (core broad ETFs by default)."""
    codes = all_codes or [inst.ts_code for inst in CORE_ETF_POOL]
    pre_hhmm = pre_cutoff.replace(":", "")
    end_hhmm = end_target.replace(":", "")
    snapshots: List[Dict[str, Any]] = []
    warnings: List[str] = []

    def _one_intraday(ts_code: str) -> Tuple[List[Dict[str, Any]], Optional[str]]:
        num, market = ts_code.split(".")
        sym = f"{market.lower()}{num}"
        url = f"https://web.ifzq.gtimg.cn/appstock/app/day/query?code={sym}"
        out: List[Dict[str, Any]] = []
        try:
            payload = _http_get_json(url, timeout=8)
            days = (((payload.get("data") or {}).get(sym)) or {}).get("data") or []
            for day_entry in days:
                dt = _norm_date(day_entry.get("date"))
                if not dt:
                    continue
                pre_pick: Optional[Tuple[str, float, Optional[float]]] = None
                end_pick: Optional[Tuple[str, float, Optional[float]]] = None
                for raw_line in day_entry.get("data") or []:
                    parts = str(raw_line).split()
                    if len(parts) < 4:
                        continue
                    t_raw = parts[0]
                    px = _to_float(parts[1])
                    amt_yuan = _to_float(parts[3])
                    if amt_yuan is None:
                        continue
                    amt_thousand = round(amt_yuan / 1000.0, 2)
                    if t_raw <= pre_hhmm:
                        pre_pick = (t_raw, amt_thousand, px)
                    if t_raw <= end_hhmm:
                        end_pick = (t_raw, amt_thousand, px)
                if pre_pick:
                    out.append({
                        "ts_code": ts_code,
                        "trade_date": dt,
                        "snapshot_time": "14:30",
                        "cum_amount": pre_pick[1],
                        "price": pre_pick[2],
                        "iopv": None,
                    })
                if end_pick and (not pre_pick or end_pick[0] > pre_pick[0]):
                    out.append({
                        "ts_code": ts_code,
                        "trade_date": dt,
                        "snapshot_time": end_target,
                        "cum_amount": end_pick[1],
                        "price": end_pick[2],
                        "iopv": None,
                    })
            return out, None
        except Exception as exc:
            return [], f"{ts_code} 腾讯5日分钟切片拉取失败: {exc}"

    with ThreadPoolExecutor(max_workers=min(10, max(1, len(codes)))) as pool:
        for part_snaps, warn in pool.map(_one_intraday, codes):
            snapshots.extend(part_snaps)
            if warn:
                warnings.append(warn)

    return snapshots, warnings


def _require_tushare_token() -> str:
    load_dotenv()
    token = os.getenv("TUSHARE_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "未检测到 TUSHARE_TOKEN 环境变量（支持在项目根目录 .env 中配置）。"
            "若使用 Codex/Antigravity 挂载的 Tushare MCP，可改用 --mode mcp-import 导入 JSON。"
        )
    return token


def fetch_from_tushare_sdk(
    end_date: str,
    lookback_days: int = DEFAULT_LOOKBACK_DAYS,
    sleep_sec: Optional[float] = None,
    max_retries: int = DEFAULT_TUSHARE_RETRIES,
    include_holdings: bool = False,
    include_etf_structure: bool = True,
    include_intraday_backfill: bool = False,
    include_etf_pdf: bool = False,
    full_macro_history: bool = False,
    storage: Optional[Any] = None,
) -> Dict[str, Any]:
    """Fetches daily OHLCV, ETF shares, NAV fallback, margin, and optional holdings via Tushare + free fallbacks."""
    token = _require_tushare_token()
    if sleep_sec is None:
        sleep_sec = float(os.getenv("TUSHARE_SLEEP_SEC", str(DEFAULT_TUSHARE_SLEEP_SEC)))

    query_fn, backend = _build_tushare_caller(token)
    end_dt = datetime.strptime(_norm_date(end_date), "%Y%m%d")
    start_str = (end_dt - timedelta(days=lookback_days)).strftime("%Y%m%d")
    end_str = end_dt.strftime("%Y%m%d")
    share_start_str = (end_dt - timedelta(days=max(20, min(lookback_days, 45)))).strftime("%Y%m%d")

    daily_map: Dict[Tuple[str, str], Dict[str, Any]] = {}
    share_rows: List[Dict[str, Any]] = []
    margin_rows: List[Dict[str, Any]] = []
    holding_rows: List[Dict[str, Any]] = []
    intraday_rows: List[Dict[str, Any]] = []
    etf_structure_rows: List[Dict[str, Any]] = []
    etf_top10_rows: List[Dict[str, Any]] = []
    warnings: List[str] = []

    pool_codes = [inst.ts_code for inst in ALL_ETF_POOL]
    n_pool = len(pool_codes)
    cov = (
        storage.get_date_coverage(pool_codes, (end_dt - timedelta(days=20)).strftime("%Y%m%d"))
        if (storage is not None and lookback_days <= 60)
        else {"min_history_days": 0}
    )

    if cov.get("min_history_days", 0) >= 200:
        # ==================== FAST BATCH-BY-DATE INCREMENTAL PATH (~6-10s instead of 130s) ====================
        cal_start = (end_dt - timedelta(days=20)).strftime("%Y%m%d")
        recent_tdates: List[str] = []
        try:
            cal_recs = _call_with_retry(
                query_fn, "index_dailybasic", retries=max_retries, sleep_sec=0.05,
                ts_code="000300.SH", start_date=cal_start, end_date=end_str, fields="trade_date",
            )
            recent_tdates = sorted({_norm_date(r.get("trade_date")) for r in cal_recs if r.get("trade_date")})
        except Exception:
            recent_tdates = sorted(cov["daily_counts"].keys())
        if end_dt.weekday() < 5 and end_str not in recent_tdates:
            recent_tdates.append(end_str)

        cand_dates = recent_tdates[-6:]
        need_daily = [dt for dt in cand_dates if cov["daily_counts"].get(dt, 0) < n_pool]
        need_shares = [dt for dt in cand_dates if cov["share_counts"].get(dt, 0) < n_pool]
        print(
            f"[sdk-eod 极速批量增量] 日线待更={need_daily or '已最新'}，份额待更={need_shares or '已最新'}...",
            file=sys.stderr, flush=True,
        )

        for dt in need_daily:
            try:
                d_recs = _call_with_retry(
                    query_fn, "fund_daily", retries=max_retries, sleep_sec=0.08, trade_date=dt,
                )
                for rec in d_recs:
                    code = str(rec.get("ts_code") or "").strip()
                    if code not in ETF_MAP:
                        continue
                    daily_map[(code, dt)] = {
                        "ts_code": code,
                        "trade_date": dt,
                        "open": _to_float(rec.get("open")),
                        "high": _to_float(rec.get("high")),
                        "low": _to_float(rec.get("low")),
                        "close": _to_float(rec.get("close")),
                        "pre_close": _to_float(rec.get("pre_close")),
                        "pct_chg": _to_float(rec.get("pct_chg")),
                        "vol": _to_float(rec.get("vol")),
                        "amount": _to_float(rec.get("amount")),
                        "nav": None,
                    }
            except Exception as exc:
                warnings.append(f"批量 fund_daily({dt}) 降级: {exc}")

            if dt == end_str and end_dt.weekday() < 5:
                missing_today = [c for c in pool_codes if (c, dt) not in daily_map and (c, dt) not in cov["daily_pairs"]]
                if missing_today:
                    try:
                        spot_daily, _ = _fetch_intraday_from_eastmoney_spot(missing_today, dt, "15:00")
                        for r in spot_daily:
                            if r["trade_date"] == dt:
                                daily_map[(r["ts_code"], dt)] = r
                    except Exception:
                        pass

        known_daily_pairs = set(cov["daily_pairs"]) | set(daily_map.keys())
        for dt in need_shares:
            got_codes = set()
            try:
                es_recs = _call_with_retry(
                    query_fn, "etf_share_size", retries=max_retries, sleep_sec=0.08, trade_date=dt,
                )
                for rec in es_recs:
                    code = str(rec.get("ts_code") or "").strip()
                    if code not in ETF_MAP:
                        continue
                    fd_share = _to_float(rec.get("total_share") if rec.get("total_share") is not None else rec.get("fd_share"))
                    raw_size = _to_float(rec.get("total_size"))
                    if fd_share is None:
                        continue
                    got_codes.add(code)
                    total_size_yi = round(raw_size / 1e4, 2) if raw_size is not None else None
                    share_rows.append({"ts_code": code, "trade_date": dt, "fd_share": fd_share, "total_size": total_size_yi})
                    nav_val = round(raw_size / fd_share, 4) if (raw_size is not None and fd_share > 0) else None
                    if nav_val is not None:
                        if (code, dt) in daily_map:
                            daily_map[(code, dt)]["nav"] = nav_val
                        elif (code, dt) in known_daily_pairs:
                            daily_map[(code, dt)] = {"ts_code": code, "trade_date": dt, "nav": nav_val}
            except Exception as exc:
                warnings.append(f"批量 etf_share_size({dt}) 降级: {exc}")

            if 0 < len(got_codes) < n_pool or not got_codes:
                try:
                    fs_recs = _call_with_retry(
                        query_fn, "fund_share", retries=max_retries, sleep_sec=0.08, trade_date=dt,
                    )
                    for rec in fs_recs:
                        code = str(rec.get("ts_code") or "").strip()
                        if code not in ETF_MAP or code in got_codes:
                            continue
                        fd_share = _to_float(rec.get("fd_share"))
                        if fd_share is not None:
                            got_codes.add(code)
                            share_rows.append({"ts_code": code, "trade_date": dt, "fd_share": fd_share, "total_size": None})
                except Exception as exc:
                    warnings.append(f"批量 fund_share({dt}) 降级: {exc}")

        # Parallel Eastmoney NAV top-up ONLY for ETFs (e.g. 4 cross-border QDIIs) still missing recent NAVs
        nav_candidates = sorted(
            set(cov["missing_nav_codes"]) | {c for (c, _), r in daily_map.items() if r.get("nav") is None}
        )
        if nav_candidates:
            def _fetch_one_nav(c: str) -> Tuple[str, Dict[str, float]]:
                try:
                    return c, _fetch_nav_from_eastmoney(c, page_size=10)
                except Exception:
                    return c, {}

            with ThreadPoolExecutor(max_workers=min(8, len(nav_candidates))) as pool:
                for code, em_navs in pool.map(_fetch_one_nav, nav_candidates):
                    for dt, nav_val in em_navs.items():
                        if (code, dt) in daily_map and daily_map[(code, dt)].get("nav") is None:
                            daily_map[(code, dt)]["nav"] = nav_val
                        elif (code, dt) in known_daily_pairs:
                            daily_map[(code, dt)] = {"ts_code": code, "trade_date": dt, "nav": nav_val}
    else:
        # ==================== COLD-START / FULL-LOOKBACK PER-ETF PATH ====================
        total_etfs = len(ALL_ETF_POOL)
        for idx, inst in enumerate(ALL_ETF_POOL, start=1):
            print(f"[sdk-eod {idx}/{total_etfs}] 拉取 {inst.ts_code} ({inst.name})...", file=sys.stderr, flush=True)
            # 1. Daily OHLCV (Tushare primary, Eastmoney K-line fallback)
            d_recs: List[Dict[str, Any]] = []
            try:
                d_recs = _call_with_retry(
                    query_fn, "fund_daily", retries=max_retries, sleep_sec=sleep_sec,
                    ts_code=inst.ts_code, start_date=start_str, end_date=end_str,
                )
            except Exception as exc:
                warnings.append(f"{inst.ts_code} Tushare fund_daily 降级至东财日线: {exc}")

            if d_recs:
                for rec in d_recs:
                    dt = _norm_date(rec.get("trade_date"))
                    if not dt:
                        continue
                    daily_map[(inst.ts_code, dt)] = {
                        "ts_code": inst.ts_code,
                        "trade_date": dt,
                        "open": _to_float(rec.get("open")),
                        "high": _to_float(rec.get("high")),
                        "low": _to_float(rec.get("low")),
                        "close": _to_float(rec.get("close")),
                        "pre_close": _to_float(rec.get("pre_close")),
                        "pct_chg": _to_float(rec.get("pct_chg")),
                        "vol": _to_float(rec.get("vol")),
                        "amount": _to_float(rec.get("amount")),
                        "nav": None,
                    }
                if end_dt.weekday() < 5 and (inst.ts_code, end_str) not in daily_map:
                    try:
                        for rec in _fetch_daily_from_eastmoney_kline(inst.ts_code, 10):
                            if rec["trade_date"] <= end_str and (inst.ts_code, rec["trade_date"]) not in daily_map:
                                daily_map[(inst.ts_code, rec["trade_date"])] = rec
                    except Exception:
                        pass
            else:
                try:
                    for rec in _fetch_daily_from_eastmoney_kline(inst.ts_code, lookback_days):
                        if rec["trade_date"] <= end_str:
                            daily_map[(inst.ts_code, rec["trade_date"])] = rec
                except Exception as exc:
                    warnings.append(f"{inst.ts_code} 东财日线兜底失败: {exc}")
                    continue

            # 2. Primary market shares: prefer etf_share_size (has nav), fallback to fund_share
            s_recs: List[Dict[str, Any]] = []
            used_etf_share_size = False
            try:
                s_recs = _call_with_retry(
                    query_fn, "etf_share_size", retries=max_retries, sleep_sec=sleep_sec,
                    ts_code=inst.ts_code, start_date=share_start_str, end_date=end_str,
                )
                used_etf_share_size = len(s_recs) > 0
            except Exception as exc:
                warnings.append(f"{inst.ts_code} etf_share_size 降级至 fund_share: {exc}")

            if not s_recs:
                try:
                    s_recs = _call_with_retry(
                        query_fn, "fund_share", retries=max_retries, sleep_sec=sleep_sec,
                        ts_code=inst.ts_code, start_date=share_start_str, end_date=end_str,
                    )
                except Exception as exc:
                    warnings.append(f"{inst.ts_code} fund_share 失败: {exc}")

            nav_filled_dates = set()
            for rec in s_recs:
                dt = _norm_date(rec.get("trade_date"))
                fd_share = _to_float(rec.get("fd_share") if rec.get("fd_share") is not None else rec.get("total_share"))
                raw_size = _to_float(rec.get("total_size"))
                if dt and fd_share is not None:
                    total_size_yi = round(raw_size / 1e4, 2) if (used_etf_share_size and raw_size is not None) else raw_size
                    share_rows.append({
                        "ts_code": inst.ts_code,
                        "trade_date": dt,
                        "fd_share": fd_share,
                        "total_size": total_size_yi,
                    })
                nav_val = _to_float(rec.get("nav"))
                if nav_val is None and used_etf_share_size and raw_size is not None and fd_share and fd_share > 0:
                    nav_val = round(raw_size / fd_share, 4)
                if dt and nav_val is not None and (inst.ts_code, dt) in daily_map:
                    daily_map[(inst.ts_code, dt)]["nav"] = nav_val
                    nav_filled_dates.add(dt)

            # 3. NAV fallback via fund_nav -> Eastmoney lsjz if recent daily rows still lack nav
            recent_dates = sorted([dt for (c, dt) in daily_map if c == inst.ts_code])[-5:]
            if any(daily_map[(inst.ts_code, dt)].get("nav") is None for dt in recent_dates):
                try:
                    n_recs = _call_with_retry(
                        query_fn, "fund_nav", retries=max_retries, sleep_sec=sleep_sec,
                        ts_code=inst.ts_code, start_date=share_start_str, end_date=end_str,
                    )
                    for rec in n_recs:
                        dt = _norm_date(rec.get("nav_date") or rec.get("end_date"))
                        unit_nav = _to_float(rec.get("unit_nav"))
                        if dt and unit_nav is not None and (inst.ts_code, dt) in daily_map:
                            if daily_map[(inst.ts_code, dt)]["nav"] is None:
                                daily_map[(inst.ts_code, dt)]["nav"] = unit_nav
                except Exception as exc:
                    warnings.append(f"{inst.ts_code} fund_nav 兜底失败: {exc}")
                if any(daily_map[(inst.ts_code, dt)].get("nav") is None for dt in recent_dates):
                    try:
                        em_navs = _fetch_nav_from_eastmoney(inst.ts_code, page_size=15)
                        for dt, nav_val in em_navs.items():
                            if (inst.ts_code, dt) in daily_map and daily_map[(inst.ts_code, dt)]["nav"] is None:
                                daily_map[(inst.ts_code, dt)]["nav"] = nav_val
                    except Exception:
                        pass

    # 4. Market margin balance (Resonance risk gate; require both SSE and SZSE to avoid partial-day false drops)
    print("[sdk-eod] 拉取全市场两融余额 (margin)...", file=sys.stderr, flush=True)
    db_margin_cnt = storage.get_stats().get("margin_rows", 0) if storage is not None else 0
    try:
        margin_days = 15 if db_margin_cnt >= 200 else 45
        margin_start = (end_dt - timedelta(days=margin_days)).strftime("%Y%m%d")
        m_recs = _call_with_retry(
            query_fn, "margin", retries=max_retries, sleep_sec=0.08,
            start_date=margin_start, end_date=end_str,
        )
        by_dt: Dict[str, Dict[str, Any]] = defaultdict(
            lambda: {"rzrqye": 0.0, "rzye": 0.0, "rqye": 0.0, "exchanges": set()}
        )
        for rec in m_recs:
            dt = _norm_date(rec.get("trade_date"))
            if not dt:
                continue
            by_dt[dt]["rzrqye"] += _to_float(rec.get("rzrqye")) or 0.0
            by_dt[dt]["rzye"] += _to_float(rec.get("rzye")) or 0.0
            by_dt[dt]["rqye"] += _to_float(rec.get("rqye")) or 0.0
            ex = str(rec.get("exchange_id") or "").upper()
            if ex:
                by_dt[dt]["exchanges"].add(ex)
        for dt, vals in sorted(by_dt.items()):
            exchanges = vals["exchanges"]
            if exchanges and not {"SSE", "SZSE"}.issubset(exchanges):
                warnings.append(f"margin {dt} 仅公布 {sorted(exchanges)}（未含沪深两所），已自动跳过并使用上一完整交易日")
                continue
            margin_rows.append({
                "trade_date": dt,
                "rzrqye_yi": round(vals["rzrqye"] / 1e8, 2),
                "rzye_yi": round(vals["rzye"] / 1e8, 2),
                "rqye_yi": round(vals["rqye"] / 1e8, 2),
            })
    except Exception as exc:
        warnings.append(f"Tushare margin 降级至东财两融数据: {exc}")

    if not margin_rows:
        try:
            margin_rows = [r for r in _fetch_margin_from_eastmoney(limit=250) if r["trade_date"] <= end_str]
        except Exception as exc:
            warnings.append(f"东财两融兜底失败: {exc}")
    elif db_margin_cnt < 200 and len(margin_rows) < 200:
        try:
            existing_margin_dates = {r["trade_date"] for r in margin_rows}
            for r in _fetch_margin_from_eastmoney(limit=250):
                if r["trade_date"] <= end_str and r["trade_date"] not in existing_margin_dates:
                    margin_rows.append(r)
            margin_rows.sort(key=lambda x: x["trade_date"])
        except Exception:
            pass

    # 5. Optional A-share National Team top-10 holders (top10_holders)
    if include_holdings:
        print(f"[sdk-eod] 拉取标杆权重股国家队季报持仓 ({len(BENCHMARK_HOLDINGS_STOCKS)} 只)...", file=sys.stderr, flush=True)
        hold_start = (end_dt - timedelta(days=270)).strftime("%Y%m%d")
        raw_holders: List[Dict[str, Any]] = []
        for code, name in BENCHMARK_HOLDINGS_STOCKS:
            latest_px: Optional[float] = None
            try:
                px_recs = _call_with_retry(
                    query_fn, "daily", retries=max_retries, sleep_sec=sleep_sec,
                    ts_code=code, start_date=(end_dt - timedelta(days=14)).strftime("%Y%m%d"), end_date=end_str,
                )
                if px_recs:
                    px_recs.sort(key=lambda x: _norm_date(x.get("trade_date")))
                    latest_px = _to_float(px_recs[-1].get("close"))
            except Exception:
                pass
            try:
                h_recs = _call_with_retry(
                    query_fn, "top10_holders", retries=max_retries, sleep_sec=sleep_sec,
                    ts_code=code, start_date=hold_start, end_date=end_str,
                )
                # Sort by ann_date ascending so latest announcement overwrites older duplicates on upsert
                h_recs.sort(key=lambda x: (_norm_date(x.get("end_date")), _norm_date(x.get("ann_date"))))
                for rec in h_recs:
                    amt = _to_float(rec.get("hold_amount"))
                    mkv_raw = _to_float(rec.get("mkv"))
                    mkv_yi = (
                        round(mkv_raw / 1e8, 2)
                        if mkv_raw is not None
                        else (round(amt * latest_px / 1e8, 2) if (amt is not None and latest_px) else None)
                    )
                    raw_holders.append({
                        "report_period": _norm_date(rec.get("end_date")),
                        "ts_code": code,
                        "target_name": name,
                        "holder_name": rec.get("holder_name", ""),
                        "hold_amount": round(amt / 1e4, 2) if amt is not None else None,  # 股 -> 万股
                        "hold_ratio": _to_float(rec.get("hold_ratio")),
                        "mkv_yi": mkv_yi,
                    })
            except Exception as exc:
                warnings.append(f"{code} top10_holders 失败: {exc}")
        holding_rows = filter_national_team_holdings(raw_holders)

    # 6. ETF institutional vs retail holder structure (free Eastmoney FundMApi, semi-annual/annual)
    if include_etf_structure:
        print("[sdk-eod] 拉取 22 只监控 ETF 官方持有人结构（机构/个人比例）...", file=sys.stderr, flush=True)
        etf_structure_rows, struct_warns = fetch_etf_holder_structure()
        warnings.extend(struct_warns)

    # 6b. Optional official ETF annual/semi-annual report PDF top-10 holders (requires optional pypdf)
    if include_etf_pdf:
        print("[sdk-eod] 解析核心宽基 ETF 官方年报/中报 PDF 前十名持有人...", file=sys.stderr, flush=True)
        try:
            from .pdf_holdings import fetch_etf_top10_holdings_from_pdfs
            latest_px_map: Dict[str, float] = {}
            for r in sorted(daily_map.values(), key=lambda x: x["trade_date"]):
                if r.get("close"):
                    latest_px_map[r["ts_code"]] = float(r["close"])
            etf_top10_rows, pdf_warns = fetch_etf_top10_holdings_from_pdfs(latest_prices=latest_px_map)
            warnings.extend(pdf_warns)
        except (ImportError, RuntimeError) as exc:
            warnings.append(f"跳过 ETF PDF 前十大解析（请安装可选依赖 pypdf）: {exc}")
        except Exception as exc:
            warnings.append(f"ETF PDF 前十大持有人解析失败: {exc}")

    # 7. Optional 5-day 14:30/14:55 tail snapshot backfill via Tencent minute API
    if include_intraday_backfill:
        print("[sdk-eod] 回填近 5 日盘中尾盘切片快照 (14:30/14:55)...", file=sys.stderr, flush=True)
        intraday_rows, intra_warns = fetch_recent_intraday_from_tencent()
        warnings.extend(intra_warns)

    # 8. Macro-bottom anchors (12Y MktCap/M2, 3Y CSI300 ERP) & State Policy Radar
    print("[sdk-eod] 同步宏观测底标尺（总市值/M2、沪深300 ERP）与国家重大政策信号...", file=sys.stderr, flush=True)
    macro_rows: List[Dict[str, Any]] = []
    policy_rows: List[Dict[str, Any]] = []
    try:
        from .macro_policy import fetch_macro_and_policy_bundle
        macro_rows, policy_rows, mp_warns = fetch_macro_and_policy_bundle(
            end_str, query_fn=query_fn, full_history=full_macro_history
        )
        warnings.extend(mp_warns)
    except Exception as exc:
        warnings.append(f"宏观测底与政策雷达同步失败: {exc}")

    return {
        "backend": backend,
        "daily": sorted(daily_map.values(), key=lambda x: (x["ts_code"], x["trade_date"])),
        "shares": share_rows,
        "intraday_snapshots": intraday_rows,
        "margin": margin_rows,
        "holdings": holding_rows,
        "etf_holder_structure": etf_structure_rows,
        "etf_top10_holdings": etf_top10_rows,
        "macro_anchors": macro_rows,
        "policy_signals": policy_rows,
        "warnings": warnings,
    }


def _fetch_intraday_from_eastmoney_spot(
    all_codes: List[str], trade_date: str, snapshot_time: str
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Zero-dependency free real-time ETF quote + IOPV fallback via Eastmoney ulist.np API."""
    secid_to_ts: Dict[str, str] = {}
    secids: List[str] = []
    for code in all_codes:
        secid = _eastmoney_secid(code)
        secid_to_ts[code.split(".")[0]] = code
        secids.append(secid)

    url = (
        "https://push2.eastmoney.com/api/qt/ulist.np/get"
        "?fltt=2&invt=2"
        "&fields=f12,f13,f14,f2,f3,f4,f5,f6,f15,f16,f17,f18,f124,f297,f402,f441"
        f"&secids={','.join(secids)}"
    )
    data = _http_get_json(url, timeout=8)
    diffs = (data.get("data") or {}).get("diff") or []
    daily_rows: List[Dict[str, Any]] = []
    intraday_rows: List[Dict[str, Any]] = []

    for rec in diffs:
        num = str(rec.get("f12") or "").strip()
        ts_code = secid_to_ts.get(num)
        if not ts_code:
            continue
        price = _to_float(rec.get("f2"))
        amt_yuan = _to_float(rec.get("f6"))
        if amt_yuan is None:
            continue
        amt_thousand = round(amt_yuan / 1000.0, 2)
        pre_close = _to_float(rec.get("f18"))
        pct_chg = _to_float(rec.get("f3"))
        raw_iopv = _to_float(rec.get("f441"))
        iopv = (
            raw_iopv
            if (raw_iopv is not None and price and 0.2 * price <= raw_iopv <= 5.0 * price)
            else None
        )
        quote_dt = _norm_date(rec.get("f297")) or trade_date
        if len(quote_dt) != 8 or not quote_dt.isdigit():
            quote_dt = trade_date

        intraday_rows.append({
            "ts_code": ts_code,
            "trade_date": quote_dt,
            "snapshot_time": snapshot_time,
            "cum_amount": amt_thousand,
            "price": price,
            "iopv": iopv,
        })
        daily_rows.append({
            "ts_code": ts_code,
            "trade_date": quote_dt,
            "open": _to_float(rec.get("f17")),
            "high": _to_float(rec.get("f15")),
            "low": _to_float(rec.get("f16")),
            "close": price,
            "pre_close": pre_close,
            "pct_chg": pct_chg,
            "vol": _to_float(rec.get("f5")),
            "amount": amt_thousand,
            "nav": iopv,
        })
    return daily_rows, intraday_rows


def _fetch_intraday_from_tencent_quotes(
    all_codes: List[str], trade_date: str, snapshot_time: str
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Zero-dependency free real-time ETF quote fallback via qt.gtimg.cn when Tushare RT add-on is unavailable."""
    sym_to_ts: Dict[str, str] = {}
    symbols: List[str] = []
    for code in all_codes:
        num, market = code.split(".")
        sym = f"{market.lower()}{num}"
        sym_to_ts[sym] = code
        symbols.append(sym)

    url = f"https://qt.gtimg.cn/q={','.join(symbols)}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        raw_text = resp.read().decode("gbk", errors="replace")

    daily_rows: List[Dict[str, Any]] = []
    intraday_rows: List[Dict[str, Any]] = []
    for line in raw_text.strip().splitlines():
        if "=\"" not in line:
            continue
        lhs, rhs = line.split("=\"", 1)
        sym = lhs.split("_")[-1].strip().lower()
        ts_code = sym_to_ts.get(sym)
        if not ts_code:
            continue
        parts = rhs.rstrip('";').split("~")
        if len(parts) < 38:
            continue
        price = _to_float(parts[3])
        pre_close = _to_float(parts[4])
        open_px = _to_float(parts[5])
        vol = _to_float(parts[6])
        high_px = _to_float(parts[33])
        low_px = _to_float(parts[34])
        amt_wan = _to_float(parts[37])  # Tencent field[37] is turnover in 万元
        if amt_wan is None:
            continue
        amt_thousand = round(amt_wan * 10.0, 2)  # 万元 -> 千元 (aligned with Tushare fund_daily)
        pct_chg = (
            round((price - pre_close) / pre_close * 100.0, 2)
            if price is not None and pre_close and pre_close > 0
            else None
        )
        # Prefer quote date if present (parts[30] is YYYYMMDDHHMMSS)
        quote_dt = parts[30][:8] if len(parts[30]) >= 8 and parts[30][:8].isdigit() else trade_date
        intraday_rows.append({
            "ts_code": ts_code,
            "trade_date": quote_dt,
            "snapshot_time": snapshot_time,
            "cum_amount": amt_thousand,
            "price": price,
            "iopv": None,
        })
        daily_rows.append({
            "ts_code": ts_code,
            "trade_date": quote_dt,
            "open": open_px,
            "high": high_px,
            "low": low_px,
            "close": price,
            "pre_close": pre_close,
            "pct_chg": pct_chg,
            "vol": vol,
            "amount": amt_thousand,
            "nav": None,
        })
    return daily_rows, intraday_rows


def fetch_intraday_from_tushare_sdk(
    trade_date: str,
    snapshot_time: Optional[str] = None,
    sleep_sec: Optional[float] = None,
    max_retries: int = DEFAULT_TUSHARE_RETRIES,
) -> Dict[str, Any]:
    """Fetches real-time ETF K-line via Tushare rt_etf_k, auto-falling back to free qt.gtimg.cn on 40203."""
    dt = _norm_date(trade_date)
    snap_hhmm = _norm_hhmm(snapshot_time or datetime.now().strftime("%H:%M"))
    warnings: List[str] = []
    all_codes = [inst.ts_code for inst in ALL_ETF_POOL]
    sz_codes = [inst.ts_code for inst in ALL_ETF_POOL if inst.ts_code.endswith(".SZ")]

    daily_rows: List[Dict[str, Any]] = []
    intraday_rows: List[Dict[str, Any]] = []
    backend = "tencent-qt-fallback"

    load_dotenv()
    token = os.getenv("TUSHARE_TOKEN", "").strip()
    if sleep_sec is None:
        sleep_sec = float(os.getenv("TUSHARE_SLEEP_SEC", str(DEFAULT_TUSHARE_SLEEP_SEC)))

    if token:
        query_fn, ts_backend = _build_tushare_caller(token)
        iopv_map: Dict[str, float] = {}
        if sz_codes:
            try:
                iopv_recs = _call_with_retry(
                    query_fn, "rt_etf_sz_iopv", retries=1, sleep_sec=sleep_sec,
                    ts_code=",".join(sz_codes),
                )
                for rec in iopv_recs:
                    code = str(rec.get("ts_code") or "").strip()
                    v = _to_float(rec.get("iopv"))
                    if code and v is not None:
                        iopv_map[code] = v
            except Exception as exc:
                warnings.append(f"rt_etf_sz_iopv 不可用（已跳过）: {exc}")

        try:
            rt_recs = _call_with_retry(
                query_fn, "rt_etf_k", retries=1, sleep_sec=sleep_sec,
                ts_code=",".join(all_codes),
            )
            for rec in rt_recs:
                code = str(rec.get("ts_code") or "").strip()
                if code not in set(all_codes):
                    continue
                close_px = _to_float(rec.get("close"))
                pre_close = _to_float(rec.get("pre_close"))
                raw_amt = _to_float(rec.get("amount"))
                amt_thousand = round(raw_amt / 1000.0, 2) if (raw_amt is not None and raw_amt > 1e7) else raw_amt
                pct_chg = (
                    round((close_px - pre_close) / pre_close * 100.0, 2)
                    if close_px is not None and pre_close and pre_close > 0
                    else None
                )
                iopv = iopv_map.get(code)
                if amt_thousand is not None:
                    intraday_rows.append({
                        "ts_code": code,
                        "trade_date": dt,
                        "snapshot_time": snap_hhmm,
                        "cum_amount": amt_thousand,
                        "price": close_px,
                        "iopv": iopv,
                    })
                    daily_rows.append({
                        "ts_code": code,
                        "trade_date": dt,
                        "open": _to_float(rec.get("open")),
                        "high": _to_float(rec.get("high")),
                        "low": _to_float(rec.get("low")),
                        "close": close_px,
                        "pre_close": pre_close,
                        "pct_chg": pct_chg,
                        "vol": _to_float(rec.get("vol")),
                        "amount": amt_thousand,
                        "nav": iopv,
                    })
            if intraday_rows:
                backend = ts_backend
        except Exception as exc:
            warnings.append(f"Tushare rt_etf_k 不可用，已自动降级至免费实时行情（东财实时+IOPV / 腾讯）: {exc}")

    if not intraday_rows:
        try:
            daily_rows, intraday_rows = _fetch_intraday_from_eastmoney_spot(all_codes, dt, snap_hhmm)
            if intraday_rows:
                backend = "eastmoney-spot-iopv"
        except Exception as exc:
            warnings.append(f"东财实时行情降级至腾讯行情（qt.gtimg.cn）: {exc}")

    if not intraday_rows:
        daily_rows, intraday_rows = _fetch_intraday_from_tencent_quotes(all_codes, dt, snap_hhmm)
        backend = "tencent-qt-fallback"

    return {
        "backend": backend,
        "daily": daily_rows,
        "shares": [],
        "intraday_snapshots": intraday_rows,
        "margin": [],
        "holdings": [],
        "etf_holder_structure": [],
        "etf_top10_holdings": [],
        "warnings": warnings,
    }


def generate_demo_dataset(target_date: str = "20261127") -> Dict[str, Any]:
    """Generates full v3.1 offline demo dataset (5-day share trend, tail-30m snapshots, split anomaly, margin, holdings)."""
    end_dt = datetime.strptime(_norm_date(target_date), "%Y%m%d")
    dates: List[str] = []
    cursor = end_dt
    while len(dates) < 25:
        if cursor.weekday() < 5:
            dates.append(cursor.strftime("%Y%m%d"))
        cursor -= timedelta(days=1)
    dates.reverse()

    profiles = {
        "510300.SH": (4.00, 450000.0, 8500000.0, 3.4, 95000.0, 3.8, 0.65, 0.34),
        "510310.SH": (1.95, 220000.0, 11000000.0, 2.9, 130000.0, 3.7, 0.55, 0.31),
        "510330.SH": (4.10, 180000.0, 4200000.0, 2.5, 45000.0, 3.6, 0.45, 0.22),
        "159919.SZ": (4.05, 160000.0, 3600000.0, 2.3, 38000.0, 3.7, 0.40, 0.20),
        "510050.SH": (2.75, 260000.0, 5400000.0, 2.6, 75000.0, 3.2, 0.35, 0.30),
        "510500.SH": (5.80, 240000.0, 2100000.0, 3.1, 42000.0, 6.4, 0.72, 0.33),
        "512100.SH": (2.45, 210000.0, 2600000.0, 3.2, 88000.0, 7.8, 0.85, 0.29),
        "159845.SZ": (2.40, 90000.0, 1200000.0, 1.4, 380000.0, 2.0, 0.10, 0.15),  # +31.7% share jump on 1.4x vol -> split anomaly!
        "159915.SZ": (2.35, 320000.0, 3900000.0, 2.4, 1500.0, 11.2, 0.15, 0.18),
        "588000.SH": (1.10, 410000.0, 9200000.0, 2.1, -52000.0, 14.5, 0.10, 0.19),
        # Sector ETFs (including peer fund houses per theme)
        "512480.SH": (1.05, 180000.0, 2600000.0, 2.8, 190000.0, 11.5, 0.42, 0.21),
        "159995.SZ": (1.28, 140000.0, 1600000.0, 2.6, 85000.0, 10.2, 0.35, 0.20),
        "588200.SH": (1.42, 220000.0, 1800000.0, 3.6, 170000.0, 17.5, 0.90, 0.25),
        "512880.SH": (1.12, 240000.0, 3100000.0, 2.2, 35000.0, 5.4, 0.20, 0.18),
        "512000.SH": (1.05, 160000.0, 3200000.0, 2.0, 22000.0, 5.1, 0.15, 0.17),
        "159819.SZ": (0.96, 110000.0, 1400000.0, 2.5, 42000.0, 9.8, 0.35, 0.20),
        "515070.SH": (1.15, 65000.0, 550000.0, 2.2, 12000.0, 9.6, 0.25, 0.18),
        "515030.SH": (0.68, 90000.0, 1500000.0, 1.7, 12000.0, 6.2, 0.12, 0.16),
        "516160.SH": (0.72, 60000.0, 420000.0, 1.6, 8000.0, 6.0, 0.10, 0.15),
        "512010.SH": (0.42, 85000.0, 4800000.0, 1.2, -15000.0, 2.4, -0.05, 0.14),
        "512170.SH": (0.38, 95000.0, 5600000.0, 1.3, -22000.0, 3.2, -0.04, 0.14),
        "512660.SH": (1.08, 95000.0, 1100000.0, 1.5, 8000.0, 4.1, 0.08, 0.15),
        "512710.SH": (0.78, 70000.0, 920000.0, 1.5, 6000.0, 4.0, 0.06, 0.15),
        "510880.SH": (3.15, 70000.0, 650000.0, 1.1, -18000.0, 0.6, -0.10, 0.12),
        "515180.SH": (1.35, 55000.0, 1300000.0, 1.1, -10000.0, 0.4, -0.08, 0.12),
        # Cross-border ETFs
        "513100.SH": (1.62, 120000.0, 950000.0, 1.3, 4000.0, -0.4, 3.80, 0.15),
        "513500.SH": (2.05, 95000.0, 820000.0, 1.1, 2000.0, -0.2, 2.90, 0.14),
        "513520.SH": (1.45, 45000.0, 320000.0, 1.0, 500.0, 0.1, 1.40, 0.12),
        "513180.SH": (0.64, 310000.0, 4500000.0, 1.8, 25000.0, 3.1, 0.85, 0.17),
    }

    daily_rows: List[Dict[str, Any]] = []
    share_rows: List[Dict[str, Any]] = []
    intraday_snapshots: List[Dict[str, Any]] = []
    margin_rows: List[Dict[str, Any]] = []

    for idx, dt in enumerate(dates):
        rzrq = round(18400.0 - idx * 18.0, 1)
        margin_rows.append({"trade_date": dt, "rzrqye_yi": rzrq, "rzye_yi": round(rzrq - 120, 1), "rqye_yi": 120.0})

    for inst in ALL_ETF_POOL:
        price, base_amt, base_share, vr_mult, delta_share_wan, pct_today, prem_today, tail_frac = profiles.get(
            inst.ts_code, (1.00, 60000.0, 800000.0, 1.3, 5000.0, 2.0, 0.05, 0.15)
        )
        running_share = base_share - 40000.0
        for idx, dt in enumerate(dates):
            is_last = idx == len(dates) - 1
            if not is_last:
                amt = base_amt * (0.92 + (idx % 5) * 0.04)
                close = round(price * (1.08 - idx * 0.004), 3)
                daily_rows.append({
                    "ts_code": inst.ts_code,
                    "trade_date": dt,
                    "open": close,
                    "high": round(close * 1.008, 3),
                    "low": round(close * 0.992, 3),
                    "close": close,
                    "pre_close": close,
                    "pct_chg": -0.3,
                    "vol": round(amt / close, 2),
                    "amount": round(amt, 2),
                    "nav": close,
                })
                if idx >= len(dates) - 6:
                    if inst.group == "broad" and inst.ts_code in ("510300.SH", "510310.SH", "510500.SH"):
                        running_share += 10000.0
                    share_rows.append({
                        "ts_code": inst.ts_code,
                        "trade_date": dt,
                        "fd_share": base_share if idx == len(dates) - 2 else running_share,
                        "total_size": round(base_share * close / 1e4, 2),
                    })
            else:
                close = round(price * (1.0 + pct_today / 100.0), 3)
                nav = round(close / (1.0 + prem_today / 100.0), 3)
                amt = base_amt * vr_mult
                daily_rows.append({
                    "ts_code": inst.ts_code,
                    "trade_date": dt,
                    "open": round(price * 0.995, 3),
                    "high": round(close * 1.005, 3),
                    "low": round(price * 0.988, 3),
                    "close": close,
                    "pre_close": price,
                    "pct_chg": pct_today,
                    "vol": round(amt / close, 2),
                    "amount": round(amt, 2),
                    "nav": nav,
                })
                new_share = base_share + delta_share_wan
                share_rows.append({
                    "ts_code": inst.ts_code,
                    "trade_date": dt,
                    "fd_share": new_share,
                    "total_size": round(new_share * nav / 1e4, 2),
                })
                if inst.group == "broad":
                    intraday_snapshots.append({
                        "ts_code": inst.ts_code,
                        "trade_date": dt,
                        "snapshot_time": "14:30",
                        "cum_amount": round(amt * (1.0 - tail_frac), 2),
                        "price": round(close * 0.99, 3),
                        "iopv": nav,
                    })
                    intraday_snapshots.append({
                        "ts_code": inst.ts_code,
                        "trade_date": dt,
                        "snapshot_time": "14:55",
                        "cum_amount": round(amt, 2),
                        "price": close,
                        "iopv": nav,
                    })

    demo_holdings = filter_national_team_holdings([
        {"report_period": "20260630", "ts_code": "510300.SH", "target_name": "华泰柏瑞沪深300ETF", "holder_name": "中央汇金投资有限责任公司", "hold_amount": 3560000.0, "hold_ratio": 41.8, "mkv_yi": 1424.0},
        {"report_period": "20260930", "ts_code": "510300.SH", "target_name": "华泰柏瑞沪深300ETF", "holder_name": "中央汇金投资有限责任公司", "hold_amount": 3890000.0, "hold_ratio": 44.2, "mkv_yi": 1556.0},
        {"report_period": "20260630", "ts_code": "510500.SH", "target_name": "南方中证500ETF", "holder_name": "中央汇金资产管理有限责任公司", "hold_amount": 620000.0, "hold_ratio": 29.5, "mkv_yi": 359.6},
        {"report_period": "20260930", "ts_code": "510500.SH", "target_name": "南方中证500ETF", "holder_name": "中央汇金资产管理有限责任公司", "hold_amount": 710000.0, "hold_ratio": 33.1, "mkv_yi": 411.8},
        {"report_period": "20260930", "ts_code": "588000.SH", "target_name": "华夏科创50ETF", "holder_name": "中央汇金资产管理有限责任公司", "hold_amount": 480000.0, "hold_ratio": 5.2, "mkv_yi": 52.8},
        {"report_period": "20260630", "ts_code": "601398.SH", "target_name": "工商银行", "holder_name": "全国社会保障基金理事会", "hold_amount": 1230000.0, "hold_ratio": 3.45, "mkv_yi": 75.0},
        {"report_period": "20260930", "ts_code": "601398.SH", "target_name": "工商银行", "holder_name": "全国社会保障基金理事会", "hold_amount": 1180000.0, "hold_ratio": 3.31, "mkv_yi": 71.9},
    ])

    demo_etf_structure = [
        {"report_period": "20251231", "ts_code": "510300.SH", "inst_pct": 90.27, "retail_pct": 8.98, "internal_pct": 0.75, "total_share_yi": 888.30},
        {"report_period": "20260630", "ts_code": "510300.SH", "inst_pct": 61.65, "retail_pct": 32.95, "internal_pct": 5.40, "total_share_yi": 189.15},
        {"report_period": "20251231", "ts_code": "510500.SH", "inst_pct": 86.95, "retail_pct": 7.76, "internal_pct": 5.29, "total_share_yi": 190.65},
        {"report_period": "20260630", "ts_code": "510500.SH", "inst_pct": 43.97, "retail_pct": 34.01, "internal_pct": 22.02, "total_share_yi": 41.49},
    ]

    demo_etf_top10 = filter_national_team_holdings([
        {"report_period": "20241231", "ts_code": "510300.SH", "target_name": "华泰柏瑞沪深300ETF", "holder_name": "中央汇金资产管理有限责任公司", "hold_amount": 3560000.0, "hold_ratio": 38.4, "mkv_yi": 1424.0},
        {"report_period": "20251231", "ts_code": "510300.SH", "target_name": "华泰柏瑞沪深300ETF", "holder_name": "中央汇金资产管理有限责任公司", "hold_amount": 3785776.6, "hold_ratio": 42.62, "mkv_yi": 1514.31},
        {"report_period": "20241231", "ts_code": "159845.SZ", "target_name": "华夏中证1000ETF", "holder_name": "中央汇金资产管理有限责任公司", "hold_amount": 512327.56, "hold_ratio": 43.31, "mkv_yi": 122.96},
        {"report_period": "20251231", "ts_code": "159845.SZ", "target_name": "华夏中证1000ETF", "holder_name": "中央汇金资产管理有限责任公司", "hold_amount": 892810.87, "hold_ratio": 56.04, "mkv_yi": 214.27},
    ])

    from .macro_policy import generate_demo_macro_policy
    demo_macro, demo_policies = generate_demo_macro_policy(target_date)

    return {
        "backend": "offline-demo",
        "daily": daily_rows,
        "shares": share_rows,
        "intraday_snapshots": intraday_snapshots,
        "margin": margin_rows,
        "holdings": demo_holdings,
        "etf_holder_structure": demo_etf_structure,
        "etf_top10_holdings": demo_etf_top10,
        "macro_anchors": demo_macro,
        "policy_signals": demo_policies,
        "warnings": [],
    }
