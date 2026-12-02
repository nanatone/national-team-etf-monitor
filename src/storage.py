"""SQLite persistence layer (v3.1): daily OHLCV, shares, intraday snapshots, margin, holdings, signals, alerts."""

import json
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

from .config import TAIL_PRE_CUTOFF


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS etf_daily (
    ts_code TEXT NOT NULL,
    trade_date TEXT NOT NULL,
    open REAL,
    high REAL,
    low REAL,
    close REAL,
    pre_close REAL,
    pct_chg REAL,
    vol REAL,
    amount REAL,
    nav REAL,
    PRIMARY KEY (ts_code, trade_date)
);

CREATE TABLE IF NOT EXISTS etf_shares (
    ts_code TEXT NOT NULL,
    trade_date TEXT NOT NULL,
    fd_share REAL NOT NULL,
    total_size REAL,
    PRIMARY KEY (ts_code, trade_date)
);

CREATE TABLE IF NOT EXISTS intraday_snapshots (
    ts_code TEXT NOT NULL,
    trade_date TEXT NOT NULL,
    snapshot_time TEXT NOT NULL,
    cum_amount REAL NOT NULL,
    price REAL,
    iopv REAL,
    PRIMARY KEY (ts_code, trade_date, snapshot_time)
);

CREATE TABLE IF NOT EXISTS market_margin (
    trade_date TEXT NOT NULL PRIMARY KEY,
    rzrqye_yi REAL NOT NULL,
    rzye_yi REAL,
    rqye_yi REAL
);

CREATE TABLE IF NOT EXISTS signals_log (
    trade_date TEXT NOT NULL,
    ts_code TEXT NOT NULL,
    score REAL NOT NULL,
    level TEXT NOT NULL,
    volume_ratio REAL,
    share_change_wan REAL,
    est_net_inflow_yi REAL,
    premium_pct REAL,
    diagnosis TEXT,
    payload_json TEXT,
    PRIMARY KEY (trade_date, ts_code)
);

CREATE TABLE IF NOT EXISTS institutional_holdings (
    report_period TEXT NOT NULL,
    ts_code TEXT NOT NULL,
    target_name TEXT,
    holder_name TEXT NOT NULL,
    holder_type TEXT NOT NULL,
    hold_amount REAL NOT NULL,
    hold_ratio REAL,
    mkv_yi REAL,
    PRIMARY KEY (report_period, ts_code, holder_name)
);

CREATE TABLE IF NOT EXISTS alert_history (
    trade_date TEXT NOT NULL,
    fingerprint TEXT NOT NULL,
    sent_at TEXT NOT NULL,
    channels TEXT,
    reasons TEXT,
    PRIMARY KEY (trade_date, fingerprint)
);

CREATE TABLE IF NOT EXISTS etf_holder_structure (
    report_period TEXT NOT NULL,
    ts_code TEXT NOT NULL,
    inst_pct REAL,
    retail_pct REAL,
    internal_pct REAL,
    total_share_yi REAL,
    PRIMARY KEY (report_period, ts_code)
);

CREATE TABLE IF NOT EXISTS etf_top10_holdings (
    report_period TEXT NOT NULL,
    ts_code TEXT NOT NULL,
    target_name TEXT,
    holder_name TEXT NOT NULL,
    holder_type TEXT NOT NULL,
    hold_amount REAL NOT NULL,
    hold_ratio REAL,
    mkv_yi REAL,
    PRIMARY KEY (report_period, ts_code, holder_name)
);

CREATE TABLE IF NOT EXISTS macro_daily_anchors (
    trade_date TEXT PRIMARY KEY,
    mkt_cap_trillion REAL,
    float_cap_trillion REAL,
    m2_trillion REAL,
    m1_m2_scissors REAL,
    cap_m2_ratio REAL,
    float_m2_ratio REAL,
    csi300_pe_ttm REAL,
    csi300_pb REAL,
    cn10y_yield REAL,
    csi300_erp REAL,
    csi300_turnover_f REAL
);

CREATE TABLE IF NOT EXISTS policy_signals (
    event_id TEXT PRIMARY KEY,
    pub_date TEXT NOT NULL,
    authority TEXT NOT NULL,
    tier TEXT NOT NULL,
    title TEXT NOT NULL,
    core_signal TEXT NOT NULL,
    mapped_etfs TEXT,
    source_url TEXT
);
"""


class ETFStorage:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._tls = threading.local()
        self._init_db()

    @contextmanager
    def batch_session(self) -> Iterator[None]:
        """Thread-safe per-thread SQLite connection reuse (cuts 13,000+ file opens to 1)."""
        conn = getattr(self._tls, "conn", None)
        depth = getattr(self._tls, "depth", 0)
        if conn is None:
            conn = sqlite3.connect(str(self.db_path), timeout=15.0)
            conn.row_factory = sqlite3.Row
            self._tls.conn = conn
        self._tls.depth = depth + 1
        try:
            yield
        finally:
            self._tls.depth -= 1
            if self._tls.depth <= 0 and getattr(self._tls, "conn", None) is not None:
                try:
                    self._tls.conn.commit()
                finally:
                    self._tls.conn.close()
                    self._tls.conn = None

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        shared = getattr(self._tls, "conn", None)
        if shared is not None:
            with shared:
                yield shared
            return
        conn = sqlite3.connect(str(self.db_path), timeout=15.0)
        conn.row_factory = sqlite3.Row
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(SCHEMA_SQL)

    def upsert_daily_rows(self, rows: List[Dict[str, Any]]) -> int:
        if not rows:
            return 0
        sql = """
        INSERT INTO etf_daily (
            ts_code, trade_date, open, high, low, close, pre_close, pct_chg, vol, amount, nav
        ) VALUES (
            :ts_code, :trade_date, :open, :high, :low, :close, :pre_close, :pct_chg, :vol, :amount, :nav
        )
        ON CONFLICT(ts_code, trade_date) DO UPDATE SET
            open=COALESCE(excluded.open, etf_daily.open),
            high=COALESCE(excluded.high, etf_daily.high),
            low=COALESCE(excluded.low, etf_daily.low),
            close=COALESCE(excluded.close, etf_daily.close),
            pre_close=COALESCE(excluded.pre_close, etf_daily.pre_close),
            pct_chg=COALESCE(excluded.pct_chg, etf_daily.pct_chg),
            vol=COALESCE(excluded.vol, etf_daily.vol),
            amount=COALESCE(excluded.amount, etf_daily.amount),
            nav=COALESCE(excluded.nav, etf_daily.nav)
        """
        normalized = [
            {
                "ts_code": r["ts_code"],
                "trade_date": str(r["trade_date"]).replace("-", ""),
                "open": r.get("open"),
                "high": r.get("high"),
                "low": r.get("low"),
                "close": r.get("close"),
                "pre_close": r.get("pre_close"),
                "pct_chg": r.get("pct_chg"),
                "vol": r.get("vol"),
                "amount": r.get("amount"),
                "nav": r.get("nav"),
            }
            for r in rows
            if r.get("ts_code") and r.get("trade_date")
        ]
        if not normalized:
            return 0
        with self._connect() as conn:
            conn.executemany(sql, normalized)
        return len(normalized)

    def upsert_share_rows(self, rows: List[Dict[str, Any]]) -> int:
        if not rows:
            return 0
        sql = """
        INSERT INTO etf_shares (ts_code, trade_date, fd_share, total_size)
        VALUES (:ts_code, :trade_date, :fd_share, :total_size)
        ON CONFLICT(ts_code, trade_date) DO UPDATE SET
            fd_share=excluded.fd_share,
            total_size=COALESCE(excluded.total_size, etf_shares.total_size)
        """
        normalized = [
            {
                "ts_code": r["ts_code"],
                "trade_date": str(r["trade_date"]).replace("-", ""),
                "fd_share": float(r["fd_share"]),
                "total_size": r.get("total_size"),
            }
            for r in rows
            if r.get("ts_code") and r.get("trade_date") and r.get("fd_share") is not None
        ]
        if not normalized:
            return 0
        with self._connect() as conn:
            conn.executemany(sql, normalized)
        return len(normalized)

    def upsert_intraday_snapshots(self, rows: List[Dict[str, Any]]) -> int:
        if not rows:
            return 0
        sql = """
        INSERT INTO intraday_snapshots (ts_code, trade_date, snapshot_time, cum_amount, price, iopv)
        VALUES (:ts_code, :trade_date, :snapshot_time, :cum_amount, :price, :iopv)
        ON CONFLICT(ts_code, trade_date, snapshot_time) DO UPDATE SET
            cum_amount=excluded.cum_amount,
            price=COALESCE(excluded.price, intraday_snapshots.price),
            iopv=COALESCE(excluded.iopv, intraday_snapshots.iopv)
        """
        normalized = [
            {
                "ts_code": r["ts_code"],
                "trade_date": str(r["trade_date"]).replace("-", ""),
                "snapshot_time": str(r["snapshot_time"]),
                "cum_amount": float(r["cum_amount"]),
                "price": r.get("price"),
                "iopv": r.get("iopv"),
            }
            for r in rows
            if r.get("ts_code") and r.get("trade_date") and r.get("snapshot_time") and r.get("cum_amount") is not None
        ]
        if not normalized:
            return 0
        with self._connect() as conn:
            conn.executemany(sql, normalized)
        return len(normalized)

    def upsert_margin_rows(self, rows: List[Dict[str, Any]]) -> int:
        if not rows:
            return 0
        sql = """
        INSERT INTO market_margin (trade_date, rzrqye_yi, rzye_yi, rqye_yi)
        VALUES (:trade_date, :rzrqye_yi, :rzye_yi, :rqye_yi)
        ON CONFLICT(trade_date) DO UPDATE SET
            rzrqye_yi=excluded.rzrqye_yi,
            rzye_yi=COALESCE(excluded.rzye_yi, market_margin.rzye_yi),
            rqye_yi=COALESCE(excluded.rqye_yi, market_margin.rqye_yi)
        """
        normalized = [
            {
                "trade_date": str(r["trade_date"]).replace("-", ""),
                "rzrqye_yi": float(r["rzrqye_yi"]),
                "rzye_yi": r.get("rzye_yi"),
                "rqye_yi": r.get("rqye_yi"),
            }
            for r in rows
            if r.get("trade_date") and r.get("rzrqye_yi") is not None
        ]
        if not normalized:
            return 0
        with self._connect() as conn:
            conn.executemany(sql, normalized)
        return len(normalized)

    def upsert_holding_rows(self, rows: List[Dict[str, Any]]) -> int:
        if not rows:
            return 0
        sql = """
        INSERT INTO institutional_holdings (
            report_period, ts_code, target_name, holder_name, holder_type, hold_amount, hold_ratio, mkv_yi
        ) VALUES (
            :report_period, :ts_code, :target_name, :holder_name, :holder_type, :hold_amount, :hold_ratio, :mkv_yi
        )
        ON CONFLICT(report_period, ts_code, holder_name) DO UPDATE SET
            target_name=COALESCE(excluded.target_name, institutional_holdings.target_name),
            holder_type=excluded.holder_type,
            hold_amount=excluded.hold_amount,
            hold_ratio=excluded.hold_ratio,
            mkv_yi=excluded.mkv_yi
        """
        normalized = [
            {
                "report_period": str(r["report_period"]).replace("-", ""),
                "ts_code": r["ts_code"],
                "target_name": r.get("target_name", ""),
                "holder_name": r["holder_name"],
                "holder_type": r.get("holder_type", "其他国家队"),
                "hold_amount": float(r["hold_amount"]),
                "hold_ratio": r.get("hold_ratio"),
                "mkv_yi": r.get("mkv_yi"),
            }
            for r in rows
            if r.get("report_period") and r.get("ts_code") and r.get("holder_name") and r.get("hold_amount") is not None
        ]
        if not normalized:
            return 0
        with self._connect() as conn:
            conn.executemany(sql, normalized)
        return len(normalized)

    def upsert_etf_holder_structure(self, rows: List[Dict[str, Any]]) -> int:
        if not rows:
            return 0
        sql = """
        INSERT INTO etf_holder_structure (
            report_period, ts_code, inst_pct, retail_pct, internal_pct, total_share_yi
        ) VALUES (
            :report_period, :ts_code, :inst_pct, :retail_pct, :internal_pct, :total_share_yi
        )
        ON CONFLICT(report_period, ts_code) DO UPDATE SET
            inst_pct=excluded.inst_pct,
            retail_pct=excluded.retail_pct,
            internal_pct=excluded.internal_pct,
            total_share_yi=excluded.total_share_yi
        """
        normalized = [
            {
                "report_period": str(r["report_period"]).replace("-", ""),
                "ts_code": r["ts_code"],
                "inst_pct": r.get("inst_pct"),
                "retail_pct": r.get("retail_pct"),
                "internal_pct": r.get("internal_pct"),
                "total_share_yi": r.get("total_share_yi"),
            }
            for r in rows
            if r.get("report_period") and r.get("ts_code")
        ]
        if not normalized:
            return 0
        with self._connect() as conn:
            conn.executemany(sql, normalized)
        return len(normalized)

    def get_etf_holder_structure_periods(self) -> List[str]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT DISTINCT report_period FROM etf_holder_structure ORDER BY report_period DESC"
            ).fetchall()
        return [r["report_period"] for r in rows]

    def get_etf_holder_structure_by_period(self, report_period: str) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM etf_holder_structure WHERE report_period = ?",
                (report_period.replace("-", ""),),
            ).fetchall()
        return [dict(r) for r in rows]

    def upsert_etf_top10_holdings(self, rows: List[Dict[str, Any]]) -> int:
        if not rows:
            return 0
        sql = """
        INSERT INTO etf_top10_holdings (
            report_period, ts_code, target_name, holder_name, holder_type, hold_amount, hold_ratio, mkv_yi
        ) VALUES (
            :report_period, :ts_code, :target_name, :holder_name, :holder_type, :hold_amount, :hold_ratio, :mkv_yi
        )
        ON CONFLICT(report_period, ts_code, holder_name) DO UPDATE SET
            target_name=COALESCE(excluded.target_name, etf_top10_holdings.target_name),
            holder_type=excluded.holder_type,
            hold_amount=excluded.hold_amount,
            hold_ratio=excluded.hold_ratio,
            mkv_yi=excluded.mkv_yi
        """
        normalized = [
            {
                "report_period": str(r["report_period"]).replace("-", ""),
                "ts_code": r["ts_code"],
                "target_name": r.get("target_name", ""),
                "holder_name": r["holder_name"],
                "holder_type": r.get("holder_type", "中央汇金"),
                "hold_amount": float(r["hold_amount"]),
                "hold_ratio": r.get("hold_ratio"),
                "mkv_yi": r.get("mkv_yi"),
            }
            for r in rows
            if r.get("report_period") and r.get("ts_code") and r.get("holder_name") and r.get("hold_amount") is not None
        ]
        if not normalized:
            return 0
        with self._connect() as conn:
            conn.executemany(sql, normalized)
        return len(normalized)

    def get_etf_top10_periods(self) -> List[str]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT DISTINCT report_period FROM etf_top10_holdings ORDER BY report_period DESC"
            ).fetchall()
        return [r["report_period"] for r in rows]

    def get_etf_top10_by_period(self, report_period: str) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM etf_top10_holdings WHERE report_period = ?",
                (report_period.replace("-", ""),),
            ).fetchall()
        return [dict(r) for r in rows]

    def get_daily_history(
        self, ts_code: str, end_date: str, limit: int = 250
    ) -> List[Dict[str, Any]]:
        end_date = end_date.replace("-", "")
        sql = """
        SELECT * FROM etf_daily
        WHERE ts_code = ? AND trade_date <= ?
        ORDER BY trade_date DESC
        LIMIT ?
        """
        with self._connect() as conn:
            rows = conn.execute(sql, (ts_code, end_date, limit)).fetchall()
        return [dict(row) for row in reversed(rows)]

    def get_recent_shares(
        self, ts_code: str, end_date: str, limit: int = 10
    ) -> List[Dict[str, Any]]:
        end_date = end_date.replace("-", "")
        sql = """
        SELECT * FROM etf_shares
        WHERE ts_code = ? AND trade_date <= ?
        ORDER BY trade_date DESC
        LIMIT ?
        """
        with self._connect() as conn:
            rows = conn.execute(sql, (ts_code, end_date, limit)).fetchall()
        return [dict(row) for row in reversed(rows)]

    def get_intraday_snapshots(
        self, ts_code: str, trade_date: str
    ) -> List[Dict[str, Any]]:
        sql = """
        SELECT * FROM intraday_snapshots
        WHERE ts_code = ? AND trade_date = ?
        ORDER BY snapshot_time ASC
        """
        with self._connect() as conn:
            rows = conn.execute(sql, (ts_code, trade_date.replace("-", ""))).fetchall()
        return [dict(r) for r in rows]

    def get_recent_tail_amounts(
        self, ts_code: str, before_date: str, limit: int = 20
    ) -> List[float]:
        """Returns prior days' tail-30m turnover amounts (in thousand CNY) strictly before before_date."""
        before_date = before_date.replace("-", "")
        sql = """
        SELECT trade_date, snapshot_time, cum_amount
        FROM intraday_snapshots
        WHERE ts_code = ? AND trade_date < ?
        ORDER BY trade_date DESC, snapshot_time ASC
        """
        with self._connect() as conn:
            rows = conn.execute(sql, (ts_code, before_date)).fetchall()

        by_date: Dict[str, List[Dict[str, Any]]] = {}
        for r in rows:
            dt = r["trade_date"]
            if dt not in by_date:
                if len(by_date) >= limit:
                    continue
                by_date[dt] = []
            by_date[dt].append(dict(r))

        tail_amounts: List[float] = []
        for dt in sorted(by_date.keys()):
            snaps = by_date[dt]
            pre_candidates = [s for s in snaps if s["snapshot_time"] <= TAIL_PRE_CUTOFF]
            if not pre_candidates:
                continue
            pre_tail = pre_candidates[-1]
            end_snap = snaps[-1]
            if end_snap["snapshot_time"] <= pre_tail["snapshot_time"]:
                continue
            delta = max(0.0, float(end_snap["cum_amount"]) - float(pre_tail["cum_amount"]))
            if delta > 0:
                tail_amounts.append(delta)
        return tail_amounts

    def get_recent_margin(self, end_date: str, limit: int = 25) -> List[Dict[str, Any]]:
        sql = """
        SELECT * FROM market_margin
        WHERE trade_date <= ?
        ORDER BY trade_date DESC
        LIMIT ?
        """
        with self._connect() as conn:
            rows = conn.execute(sql, (end_date.replace("-", ""), limit)).fetchall()
        return [dict(r) for r in reversed(rows)]

    def get_holding_periods(self) -> List[str]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT DISTINCT report_period FROM institutional_holdings ORDER BY report_period DESC"
            ).fetchall()
        return [r["report_period"] for r in rows]

    def get_holdings_by_period(self, report_period: str) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM institutional_holdings WHERE report_period = ?",
                (report_period.replace("-", ""),),
            ).fetchall()
        return [dict(r) for r in rows]

    def save_signals(self, trade_date: str, signals: List[Dict[str, Any]]) -> None:
        trade_date = trade_date.replace("-", "")
        sql = """
        INSERT INTO signals_log (
            trade_date, ts_code, score, level, volume_ratio,
            share_change_wan, est_net_inflow_yi, premium_pct, diagnosis, payload_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(trade_date, ts_code) DO UPDATE SET
            score=excluded.score,
            level=excluded.level,
            volume_ratio=excluded.volume_ratio,
            share_change_wan=excluded.share_change_wan,
            est_net_inflow_yi=excluded.est_net_inflow_yi,
            premium_pct=excluded.premium_pct,
            diagnosis=excluded.diagnosis,
            payload_json=excluded.payload_json
        """
        params = [
            (
                trade_date,
                s["ts_code"],
                s["score"],
                s["level"],
                s["volume_ratio"],
                s["share_change_wan"],
                s["est_net_inflow_yi"],
                s["premium_pct"],
                s["diagnosis"],
                json.dumps(s, ensure_ascii=False),
            )
            for s in signals
        ]
        with self._connect() as conn:
            conn.executemany(sql, params)

    def has_alert_sent(self, trade_date: str, fingerprint: str) -> bool:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM alert_history WHERE trade_date = ? AND fingerprint = ?",
                (trade_date.replace("-", ""), fingerprint),
            ).fetchone()
        return row is not None

    def record_alert_sent(
        self, trade_date: str, fingerprint: str, channels: List[str], reasons: List[str]
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO alert_history (trade_date, fingerprint, sent_at, channels, reasons)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(trade_date, fingerprint) DO UPDATE SET
                    sent_at=excluded.sent_at,
                    channels=excluded.channels,
                    reasons=excluded.reasons
                """,
                (
                    trade_date.replace("-", ""),
                    fingerprint,
                    datetime.now().isoformat(timespec="seconds"),
                    ",".join(channels),
                    "；".join(reasons),
                ),
            )

    def get_recent_signal_dates(self, limit: int = 30, end_date: Optional[str] = None) -> List[str]:
        """Returns observed trading dates, newest first, up to the requested date."""
        where = "WHERE trade_date <= ?" if end_date else ""
        params = (end_date.replace("-", ""), limit) if end_date else (limit,)
        sql = f"""
        SELECT trade_date FROM (
            SELECT DISTINCT trade_date FROM etf_daily
            UNION
            SELECT DISTINCT trade_date FROM intraday_snapshots
        )
        {where}
        ORDER BY trade_date DESC
        LIMIT ?
        """
        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [r["trade_date"] for r in rows]

    def get_latest_trade_date(self) -> Optional[str]:
        dates = self.get_recent_signal_dates(limit=1)
        return dates[0] if dates else None

    def upsert_macro_anchors(self, rows: List[Dict[str, Any]]) -> int:
        if not rows:
            return 0
        sql = """
        INSERT INTO macro_daily_anchors (
            trade_date, mkt_cap_trillion, float_cap_trillion, m2_trillion, m1_m2_scissors,
            cap_m2_ratio, float_m2_ratio, csi300_pe_ttm, csi300_pb, cn10y_yield, csi300_erp, csi300_turnover_f
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(trade_date) DO UPDATE SET
            mkt_cap_trillion = COALESCE(excluded.mkt_cap_trillion, macro_daily_anchors.mkt_cap_trillion),
            float_cap_trillion = COALESCE(excluded.float_cap_trillion, macro_daily_anchors.float_cap_trillion),
            m2_trillion = COALESCE(excluded.m2_trillion, macro_daily_anchors.m2_trillion),
            m1_m2_scissors = COALESCE(excluded.m1_m2_scissors, macro_daily_anchors.m1_m2_scissors),
            cap_m2_ratio = COALESCE(excluded.cap_m2_ratio, macro_daily_anchors.cap_m2_ratio),
            float_m2_ratio = COALESCE(excluded.float_m2_ratio, macro_daily_anchors.float_m2_ratio),
            csi300_pe_ttm = COALESCE(excluded.csi300_pe_ttm, macro_daily_anchors.csi300_pe_ttm),
            csi300_pb = COALESCE(excluded.csi300_pb, macro_daily_anchors.csi300_pb),
            cn10y_yield = COALESCE(excluded.cn10y_yield, macro_daily_anchors.cn10y_yield),
            csi300_erp = COALESCE(excluded.csi300_erp, macro_daily_anchors.csi300_erp),
            csi300_turnover_f = COALESCE(excluded.csi300_turnover_f, macro_daily_anchors.csi300_turnover_f)
        """
        payload = [
            (
                str(r["trade_date"]).replace("-", ""),
                r.get("mkt_cap_trillion"),
                r.get("float_cap_trillion"),
                r.get("m2_trillion"),
                r.get("m1_m2_scissors"),
                r.get("cap_m2_ratio"),
                r.get("float_m2_ratio"),
                r.get("csi300_pe_ttm"),
                r.get("csi300_pb"),
                r.get("cn10y_yield"),
                r.get("csi300_erp"),
                r.get("csi300_turnover_f"),
            )
            for r in rows
            if r.get("trade_date")
        ]
        with self._connect() as conn:
            conn.executemany(sql, payload)
        return len(payload)

    def get_macro_anchors(self, end_date: str, limit: int = 3200) -> List[Dict[str, Any]]:
        clean_end = end_date.replace("-", "")
        sql = """
        SELECT * FROM macro_daily_anchors
        WHERE trade_date <= ?
        ORDER BY trade_date DESC
        LIMIT ?
        """
        with self._connect() as conn:
            rows = conn.execute(sql, (clean_end, limit)).fetchall()
        return [dict(r) for r in reversed(rows)]

    def upsert_policy_signals(self, rows: List[Dict[str, Any]]) -> int:
        if not rows:
            return 0
        sql = """
        INSERT INTO policy_signals (
            event_id, pub_date, authority, tier, title, core_signal, mapped_etfs, source_url
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(event_id) DO UPDATE SET
            pub_date = excluded.pub_date,
            authority = excluded.authority,
            tier = excluded.tier,
            title = excluded.title,
            core_signal = excluded.core_signal,
            mapped_etfs = excluded.mapped_etfs,
            source_url = COALESCE(excluded.source_url, policy_signals.source_url)
        """
        payload = [
            (
                str(r["event_id"]),
                str(r["pub_date"]),
                str(r.get("authority") or "宏观政策"),
                str(r.get("tier") or "MINISTRY_TOOL"),
                str(r["title"]),
                str(r.get("core_signal") or r["title"]),
                str(r.get("mapped_etfs") or "510300.SH,512100.SH"),
                r.get("source_url"),
            )
            for r in rows
            if r.get("event_id") and r.get("title")
        ]
        with self._connect() as conn:
            conn.executemany(sql, payload)
        return len(payload)

    def get_policy_return_window(
        self, published: str, as_of: str, mapped_codes: List[str]
    ) -> List[Dict[str, Any]]:
        """Equal-weight daily returns for the first five recorded sessions after publication."""
        codes = list(dict.fromkeys(mapped_codes))
        start = published[:10].replace("-", "")
        end = as_of.replace("-", "")
        if not codes or len(start) != 8 or not start.isdigit() or start >= end:
            return []
        marks = ",".join("?" for _ in codes)
        sql = f"""
            WITH sessions AS (
                SELECT DISTINCT trade_date FROM etf_daily
                WHERE trade_date > ? AND trade_date <= ?
                ORDER BY trade_date LIMIT 5
            )
            SELECT sessions.trade_date, COUNT(d.pct_chg) AS observed,
                   CASE WHEN COUNT(d.pct_chg) = ? THEN ROUND(AVG(d.pct_chg), 3) END AS avg_pct
            FROM sessions LEFT JOIN etf_daily d
              ON d.trade_date = sessions.trade_date AND d.ts_code IN ({marks})
            GROUP BY sessions.trade_date ORDER BY sessions.trade_date
        """
        with self._connect() as conn:
            return [dict(row) for row in conn.execute(sql, (start, end, len(codes), *codes))]

    def get_recent_policy_signals(self, end_date: str, limit: int = 8) -> List[Dict[str, Any]]:
        # Match YYYY-MM-DD <= end_date formatted; sort newest first so fresh news is never buried
        fmt_end = f"{end_date[:4]}-{end_date[4:6]}-{end_date[6:8]} 23:59:99" if len(end_date) == 8 else f"{end_date} 23:59:99"
        sql = """
        SELECT * FROM policy_signals
        WHERE pub_date <= ?
        ORDER BY pub_date DESC
        LIMIT ?
        """
        with self._connect() as conn:
            rows = conn.execute(sql, (fmt_end, limit)).fetchall()
        return [dict(r) for r in rows]

    def get_date_coverage(self, codes: List[str], since_date: str) -> Dict[str, Any]:
        """Fast coverage summary for incremental batch sync."""
        clean_since = since_date.replace("-", "")
        if not codes:
            return {"min_history_days": 0, "daily_counts": {}, "share_counts": {}, "daily_pairs": set(), "missing_nav_codes": set()}
        placeholders = ",".join("?" for _ in codes)
        with self._connect() as conn:
            hist_rows = conn.execute(
                f"SELECT ts_code, COUNT(*) AS cnt FROM etf_daily WHERE ts_code IN ({placeholders}) GROUP BY ts_code",
                tuple(codes),
            ).fetchall()
            cnt_by_code = {r["ts_code"]: r["cnt"] for r in hist_rows}
            min_hist = min((cnt_by_code.get(c, 0) for c in codes), default=0)

            d_rows = conn.execute(
                f"SELECT trade_date, COUNT(*) AS cnt FROM etf_daily WHERE ts_code IN ({placeholders}) AND trade_date >= ? GROUP BY trade_date",
                (*codes, clean_since),
            ).fetchall()
            daily_counts = {r["trade_date"]: r["cnt"] for r in d_rows}

            s_rows = conn.execute(
                f"SELECT trade_date, COUNT(*) AS cnt FROM etf_shares WHERE ts_code IN ({placeholders}) AND trade_date >= ? GROUP BY trade_date",
                (*codes, clean_since),
            ).fetchall()
            share_counts = {r["trade_date"]: r["cnt"] for r in s_rows}

            pair_rows = conn.execute(
                f"SELECT ts_code, trade_date, nav FROM etf_daily WHERE ts_code IN ({placeholders}) AND trade_date >= ?",
                (*codes, clean_since),
            ).fetchall()
            daily_pairs = {(r["ts_code"], r["trade_date"]) for r in pair_rows}
            missing_nav_codes = {r["ts_code"] for r in pair_rows if r["nav"] is None}

        return {
            "min_history_days": min_hist,
            "daily_counts": daily_counts,
            "share_counts": share_counts,
            "daily_pairs": daily_pairs,
            "missing_nav_codes": missing_nav_codes,
        }

    def get_stats(self) -> Dict[str, Any]:
        with self._connect() as conn:
            daily_cnt = conn.execute("SELECT COUNT(*) FROM etf_daily").fetchone()[0]
            share_cnt = conn.execute("SELECT COUNT(*) FROM etf_shares").fetchone()[0]
            snap_cnt = conn.execute("SELECT COUNT(*) FROM intraday_snapshots").fetchone()[0]
            margin_cnt = conn.execute("SELECT COUNT(*) FROM market_margin").fetchone()[0]
            sig_cnt = conn.execute("SELECT COUNT(*) FROM signals_log").fetchone()[0]
            hold_cnt = conn.execute("SELECT COUNT(*) FROM institutional_holdings").fetchone()[0]
            etf_top10_cnt = conn.execute("SELECT COUNT(*) FROM etf_top10_holdings").fetchone()[0]
            struct_cnt = conn.execute("SELECT COUNT(*) FROM etf_holder_structure").fetchone()[0]
            macro_cnt = conn.execute("SELECT COUNT(*) FROM macro_daily_anchors").fetchone()[0]
            policy_cnt = conn.execute("SELECT COUNT(*) FROM policy_signals").fetchone()[0]
            alert_cnt = conn.execute("SELECT COUNT(*) FROM alert_history").fetchone()[0]
            min_dt, max_dt = conn.execute(
                "SELECT MIN(trade_date), MAX(trade_date) FROM etf_daily"
            ).fetchone()
        return {
            "db_path": str(self.db_path),
            "daily_rows": daily_cnt,
            "share_rows": share_cnt,
            "intraday_snapshot_rows": snap_cnt,
            "margin_rows": margin_cnt,
            "signal_rows": sig_cnt,
            "holding_rows": hold_cnt,
            "etf_top10_rows": etf_top10_cnt,
            "etf_structure_rows": struct_cnt,
            "macro_anchor_rows": macro_cnt,
            "policy_signal_rows": policy_cnt,
            "alert_rows": alert_cnt,
            "date_range": f"{min_dt or 'N/A'} ~ {max_dt or 'N/A'}",
        }
