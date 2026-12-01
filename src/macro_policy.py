"""First-hand Macro-Bottom Anchors (MktCap/M2, CSI300 ERP, MACD Bottom Grinding) & State Policy Radar."""

import hashlib
import json
import os
import re
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from typing import Any, Callable, Dict, List, Optional, Tuple

from .env_loader import load_dotenv
from .storage import ETFStorage


# Curated verbatim state-level milestone policies (ensuring landmark turning points persist across rolling feeds)
CORE_POLICY_MILESTONES: List[Dict[str, Any]] = [
    {
        "event_id": "state_council_20261127_huijin",
        "pub_date": "2026-11-27 19:00",
        "authority": "国务院常务会议",
        "tier": "TOP_STATE",
        "title": "国常会研究深化资本市场投融资综合改革：首次写入“国家队”，优化中央汇金类“平准基金”功能",
        "core_signal": (
            "释放五大重磅信号：①定位拔高至“资本市场事关经济发展大局”；②国常会通稿史上首次点名“加力发挥‘国家队’稳市作用，"
            "进一步优化中央汇金公司的类‘平准基金’功能，提供充足流动性保障”；③明确“实施好存量政策，谋划出台增量政策”；"
            "④完善险资、年金、社保等中长期资金入市引导政策；⑤筑牢外部输入性风险防波堤。"
        ),
        "mapped_etfs": "510300.SH,512100.SH,510500.SH,159845.SZ",
        "source_url": "https://finance.eastmoney.com/a/202611293942484891.html",
    },
    {
        "event_id": "pboc_fsr_20261128_liquidity",
        "pub_date": "2026-11-28 17:30",
        "authority": "中国人民银行",
        "tier": "MINISTRY_TOOL",
        "title": "央行《中国金融稳定报告（2026）》：研究建立特定情景下向非银机构提供流动性的机制性安排",
        "core_signal": (
            "央行从制度层面为资本市场构筑流动性后盾：明确“研究建立在特定情景下向非银机构提供流动性的机制性安排”，"
            "并持续发挥好互换便利（SFISF）与股票回购增持再贷款两项支持资本市场的货币政策工具作用，全力营造“长钱长投”生态。"
        ),
        "mapped_etfs": "510300.SH,510050.SH,512880.SH,510880.SH",
        "source_url": "https://finance.eastmoney.com/a/202611293942484891.html",
    },
    {
        "event_id": "csrc_20261127_incremental",
        "pub_date": "2026-11-27 21:00",
        "authority": "中国证监会",
        "tier": "RULE_ACTION",
        "title": "证监会传达落实国常会精神：会同有关方面抓紧出台增量政策，融资保证金调整周一实施+推股债恒定ETF",
        "core_signal": (
            "政策组合拳接力落地：①主动全力配合优化中央汇金类“平准基金”功能；②融资交易保证金比例调整于下周一正式实施；"
            "③组织首批基金公司上报场外股债恒定比例指数基金，拓宽中低波动长钱入市渠道。"
        ),
        "mapped_etfs": "512100.SH,159915.SZ,510300.SH,512880.SH",
        "source_url": "https://finance.eastmoney.com/a/202611293942484891.html",
    },
]


POLICY_KEYWORDS_HIGH = (
    "国务院常务会议", "国常会", "中央政治局", "平准基金", "中央汇金", "国家队",
    "降准", "降息", "增量政策", "中长期资金入市", "互换便利", "稳市",
)
POLICY_KEYWORDS_MED = (
    "中国人民银行", "央行", "证监会", "金融监管总局", "财政部", "发改委", "商务部",
    "统计局", "工信部", "国资委", "外汇局", "上交所", "深交所", "沪深交易所", "全国社保",
    "资本市场", "专项债", "国债发行", "化债", "新质生产力", "市值管理", "并购重组",
    "保证金", "做市", "回购增持", "社融", "PMI", "LPR", "MLF", "逆回购", "ETF", "关税",
)
NOISE_KEYWORDS = (
    "股份", "公告称", "异常波动", "一字跌停", "涨停", "龙虎榜", "互动平台",
    "抽检", "不合格", "减持", "质押", "立案", "辞职", "变更董事会",
    "艾滋病", "医务人员", "银龄医务", "牛肉", "猪肉", "禽流感", "寒潮", "台风",
    "印尼", "印度财政", "日本财务省", "英国财政部", "巴西", "阿根廷", "文物", "旅游",
    "揭秘", "花落何处", "研究所所长", "首席经济学家", "券商晨会",
)
MARKET_RELEVANCE_TERMS = (
    "资本市场", "A股", "股市", "证券", "基金", "ETF", "股票", "汇金", "平准", "国家队", "稳市",
    "流动性", "货币政策", "降准", "降息", "LPR", "MLF", "逆回购", "社融", "M2", "信贷",
    "国债", "专项债", "化债", "赤字", "财政政策", "增量政策", "中长期资金", "险资", "社保基金", "养老金",
    "回购", "增持", "并购重组", "市值管理", "保证金", "融券", "做市", "互换便利",
    "科创", "半导体", "芯片", "人工智能", "算力", "生物制造", "新质生产力",
    "PMI", "GDP", "CPI", "稳增长", "扩内需", "房地产", "住房", "关税", "单边制裁", "出口管制",
)


def _http_get_json(url: str, timeout: int = 8, headers: Optional[Dict[str, str]] = None) -> Any:
    hdrs = {"User-Agent": "Mozilla/5.0", "Referer": "https://finance.eastmoney.com/"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _percentile(sorted_or_unsorted: List[float], target: Optional[float]) -> Optional[float]:
    if not sorted_or_unsorted or target is None:
        return None
    le = sum(1 for v in sorted_or_unsorted if v <= target)
    return round(le / len(sorted_or_unsorted) * 100.0, 1)


def fetch_pboc_money_supply(limit: int = 160) -> Dict[str, Dict[str, float]]:
    """Fetches 12+ years of monthly PBOC M2 (trillion RMB) and M1-M2 scissors (%) via Eastmoney DataCenter."""
    url = (
        "https://datacenter-web.eastmoney.com/api/data/v1/get"
        "?reportName=RPT_ECONOMY_CURRENCY_SUPPLY"
        "&columns=REPORT_DATE,BASIC_CURRENCY,BASIC_CURRENCY_SAME,CURRENCY_SAME"
        f"&sortColumns=REPORT_DATE&sortTypes=-1&pageSize={limit}"
    )
    data = _http_get_json(url, timeout=10)
    rows = ((data.get("result") or {}).get("data")) or []
    by_ym: Dict[str, Dict[str, float]] = {}
    for rec in rows:
        dt_str = str(rec.get("REPORT_DATE") or "")[:7].replace("-", "")
        m2_yi = rec.get("BASIC_CURRENCY")
        m2_yoy = rec.get("BASIC_CURRENCY_SAME")
        m1_yoy = rec.get("CURRENCY_SAME")
        if len(dt_str) == 6 and m2_yi:
            scissors = (
                round(float(m1_yoy) - float(m2_yoy), 2)
                if m1_yoy is not None and m2_yoy is not None
                else None
            )
            by_ym[dt_str] = {
                "m2_trillion": round(float(m2_yi) / 1e4, 2),
                "m1_m2_scissors": scissors,
            }
    return by_ym


def fetch_cn10y_treasury_yields(limit: int = 800) -> Dict[str, float]:
    """Fetches up to 3+ years of daily 10Y China Government Bond yields (%) via Eastmoney DataCenter."""
    url = (
        "https://datacenter-web.eastmoney.com/api/data/v1/get"
        "?reportName=RPTA_WEB_TREASURYYIELD&columns=SOLAR_DATE,EMM00166466"
        f"&sortColumns=SOLAR_DATE&sortTypes=-1&pageSize={limit}"
    )
    data = _http_get_json(url, timeout=10)
    rows = ((data.get("result") or {}).get("data")) or []
    out: Dict[str, float] = {}
    for rec in rows:
        dt = str(rec.get("SOLAR_DATE") or "")[:10].replace("-", "")
        val = rec.get("EMM00166466")
        if len(dt) == 8 and val is not None:
            out[dt] = round(float(val), 4)
    return out


def _classify_policy_item(title: str, summary: str, show_time: str, link: Optional[str]) -> Optional[Dict[str, Any]]:
    title = re.sub(r"\s+", " ", title).strip()
    summary = re.sub(r"\s+", " ", summary).strip()
    if not title or len(title) < 6:
        return None
    combined = f"{title} {summary}"
    if any(nw in combined for nw in NOISE_KEYWORDS) or re.search(r"\b\d{6}\b", title):
        return None
    is_high = any(k in combined for k in POLICY_KEYWORDS_HIGH)
    is_med = any(k in combined for k in POLICY_KEYWORDS_MED)
    has_market_relevance = any(t in combined for t in MARKET_RELEVANCE_TERMS)
    if not has_market_relevance or not (is_high or is_med):
        return None
    if "国常会" in title and "2026-11-2" in show_time:
        return None

    # Classify tier strictly from TITLE subject so media quotes don't masquerade as State Council releases
    if any(k in title for k in ("国务院常务会议", "国常会", "政治局", "中共中央", "国务院办公厅", "国务院印发", "国务院：")):
        authority, tier = "国务院/顶层定调", "TOP_STATE"
        mapped = "510300.SH,512100.SH,510500.SH"
    elif any(k in title for k in ("央行", "人民银行", "LPR", "MLF", "逆回购", "降准", "降息", "外汇局")):
        authority, tier = "央行/货币流动性", "MINISTRY_TOOL"
        mapped = "510300.SH,510880.SH,512880.SH"
    elif any(k in title for k in ("证监会", "上交所", "深交所", "沪深交易所", "金融监管总局", "中央汇金", "平准基金")):
        authority, tier = "证监会/金融监管", "RULE_ACTION"
        mapped = "512100.SH,159915.SZ,512880.SH"
    elif any(k in title for k in ("财政部", "发改委", "工信部", "商务部", "统计局", "国资委", "全国社保")):
        authority, tier = "部委/财政产业政策", "RULE_ACTION"
        mapped = "510300.SH,510500.SH,588000.SH"
    else:
        authority, tier = "宏观与政策要闻", "RULE_ACTION"
        mapped = "510300.SH,510500.SH"

    eid = "pol_" + hashlib.sha256(title.encode("utf-8")).hexdigest()[:14]
    return {
        "event_id": eid,
        "pub_date": show_time[:16] if show_time else datetime.now().strftime("%Y-%m-%d %H:%M"),
        "authority": authority,
        "tier": tier,
        "title": title[:90],
        "core_signal": (summary[:190] if summary and summary != title else title),
        "mapped_etfs": mapped,
        "source_url": link.replace("http://", "https://") if link else None,
    }


def fetch_live_policy_news_from_eastmoney() -> List[Dict[str, Any]]:
    """Fetches real-time state/ministry policy & macro signals concurrently from Eastmoney (with req_trace) and Sina 7x24 Focus."""
    raw_candidates: List[Tuple[str, str, str, Optional[str]]] = []
    trace_ms = int(time.time() * 1000)

    def _pull_em(col: str) -> List[Tuple[str, str, str, Optional[str]]]:
        url = (
            "https://np-listapi.eastmoney.com/comm/web/getNewsByColumns"
            f"?client=web&biz=web_news_col&column={col}&order=1&needInteractData=0&page_index=1&page_size=25&req_trace={trace_ms}"
        )
        try:
            data = _http_get_json(url, timeout=6)
            items = ((data.get("data") or {}).get("list")) or []
            return [
                (
                    str(it.get("title") or ""),
                    str(it.get("summary") or ""),
                    str(it.get("showTime") or ""),
                    str(it.get("url") or "") or None,
                )
                for it in items
            ]
        except Exception:
            return []

    def _pull_sina(tag_id: str) -> List[Tuple[str, str, str, Optional[str]]]:
        url = f"https://zhibo.sina.com.cn/api/zhibo/feed?page=1&page_size=50&zhibo_id=152&tag_id={tag_id}&dire=f&dpc=1"
        try:
            data = _http_get_json(url, timeout=6, headers={"Referer": "https://finance.sina.com.cn/"})
            items = ((((data.get("result") or {}).get("data") or {}).get("feed") or {}).get("list")) or []
            out: List[Tuple[str, str, str, Optional[str]]] = []
            for it in items:
                txt = re.sub(r"<[^>]+>", "", str(it.get("rich_text") or "")).strip()
                ctime = str(it.get("create_time") or "")[:16]
                doc_url = str(it.get("docurl") or "").strip() or None
                m = re.match(r"^【([^】]+)】(.*)$", txt, re.S)
                if m:
                    t_part, s_part = m.group(1).strip(), m.group(2).strip()
                else:
                    t_part, s_part = txt[:56], txt
                out.append((t_part, s_part or t_part, ctime, doc_url))
            return out
        except Exception:
            return []

    with ThreadPoolExecutor(max_workers=4) as pool:
        f_em350 = pool.submit(_pull_em, "350")
        f_em345 = pool.submit(_pull_em, "345")
        f_sina1 = pool.submit(_pull_sina, "1")
        f_sina10 = pool.submit(_pull_sina, "10")
        for fut in (f_sina1, f_em350, f_em345, f_sina10):
            raw_candidates.extend(fut.result())

    seen_titles = set()
    parsed: List[Dict[str, Any]] = []
    for title, summary, show_time, link in raw_candidates:
        norm_key = re.sub(r"[\W_]+", "", title)[:24]
        if not norm_key or norm_key in seen_titles:
            continue
        item = _classify_policy_item(title, summary, show_time, link)
        if item:
            seen_titles.add(norm_key)
            parsed.append(item)

    parsed.sort(key=lambda x: x.get("pub_date") or "", reverse=True)
    return parsed[:12]


def fetch_macro_and_policy_bundle(
    end_date: str,
    query_fn: Optional[Callable[..., List[Dict[str, Any]]]] = None,
    full_history: bool = False,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[str]]:
    """Fetches 12-year MktCap/M2, 3-year CSI300 ERP, and latest state policy signals concurrently."""
    warnings: List[str] = []
    clean_end = end_date.replace("-", "")
    macro_rows: List[Dict[str, Any]] = []

    if query_fn is None:
        load_dotenv()
        token = os.getenv("TUSHARE_TOKEN", "").strip()
        if token:
            from .data_provider import _build_tushare_caller
            query_fn, _ = _build_tushare_caller(token)

    sh_map: Dict[str, Dict[str, Any]] = {}
    sz_map: Dict[str, Dict[str, Any]] = {}
    csi_map: Dict[str, Dict[str, Any]] = {}

    start_cap = "20150101" if full_history else (
        datetime.strptime(clean_end, "%Y%m%d") - timedelta(days=25)
    ).strftime("%Y%m%d")
    start_csi = "20231101" if full_history else (
        datetime.strptime(clean_end, "%Y%m%d") - timedelta(days=25)
    ).strftime("%Y%m%d")

    def _pull_tushare_indices() -> None:
        if query_fn is None:
            return
        try:
            for r in query_fn("index_dailybasic", ts_code="000001.SH", start_date=start_cap, end_date=clean_end, fields="trade_date,total_mv,float_mv"):
                sh_map[str(r["trade_date"])] = r
            for r in query_fn("index_dailybasic", ts_code="399001.SZ", start_date=start_cap, end_date=clean_end, fields="trade_date,total_mv,float_mv"):
                sz_map[str(r["trade_date"])] = r
            for r in query_fn("index_dailybasic", ts_code="000300.SH", start_date=start_csi, end_date=clean_end, fields="trade_date,pe_ttm,pb,turnover_rate_f"):
                csi_map[str(r["trade_date"])] = r
        except Exception as exc:
            warnings.append(f"Tushare index_dailybasic 降级: {exc}")

    with ThreadPoolExecutor(max_workers=4) as pool:
        f_m2 = pool.submit(fetch_pboc_money_supply, 165 if full_history else 24)
        f_y10 = pool.submit(fetch_cn10y_treasury_yields, 800 if full_history else 35)
        f_pol = pool.submit(fetch_live_policy_news_from_eastmoney)
        f_idx = pool.submit(_pull_tushare_indices)

        try:
            m2_by_ym = f_m2.result()
        except Exception as exc:
            m2_by_ym = {}
            warnings.append(f"央行M2拉取失败: {exc}")
        try:
            cn10y_map = f_y10.result()
        except Exception as exc:
            cn10y_map = {}
            warnings.append(f"10Y国债收益率拉取失败: {exc}")
        live_news = f_pol.result()
        f_idx.result()

    sorted_yms = sorted(m2_by_ym.keys())
    sorted_yield_dts = sorted(cn10y_map.keys())

    def _latest_m2(dt: str) -> Optional[Dict[str, float]]:
        ym = dt[:6]
        cands = [k for k in sorted_yms if k <= ym]
        return m2_by_ym[cands[-1]] if cands else None

    def _latest_yield(dt: str) -> Optional[float]:
        if dt in cn10y_map:
            return cn10y_map[dt]
        cands = [k for k in sorted_yield_dts if k <= dt]
        return cn10y_map[cands[-1]] if cands else None

    all_dates = sorted((set(sh_map.keys()) & set(sz_map.keys())) | set(csi_map.keys()))
    for dt in all_dates:
        sh = sh_map.get(dt)
        sz = sz_map.get(dt)
        csi = csi_map.get(dt)
        m2_obj = _latest_m2(dt)
        y10 = _latest_yield(dt)

        tot_cap = round((float(sh["total_mv"]) + float(sz["total_mv"])) / 1e12, 3) if (sh and sz and sh.get("total_mv") and sz.get("total_mv")) else None
        flt_cap = round((float(sh["float_mv"]) + float(sz["float_mv"])) / 1e12, 3) if (sh and sz and sh.get("float_mv") and sz.get("float_mv")) else None
        m2_val = m2_obj["m2_trillion"] if m2_obj else None
        scissors = m2_obj.get("m1_m2_scissors") if m2_obj else None
        cap_m2 = round(tot_cap / m2_val, 4) if (tot_cap and m2_val and m2_val > 0) else None
        flt_m2 = round(flt_cap / m2_val, 4) if (flt_cap and m2_val and m2_val > 0) else None

        pe_ttm = round(float(csi["pe_ttm"]), 3) if (csi and csi.get("pe_ttm")) else None
        pb = round(float(csi["pb"]), 3) if (csi and csi.get("pb")) else None
        turn_f = round(float(csi["turnover_rate_f"]), 3) if (csi and csi.get("turnover_rate_f")) else None
        erp = round((100.0 / pe_ttm) - y10, 3) if (pe_ttm and pe_ttm > 0 and y10 is not None) else None

        macro_rows.append({
            "trade_date": dt,
            "mkt_cap_trillion": tot_cap,
            "float_cap_trillion": flt_cap,
            "m2_trillion": m2_val,
            "m1_m2_scissors": scissors,
            "cap_m2_ratio": cap_m2,
            "float_m2_ratio": flt_m2,
            "csi300_pe_ttm": pe_ttm,
            "csi300_pb": pb,
            "cn10y_yield": y10,
            "csi300_erp": erp,
            "csi300_turnover_f": turn_f,
        })

    policies = list(CORE_POLICY_MILESTONES) + live_news
    return macro_rows, policies, warnings


def _compute_macd_structure(closes: List[float]) -> Dict[str, Any]:
    """Computes standard MACD(12, 26, 9) and characterizes bottom-grinding vs bullish crossover."""
    if len(closes) < 35:
        return {"diff": None, "dea": None, "hist": None, "status_label": "样本不足", "detail": ""}

    def _ema_series(vals: List[float], span: int) -> List[float]:
        k = 2.0 / (span + 1.0)
        out = [vals[0]]
        for v in vals[1:]:
            out.append(v * k + out[-1] * (1.0 - k))
        return out

    ema12 = _ema_series(closes, 12)
    ema26 = _ema_series(closes, 26)
    diffs = [e12 - e26 for e12, e26 in zip(ema12, ema26)]
    deas = _ema_series(diffs, 9)
    hists = [2.0 * (d - dea) for d, dea in zip(diffs, deas)]

    curr_d, curr_dea, curr_h = diffs[-1], deas[-1], hists[-1]
    prev_h = hists[-2]
    low_20d = min(closes[-20:])
    rebound_from_20d_low = round((closes[-1] - low_20d) / low_20d * 100.0, 2) if low_20d > 0 else 0.0

    if curr_h > 0 and prev_h <= 0:
        lbl = "零轴下金叉翻红 · 磨底确认转强"
    elif curr_h > 0 and curr_h >= prev_h:
        lbl = "红柱放大扩张 · 脱离底部磨底区"
    elif curr_h < 0 and curr_h > prev_h:
        lbl = "绿柱收敛磨底 · 空头动能衰竭"
    elif curr_h > 0:
        lbl = "多头红柱区间 · 震荡整固"
    else:
        lbl = "缩量探底寻撑 · 等待绿柱收敛"

    return {
        "diff": round(curr_d, 4),
        "dea": round(curr_dea, 4),
        "hist": round(curr_h, 4),
        "prev_hist": round(prev_h, 4),
        "rebound_20d_low_pct": rebound_from_20d_low,
        "status_label": lbl,
        "hist_spark_15d": [round(x, 4) for x in hists[-15:]],
    }


def evaluate_macro_bottom_anchors(storage: ETFStorage, trade_date: str) -> Dict[str, Any]:
    """Evaluates 12Y MktCap/M2 bottom ratio, 3Y CSI300 ERP, and CSI300 MACD bottom-grinding metrics."""
    clean_dt = trade_date.replace("-", "")
    rows = storage.get_macro_anchors(clean_dt, limit=3200)

    # Compute MACD from 510300.SH daily history
    etf300_hist = storage.get_daily_history("510300.SH", clean_dt, limit=250)
    closes_300 = [float(x["close"]) for x in etf300_hist if x.get("close")]
    macd_info = _compute_macd_structure(closes_300)

    if not rows:
        return {"available": False, "macd": macd_info, "monthly_cap_m2_series": [], "landmarks": []}

    latest = rows[-1]
    prev = rows[-2] if len(rows) >= 2 else latest

    cap_ratios = [r["cap_m2_ratio"] for r in rows if r.get("cap_m2_ratio") is not None]
    flt_ratios = [r["float_m2_ratio"] for r in rows if r.get("float_m2_ratio") is not None]
    erps = [r["csi300_erp"] for r in rows[-750:] if r.get("csi300_erp") is not None]
    turns = [r["csi300_turnover_f"] for r in rows[-750:] if r.get("csi300_turnover_f") is not None]

    curr_cap_m2 = latest.get("cap_m2_ratio")
    prev_cap_m2 = prev.get("cap_m2_ratio")
    cap_m2_pctl = _percentile(cap_ratios, curr_cap_m2)
    flt_m2_pctl = _percentile(flt_ratios, latest.get("float_m2_ratio"))
    erp_pctl_3y = _percentile(erps, latest.get("csi300_erp"))
    turn_pctl_3y = _percentile(turns, latest.get("csi300_turnover_f"))

    # Downsample 12-year daily cap_m2_ratio into monthly end-of-month series (~142 points) for crisp long-term chart
    by_month: Dict[str, Dict[str, Any]] = {}
    for r in rows:
        if r.get("cap_m2_ratio") is not None:
            ym = r["trade_date"][:6]
            by_month[ym] = {
                "ym": f"{ym[:4]}-{ym[4:]}",
                "trade_date": r["trade_date"],
                "cap_m2_ratio": round(r["cap_m2_ratio"], 3),
                "float_m2_ratio": round(r["float_m2_ratio"], 3) if r.get("float_m2_ratio") else None,
            }
    monthly_series = [by_month[k] for k in sorted(by_month.keys())]

    # Extract exact historical bottom landmarks from stored rows
    landmark_defs = [
        ("20150826", "2015.08 救市B反底"),
        ("20190103", "2019.01 2440大底"),
        ("20220426", "2022.04 2863大底"),
        ("20240205", "2024.02 2635汇金底"),
        ("20240918", "2024.09 2689反转底"),
    ]
    row_by_dt = {r["trade_date"]: r for r in rows}
    landmarks: List[Dict[str, Any]] = []
    for l_dt, l_name in landmark_defs:
        hit = row_by_dt.get(l_dt)
        if hit and hit.get("cap_m2_ratio") is not None:
            landmarks.append({
                "date": l_dt,
                "label": l_name,
                "cap_m2_ratio": round(hit["cap_m2_ratio"], 3),
                "float_m2_ratio": round(hit["float_m2_ratio"], 3) if hit.get("float_m2_ratio") else None,
            })

    # Bottom status verdict
    min_recent_5d = min(
        (r["cap_m2_ratio"] for r in rows[-5:] if r.get("cap_m2_ratio") is not None),
        default=curr_cap_m2,
    )
    if curr_cap_m2 is not None and cap_m2_pctl is not None and cap_m2_pctl <= 20:
        m2_verdict = f"处于12年偏低区（总市值/M2={curr_cap_m2:.3f}，约{cap_m2_pctl}%的交易日比现在更低）"
        m2_status = "bullish"
    elif curr_cap_m2 is not None and cap_m2_pctl is not None and cap_m2_pctl <= 50:
        m2_verdict = (
            f"相对货币总量不算贵（总市值/M2={curr_cap_m2:.3f}，12年分位{cap_m2_pctl}%）；"
            "接近2015、2022年大底水位，但不是12年最低"
        )
        m2_status = "bullish"
    elif curr_cap_m2 is not None and cap_m2_pctl is not None and cap_m2_pctl >= 85:
        m2_verdict = f"相对货币总量偏高（总市值/M2={curr_cap_m2:.3f}，12年分位{cap_m2_pctl}%）"
        m2_status = "danger"
    else:
        m2_verdict = f"处于12年中间区间（总市值/M2={curr_cap_m2}，12年分位{cap_m2_pctl}%）"
        m2_status = "neutral"

    return {
        "available": True,
        "trade_date": latest["trade_date"],
        "mkt_cap_trillion": latest.get("mkt_cap_trillion"),
        "float_cap_trillion": latest.get("float_cap_trillion"),
        "m2_trillion": latest.get("m2_trillion"),
        "m1_m2_scissors": latest.get("m1_m2_scissors"),
        "cap_m2_ratio": round(curr_cap_m2, 3) if curr_cap_m2 is not None else None,
        "prev_cap_m2_ratio": round(prev_cap_m2, 3) if prev_cap_m2 is not None else None,
        "min_5d_cap_m2_ratio": round(min_recent_5d, 3) if min_recent_5d is not None else None,
        "float_m2_ratio": round(latest["float_m2_ratio"], 3) if latest.get("float_m2_ratio") is not None else None,
        "cap_m2_percentile_12y": cap_m2_pctl,
        "float_m2_percentile_12y": flt_m2_pctl,
        "cap_m2_window_days": len(cap_ratios),
        "cap_m2_verdict": m2_verdict,
        "cap_m2_status": m2_status,
        "csi300_pe_ttm": latest.get("csi300_pe_ttm"),
        "csi300_pb": latest.get("csi300_pb"),
        "cn10y_yield": latest.get("cn10y_yield"),
        "csi300_erp": latest.get("csi300_erp"),
        "erp_percentile_3y": erp_pctl_3y,
        "erp_window_days": len(erps),
        "erp_spark_10d": [round(r["csi300_erp"], 2) for r in rows[-10:] if r.get("csi300_erp") is not None],
        "csi300_turnover_f": latest.get("csi300_turnover_f"),
        "turnover_percentile_3y": turn_pctl_3y,
        "macd": macd_info,
        "landmarks": landmarks,
        "monthly_cap_m2_series": monthly_series,
    }


def evaluate_policy_radar(
    storage: ETFStorage,
    trade_date: str,
    broad_signals: List[Dict[str, Any]],
    sector_items: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Pairs recent major state/ministry policies with real primary-market ETF creation verification."""
    # Allow viewing weekend follow-up policies (e.g. Nov 28-29 PBOC/CSRC) alongside Friday Nov 27 trade_date
    dt_base = datetime.strptime(trade_date.replace("-", ""), "%Y%m%d")
    # Only include Sat-Sun follow-up policies when viewing Friday's snapshot; weekdays strictly <= trade_date
    dt_obj = dt_base + timedelta(days=2) if dt_base.weekday() == 4 else dt_base
    raw_policies = storage.get_recent_policy_signals(dt_obj.strftime("%Y%m%d"), limit=6)
    if not raw_policies:
        raw_policies = list(CORE_POLICY_MILESTONES)
    else:
        # Keep newest news at slot #1, while preserving a recent (<=14d) TOP_STATE milestone in slot #6 if scrolled off
        existing_ids = {p.get("event_id") for p in raw_policies}
        if not any(p.get("tier") == "TOP_STATE" for p in raw_policies):
            cutoff_14d = (dt_base - timedelta(days=14)).strftime("%Y-%m-%d")
            for ms in CORE_POLICY_MILESTONES:
                if ms["tier"] == "TOP_STATE" and ms["event_id"] not in existing_ids and cutoff_14d <= ms["pub_date"][:10] <= dt_obj.strftime("%Y-%m-%d"):
                    raw_policies = raw_policies[:5] + [ms]
                    break

    etf_lookup: Dict[str, Dict[str, Any]] = {}
    for s in broad_signals + sector_items:
        etf_lookup[s["ts_code"]] = s

    enriched: List[Dict[str, Any]] = []
    has_top_state = False
    for p in raw_policies:
        if p.get("tier") == "TOP_STATE":
            has_top_state = True
        codes = [c.strip() for c in str(p.get("mapped_etfs") or "").split(",") if c.strip()]
        verifications: List[str] = []
        short_names: List[str] = []
        pct_vals: List[float] = []
        inflow_5d_vals: List[float] = []
        net_sum = 0.0
        has_1d = False
        for code in codes:
            e = etf_lookup.get(code)
            if not e:
                continue
            short = e["name"].replace("华泰柏瑞", "").replace("南方", "").replace("华夏", "").replace("易方达", "").replace("国泰", "")
            short_names.append(short)
            if e.get("pct_chg") is not None:
                pct_vals.append(float(e["pct_chg"]))
            if e.get("inflow_5d_yi") is not None:
                inflow_5d_vals.append(float(e["inflow_5d_yi"]))
            if e.get("est_net_inflow_yi") is not None:
                has_1d = True
                v = float(e["est_net_inflow_yi"])
                net_sum += v
                verifications.append(f"{short}({v:+.1f}亿)")

        mapped_avg_pct = round(sum(pct_vals) / len(pct_vals), 2) if pct_vals else None
        mapped_1d_yi = round(net_sum, 2) if has_1d else None
        mapped_5d_yi = round(sum(inflow_5d_vals), 2) if inflow_5d_vals else None

        if verifications:
            flow_badge = (
                f"真金响应 +{net_sum:.1f}亿：{' / '.join(verifications[:3])}"
                if net_sum >= 5.0
                else (
                    f"利好兑现分歧({net_sum:+.1f}亿)：{' / '.join(verifications[:3])}"
                    if net_sum <= -1.0
                    else f"份额平稳：{' / '.join(verifications[:2])}"
                )
            )
            flow_status = "bullish" if net_sum >= 5.0 else ("warning" if net_sum <= -1.0 else "neutral")
        else:
            flow_badge = f"今日待补 ｜ 近5日{mapped_5d_yi:+.1f}亿" if mapped_5d_yi is not None else "待下一交易日盘后份额验证"
            flow_status = "bullish" if (mapped_5d_yi or 0) >= 10.0 else "neutral"

        tier_label = (
            "🔥 国务院/顶层定调"
            if p.get("tier") == "TOP_STATE"
            else ("🏛️ 央行流动性工具" if p.get("tier") == "MINISTRY_TOOL" else "📜 证监会/部委动态")
        )
        enriched.append({
            **p,
            "tier_label": tier_label,
            "flow_verification": flow_badge,
            "flow_status": flow_status,
            "post_sessions": storage.get_policy_return_window(p["pub_date"], trade_date, codes),
            "mapped_short_names": " / ".join(short_names[:3]),
            "mapped_avg_pct_1d": mapped_avg_pct,
            "mapped_inflow_1d_yi": mapped_1d_yi,
            "mapped_inflow_5d_yi": mapped_5d_yi,
        })

    resonance_summary = (
        f"近期检索到 {len(enriched)} 项高层及部委政策信号（含国常会提及优化中央汇金类‘平准基金’功能）。政策表态偏积极，需与下方 ETF 份额变化分开核验，不能单凭政策认定底部已确立。"
        if has_top_state
        else f"近期跟踪到 {len(enriched)} 项部委与资本市场政策信号，请结合下方 ETF 份额变化分开核验。"
    )
    return {
        "has_top_state_policy": has_top_state,
        "summary": resonance_summary,
        "items": enriched,
    }


def generate_demo_macro_policy(target_date: str = "20261127") -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Generates offline demo macro_daily_anchors & policy_signals for unit tests."""
    end_dt = datetime.strptime(target_date.replace("-", ""), "%Y%m%d")
    rows: List[Dict[str, Any]] = []
    for i in range(60):
        dt = (end_dt - timedelta(days=60 - i)).strftime("%Y%m%d")
        cap = 95.0 + (i % 7) * 0.6
        m2 = 359.0
        rows.append({
            "trade_date": dt,
            "mkt_cap_trillion": round(cap, 2),
            "float_cap_trillion": round(cap * 0.77, 2),
            "m2_trillion": m2,
            "m1_m2_scissors": -2.7,
            "cap_m2_ratio": round(cap / m2, 4),
            "float_m2_ratio": round(cap * 0.77 / m2, 4),
            "csi300_pe_ttm": 13.6,
            "csi300_pb": 1.35,
            "cn10y_yield": 1.60,
            "csi300_erp": 5.75,
            "csi300_turnover_f": 2.4,
        })
    return rows, list(CORE_POLICY_MILESTONES)
