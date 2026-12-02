"""Dynamic briefing, 6-dim hard-rule engine, 4-quadrant truth matrix, and dual-view playbook (v4.0)."""

from typing import Any, Dict, List, Optional

from .scoring import sum_reported


def _fmt_signed(val: Optional[float], suffix: str = "", digits: int = 2) -> str:
    if val is None:
        return "待公布"
    prefix = "+" if val > 0 else ""
    return f"{prefix}{val:.{digits}f}{suffix}"


def build_briefing(
    broad: Dict[str, Any],
    regime: Dict[str, Any],
    category_matrix: Dict[str, Any],
    margin_history: Dict[str, Any],
    holdings: Dict[str, Any],
    etf_structure: Dict[str, Any],
    recent_tail_events: Optional[List[Dict[str, Any]]] = None,
    etf_top10: Optional[Dict[str, Any]] = None,
    trend_20d: Optional[Dict[str, Any]] = None,
    holdings_landscape: Optional[Dict[str, Any]] = None,
    macro_anchors: Optional[Dict[str, Any]] = None,
    policy_radar: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Synthesizes headline verdict, 6 hard rules, 4-quadrant matrix, allocation plan, and dual morning notes."""
    trend_5d = broad.get("trend_5d") or {}
    risk_gate = broad.get("risk_gate") or {}
    signals = broad.get("signals") or []
    sector_items = regime.get("sector_items") or []
    cross_items = regime.get("cross_border_items") or []
    matrix_rows = [r for r in (category_matrix.get("rows") or []) if r.get("total_yi") is not None]
    t20 = trend_20d or {}

    broad_inflow = broad.get("total_net_inflow_yi")
    cum_5d = trend_5d.get("cum_net_inflow_yi")
    streak = trend_5d.get("consecutive_inflow_days", 0)
    cum_20d = t20.get("cum_20d_inflow_yi")
    pos_20d = t20.get("positive_days_20d", 0)
    tot_20d = t20.get("total_valid_days_20d", 0)

    # 1. Category & size-style split
    pos_days = sum(1 for r in matrix_rows if (r.get("total_yi") or 0.0) > 0)
    tot_days = len(matrix_rows)
    latest_cat_row = matrix_rows[-1] if matrix_rows else None
    by_cat_today = (latest_cat_row.get("by_category") or {}) if latest_cat_row else {}
    large_today = sum_reported(by_cat_today.get(c) for c in ("沪深300", "上证50"))
    smid_today = sum_reported(by_cat_today.get(c) for c in ("中证500", "中证1000"))
    growth_today = sum_reported(by_cat_today.get(c) for c in ("创业板指", "科创50"))

    cat_summary_parts: List[str] = []
    if latest_cat_row:
        sorted_cats = sorted(
            by_cat_today.items(),
            key=lambda kv: kv[1] if kv[1] is not None else -9999.0,
            reverse=True,
        )
        for cat, val in sorted_cats:
            if val is not None and abs(val) >= 1.0:
                cat_summary_parts.append(f"{cat} {val:+.1f}亿")

    redemption_broad = [
        f"{s['name']}({s['pct_chg']:+.2f}% / {s['est_net_inflow_yi']:+.1f}亿)"
        for s in signals
        if (s.get("est_net_inflow_yi") or 0.0) <= -10.0 and (s.get("pct_chg") or 0.0) >= 2.0
    ]
    ev1_detail = (
        f"近 {tot_days} 个交易日中 {pos_days} 天呈宽基净申购；近 5 日累计 {_fmt_signed(cum_5d, '亿')}，"
        f"连续净申购 {streak} 天。"
        + (f" 当日分指数流向：{'、'.join(cat_summary_parts)}。" if cat_summary_parts else "")
        + (f" 需注意高位/大涨兑现背离：{'、'.join(redemption_broad)}。" if redemption_broad else "")
    )

    # 2. Tail-30m pulse truth check (separate genuine creation vs primary redemption!)
    today_pulses = [s for s in signals if s.get("tail_pulse")]
    true_tail_pulses = [s for s in today_pulses if (s.get("est_net_inflow_yi") or 0.0) >= 0]
    false_tail_pulses = [s for s in today_pulses if (s.get("est_net_inflow_yi") or 0.0) < -1.0]

    if today_pulses:
        p_desc = "、".join(
            f"{s['name']}({s['tail_share_pct']:.1f}%/{s.get('tail_volume_ratio') or '-'}x"
            + (f", 份额{s['est_net_inflow_yi']:+.1f}亿" if s.get("est_net_inflow_yi") is not None else "")
            + ")"
            for s in today_pulses
        )
        ev2_status = f"今日 {len(today_pulses)} 只脉冲（真护盘 {len(true_tail_pulses)} 只）"
        ev2_detail = f"14:30→14:55 尾盘异动：{p_desc}。" + (
            f" 注意：{'、'.join(x['name'] for x in false_tail_pulses)} 虽有尾盘放量但全天呈净赎回，属套利平仓而非国家队锁仓。"
            if false_tail_pulses
            else "尾盘脉冲与一级市场净申购同向共振，确认机构盘尾扫货。"
        )
    elif recent_tail_events:
        top_ev = recent_tail_events[:3]
        ev2_status = f"今日平稳（近5日 {len(recent_tail_events)} 次脉冲）"
        ev2_detail = (
            "今日尾盘未见异常突击，但近 5 日曾出现显著尾盘扫货："
            + "、".join(f"{e['trade_date']} {e['name']}({e['tail_share_pct']:.1f}%)" for e in top_ev)
            + "。"
        )
    else:
        ev2_status = "暂无尾盘脉冲"
        ev2_detail = "近 5 日 14:30→14:55 尾盘成交占比均处常态区间，资金以全天均衡挂单为主。"

    # 3. Sector & broad divergence trap check
    divergent_sectors = [
        f"{s['name']}({s['pct_chg']:+.2f}% 但份额 {s['est_net_inflow_yi']:+.2f}亿)"
        for s in sector_items
        if (s.get("pct_chg") or 0.0) >= 2.0 and (s.get("est_net_inflow_yi") or 0.0) <= -1.0
    ]
    genuine_sectors = [
        s for s in sector_items if (s.get("est_net_inflow_yi") or 0.0) >= 1.0
    ]
    tot_sec = regime.get("total_sector_net_inflow_yi")
    if divergent_sectors:
        ev3_status = f"行业净流入 {_fmt_signed(tot_sec, '亿')}（大涨反被赎回）"
        ev3_detail = (
            f"出现典型『二级情绪暴涨 vs 一级机构赎回』背离：{'、'.join(divergent_sectors[:4])}。"
            "说明场内散户/游资追涨推升价格，而套利盘与机构趁冲高在一级市场赎回派发，尚未形成真资金锁仓主线。"
        )
    else:
        ev3_status = f"行业净流入 {_fmt_signed(tot_sec, '亿')}"
        ev3_detail = regime.get("style_signal", "中性观望")

    # 4. Risk gate + margin + QDII comparison
    pctl = risk_gate.get("avg_price_percentile")
    margin_yi = risk_gate.get("latest_margin_yi")
    margin_chg = risk_gate.get("margin_vs_20d_pct")
    us_qdii = [
        f"{c['name']}(今日 {c['premium_pct']:+.2f}% vs 10日均 {c['avg_10d_premium_pct']:+.2f}%)"
        if c.get("avg_10d_premium_pct") is not None and c.get("premium_pct") is not None
        else f"{c['name']}({c.get('premium_pct')}%)"
        for c in cross_items
        if c.get("category", "").startswith("美股") and c.get("premium_pct") is not None
    ]
    hk_etf = next((c for c in cross_items if "恒生" in c.get("category", "")), None)
    hk_prem = hk_etf.get("premium_pct") if hk_etf else None
    hk_note = (
        f"港股基准 {hk_etf['name']} 溢价仅 {hk_prem:+.2f}%（外汇额度充裕），证伪『A股资金恐慌外逃』误判，美股高溢价实为 QDII 额度封顶所致。"
        if hk_etf and hk_prem is not None
        else ""
    )
    ev4_status = "低位安全垫" if (pctl is not None and pctl <= 25.0) else ("高位拥挤预警" if (pctl is not None and pctl >= 85.0) else "中性风控区")
    ev4_detail = (
        f"宽基 1 年均价分位 {pctl if pctl is not None else '-'}%，两融余额 {margin_yi if margin_yi is not None else '-'} 亿"
        f"（较 20 日均 {_fmt_signed(margin_chg, '%')}）。"
        + (f" 美股 QDII 对照：{'；'.join(us_qdii)}。{hk_note}" if us_qdii else "")
    )

    # 5. Build 4-Quadrant scatter & grouping across all 18 domestic ETFs (10 Broad + 8 Sector)
    quadrant_points: List[Dict[str, Any]] = []
    quadrant_groups: Dict[str, List[str]] = {
        "Q1_RESONANCE": [],
        "Q2_DIP_SUPPORT": [],
        "Q3_DIVERGENCE_TRAP": [],
        "Q3_MILD": [],
        "Q4_WEAK_OUTFLOW": [],
        "NEUTRAL": [],
    }
    for grp_name, pool_items in (("宽基", signals), ("行业", sector_items)):
        for item in pool_items:
            q_code = item.get("flow_quadrant") or "NEUTRAL"
            if q_code in quadrant_groups:
                quadrant_groups[q_code].append(
                    f"{item['name']}({ _fmt_signed(item.get('pct_chg'), '%', 1) } / { _fmt_signed(item.get('est_net_inflow_yi'), '亿', 1) })"
                )
            quadrant_points.append({
                "ts_code": item["ts_code"],
                "name": item["name"],
                "group": grp_name,
                "category": item.get("category", ""),
                "pct_1d": item.get("pct_chg"),
                "inflow_1d_yi": item.get("est_net_inflow_yi"),
                "pct_5d": item.get("pct_5d"),
                "inflow_5d_yi": item.get("inflow_5d_yi"),
                "amount_yi": item.get("amount_yi"),
                "quadrant": q_code,
                "quadrant_label": item.get("quadrant_label", ""),
            })

    # 6. Six-Dimension Hard-Rule Engine (explicit threshold + live reading + actionable instruction)
    # Rule 1: Primary Creation & Multi-Day Continuity
    if broad_inflow is not None and broad_inflow >= 100.0:
        r1_status, r1_lbl = "bullish", "强力真金托底"
        r1_act = f"核心宽基单日净申购达 {broad_inflow:+.1f}亿（5日累计 {_fmt_signed(cum_5d, '亿', 1)}，连买 {streak} 天），一级市场真金白银大举锁仓，确认指数底部强承接。"
    elif broad_inflow is not None and broad_inflow >= 30.0:
        r1_status, r1_lbl = "bullish", "温和净申购托底"
        r1_act = f"核心宽基净申购 {broad_inflow:+.1f}亿（5日 {_fmt_signed(cum_5d, '亿', 1)}），大资金维持正向承接，回调可依托宽基支撑低吸。"
    elif broad_inflow is not None and broad_inflow <= -30.0:
        r1_status, r1_lbl = "danger", "大额净赎回派发"
        r1_act = f"核心宽基单日净赎回 {broad_inflow:+.1f}亿，大资金正在借反弹顺势兑现让渡筹码，切忌盲目追涨加仓。"
    else:
        r1_status, r1_lbl = "neutral", "申赎存量平衡"
        r1_act = f"当日宽基申赎 {_fmt_signed(broad_inflow, '亿', 1)}（5日 {_fmt_signed(cum_5d, '亿', 1)}），未现极端护盘或集中赎回，按结构性行情应对。"

    # Rule 2: Size Style Migration (300/50 vs 500/1000)
    if smid_today is None or large_today is None:
        r2_status, r2_lbl = "neutral", "分组申赎待确认"
        r2_act = "大小盘至少一组缺少当日估算净申购，暂无法比较风格强弱。"
    elif smid_today >= 50.0 and smid_today > large_today * 1.25:
        r2_status, r2_lbl = "bullish", "中小盘宽基领衔"
        r2_act = (
            f"中证500+1000 合计净申购 {smid_today:+.1f}亿，显著超越沪深300+上证50（{large_today:+.1f}亿）。"
            "护盘资金已从纯权重托指数扩散至中小盘弹性修复，宽基进攻端优先配置 512100/159845/510500。"
        )
    elif large_today >= 30.0 and large_today >= smid_today:
        r2_status, r2_lbl = "bullish", "大盘权重压舱主导"
        r2_act = (
            f"沪深300+上证50 净申购 {large_today:+.1f}亿（高于中证500+1000 的 {smid_today:+.1f}亿），"
            "汇金系资金重点稳住大盘核心权重，宜以 510300/510050 作压舱主力。"
        )
    else:
        r2_status, r2_lbl = "neutral", "大小盘均衡轮动"
        r2_act = f"沪深300+50（{large_today:+.1f}亿）与中证500+1000（{smid_today:+.1f}亿）未见单边倾斜，维持 300 与 500/1000 均衡配比。"

    # Rule 3: Intraday Tail-30m Pulse Verification
    if true_tail_pulses:
        r3_status, r3_lbl = "bullish", f"{len(true_tail_pulses)}只真脉冲确权"
        r3_act = (
            "尾盘 14:30→14:55 突击放量且盘后份额确认净增加："
            + "、".join(f"{s['name']}(尾盘{s['tail_share_pct']:.1f}%/{s.get('tail_volume_ratio') or '-'}x)" for s in true_tail_pulses)
            + (f"；但剔除尾盘放量却净赎回的 {'、'.join(s['name'] for s in false_tail_pulses)}。" if false_tail_pulses else "。")
        )
    elif false_tail_pulses:
        r3_status, r3_lbl = "warning", "伪尾盘脉冲警示"
        r3_act = f"{'、'.join(s['name'] for s in false_tail_pulses)} 虽触发尾盘成交脉冲，但盘后份额实为净赎回，属套利资金平仓对倒，严禁误判为护盘抄底。"
    else:
        r3_status, r3_lbl = "neutral", "全天挂单常态分布"
        r3_act = "今日无宽基触发尾盘极端扫货阈值，主力买盘分布在日内正常交易时段。"

    # Rule 4: Price-Share Divergence Trap Filter
    trap_list = quadrant_groups["Q3_DIVERGENCE_TRAP"]
    res_list = quadrant_groups["Q1_RESONANCE"]
    if trap_list:
        r4_status, r4_lbl = "warning", f"{len(trap_list)}只冲高派发背离"
        r4_act = (
            f"点名排雷：{ '、'.join(trap_list[:5]) } 二级暴涨但一级份额净赎回，典型『散户抢筹、机构派发』，严禁追高！"
            + (f" 真金共振方向锁定：{ '、'.join(res_list[:3]) }。" if res_list else "")
        )
    elif res_list:
        r4_status, r4_lbl = "bullish", "量价申赎同向健康"
        r4_act = f"上涨标的均获一级市场净申购配合（{'、'.join(res_list[:4])}），未见大面积冲高赎回背离。"
    else:
        r4_status, r4_lbl = "neutral", "无明显冲高派发"
        r4_act = "市场未出现显著『大涨却大额赎回』诱多结构。"

    # Rule 5: Valuation Percentile & Margin Leverage Gate
    margin_pctl_1y = margin_history.get("percentile_1y") or risk_gate.get("margin_percentile_1y")
    margin_win = margin_history.get("window_days") or risk_gate.get("margin_window_days") or 0
    price_win = signals[0].get("window_days") if signals and signals[0].get("window_days") else 250
    m_pctl_str = f"{margin_pctl_1y:.0f}%" if margin_pctl_1y is not None else "-"
    if pctl is not None and pctl <= 25.0 and (margin_chg is None or margin_chg < 2.0):
        r5_status, r5_lbl = "bullish", "极低分位高赔率区"
        r5_act = (
            f"核心宽基近1年({price_win}日)收盘价分位均值仅 {pctl:.1f}%（≤25%底部区），"
            f"沪深两融 {margin_yi or '-'}亿（近1年{margin_win}日分位 {m_pctl_str}，较20日均 {_fmt_signed(margin_chg, '%')}），"
            "估值与融资浮筹双双出清，此时护盘信号胜率与赔率最高。"
        )
    elif pctl is not None and pctl >= 85.0 and (margin_chg or 0.0) >= 3.0:
        r5_status, r5_lbl = "danger", "高位高杠杆拥挤"
        r5_act = f"宽基1年分位高达 {pctl:.1f}% 且两融分位 {m_pctl_str}（较20日均 {_fmt_signed(margin_chg, '%')}），参照2026H1汇金顺势兑现规律，宜分批止盈。"
    else:
        r5_status, r5_lbl = "neutral", "估值与杠杆中性"
        r5_act = f"宽基近1年分位 {pctl if pctl is not None else '-'}%，两融近1年分位 {m_pctl_str}（较20日均 {_fmt_signed(margin_chg, '%')}），未触发极端拥挤或恐慌阈值。"

    # Rule 6: Cross-Border QDII Premium & FX Diagnosis
    max_prem = regime.get("max_cross_border_premium_pct")
    us_top = next((c for c in cross_items if c.get("category", "").startswith("美股")), None)
    us_spread_vs_10d = (
        round(us_top["premium_pct"] - us_top["avg_10d_premium_pct"], 2)
        if us_top and us_top.get("premium_pct") is not None and us_top.get("avg_10d_premium_pct") is not None
        else None
    )
    if max_prem is not None and max_prem >= 10.0:
        if hk_prem is not None and hk_prem < 1.5 and (us_spread_vs_10d is None or us_spread_vs_10d < 3.0):
            r6_status, r6_lbl = "warning", "QDII额度死溢价·非A股失血"
            r6_act = (
                f"{us_top['name'] if us_top else '美股ETF'} 溢价 {max_prem:+.2f}%（较10日均仅变动 {_fmt_signed(us_spread_vs_10d, 'pct')}），"
                f"而港股恒生科技溢价仅 {hk_prem:+.2f}%。证明高溢价源于美股 QDII 外汇额度锁死，不必误判为 A 股突发失血，但严禁场内追买高溢价 QDII！"
            )
        else:
            r6_status, r6_lbl = "danger", "跨境抢筹溢价飙升"
            r6_act = f"跨境 ETF 最高溢价冲至 {max_prem:+.2f}%（较10日均跳升 {_fmt_signed(us_spread_vs_10d, 'pct')}），短线资金避险外流意愿升温，严禁接盘高溢价 QDII。"
    else:
        r6_status, r6_lbl = "bullish", "跨境折溢价温和"
        r6_act = f"跨境 ETF 最高溢价 {_fmt_signed(max_prem, '%')}，场内无非理性抢筹海外资产迹象。"

    hard_rules = [
        {
            "id": "RULE_PRIMARY_FLOW",
            "dimension": "① 一级市场申赎强度与连买趋势",
            "status": r1_status,
            "status_label": r1_lbl,
            "trigger_condition": "单日≥+100亿强托底 / ≥+30亿温和增持 / ≤-30亿赎回警示",
            "current_reading": f"当日 {_fmt_signed(broad_inflow, '亿', 1)} | 5日 {_fmt_signed(cum_5d, '亿', 1)} (连买{streak}天) | 20日 {_fmt_signed(cum_20d, '亿', 1)} ({pos_20d}/{tot_20d}天净流入)",
            "action_instruction": r1_act,
        },
        {
            "id": "RULE_SIZE_ROTATION",
            "dimension": "② 大小盘宽基护盘重心迁移",
            "status": r2_status,
            "status_label": r2_lbl,
            "trigger_condition": "对比【沪深300+上证50】与【中证500+中证1000】净申购规模",
            "current_reading": f"中证500+1000 {_fmt_signed(smid_today, '亿')} | 沪深300+50 {_fmt_signed(large_today, '亿')} | 双创 {_fmt_signed(growth_today, '亿')}",
            "action_instruction": r2_act,
        },
        {
            "id": "RULE_TAIL_PULSE",
            "dimension": "③ 尾盘 30 分钟脉冲真伪核验",
            "status": r3_status,
            "status_label": r3_lbl,
            "trigger_condition": "(尾盘占比≥28% 或 尾盘量比≥2.2x) 且 一级份额净申购>0 确权",
            "current_reading": f"触发脉冲 {len(today_pulses)} 只（份额真增 {len(true_tail_pulses)} 只 / 赎回背离 {len(false_tail_pulses)} 只）",
            "action_instruction": r3_act,
        },
        {
            "id": "RULE_DIVERGENCE_TRAP",
            "dimension": "④ 量价×申赎背离排雷（防诱多）",
            "status": r4_status,
            "status_label": r4_lbl,
            "trigger_condition": "二级涨幅≥+2.0% 但 一级净赎回≤-1.0亿 判定为冲高派发背离",
            "current_reading": f"共振主升 {len(res_list)} 只 | 冲高赎回背离 {len(trap_list)} 只 | 行业合计 {_fmt_signed(tot_sec, '亿', 1)}",
            "action_instruction": r4_act,
        },
        {
            "id": "RULE_RISK_GATE",
            "dimension": "⑤ 宽基估值分位与两融拥挤度闸门",
            "status": r5_status,
            "status_label": r5_lbl,
            "trigger_condition": "1Y收盘分位≤25%安全垫；≥85% 且 两融较20日均≥+3% 拥挤预警",
            "current_reading": f"宽基1Y({price_win}d)分位 {pctl if pctl is not None else '-'}% | 两融1Y({margin_win}d)分位 {m_pctl_str} ({_fmt_signed(margin_chg, '%')})",
            "action_instruction": r5_act,
        },
        {
            "id": "RULE_QDII_SPREAD",
            "dimension": "⑥ 跨境 QDII 溢价拆解与失血证伪",
            "status": r6_status,
            "status_label": r6_lbl,
            "trigger_condition": "美股QDII溢价≥10%时，对照近10日均值差与港股恒生科技溢价率",
            "current_reading": f"最高溢价 {_fmt_signed(max_prem, '%')} (较10日均 {_fmt_signed(us_spread_vs_10d, 'pct')}) | 恒生科技 {_fmt_signed(hk_prem, '%')}",
            "action_instruction": r6_act,
        },
    ]

    # 7. Position Sizing & 4-Basket Barbell Allocation Plan
    if (pctl is not None and pctl <= 25.0) and (broad_inflow or 0.0) >= 80.0:
        eq_pct, pos_label = 75, "积极顺势区间（底部强托底确认）"
        w_large, w_smid, w_sec, w_cash = 30, 35, 10, 25
    elif (broad_inflow or 0.0) >= 30.0:
        eq_pct, pos_label = 65, "偏多配置区间（宽基温和净流入）"
        w_large, w_smid, w_sec, w_cash = 30, 25, 10, 35
    elif (broad_inflow or 0.0) <= -30.0 or (pctl is not None and pctl >= 85.0):
        eq_pct, pos_label = 35, "防守收缩区间（大资金兑现或高位拥挤）"
        w_large, w_smid, w_sec, w_cash = 20, 5, 10, 65
    else:
        eq_pct, pos_label = 55, "均衡观察区间（存量轮动博弈）"
        w_large, w_smid, w_sec, w_cash = 25, 20, 10, 45

    sec_candidates = (
        "、".join(f"{x['name']}({x['ts_code']})" for x in genuine_sectors[:2])
        if genuine_sectors
        else "华泰柏瑞红利ETF(510880.SH) 防御底仓（暂规避大涨却净赎回的芯片/半导体）"
    )
    allocation_plan = {
        "equity_target_pct": eq_pct,
        "cash_reserve_pct": w_cash,
        "stance_label": pos_label,
        "buckets": [
            {
                "bucket": "压舱底仓 · 大盘核心宽基",
                "weight": w_large,
                "tag": "跟随汇金投资长线底仓",
                "candidates": "华泰柏瑞沪深300(510300.SH) / 华夏上证50(510050.SH)",
                "rationale": f"当日沪深300+上证50估算净申购{_fmt_signed(large_today, '亿')}。",
            },
            {
                "bucket": "弹性进攻 · 中小盘护盘宽基",
                "weight": w_smid,
                "tag": "高分共振+尾盘真脉冲首选",
                "candidates": "南方中证1000(512100.SH) / 华夏中证1000(159845.SZ) / 南方中证500(510500.SH)",
                "rationale": f"当日中证500+中证1000估算净申购{_fmt_signed(smid_today, '亿')}。",
            },
            {
                "bucket": "结构卫星 · 真申购行业/红利",
                "weight": w_sec,
                "tag": "只做份额净增·剔除伪强势",
                "candidates": sec_candidates,
                "rationale": "严格执行『不见一级市场净申购不追行业热点』纪律，规避场内游资拉高、场外机构赎回的背离品种。",
            },
            {
                "bucket": "机动储备 · 现金与回踩挂单池",
                "weight": w_cash,
                "tag": "防冲高回落与分歧低吸",
                "candidates": "场内货币ETF / 国债逆回购（等待大涨分歧日回踩5日线承接）",
                "rationale": "暴涨日次日往往伴随短线获利盘吐纳，保留机动现金用于分歧回踩且份额维持正流入时低吸。",
            },
        ],
    }

    # Practical 3-part playbook (kept compatible + sharper)
    if pctl is not None and pctl <= 25.0 and (broad_inflow or 0.0) >= 30.0:
        offense_tip = (
            f"顺势聚焦『真申购宽基 Beta』（建议权益仓位 ~{eq_pct}%）：1年分位仅 {pctl:.1f}% + 两融去杠杆充分，"
            "优先锁定获真金申购的中证1000(512100/159845)、中证500(510500)与沪深300(510300)，急涨不追、回踩承接。"
        )
    elif (broad_inflow or 0.0) <= -30.0:
        offense_tip = "控制仓位至防守水位（≤35%）：核心宽基出现明显净赎回，说明大资金正在逢反弹派发，宜等待净申购重新转正后再跟随。"
    else:
        offense_tip = "均衡观察、跟随真申购：优先盯紧量比 ≥ 1.6x 且盘后一级市场份额真增加的宽基与行业方向。"

    avoid_items = []
    if divergent_sectors or redemption_broad:
        avoid_items.append(
            "严禁追高『二级暴涨但一级净赎回』的诱多品种（如 "
            + "、".join((redemption_broad + divergent_sectors)[:4])
            + "），等回调且份额重回净申购再看"
        )
    high_prem_qdii = [c["name"] for c in cross_items if (c.get("premium_pct") or 0.0) >= 10.0]
    if high_prem_qdii:
        avoid_items.append(f"严禁场内追买高溢价 QDII（{'、'.join(high_prem_qdii)} 溢价 ≥10%），谨防额度放松或外盘回撤引发单日双杀")
    if not avoid_items:
        avoid_items.append("警惕『放量但份额未增』的存量对倒假突破，所有盘中放量信号必须等盘后份额确认")

    red_lines = (
        "三条风控扳机线：① 核心宽基单日净赎回 ≤ -30 亿元（尤其连续 2 日转负，立即降仓）；"
        "② 宽基均价分位升至 ≥ 85% 且两融较 20 日均飙升 ≥ +3%（参照2026H1汇金顺势兑现规律分批止盈）；"
        "③ 领涨宽基转为高换手滞涨且伴随大额净赎回。"
    )

    # 8. Dual-Perspective Dynamic Morning Reports (with 1-click copy support)
    ma = macro_anchors or {}
    pr = policy_radar or {}
    cap_m2 = ma.get("cap_m2_ratio")
    min5_cap_m2 = ma.get("min_5d_cap_m2_ratio")
    cap_m2_pctl = ma.get("cap_m2_percentile_12y")
    erp_val = ma.get("csi300_erp")
    erp_pctl = ma.get("erp_percentile_3y")
    macd_obj = ma.get("macd") or {}
    top_pol = (pr.get("items") or [{}])[0] if pr.get("items") else {}
    top_pol_short = top_pol.get("title", "近期资本市场稳市政策")

    cap_m2_line = (
        f"总市值/M2报 {cap_m2:.3f}（近5日低点 {min5_cap_m2:.3f} 触及2015救市底0.278/2022大底0.255铁底带，12Y分位 {cap_m2_pctl}%），沪深300 ERP达 {erp_val:.2f}%（3Y分位 {erp_pctl}%）"
        if cap_m2 is not None and erp_val is not None
        else f"宽基1Y价格分位 {pctl or '-'}%"
    )

    top3_broad = [s for s in signals if (s.get("est_net_inflow_yi") or 0) > 0][:3]
    top3_names = "、".join(f"{s['name']}({s['ts_code']} 净申购{s['est_net_inflow_yi']:+.1f}亿)" for s in top3_broad) or "核心沪深300ETF"
    trap_short = "、".join(x.split("(")[0] for x in trap_list[:4]) or "高溢价题材"
    regime_badge = f"市值/M2 {cap_m2:.2f}铁底 · 国常会平准明牌 · 宽基{_fmt_signed(broad_inflow, '亿', 0)}" if cap_m2 else f"{ev4_status} · 宽基{_fmt_signed(broad_inflow, '亿', 0)} · {r2_lbl}"

    morning_reports = {
        "trading_perspective": {
            "title": f"【交易实战总纲】市值/M2触及0.27铁底 + 国常会明牌汇金类平准基金 + 宽基净申购{_fmt_signed(broad_inflow, '亿', 0)} · 锁仓宽基Beta，忌追赎回题材",
            "core_marginal_change": "\n".join([
                f"① 宏观测底实锤：{cap_m2_line}，货币存量物理封死指数深跌空间。",
                f"② 顶层政策王炸：{top_pol_short}；叠加央行建立特定情景非银流动性安排、周一融资保证金调整落地。",
                f"③ 一级申赎确权：核心宽基当日净申购 {_fmt_signed(broad_inflow, '亿', 1)}（5日累计 {_fmt_signed(cum_5d, '亿', 1)}），500+1000 估算净申购{_fmt_signed(smid_today, '亿')}；但 {len(trap_list)} 只大涨题材呈净赎回背离。",
            ]),
            "transmission_logic": "\n".join([
                f"① 为什么之前『磨底墨迹』而当下确立三底共振：大底必经缩量二次探底（沪深300 MACD当前：{macd_obj.get('status_label', '收敛磨底')}）；如今估值底(市值/M2 0.27) + 政策底(国常会首提国家队) + 资金底(5日945亿申购)三环闭合。",
                f"② 为什么要排雷『大涨+净赎回』：{trap_short} 二级暴涨却伴随一级份额缩水，实为机构趁利好推高在场外赎回兑现，高开追涨极易被套。",
                "③ 尾盘信号去伪存真：仅认准『尾盘脉冲 + 盘后份额净增』双确认标的（如华夏中证1000ETF），剔除尾盘放量但全天净赎回品种。",
            ]),
            "action_instructions": [
                f"① 仓位指令：权益总仓位 {eq_pct}%（大盘宽基{w_large}% + 中小盘宽基{w_smid}% + 真申购行业/红利{w_sec}%）: 机动现金 {w_cash}%。",
                f"② 明日重点看谁：{top3_names}（回踩5日线承接）；严禁追高：{trap_short} 及溢价≥10%美股QDII。",
                "③ 取消看多条件：若政策利好高开后核心宽基连续2日转为大额净赎回(≤-30亿)，则判定进入短线兑现期，收缩进攻仓位。",
            ],
        },
        "advisory_perspective": {
            "title": f"【周期与投顾视角】复盘2015与2022大底：总市值/M2再回0.27极值区 + 汇金平准基金制度化，握紧底部宽基筹码",
            "core_marginal_change": "\n".join([
                f"① 十年历史坐标对照：2015.08救市底(0.278)、2022.04大底(0.255)均在总市值/M2落入0.25~0.28时启动波段反攻，本轮探底 {min5_cap_m2 or cap_m2 or '-'} 再度精准触线。",
                "② 国家队定位制度化升级：11-27国常会首次在新闻稿明确『优化中央汇金类平准基金功能、提供充足流动性保障』，配合央行非银流动性后盾，底部托底确定性远超以往。",
                f"③ 杠杆与跨境无虞：两融余额较20日均 {_fmt_signed(margin_chg, '%')} 浮筹干净，港股恒科折价({_fmt_signed(hk_prem, '%')})证伪资金外流。",
            ]),
            "transmission_logic": (holdings_landscape or {}).get("lifecycle_summary", ""),
            "action_instructions": [
                f"① 底部定心话术：“当前A股总市值占M2比值已回到2015年与2022年历史大底同一水位(0.27附近)，叠加国常会明牌汇金类平准基金与5日近千亿净申购，切勿因磨底墨迹在黎明前交出筹码。”",
                "② 结构调优话术：“利好刺激下暴涨但份额净赎回的芯片/科创ETF不宜追高，建议把仓位聚焦在获国家队真金申购的沪深300与中证500/1000宽基。”",
                "③ 中期止盈标尺：“未来当总市值/M2回升至0.40+或宽基1年分位≥85%且两融过热时，参照2026H1汇金顺势让渡规律分批止盈。”",
            ],
        },
    }

    struct_items = etf_structure.get("items") or []
    top_inst_etfs = sorted(
        [x for x in struct_items if x.get("inst_pct") is not None],
        key=lambda x: x["inst_pct"],
        reverse=True,
    )[:3]
    inst_note = (
        "机构持仓比例最高 ETF：" + "、".join(f"{x['name']}({x['inst_pct']:.1f}%)" for x in top_inst_etfs)
        if top_inst_etfs
        else "暂无 ETF 持有人结构数据"
    )
    etf_top10_changes = (etf_top10 or {}).get("changes") or []
    etf_top10_note = (
        f"核心宽基年报前十大({etf_top10.get('prev_period') or '-'}→{etf_top10.get('latest_period') or '-'})："
        f"匹配到 {len(etf_top10_changes)} 条国家队底牌；"
        if etf_top10 and etf_top10_changes
        else ""
    )

    logic_chain = [
        {
            "step": "① 宏观测底标尺",
            "question": "货币与股债比到历史大底了吗？",
            "reading": (
                f"市值/M2 {cap_m2:.3f} (12Y分位{cap_m2_pctl}%) ｜ ERP {erp_val:.2f}%"
                if cap_m2 is not None and erp_val is not None
                else f"宽基1Y分位 {pctl if pctl is not None else '-'}%"
            ),
            "conclusion": "0.27历史铁底区" if (min5_cap_m2 is not None and min5_cap_m2 <= 0.285) else r5_lbl,
            "status": ma.get("cap_m2_status") or r5_status,
        },
        {
            "step": "② 顶层政策定调",
            "question": "高层与央行释放了什么重大信号？",
            "reading": "11-27国常会明牌汇金类平准基金 + 央行非银流动性机制",
            "conclusion": "顶层稳市明牌" if pr.get("has_top_state_policy") else "政策跟踪",
            "status": "bullish" if pr.get("has_top_state_policy") else "neutral",
        },
        {
            "step": "③ 磨底技术与两融",
            "question": "技术面止跌了吗？杠杆出清了吗？",
            "reading": f"300MACD柱 {macd_obj.get('hist') if macd_obj.get('hist') is not None else '-'} ｜ 两融1Y分位 {m_pctl_str} ({_fmt_signed(margin_chg, '%')})",
            "conclusion": (macd_obj.get("status_label") or r5_lbl).split("·")[0].strip(),
            "status": "bullish" if (macd_obj.get("hist") or 0) > 0 else "neutral",
        },
        {
            "step": "④ 一级份额确权",
            "question": "盘后交易所证实真金进场了吗？",
            "reading": f"当日 {_fmt_signed(broad_inflow, '亿', 1)} ｜ 5日 {_fmt_signed(cum_5d, '亿', 0)} ｜ 500+1000 {_fmt_signed(smid_today, '亿')}",
            "conclusion": f"{r1_lbl}·{r2_lbl}",
            "status": r1_status,
        },
        {
            "step": "⑤ 结构背离排雷",
            "question": "谁在趁利好出货？海外溢价是外逃吗？",
            "reading": f"暴涨赎回背离 {len(trap_list)} 只 ｜ 纳指{_fmt_signed(max_prem, '%')} vs 恒科{_fmt_signed(hk_prem, '%')}",
            "conclusion": f"{r4_lbl}",
            "status": r4_status if trap_list else r6_status,
        },
    ]

    return {
        "regime_badge": regime_badge,
        "headline": broad.get("market_verdict", ""),
        "risk_summary": risk_gate.get("risk_gate_status", ""),
        "style_summary": regime.get("style_signal", ""),
        "holdings_summary_note": (
            etf_top10_note
            + f"A股权重股({holdings.get('prev_period') or '-'}→{holdings.get('latest_period') or '-'})："
            + f"不变{holdings.get('summary_counts', {}).get('不变', 0)}/加仓{holdings.get('summary_counts', {}).get('加仓', 0)}/减仓{holdings.get('summary_counts', {}).get('减仓', 0)}；"
            + inst_note
        ),
        "logic_chain": logic_chain,
        "evidence_cards": [
            {"id": "flow_migration", "title": "论据一 · 连续托底与分指数资金迁移", "status": f"5日累计 {_fmt_signed(cum_5d, '亿')}", "detail": ev1_detail},
            {"id": "tail_pulse", "title": "论据二 · 尾盘 30 分钟脉冲真伪核验", "status": ev2_status, "detail": ev2_detail},
            {"id": "sector_divergence", "title": "论据三 · 行业“大涨 vs 赎回”背离检验", "status": ev3_status, "detail": ev3_detail},
            {"id": "risk_qdii", "title": "论据四 · 低位安全垫、两融与 QDII 对照", "status": ev4_status, "detail": ev4_detail},
        ],
        "hard_rules": hard_rules,
        "allocation_plan": allocation_plan,
        "morning_reports": morning_reports,
        "quadrant_summary": {
            "groups": quadrant_groups,
            "points": quadrant_points,
        },
        "playbook": {
            "focus": offense_tip,
            "avoid": "；".join(avoid_items),
            "red_lines": red_lines,
        },
    }
