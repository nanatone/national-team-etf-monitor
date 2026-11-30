"""Three-factor + tail-30m pulse + split anomaly guard + Resonance risk gate scoring engine (v3.1)."""

from collections import defaultdict
from statistics import mean
from typing import Any, Dict, List, Optional

from .config import (
    CORE_ETF_POOL,
    FACTOR_WEIGHTS,
    MARGIN_HEAT_PCT,
    MARKET_NET_INFLOW_STRONG_YIYUAN,
    MARKET_NET_INFLOW_WATCH_YIYUAN,
    PREMIUM_SURGE_PCT,
    PRICE_PCTL_HIGH,
    PRICE_PCTL_LOW,
    SHARE_ANOMALY_PCT,
    SIGNAL_THRESHOLDS,
    TAIL_PRE_CUTOFF,
    TAIL_SHARE_ALERT_PCT,
    TAIL_VOLUME_RATIO_ALERT,
)
from .storage import ETFStorage


def is_share_anomaly(
    share_change_pct: float,
    volume_ratio: Optional[float],
    est_net_inflow_yi: Optional[float] = None,
    amount_yi: Optional[float] = None,
    prev_nav: Optional[float] = None,
    curr_nav: Optional[float] = None,
) -> bool:
    """Unified share split/merger/dividend anomaly guard shared by daily scoring, 5-day trend, and sector regime.

    Distinguishes true splits/mergers (NAV moves inversely with shares so total size is nearly unchanged, OR
    implied primary-market creation dwarfs actual secondary turnover on low volume) from genuine massive
    institutional buying (e.g., +70% share creation backed by real matched turnover & normal NAV).
    """
    if abs(share_change_pct) < SHARE_ANOMALY_PCT:
        return False

    # Check 1: Classic split/reverse-split signature — share_ratio * nav_ratio ~= 1.0 (total AUM barely moved)
    if prev_nav and curr_nav and prev_nav > 0 and curr_nav > 0:
        share_ratio = 1.0 + share_change_pct / 100.0
        nav_ratio = curr_nav / prev_nav
        if share_ratio > 0 and abs(share_ratio * nav_ratio - 1.0) <= 0.15 and abs(nav_ratio - 1.0) >= 0.15:
            return True

    # Check 2: On non-extreme volume (<3.0x), flag only when turnover cannot plausibly support the share jump
    if (volume_ratio or 0.0) < 3.0:
        if est_net_inflow_yi is not None and amount_yi is not None and amount_yi > 0:
            return abs(est_net_inflow_yi) > max(amount_yi * 1.5, 5.0)
        return True

    return False


def synthesize_daily_from_intraday(
    storage: ETFStorage,
    ts_code: str,
    trade_date: str,
    prev_close: Optional[float],
) -> Optional[Dict[str, Any]]:
    """Builds a live intraday pseudo-daily bar from intraday_snapshots when EOD fund_daily is not yet ingested."""
    snaps = storage.get_intraday_snapshots(ts_code, trade_date)
    if not snaps:
        return None
    latest = snaps[-1]
    prices = [float(s["price"]) for s in snaps if s.get("price") is not None]
    close_px = latest.get("price") if latest.get("price") is not None else (prices[-1] if prices else prev_close)
    open_px = prices[0] if prices else prev_close
    high_px = max(prices) if prices else close_px
    low_px = min(prices) if prices else close_px
    pct_chg = None
    if close_px is not None and prev_close and prev_close > 0:
        pct_chg = round((close_px - prev_close) / prev_close * 100.0, 2)
    nav_px = next((s.get("iopv") for s in reversed(snaps) if s.get("iopv") is not None), None)
    return {
        "ts_code": ts_code,
        "trade_date": trade_date,
        "open": open_px,
        "high": high_px,
        "low": low_px,
        "close": close_px,
        "pre_close": prev_close,
        "pct_chg": pct_chg,
        "vol": None,
        "amount": float(latest["cum_amount"]),
        "nav": nav_px,
        "_intraday_synthesized": True,
    }


def _score_volume_ratio(ratio: Optional[float]) -> float:
    if ratio is None or ratio <= 0:
        return 0.0
    if ratio >= 3.0:
        return 100.0
    if ratio >= 2.2:
        return 85.0
    if ratio >= 1.6:
        return 68.0
    if ratio >= 1.25:
        return 45.0
    return max(0.0, (ratio - 0.8) * 50.0)


def _score_share_inflow(
    share_change_pct: Optional[float],
    est_net_inflow_yi: Optional[float],
    is_anomaly: bool = False,
) -> float:
    if is_anomaly or (share_change_pct is None and est_net_inflow_yi is None):
        return 0.0
    inflow = est_net_inflow_yi or 0.0
    pct = share_change_pct or 0.0

    if inflow < -5.0 or pct < -0.5:
        return 0.0
    if inflow >= 30.0 or pct >= 2.0:
        return 100.0
    if inflow >= 15.0 or pct >= 1.0:
        return 82.0
    if inflow >= 5.0 or pct >= 0.4:
        return 62.0
    if inflow > 0.5 or pct > 0.05:
        return 35.0
    return 10.0


def _score_direction_and_premium(
    pct_chg: Optional[float],
    low: Optional[float],
    close: Optional[float],
    high: Optional[float],
    premium_pct: Optional[float],
    tail_pulse: bool = False,
) -> float:
    score = 20.0
    if low and high and close and high > low:
        close_pos = (close - low) / (high - low)
        if close_pos >= 0.75:
            score += 35.0
        elif close_pos >= 0.55:
            score += 20.0

    if pct_chg is not None:
        if pct_chg >= 2.0:
            score += 25.0
        elif pct_chg >= 0.3:
            score += 15.0
        elif pct_chg > -1.0:
            score += 10.0

    if premium_pct is not None:
        if premium_pct >= 1.0:
            score += 25.0
        elif premium_pct >= PREMIUM_SURGE_PCT:
            score += 15.0
        elif premium_pct <= -0.5:
            score -= 15.0

    if tail_pulse:
        score += 15.0

    return max(0.0, min(100.0, score))


def _calc_price_percentile(history_closes: List[float], current_close: Optional[float]) -> Optional[float]:
    if not history_closes or current_close is None or len(history_closes) < 5:
        return None
    below_or_eq = sum(1 for c in history_closes if c <= current_close)
    return round(below_or_eq / len(history_closes) * 100.0, 1)


def _calc_tail_30m_metrics(
    storage: ETFStorage, ts_code: str, trade_date: str, full_day_amount_thousand: Optional[float]
) -> Dict[str, Any]:
    """Calculates tail-30m (<=14:35 baseline -> 14:55/15:00) turnover surge & historical tail volume ratio."""
    snaps = storage.get_intraday_snapshots(ts_code, trade_date)
    if len(snaps) < 2:
        return {
            "tail_amount_yi": None,
            "tail_share_pct": None,
            "tail_volume_ratio": None,
            "tail_pulse": False,
        }

    # Require an explicit pre-tail baseline snapshot at or before TAIL_PRE_CUTOFF (14:35)
    pre_candidates = [s for s in snaps if s["snapshot_time"] <= TAIL_PRE_CUTOFF]
    if not pre_candidates:
        return {
            "tail_amount_yi": None,
            "tail_share_pct": None,
            "tail_volume_ratio": None,
            "tail_pulse": False,
        }

    pre_tail = pre_candidates[-1]
    end_snap = snaps[-1]
    if end_snap["snapshot_time"] <= pre_tail["snapshot_time"]:
        return {
            "tail_amount_yi": None,
            "tail_share_pct": None,
            "tail_volume_ratio": None,
            "tail_pulse": False,
        }

    tail_amt_thousand = max(0.0, float(end_snap["cum_amount"]) - float(pre_tail["cum_amount"]))
    denom = full_day_amount_thousand or float(end_snap["cum_amount"])
    tail_share_pct = round(tail_amt_thousand / denom * 100.0, 1) if denom > 0 else None
    tail_amount_yi = round(tail_amt_thousand / 1e5, 2)

    prior_tails = storage.get_recent_tail_amounts(ts_code, trade_date, limit=20)
    tail_vol_ratio: Optional[float] = None
    if prior_tails:
        avg_tail = mean(prior_tails)
        if avg_tail > 0:
            tail_vol_ratio = round(tail_amt_thousand / avg_tail, 2)

    tail_pulse = bool(
        (tail_share_pct is not None and tail_share_pct >= TAIL_SHARE_ALERT_PCT)
        or (tail_vol_ratio is not None and tail_vol_ratio >= TAIL_VOLUME_RATIO_ALERT)
    )
    p0, p1 = pre_tail.get("price"), end_snap.get("price")
    tail_price_chg_pct = (
        round((float(p1) - float(p0)) / float(p0) * 100.0, 2) if (p0 and p1 and float(p0) > 0) else None
    )
    return {
        "tail_amount_yi": tail_amount_yi,
        "tail_share_pct": tail_share_pct,
        "tail_volume_ratio": tail_vol_ratio,
        "tail_pulse": tail_pulse,
        "tail_price_chg_pct": tail_price_chg_pct,
        "baseline_days": len(prior_tails),
    }


def _classify_diagnosis(
    volume_ratio: Optional[float],
    est_net_inflow_yi: Optional[float],
    premium_pct: Optional[float],
    tail_pulse: bool,
    share_anomaly: bool,
) -> str:
    vr = volume_ratio or 0.0
    inflow = est_net_inflow_yi
    prem = premium_pct or 0.0

    if share_anomaly:
        return "份额异常跳变（疑似基金拆分/合并或除权，已自动剔除净申购汇总）"
    if inflow is not None and inflow <= -5.0:
        if vr >= 1.6:
            return "放量+一级市场净赎回（大资金逢高派发或减仓）"
        return "一级市场净赎回（大资金逢高派发或减仓）"
    if vr >= 1.6 and inflow is not None and inflow >= 5.0:
        if tail_pulse:
            return "尾盘脉冲+放量+份额大增（强国家队真申购确权）"
        if prem >= PREMIUM_SURGE_PCT:
            return "放量+份额大增+溢价抢筹（典型国家队/大机构真申购）"
        return "放量+一级市场份额大增（大资金真申购确权）"
    if inflow is not None and (inflow >= 15.0 or (inflow >= 5.0 and prem >= PREMIUM_SURGE_PCT)):
        if prem >= PREMIUM_SURGE_PCT:
            return "一级市场大额真申购+溢价抢筹（大资金持续托底确权）"
        return "一级市场大额真申购（大资金温和放量吸筹确权）"
    if vr >= 1.6 and inflow is not None and inflow <= 0.5:
        return "放量但份额未增（疑似二级市场存量博弈或对倒，需警惕假突破）"
    if tail_pulse and inflow is None:
        return "尾盘30分钟显著脉冲放量（高度疑似护盘，待盘后份额确权）"
    if vr >= 1.6 and inflow is None:
        return "盘中/当日显著放量（待盘后份额数据公布后确权）"
    return "常规波动"


def _evaluate_risk_gate(
    storage: ETFStorage, trade_date: str, avg_price_pctl: Optional[float]
) -> Dict[str, Any]:
    """Resonance-inspired position percentile + 1-year margin leverage risk gate."""
    margins = storage.get_recent_margin(trade_date, limit=250)
    latest_margin_yi: Optional[float] = None
    margin_vs_20d_pct: Optional[float] = None
    margin_pctl_1y: Optional[float] = None
    margin_window_days = len(margins)
    if margins:
        all_m_vals = [m["rzrqye_yi"] for m in margins]
        latest_margin_yi = round(all_m_vals[-1], 1)
        margin_pctl_1y = _calc_price_percentile(all_m_vals, all_m_vals[-1])
        prev_vals = all_m_vals[:-1][-20:]
        if prev_vals:
            avg20 = mean(prev_vals)
            if avg20 > 0:
                margin_vs_20d_pct = round((latest_margin_yi - avg20) / avg20 * 100.0, 2)

    pctl_tag = f"，1Y分位 {margin_pctl_1y:.0f}%" if margin_pctl_1y is not None else ""
    margin_desc = (
        f"两融 {latest_margin_yi:.1f}亿（较20日均 {margin_vs_20d_pct:+.2f}%{pctl_tag}）"
        if latest_margin_yi is not None and margin_vs_20d_pct is not None
        else (f"两融 {latest_margin_yi:.1f}亿" if latest_margin_yi is not None else "两融暂无")
    )

    if avg_price_pctl is not None and avg_price_pctl <= PRICE_PCTL_LOW:
        gate_status = f"低位安全垫（宽基均价分位 {avg_price_pctl:.1f}% ≤ 25%，{margin_desc}）：护盘信号赔率高"
    elif avg_price_pctl is not None and avg_price_pctl >= PRICE_PCTL_HIGH:
        if margin_vs_20d_pct is not None and margin_vs_20d_pct >= MARGIN_HEAT_PCT:
            gate_status = (
                f"高位拥挤预警（宽基均价分位 {avg_price_pctl:.1f}% 且{margin_desc}）：防逢高派发"
            )
        else:
            gate_status = f"偏高位置区间（宽基均价分位 {avg_price_pctl:.1f}% ≥ 85%，{margin_desc}）：追高需控制仓位"
    else:
        pctl_str = f"{avg_price_pctl:.1f}%" if avg_price_pctl is not None else "未知"
        gate_status = f"中性风控区间（宽基均价分位 {pctl_str}，{margin_desc}）"

    return {
        "avg_price_percentile": avg_price_pctl,
        "latest_margin_yi": latest_margin_yi,
        "margin_vs_20d_pct": margin_vs_20d_pct,
        "margin_percentile_1y": margin_pctl_1y,
        "margin_window_days": margin_window_days,
        "risk_gate_status": gate_status,
    }


def _calc_broad_day_inflows_by_category(
    storage: ETFStorage, dt: str, categories: List[str]
) -> Optional[Dict[str, float]]:
    """Computes genuine net inflows by index category on a given date, excluding share split anomalies."""
    by_cat: Dict[str, float] = {c: 0.0 for c in categories}
    has_share = False
    for inst in CORE_ETF_POOL:
        shares = storage.get_recent_shares(inst.ts_code, dt, limit=2)
        if len(shares) < 2 or shares[-1]["trade_date"] != dt:
            continue
        prev_s = shares[-2]["fd_share"]
        curr_s = shares[-1]["fd_share"]
        pct = ((curr_s - prev_s) / prev_s * 100.0) if prev_s > 0 else 0.0
        hist = storage.get_daily_history(inst.ts_code, dt, limit=21)
        if not hist or hist[-1]["trade_date"] != dt:
            continue
        today_bar = hist[-1]
        prev_amts = [d["amount"] for d in hist[:-1] if d.get("amount")]
        avg20 = mean(prev_amts) if prev_amts else None
        vol_ratio = (
            round(today_bar["amount"] / avg20, 2)
            if avg20 and today_bar.get("amount")
            else None
        )
        ref_price = today_bar.get("nav") or today_bar.get("close") or 0.0
        cand_inflow_yi = (curr_s - prev_s) * ref_price / 1e4
        day_amt_yi = (today_bar.get("amount") or 0.0) / 1e5
        prev_nav = hist[-2].get("nav") or hist[-2].get("close") if len(hist) >= 2 else None
        curr_nav = today_bar.get("nav") or today_bar.get("close")
        if is_share_anomaly(pct, vol_ratio, cand_inflow_yi, day_amt_yi, prev_nav, curr_nav):
            continue
        if inst.category in by_cat:
            by_cat[inst.category] += cand_inflow_yi
        else:
            by_cat[inst.category] = cand_inflow_yi
        has_share = True
    return {k: round(v, 2) for k, v in by_cat.items()} if has_share else None


def classify_flow_quadrant(
    pct_chg: Optional[float],
    est_net_inflow_yi: Optional[float],
    amount_yi: Optional[float] = None,
) -> Dict[str, str]:
    """Classifies (price return, primary net creation) into 4 institutional truth quadrants."""
    if pct_chg is None or est_net_inflow_yi is None:
        return {"code": "PENDING", "label": "份额待确权", "tone": "low"}
    if est_net_inflow_yi >= 1.0 and pct_chg >= 0.3:
        return {"code": "Q1_RESONANCE", "label": "量价申赎共振", "tone": "high"}
    if est_net_inflow_yi >= 1.0 and pct_chg < 0.3:
        return {"code": "Q2_DIP_SUPPORT", "label": "逆势逢跌托底", "tone": "ok"}
    if est_net_inflow_yi <= -1.0 and pct_chg >= 2.0:
        ratio_pct = (est_net_inflow_yi / amount_yi * 100.0) if amount_yi else None
        # Materiality guard: only call it a real divergence when redemption is large in absolute size
        # (<= -10亿) or large relative to the day's turnover (<= -8%); otherwise it is noise-level.
        if est_net_inflow_yi <= -10.0 or (ratio_pct is not None and ratio_pct <= -8.0):
            return {"code": "Q3_DIVERGENCE_TRAP", "label": "大涨但份额明显减少", "tone": "med"}
        return {"code": "Q3_MILD", "label": "大涨但份额小幅减少(金额小)", "tone": "low"}
    if est_net_inflow_yi <= -1.0:
        return {"code": "Q4_WEAK_OUTFLOW", "label": "走弱净流出", "tone": "low"}
    return {"code": "NEUTRAL", "label": "存量博弈平衡", "tone": "low"}


def compute_etf_trailing_profile(
    storage: ETFStorage,
    ts_code: str,
    trade_date: str,
    daily_hist: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Computes 5D/20D price returns, 1Y high/low drawdown, 10D sparkline, and 5D/20D anomaly-filtered inflows."""
    clean_dt = trade_date.replace("-", "")
    hist = daily_hist if daily_hist is not None else storage.get_daily_history(ts_code, clean_dt, limit=250)
    if not hist:
        return {
            "pct_5d": None,
            "pct_20d": None,
            "high_1y": None,
            "low_1y": None,
            "drawdown_1y_pct": None,
            "price_percentile": None,
            "amount_percentile": None,
            "window_days": 0,
            "spark_10d": [],
            "inflow_5d_yi": None,
            "inflow_20d_yi": None,
            "inflow_spark_10d": [],
        }

    closes = [float(d["close"]) for d in hist if d.get("close")]
    amts = [float(d["amount"]) for d in hist if d.get("amount")]
    curr_close = closes[-1] if closes else None
    curr_amt = amts[-1] if amts else None
    pct_5d = round((curr_close - closes[-6]) / closes[-6] * 100.0, 2) if curr_close and len(closes) >= 6 and closes[-6] > 0 else None
    pct_20d = round((curr_close - closes[-21]) / closes[-21] * 100.0, 2) if curr_close and len(closes) >= 21 and closes[-21] > 0 else None
    high_1y = round(max(closes), 3) if closes else None
    low_1y = round(min(closes), 3) if closes else None
    drawdown_1y_pct = (
        round((curr_close - high_1y) / high_1y * 100.0, 2)
        if curr_close and high_1y and high_1y > 0
        else None
    )
    price_pctl = _calc_price_percentile(closes, curr_close)
    amt_pctl = _calc_price_percentile(amts, curr_amt)
    spark_10d = [round(c, 3) for c in closes[-10:]]

    # Compute anomaly-filtered daily net inflows across recent share history (up to 22 share dates)
    shares = storage.get_recent_shares(ts_code, clean_dt, limit=22)
    bar_by_dt = {d["trade_date"]: d for d in hist}
    idx_by_dt = {d["trade_date"]: i for i, d in enumerate(hist)}
    daily_inflows: List[float] = []
    for i in range(1, len(shares)):
        prev_s = shares[i - 1]["fd_share"]
        curr_s = shares[i]["fd_share"]
        dt = shares[i]["trade_date"]
        if prev_s <= 0:
            continue
        raw_pct = (curr_s - prev_s) / prev_s * 100.0
        bar = bar_by_dt.get(dt)
        if not bar:
            continue
        b_idx = idx_by_dt.get(dt, 0)
        prev_bars = hist[max(0, b_idx - 20):b_idx]
        prev_amts = [x["amount"] for x in prev_bars if x.get("amount")]
        avg20 = mean(prev_amts) if prev_amts else None
        vr = round(bar["amount"] / avg20, 2) if avg20 and bar.get("amount") else None
        ref_px = bar.get("nav") or bar.get("close") or 0.0
        cand_yi = round((curr_s - prev_s) * ref_px / 1e4, 2)
        amt_yi = (bar.get("amount") or 0.0) / 1e5
        prev_nav = hist[b_idx - 1].get("nav") or hist[b_idx - 1].get("close") if b_idx >= 1 else None
        curr_nav = bar.get("nav") or bar.get("close")
        if is_share_anomaly(raw_pct, vr, cand_yi, amt_yi, prev_nav, curr_nav):
            continue
        daily_inflows.append(cand_yi)

    inflow_5d = round(sum(daily_inflows[-5:]), 2) if daily_inflows else None
    inflow_20d = round(sum(daily_inflows[-20:]), 2) if daily_inflows else None
    return {
        "pct_5d": pct_5d,
        "pct_20d": pct_20d,
        "high_1y": high_1y,
        "low_1y": low_1y,
        "drawdown_1y_pct": drawdown_1y_pct,
        "price_percentile": price_pctl,
        "amount_percentile": amt_pctl,
        "window_days": len(closes),
        "spark_10d": spark_10d,
        "inflow_5d_yi": inflow_5d,
        "inflow_20d_yi": inflow_20d,
        "inflow_spark_10d": daily_inflows[-10:],
    }


def evaluate_trend_20d_resonance(
    storage: ETFStorage, end_date: str, days: int = 20
) -> Dict[str, Any]:
    """Computes 20-day broad net inflow, cumulative curve, large-vs-smid split, and 510300 benchmark overlay."""
    clean_end = end_date.replace("-", "")
    bench_hist = storage.get_daily_history("510300.SH", clean_end, limit=days + 5)
    target_dates = [b["trade_date"] for b in bench_hist[-days:]]
    if not target_dates:
        all_dates = [d for d in storage.get_recent_signal_dates(limit=35) if d <= clean_end]
        target_dates = list(reversed(all_dates[:days]))
    bench_map = {b["trade_date"]: b.get("close") for b in bench_hist}
    categories = ["沪深300", "上证50", "中证500", "中证1000", "创业板指", "科创50"]

    base_close = next((bench_map[d] for d in target_dates if bench_map.get(d)), None)
    running_cum = 0.0
    series: List[Dict[str, Any]] = []
    large_sum_5d = 0.0
    smid_sum_5d = 0.0

    for idx, dt in enumerate(target_dates):
        by_cat = _calc_broad_day_inflows_by_category(storage, dt, categories)
        tot_yi = round(sum(by_cat.values()), 2) if by_cat is not None else None
        large_yi = (
            round((by_cat.get("沪深300", 0.0) or 0.0) + (by_cat.get("上证50", 0.0) or 0.0), 2)
            if by_cat is not None
            else None
        )
        smid_yi = (
            round(
                (by_cat.get("中证500", 0.0) or 0.0)
                + (by_cat.get("中证1000", 0.0) or 0.0)
                + (by_cat.get("创业板指", 0.0) or 0.0)
                + (by_cat.get("科创50", 0.0) or 0.0),
                2,
            )
            if by_cat is not None
            else None
        )
        if tot_yi is not None:
            running_cum = round(running_cum + tot_yi, 2)
        if idx >= max(0, len(target_dates) - 5):
            if large_yi is not None:
                large_sum_5d += large_yi
            if smid_yi is not None:
                smid_sum_5d += smid_yi
        b_close = bench_map.get(dt)
        b_pct = round((b_close - base_close) / base_close * 100.0, 2) if b_close and base_close else None
        series.append({
            "trade_date": dt,
            "net_inflow_yi": tot_yi,
            "cum_inflow_yi": running_cum if tot_yi is not None else None,
            "large_cap_yi": large_yi,
            "smid_growth_yi": smid_yi,
            "bench_close": b_close,
            "bench_pct": b_pct,
        })

    valid_20d = [x["net_inflow_yi"] for x in series if x["net_inflow_yi"] is not None]
    pos_days = sum(1 for v in valid_20d if v > 0)
    return {
        "days": len(series),
        "cum_20d_inflow_yi": round(sum(valid_20d), 2) if valid_20d else None,
        "positive_days_20d": pos_days,
        "total_valid_days_20d": len(valid_20d),
        "large_cap_5d_yi": round(large_sum_5d, 2),
        "smid_growth_5d_yi": round(smid_sum_5d, 2),
        "series": series,
    }


def evaluate_tail_5d_matrix(
    storage: ETFStorage, end_date: str, days: int = 5
) -> Dict[str, Any]:
    """Builds a 10-ETF x 5-day intraday tail-30m (14:30->14:55) heatmap matrix."""
    clean_end = end_date.replace("-", "")
    bench_hist = storage.get_daily_history("510300.SH", clean_end, limit=days + 2)
    dates = [b["trade_date"] for b in bench_hist[-days:]]
    if not dates:
        all_dates = [d for d in storage.get_recent_signal_dates(limit=15) if d <= clean_end]
        dates = list(reversed(all_dates[:days]))

    rows: List[Dict[str, Any]] = []
    for inst in CORE_ETF_POOL:
        cells: List[Dict[str, Any]] = []
        pulse_days = 0
        for dt in dates:
            hist = storage.get_daily_history(inst.ts_code, dt, limit=1)
            amt = hist[-1].get("amount") if (hist and hist[-1]["trade_date"] == dt) else None
            t = _calc_tail_30m_metrics(storage, inst.ts_code, dt, amt)
            if t["tail_pulse"]:
                pulse_days += 1
            cells.append({
                "trade_date": dt,
                "tail_amount_yi": t["tail_amount_yi"],
                "tail_share_pct": t["tail_share_pct"],
                "tail_volume_ratio": t["tail_volume_ratio"],
                "tail_pulse": t["tail_pulse"],
            })
        rows.append({
            "ts_code": inst.ts_code,
            "name": inst.name,
            "category": inst.category,
            "pulse_days_5d": pulse_days,
            "cells": cells,
        })
    return {"dates": dates, "rows": rows}


def evaluate_multi_day_trend(
    storage: ETFStorage, end_date: str, days: int = 5
) -> Dict[str, Any]:
    """Computes trailing N-day daily net inflow series, cumulative inflow, and consecutive inflow days."""
    clean_end = end_date.replace("-", "")
    all_dates = [d for d in storage.get_recent_signal_dates(limit=30) if d <= clean_end]
    target_dates = list(reversed(all_dates[:days]))
    categories = ["沪深300", "上证50", "中证500", "中证1000", "创业板指", "科创50"]
    series: List[Dict[str, Any]] = []

    for dt in target_dates:
        by_cat = _calc_broad_day_inflows_by_category(storage, dt, categories)
        series.append({
            "trade_date": dt,
            "net_inflow_yi": round(sum(by_cat.values()), 2) if by_cat is not None else None,
        })

    valid_vals = [x["net_inflow_yi"] for x in series if x["net_inflow_yi"] is not None]
    cum_inflow = round(sum(valid_vals), 2) if valid_vals else None

    streak = 0
    started = False
    for item in reversed(series):
        v = item["net_inflow_yi"]
        if v is None and not started:
            # Ignore trailing unpublished share day (e.g. evening before next-morning SSE share release)
            continue
        started = True
        if v is not None and v > 0:
            streak += 1
        else:
            break

    return {
        "days": days,
        "cum_net_inflow_yi": cum_inflow,
        "consecutive_inflow_days": streak,
        "daily_series": series,
    }


def evaluate_category_flow_matrix(
    storage: ETFStorage, end_date: str, days: int = 10
) -> Dict[str, Any]:
    """Breaks down recent N-day net inflows by core index category (300/50/500/1000/ChiNext/STAR50)."""
    clean_end = end_date.replace("-", "")
    all_dates = [d for d in storage.get_recent_signal_dates(limit=30) if d <= clean_end]
    target_dates = list(reversed(all_dates[:days]))
    categories = ["沪深300", "上证50", "中证500", "中证1000", "创业板指", "科创50"]
    rows: List[Dict[str, Any]] = []

    for dt in target_dates:
        by_cat = _calc_broad_day_inflows_by_category(storage, dt, categories)
        if by_cat is None:
            rows.append({"trade_date": dt, "total_yi": None, "by_category": {c: None for c in categories}})
        else:
            rows.append({
                "trade_date": dt,
                "total_yi": round(sum(by_cat.values()), 2),
                "by_category": by_cat,
            })

    return {"categories": categories, "rows": rows}


def evaluate_margin_history(
    storage: ETFStorage, end_date: str, limit: int = 35
) -> Dict[str, Any]:
    """Builds 1-year percentile & trailing series of market-wide SSE+SZSE margin balance."""
    margins_1y = storage.get_recent_margin(end_date, limit=250)
    if not margins_1y:
        return {
            "latest": None,
            "ma20_yi": None,
            "vs_ma20_pct": None,
            "percentile_1y": None,
            "window_days": 0,
            "min_1y_yi": None,
            "max_1y_yi": None,
            "chg_5d_yi": None,
            "spark_10d": [],
            "series": [],
        }

    all_vals = [m["rzrqye_yi"] for m in margins_1y]
    pctl_1y = _calc_price_percentile(all_vals, all_vals[-1])
    chg_5d = round(all_vals[-1] - all_vals[-6], 2) if len(all_vals) >= 6 else None

    full_series: List[Dict[str, Any]] = []
    for i, m in enumerate(margins_1y):
        prev_val = margins_1y[i - 1]["rzrqye_yi"] if i > 0 else None
        chg_1d = round(m["rzrqye_yi"] - prev_val, 2) if prev_val is not None else None
        window = [x["rzrqye_yi"] for x in margins_1y[max(0, i - 20):i]]
        ma20 = round(mean(window), 2) if window else None
        full_series.append({
            "trade_date": m["trade_date"],
            "rzrqye_yi": round(m["rzrqye_yi"], 2),
            "rzye_yi": round(m["rzye_yi"], 2) if m.get("rzye_yi") is not None else None,
            "rqye_yi": round(m["rqye_yi"], 2) if m.get("rqye_yi") is not None else None,
            "chg_1d_yi": chg_1d,
            "ma20_yi": ma20,
        })

    series = full_series[-limit:]
    latest = full_series[-1]
    prev20 = [x["rzrqye_yi"] for x in full_series[:-1][-20:]]
    ma20_latest = round(mean(prev20), 2) if prev20 else None
    vs_ma20 = (
        round((latest["rzrqye_yi"] - ma20_latest) / ma20_latest * 100.0, 2)
        if ma20_latest and ma20_latest > 0
        else None
    )
    return {
        "latest": latest,
        "ma20_yi": ma20_latest,
        "vs_ma20_pct": vs_ma20,
        "percentile_1y": pctl_1y,
        "window_days": len(margins_1y),
        "min_1y_yi": round(min(all_vals), 1),
        "max_1y_yi": round(max(all_vals), 1),
        "chg_5d_yi": chg_5d,
        "spark_10d": [round(v, 1) for v in all_vals[-10:]],
        "series": series,
    }


def evaluate_date(
    storage: ETFStorage, trade_date: str, persist: bool = True
) -> Dict[str, Any]:
    """Evaluates all ETFs in CORE_ETF_POOL for the given trade_date (YYYYMMDD)."""
    trade_date = trade_date.replace("-", "")
    results: List[Dict[str, Any]] = []
    total_amount_yi = 0.0
    total_net_inflow_yi = 0.0
    has_any_share = False
    tail_pulse_cnt = 0
    anomaly_cnt = 0
    synthesized_cnt = 0
    pctls: List[float] = []

    for inst in CORE_ETF_POOL:
        daily_hist = storage.get_daily_history(inst.ts_code, trade_date, limit=250)
        is_synthesized = False
        if not daily_hist or daily_hist[-1]["trade_date"] != trade_date:
            prev_close = daily_hist[-1].get("close") if daily_hist else None
            synth = synthesize_daily_from_intraday(storage, inst.ts_code, trade_date, prev_close)
            if not synth:
                continue
            daily_hist = daily_hist + [synth]
            is_synthesized = True
            synthesized_cnt += 1

        today = daily_hist[-1]
        prev_days = daily_hist[:-1][-20:]

        today_amt_yi = (today["amount"] or 0.0) / 1e5
        total_amount_yi += today_amt_yi

        prev_amts = [d["amount"] for d in prev_days if d.get("amount")]
        avg20_amt = mean(prev_amts) if prev_amts else None
        volume_ratio = (
            round(today["amount"] / avg20_amt, 2)
            if avg20_amt and today.get("amount")
            else None
        )

        # Price percentile over stored window (up to 250 trading days)
        closes = [d["close"] for d in daily_hist if d.get("close")]
        price_pctl = _calc_price_percentile(closes, today.get("close"))
        if price_pctl is not None:
            pctls.append(price_pctl)

        # Tail-30m pulse check
        tail = _calc_tail_30m_metrics(storage, inst.ts_code, trade_date, today.get("amount"))
        if tail["tail_pulse"]:
            tail_pulse_cnt += 1

        # Share delta + AUM + split/dividend anomaly filter
        shares = storage.get_recent_shares(inst.ts_code, trade_date, limit=2)
        share_change_wan: Optional[float] = None
        share_change_pct: Optional[float] = None
        est_net_inflow_yi: Optional[float] = None
        aum_yi: Optional[float] = None
        share_anomaly = False

        ref_price = today.get("nav") or today.get("close") or 0.0
        if shares and ref_price > 0:
            aum_yi = round(shares[-1]["fd_share"] * ref_price / 1e4, 1)

        if len(shares) >= 2 and shares[-1]["trade_date"] == trade_date:
            prev_s = shares[-2]["fd_share"]
            curr_s = shares[-1]["fd_share"]
            raw_delta_wan = round(curr_s - prev_s, 2)
            raw_pct = round((curr_s - prev_s) / prev_s * 100.0, 2) if prev_s > 0 else 0.0
            cand_inflow_yi = round(raw_delta_wan * ref_price / 1e4, 2)
            prev_nav = daily_hist[-2].get("nav") or daily_hist[-2].get("close") if len(daily_hist) >= 2 else None
            curr_nav = today.get("nav") or today.get("close")
            if is_share_anomaly(raw_pct, volume_ratio, cand_inflow_yi, today_amt_yi, prev_nav, curr_nav):
                share_anomaly = True
                anomaly_cnt += 1
                share_change_wan = raw_delta_wan
                share_change_pct = raw_pct
            else:
                has_any_share = True
                share_change_wan = raw_delta_wan
                share_change_pct = raw_pct
                est_net_inflow_yi = cand_inflow_yi
                total_net_inflow_yi += est_net_inflow_yi

        # Secondary market premium over NAV / IOPV
        premium_pct: Optional[float] = None
        if today.get("nav") and today["nav"] > 0 and today.get("close"):
            premium_pct = round((today["close"] - today["nav"]) / today["nav"] * 100.0, 2)

        vol_score = _score_volume_ratio(volume_ratio)
        share_score = _score_share_inflow(share_change_pct, est_net_inflow_yi, is_anomaly=share_anomaly)
        dir_score = _score_direction_and_premium(
            today.get("pct_chg"),
            today.get("low"),
            today.get("close"),
            today.get("high"),
            premium_pct,
            tail_pulse=tail["tail_pulse"],
        )

        if share_change_wan is None or share_anomaly:
            w_vol = FACTOR_WEIGHTS["volume"] / (
                FACTOR_WEIGHTS["volume"] + FACTOR_WEIGHTS["direction"]
            )
            w_dir = 1.0 - w_vol
            total_score = round(vol_score * w_vol + dir_score * w_dir, 1)
        else:
            total_score = round(
                vol_score * FACTOR_WEIGHTS["volume"]
                + share_score * FACTOR_WEIGHTS["share"]
                + dir_score * FACTOR_WEIGHTS["direction"],
                1,
            )

        if total_score >= SIGNAL_THRESHOLDS["high"]:
            level = "高确信护盘"
        elif total_score >= SIGNAL_THRESHOLDS["medium"]:
            level = "中等关注"
        else:
            level = "正常"

        diagnosis = _classify_diagnosis(
            volume_ratio, est_net_inflow_yi, premium_pct, tail["tail_pulse"], share_anomaly
        )
        trailing = compute_etf_trailing_profile(storage, inst.ts_code, trade_date, daily_hist=daily_hist)
        quadrant = classify_flow_quadrant(today.get("pct_chg"), est_net_inflow_yi, today_amt_yi)

        results.append({
            "ts_code": inst.ts_code,
            "name": inst.name,
            "category": inst.category,
            "role": inst.role,
            "weight": inst.weight,
            "close": today.get("close"),
            "pct_chg": today.get("pct_chg"),
            "pct_5d": trailing["pct_5d"],
            "pct_20d": trailing["pct_20d"],
            "high_1y": trailing["high_1y"],
            "low_1y": trailing["low_1y"],
            "drawdown_1y_pct": trailing["drawdown_1y_pct"],
            "spark_10d": trailing["spark_10d"],
            "amount_yi": round(today_amt_yi, 2),
            "volume_ratio": volume_ratio,
            "tail_amount_yi": tail["tail_amount_yi"],
            "tail_share_pct": tail["tail_share_pct"],
            "tail_volume_ratio": tail["tail_volume_ratio"],
            "tail_pulse": tail["tail_pulse"],
            "tail_price_chg_pct": tail.get("tail_price_chg_pct"),
            "tail_baseline_days": tail.get("baseline_days"),
            "share_change_wan": share_change_wan,
            "share_change_pct": share_change_pct,
            "aum_yi": aum_yi,
            "share_anomaly": share_anomaly,
            "est_net_inflow_yi": est_net_inflow_yi,
            "inflow_5d_yi": trailing["inflow_5d_yi"],
            "inflow_20d_yi": trailing["inflow_20d_yi"],
            "inflow_spark_10d": trailing["inflow_spark_10d"],
            "flow_quadrant": quadrant["code"],
            "quadrant_label": quadrant["label"],
            "premium_pct": premium_pct,
            "price_percentile": price_pctl,
            "amount_percentile": trailing["amount_percentile"],
            "window_days": trailing["window_days"],
            "is_intraday_synthesized": is_synthesized,
            "factor_scores": {
                "volume": round(vol_score, 1),
                "share": round(share_score, 1) if (share_change_wan is not None and not share_anomaly) else None,
                "direction": round(dir_score, 1),
            },
            "score": total_score,
            "level": level,
            "diagnosis": diagnosis,
        })

    results.sort(key=lambda x: x["score"], reverse=True)
    if persist and results:
        storage.save_signals(trade_date, results)

    high_cnt = sum(1 for r in results if r["level"] == "高确信护盘")
    med_cnt = sum(1 for r in results if r["level"] == "中等关注")
    weight_sum = sum(r["weight"] for r in results)
    weighted_avg_score = (
        round(sum(r["score"] * r["weight"] for r in results) / weight_sum, 1)
        if weight_sum > 0
        else None
    )
    avg_pctl = round(mean(pctls), 1) if pctls else None
    risk_gate = _evaluate_risk_gate(storage, trade_date, avg_pctl)
    trend_5d = evaluate_multi_day_trend(storage, trade_date, days=5)

    if has_any_share and total_net_inflow_yi >= MARKET_NET_INFLOW_STRONG_YIYUAN:
        market_verdict = (
            f"强托底确认：核心宽基估算净申购 {total_net_inflow_yi:.1f} 亿元（>100亿阈值），"
            f"{high_cnt} 只触发高确信共振（加权均分 {weighted_avg_score}）。"
        )
    elif has_any_share and total_net_inflow_yi >= MARKET_NET_INFLOW_WATCH_YIYUAN:
        market_verdict = (
            f"温和增持：核心宽基估算净申购 {total_net_inflow_yi:.1f} 亿元，"
            f"{high_cnt} 只高确信 / {med_cnt} 只中等关注（加权均分 {weighted_avg_score}）。"
        )
    elif has_any_share and total_net_inflow_yi <= -MARKET_NET_INFLOW_WATCH_YIYUAN:
        market_verdict = (
            f"宽基净流出警示：核心宽基估算净赎回 {abs(total_net_inflow_yi):.1f} 亿元，"
            "注意大资金逢高派发或风格切换。"
        )
    elif tail_pulse_cnt >= 3 or high_cnt >= 3:
        market_verdict = (
            f"盘面共振预警：{high_cnt} 只核心宽基高确信 / {tail_pulse_cnt} 只触发尾盘30分钟脉冲"
            f"（加权均分 {weighted_avg_score}，待盘后一级市场份额最终确权）。"
        )
    else:
        market_verdict = "宽基资金整体平稳，未见系统性异常护盘或大规模撤退。"

    return {
        "trade_date": trade_date,
        "etf_count": len(results),
        "total_amount_yi": round(total_amount_yi, 2),
        "total_net_inflow_yi": round(total_net_inflow_yi, 2) if has_any_share else None,
        "weighted_avg_score": weighted_avg_score,
        "high_signal_count": high_cnt,
        "medium_signal_count": med_cnt,
        "tail_pulse_count": tail_pulse_cnt,
        "share_anomaly_count": anomaly_cnt,
        "intraday_synthesized_count": synthesized_cnt,
        "risk_gate": risk_gate,
        "trend_5d": trend_5d,
        "market_verdict": market_verdict,
        "signals": results,
    }
