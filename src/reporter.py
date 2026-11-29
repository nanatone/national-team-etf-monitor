"""Markdown, HTML, and JSON report generators for v3.1 National Team ETF Monitor."""

import html
import json
from pathlib import Path
from typing import Any, Dict


def _fmt(val: Any, suffix: str = "", signed: bool = False) -> str:
    if val is None:
        return "待公布"
    if isinstance(val, (int, float)):
        prefix = "+" if signed and val > 0 else ""
        return f"{prefix}{val:.2f}{suffix}"
    return str(val)


def _fmt_tail(s: Dict[str, Any]) -> str:
    val = s.get("tail_share_pct")
    if val is None:
        return "-"
    ratio = s.get("tail_volume_ratio")
    ratio_str = f"({ratio:.1f}x)" if ratio is not None else ""
    return f"{val:.1f}%{ratio_str}{'⚡' if s.get('tail_pulse') else ''}"


def _render_trend_svg(trend: Dict[str, Any]) -> str:
    series = trend.get("daily_series", [])
    vals = [x["net_inflow_yi"] or 0.0 for x in series]
    if not series:
        return ""
    max_abs = max([abs(v) for v in vals] + [10.0])
    w, h = 640, 140
    mid_y = 78
    bar_w = 56
    gap = 42
    bars = []
    for i, item in enumerate(series):
        v = item["net_inflow_yi"]
        x = 40 + i * (bar_w + gap)
        dt_lbl = item["trade_date"][-4:]
        if v is None:
            bars.append(
                f"<text x='{x + bar_w/2}' y='{mid_y - 6}' fill='#94a3b8' font-size='11' text-anchor='middle'>待公布</text>"
                f"<text x='{x + bar_w/2}' y='{h - 8}' fill='#94a3b8' font-size='11' text-anchor='middle'>{dt_lbl}</text>"
            )
            continue
        bh = max(4.0, abs(v) / max_abs * 52.0)
        y = mid_y - bh if v >= 0 else mid_y
        color = "#ef4444" if v >= 0 else "#10b981"
        val_y = y - 5 if v >= 0 else y + bh + 13
        bars.append(
            f"<rect x='{x}' y='{y:.1f}' width='{bar_w}' height='{bh:.1f}' rx='4' fill='{color}' />"
            f"<text x='{x + bar_w/2}' y='{val_y:.1f}' fill='#e2e8f0' font-size='11' text-anchor='middle'>{v:+.1f}亿</text>"
            f"<text x='{x + bar_w/2}' y='{h - 8}' fill='#94a3b8' font-size='11' text-anchor='middle'>{dt_lbl}</text>"
        )
    return (
        f"<svg viewBox='0 0 {w} {h}' width='100%' style='max-width:640px;background:#1e293b;border-radius:10px;border:1px solid #334155;'>"
        f"<line x1='24' y1='{mid_y}' x2='{w-24}' y2='{mid_y}' stroke='#475569' stroke-dasharray='3,3' />"
        + "".join(bars)
        + "</svg>"
    )


def render_markdown_report(snapshot: Dict[str, Any]) -> str:
    broad = snapshot["broad"]
    regime = snapshot["regime"]
    holdings = snapshot["holdings"]
    briefing = snapshot.get("briefing") or {}
    etf_struct = snapshot.get("etf_structure") or {}
    trend = broad.get("trend_5d", {})
    risk = broad.get("risk_gate", {})
    dt = snapshot["trade_date"]

    inflow_str = (
        f"{broad['total_net_inflow_yi']:+.2f} 亿元"
        if broad["total_net_inflow_yi"] is not None
        else "待盘后份额公布"
    )
    weighted_str = (
        f"{broad['weighted_avg_score']:.1f}"
        if broad.get("weighted_avg_score") is not None
        else "-"
    )
    lines = [
        f"# 国家队 ETF 三合一资金监测日报（{dt}）",
        "",
        f"> **宽基护盘研判**：{broad['market_verdict']}",
        f"> **5 日资金趋势**：近 5 日累计净申购 **{_fmt(trend.get('cum_net_inflow_yi'), ' 亿元', True)}**｜连续净申购 **{trend.get('consecutive_inflow_days', 0)} 天**",
        f"> **风控闸门（位置+两融）**：{risk.get('risk_gate_status', '')}",
        f"> **风格切换研判**：{regime['style_signal']}",
        f"> **跨境情绪温度计**：{regime['cross_border_status']}",
        "",
    ]

    if briefing.get("evidence_cards"):
        lines.append("## 核心论据与实操指引")
        for c in briefing["evidence_cards"]:
            lines.append(f"- **{c['title']}（{c['status']}）**：{c['detail']}")
        pb = briefing.get("playbook") or {}
        if pb:
            lines.append(f"- **顺势方向**：{pb.get('focus', '')}")
            lines.append(f"- **避坑提示**：{pb.get('avoid', '')}")
            lines.append(f"- **离场红线**：{pb.get('red_lines', '')}")
        lines.append("")

    lines.extend([
        "## 一、核心宽基 ETF 三因子 + 尾盘切片打分",
        f"- 核心宽基总成交额：**{broad['total_amount_yi']:.2f} 亿元**｜估算净申购：**{inflow_str}**｜加权均分：**{weighted_str}**｜高确信护盘：**{broad['high_signal_count']} 只**｜尾盘脉冲：**{broad.get('tail_pulse_count', 0)} 只**｜异常拆分过滤：**{broad.get('share_anomaly_count', 0)} 只**",
        "",
        "| 代码 | 名称 | 涨跌幅 | 成交额(亿) | 量比 | 尾盘占比 | 估算净申购(亿) | 溢价率 | 价位分位 | 综合分 | 等级 | 诊断 |",
        "| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |",
    ])

    for s in broad["signals"]:
        inflow_cell = "异常已剔除" if s.get("share_anomaly") else _fmt(s["est_net_inflow_yi"], "", True)
        pctl_cell = f"{s['price_percentile']:.0f}%" if s.get("price_percentile") is not None else "-"
        lines.append(
            f"| `{s['ts_code']}` | {s['name']} | {_fmt(s['pct_chg'], '%', True)} | "
            f"{_fmt(s['amount_yi'])} | {_fmt(s['volume_ratio'], 'x')} | {_fmt_tail(s)} | "
            f"{inflow_cell} | {_fmt(s['premium_pct'], '%', True)} | {pctl_cell} | "
            f"**{s['score']:.1f}** | {s['level']} | {s['diagnosis']} |"
        )

    lines.extend([
        "",
        "## 二、行业 ETF 资金集中度与跨境情绪",
        f"- 行业池合计净流入：{_fmt(regime['total_sector_net_inflow_yi'], ' 亿元', True)}｜领跑主线：{regime['top_sector_category'] or '无'}（占正向流入 {_fmt(regime['top_sector_concentration_pct'], '%')}）",
        "",
        "| 代码 | 名称 | 行业 | 涨跌幅 | 成交额(亿) | 量比 | 估算净申购(亿) | 溢价率 |",
        "| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |",
    ])
    for s in regime["sector_items"]:
        sec_inflow = "异常已剔除" if s.get("share_anomaly") else _fmt(s["est_net_inflow_yi"], "", True)
        lines.append(
            f"| `{s['ts_code']}` | {s['name']} | {s['category']} | "
            f"{_fmt(s['pct_chg'], '%', True)} | {_fmt(s['amount_yi'])} | "
            f"{_fmt(s['volume_ratio'], 'x')} | {sec_inflow} | {_fmt(s['premium_pct'], '%', True)} |"
        )

    if regime["cross_border_items"]:
        lines.extend([
            "",
            "### 跨境 ETF 溢价率温度计",
            "| 代码 | 名称 | 市场 | 涨跌幅 | 成交额(亿) | 溢价率 |",
            "| :--- | :--- | :--- | ---: | ---: | ---: |",
        ])
        for c in regime["cross_border_items"]:
            lines.append(
                f"| `{c['ts_code']}` | {c['name']} | {c['category']} | "
                f"{_fmt(c['pct_chg'], '%', True)} | {_fmt(c['amount_yi'])} | **{_fmt(c['premium_pct'], '%', True)}** |"
            )

    lines.extend(["", "## 三、国家队季报/中报持仓比对"])
    if holdings["changes"]:
        cnt = holdings["summary_counts"]
        lines.append(
            f"- 报告期对比：**{holdings['prev_period'] or '无上期'} → {holdings['latest_period']}**（新进 {cnt['新进']} / 加仓 {cnt['加仓']} / 减仓 {cnt['减仓']} / 退出 {cnt['退出']} / 不变 {cnt['不变']}）"
        )
        lines.extend([
            "",
            "| 代码 | 标的 | 阵营 | 机构名称 | 变动 | 上期持仓 | 本期持仓 | 变动额 | 期末市值(亿) |",
            "| :--- | :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: |",
        ])
        for h in holdings["changes"]:
            lines.append(
                f"| `{h['ts_code']}` | {h['target_name']} | {h['holder_type']} | {h['holder_name']} | "
                f"**{h['action']}** | {_fmt(h['prev_amount'])} | {_fmt(h['curr_amount'])} | "
                f"{_fmt(h['delta_amount'], '', True)} | {_fmt(h['mkv_yi'])} |"
            )
    else:
        lines.append("- 暂无季报持仓记录。")

    struct_items = etf_struct.get("items") or []
    if struct_items:
        lines.extend([
            "",
            f"### 监控 ETF 官方持有人结构（{etf_struct.get('prev_period') or '无上期'} → {etf_struct.get('latest_period') or '-'}）",
            "| 代码 | 名称 | 机构占比 | 较上期变化 | 机构估算份额(亿份) | 个人占比 | 总份额(亿份) |",
            "| :--- | :--- | ---: | ---: | ---: | ---: | ---: |",
        ])
        for x in struct_items:
            lines.append(
                f"| `{x['ts_code']}` | {x['name']} | {_fmt(x['inst_pct'], '%')} | {_fmt(x['delta_inst_pct'], '%', True)} | "
                f"{_fmt(x['inst_share_yi'])} | {_fmt(x['retail_pct'], '%')} | {_fmt(x['total_share_yi'])} |"
            )

    etf_top10 = snapshot.get("etf_top10") or {}
    if etf_top10.get("changes"):
        t_cnt = etf_top10.get("summary_counts") or {}
        lines.extend([
            "",
            f"### 核心宽基 ETF 官方年报/中报 PDF 前十大持有人（{etf_top10.get('prev_period') or '无上期'} → {etf_top10.get('latest_period') or '-'}）",
            f"- 对比汇总：新进 {t_cnt.get('新进', 0)} / 加仓 {t_cnt.get('加仓', 0)} / 减仓 {t_cnt.get('减仓', 0)} / 退出 {t_cnt.get('退出', 0)} / 不变 {t_cnt.get('不变', 0)}",
            "",
            "| 代码 | ETF 名称 | 阵营 | 机构名称 | 变动 | 上期持有(万份) | 本期持有(万份) | 变动(万份) | 占总份额比 | 估算市值(亿) |",
            "| :--- | :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |",
        ])
        for c in etf_top10["changes"]:
            lines.append(
                f"| `{c['ts_code']}` | {c['target_name']} | {c['holder_type']} | {c['holder_name']} | "
                f"**{c['action']}** | {_fmt(c['prev_amount'])} | {_fmt(c['curr_amount'])} | "
                f"{_fmt(c['delta_amount'], '', True)} | {_fmt(c.get('hold_ratio'), '%')} | {_fmt(c['mkv_yi'])} |"
            )

    return "\n".join(lines) + "\n"


def render_html_report(snapshot: Dict[str, Any]) -> str:
    broad = snapshot["broad"]
    regime = snapshot["regime"]
    holdings = snapshot["holdings"]
    trend = broad.get("trend_5d", {})
    risk = broad.get("risk_gate", {})
    dt = html.escape(snapshot["trade_date"])

    broad_rows_list = []
    for s in broad["signals"]:
        badge_cls = "b-high" if s["level"] == "高确信护盘" else ("b-med" if s["level"] == "中等关注" else "b-low")
        inflow_str = "异常已剔除" if s.get("share_anomaly") else _fmt(s["est_net_inflow_yi"], "亿", True)
        pctl_str = f"{s['price_percentile']:.0f}%" if s.get("price_percentile") is not None else "-"
        broad_rows_list.append(
            f"<tr><td><code>{html.escape(s['ts_code'])}</code></td><td><strong>{html.escape(s['name'])}</strong></td>"
            f"<td class='num'>{html.escape(_fmt(s['pct_chg'], '%', True))}</td>"
            f"<td class='num'>{html.escape(_fmt(s['amount_yi']))}</td>"
            f"<td class='num'>{html.escape(_fmt(s['volume_ratio'], 'x'))}</td>"
            f"<td class='num'>{html.escape(_fmt_tail(s))}</td>"
            f"<td class='num'>{html.escape(inflow_str)}</td>"
            f"<td class='num'>{html.escape(_fmt(s['premium_pct'], '%', True))}</td>"
            f"<td class='num'>{html.escape(pctl_str)}</td>"
            f"<td class='num'><strong>{s['score']:.1f}</strong></td>"
            f"<td><span class='badge {badge_cls}'>{html.escape(s['level'])}</span></td>"
            f"<td>{html.escape(s['diagnosis'])}</td></tr>"
        )
    broad_rows = "".join(broad_rows_list)

    sector_rows_list = []
    for s in regime["sector_items"]:
        sec_inflow = "异常已剔除" if s.get("share_anomaly") else _fmt(s["est_net_inflow_yi"], "亿", True)
        sector_rows_list.append(
            f"<tr><td><code>{html.escape(s['ts_code'])}</code></td><td><strong>{html.escape(s['name'])}</strong></td>"
            f"<td>{html.escape(s['category'])}</td><td class='num'>{html.escape(_fmt(s['pct_chg'], '%', True))}</td>"
            f"<td class='num'>{html.escape(_fmt(s['amount_yi']))}</td><td class='num'>{html.escape(_fmt(s['volume_ratio'], 'x'))}</td>"
            f"<td class='num'>{html.escape(sec_inflow)}</td>"
            f"<td class='num'>{html.escape(_fmt(s['premium_pct'], '%', True))}</td></tr>"
        )
    sector_rows = "".join(sector_rows_list)

    cross_rows = "".join(
        f"<tr><td><code>{html.escape(c['ts_code'])}</code></td><td><strong>{html.escape(c['name'])}</strong></td>"
        f"<td>{html.escape(c['category'])}</td><td class='num'>{html.escape(_fmt(c['pct_chg'], '%', True))}</td>"
        f"<td class='num'>{html.escape(_fmt(c['amount_yi']))}</td>"
        f"<td class='num'><strong>{html.escape(_fmt(c['premium_pct'], '%', True))}</strong></td></tr>"
        for c in regime["cross_border_items"]
    )
    etf_top10 = snapshot.get("etf_top10") or {"prev_period": None, "latest_period": None, "changes": []}
    top10_rows = "".join(
        f"<tr><td><code>{html.escape(h['ts_code'])}</code></td><td><strong>{html.escape(h['target_name'])}</strong></td>"
        f"<td>{html.escape(h['holder_type'])}</td><td>{html.escape(h['holder_name'])}</td>"
        f"<td><strong>{html.escape(h['action'])}</strong></td>"
        f"<td class='num'>{html.escape(_fmt(h['prev_amount']))}</td><td class='num'>{html.escape(_fmt(h['curr_amount']))}</td>"
        f"<td class='num'>{html.escape(_fmt(h['delta_amount'], '', True))}</td>"
        f"<td class='num'>{html.escape(_fmt(h.get('hold_ratio'), '%'))}</td>"
        f"<td class='num'>{html.escape(_fmt(h['mkv_yi'], '亿'))}</td></tr>"
        for h in (etf_top10.get("changes") or [])
    )

    hold_rows = "".join(
        f"<tr><td><code>{html.escape(h['ts_code'])}</code></td><td><strong>{html.escape(h['target_name'])}</strong></td>"
        f"<td>{html.escape(h['holder_type'])}</td><td>{html.escape(h['holder_name'])}</td>"
        f"<td><strong>{html.escape(h['action'])}</strong></td>"
        f"<td class='num'>{html.escape(_fmt(h['prev_amount']))}</td><td class='num'>{html.escape(_fmt(h['curr_amount']))}</td>"
        f"<td class='num'>{html.escape(_fmt(h['delta_amount'], '', True))}</td><td class='num'>{html.escape(_fmt(h['mkv_yi'], '亿'))}</td></tr>"
        for h in holdings["changes"]
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>国家队 ETF 三合一监测日报 v3.1 - {dt}</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #0f172a; color: #f1f5f9; margin: 0; padding: 24px; }}
  .wrap {{ max-width: 1360px; margin: 0 auto; }}
  h1 {{ font-size: 22px; margin: 0 0 12px; }}
  h2 {{ font-size: 16px; margin: 24px 0 10px; color: #93c5fd; }}
  .verdict {{ background: #172554; border-left: 4px solid #3b82f6; padding: 14px 18px; border-radius: 8px; margin-bottom: 16px; line-height: 1.75; font-size: 14px; }}
  table {{ width: 100%; border-collapse: collapse; background: #1e293b; border-radius: 10px; overflow: hidden; font-size: 13px; margin-bottom: 16px; }}
  th, td {{ padding: 9px 11px; border-bottom: 1px solid #334155; text-align: left; }}
  th {{ background: #0b1220; color: #94a3b8; font-weight: 600; }}
  td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .badge {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 12px; font-weight: 600; }}
  .b-high {{ background: rgba(239,68,68,.2); color: #fca5a5; }}
  .b-med {{ background: rgba(245,158,11,.2); color: #fcd34d; }}
  .b-low {{ background: rgba(100,116,139,.25); color: #cbd5e1; }}
  code {{ color: #93c5fd; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>国家队 ETF 三合一资金监测日报 v3.1（{dt}）</h1>
  <div class="verdict">
    <div><strong>宽基护盘：</strong>{html.escape(broad['market_verdict'])}</div>
    <div><strong>5 日趋势：</strong>近 5 日累计净申购 {html.escape(_fmt(trend.get('cum_net_inflow_yi'), ' 亿元', True))}｜连续净申购 {trend.get('consecutive_inflow_days', 0)} 天</div>
    <div><strong>风控闸门：</strong>{html.escape(risk.get('risk_gate_status', ''))}</div>
    <div><strong>风格切换：</strong>{html.escape(regime['style_signal'])}</div>
    <div><strong>跨境情绪：</strong>{html.escape(regime['cross_border_status'])}</div>
  </div>
  <h2>近 5 个交易日核心宽基净申购趋势</h2>
  {_render_trend_svg(trend)}
  <h2>一、核心宽基 ETF 三因子 + 尾盘切片打分</h2>
  <table><thead><tr><th>代码</th><th>名称</th><th class="num">涨跌幅</th><th class="num">成交额(亿)</th><th class="num">量比</th><th class="num">尾盘占比</th><th class="num">估算净申购</th><th class="num">溢价率</th><th class="num">价位分位</th><th class="num">综合分</th><th>等级</th><th>诊断</th></tr></thead><tbody>{broad_rows}</tbody></table>
  <h2>二、行业 ETF 资金集中度（风格切换）</h2>
  <table><thead><tr><th>代码</th><th>名称</th><th>行业</th><th class="num">涨跌幅</th><th class="num">成交额(亿)</th><th class="num">量比</th><th class="num">估算净申购</th><th class="num">溢价率</th></tr></thead><tbody>{sector_rows}</tbody></table>
  <h2>三、跨境 ETF 溢价率（市场情绪温度计）</h2>
  <table><thead><tr><th>代码</th><th>名称</th><th>市场</th><th class="num">涨跌幅</th><th class="num">成交额(亿)</th><th class="num">溢价率</th></tr></thead><tbody>{cross_rows}</tbody></table>
  <h2>四、国家队季报/中报持仓比对（{html.escape(str(holdings['prev_period'] or '无上期'))} → {html.escape(str(holdings['latest_period'] or '暂无'))}）</h2>
  <table><thead><tr><th>代码</th><th>标的</th><th>阵营</th><th>机构名称</th><th>变动</th><th class="num">上期持仓</th><th class="num">本期持仓</th><th class="num">增减变动</th><th class="num">期末市值</th></tr></thead><tbody>{hold_rows or '<tr><td colspan="9">暂无季报持仓数据</td></tr>'}</tbody></table>
  <h2>五、核心宽基 ETF 官方年报/中报 PDF 前十大持有人（{html.escape(str(etf_top10.get('prev_period') or '无上期'))} → {html.escape(str(etf_top10.get('latest_period') or '暂无'))}）</h2>
  <table><thead><tr><th>代码</th><th>ETF 名称</th><th>阵营</th><th>机构名称</th><th>变动</th><th class="num">上期持有(万份)</th><th class="num">本期持有(万份)</th><th class="num">增减变动</th><th class="num">占比</th><th class="num">估算市值</th></tr></thead><tbody>{top10_rows or '<tr><td colspan="10">暂无 ETF 年报前十大持有人数据</td></tr>'}</tbody></table>
</div>
</body>
</html>
"""


def write_reports(snapshot: Dict[str, Any], out_dir: Path) -> Dict[str, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    dt = snapshot["trade_date"]
    md_path = out_dir / f"report_{dt}.md"
    html_path = out_dir / f"report_{dt}.html"
    json_path = out_dir / f"report_{dt}.json"

    md_path.write_text(render_markdown_report(snapshot), encoding="utf-8")
    html_path.write_text(render_html_report(snapshot), encoding="utf-8")
    json_path.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"md": md_path, "html": html_path, "json": json_path}
