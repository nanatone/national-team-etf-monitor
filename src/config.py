"""Core configuration for the National Team ETF Monitor (v3.1 Production Edition)."""

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
REPORTS_DIR = PROJECT_ROOT / "reports"
DOCS_DIR = PROJECT_ROOT / "docs"
DOCS_DATA_DIR = DOCS_DIR / "data"
DEFAULT_DB_PATH = DATA_DIR / "etf_monitor.db"


@dataclass(frozen=True)
class ETFInstrument:
    ts_code: str
    name: str
    category: str
    group: str  # "broad" | "sector" | "cross_border"
    role: str
    weight: float = 1.0


# 1. Core broad-based ETFs favored by Central Huijin / National Team (etf-three-factor)
CORE_ETF_POOL: List[ETFInstrument] = [
    ETFInstrument("510300.SH", "华泰柏瑞沪深300ETF", "沪深300", "broad", "大盘主阵地（权重核心）", 1.3),
    ETFInstrument("510310.SH", "易方达沪深300ETF", "沪深300", "broad", "大盘主阵地（低费率核心）", 1.2),
    ETFInstrument("510330.SH", "华夏沪深300ETF", "沪深300", "broad", "大盘主阵地", 1.1),
    ETFInstrument("159919.SZ", "嘉实沪深300ETF", "沪深300", "broad", "深市大盘主阵地", 1.1),
    ETFInstrument("510050.SH", "华夏上证50ETF", "上证50", "broad", "超大盘蓝筹护盘风向标", 1.2),
    ETFInstrument("510500.SH", "南方中证500ETF", "中证500", "broad", "中盘流动性托底核心", 1.1),
    ETFInstrument("512100.SH", "南方中证1000ETF", "中证1000", "broad", "小盘流动性危机托底标杆", 1.1),
    ETFInstrument("159845.SZ", "华夏中证1000ETF", "中证1000", "broad", "深市小盘托底观察", 1.0),
    ETFInstrument("159915.SZ", "易方达创业板ETF", "创业板指", "broad", "成长股情绪风向标", 1.0),
    ETFInstrument("588000.SH", "华夏科创50ETF", "科创50", "broad", "硬科技/国产替代风向标", 1.0),
]

# 2. Representative sector/theme ETFs (2-3 peer fund houses per theme for cross-verification)
SECTOR_ETF_POOL: List[ETFInstrument] = [
    # 半导体/芯片（3家头部跨公司核验）
    ETFInstrument("512480.SH", "国联安半导体ETF", "半导体/芯片", "sector", "全A半导体龙头风向标"),
    ETFInstrument("159995.SZ", "华夏芯片ETF", "半导体/芯片", "sector", "全市场头部芯片同行核验"),
    ETFInstrument("588200.SH", "嘉实科创芯片ETF", "半导体/芯片", "sector", "科创板高弹性芯片核验"),
    # 券商（2家头部跨公司核验）
    ETFInstrument("512880.SH", "国泰证券ETF", "券商", "sector", "最大规模券商风向标"),
    ETFInstrument("512000.SH", "华宝券商ETF", "券商", "sector", "第二大券商同行核验"),
    # 医药/医疗（2家头部跨公司核验）
    ETFInstrument("512010.SH", "易方达医药ETF", "医药/医疗", "sector", "全指医药龙头代表"),
    ETFInstrument("512170.SH", "华宝医疗ETF", "医药/医疗", "sector", "最大医疗赛道同行核验"),
    # 军工（2家头部跨公司核验）
    ETFInstrument("512660.SH", "国泰军工ETF", "军工", "sector", "中证军工龙头代表"),
    ETFInstrument("512710.SH", "富国军工龙头ETF", "军工", "sector", "军工龙头同行核验"),
    # 人工智能（2家头部跨公司核验）
    ETFInstrument("159819.SZ", "易方达人工智能ETF", "人工智能", "sector", "深市最大AI主题ETF"),
    ETFInstrument("515070.SH", "华夏人工智能AIETF", "人工智能", "sector", "沪市AI同行核验"),
    # 新能源（2家头部跨公司核验）
    ETFInstrument("515030.SH", "华夏新能源车ETF", "新能源", "sector", "电新整车与锂电代表"),
    ETFInstrument("516160.SH", "南方新能源ETF", "新能源", "sector", "全产业链新能源同行核验"),
    # 高股息红利（2家头部跨公司核验）
    ETFInstrument("510880.SH", "华泰柏瑞红利ETF", "高股息红利", "sector", "上证红利防御代表"),
    ETFInstrument("515180.SH", "易方达红利ETF", "高股息红利", "sector", "中证红利同行核验"),
]

# 3. Cross-border ETFs for overseas sentiment / capital outflow thermometer (etf-quant-dao)
CROSS_BORDER_ETF_POOL: List[ETFInstrument] = [
    ETFInstrument("513100.SH", "国泰纳指ETF", "美股纳指", "cross_border", "美股科技风险偏好温度计"),
    ETFInstrument("513500.SH", "博时标普500ETF", "美股标普", "cross_border", "海外核心资产溢价指标"),
    ETFInstrument("513520.SH", "华夏野村日经225ETF", "日经225", "cross_border", "亚太跨境资金溢价观察"),
    ETFInstrument("513180.SH", "华夏恒生科技ETF", "恒生科技", "cross_border", "港股科技与外资风险偏好"),
]

ALL_ETF_POOL: List[ETFInstrument] = CORE_ETF_POOL + SECTOR_ETF_POOL + CROSS_BORDER_ETF_POOL
ETF_MAP: Dict[str, ETFInstrument] = {item.ts_code: item for item in ALL_ETF_POOL}

# Representative A-share blue chips for Tushare top10_holders quarterly tracking (optional --with-holdings).
# Note: ETF-level top-10 holders come from fund semi-annual/annual report disclosures via mcp-import.
BENCHMARK_HOLDINGS_STOCKS: List[Tuple[str, str]] = [
    ("601398.SH", "工商银行"),
    ("601288.SH", "农业银行"),
    ("601988.SH", "中国银行"),
    ("601939.SH", "建设银行"),
    ("601318.SH", "中国平安"),
    ("601336.SH", "新华保险"),
    ("600519.SH", "贵州茅台"),
]

# Keywords to identify National Team holders in quarterly/semi-annual reports (kitaki_quant_monitor)
NATIONAL_TEAM_KEYWORDS: Dict[str, List[str]] = {
    "中央汇金": ["中央汇金", "汇金资产", "汇金投资"],
    "社保基金": ["全国社会保障基金", "社保基金", "基本养老保险基金"],
    "中国证金": ["中国证券金融", "证金"],
}

# Three-factor scoring weights (sum = 1.0)
FACTOR_WEIGHTS = {
    "volume": 0.50,     # 量能因子：当日成交额相对20日均额放大倍数
    "share": 0.30,      # 份额因子：一级市场份额变动与净申购估算金额
    "direction": 0.20,  # 方向与溢价因子：抗跌/护盘特征 + 二级市场相对净值溢价率
}

SIGNAL_THRESHOLDS = {
    "high": 70.0,
    "medium": 50.0,
}

# Macro regime & guardrails thresholds
MARKET_NET_INFLOW_STRONG_YIYUAN = 100.0   # 宽基单日净流入 > 100亿：强底部/护盘确认
MARKET_NET_INFLOW_WATCH_YIYUAN = 30.0     # 宽基单日净流入 > 30亿：温和增持
PREMIUM_SURGE_PCT = 0.50                  # 宽基溢价率 > 0.5% 提示抢筹
SECTOR_CONCENTRATION_HOT_PCT = 50.0       # 单一/头部行业净流入占比 > 50%：热点主线确认
CROSS_BORDER_PREMIUM_WARN_PCT = 5.0       # 跨境溢价 > 5% 升温
CROSS_BORDER_PREMIUM_ALERT_PCT = 10.0     # 跨境溢价 > 10% 警示A股资金外流/走弱

# v3 enhancements: tail-30m pulse, share split anomaly filter, and Resonance risk gate
TAIL_SHARE_ALERT_PCT = 28.0               # 尾盘30分钟成交占比 >= 28% 触发尾盘脉冲护盘
TAIL_VOLUME_RATIO_ALERT = 2.2             # 尾盘成交额 >= 近20日尾盘均额 2.2倍 触发尾盘脉冲
TAIL_PRE_CUTOFF = "14:35"                 # 基准快照必须在 14:35 及之前才算完整尾盘切片
SHARE_ANOMALY_PCT = 25.0                  # 份额单日变动 >= ±25% 且量比 < 3.0 视为拆分/除权异常
PRICE_PCTL_LOW = 25.0                     # 价格历史分位 <= 25%：低位冰点安全垫
PRICE_PCTL_HIGH = 85.0                    # 价格历史分位 >= 85%：高位拥挤警惕
MARGIN_HEAT_PCT = 3.0                     # 两融余额较20日均值上升 >= 3%：杠杆升温

# Live data ingestion defaults
DEFAULT_LOOKBACK_DAYS = 365               # 首次冷启动覆盖约 250 个交易日以支持 1 年价格分位
DEFAULT_TUSHARE_SLEEP_SEC = 0.25          # Tushare 接口调用默认间隔（防触发每分钟频控）
DEFAULT_TUSHARE_RETRIES = 3               # Tushare 临时异常自动重试次数
