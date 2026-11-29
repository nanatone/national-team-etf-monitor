"""Quarterly / semi-annual National Team institutional holdings tracker (kitaki_quant_monitor)."""

from typing import Any, Dict, List, Optional, Tuple

from .config import ALL_ETF_POOL, NATIONAL_TEAM_KEYWORDS
from .storage import ETFStorage


def classify_holder_type(holder_name: str) -> Optional[str]:
    """Returns canonical National Team holder category or None if not a National Team entity."""
    for group_name, keywords in NATIONAL_TEAM_KEYWORDS.items():
        for kw in keywords:
            if kw in holder_name:
                return group_name
    return None


def filter_national_team_holdings(raw_rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Filters raw Tushare top10_holders / fund report holder rows down to Huijin / Social Security / CSF."""
    filtered: List[Dict[str, Any]] = []
    for r in raw_rows:
        hname = str(r.get("holder_name", "")).strip()
        htype = classify_holder_type(hname)
        if not htype and r.get("holder_type") in NATIONAL_TEAM_KEYWORDS:
            htype = str(r["holder_type"])
        if not htype:
            continue
        hold_amount = r.get("hold_amount")
        if hold_amount is None:
            continue
        mkv_yi = r.get("mkv_yi")
        if mkv_yi is None and r.get("mkv") is not None:
            try:
                mkv_yi = round(float(r["mkv"]) / 1e8, 2)
            except (TypeError, ValueError):
                mkv_yi = None
        report_period = str(r.get("report_period") or r.get("end_date") or "").replace("-", "")
        if not report_period or not r.get("ts_code"):
            continue
        filtered.append({
            "report_period": report_period,
            "ts_code": r["ts_code"],
            "target_name": r.get("target_name", ""),
            "holder_name": hname,
            "holder_type": htype,
            "hold_amount": float(hold_amount),
            "hold_ratio": float(r["hold_ratio"]) if r.get("hold_ratio") is not None else None,
            "mkv_yi": float(mkv_yi) if mkv_yi is not None else None,
        })
    return filtered


def _compare_period_rows(
    latest_rows: List[Dict[str, Any]],
    prev_rows: List[Dict[str, Any]],
    latest_period: str,
    prev_period: Optional[str],
) -> Dict[str, Any]:
    """Compares two snapshots keyed by (ts_code, holder_name) into 新进/加仓/减仓/退出/不变."""
    latest_map: Dict[Tuple[str, str], Dict[str, Any]] = {
        (r["ts_code"], r["holder_name"]): r for r in latest_rows
    }
    prev_map: Dict[Tuple[str, str], Dict[str, Any]] = {
        (r["ts_code"], r["holder_name"]): r for r in prev_rows
    }

    counts = {"新进": 0, "加仓": 0, "减仓": 0, "不变": 0, "退出": 0}
    changes: List[Dict[str, Any]] = []

    for key, curr in latest_map.items():
        prev = prev_map.get(key)
        if prev is None:
            action = "新进"
            delta_amount = curr["hold_amount"]
            delta_pct = None
        else:
            delta_amount = round(curr["hold_amount"] - prev["hold_amount"], 2)
            delta_pct = (
                round(delta_amount / prev["hold_amount"] * 100.0, 2)
                if prev["hold_amount"] > 0
                else None
            )
            if delta_amount > 1e-4:
                action = "加仓"
            elif delta_amount < -1e-4:
                action = "减仓"
            else:
                action = "不变"

        counts[action] += 1
        changes.append({
            "ts_code": curr["ts_code"],
            "target_name": curr["target_name"],
            "holder_name": curr["holder_name"],
            "holder_type": curr["holder_type"],
            "prev_amount": prev["hold_amount"] if prev else 0.0,
            "curr_amount": curr["hold_amount"],
            "delta_amount": delta_amount,
            "delta_pct": delta_pct,
            "hold_ratio": curr["hold_ratio"],
            "mkv_yi": curr["mkv_yi"],
            "action": action,
        })

    if prev_period:
        for key, prev in prev_map.items():
            if key not in latest_map:
                counts["退出"] += 1
                changes.append({
                    "ts_code": prev["ts_code"],
                    "target_name": prev["target_name"],
                    "holder_name": prev["holder_name"],
                    "holder_type": prev["holder_type"],
                    "prev_amount": prev["hold_amount"],
                    "curr_amount": 0.0,
                    "delta_amount": -prev["hold_amount"],
                    "delta_pct": -100.0,
                    "hold_ratio": 0.0,
                    "mkv_yi": 0.0,
                    "action": "退出",
                })

    action_order = {"新进": 0, "加仓": 1, "减仓": 2, "退出": 3, "不变": 4}
    changes.sort(key=lambda x: (action_order.get(x["action"], 9), -(x["mkv_yi"] or 0.0)))

    return {
        "latest_period": latest_period,
        "prev_period": prev_period,
        "summary_counts": counts,
        "changes": changes,
    }


def compare_latest_holdings(storage: ETFStorage) -> Dict[str, Any]:
    """Compares the latest two reporting periods to tag 新进 / 加仓 / 减仓 / 退出 / 不变."""
    periods = storage.get_holding_periods()
    if not periods:
        return {
            "latest_period": None,
            "prev_period": None,
            "summary_counts": {"新进": 0, "加仓": 0, "减仓": 0, "不变": 0, "退出": 0},
            "changes": [],
        }

    latest_period = periods[0]
    prev_period = periods[1] if len(periods) >= 2 else None
    latest_rows = storage.get_holdings_by_period(latest_period)
    prev_rows = storage.get_holdings_by_period(prev_period) if prev_period else []
    return _compare_period_rows(latest_rows, prev_rows, latest_period, prev_period)


def compare_etf_top10_holdings(storage: ETFStorage) -> Dict[str, Any]:
    """Compares official ETF annual/semi-annual PDF top-10 National Team holdings across periods."""
    periods = storage.get_etf_top10_periods()
    if not periods:
        return {
            "latest_period": None,
            "prev_period": None,
            "summary_counts": {"新进": 0, "加仓": 0, "减仓": 0, "不变": 0, "退出": 0},
            "changes": [],
        }

    latest_period = periods[0]
    prev_period = periods[1] if len(periods) >= 2 else None
    latest_rows = storage.get_etf_top10_by_period(latest_period)
    prev_rows = storage.get_etf_top10_by_period(prev_period) if prev_period else []
    result = _compare_period_rows(latest_rows, prev_rows, latest_period, prev_period)
    # Sort ETF top10 primarily by hold_ratio / curr_amount descending inside each action when mkv_yi is sparse
    action_order = {"新进": 0, "加仓": 1, "减仓": 2, "退出": 3, "不变": 4}
    result["changes"].sort(
        key=lambda x: (
            action_order.get(x["action"], 9),
            -(x["mkv_yi"] or 0.0),
            -(x["hold_ratio"] or 0.0),
            -(x["curr_amount"] or 0.0),
        )
    )
    return result


def compare_etf_holder_structure(storage: ETFStorage) -> Dict[str, Any]:
    """Compares the latest two semi-annual/annual institutional vs retail holder structure across ALL_ETF_POOL."""
    periods = storage.get_etf_holder_structure_periods()
    if not periods:
        return {"latest_period": None, "prev_period": None, "items": []}

    latest_period = periods[0]
    prev_period = periods[1] if len(periods) >= 2 else None
    latest_map = {r["ts_code"]: r for r in storage.get_etf_holder_structure_by_period(latest_period)}
    prev_map = {r["ts_code"]: r for r in storage.get_etf_holder_structure_by_period(prev_period)} if prev_period else {}

    items: List[Dict[str, Any]] = []
    for inst in ALL_ETF_POOL:
        curr = latest_map.get(inst.ts_code)
        if not curr:
            continue
        prev = prev_map.get(inst.ts_code)
        inst_pct = curr.get("inst_pct")
        total_yi = curr.get("total_share_yi")
        inst_share_yi = (
            round(total_yi * inst_pct / 100.0, 2)
            if (total_yi is not None and inst_pct is not None)
            else None
        )
        prev_inst_pct = prev.get("inst_pct") if prev else None
        prev_total_yi = prev.get("total_share_yi") if prev else None
        prev_inst_share_yi = (
            round(prev_total_yi * prev_inst_pct / 100.0, 2)
            if (prev_total_yi is not None and prev_inst_pct is not None)
            else None
        )
        delta_inst_pct = (
            round(inst_pct - prev_inst_pct, 2)
            if (inst_pct is not None and prev_inst_pct is not None)
            else None
        )
        delta_inst_share_yi = (
            round(inst_share_yi - prev_inst_share_yi, 2)
            if (inst_share_yi is not None and prev_inst_share_yi is not None)
            else None
        )
        code_6 = inst.ts_code.split(".")[0]
        items.append({
            "ts_code": inst.ts_code,
            "name": inst.name,
            "category": inst.category,
            "group": inst.group,
            "inst_pct": inst_pct,
            "retail_pct": curr.get("retail_pct"),
            "internal_pct": curr.get("internal_pct"),
            "total_share_yi": total_yi,
            "inst_share_yi": inst_share_yi,
            "prev_inst_pct": prev_inst_pct,
            "delta_inst_pct": delta_inst_pct,
            "prev_inst_share_yi": prev_inst_share_yi,
            "delta_inst_share_yi": delta_inst_share_yi,
            "report_url": f"https://fundf10.eastmoney.com/cyrjg_{code_6}.html",
        })

    return {
        "latest_period": latest_period,
        "prev_period": prev_period,
        "items": items,
    }


def synthesize_holdings_landscape(
    holdings: Dict[str, Any],
    etf_structure: Dict[str, Any],
    etf_top10: Dict[str, Any],
    broad_inflow_5d_yi: Optional[float] = None,
) -> Dict[str, Any]:
    """Synthesizes Huijin dual-account division of labor and 3-frequency chip lifecycle."""
    account_buckets: Dict[str, Dict[str, Any]] = {}
    for c in etf_top10.get("changes") or []:
        hname = c.get("holder_name") or ""
        if "中央汇金投资" in hname:
            acct = "中央汇金投资有限责任公司"
            role = "战略压舱底仓（长期锁仓不动，充当指数定海神针）"
        elif "单一资产管理计划" in hname or "资产管理计划" in hname:
            acct = "汇金资管单一资产管理计划"
            role = "专户机动通道（小仓位灵活微调/流动性调剂）"
        elif "中央汇金资产管理" in hname:
            acct = "中央汇金资产管理有限责任公司"
            role = "救市机动主力（大跌集中增持，市场修复后顺势减持让渡）"
        else:
            acct = c.get("holder_type") or "其他国家队账户"
            role = "长期配置资金"

        b = account_buckets.setdefault(
            acct,
            {
                "account_name": acct,
                "role": role,
                "etf_count": 0,
                "prev_share_yi": 0.0,
                "curr_share_yi": 0.0,
                "delta_share_yi": 0.0,
                "est_mkv_yi": 0.0,
                "actions": {"新进": 0, "加仓": 0, "减仓": 0, "不变": 0, "退出": 0},
            },
        )
        b["etf_count"] += 1
        b["prev_share_yi"] = round(b["prev_share_yi"] + (c.get("prev_amount") or 0.0) / 1e4, 2)
        b["curr_share_yi"] = round(b["curr_share_yi"] + (c.get("curr_amount") or 0.0) / 1e4, 2)
        b["delta_share_yi"] = round(b["delta_share_yi"] + (c.get("delta_amount") or 0.0) / 1e4, 2)
        b["est_mkv_yi"] = round(b["est_mkv_yi"] + (c.get("mkv_yi") or 0.0), 2)
        act = c.get("action") or "不变"
        if act in b["actions"]:
            b["actions"][act] += 1

    accounts = sorted(account_buckets.values(), key=lambda x: x["est_mkv_yi"], reverse=True)

    # Compute broad vs sector institutional share migration across semi-annual structure report
    st_items = etf_structure.get("items") or []
    broad_st = [x for x in st_items if x.get("group") == "broad" and x.get("delta_inst_share_yi") is not None]
    sector_st = [x for x in st_items if x.get("group") == "sector" and x.get("delta_inst_pct") is not None]
    broad_inst_delta_yi = round(sum(x["delta_inst_share_yi"] for x in broad_st), 2) if broad_st else None
    top_sector_add = sorted(sector_st, key=lambda x: x["delta_inst_pct"] or -999, reverse=True)[:3]

    stock_mkv_yi = round(sum((c.get("mkv_yi") or 0.0) for c in (holdings.get("changes") or [])), 2)
    etf_top10_mkv_yi = round(sum(a["est_mkv_yi"] for a in accounts), 2)

    lifecycle_summary = (
        f"① 年报底牌（{etf_top10.get('prev_period') or '-'}→{etf_top10.get('latest_period') or '-'}）："
        "呈现极其清晰的『汇金双账户分工』——中央汇金投资锁死底仓零变动，中央汇金资管充当救市增持主力；"
        f"② 中报筹码迁移（{etf_structure.get('prev_period') or '-'}→{etf_structure.get('latest_period') or '-'}）："
        + (
            f"10 只核心宽基机构持有份额合计变动 {broad_inst_delta_yi:+.1f} 亿份，"
            if broad_inst_delta_yi is not None
            else ""
        )
        + (
            "同时硬科技行业 ETF 机构占比逆势抬升（"
            + "、".join(f"{x['name']} {x['delta_inst_pct']:+.1f}pct" for x in top_sector_add if (x.get("delta_inst_pct") or 0) > 0)
            + "），印证国家队与大机构『低位托底宽基 — 修复期顺势兑现让渡流动性』的逆周期稳定器属性；"
            if top_sector_add
            else ""
        )
        + (
            f"③ 当下日频信号：宽基回落至低分位区间后，近 5 日核心宽基再度录得 {broad_inflow_5d_yi:+.1f} 亿元净申购，处于新一轮低位承接窗口。"
            if broad_inflow_5d_yi is not None
            else ""
        )
    )

    return {
        "accounts": accounts,
        "etf_top10_total_mkv_yi": etf_top10_mkv_yi,
        "benchmark_stock_total_mkv_yi": stock_mkv_yi,
        "broad_inst_share_delta_yi": broad_inst_delta_yi,
        "lifecycle_summary": lifecycle_summary,
    }
