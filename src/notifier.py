"""Silent alert dispatcher for Feishu (with optional signing), WeCom, and SMTP (SSL/STARTTLS)."""

import base64
import hashlib
import hmac
import json
import os
import smtplib
import time
import urllib.request
from email.mime.text import MIMEText
from typing import Any, Dict, List, Optional, Tuple

from .config import (
    CROSS_BORDER_PREMIUM_ALERT_PCT,
    MARKET_NET_INFLOW_STRONG_YIYUAN,
    MARKET_NET_INFLOW_WATCH_YIYUAN,
)
from .env_loader import load_dotenv
from .storage import ETFStorage


def _fmt_val(val: Any, suffix: str = "", signed: bool = False, fallback: str = "待公布") -> str:
    if val is None:
        return fallback
    if isinstance(val, (int, float)):
        prefix = "+" if signed and val > 0 else ""
        return f"{prefix}{val:.2f}{suffix}"
    return str(val)


def should_alert(snapshot: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Evaluates whether today's snapshot breaches silent-alert thresholds."""
    reasons: List[str] = []
    broad = snapshot["broad"]
    regime = snapshot["regime"]

    if broad["high_signal_count"] >= 3:
        reasons.append(f"高确信护盘宽基达 {broad['high_signal_count']} 只（≥3）")
    if broad.get("tail_pulse_count", 0) >= 3:
        reasons.append(f"尾盘30分钟脉冲放量宽基达 {broad['tail_pulse_count']} 只（≥3）")

    inflow = broad.get("total_net_inflow_yi")
    if inflow is not None and inflow >= MARKET_NET_INFLOW_STRONG_YIYUAN:
        reasons.append(f"宽基单日净申购 {inflow:+.1f} 亿元（≥100亿强托底）")
    elif inflow is not None and inflow <= -MARKET_NET_INFLOW_WATCH_YIYUAN:
        reasons.append(f"宽基单日净赎回 {inflow:+.1f} 亿元（≤-30亿派发警示）")

    max_prem = regime.get("max_cross_border_premium_pct")
    if max_prem is not None and max_prem >= CROSS_BORDER_PREMIUM_ALERT_PCT:
        reasons.append(f"跨境ETF最高溢价 {max_prem:+.2f}%（≥10%警示）")

    return (len(reasons) > 0), reasons


def compute_alert_fingerprint(trade_date: str, reasons: List[str]) -> str:
    """Deterministic fingerprint for same-day alert deduplication."""
    raw = f"{trade_date}|{'|'.join(sorted(reasons))}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def build_alert_message(snapshot: Dict[str, Any], reasons: List[str]) -> str:
    broad = snapshot["broad"]
    regime = snapshot["regime"]
    trend = broad.get("trend_5d", {})
    risk = broad.get("risk_gate", {})
    top3 = broad["signals"][:3]
    top_lines = []
    for s in top3:
        inflow_str = "异常已剔除" if s.get("share_anomaly") else _fmt_val(s.get("est_net_inflow_yi"), "亿", True)
        vr_str = _fmt_val(s.get("volume_ratio"), "x", fallback="-")
        top_lines.append(
            f"  - {s['name']}({s['ts_code']}): 综合分 {s['score']:.1f} | 量比 {vr_str} | 净申购 {inflow_str}"
        )
    cum_5d_str = _fmt_val(trend.get("cum_net_inflow_yi"), " 亿", True)
    pb = (snapshot.get("briefing") or {}).get("playbook") or {}
    lines = [
        f"【国家队 ETF 监测告警 | {snapshot['trade_date']}】",
        f"触发原因：{'；'.join(reasons) if reasons else '手动强制推送'}",
        f"宽基研判：{broad['market_verdict']}",
        f"5日趋势：累计净申购 {cum_5d_str}，连买 {trend.get('consecutive_inflow_days', 0)} 天",
        f"风控闸门：{risk.get('risk_gate_status', '')}",
        f"风格切换：{regime['style_signal']}",
        f"跨境情绪：{regime['cross_border_status']}",
        "排名前3宽基：",
        *(top_lines or ["  - 暂无宽基信号"]),
    ]
    if pb.get("focus"):
        lines.append(f"实操方向：{pb['focus']}")
    if pb.get("avoid"):
        lines.append(f"排雷提示：{pb['avoid']}")
    dash_url = os.getenv("DASHBOARD_PUBLIC_URL", "https://nanatone.github.io/national-team-etf-monitor/").strip()
    if dash_url:
        lines.append(f"在线看板：{dash_url}")
    return "\n".join(lines)


def _post_json(url: str, body: Dict[str, Any], timeout: int = 10) -> None:
    req = urllib.request.Request(
        url,
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace") if hasattr(resp, "read") else ""
        if resp.status >= 400:
            raise RuntimeError(f"Webhook HTTP {resp.status}: {raw[:200]}")
        if raw.strip().startswith("{"):
            try:
                data = json.loads(raw)
                code = data.get("code", data.get("StatusCode", data.get("errcode", 0)))
                if code not in (0, "0", None):
                    raise RuntimeError(f"Webhook 业务错误 code={code}: {data.get('msg') or data.get('errmsg') or raw[:200]}")
            except json.JSONDecodeError:
                pass


def _build_feishu_payload(text: str, secret: str = "") -> Dict[str, Any]:
    payload: Dict[str, Any] = {"msg_type": "text", "content": {"text": text}}
    if secret:
        ts = str(int(time.time()))
        string_to_sign = f"{ts}\n{secret}".encode("utf-8")
        hmac_code = hmac.new(string_to_sign, digestmod=hashlib.sha256).digest()
        payload["timestamp"] = ts
        payload["sign"] = base64.b64encode(hmac_code).decode("utf-8")
    return payload


def dispatch_alerts(
    snapshot: Dict[str, Any],
    force: bool = False,
    dry_run: bool = False,
    storage: Optional[ETFStorage] = None,
) -> Dict[str, Any]:
    load_dotenv()
    triggered, reasons = should_alert(snapshot)
    if not triggered and not force:
        return {"sent": False, "reason": "未触发静默告警阈值，保持静默", "channels": []}

    trade_date = snapshot["trade_date"]
    fingerprint = compute_alert_fingerprint(trade_date, reasons or ["force"])
    if storage is not None and not force and not dry_run and storage.has_alert_sent(trade_date, fingerprint):
        return {
            "sent": False,
            "deduplicated": True,
            "triggered": triggered,
            "reasons": reasons,
            "reason": "今日相同告警已推送过，已自动去重跳过（加 --force-notify 可重发）",
            "channels": [],
        }

    text = build_alert_message(snapshot, reasons)
    if dry_run:
        return {
            "sent": False,
            "dry_run": True,
            "triggered": triggered,
            "reasons": reasons,
            "fingerprint": fingerprint,
            "preview": text,
            "channels": [],
        }

    sent_channels: List[str] = []
    errors: List[str] = []

    feishu_url = os.getenv("FEISHU_WEBHOOK_URL", "").strip()
    feishu_secret = os.getenv("FEISHU_WEBHOOK_SECRET", "").strip()
    if feishu_url:
        try:
            _post_json(feishu_url, _build_feishu_payload(text, feishu_secret))
            sent_channels.append("feishu")
        except Exception as exc:
            errors.append(f"feishu: {exc}")

    wecom_url = os.getenv("WECOM_WEBHOOK_URL", "").strip()
    if wecom_url:
        try:
            _post_json(wecom_url, {"msg_type": "text", "text": {"content": text}})
            sent_channels.append("wecom")
        except Exception as exc:
            errors.append(f"wecom: {exc}")

    smtp_host = os.getenv("SMTP_HOST", "").strip()
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_pass = os.getenv("SMTP_PASS", "").strip()
    smtp_to = os.getenv("SMTP_TO", "").strip()
    if smtp_host and smtp_user and smtp_pass and smtp_to:
        try:
            port = int(os.getenv("SMTP_PORT", "465"))
            msg = MIMEText(text, "plain", "utf-8")
            msg["Subject"] = f"国家队 ETF 监测告警 ({trade_date})"
            msg["From"] = smtp_user
            msg["To"] = smtp_to
            recipients = [x.strip() for x in smtp_to.split(",") if x.strip()]
            if port == 465:
                with smtplib.SMTP_SSL(smtp_host, port, timeout=15) as server:
                    server.login(smtp_user, smtp_pass)
                    server.sendmail(smtp_user, recipients, msg.as_string())
            else:
                with smtplib.SMTP(smtp_host, port, timeout=15) as server:
                    server.ehlo()
                    server.starttls()
                    server.ehlo()
                    server.login(smtp_user, smtp_pass)
                    server.sendmail(smtp_user, recipients, msg.as_string())
            sent_channels.append("smtp")
        except Exception as exc:
            errors.append(f"smtp: {exc}")

    if sent_channels and storage is not None:
        storage.record_alert_sent(trade_date, fingerprint, sent_channels, reasons or ["force"])

    return {
        "sent": len(sent_channels) > 0,
        "triggered": triggered,
        "reasons": reasons,
        "fingerprint": fingerprint,
        "channels": sent_channels,
        "errors": errors,
    }
