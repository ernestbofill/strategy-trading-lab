"""STL2's money model on QuantConnect: Trend and Comeback v2 on one budget, on survivorship-free data.

The QuantConnect version of research/stl2/combined.py (same rules, same names): paste this file into a new Python project
on QuantConnect Cloud (Create Project, main.py) and run a backtest. The results are printed in the log at the end, one
block per variant. It places no orders: it reads QuantConnect's prices, delistings and Morningstar sectors, and keeps its
own books for every variant at once, so a run covers all of them.

Why QuantConnect: Yahoo has no prices for the delisted members (Lehman, Washington Mutual, SVB...), so the local test
flatters Comeback in 2008-09. Here a lot in a stock that is delisted is closed at the delisting price.

Settings below. POOL:
  - "US_TOP500_COARSE" (default, from 2007): the 500 US stocks with the highest dollar volume (no ETFs), drawn again each
    quarter, including stocks with no Morningstar data (most 2008 failures). The research's GFC_2008_COARSE, made rolling.
  - "SPY_ETF" (from 2010): SPY's real holdings, drawn again each quarter. QuantConnect's ETF holdings start in 2009.
DAX: "CFD" (default) reads Oanda's DE30EUR CFD in EUR and converts with EURUSD; "EWG" uses the iShares MSCI Germany ETF
(USD) instead, if the CFD data isn't available on the account.

Rules (stl2 docs/stl2-plan.md draft 7, docs/trend.spec.md, docs/comeback.spec.md), as in combined.py:
  - 5,000 on the first day, 600 on the first trading day of each later month, a 1,000 reserve, cash at 3% a year.
  - Trend: SPY 45% and the DAX 30% on the trend rules (SMA 200, buy above +3% up to +20%, sell below -3%), QQQ 25% always
    in. Weights on invested amounts; Trend's capital = its invested amounts + cash - reserve. Trades at the close.
  - Comeback v2: SPY 15% below its 252-day high in the last 90 days; the stock 60% below its 252-day high, 10% above its
    90-day low, 5-day volume 1.2x the 50-day; a fresh signal buys at the next open; one lot per stock; 30% sector cap
    (min 3 lots), same-day signals by 50-day dollar volume; each lot sold at the next open after 730 days.
  - SHORT "sell+add": sell Trend first (as "sell"), an extra deposit for what is still short.
  - Trade size: a fixed amount, or `trade_pct` of the account's value at the last close with `trade` as the minimum;
    TRADE from cash; when the cash can't cover it, TRADE_SHORT, the shortfall paid by an extra deposit
    (SHORT "add"). Other SHORT values: "sell" (sell Trend's SPY or DAX sleeve furthest above its weight, at the open, then
    borrow), "borrow", "skip".
  - Two references: SPY alone and the three funds at their weights, both always in (every deposit bought that day, never
    sold), with no reserve and the same costs. Before tax, like everything here.
  - Costs: funds 0.06% (SPY), 0.12% (DAX), 0.08% (QQQ) a trade and their TER; stocks $1 plus 0.1% a trade. No tax.
"""
from AlgorithmImports import *
from collections import defaultdict, deque
from itertools import islice
import datetime as dt
import math

POOL = "US_TOP500_COARSE"  # or "SPY_ETF"
DAX = "CFD"  # or "EWG"
COMPACT = True  # one log line per variant: a free QuantConnect account logs at most 10KB a backtest and 10KB a day
START = dt.date(2007, 1, 1)  # SPY_ETF: 2010
END = dt.date(2026, 12, 11)

INITIAL, MONTHLY, RESERVE, RATE = 5000.0, 600.0, 1000.0, 3.0
SMA_DAYS, BUY_PCT, SELL_PCT, CHASE_PCT = 200, 3.0, 3.0, 20.0
SLEEVES = [  # name, weight, trend share, cost % a trade, TER % a year
    ("SPY", 0.45, 1.0, 0.06, 0.07),
    ("DAX", 0.30, 1.0, 0.12, 0.10),
    ("QQQ", 0.25, 0.0, 0.08, 0.20),
]
MIN_TREND, MIN_CB = 10.0, 50.0
IDX_DD, IDX_DAYS, CB_DD, LOW_DAYS, CB_LOW, VOL_RATIO, HOLD_DAYS = 15.0, 90, 60.0, 90, 10.0, 1.2, 730
SECTOR_PCT, SECTOR_MIN = 0.30, 3
STOCK_FEE, STOCK_SPREAD = 1.0, 0.1
# Spain's savings-income scale (base del ahorro, Ley 7/2024, from 2025; every year, in USD as if EUR). A year's realized
# gains (funds on average cost, lots on cost) and interest, net of losses carried 4 years, paid on the first trading day
# of July the next year; short of cash, as a Comeback buy. `tax=True` on a variant (Ernest, 2026-12-16).
TAX_SCALE = [(6000, 19.0), (50000, 21.0), (200000, 23.0), (300000, 27.0), (None, 30.0)]
TAX_MONTH, LOSS_YEARS = 7, 4


def spanish_tax(base):
    tax, lo = 0.0, 0.0
    for hi, rate in TAX_SCALE:
        if base <= lo:
            break
        top = base if hi is None else min(base, hi)
        tax += (top - lo) * rate / 100
        lo = hi if hi is not None else base
    return tax

# Each variant is one set of books: (name, settings). Settings not given take the defaults in Account.
VARIANTS = [  # Ernest, 2026-12-16: no cap (alerts at 30/50/70% instead, and a pause), 2% a trade, sell Trend then add;
    # after Spanish tax (tax=True)
    ("No cap, 2% (300-5,000), taxed", dict(trade=300.0, flat=(2.0, 100.0, 5000.0), cap=100.0, short="sell+add", tax=True)),
    ("No cap, 2% (300-1,000), taxed", dict(trade=300.0, flat=(2.0, 100.0, 1000.0), cap=100.0, short="sell+add", tax=True)),
    ("70% cap, 2% (300-5,000), taxed", dict(trade=300.0, flat=(2.0, 70.0, 5000.0), cap=100.0, short="sell+add", tax=True)),
    ("Trend alone, taxed", dict(comeback=False, tax=True)),
    ("No cap, 2% (300-5,000), before tax", dict(trade=300.0, flat=(2.0, 100.0, 5000.0), cap=100.0, short="sell+add")),
]

COMMON_ETFS = frozenset("SPY QQQ IWM DIA VTI VOO IVV MDY IJH IJR XLF XLE XLK XLI XLV XLY XLP XLU XLB XLRE XLC EEM EFA FXI EWZ "
                        "EWJ EWY EWT EWW EWC EWG EWU VEA VWO GLD SLV GDX GDXJ USO UNG DBC TLT IEF SHY AGG BND LQD HYG JNK TIP "
                        "SDS SSO UPRO SPXU SPXL SPXS QID QLD TQQQ SQQQ SKF UYG FAZ FAS SRS URE DRV DRN TNA TZA UWM TWM DXD DDM "
                        "SDOW UDOW DIG DUG ERX ERY NUGT DUST VXX UVXY SVXY VNQ IYR OIH SMH SOXL SOXS RTH BBH IBB XBI XRT XHB "
                        "XOP XME KRE KBE ARKK JEPI SCHD".split())
SEC_FALLBACK = {"LEH": 103, "BSC": 103, "WM": 103, "WAMU": 103, "WB": 103, "MER": 103, "CFC": 103, "FNM": 103, "FRE": 103,
                "CIT": 103, "ABK": 103, "SOV": 103, "AIG": 103, "NCC": 103, "MBI": 103, "SIVB": 103, "SBNY": 103,
                "FRC": 103, "GM": 102, "CC": 102, "NT": 311}


def xirr(flows):
    flows = sorted(flows, key=lambda x: x[0])
    if len(flows) < 2 or not (any(v < 0 for _, v in flows) and any(v > 0 for _, v in flows)):
        return None
    t0 = flows[0][0]
    npv = lambda r: sum(v / (1 + r) ** ((d - t0).days / 365.25) for d, v in flows)
    lo, hi = -0.99, 10.0
    if npv(lo) * npv(hi) > 0:
        return None
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if npv(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


def ladder_pct(share, start=3.5):
    """Ernest's sizing: the trade as a % of the account's invested amounts + cash, by Comeback's share (cost, D23):
    below 20%, `start` (2026-12-15: 3.5%), or from 2.5% rising to 3% at 20% (start=None, his revision the same day);
    3% down to 1% from 20% to 60%; 1% to 75%; no buy at 75% or more."""
    if share < 20:
        return 2.5 + 0.5 * share / 20 if start is None else start
    if share < 60:
        return 3.0 - 2.0 * (share - 20) / 40
    if share < 75:
        return 1.0
    return None


class Stats:
    """A stock's last 252 closes and 50 volumes; eval() is True on a fresh Comeback signal (the 4 checks turn true)."""
    __slots__ = ("closes", "vols", "dvs", "prev")

    def __init__(self):
        self.closes, self.vols, self.dvs, self.prev = deque(maxlen=252), deque(maxlen=50), deque(maxlen=50), False

    def push(self, c, v):
        if c > 0 and not math.isnan(c):
            v = 0.0 if (v is None or math.isnan(v) or v < 0) else v
            self.closes.append(c)
            self.vols.append(v)
            self.dvs.append(c * v)

    def dv50(self):
        return sum(self.dvs) / len(self.dvs) if self.dvs else 0.0

    def eval(self):
        if len(self.closes) < 252 or len(self.vols) < 50:
            self.prev = False
            return False
        c, h = self.closes[-1], max(self.closes)
        n, nv = len(self.closes), len(self.vols)
        lo = min(islice(self.closes, n - LOW_DAYS, n))
        v50, v5 = sum(self.vols) / 50.0, sum(islice(self.vols, nv - 5, nv)) / 5.0
        sig = h > 0 and lo > 0 and v50 > 0 and c <= h * (1 - CB_DD / 100) and c >= lo * (1 + CB_LOW / 100) and v5 / v50 >= VOL_RATIO
        fresh = sig and not self.prev
        self.prev = sig
        return fresh


class Account:
    """One variant's books, in USD."""

    def __init__(self, name, trade=250.0, trade_short=None, cap=70.0, short="sell", comeback=True, trend=True,
                 sleeves=None, reserve=RESERVE, trade_pct=None, taper=None, ladder=False, ladder_start=3.5, flat=None,
                 roll=None, tax=False):
        self.name, self.trade, self.trade_short, self.cap, self.short = name, trade, trade_short, cap, short
        self.trade_pct = trade_pct  # a share of the account's value at the last close, at least `trade`
        self.ladder, self.ladder_start = ladder, ladder_start  # Ernest's sizing (ladder_pct)
        self.flat = flat  # (pct, limit): pct of invested amounts + cash a trade; no buy at limit% or more
        self.roll = roll  # (days, %): the rolling cap, Comeback's buys in the last `days` at most % of invested + cash
        self.buys = []  # (day, cost) of every Comeback buy
        self.tax = tax
        self.gains, self.carry, self.taxed = defaultdict(float), [], set()  # realized gains + interest by year
        self.taper = taper  # (share %, floor): the size scaled down linearly as Comeback's share (cost) nears share%
        self.comeback, self.trend, self.reserve = comeback, trend, reserve
        self.sleeves = sleeves or SLEEVES
        self.cash, self.accrued = 0.0, 0.0
        self.units = {n: 0.0 for n, *_ in self.sleeves}
        self.inv = {n: 0.0 for n, *_ in self.sleeves}
        self.down_sold = {n: False for n, *_ in self.sleeves}
        self.lots, self.closed = [], []
        self.flows, self.trend_flows, self.cb_flows, self.cb_spy = [], [], [], []
        self.extra = defaultdict(float)
        self.share_year = defaultdict(float)  # Comeback's peak share (cost) by year
        self.st = defaultdict(float)
        self.values = []  # (day, value, deposit)
        self.spy_units = 0.0  # the baseline: every deposit into SPY that day

    def w(self, n):
        return next(x[1] for x in self.sleeves if x[0] == n)

    def pct(self, n):
        return next(x[2] for x in self.sleeves if x[0] == n)

    def cost(self, n):
        return next(x[3] for x in self.sleeves if x[0] == n)

    def trend_inv(self):
        return sum(self.inv.values())

    def cb_inv(self):
        return sum(l["cost"] for l in self.lots)

    def capital(self):
        return self.trend_inv() + self.cash - self.reserve

    def deposit(self, d, amount, spy_px):
        if self.accrued:
            self.cash += self.accrued
            self.st["interest $"] += self.accrued
            self.gains[d.year] += self.accrued
            self.accrued = 0.0
        self.cash += amount
        self.flows.append((d, -amount))
        self.st["deposited $"] += amount
        self.spy_units += amount / spy_px
        return amount

    def buy_fund(self, n, amount, d, px):
        self.units[n] += amount * (1 - self.cost(n) / 100) / px
        self.inv[n] += amount
        self.cash -= amount
        self.trend_flows.append((d, -amount))
        self.st["trend buys"] += 1

    def sell_fund(self, n, share, d, px, why="trend"):
        if self.units[n] <= 0 or share <= 0:
            return 0.0
        proceeds = self.units[n] * share * px * (1 - self.cost(n) / 100)
        self.gains[d.year] += proceeds - self.inv[n] * share
        self.units[n] *= 1 - share
        self.inv[n] *= 1 - share
        self.cash += proceeds
        self.trend_flows.append((d, proceeds))
        self.st["trend sales" if why == "trend" else "sales for cash"] += 1
        if why != "trend":
            self.st["sold for cash $"] += proceeds
        return proceeds

    def taxable(self, year, extra=0.0, keep=False):
        net = self.gains.get(year, 0.0) + extra
        carry = [list(c) for c in self.carry if year - c[0] <= LOSS_YEARS and c[1] > 0]
        if net < 0:
            carry.append([year, -net])
            net = 0.0
        for c in carry:
            if net <= 0:
                break
            use = min(c[1], net)
            c[1] -= use
            net -= use
        if not keep:
            self.carry = carry
        return net


class Stl2Combined(QCAlgorithm):
    def initialize(self):
        self.set_start_date(START.year - 1, 1, 2)  # a year of warm-up for the SMA 200 and the 252-day highs
        self.set_end_date(END.year, END.month, END.day)
        self.set_cash(100000)  # unused: no orders
        self.universe_settings.resolution = Resolution.DAILY
        self.universe_settings.data_normalization_mode = DataNormalizationMode.ADJUSTED
        self.universe_settings.fill_forward = False
        eq = lambda t: self.add_equity(t, Resolution.DAILY, fill_forward=False,
                                       data_normalization_mode=DataNormalizationMode.ADJUSTED).symbol
        self.spy, self.qqq = eq("SPY"), eq("QQQ")
        if DAX == "CFD":
            self.dax = self.add_cfd("DE30EUR", Resolution.DAILY, Market.OANDA).symbol
            self.fx = self.add_forex("EURUSD", Resolution.DAILY, Market.OANDA).symbol
        else:
            self.dax, self.fx = eq("EWG"), None
        self.fund_sym = {"SPY": self.spy, "QQQ": self.qqq, "DAX": self.dax}
        self.fund_closes = {n: deque(maxlen=SMA_DAYS) for n in self.fund_sym}
        self.fund_px = {n: {"open": None, "close": None, "day": None} for n in self.fund_sym}
        self.fx_rate = 1.0
        self.spy_252, self.gate_age = deque(maxlen=252), 10 ** 9
        if POOL == "SPY_ETF":
            self.add_universe(self.universe.etf("SPY", self.universe_settings, self.select_etf))
        else:
            self.add_universe(self.select_coarse)
        self.pool, self.pool_q, self.sectors = set(), None, {}
        self.stats, self.last_close, self.last_bar_day = {}, {}, {}
        self.pending = []  # (symbol, dv50) from yesterday's close
        self.accounts = [Account(n, **k) for n, k in VARIANTS]
        self.prev_day, self.seeded = None, False
        self.delisted = {}  # symbol: price, from the delisting events since the last trading day

    # ---------- the pool ----------
    def _quarter(self):
        return (self.time.year, (self.time.month - 1) // 3)

    def _keep(self):
        return {l["sym"] for a in self.accounts for l in a.lots}

    def select_etf(self, cs):
        if self.pool_q != self._quarter():
            syms = {c.symbol for c in cs}
            if syms:
                self.pool, self.pool_q = syms, self._quarter()
        return list(self.pool | self._keep())

    def select_coarse(self, fund):
        if self.pool_q != self._quarter():
            cs = [f for f in fund if f.price > 0 and f.dollar_volume > 0 and f.symbol.value not in COMMON_ETFS]
            if cs:
                for f in cs:
                    sc = self._ms_sector(f)
                    if sc:
                        self.sectors[f.symbol] = sc
                self.pool = {f.symbol for f in sorted(cs, key=lambda x: x.dollar_volume, reverse=True)[:500]}
                self.pool_q = self._quarter()
        return list(self.pool | self._keep())

    @staticmethod
    def _ms_sector(f):
        if not getattr(f, "has_fundamental_data", False):
            return 0
        ac = getattr(f, "asset_classification", None)
        return int(getattr(ac, "morningstar_sector_code", 0) or 0) if ac is not None else 0

    def sector(self, sym):
        sc = self.sectors.get(sym, 0)
        if not sc:
            try:
                sec = self.securities[sym] if sym in self.securities else None
                f = getattr(sec, "fundamentals", None) if sec is not None else None
                sc = self._ms_sector(f) if f is not None else 0
            except Exception:
                sc = 0
            sc = sc or SEC_FALLBACK.get(sym.value.upper(), 0)
            if sc:
                self.sectors[sym] = sc
        return sc or f"unknown:{sym.value}"

    def on_securities_changed(self, changes):
        new = [s.symbol for s in changes.added_securities if s.symbol not in self.fund_sym.values() and s.symbol != self.fx]
        for s in new:
            self.stats.setdefault(s, Stats())
        for i in range(0, len(new), 100):
            batch = new[i:i + 100]
            h = self.history(batch, 260, Resolution.DAILY)
            if h is None or h.empty or getattr(h.index, "nlevels", 1) < 2:
                continue
            keys = set(h.index.get_level_values(0).unique())
            for s in batch:
                k = s if s in keys else (str(s.id) if str(s.id) in keys else (str(s) if str(s) in keys else None))
                if k is None:
                    continue
                sub = h.loc[k]
                st = self.stats[s] = Stats()
                for c, v in zip(sub["close"].tolist(), sub["volume"].tolist()):
                    st.push(float(c), float(v))
                st.eval()
                if len(sub.index):
                    self.last_bar_day[s] = sub.index[-1].date()
                    self.last_close[s] = float(sub["close"].iloc[-1])

    # ---------- prices ----------
    def _seed(self):
        self.seeded = True
        for n, sym in self.fund_sym.items():
            h = self.history(sym, SMA_DAYS + 5, Resolution.DAILY)
            if h is not None and not h.empty:
                for c in h["close"].tolist()[:-1]:
                    self.fund_closes[n].append(float(c))
        h = self.history(self.spy, 260, Resolution.DAILY)
        if h is not None and not h.empty:
            for c in h["close"].tolist()[:-1]:
                self._gate(float(c))

    def _gate(self, c):
        self.spy_252.append(c)
        if len(self.spy_252) >= 252 and c <= max(self.spy_252) * (1 - IDX_DD / 100):
            self.gate_age = 0
        else:
            self.gate_age += 1

    def _fund_bar(self, data, n):
        b = data.bars[self.fund_sym[n]] if data.bars.contains_key(self.fund_sym[n]) else None
        if b is None and data.quote_bars.contains_key(self.fund_sym[n]):
            b = data.quote_bars[self.fund_sym[n]]
        if b is None or getattr(b, "is_fill_forward", False) or b.close <= 0:
            return
        d = b.end_time.date()
        p = self.fund_px[n]
        if p["day"] == d:
            return
        p.update(open=float(b.open), close=float(b.close), day=d)
        self.fund_closes[n].append(float(b.close))

    def usd(self, n, field="close"):
        px = self.fund_px[n][field]
        return px * self.fx_rate if (n == "DAX" and self.fx is not None) else px

    def zone(self, n):
        cl = self.fund_closes[n]
        if len(cl) < SMA_DAYS:
            return "none"
        c, m = cl[-1], sum(cl) / len(cl)
        if c < m * (1 - SELL_PCT / 100):
            return "down"
        if c > m * (1 + CHASE_PCT / 100):
            return "expensive"
        if c > m * (1 + BUY_PCT / 100):
            return "up"
        return "flat"

    # ---------- the day ----------
    def on_data(self, data):
        if not self.seeded:
            self._seed()
        for n in ("DAX",):
            self._fund_bar(data, n)
        for s, dl in data.delistings.items():
            if dl.type == DelistingType.DELISTED:
                self.delisted[s] = float(dl.price) if dl.price and dl.price > 0 else self.last_close.get(s, 0.0)
        if self.fx is not None and data.quote_bars.contains_key(self.fx):
            self.fx_rate = float(data.quote_bars[self.fx].close)
        if not data.bars.contains_key(self.spy):
            return
        spy = data.bars[self.spy]
        d = spy.end_time.date()
        if d == self.prev_day:
            return
        self._fund_bar(data, "SPY")
        self._fund_bar(data, "QQQ")
        self._gate(float(spy.close))
        # A lot whose stock was delisted (the event, or the security flagged delisted) is closed at the delisting price
        # or its last close. The events can come in a slice without SPY's bar, so they are kept until this point.
        for s, px in self.delisted.items():
            for a in self.accounts:
                for l in [l for l in a.lots if l["sym"] == s]:
                    self.sell_lot(a, l, d, px, delisted=True)
        self.delisted = {}
        for a in self.accounts:
            for l in list(a.lots):
                sec = self.securities[l["sym"]] if self.securities.contains_key(l["sym"]) else None
                if sec is not None and getattr(sec, "is_delisted", False):
                    self.sell_lot(a, l, d, self.last_close.get(l["sym"], 0.0), delisted=True)
        live = d >= START
        if live:
            for a in self.accounts:
                self.start_day(a, d)
                if a.comeback:
                    self.comeback_open(a, d, data)
                if a.trend:
                    self.trend_close(a, d)
        # signals at today's close, bought at the next open
        self.pending = []
        for s, b in data.bars.items():
            if s in self.fund_sym.values() or b is None or getattr(b, "is_fill_forward", False) or b.close <= 0:
                continue
            self.last_close[s] = float(b.close)
            st = self.stats.get(s)
            if st is None or self.last_bar_day.get(s) == b.end_time.date():
                continue
            self.last_bar_day[s] = b.end_time.date()
            st.push(float(b.close), float(b.volume))
            if st.eval() and live and self.gate_age <= IDX_DAYS and s in self.pool:
                self.pending.append((s, st.dv50()))
        if live:
            for a in self.accounts:
                a.st["signals"] += len(self.pending)
                self.end_day(a, d)
        self.prev_day = d

    def start_day(self, a, d):
        prev = self.prev_day if self.prev_day and self.prev_day >= START else None
        if prev:
            days = (d - prev).days
            if a.cash > 0:
                a.accrued += a.cash * ((1 + RATE / 100) ** (days / 365) - 1)
            for n, *_, ter in a.sleeves:
                a.units[n] *= (1 - ter / 100) ** (days / 365)
        dep = INITIAL if prev is None else (MONTHLY if d.month != prev.month else 0.0)
        a.today_dep = a.deposit(d, dep, self.usd("SPY")) if dep else 0.0
        y = d.year - 1
        if a.tax and d.month >= TAX_MONTH and y >= START.year and y not in a.taxed:
            a.taxed.add(y)
            tax = spanish_tax(a.taxable(y))
            if tax > 0 and a.cash < tax:
                short = tax - max(a.cash, 0.0)
                if a.short in ("sell", "sell+add"):
                    self.sell_for_cash(a, short, d)
                    short = tax - max(a.cash, 0.0)
                if a.short in ("add", "sell+add") and short > 0:
                    a.today_dep += a.deposit(d, short, self.usd("SPY"))
                    a.st["extra deposits $"] += short
                    a.extra[d.year] += short
            a.cash -= tax
            a.st["tax paid $"] += tax

    def sell_lot(self, a, l, d, px, delisted=False):
        proceeds = max(0.0, l["units"] * px * (1 - STOCK_SPREAD / 100) - STOCK_FEE)
        a.gains[d.year] += proceeds - l["cost"]
        a.cash += proceeds
        a.cb_flows.append((d, proceeds))
        a.cb_spy.append((d, l["spy"] * self.usd("SPY", "open")))
        a.lots.remove(l)
        a.closed.append(dict(l, sold=d, proceeds=proceeds, delisted=delisted))
        a.st["comeback delisted" if delisted else "comeback sales"] += 1

    def comeback_open(self, a, d, data):
        for l in [l for l in a.lots if self.prev_day and (self.prev_day - l["day"]).days >= HOLD_DAYS]:
            b = data.bars[l["sym"]] if data.bars.contains_key(l["sym"]) else None
            px = float(b.open) if b is not None and b.open > 0 else self.last_close.get(l["sym"], 0.0)
            self.sell_lot(a, l, d, px)
        held = {l["sym"] for l in a.lots}
        for sym, _ in sorted(self.pending, key=lambda x: -x[1]):
            b = data.bars[sym] if data.bars.contains_key(sym) else None
            if b is None or b.open <= 0 or sym in held:
                a.st["skipped: held or no price"] += 1
                continue
            sec = self.sector(sym)
            if sum(1 for l in a.lots if l["sector"] == sec) >= max(SECTOR_MIN, math.floor(SECTOR_PCT * (len(a.lots) + 1))):
                a.st["sector capped"] += 1
                continue
            amount = a.trade
            if a.flat:
                tot = a.trend_inv() + a.cb_inv() + a.cash
                if tot > 0 and 100 * a.cb_inv() / tot >= a.flat[1]:
                    a.st["capped (dropped)"] += 1
                    continue
                amount = max(a.trade, a.flat[0] / 100 * tot)
                if len(a.flat) > 2:
                    amount = min(amount, a.flat[2])
            elif a.ladder:
                tot = a.trend_inv() + a.cb_inv() + a.cash
                p_ = ladder_pct(100 * a.cb_inv() / tot if tot > 0 else 0.0, a.ladder_start)
                if p_ is None:
                    a.st["capped (dropped)"] += 1
                    continue
                amount = max(a.trade, p_ / 100 * tot)
            elif a.trade_pct:
                base = a.trade_pct / 100 * (a.values[-1][1] if a.values else 0.0)
                if a.taper:
                    tot = a.trend_inv() + a.cb_inv() + a.cash
                    base *= max(a.taper[1], 1 - (100 * a.cb_inv() / tot if tot > 0 else 0.0) / a.taper[0])
                amount = max(a.trade, base)
            if a.roll:  # a buy is cut to the rolling cap's room, dropped under `trade`
                tot = a.trend_inv() + a.cb_inv() + a.cash
                room = a.roll[1] / 100 * tot - sum(c for b_, c in a.buys if (d - b_).days < a.roll[0])
                if room < a.trade:
                    a.st["rolling capped (dropped)"] += 1
                    continue
                if room < amount:
                    amount = room
                    a.st["rolling capped (cut)"] += 1
            if a.short == "add" and a.trade_short and a.cash < amount:
                amount = a.trade_short
            if a.cap < 100:
                room = a.cap / 100 * (a.trend_inv() + a.cb_inv() + a.cash) - a.cb_inv()
                if room < MIN_CB:
                    a.st["capped (dropped)"] += 1
                    continue
                if room < amount:
                    amount = room
                    a.st["capped (cut)"] += 1
            if a.cash < amount:
                short = amount - max(a.cash, 0.0)
                if a.short == "skip":
                    a.st["skipped: no cash"] += 1
                    continue
                a.st["buys short of cash"] += 1
                if a.short == "sell+add":  # Sell Trend first, an extra deposit for what is still short.
                    self.sell_for_cash(a, short, d)
                    short = amount - max(a.cash, 0.0)
                if a.short in ("add", "sell+add") and short > 0:
                    a.today_dep += a.deposit(d, short, self.usd("SPY"))
                    a.st["extra deposits $"] += short
                    a.extra[d.year] += short
                elif a.short == "sell":
                    self.sell_for_cash(a, short, d)
            units = (amount - STOCK_FEE) * (1 - STOCK_SPREAD / 100) / float(b.open)
            a.cash -= amount
            a.lots.append(dict(sym=sym, sector=sec, units=units, cost=amount, day=d, spy=amount / self.usd("SPY", "open")))
            held.add(sym)
            a.cb_flows.append((d, -amount))
            a.cb_spy.append((d, -amount))
            a.st["comeback buys"] += 1
            a.st["comeback bought $"] += amount
            a.buys.append((d, amount))
            a.st[f"buys {d.year}"] += 1
        a.st["max open lots"] = max(a.st["max open lots"], len(a.lots))
        a.st["max comeback invested $"] = max(a.st["max comeback invested $"], a.cb_inv())

    def sell_for_cash(self, a, short, d):
        cap = a.capital()
        for n in sorted([n for n in a.units if a.pct(n) > 0 and a.units[n] > 0], key=lambda n: -(a.inv[n] - a.w(n) * cap)):
            if short <= 0:
                break
            px = self.usd(n, "open")
            val = a.units[n] * px
            sellable = max(0.0, val - (1 - a.pct(n)) * a.w(n) * max(cap, 0))
            if sellable >= MIN_TREND:
                short -= a.sell_fund(n, min(sellable, short / (1 - a.cost(n) / 100)) / val, d, px, why="cash")

    def trend_close(self, a, d):
        cap = a.capital()
        for n in a.units:
            if self.fund_px[n]["close"] is None:
                continue
            if self.zone(n) != "down":
                a.down_sold[n] = False
            elif not a.down_sold[n]:
                a.down_sold[n] = True
                floor = (1 - a.pct(n)) * a.w(n) * max(cap, 0)
                val = a.units[n] * self.usd(n)
                if a.pct(n) > 0 and val > floor:
                    a.sell_fund(n, 1.0 if a.pct(n) >= 1 else (val - floor) / val, d, self.usd(n))
        cap, avail = a.capital(), a.cash - a.reserve
        if avail <= 0:
            return
        wants = {}
        for n in a.units:
            if self.fund_px[n]["close"] is None:
                continue
            target = a.w(n) * cap
            goal = target if self.zone(n) == "up" else (1 - a.pct(n)) * target
            if goal - a.inv[n] > 0:
                wants[n] = goal - a.inv[n]
        need = sum(wants.values())
        f = min(1.0, avail / need) if need else 0
        for n, want in wants.items():
            if want * f >= MIN_TREND:
                a.buy_fund(n, want * f, d, self.usd(n))

    def value(self, a):
        return a.cash + sum(a.units[n] * self.usd(n) for n in a.units if self.fund_px[n]["close"]) + \
            sum(l["units"] * self.last_close.get(l["sym"], 0.0) for l in a.lots)

    def end_day(self, a, d):
        v = self.value(a)
        a.values.append((d, v, a.today_dep, a.spy_units * self.usd("SPY")))
        a.st["min cash $"] = min(a.st["min cash $"], a.cash)
        tot = a.trend_inv() + a.cb_inv() + a.cash
        if tot > 0:
            a.st["max comeback share %"] = max(a.st["max comeback share %"], 100 * a.cb_inv() / tot)
            a.share_year[d.year] = max(a.share_year[d.year], 100 * a.cb_inv() / tot)

    # ---------- the report ----------
    @staticmethod
    def risk(values, col):
        nav, peak, dd, years, prev = 1.0, 1.0, 0.0, {}, None
        for d, *row in values:
            v, dep = row[col], row[1]
            if prev and prev > 0:
                nav *= (v - dep) / prev
            prev = v
            peak, dd = max(peak, nav), min(dd, nav / peak - 1)
            years.setdefault(d.year, [None, nav])[1] = nav
        yr, last = {}, 1.0
        for y in sorted(years):
            yr[y] = years[y][1] / last - 1
            last = years[y][1]
        return dd, yr

    def compact(self, a):
        """One line: IRR, value, put in (extra), sold from Trend, largest fall, 2008, buys (dropped at the limit / by the
        rolling cap), Comeback IRR (SPY same days), and by buy year: buys, average lot return (sold, or open at the last close)."""
        d = a.values[-1][0]
        v = a.values[-1][1]
        dd, yr = self.risk(a.values, 0)
        sold = ""
        if a.tax:  # the tax still due if everything were sold at the end
            due = spanish_tax(a.taxable(d.year - 1)) if d.year - 1 not in a.taxed and d.year - 1 >= START.year else 0.0
            unreal = (sum(a.units[n] * self.usd(n) - a.inv[n] for n in a.units)
                      + sum(l["units"] * self.last_close.get(l["sym"], 0.0) - l["cost"] for l in a.lots))
            due += spanish_tax(a.taxable(d.year, unreal, keep=True))
            sold = f" | tax paid {a.st['tax paid $']:,.0f}, at the end {due:,.0f}, IRR sold {self.pc(xirr(a.flows + [(d, v - due)]))}"
        spy_v = a.values[-1][3]
        spy_sold = self.pc(xirr(a.flows + [(d, spy_v - spanish_tax(max(0.0, spy_v - a.st['deposited $'])))]))
        out = (f"{a.name} | IRR {self.pc(xirr(a.flows + [(d, v)]))}{sold} | SPY same deposits {self.pc(xirr(a.flows + [(d, spy_v)]))}"
               f" (sold {spy_sold}) | value {v:,.0f} | in {a.st['deposited $']:,.0f} "
               f"(extra {a.st['extra deposits $']:,.0f}) | fall {dd:.1%} | 2008 {yr.get(2008, 0):.1%}")
        if not a.comeback:
            return out
        cv = sum(l["units"] * self.last_close.get(l["sym"], 0.0) for l in a.lots)
        spy_open = sum(l["spy"] for l in a.lots) * self.usd("SPY")
        by = defaultdict(list)
        for l in a.closed:
            by[l["day"].year].append(l["proceeds"] / l["cost"] - 1)
        for l in a.lots:
            by[l["day"].year].append(l["units"] * self.last_close.get(l["sym"], 0.0) / l["cost"] - 1)
        return (out + " | extra by year " + " ".join(f"{y}:{x:,.0f}" for y, x in sorted(a.extra.items()) if x >= 1)
                + " | peak share " + " ".join(f"{y}:{x:.0f}%" for y, x in sorted(a.share_year.items()) if x >= 30)
                + f" | peak lots {a.st['max open lots']:.0f}, {a.st['max comeback invested $']:,.0f}"
                + f" | sold Trend {a.st['sold for cash $']:,.0f} | buys {a.st['comeback buys']:.0f} (dropped "
                f"{a.st['capped (dropped)']:.0f} / rolling {a.st['rolling capped (dropped)']:.0f}, delisted "
                f"{a.st['comeback delisted']:.0f}) | CB {self.pc(xirr(a.cb_flows + [(d, cv)]))} "
                f"(SPY {self.pc(xirr(a.cb_spy + [(d, spy_open)]))}) | by year " +
                " ".join(f"{y}:{len(r)}/{sum(r) / len(r):+.0%}" for y, r in sorted(by.items())))

    def on_end_of_algorithm(self):
        if COMPACT:
            self.log(f"{POOL}, DAX {DAX}, {START} to {self.prev_day}")
            for a in self.accounts:
                if a.values:
                    self.log(self.compact(a))
            return
        for a in self.accounts:
            if not a.values:
                continue
            d = a.values[-1][0]
            v, spy_v = a.values[-1][1], a.values[-1][3]
            dd, yr = self.risk(a.values, 0)
            sdd, syr = self.risk([(x[0], x[3], x[2], x[3]) for x in a.values], 0)
            w = min(yr, key=yr.get)
            lines = [f"=== {a.name} ({POOL}, DAX {DAX}, {START} to {d}) ===",
                     f"Put in {a.st['deposited $']:,.0f} (extra deposits {a.st['extra deposits $']:,.0f}: "
                     + ", ".join(f"{y} {x:,.0f}" for y, x in sorted(a.extra.items())) + ")",
                     f"Value {v:,.0f}, profit {v - a.st['deposited $']:,.0f}, IRR {self.pc(xirr(a.flows + [(d, v)]))}; "
                     f"SPY same deposits {spy_v:,.0f}, IRR {self.pc(xirr(a.flows + [(d, spy_v)]))}",
                     f"Largest fall {dd:.1%} (SPY {sdd:.1%}); worst year {w} {yr[w]:.1%} (SPY {syr.get(w, 0):.1%})"]
            if a.comeback:
                cv = sum(l["units"] * self.last_close.get(l["sym"], 0.0) for l in a.lots)
                spy_open = sum(l["spy"] for l in a.lots) * self.usd("SPY")
                lines.append(f"Comeback: {a.st['signals']:.0f} signals, {a.st['comeback buys']:.0f} bought "
                             f"(average {a.st['comeback bought $'] / max(1, a.st['comeback buys']):,.0f}), "
                             f"{a.st['comeback delisted']:.0f} delisted, capped {a.st['capped (dropped)']:.0f} dropped / "
                             f"{a.st['capped (cut)']:.0f} cut, rolling capped {a.st['rolling capped (dropped)']:.0f} dropped / "
                             f"{a.st['rolling capped (cut)']:.0f} cut, sector capped {a.st['sector capped']:.0f}, "
                             f"no cash {a.st['skipped: no cash']:.0f}, sold from Trend for cash {a.st['sold for cash $']:,.0f}, "
                             f"lowest cash {a.st['min cash $']:,.0f}")
                lines.append(f"Comeback: peak {a.st['max open lots']:.0f} lots, {a.st['max comeback invested $']:,.0f} invested, "
                             f"share {a.st['max comeback share %']:.0f}%; IRR {self.pc(xirr(a.cb_flows + [(d, cv)]))} against "
                             f"SPY same days {self.pc(xirr(a.cb_spy + [(d, spy_open)]))}; profit "
                             f"{cv + sum(f for _, f in a.cb_flows):,.0f}")
                lines.append("Comeback's peak share by year: " + ", ".join(
                    f"{y} {x:.0f}%" for y, x in sorted(a.share_year.items()) if x >= 1))
                by_year = defaultdict(list)
                for l in a.closed:
                    by_year[l["day"].year].append(l["proceeds"] / l["cost"] - 1)
                lines.append("Comeback lots sold, by buy year (count, average): " + ", ".join(
                    f"{y} {len(r)} {sum(r) / len(r):+.0%}" for y, r in sorted(by_year.items())))
            if a.trend:
                tv = sum(a.units[n] * self.usd(n) for n in a.units)
                lines.append(f"Trend: IRR {self.pc(xirr(a.trend_flows + [(d, tv)]))}, {a.st['trend buys']:.0f} buys, "
                             f"{a.st['trend sales']:.0f} sales")
            lines.append("Years: " + ", ".join(f"{y} {r:+.1%}" for y, r in sorted(yr.items())))
            for line in lines:
                self.log(line)

    @staticmethod
    def pc(x):
        return "n/a" if x is None else f"{x:.1%}"
