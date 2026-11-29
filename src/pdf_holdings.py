"""Optional ETF annual/semi-annual PDF top-10 holder extractor (uses pypdf if installed)."""

import io
import json
import re
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

from .config import CORE_ETF_POOL, NATIONAL_TEAM_KEYWORDS
from .holdings import classify_holder_type


def _fetch_bytes(url: str, headers: Optional[Dict[str, str]] = None, timeout: int = 20) -> bytes:
    req = urllib.request.Request(
        url,
        headers=headers or {"User-Agent": "Mozilla/5.0", "Referer": "https://fundf10.eastmoney.com/"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _infer_report_period(title: str, pub_date: str) -> Optional[str]:
    m_year = re.search(r"(20\d{2})\s*年", title)
    if not m_year:
        return None
    year = m_year.group(1)
    if "年度报告" in title:
        return f"{year}1231"
    if "中期报告" in title:
        return f"{year}0630"
    return None


def parse_top10_holders_from_pdf_bytes(pdf_bytes: bytes) -> List[Dict[str, Any]]:
    """Extracts the '期末上市基金前十名持有人' table from an ETF annual/semi-annual report PDF."""
    try:
        from pypdf import PdfReader  # type: ignore
    except ImportError as exc:
        raise RuntimeError("未安装 pypdf，无法解析 ETF 定期报告 PDF（可运行 `pip install pypdf`）") from exc

    reader = PdfReader(io.BytesIO(pdf_bytes))
    total_pages = len(reader.pages)
    start_idx = max(0, total_pages - 30)

    section_chunks: List[str] = []
    found = False
    for idx in range(start_idx, total_pages):
        txt = reader.pages[idx].extract_text() or ""
        compact = "".join(txt.split())
        # Skip table of contents pages containing leader dots
        if "...." in compact:
            continue
        if "期末上市基金前十名持有人" in compact:
            found = True
        if found:
            section_chunks.append(txt)
            if any(k in compact for k in ("从业人员持有本基金", "开放式基金份额变动")) and len(section_chunks) >= 1:
                if "注：" in compact or len("".join(section_chunks)) > 400:
                    break

    if not found:
        return []

    full_txt = "\n".join(section_chunks)
    # Strip running PDF page headers/footers before flattening so page breaks never glue adjacent rows.
    # Never strip standalone 1..15 because wrapped table rows often place rank numbers on their own line.
    full_txt = re.sub(
        r"^.*20\d{2}\s*年(?:年度|中期)报告.*(?:\r?\n\s*\d{1,3}\s*$)?",
        "",
        full_txt,
        flags=re.MULTILINE,
    )
    full_txt = re.sub(r"^\s*第\s*\d+\s*页\s*共\s*\d+\s*页\s*$", "", full_txt, flags=re.MULTILINE)
    full_txt = re.sub(r"^\s*(?:1[6-9]|[2-9]\d|\d{3})\s*$", "", full_txt, flags=re.MULTILINE)

    m_start = re.search(r"期\s*末\s*上\s*市\s*基\s*金\s*前\s*十\s*名\s*持\s*有\s*人", full_txt)
    if m_start:
        full_txt = full_txt[m_start.end():]
    m_end = re.search(r"(?:注\s*[：:]|期末基金管理人的从业人员|§\s*\d+\s*开放式)", full_txt)
    if m_end:
        full_txt = full_txt[:m_end.start()]

    flat = re.sub(r"\s+", " ", full_txt).strip()
    m_row1 = re.search(r"(?:^|\s)(1\s+)", flat)
    if m_row1:
        flat = flat[m_row1.start():].strip()

    pattern = re.compile(
        r"(?:^|\s)(\d{1,2})\s+((?:(?![\d,]+\.\d{2}).)+?)\s*([\d,]+\.\d{2})\s*(\d{1,3}\.\d{2})\s*%?(?=\s+\d{1,2}\s+|\s*$)"
    )
    parsed: List[Dict[str, Any]] = []
    seen_ranks = set()
    for m in pattern.finditer(flat):
        rank = int(m.group(1))
        if rank < 1 or rank > 15 or rank in seen_ranks:
            continue
        seen_ranks.add(rank)
        holder_name = re.sub(r"\s+", "", m.group(2)).strip()
        # Filter accidental table header bleed
        if "持有人名称" in holder_name or "持有份额" in holder_name:
            continue
        shares_unit = float(m.group(3).replace(",", ""))
        hold_ratio = float(m.group(4))
        parsed.append({
            "rank": rank,
            "holder_name": holder_name,
            "hold_amount_wan": round(shares_unit / 1e4, 2),
            "hold_ratio": hold_ratio,
        })
    return parsed


def fetch_etf_top10_holdings_from_pdfs(
    etf_list: Optional[List[Any]] = None,
    max_reports_per_etf: int = 2,
    latest_prices: Optional[Dict[str, float]] = None,
) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Fetches & extracts National Team holdings from official ETF annual/semi-annual PDFs."""
    try:
        import pypdf  # type: ignore  # noqa: F401
    except ImportError:
        return [], ["未安装 pypdf，已跳过 ETF 年报/中报 PDF 前十名持有人解析（运行 `pip install pypdf` 即可启用）"]

    targets = etf_list or CORE_ETF_POOL
    price_map = latest_prices or {}
    out_rows: List[Dict[str, Any]] = []
    warnings: List[str] = []

    for inst in targets:
        code6 = inst.ts_code.split(".")[0]
        try:
            jjgg_raw = _fetch_bytes(
                f"https://api.fund.eastmoney.com/f10/jjgg?fundCode={code6}&pageIndex=1&pageSize=30&type=3",
                timeout=10,
            )
            jjgg = json.loads(jjgg_raw.decode("utf-8", errors="replace"))
        except Exception as exc:
            warnings.append(f"{inst.ts_code} 获取定期报告目录失败: {exc}")
            continue

        # Prefer annual reports (always include 9.2 top-10 holders); include mid-year reports that disclose it
        candidates = [
            x
            for x in (jjgg.get("Data") or [])
            if ("年度报告" in x.get("TITLE", "") or "中期报告" in x.get("TITLE", ""))
            and "摘要" not in x.get("TITLE", "")
        ]

        # Prioritize annual reports first, then mid-year reports, keeping up to max_reports_per_etf parsed periods
        annuals = [x for x in candidates if "年度报告" in x.get("TITLE", "")]
        mids = [x for x in candidates if "中期报告" in x.get("TITLE", "")]
        ordered_candidates = annuals[:max_reports_per_etf] + mids[:1]

        parsed_periods = 0
        for rep in ordered_candidates:
            if parsed_periods >= max_reports_per_etf:
                break
            title = rep.get("TITLE", "")
            period = _infer_report_period(title, rep.get("PUBLISHDATEDesc", ""))
            aid = rep.get("ID", "")
            if not period or not aid:
                continue
            try:
                pdf_bytes = _fetch_bytes(
                    f"https://pdf.dfcfw.com/pdf/H2_{aid}_1.pdf",
                    headers={"User-Agent": "Mozilla/5.0"},
                    timeout=25,
                )
                holders = parse_top10_holders_from_pdf_bytes(pdf_bytes)
            except Exception as exc:
                warnings.append(f"{inst.ts_code} ({period}) PDF 解析失败: {exc}")
                continue

            if not holders:
                continue

            parsed_periods += 1
            ref_px = price_map.get(inst.ts_code)
            for h in holders:
                hname = h["holder_name"]
                htype = classify_holder_type(hname)
                if not htype:
                    # Also match asset-management plans referencing Huijin
                    if any(kw in hname for kws in NATIONAL_TEAM_KEYWORDS.values() for kw in kws):
                        htype = "中央汇金"
                if not htype:
                    continue
                amt_wan = h["hold_amount_wan"]
                mkv_yi = round(amt_wan * ref_px / 1e4, 2) if ref_px else None
                out_rows.append({
                    "report_period": period,
                    "ts_code": inst.ts_code,
                    "target_name": inst.name,
                    "holder_name": hname,
                    "holder_type": htype,
                    "hold_amount": amt_wan,
                    "hold_ratio": h["hold_ratio"],
                    "mkv_yi": mkv_yi,
                })

    return out_rows, warnings
