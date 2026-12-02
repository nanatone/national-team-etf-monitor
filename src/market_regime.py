"""Market regime, sector ETF concentration, and cross-border ETF premium thermometer (v3.1)."""

from collections import defaultdict
from statistics import mean
from typing import Any, Dict, List, Optional

from .config import (
    CROSS_BORDER_ETF_POOL,
    CROSS_BORDER_PREMIUM_ALERT_PCT,
    CROSS_BORDER_PREMIUM_WARN_PCT,
    MARKET_NET_INFLOW_WATCH_YIYUAN,
    SECTOR_CONCENTRATION_HOT_PCT,
    SECTOR_ETF_POOL,
)
from .scoring import (
    classify_flow_quadrant,
    compute_etf_trailing_profile,
    flow_reference_price,
    is_share_anomaly,
    synthesize_daily_from_intraday,
)
from .storage import ETFStorage


def _calc_etf_metrics(storage: ETFStorage, ts_code: str, trade_date: str) -> Optional[Dict[str, Any]]:
    daily_hist = storage.get_daily_history(ts_code, trade_date, limit=250)
    if not daily_hist or daily_hist[-1]["trade_date"] != trade_date:
        prev_close = daily_hist[-1].get("close") if daily_hist else None
        synth = synthesize_daily_from_intraday(storage, ts_code, trade_date, prev_close)
        if not synth:
            return None
        daily_hist = daily_hist + [synth]

    today = daily_hist[-1]
    prev_amts = [d["amount"] for d in daily_hist[:-1][-20:] if d.get("amount")]
    avg20 = mean(prev_amts) if prev_amts else None
    volume_ratio = round(today["amount"] / avg20, 2) if avg20 and today.get("amount") else None
    amount_yi = round((today.get("amount") or 0.0) / 1e5, 2)

    shares = storage.get_recent_shares(ts_code, trade_date, limit=2)
    share_change_wan: Optional[float] = None
    share_change_pct: Optional[float] = None
    est_net_inflow_yi: Optional[float] = None
    aum_yi: Optional[float] = None
    share_anomaly = False
    ref_price = flow_reference_price(today)
    if shares and ref_price is not None:
        aum_yi = round(shares[-1]["fd_share"] * ref_price / 1e4, 1)
    if len(shares) >= 2 and shares[-1]["trade_date"] == trade_date:
        prev_s = shares[-2]["fd_share"]
        curr_s = shares[-1]["fd_share"]
        share_change_wan = round(curr_s - prev_s, 2)
        raw_pct = round((curr_s - prev_s) / prev_s * 100.0, 2) if prev_s > 0 else 0.0
        share_change_pct = raw_pct
        cand_inflow_yi = round(share_change_wan * ref_price / 1e4, 2) if ref_price is not None else None
        prev_nav = daily_hist[-2].get("nav") or daily_hist[-2].get("close") if len(daily_hist) >= 2 else None
        curr_nav = today.get("nav") or today.get("close")
        if is_share_anomaly(raw_pct, volume_ratio, cand_inflow_yi, amount_yi, prev_nav, curr_nav):
            share_anomaly = True
        else:
            est_net_inflow_yi = cand_inflow_yi

    premium_pct: Optional[float] = None
    nav_lag_days: int = 0
    ref_nav = today.get("nav")
    if (not ref_nav or ref_nav <= 0) and len(daily_hist) >= 2:
        # Cross-border QDII ETFs publish official NAV on T+1/T+2; fall back to most recent NAV within 3 trading days
        for lag, prev_bar in enumerate(reversed(daily_hist[:-1][-3:]), start=1):
            if prev_bar.get("nav") and prev_bar["nav"] > 0:
                ref_nav = prev_bar["nav"]
                nav_lag_days = lag
                break
    if ref_nav and ref_nav > 0 and today.get("close"):
        premium_pct = round((today["close"] - ref_nav) / ref_nav * 100.0, 2)

    hist_prems = [
        (bar["close"] - bar["nav"]) / bar["nav"] * 100.0
        for bar in daily_hist[:-1][-10:]
        if bar.get("nav") and bar["nav"] > 0 and bar.get("close")
    ]
    avg_10d_premium_pct = round(mean(hist_prems), 2) if hist_prems else None
    trailing = compute_etf_trailing_profile(storage, ts_code, trade_date, daily_hist=daily_hist)
    quadrant = classify_flow_quadrant(today.get("pct_chg"), est_net_inflow_yi, amount_yi)

    return {
        "close": today.get("close"),
        "pct_chg": today.get("pct_chg"),
        "pct_5d": trailing["pct_5d"],
        "pct_20d": trailing["pct_20d"],
        "price_percentile": trailing["price_percentile"],
        "amount_percentile": trailing["amount_percentile"],
        "window_days": trailing["window_days"],
        "drawdown_1y_pct": trailing["drawdown_1y_pct"],
        "spark_10d": trailing["spark_10d"],
        "amount_yi": amount_yi,
        "volume_ratio": volume_ratio,
        "share_change_wan": share_change_wan,
        "share_change_pct": share_change_pct,
        "aum_yi": aum_yi,
        "share_anomaly": share_anomaly,
        "est_net_inflow_yi": est_net_inflow_yi,
        "inflow_5d_yi": trailing["inflow_5d_yi"],
        "inflow_20d_yi": trailing["inflow_20d_yi"],
        "flow_quadrant": quadrant["code"],
        "quadrant_label": quadrant["label"],
        "premium_pct": premium_pct,
        "avg_10d_premium_pct": avg_10d_premium_pct,
        "nav_lag_days": nav_lag_days,
    }


def evaluate_market_regime(
    storage: ETFStorage,
    trade_date: str,
    broad_net_inflow_yi: Optional[float],
) -> Dict[str, Any]:
    """Computes sector ETF flow concentration (aggregated by category), cross-border premium, and style rotation."""
    trade_date = trade_date.replace("-", "")

    # 1. Sector ETF flow concentration
    sector_items: List[Dict[str, Any]] = []
    sector_anomaly_cnt = 0
    for inst in SECTOR_ETF_POOL:
        m = _calc_etf_metrics(storage, inst.ts_code, trade_date)
        if not m:
            continue
        if m["share_anomaly"]:
            sector_anomaly_cnt += 1
        sector_items.append({
            "ts_code": inst.ts_code,
            "name": inst.name,
            "category": inst.category,
            **m,
        })

    sector_items.sort(
        key=lambda x: (x["est_net_inflow_yi"] if x["est_net_inflow_yi"] is not None else -9999.0, x["amount_yi"]),
        reverse=True,
    )
    sector_inflows = [x["est_net_inflow_yi"] for x in sector_items if x["est_net_inflow_yi"] is not None]
    total_sector_net_yi = round(sum(sector_inflows), 2) if sector_inflows else None

    # Aggregate inflows by category to support multiple ETFs per sector cleanly
    cat_inflow: Dict[str, float] = defaultdict(float)
    by_theme: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for item in sector_items:
        by_theme[item["category"]].append(item)
        if item["est_net_inflow_yi"] is not None:
            cat_inflow[item["category"]] += item["est_net_inflow_yi"]

    theme_summary: List[Dict[str, Any]] = []
    for theme, members in by_theme.items():
        valid_flow = [m for m in members if m.get("est_net_inflow_yi") is not None and not m.get("share_anomaly")]
        total_aum = round(sum(m.get("aum_yi") or 0.0 for m in members), 1)
        total_amt = round(sum(m.get("amount_yi") or 0.0 for m in members), 2)
        total_inflow = round(sum(m["est_net_inflow_yi"] for m in valid_flow), 2) if valid_flow else None
        inflow_5d_vals = [m["inflow_5d_yi"] for m in members if m.get("inflow_5d_yi") is not None]
        total_inflow_5d = round(sum(inflow_5d_vals), 2) if inflow_5d_vals else None
        pct_vals = [m["pct_chg"] for m in members if m.get("pct_chg") is not None]
        avg_pct = round(mean(pct_vals), 2) if pct_vals else None
        inflow_pct_aum = round(total_inflow / total_aum * 100.0, 2) if (total_inflow is not None and total_aum > 0) else None
        pos_cnt = sum(1 for m in valid_flow if m["est_net_inflow_yi"] > 0)
        neg_cnt = sum(1 for m in valid_flow if m["est_net_inflow_yi"] < 0)
        n_valid = len(valid_flow)
        if n_valid >= 2:
            if neg_cnt == n_valid and (total_inflow is not None and total_inflow <= -1.5) and (inflow_pct_aum is not None and inflow_pct_aum <= -0.8):
                cons, tone = f"{neg_cnt}/{n_valid}家一致净流出", "warning"
            elif neg_cnt == n_valid and (inflow_pct_aum is not None and inflow_pct_aum <= -0.8):
                cons, tone = f"{neg_cnt}/{n_valid}家一致流出(金额较小)", "neutral"
            elif neg_cnt == n_valid:
                cons, tone = f"{neg_cnt}/{n_valid}家流出(占规模小)", "neutral"
            elif pos_cnt == n_valid and (total_inflow is not None and total_inflow >= 2.0):
                cons, tone = f"{pos_cnt}/{n_valid}家一致净流入", "bullish"
            elif pos_cnt == n_valid:
                cons, tone = f"{pos_cnt}/{n_valid}家小幅流入", "bullish"
            else:
                cons, tone = f"同赛道分化({pos_cnt}进/{neg_cnt}出)", "neutral"
        elif n_valid == 1:
            cons, tone = "仅1只样本(缺同行对照)", "neutral"
        else:
            cons, tone = "份额待公布", "neutral"
        theme_summary.append({
            "theme": theme,
            "etf_count": len(members),
            "valid_count": n_valid,
            "total_aum_yi": total_aum,
            "total_amount_yi": total_amt,
            "avg_pct_chg": avg_pct,
            "total_inflow_yi": total_inflow,
            "inflow_pct_aum": inflow_pct_aum,
            "total_inflow_5d_yi": total_inflow_5d,
            "pos_count": pos_cnt,
            "neg_count": neg_cnt,
            "consistency": cons,
            "tone": tone,
            "peers": [
                {
                    "ts_code": m["ts_code"],
                    "name": m["name"],
                    "aum_yi": m.get("aum_yi"),
                    "pct_chg": m.get("pct_chg"),
                    "est_net_inflow_yi": m.get("est_net_inflow_yi"),
                    "share_change_pct": m.get("share_change_pct"),
                }
                for m in sorted(members, key=lambda x: x.get("aum_yi") or 0.0, reverse=True)
            ],
        })
    theme_summary.sort(key=lambda x: abs(x["total_inflow_yi"] or 0.0), reverse=True)

    positive_cat_inflows = {k: round(v, 2) for k, v in cat_inflow.items() if v > 0}
    positive_sector_sum = sum(positive_cat_inflows.values())

    top_sector_cat: Optional[str] = None
    top_sector_share_pct: Optional[float] = None
    # Guard against tiny-denominator noise (e.g. a lone +0.4亿 inflow when all other sectors bled heavily)
    has_meaningful_sector_inflow = positive_sector_sum >= 5.0
    if positive_cat_inflows and has_meaningful_sector_inflow:
        top_sector_cat, top_val = max(positive_cat_inflows.items(), key=lambda kv: kv[1])
        top_sector_share_pct = round(top_val / positive_sector_sum * 100.0, 1)

    # 2. Cross-border ETF premium thermometer
    cross_items: List[Dict[str, Any]] = []
    for inst in CROSS_BORDER_ETF_POOL:
        m = _calc_etf_metrics(storage, inst.ts_code, trade_date)
        if not m:
            continue
        cross_items.append({
            "ts_code": inst.ts_code,
            "name": inst.name,
            "category": inst.category,
            **m,
        })

    cross_items.sort(
        key=lambda x: x["premium_pct"] if x["premium_pct"] is not None else -999.0,
        reverse=True,
    )
    valid_prems = [x["premium_pct"] for x in cross_items if x["premium_pct"] is not None]
    avg_cross_prem = round(mean(valid_prems), 2) if valid_prems else None
    max_cross_prem = max(valid_prems) if valid_prems else None

    if max_cross_prem is not None and max_cross_prem >= CROSS_BORDER_PREMIUM_ALERT_PCT:
        cross_status = f"高溢价警示（最高溢价 {max_cross_prem:+.2f}% ≥ 10%，资金追逐海外资产，警惕A股短期走弱）"
    elif max_cross_prem is not None and max_cross_prem >= CROSS_BORDER_PREMIUM_WARN_PCT:
        cross_status = f"溢价升温（最高溢价 {max_cross_prem:+.2f}%，海外资产吸引力上升）"
    elif avg_cross_prem is not None:
        cross_status = f"情绪平稳（跨境ETF均溢价 {avg_cross_prem:+.2f}%，未见明显资金外流抢筹）"
    else:
        cross_status = "暂无跨境ETF净值/溢价数据"

    # 3. Style rotation & combined regime verdict
    style_signal = "中性观望"
    if broad_net_inflow_yi is not None and total_sector_net_yi is not None:
        if broad_net_inflow_yi >= MARKET_NET_INFLOW_WATCH_YIYUAN and (
            top_sector_cat is not None
            and top_sector_share_pct is not None
            and top_sector_share_pct >= SECTOR_CONCENTRATION_HOT_PCT
        ):
            style_signal = (
                f"政策托底 + 主线共振：宽基大举托底（{broad_net_inflow_yi:+.1f}亿），"
                f"同时行业资金高度聚焦【{top_sector_cat}】（占正向流入 {top_sector_share_pct:.1f}%）"
            )
        elif broad_net_inflow_yi < -10.0 and total_sector_net_yi > 10.0:
            focus = f"【{top_sector_cat}】" if top_sector_cat else "局部行业"
            style_signal = (
                f"典型风格切换（宽基流出 {broad_net_inflow_yi:+.1f}亿 + 行业流入 {total_sector_net_yi:+.1f}亿）："
                f"资金从权重转向{focus}结构性行情"
            )
        elif (
            top_sector_cat is not None
            and top_sector_share_pct is not None
            and top_sector_share_pct >= SECTOR_CONCENTRATION_HOT_PCT
        ):
            style_signal = (
                f"结构性主线确认：【{top_sector_cat}】独占行业正向净流入 {top_sector_share_pct:.1f}%（>50%阈值）"
            )
        elif broad_net_inflow_yi >= MARKET_NET_INFLOW_WATCH_YIYUAN:
            style_signal = "大盘权重主导：宽基净流入明显，行业尚未形成单一高度拥挤主线"
    elif (
        top_sector_cat is not None
        and top_sector_share_pct is not None
        and top_sector_share_pct >= SECTOR_CONCENTRATION_HOT_PCT
    ):
        style_signal = f"热点主线确认：【{top_sector_cat}】净流入集中度达 {top_sector_share_pct:.1f}%"

    return {
        "sector_count": len(sector_items),
        "sector_anomaly_count": sector_anomaly_cnt,
        "total_sector_net_inflow_yi": total_sector_net_yi,
        "top_sector_category": top_sector_cat,
        "top_sector_concentration_pct": top_sector_share_pct,
        "sector_items": sector_items,
        "theme_summary": theme_summary,
        "cross_border_count": len(cross_items),
        "avg_cross_border_premium_pct": avg_cross_prem,
        "max_cross_border_premium_pct": max_cross_prem,
        "cross_border_status": cross_status,
        "cross_border_items": cross_items,
        "style_signal": style_signal,
    }
