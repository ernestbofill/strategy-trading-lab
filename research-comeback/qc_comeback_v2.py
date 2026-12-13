"""QuantConnect Cloud survivorship-bias-free Comeback v2 study (2000–2026).

Why this runs inside QuantConnect Cloud instead of exporting local CSVs:
  QuantConnect's Terms of Service (Section 2.6) prohibit exporting raw market data off the
  platform, but its free tier lets you run unlimited backtests directly on AlgoSeek's
  survivorship-bias-free US Equities dataset (Jan 1998–present, ~30,000 active + delisted
  stocks) and Morningstar point-in-time fundamentals (Jan 1998–present).

How to run (QuantConnect Web IDE — free tier):
  1. Create a new Python project in QuantConnect Cloud.
  2. Paste this entire file into `main.py`.
  3. Pick `POOL` below (default: "SPY_ETF" for official S&P 500 constituents 2010–2026;
     use "GFC_2008_COARSE" for the fast 2008–09 zero-Morningstar-gap financials audit).
  4. Click Backtest (~45–150s). Read the full summary tables (including Rotate -> Bench
     pre-tax / after-20% tax compounding and 2008 financials audit) in the Logs tab.

Matches `research-comeback/comeback.spec.md`:
  - Crash gate: reference index closed <= -15% below 252d high at least once in last 90 trading days
  - Stock check (today's adjusted close):
      * <= -60% below 252-day high
      * >= +10% above 90-day low
      * 5-day avg volume / 50-day avg volume >= 1.2
  - Fresh False -> True signal transition, max 1 buy per stock per 365 calendar days
  - Fill at next trading day's adjusted open ($200/trade, 0.1% fee + 0.1% spread = 0.2% each way)
  - Fixed time exit at 18 months (548 calendar days) at next trading day's open (also tracks
    12m / 24m / 36m in parallel in the same run), or immediately on `Delisting` events
  - Benchmarked against SPY (spec default / US pools) or QQQ (Nasdaq pools) bought and sold
    on the exact same trade dates, plus Rotate -> Bench pre-tax and after-20% tax compounding.
"""
from __future__ import annotations

from collections import defaultdict, deque
import datetime as dt
from itertools import islice
import math
import statistics

from AlgorithmImports import *  # noqa: F401, F403  (QuantConnect LEAN runtime)


# ===================== CONFIGURATION =====================
# Choose one pool:
#   "SPY_ETF"               : Official SPY ETF constituents (spec default, June 2009 onward, vs SPY)
#   "GFC_2008_COARSE"       : Fast 2008–09 GFC audit (top 500 by AlgoSeek dollar vol, NO Morningstar filter + 2008 banks audit)
#   "US_TOP500_COARSE"      : Full 2000–2026 top 500 by AlgoSeek dollar vol (NO Morningstar filter, vs SPY)
#   "US_TOP500_NON_NASDAQ"  : Top 500 US stocks listed outside Nasdaq (Morningstar proxy, 2000–2026, vs SPY)
#   "US_TOP500_ALL"         : Top 500 US stocks across all exchanges (Morningstar proxy, 2000–2026, vs SPY)
#   "QQQ_ETF"               : Official QQQ ETF constituents (June 2009 onward, vs QQQ)
#   "QQQ_AND_SPY"           : Official QQQ ∩ SPY overlap (Nasdaq-100 stocks also in S&P 500, June 2009 onward, vs QQQ)
#   "NASDAQ_TOP100"         : Top 100 Nasdaq non-financials by point-in-time market cap (2000–2026, vs QQQ)
#   "NASDAQ_TOP100_ALL"     : Top 100 Nasdaq stocks incl. financials (2000–2026, vs QQQ)
POOL = "SPY_ETF"

START_YEAR = 2000  # Backtest warms up from START_YEAR - 1 (min 1999 for 2000 start)
END_DATE = dt.date(2026, 12, 4)  # Clamped automatically by LEAN if earlier than latest cloud data

INDEX_DD_PCT = 15.0
INDEX_WINDOW_DAYS = 90
STOCK_DD_PCT = 60.0
LOW_DAYS = 90
ABOVE_LOW_PCT = 10.0
VOL_RATIO = 1.2
COOLDOWN_CAL_DAYS = 365
PRIMARY_EXIT_DAYS = 548  # 18 months (spec default)
HORIZON_DAYS = (365, 548, 730, 1095)  # 12m, 18m, 24m, 36m tracked simultaneously

PER_TRADE = 200.0
BUY_COST_FACTOR = 1.001 * 1.001   # 0.1% fee + 0.1% spread
SELL_COST_FACTOR = 0.999 * 0.999  # 0.1% fee + 0.1% spread
TAX_RATE = 0.20                   # 20% realized capital gains tax for Rotate -> Bench after-tax column

FINANCIAL_SERVICES_SECTOR = 103  # MorningstarSectorCode.FinancialServices
MAX_DELISTED_LOG_ROWS = 60       # Keeps full log well under QuantConnect's 100 KB backtest log cap

GFC_2008_AUDIT_TICKERS = (
    "LEH", "BSC", "WM", "WAMU", "WB", "MER", "CFC",
    "GM", "FNM", "FRE", "AIG", "CIT", "NCC", "ABK", "MBI",
)
# Major liquid ETFs excluded from coarse dollar-volume pools so ETFs don't displace common stocks
COMMON_ETFS = frozenset({
    "SPY", "QQQ", "QQQQ", "IWM", "DIA", "VTI", "VOO", "IVV", "MDY", "IJH", "IJR",
    "XLF", "XLE", "XLK", "XLI", "XLV", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC",
    "EEM", "EFA", "FXI", "EWZ", "EWJ", "EWY", "EWT", "EWW", "EWC", "EWG", "EWU", "VEA", "VWO",
    "GLD", "SLV", "GDX", "GDXJ", "USO", "UNG", "DBC", "TLT", "IEF", "SHY", "AGG", "BND", "LQD", "HYG", "JNK", "TIP",
    "SDS", "SSO", "UPRO", "SPXU", "SPXL", "SPXS", "QID", "QLD", "TQQQ", "SQQQ",
    "SKF", "UYG", "FAZ", "FAS", "SRS", "URE", "DRV", "DRN", "TNA", "TZA", "UWM", "TWM",
    "DXD", "DDM", "SDOW", "UDOW", "DIG", "DUG", "ERX", "ERY", "NUGT", "DUST", "VXX", "UVXY", "SVXY",
    "VNQ", "IYR", "OIH", "SMH", "SOXL", "SOXS", "RTH", "BBH", "IBB", "XBI", "XRT", "XHB", "XOP", "XME", "KRE", "KBE",
    "ARKK", "JEPI", "SCHD",
})
# =========================================================


def xirr(flows: list[tuple[dt.date, float]]) -> float | None:
    """Money-weighted annual return matching research-comeback/comeback_engine.py."""
    if len(flows) < 2:
        return None
    flows = sorted(flows, key=lambda x: x[0])
    if not (any(v < 0 for _, v in flows) and any(v > 0 for _, v in flows)):
        return None
    t0 = flows[0][0]
    if flows[-1][0] <= t0:
        return None

    def npv(r: float) -> float:
        return sum(v / ((1.0 + r) ** ((d - t0).days / 365.0)) for d, v in flows)

    lo, hi = -0.999, 20.0
    if npv(lo) * npv(hi) > 0:
        return None
    for _ in range(120):
        mid = (lo + hi) / 2.0
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


class RollingStats:
    """Exact 252d high, 90d low, 5d/50d avg volume tracker for one symbol."""

    __slots__ = ("closes", "vols", "prev_sig")

    def __init__(self) -> None:
        self.closes: deque[float] = deque(maxlen=252)
        self.vols: deque[float] = deque(maxlen=50)
        self.prev_sig: bool = False

    def push(self, close: float, volume: float) -> None:
        if close > 0 and not math.isnan(close):
            v = 0.0 if (volume is None or math.isnan(volume) or volume < 0) else volume
            self.closes.append(close)
            self.vols.append(v)

    def ready(self) -> bool:
        return len(self.closes) >= 252 and len(self.vols) >= 50

    def evaluate_signal(self) -> tuple[bool, float]:
        """Return (new_buy_transition, drawdown_pct_today)."""
        if not self.ready():
            self.prev_sig = False
            return False, 0.0
        c = self.closes[-1]
        h252 = max(self.closes)
        if h252 <= 0:
            self.prev_sig = False
            return False, 0.0
        n_c = len(self.closes)
        lo90 = min(islice(self.closes, n_c - LOW_DAYS, n_c))
        v50 = sum(self.vols) / 50.0
        n_v = len(self.vols)
        v5 = sum(islice(self.vols, n_v - 5, n_v)) / 5.0
        if lo90 <= 0 or v50 <= 0:
            self.prev_sig = False
            return False, 0.0
        dd = (c / h252 - 1.0) * 100.0
        sig = (
            dd <= -STOCK_DD_PCT
            and c >= lo90 * (1.0 + ABOVE_LOW_PCT / 100.0)
            and (v5 / v50) >= VOL_RATIO
        )
        new_buy = sig and not self.prev_sig
        self.prev_sig = sig
        return new_buy, dd


class Lot:
    """One outside-funded $200 Comeback v2 trade with multi-horizon exit tracking."""

    def __init__(
        self,
        symbol,
        ticker: str,
        sig_date: dt.date,
        fill_date: dt.date,
        fill_open: float,
        sig_dd: float,
        bench_fill_open: float,
    ) -> None:
        self.symbol = symbol
        self.ticker = ticker
        self.sig_date = sig_date
        self.fill_date = fill_date
        self.fill_open = fill_open
        self.sig_dd = sig_dd
        self.shares = PER_TRADE / (BUY_COST_FACTOR * fill_open)
        self.bench_shares = PER_TRADE / (BUY_COST_FACTOR * bench_fill_open)
        self.last_price = fill_open
        self.last_date = fill_date
        self.missed_bars = 0
        self.delisted = False
        self.delist_date: dt.date | None = None
        self.delist_price: float | None = None
        self.horizons: dict[int, dict] = {
            h: dict(
                pending_sell=False,
                closed=False,
                exit_date=None,
                exit_val=None,
                bench_exit_val=None,
                bench_exit_px=None,
                sold=False,
                reason="OPEN",
            )
            for h in HORIZON_DAYS
        }

    def any_open(self) -> bool:
        return any(not st["closed"] for st in self.horizons.values())

    def close_horizon(
        self,
        h: int,
        exit_date: dt.date,
        exit_px: float,
        bench_exit_px: float,
        sold: bool,
        reason: str,
    ) -> None:
        st = self.horizons[h]
        if st["closed"]:
            return
        factor = SELL_COST_FACTOR if sold else 1.0
        st["closed"] = True
        st["pending_sell"] = False
        st["exit_date"] = exit_date
        st["exit_val"] = self.shares * exit_px * factor
        st["bench_exit_val"] = self.bench_shares * bench_exit_px * factor
        st["bench_exit_px"] = bench_exit_px
        st["sold"] = sold
        st["reason"] = reason

    def close_all_delisted(self, exit_date: dt.date, exit_px: float, bench_exit_px: float) -> None:
        self.delisted = True
        self.delist_date = exit_date
        self.delist_price = exit_px
        for h in HORIZON_DAYS:
            self.close_horizon(h, exit_date, exit_px, bench_exit_px, sold=True, reason="DELISTED")


class ComebackV2SurvivorshipFree(QCAlgorithm):
    """Exact Comeback v2 study on QuantConnect's survivorship-bias-free US Equities dataset."""

    def initialize(self) -> None:
        use_etf_universe = POOL in ("QQQ_ETF", "SPY_ETF", "QQQ_AND_SPY")
        self.is_coarse_pool = POOL in ("GFC_2008_COARSE", "US_TOP500_COARSE")
        self.is_nasdaq_pool = POOL in ("NASDAQ_TOP100", "NASDAQ_TOP100_ALL", "QQQ_ETF", "QQQ_AND_SPY")
        self.bench_ticker = "QQQ" if self.is_nasdaq_pool else "SPY"

        # Start 1 year early (or 2009-06-01 for ETF constituents) for 252d warm-up
        if POOL == "GFC_2008_COARSE":
            self.test_start = dt.date(2008, 1, 1)
            self.set_start_date(2007, 1, 2)
            self.set_end_date(2011, 12, 31)
        elif use_etf_universe:
            self.test_start = dt.date(2010, 1, 1)
            self.set_start_date(2009, 6, 1)
            self.set_end_date(END_DATE.year, END_DATE.month, END_DATE.day)
        else:
            self.test_start = dt.date(START_YEAR, 1, 1)
            self.set_start_date(max(1998, START_YEAR - 1), 1, 2)
            self.set_end_date(END_DATE.year, END_DATE.month, END_DATE.day)
        self.set_cash(100000)

        # Match Yahoo adjusted OHLCV; disable fill_forward so halted/delisted stocks never emit synthetic bars
        self.universe_settings.resolution = Resolution.DAILY
        self.universe_settings.data_normalization_mode = DataNormalizationMode.ADJUSTED
        self.universe_settings.fill_forward = False

        self.bench_symbol = self.add_equity(
            self.bench_ticker,
            Resolution.DAILY,
            fill_forward=False,
            data_normalization_mode=DataNormalizationMode.ADJUSTED,
        ).symbol
        # Cash index NDX starts Jan 1998 (covers pre-1999-03-10 QQQ warm-up)
        self.gate_index_symbol = (
            self.add_index("NDX", Resolution.DAILY, fill_forward=False).symbol
            if self.is_nasdaq_pool
            else None
        )

        # Universe tracking
        self.pool_symbols: set = set()
        self.pool_year: int | None = None
        self.pool_sizes_by_year: dict[int, int] = {}
        self._last_selected: set = set()
        # 2008 Financials coarse audit: ticker -> (yr, has_fundamental_data, dollar_volume, price, in_top500)
        self._audit_2008_seen: dict[str, tuple[int, bool, float, float, bool]] = {}
        # Intersection-pool tracking (QQQ_AND_SPY)
        self._qqq_etf_symbols: set = set()
        self._qqq_etf_year: int | None = None
        self._spy_etf_symbols: set = set()
        self._spy_etf_year: int | None = None
        self._spy_empty_sent: bool = False

        if POOL == "QQQ_ETF":
            self.add_universe(self.universe.etf("QQQ", self.universe_settings, self.select_etf))
        elif POOL == "SPY_ETF":
            self.add_universe(self.universe.etf("SPY", self.universe_settings, self.select_etf))
        elif POOL == "QQQ_AND_SPY":
            # Subscribe to QQQ holdings (~100 stocks) and use SPY constituents purely as a membership filter
            self.add_universe(self.universe.etf("QQQ", self.universe_settings, self.select_etf_qqq))
            self.add_universe(self.universe.etf("SPY", self.universe_settings, self.select_etf_spy))
        else:
            self.add_universe(self.select_fundamental)

        # Strategy state
        self.stats: dict = {}  # Symbol -> RollingStats
        self._last_sym_bar_date: dict = {}  # Symbol -> dt.date (prevents duplicate pushes)
        self._last_gate_date: dt.date | None = None
        self._last_market_date: dt.date | None = None
        self._seeded_index: bool = False
        self.bench_closes: deque[float] = deque(maxlen=252)
        self.gate_idx_closes: deque[float] = deque(maxlen=252)
        self.days_since_idx_dd15: int = 10**9
        self.bench_last_px: float | None = None

        self.pending_buys: dict = {}  # Symbol -> (sig_date, sig_dd, ticker)
        self.last_fill_by_symbol: dict = {}  # Symbol -> dt.date
        self.lots: list[Lot] = []
        self.open_lots_by_symbol: dict = defaultdict(list)

        # Open-position tracking (18m default)
        self.max_open_18m: tuple[int, dt.date | None] = (0, None)
        self.worst_mtm_18m: tuple[float, int, dt.date | None] = (0.0, 0, None)
        self.active_days_18m = 0
        self.total_days = 0

    @staticmethod
    def _get_bar(slice_obj, sym):
        if sym is None or sym not in slice_obj.bars:
            return None
        bar = slice_obj.bars[sym]
        if bar is None or getattr(bar, "is_fill_forward", False):
            return None
        return bar

    @staticmethod
    def _exchange_id(f) -> str:
        sr = getattr(f, "security_reference", None)
        return getattr(sr, "exchange_id", "") if sr is not None else ""

    @staticmethod
    def _sector_code(f) -> int:
        ac = getattr(f, "asset_classification", None)
        return int(getattr(ac, "morningstar_sector_code", 0) or 0) if ac is not None else 0

    @staticmethod
    def _top_unique_companies(cands: list, limit: int) -> list:
        """Take top `limit` stocks by market cap, keeping at most one share class per company."""
        ordered = sorted(cands, key=lambda f: f.market_cap, reverse=True)
        out = []
        seen_cids = set()
        for f in ordered:
            cr = getattr(f, "company_reference", None)
            cid = getattr(cr, "company_id", None) if cr is not None else None
            if cid:
                if cid in seen_cids:
                    continue
                seen_cids.add(cid)
            out.append(f)
            if len(out) >= limit:
                break
        return out

    def _keep_open_symbols(self) -> set:
        return {sym for sym, ls in self.open_lots_by_symbol.items() if any(l.any_open() for l in ls)}

    def _finalize_selection(self, keep: set, base: set | None = None):
        desired = (self.pool_symbols if base is None else base) | keep
        if desired == self._last_selected:
            return Universe.UNCHANGED
        self._last_selected = set(desired)
        return list(desired)

    def _refresh_qqq_spy_intersection(self, yr: int) -> None:
        if self._qqq_etf_symbols and self._spy_etf_symbols:
            self.pool_symbols = self._qqq_etf_symbols & self._spy_etf_symbols
            self.pool_year = yr
            self.pool_sizes_by_year[yr] = len(self.pool_symbols)

    def select_etf_qqq(self, constituents):
        yr = self.time.year
        keep = self._keep_open_symbols()
        if self._qqq_etf_year != yr:
            syms = {c.symbol for c in constituents}
            if syms:
                self._qqq_etf_symbols = syms
                self._qqq_etf_year = yr
                self._refresh_qqq_spy_intersection(yr)
        return self._finalize_selection(keep, base=self._qqq_etf_symbols)

    def select_etf_spy(self, constituents):
        yr = self.time.year
        if self._spy_etf_year != yr:
            syms = {c.symbol for c in constituents}
            if syms:
                self._spy_etf_symbols = syms
                self._spy_etf_year = yr
                self._refresh_qqq_spy_intersection(yr)
        if self._spy_empty_sent:
            return Universe.UNCHANGED
        self._spy_empty_sent = True
        return []

    def select_etf(self, constituents):
        yr = self.time.year
        keep = self._keep_open_symbols()
        if self.pool_year == yr and self.pool_symbols:
            return self._finalize_selection(keep)
        syms = {c.symbol for c in constituents}
        if syms:
            self.pool_symbols = syms
            self.pool_year = yr
            self.pool_sizes_by_year[yr] = len(syms)
        return self._finalize_selection(keep)

    def select_fundamental(self, fundamental):
        """Refresh candidate pool once each January (Morningstar market-cap or AlgoSeek coarse dollar-volume)."""
        yr = self.time.year
        keep = self._keep_open_symbols()
        if self.pool_year == yr and self.pool_symbols:
            return self._finalize_selection(keep)

        if self.is_coarse_pool:
            # Zero Morningstar dependency: rank ALL AlgoSeek US equities (excl. known ETFs) by dollar volume
            coarse_valid = [
                f for f in fundamental
                if f.price > 0 and f.dollar_volume > 0 and f.symbol.value not in COMMON_ETFS
            ]
            if not coarse_valid:
                return self._finalize_selection(keep)
            selected = sorted(coarse_valid, key=lambda f: f.dollar_volume, reverse=True)[:500]
            top500_syms = {f.symbol for f in selected}
            sel_syms = set(top500_syms)
            # Audit named 2008 financial casualties (force-include only in GFC_2008_COARSE so US_TOP500_COARSE stays unbiased)
            if yr in (2007, 2008):
                audit_set = set(GFC_2008_AUDIT_TICKERS)
                for f in coarse_valid:
                    tk = f.symbol.value
                    if tk in audit_set:
                        in_top500 = f.symbol in top500_syms
                        if yr == 2008 or tk not in self._audit_2008_seen:
                            self._audit_2008_seen[tk] = (
                                yr,
                                bool(f.has_fundamental_data),
                                float(f.dollar_volume),
                                float(f.price),
                                in_top500,
                            )
                        if POOL == "GFC_2008_COARSE":
                            sel_syms.add(f.symbol)
            self.pool_symbols = sel_syms
            self.pool_year = yr
            self.pool_sizes_by_year[yr] = len(self.pool_symbols)
            return self._finalize_selection(keep)

        valid = [f for f in fundamental if f.has_fundamental_data and f.market_cap > 0 and f.price > 0]
        if not valid:
            return self._finalize_selection(keep)

        if POOL == "NASDAQ_TOP100":
            cands = [
                f for f in valid
                if self._exchange_id(f) in ("NAS", "NAQ")
                and self._sector_code(f) != FINANCIAL_SERVICES_SECTOR
            ]
            selected = self._top_unique_companies(cands, 100)
        elif POOL == "NASDAQ_TOP100_ALL":
            cands = [f for f in valid if self._exchange_id(f) in ("NAS", "NAQ")]
            selected = self._top_unique_companies(cands, 100)
        elif POOL == "US_TOP500_NON_NASDAQ":
            top500 = self._top_unique_companies(valid, 500)
            selected = [f for f in top500 if self._exchange_id(f) not in ("NAS", "NAQ")]
        elif POOL == "US_TOP500_ALL":
            selected = self._top_unique_companies(valid, 500)
        else:
            raise ValueError(f"Unknown POOL: {POOL}")

        self.pool_symbols = {f.symbol for f in selected}
        self.pool_year = yr
        self.pool_sizes_by_year[yr] = len(self.pool_symbols)
        return self._finalize_selection(keep)

    def on_securities_changed(self, changes) -> None:
        """Seed 252d rolling history for newly added pool stocks; drop stats on removal."""
        for sec in changes.removed_securities:
            sym = sec.symbol
            if sym != self.bench_symbol and sym != self.gate_index_symbol:
                self.stats.pop(sym, None)
                self._last_sym_bar_date.pop(sym, None)

        new_syms = [
            sec.symbol for sec in changes.added_securities
            if sec.symbol != self.bench_symbol and sec.symbol != self.gate_index_symbol
        ]
        if not new_syms:
            return
        for s in new_syms:
            self.stats[s] = RollingStats()

        # Batch history in chunks of 100 to stay fast and low-memory on B-MICRO nodes
        for i in range(0, len(new_syms), 100):
            batch = new_syms[i:i + 100]
            hist = self.history(batch, 260, Resolution.DAILY)
            if hist is None or hist.empty:
                continue
            if getattr(hist.index, "nlevels", 1) < 2:
                if len(batch) == 1 and "close" in hist.columns and "volume" in hist.columns:
                    self._seed_symbol_history(batch[0], hist)
                continue
            lvl0 = set(hist.index.get_level_values(0).unique())
            for sym in batch:
                key = None
                if sym in lvl0:
                    key = sym
                elif str(sym.id) in lvl0:
                    key = str(sym.id)
                elif str(sym) in lvl0:
                    key = str(sym)
                if key is None:
                    continue
                sub = hist.loc[key]
                if "close" not in sub.columns or "volume" not in sub.columns:
                    continue
                self._seed_symbol_history(sym, sub)

    def _seed_symbol_history(self, sym, sub) -> None:
        rs = self.stats[sym]
        closes = sub["close"].tolist()
        vols = sub["volume"].tolist()
        for c, v in zip(closes, vols):
            rs.push(float(c), float(v))
        # Initialize prev_sig from the prior trading day so Jan 2 buys require a fresh False -> True transition
        if rs.ready():
            rs.evaluate_signal()
        if len(sub.index) > 0:
            last_ts = sub.index[-1]
            if hasattr(last_ts, "date"):
                self._last_sym_bar_date[sym] = last_ts.date()

    def _seed_index_history(self) -> None:
        """Seed 252d close history for benchmark (and NDX if Nasdaq) so crash gate is warm from day 1."""
        self._seeded_index = True
        for sym, target in ((self.bench_symbol, self.bench_closes), (self.gate_index_symbol, self.gate_idx_closes)):
            if sym is None:
                continue
            hist = self.history(sym, 260, Resolution.DAILY)
            if hist is None or hist.empty or "close" not in hist.columns:
                continue
            for c in hist["close"].tolist():
                cf = float(c)
                if cf > 0 and not math.isnan(cf):
                    target.append(cf)
            if sym == self.bench_symbol and target:
                self.bench_last_px = target[-1]

    def _update_index_gate(self, today: dt.date, b_bar, idx_bar) -> None:
        """Track QQQ/SPY (splicing NDX before QQQ has 252 bars) for the -15% in 90d crash gate."""
        if self._last_gate_date == today:
            return
        got_idx = idx_bar is not None and idx_bar.close > 0
        got_bench = b_bar is not None and b_bar.close > 0
        if not got_idx and not got_bench:
            return
        self._last_gate_date = today

        if got_idx:
            self.gate_idx_closes.append(float(idx_bar.close))
        if got_bench:
            self.bench_closes.append(float(b_bar.close))
            self.bench_last_px = float(b_bar.close)

        # Use QQQ/SPY once it has 252 bars; fall back to NDX during 1999–early 2000 warm-up
        if len(self.bench_closes) >= 252:
            if not got_bench:
                return
            ref = self.bench_closes
        else:
            if not got_idx:
                return
            ref = self.gate_idx_closes

        if len(ref) >= 252:
            c = ref[-1]
            h252 = max(ref)
            if h252 > 0 and ((c / h252 - 1.0) * 100.0) <= -INDEX_DD_PCT:
                self.days_since_idx_dd15 = 0
            else:
                self.days_since_idx_dd15 += 1
        else:
            self.days_since_idx_dd15 += 1

    def on_data(self, slice) -> None:
        if not self._seeded_index:
            self._seed_index_history()
        today = self.time.date()
        b_bar = self._get_bar(slice, self.bench_symbol)
        idx_bar = self._get_bar(slice, self.gate_index_symbol)

        # 0. Handle delisting events immediately (may arrive on midnight auxiliary slices without TradeBars)
        delisted_today = set()
        if len(slice.delistings) > 0:
            bench_px_dl = float(b_bar.close) if (b_bar is not None and b_bar.close > 0) else self.bench_last_px
            for sym, dl in slice.delistings.items():
                delisted_today.add(sym)
                if dl.type == DelistingType.DELISTED and sym in self.open_lots_by_symbol:
                    exit_px = float(dl.price) if (dl.price is not None and dl.price > 0) else None
                    if bench_px_dl is not None and bench_px_dl > 0:
                        for lot in self.open_lots_by_symbol[sym]:
                            if lot.any_open():
                                px = exit_px if exit_px is not None else lot.last_price
                                lot.close_all_delisted(today, px, bench_px_dl)

        # Update index crash gate & rolling symbol stats for any real TradeBars in this slice
        self._update_index_gate(today, b_bar, idx_bar)

        has_market_bar = b_bar is not None and b_bar.open > 0 and b_bar.close > 0
        if not has_market_bar:
            # During 1999 warm-up before QQQ starts, still push equity bars into RollingStats
            for sym, bar in slice.bars.items():
                if sym == self.bench_symbol or sym == self.gate_index_symbol:
                    continue
                if bar is None or getattr(bar, "is_fill_forward", False):
                    continue
                if self._last_sym_bar_date.get(sym) == today:
                    continue
                rs = self.stats.get(sym)
                if rs is not None:
                    rs.push(float(bar.close), float(bar.volume))
                    self._last_sym_bar_date[sym] = today
            return

        if self._last_market_date == today:
            return
        self._last_market_date = today

        bench_open = float(b_bar.open)
        bench_close = float(b_bar.close)

        # 1. Execute pending sells & buys at TODAY's adjusted open (queued on prior day's close)
        for sym, lots in list(self.open_lots_by_symbol.items()):
            bar = self._get_bar(slice, sym)
            if bar is None or bar.open <= 0:
                continue
            px_open = float(bar.open)
            for lot in lots:
                for h, st in lot.horizons.items():
                    if st["pending_sell"] and not st["closed"]:
                        lot.close_horizon(h, today, px_open, bench_open, sold=True, reason=f"TIME_{h}D")

        if self.pending_buys:
            for sym, (sig_date, sig_dd, ticker) in self.pending_buys.items():
                if sym in delisted_today:
                    continue
                bar = self._get_bar(slice, sym)
                if bar is None or bar.open <= 0:
                    continue
                last_fd = self.last_fill_by_symbol.get(sym)
                if last_fd is not None and (today - last_fd).days < COOLDOWN_CAL_DAYS:
                    continue
                lot = Lot(sym, ticker, sig_date, today, float(bar.open), sig_dd, bench_open)
                self.lots.append(lot)
                self.open_lots_by_symbol[sym].append(lot)
                self.last_fill_by_symbol[sym] = today
            self.pending_buys = {}

        # 2. Push TODAY's close/volume into rolling stats
        for sym, bar in slice.bars.items():
            if sym == self.bench_symbol or sym == self.gate_index_symbol:
                continue
            if bar is None or getattr(bar, "is_fill_forward", False):
                continue
            if self._last_sym_bar_date.get(sym) == today:
                continue
            rs = self.stats.get(sym)
            if rs is not None:
                rs.push(float(bar.close), float(bar.volume))
                self._last_sym_bar_date[sym] = today

        # 3. Update open lots' mark-to-market & catch halted/vanished delistings without an explicit event
        open_18m_lots = []
        for sym, lots in list(self.open_lots_by_symbol.items()):
            bar = self._get_bar(slice, sym)
            for lot in lots:
                if not lot.any_open():
                    continue
                if bar is not None and bar.close > 0:
                    lot.last_price = float(bar.close)
                    lot.last_date = today
                    lot.missed_bars = 0
                else:
                    lot.missed_bars += 1
                    sec = self.securities[sym] if sym in self.securities else None
                    if lot.missed_bars >= 20 and (sec is None or sec.is_delisted or not sec.is_tradable):
                        lot.close_all_delisted(today, lot.last_price, bench_close)
                        continue
                held_days = (today - lot.fill_date).days
                for h, st in lot.horizons.items():
                    if not st["closed"] and not st["pending_sell"] and held_days >= h:
                        st["pending_sell"] = True
                if not lot.horizons[PRIMARY_EXIT_DAYS]["closed"]:
                    open_18m_lots.append(lot)

        # Track 18m open-position load & worst unrealized MTM drawdown
        if today >= self.test_start:
            self.total_days += 1
            n_open = len(open_18m_lots)
            if n_open > 0:
                self.active_days_18m += 1
            if n_open > self.max_open_18m[0]:
                self.max_open_18m = (n_open, today)
            if n_open >= 3:
                mtm = sum(l.shares * l.last_price for l in open_18m_lots) / (n_open * PER_TRADE) - 1.0
                if mtm < self.worst_mtm_18m[0]:
                    self.worst_mtm_18m = (mtm, n_open, today)

        # 4. Evaluate Comeback v2 buy signals on TODAY's close (only during test window)
        if today < self.test_start:
            return
        gate_open = self.days_since_idx_dd15 <= INDEX_WINDOW_DAYS

        for sym in self.pool_symbols:
            if sym in delisted_today:
                continue
            bar = self._get_bar(slice, sym)
            if bar is None:
                continue
            rs = self.stats.get(sym)
            if rs is None:
                continue
            new_buy, sig_dd = rs.evaluate_signal()
            if not new_buy or not gate_open:
                continue
            last_fd = self.last_fill_by_symbol.get(sym)
            if last_fd is not None and (today - last_fd).days < COOLDOWN_CAL_DAYS:
                continue
            self.pending_buys[sym] = (today, sig_dd, sym.value)

    def _summarize_window(
        self,
        label: str,
        lots: list[Lot],
        horizon: int,
        zero_distressed_delistings: bool = False,
    ) -> str:
        if not lots:
            return f"| {label} | 0 | – | – | – | – |"
        sf, bf, rets, brets = [], [], [], []
        n_delist = 0
        n_distressed_delist = 0
        for lot in lots:
            st = lot.horizons[horizon]
            ev = st["exit_val"]
            bv = st["bench_exit_val"]
            ed = st["exit_date"]
            if st["reason"] == "DELISTED":
                n_delist += 1
                raw_ret = ev / PER_TRADE - 1.0
                if raw_ret <= -0.70:
                    n_distressed_delist += 1
                    if zero_distressed_delistings:
                        ev = 0.0
            sf.append((lot.fill_date, -PER_TRADE))
            sf.append((ed, ev))
            bf.append((lot.fill_date, -PER_TRADE))
            bf.append((ed, bv))
            rets.append(ev / PER_TRADE - 1.0)
            brets.append(bv / PER_TRADE - 1.0)

        irr = xirr(sf)
        birr = xirr(bf)
        irr_s = f"{irr*100:.1f}%" if irr is not None else "–"
        birr_s = f"{birr*100:.1f}%" if birr is not None else "–"
        edge_s = f"{(irr - birr)*100:+.1f}" if (irr is not None and birr is not None) else "–"
        win = sum(1 for r in rets if r > 0) / len(rets) * 100
        beat = sum(1 for r, b in zip(rets, brets) if r > b) / len(rets) * 100
        return (
            f"| {label} | {len(lots)} ({n_delist} delist / {n_distressed_delist} ≤-70%) | "
            f"{statistics.mean(rets)*100:+.1f}% / {statistics.median(rets)*100:+.1f}% | "
            f"{statistics.mean(brets)*100:+.1f}% | "
            f"{win:.0f}% / {beat:.0f}% | "
            f"{irr_s} vs {birr_s} ({edge_s}) |"
        )

    def _summarize_rotate(
        self,
        label: str,
        lots: list[Lot],
        horizon: int,
        end_date: dt.date,
        bench_end: float,
        zero_distressed_delistings: bool = False,
    ) -> str:
        """Compute Rotate -> Bench compounding IRR and end value (pre-tax & after 20% tax) matching exits_test.py."""
        if not lots:
            return f"| {label} | 0 | – | – | – | – |"
        deposits = [(lot.fill_date, -PER_TRADE) for lot in lots]
        rot_end_val = 0.0
        rot_tax_end_val = 0.0
        b_hold_end_val = 0.0

        for lot in lots:
            st = lot.horizons[horizon]
            ev = st["exit_val"]
            if (
                zero_distressed_delistings
                and st["reason"] == "DELISTED"
                and (ev / PER_TRADE - 1.0) <= -0.70
            ):
                ev = 0.0
            b_hold_end_val += lot.bench_shares * bench_end
            if st["sold"] and st["bench_exit_px"] and st["bench_exit_px"] > 0:
                bp1 = st["bench_exit_px"]
                rot_end_val += (ev / (BUY_COST_FACTOR * bp1)) * bench_end
                gain = max(0.0, ev - PER_TRADE)
                net_after_tax = ev - TAX_RATE * gain
                rot_tax_end_val += (net_after_tax / (BUY_COST_FACTOR * bp1)) * bench_end
            else:
                rot_end_val += ev
                rot_tax_end_val += ev

        rot_irr = xirr(deposits + [(end_date, rot_end_val)])
        tax_irr = xirr(deposits + [(end_date, rot_tax_end_val)])
        bh_irr = xirr(deposits + [(end_date, b_hold_end_val)])

        def fmt_irr(v: float | None) -> str:
            return f"{v*100:.1f}%" if v is not None else "–"

        edge_pre = f"{(rot_irr - bh_irr)*100:+.1f}" if (rot_irr is not None and bh_irr is not None) else "–"
        edge_tax = f"{(tax_irr - bh_irr)*100:+.1f}" if (tax_irr is not None and bh_irr is not None) else "–"
        return (
            f"| {label} | {len(lots)} | "
            f"{fmt_irr(rot_irr)} (${rot_end_val:,.0f}) | "
            f"{fmt_irr(tax_irr)} (${rot_tax_end_val:,.0f}) | "
            f"{fmt_irr(bh_irr)} (${b_hold_end_val:,.0f}) | "
            f"{edge_pre} / {edge_tax} |"
        )

    def on_end_of_algorithm(self) -> None:
        end_date = self.time.date()
        bench_end = self.bench_last_px or 1.0
        for lot in self.lots:
            for h in HORIZON_DAYS:
                if not lot.horizons[h]["closed"]:
                    lot.close_horizon(h, end_date, lot.last_price, bench_end, sold=False, reason="END")

        lines = [
            "",
            f"================ COMEBACK V2 SURVIVORSHIP-FREE ({POOL} vs {self.bench_ticker}) ================",
            "Pool sizes by Jan 1: " + ", ".join(f"{y}:{n}" for y, n in sorted(self.pool_sizes_by_year.items())),
            f"Total buys: {len(self.lots)} | 18m active days: {self.active_days_18m}/{self.total_days} "
            f"({(self.active_days_18m/max(1,self.total_days))*100:.0f}%) | "
            f"Peak 18m open: {self.max_open_18m[0]} lots (${self.max_open_18m[0]*PER_TRADE:,.0f} on {self.max_open_18m[1]}) | "
            f"Worst open MTM: {self.worst_mtm_18m[0]*100:.1f}% ({self.worst_mtm_18m[1]} lots on {self.worst_mtm_18m[2]})",
            "",
            "--- 1. Key Windows (18m default exit, actual AlgoSeek delistings + conservative $0 floor for <=-70% delistings) ---",
            "| Window | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |",
            "|---|---|---|---|---|---|",
        ]

        lots_gfc = [l for l in self.lots if l.fill_date.year in (2008, 2009)]
        windows = [
            ("2000–02 Dot-Com", [l for l in self.lots if 2000 <= l.fill_date.year <= 2002]),
            ("  — 2000 entries", [l for l in self.lots if l.fill_date.year == 2000]),
            ("  — 2001 entries", [l for l in self.lots if l.fill_date.year == 2001]),
            ("  — 2002 entries", [l for l in self.lots if l.fill_date.year == 2002]),
            ("2007–26 (20y baseline window)", [l for l in self.lots if l.fill_date.year >= 2007]),
            ("2007–26 ($0 floor on <=-70% delist)", [l for l in self.lots if l.fill_date.year >= 2007]),
            ("2008–09 GFC only", lots_gfc),
            ("2008–09 GFC ($0 floor on <=-70% delist)", lots_gfc),
            ("2020–26 Recent crashes", [l for l in self.lots if l.fill_date.year >= 2020]),
            ("Full run (all years)", self.lots),
            ("Full run ($0 floor on <=-70% delist)", self.lots),
        ]
        for wlbl, wlots in windows:
            z = "$0 floor" in wlbl
            lines.append(self._summarize_window(wlbl, wlots, PRIMARY_EXIT_DAYS, zero_distressed_delistings=z))

        lines += [
            "",
            "--- 2. Exit Horizon Comparison (2007–26 and 2000–02) ---",
            "| Cohort & Exit | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |",
            "|---|---|---|---|---|---|",
        ]
        lots_07 = [l for l in self.lots if l.fill_date.year >= 2007]
        lots_00 = [l for l in self.lots if 2000 <= l.fill_date.year <= 2002]
        for h, hlbl in ((365, "12m"), (548, "18m"), (730, "24m"), (1095, "36m")):
            lines.append(self._summarize_window(f"2007–26 @ {hlbl}", lots_07, h))
        for h, hlbl in ((365, "12m"), (548, "18m"), (730, "24m"), (1095, "36m")):
            lines.append(self._summarize_window(f"2000–02 @ {hlbl}", lots_00, h))

        by_yr = defaultdict(list)
        for lot in self.lots:
            by_yr[lot.fill_date.year].append(lot)
        lines += [
            "",
            "--- 3. By Entry Year (18m exit) ---",
            "| Year | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |",
            "|---|---|---|---|---|---|",
        ]
        for yr in sorted(by_yr):
            lines.append(self._summarize_window(str(yr), by_yr[yr], PRIMARY_EXIT_DAYS))

        delisted_18m = [l for l in self.lots if l.horizons[PRIMARY_EXIT_DAYS]["reason"] == "DELISTED"]
        lines += [
            "",
            f"--- 4. Trades Delisted Before 18m Exit ({len(delisted_18m)} of {len(self.lots)} buys) ---",
        ]
        for l in delisted_18m[:MAX_DELISTED_LOG_ROWS]:
            st = l.horizons[PRIMARY_EXIT_DAYS]
            r = (st["exit_val"] / PER_TRADE - 1.0) * 100
            br = (st["bench_exit_val"] / PER_TRADE - 1.0) * 100
            lines.append(
                f"  {l.fill_date} -> {st['exit_date']}  {l.ticker:6s}  DD={l.sig_dd:5.1f}%  "
                f"ret={r:+6.1f}%  {self.bench_ticker}={br:+6.1f}%"
            )
        if len(delisted_18m) > MAX_DELISTED_LOG_ROWS:
            lines.append(f"  ... (+{len(delisted_18m) - MAX_DELISTED_LOG_ROWS} more delisted trades)")

        lines += [
            "",
            f"--- 5. Rotate -> {self.bench_ticker} Compounding (Pre-Tax & After 20% Tax, Held to {end_date}) ---",
            f"| Exit | Buys | Rotate pre-tax IRR (end $) | Rotate after-20% tax IRR (end $) | {self.bench_ticker} held-to-end IRR (end $) | Edge pre / tax |",
            "|---|---|---|---|---|---|",
        ]
        for h, hlbl in ((365, "12m"), (548, "18m"), (730, "24m"), (1095, "36m")):
            lines.append(self._summarize_rotate(f"Full run @ {hlbl}", self.lots, h, end_date, bench_end))
            if h == PRIMARY_EXIT_DAYS:
                lines.append(
                    self._summarize_rotate(
                        f"Full run @ {hlbl} ($0 floor)", self.lots, h, end_date, bench_end, zero_distressed_delistings=True
                    )
                )
        if lots_07 and len(lots_07) != len(self.lots):
            lines.append(self._summarize_rotate("2007–26 @ 18m", lots_07, PRIMARY_EXIT_DAYS, end_date, bench_end))
            lines.append(
                self._summarize_rotate(
                    "2007–26 @ 18m ($0 floor)", lots_07, PRIMARY_EXIT_DAYS, end_date, bench_end, zero_distressed_delistings=True
                )
            )
        if POOL == "GFC_2008_COARSE" and lots_gfc and len(lots_gfc) != len(self.lots):
            lines.append(self._summarize_rotate("2008–09 GFC @ 18m", lots_gfc, PRIMARY_EXIT_DAYS, end_date, bench_end))
            lines.append(
                self._summarize_rotate(
                    "2008–09 GFC @ 18m ($0 floor)", lots_gfc, PRIMARY_EXIT_DAYS, end_date, bench_end, zero_distressed_delistings=True
                )
            )

        if self.is_coarse_pool:
            lots_by_tk = defaultdict(list)
            for l in self.lots:
                if l.fill_date.year in (2008, 2009):
                    lots_by_tk[l.ticker].append(l)
            lines += [
                "",
                "--- 6. 2008 Financials & Distressed Coarse Audit (Zero Morningstar Filter) ---",
                f"| Ticker | Coarse seen (yr) | Has Morningstar fund? | 2008–09 buys (18m outcomes vs {self.bench_ticker}) |",
                "|---|---|---|---|",
            ]
            for tk in GFC_2008_AUDIT_TICKERS:
                info = self._audit_2008_seen.get(tk)
                if info:
                    tag = "top500" if info[4] else ("force-added" if POOL == "GFC_2008_COARSE" else "outside top500")
                    seen_s = f"Yes ({info[0]}, ${info[2]/1e6:.0f}M/d, {tag})"
                else:
                    seen_s = "No"
                fund_s = ("Yes" if info[1] else "NO (missed by Morningstar!)") if info else "–"
                tk_lots = lots_by_tk.get(tk, [])
                if not tk_lots:
                    buy_s = "0 buys"
                else:
                    parts = []
                    for l in tk_lots:
                        st = l.horizons[PRIMARY_EXIT_DAYS]
                        r = (st["exit_val"] / PER_TRADE - 1.0) * 100
                        br = (st["bench_exit_val"] / PER_TRADE - 1.0) * 100
                        parts.append(f"{l.fill_date}->{st['exit_date']} {st['reason']} {r:+.1f}% (bench {br:+.1f}%)")
                    buy_s = "; ".join(parts)
                lines.append(f"| {tk} | {seen_s} | {fund_s} | {buy_s} |")

        # Log in chunks on line boundaries so QuantConnect never splits a table row mid-line
        buf: list[str] = []
        buf_len = 0
        for line in lines:
            if buf and buf_len + len(line) + 1 > 3500:
                self.log("\n".join(buf))
                buf, buf_len = [], 0
            buf.append(line)
            buf_len += len(line) + 1
        if buf:
            self.log("\n".join(buf))
