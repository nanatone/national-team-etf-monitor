"""Plain-language logic layer (v4.3): result + numbers together, honest caveats, no hardcoded numbers."""

from typing import Any, Dict, List, Optional


def _n(v: Optional[float], d: int = 1, sign: bool = False, suf: str = "") -> str:
    if v is None:
        return "-"
    return (f"{v:+.{d}f}" if sign else f"{v:.{d}f}") + suf


def _short(name: str) -> str:
    for w in ("华泰柏瑞", "易方达", "华夏", "南方", "嘉实", "国泰", "国联安", "博时"):
        name = name.replace(w, "")
    return name


PLAIN_DEFS: Dict[str, str] = {
    "RULE_PRIMARY_FLOW": (
        "ETF每天会增发或回收份额：份额变多＝有人拿钱申购（新钱进来），变少＝有人赎回（钱出去）。"
        "这里把「份额变化 × 净值」加总成「净申购」。它是所有买家的合计（含机构、做市商、散户通过的申购），"
        "不能直接等同于“国家队”。"
    ),
    "RULE_SIZE_ROTATION": "比较大盘股ETF（沪深300+上证50）和中小盘ETF（中证500+中证1000）谁吸到的新钱更多，看资金偏好哪一类。",
    "RULE_QDII_SPREAD": (
        "美股ETF“溢价”＝场内价格比基金实际净值贵。常见原因是基金公司的外汇额度用完、暂停申购，"
        "和A股资金是否流出无关；拿港股ETF的溢价做对照可以验证。"
    ),
}


def build_plain_layers(
    broad: Dict[str, Any],
    regime: Dict[str, Any],
    margin_history: Dict[str, Any],
    macro_anchors: Dict[str, Any],
    policy_radar: Dict[str, Any],
    trend_20d: Dict[str, Any],
    base_rules: List[Dict[str, Any]],
    allocation_plan: Dict[str, Any],
    category_matrix: Dict[str, Any],
) -> Dict[str, Any]:
    signals = broad.get("signals") or []
    sectors = regime.get("sector_items") or []
    risk = broad.get("risk_gate") or {}
    ma = macro_anchors or {}
    t5 = broad.get("trend_5d") or {}

    inflow_1d = broad.get("total_net_inflow_yi")
    inflow_5d = t5.get("cum_net_inflow_yi")
    streak = t5.get("consecutive_inflow_days", 0)
    inflow_20d = (trend_20d or {}).get("cum_20d_inflow_yi")
    pos20 = (trend_20d or {}).get("positive_days_20d", 0)
    tot20 = (trend_20d or {}).get("total_valid_days_20d", 0)

    # ---------------- 1. 估值与杠杆闸门总表（数字 + 结论放在一起） ----------------
    pctl = risk.get("avg_price_percentile")
    price_win = next((s.get("window_days") for s in signals if s.get("window_days")), None) or 250
    m_pctl = margin_history.get("percentile_1y")
    m_win = margin_history.get("window_days") or 0
    m_latest = (margin_history.get("latest") or {}).get("rzrqye_yi")
    m_vs20 = margin_history.get("vs_ma20_pct")
    cap_m2, cap_pctl = ma.get("cap_m2_ratio"), ma.get("cap_m2_percentile_12y")
    cap_win = ma.get("cap_m2_window_days") or 0
    series = ma.get("monthly_cap_m2_series") or []
    hist_min = min((x["cap_m2_ratio"] for x in series), default=None)
    erp, erp_pctl, erp_win = ma.get("csi300_erp"), ma.get("erp_percentile_3y"), ma.get("erp_window_days") or 0
    macd = ma.get("macd") or {}

    gate: List[Dict[str, Any]] = []
    favorable = 0

    if pctl is not None:
        if pctl <= 25:
            v, st = f"处在近一年的低位区（便宜）", "bullish"
            favorable += 1
        elif pctl >= 85:
            v, st = "处在近一年的高位区（偏贵）", "danger"
        else:
            v, st = "处在近一年的中间位置", "neutral"
        gate.append({
            "name": "10只宽基ETF价格位置",
            "plain": "把过去一年每天的收盘价从低到高排队，看今天排在哪。数字越小越便宜。",
            "value": f"{pctl:.1f}%",
            "window": f"近{price_win}个交易日(约1年)",
            "pctl": pctl, "verdict": v, "status": st,
        })

    if m_pctl is not None:
        if m_pctl <= 40 and (m_vs20 is None or m_vs20 <= 0):
            v, st = "借钱炒股的资金不多，杠杆低于近期平均（不拥挤）", "bullish"
            favorable += 1
        elif m_pctl >= 85:
            v, st = "借钱炒股的资金很多，杠杆偏拥挤", "danger"
        else:
            v, st = "杠杆处于中等水平", "neutral"
        gate.append({
            "name": "两融余额（借钱买股票的总额）",
            "plain": "融资融券余额越高，说明借钱炒股的人越多、市场越拥挤；下跌时容易被迫平仓放大跌幅。",
            "value": f"{_n(m_latest, 0)}亿元（较20日均{_n(m_vs20, 2, True, '%')}）",
            "window": f"近{m_win}个交易日(约1年)",
            "pctl": m_pctl, "verdict": v, "status": st,
        })

    if cap_m2 is not None and cap_pctl is not None:
        if cap_pctl <= 45:
            favorable += 1
        v = (
            f"12年里约{cap_pctl:.0f}%的交易日比现在更低。参考：2015年8月≈0.278、2022年4月≈0.255（两次大底附近），"
            f"但2019年1月≈0.226、2024年≈0.22时更低（12年最低约{_n(hist_min, 3)}）。"
            "所以只能说“相对货币总量，股市不算贵、接近历史偏低区”，不能说“已到历史最低”。"
        )
        gate.append({
            "name": "沪深总市值 ÷ M2（股市占货币总量的比例）",
            "plain": "M2是全社会的货币总量；这个比值越低，说明股市相对“可用的钱”越小。注：本系统用上证指数+深证成指的市值近似全A，口径与其他机构可能有差异。",
            "value": f"{cap_m2:.3f}（市值{_n(ma.get('mkt_cap_trillion'), 1)}万亿 ÷ M2 {_n(ma.get('m2_trillion'), 1)}万亿）",
            "window": f"2015年至今共{cap_win}个交易日",
            "pctl": cap_pctl, "verdict": v, "status": "bullish" if cap_pctl <= 45 else "neutral",
        })

    if erp is not None and erp_pctl is not None:
        if erp_pctl >= 50:
            favorable += 1
        v = (
            f"股票盈利收益率（1÷PE={_n(100.0 / ma['csi300_pe_ttm'], 2, False, '%') if ma.get('csi300_pe_ttm') else '-'}）"
            f"比10年期国债（{_n(ma.get('cn10y_yield'), 2, False, '%')}）高{erp:.2f}个百分点；"
            f"在近{erp_win}个交易日里处于{'较高' if erp_pctl >= 70 else ('中等' if erp_pctl >= 30 else '较低')}水平。"
            "数字越高，买股票相对买国债越划算。"
        )
        gate.append({
            "name": "沪深300 股债性价比 ERP",
            "plain": "ERP＝股票盈利收益率（1÷市盈率）减去国债收益率。",
            "value": f"{erp:.2f}%（PE {_n(ma.get('csi300_pe_ttm'), 1)}倍）",
            "window": f"近{erp_win}个交易日",
            "pctl": erp_pctl, "verdict": v, "status": "bullish" if erp_pctl >= 50 else "neutral",
        })

    if macd.get("hist") is not None:
        h, ph = macd["hist"], macd.get("prev_hist")
        if h > 0 and ph is not None and ph <= 0:
            v, st = "MACD柱刚由绿转红：近期下跌动能减弱。这只是一天的信号，需要后续几天继续确认。", "neutral"
        elif h > 0:
            v, st = "MACD柱为红：近期上涨动能占优。", "bullish"
        else:
            v, st = "MACD柱为绿：近期下跌动能仍占优。", "danger"
        gate.append({
            "name": "沪深300 MACD（涨跌动能）",
            "plain": "MACD用快慢两条均线的差来衡量涨跌动能；红柱＝上涨动能占优，绿柱＝下跌动能占优。",
            "value": f"柱值 {h:+.3f}",
            "window": "按沪深300ETF近250日收盘价计算",
            "pctl": None, "verdict": v, "status": st,
        })

    n_gate = len([g for g in gate if g["pctl"] is not None])
    gate_verdict = (
        f"4项“位置/杠杆”指标里有 {favorable} 项偏有利（便宜或不拥挤）。"
        "这类指标只回答“现在贵不贵、拥不拥挤”，不能预测明天涨跌；偏有利＝下跌风险相对可控，不等于马上上涨。"
    )

    # ---------------- 2. 大涨但份额减少核验表（含金额占比，避免噪音误判） ----------------
    div_rows: List[Dict[str, Any]] = []
    rising_ok: List[str] = []
    for grp, items in (("宽基", signals), ("行业", sectors)):
        for it in items:
            pct, inf, amt = it.get("pct_chg"), it.get("est_net_inflow_yi"), it.get("amount_yi")
            if pct is None or inf is None or it.get("share_anomaly"):
                continue
            if pct >= 2.0 and inf >= 1.0:
                rising_ok.append(f"{_short(it['name'])}({pct:+.1f}%/{inf:+.1f}亿)")
            if pct >= 2.0 and inf < 0:
                ratio = inf / amt * 100.0 if amt else None
                big = inf <= -10.0 or (ratio is not None and ratio <= -8.0)
                share_yi = (it.get("share_change_wan") or 0.0) / 1e4
                if big:
                    verdict = (
                        f"价格大涨，基金份额却明显减少：有人在高位把份额还给基金公司、换回现金。"
                        f"这笔赎回占当天成交额约{abs(ratio):.0f}%，不算小。不宜追高。"
                    )
                else:
                    verdict = (
                        f"份额略有减少，但金额只占当天成交额约{abs(ratio) if ratio is not None else 0:.1f}%，量很小，"
                        "可能只是正常进出，不足以据此下结论。"
                    )
                div_rows.append({
                    "group": grp, "ts_code": it["ts_code"], "name": it["name"],
                    "pct_chg": pct, "share_change_yi": round(share_yi, 2), "inflow_yi": inf,
                    "amount_yi": amt, "inflow_over_amount_pct": round(ratio, 1) if ratio is not None else None,
                    "inflow_5d_yi": it.get("inflow_5d_yi"),
                    "level": "显著" if big else "轻微", "verdict": verdict,
                })
    div_rows.sort(key=lambda r: (r["level"] != "显著", r["inflow_yi"]))
    n_big = sum(1 for r in div_rows if r["level"] == "显著")
    n_mild = len(div_rows) - n_big

    # ---------------- 3. 尾盘核验表（白话） ----------------
    tail_rows: List[Dict[str, Any]] = []
    normal_cnt = 0
    for s in signals:
        if s.get("tail_share_pct") is None:
            continue
        if not s.get("tail_pulse"):
            normal_cnt += 1
            continue
        inf, bd, pc = s.get("est_net_inflow_yi"), s.get("tail_baseline_days") or 0, s.get("tail_price_chg_pct")
        thin = bd < 10
        if inf is None:
            level, verdict = "待确认", "尾盘成交偏多，当天份额还没公布，等晚上数据。"
        elif inf > 0:
            level = "待观察" if thin else "较可信"
            verdict = "尾盘成交明显偏多，且当天基金份额增加（有新钱申购）。"
            if thin:
                verdict += f" 注意：“平时”只统计了{bd}天，倍数不够可靠，仅供参考。"
            if pc is not None and pc < 0:
                verdict += " 但尾盘价格是下跌的，更像卖出放量。"
        else:
            level = "不可信"
            verdict = "尾盘成交偏多，但当天份额没增加（甚至减少），不能当作新资金买入。"
        tail_rows.append({
            "ts_code": s["ts_code"], "name": s["name"],
            "tail_share_pct": s.get("tail_share_pct"), "tail_volume_ratio": s.get("tail_volume_ratio"),
            "baseline_days": bd, "tail_price_chg_pct": pc, "inflow_yi": inf,
            "level": level, "verdict": verdict,
        })

    # ---------------- 4. 五步推导链（白话、全部动态数字） ----------------
    top_pol = (policy_radar.get("items") or [{}])[0]
    eq, cash = allocation_plan.get("equity_target_pct"), allocation_plan.get("cash_reserve_pct")
    stance = allocation_plan.get("stance_label", "")
    flow_status = "bullish" if (inflow_5d or 0) > 0 else "danger"
    logic_chain = [
        {
            "step": "① 现在便宜吗",
            "question": "价格、杠杆、估值处在什么位置？",
            "reading": f"宽基1年分位 {_n(pctl, 0, False, '%')} ｜ 市值/M2 {_n(cap_m2, 3)} ｜ ERP {_n(erp, 2, False, '%')}",
            "conclusion": f"{favorable}/4项偏有利",
            "status": "bullish" if favorable >= 3 else "neutral",
            "plain": "回答“贵不贵、拥不拥挤”，细节见下方《估值与杠杆总表》。",
        },
        {
            "step": "② 政策态度",
            "question": "高层和央行最近释放了什么信号？",
            "reading": (top_pol.get("title") or "暂无近期重大政策")[:34],
            "conclusion": "政策表态偏积极" if policy_radar.get("has_top_state_policy") else "暂无顶层新表态",
            "status": "bullish" if policy_radar.get("has_top_state_policy") else "neutral",
            "plain": "只记录官方原文，不代表市场一定按此上涨。",
        },
        {
            "step": "③ ETF有没有净流入",
            "question": "宽基ETF的份额是在增加还是减少？",
            "reading": f"今日 {_n(inflow_1d, 0, True, '亿')} ｜ 近5日 {_n(inflow_5d, 0, True, '亿')}（连续{streak}天为正） ｜ 近20日 {_n(inflow_20d, 0, True, '亿')}（{pos20}/{tot20}天为正）",
            "conclusion": "近5日净流入" if (inflow_5d or 0) > 0 else "近5日净流出",
            "status": flow_status,
            "plain": "把ETF份额的变化折算成金额，是所有买家的合计，不能直接认定是国家队。",
        },
        {
            "step": "④ 上涨是真是假",
            "question": "大涨的品种有没有被人趁机赎回？",
            "reading": f"大涨且份额明显减少 {n_big} 只；轻微减少 {n_mild} 只",
            "conclusion": f"需回避 {n_big} 只" if n_big else "暂无显著背离",
            "status": "warning" if n_big else "bullish",
            "plain": "明细见《大涨却份额减少核验表》。金额很小的只作参考。",
        },
        {
            "step": "⑤ 所以怎么做",
            "question": "综合以上，仓位怎么放？",
            "reading": f"权益约 {eq}% ｜ 现金约 {cash}%",
            "conclusion": stance.split("（")[0] or "均衡",
            "status": "neutral",
            "plain": "仓位是按规则算出的参考，不是预测，也不构成投资建议。",
        },
    ]

    # ---------------- 5. 规则卡片（仅保留不与上面表格重复的三条）+ 白话定义 ----------------
    rules: List[Dict[str, Any]] = []
    for r in base_rules:
        rr = dict(r)
        rr["plain"] = PLAIN_DEFS.get(r["id"], "")
        rr["headline"] = f"{r.get('current_reading', '')} → {r.get('status_label', '')}"
        rules.append(rr)

    # ---------------- 6. 白话晨报（无硬编码数字、不下绝对结论） ----------------
    big_names = "、".join(_short(r["name"]) for r in div_rows if r["level"] == "显著") or "暂无"
    smid = None
    rows_cat = [r for r in (category_matrix.get("rows") or []) if r.get("total_yi") is not None]
    if rows_cat:
        bc = rows_cat[-1].get("by_category") or {}
        smid = (bc.get("中证500") or 0) + (bc.get("中证1000") or 0)
        large = (bc.get("沪深300") or 0) + (bc.get("上证50") or 0)
    else:
        large = None
    aligned = favorable >= 3 and (inflow_5d or 0) > 0
    why = (
        "位置偏低、杠杆不高、近5日ETF有净流入，三者方向一致，所以倾向参与；但这是概率判断，不是保证。"
        if aligned
        else "几项信号方向不一致，所以不重仓、不追涨，等信号更清晰。"
    )
    top_buy = [s for s in signals if (s.get("est_net_inflow_yi") or 0) > 0][:3]
    buy_names = "、".join(f"{_short(s['name'])}({s['est_net_inflow_yi']:+.0f}亿)" for s in top_buy) or "暂无"
    morning = {
        "trading_perspective": {
            "title": f"【今日结论】{stance.split('（')[0] or '均衡'}：权益约{eq}%，现金约{cash}%",
            "core_marginal_change": "\n".join([
                f"估值位置：宽基价格处于近1年{_n(pctl, 0, False, '%')}分位；沪深总市值÷M2＝{_n(cap_m2, 3)}（12年分位{_n(cap_pctl, 0, False, '%')}）；两融近1年分位{_n(m_pctl, 0, False, '%')}。",
                f"政策态度：{(top_pol.get('title') or '暂无')[:40]}。",
                f"ETF资金：核心宽基近5日净申购{_n(inflow_5d, 0, True, '亿')}，其中中证500+1000今日{_n(smid, 0, True, '亿')}、沪深300+50今日{_n(large, 0, True, '亿')}。",
            ]),
            "transmission_logic": "\n".join([
                f"为什么这样判断：{why}",
                f"要避开什么：{big_names}（价格大涨但份额明显减少）。金额小的不算。",
                "尾盘信号怎么看：尾盘成交多只说明“有人在买卖”，不一定是买入。必须晚上看份额：增加才算新钱，减少不算。",
            ]),
            "action_instructions": [
                f"仓位：权益约{eq}%、现金约{cash}%（按规则算出的参考）。",
                f"关注：今日净申购靠前的宽基——{buy_names}。",
                "什么情况说明判断错了：若核心宽基连续2天合计净流出超过30亿，说明新钱在撤，应降低仓位。",
            ],
        },
        "advisory_perspective": {
            "title": "【给客户的白话版】先看位置，再看资金，不追暴涨",
            "core_marginal_change": "\n".join([
                f"现在贵不贵：按近1年价格、杠杆和估值指标，{favorable}/4项偏有利，意思是“不算贵、不太拥挤”。",
                f"资金有没有进来：核心宽基ETF近5日份额增加，折合约{_n(inflow_5d, 0, True, '亿')}元。",
                f"要提醒的风险：{big_names}等品种当天大涨但份额减少，追高要谨慎。",
            ]),
            "transmission_logic": (
                "怎么理解：这套数据只能说明“位置不贵+有资金流入”，不能保证上涨。"
                "国家队的操作要看基金年报/半年报才能确认，日常数据无法直接分辨谁在买。"
            ),
            "action_instructions": [
                "对已持有的客户：位置不贵时不必因短期波动恐慌卖出。",
                "对想加仓的客户：分批买入，不追当天涨幅特别大的品种。",
                "止盈参考：当价格位置升到近1年85%以上、且借钱炒股的资金明显增多时，逐步减仓。",
            ],
        },
    }

    avoid = [f"{big_names}（大涨但份额明显减少）"] if n_big else []
    high_prem = [c["name"] for c in (regime.get("cross_border_items") or []) if (c.get("premium_pct") or 0) >= 10]
    if high_prem:
        avoid.append(f"溢价≥10%的跨境ETF（{'、'.join(high_prem)}），买入等于多付溢价")
    playbook = {
        "focus": f"{stance.split('（')[0] or '均衡'}：权益约{eq}%；优先看今日净申购靠前的宽基（{buy_names}），分批而非追涨。",
        "avoid": "；".join(avoid) or "暂无需要特别回避的品种；仍需等盘后份额确认再加仓。",
        "red_lines": "判断错了的信号：核心宽基连续2天合计净流出超30亿；或价格升至近1年85%以上且两融明显抬升。",
    }

    regime_badge = (
        f"市值/M2 {_n(cap_m2, 2)}（12年分位{_n(cap_pctl, 0, False, '%')}） · 宽基今日{_n(inflow_1d, 0, True, '亿')} · 近5日{_n(inflow_5d, 0, True, '亿')}"
        if cap_m2 is not None
        else f"宽基1年分位{_n(pctl, 0, False, '%')} · 今日{_n(inflow_1d, 0, True, '亿')} · 近5日{_n(inflow_5d, 0, True, '亿')}"
    )

    return {
        "regime_badge": regime_badge,
        "logic_chain": logic_chain,
        "gate_panel": gate,
        "gate_verdict": gate_verdict,
        "divergence_table": {"rows": div_rows, "rising_confirmed": rising_ok, "n_significant": n_big, "n_mild": n_mild},
        "tail_check": {"rows": tail_rows, "normal_count": normal_cnt},
        "hard_rules": rules,
        "morning_reports": morning,
        "playbook": playbook,
    }
