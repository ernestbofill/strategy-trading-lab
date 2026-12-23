"""STL2 money model on QuantConnect: Trend + Leaders v2 on one budget (official QQQ ∩ SPY, survivorship-free).

Paste this file into a new Python project on QuantConnect Cloud (main.py) and run a backtest.
It places no orders: it reads QuantConnect's official QQQ and SPY ETF holdings (intersected each January),
adjusted prices, delistings, and DAX/EURUSD (or EWG), keeping books for every variant in one run.
Compact log (~3.5 KB) fits well under the 10 KB free-tier limit.

Rules (exact match to research/stl2/qc_stl2.py + research/leaders/qc_leaders_v2.py):
  - Account: $5,000 initial deposit on START (2010-01-01), $600 on the first trading day of each later
    month, $1,000 reserve, 3% cash interest.
  - Trend: SPY 45% and DAX 30% on trend rules (SMA 200: buy +3%..+20%, sell -3%), QQQ 25% always in.
    Weights on invested amounts; Trend's capital = its invested amounts + cash - reserve. Trades at close.
  - Leaders v2 (QQQ ∩ SPY vs SPY):
      * Buy signal on close: SPY >= SMA 200, stock 252d return >= 70% + max(0, SPY 252d return),
        stock 15%-25% below its 252d high, >= 252 trading days since last buy of that stock (plus
        optional max 1 open lot per stock). Executed at next open.
      * Sell rules: `naive_12m` (252 trading days held) or `leave` (dropped from QQQ ∩ SPY at annual
        reconstitution). Executed at next open; delisted stocks closed at delisting price.
  - Cash short on a Leaders buy or July tax bill:
      * `sell+add` (STL2 default): sell Trend's SPY or DAX sleeve furthest above its weight at the open,
        then extra deposit if still short.
      * `add`: leave Trend untouched and add an extra deposit.
  - Costs: funds 0.06% (SPY), 0.12% (DAX), 0.08% (QQQ) + TER (0.07/0.10/0.20%); stocks $1 + 0.1% spread.
  - Tax: Spain's 2025 progressive savings scale (19-30%), 4-year FIFO loss carryforward, paid each July.
"""
from AlgorithmImports import *
from collections import defaultdict, deque
import datetime as dt
import math

DAX = "CFD"  # "CFD" (Oanda DE30EUR * EURUSD) or "EWG"
START = dt.date(2010, 1, 1)
END = dt.date(2026, 12, 18)

INITIAL, MONTHLY, RESERVE, RATE = 5000.0, 600.0, 1000.0, 3.0
SMA_DAYS, BUY_PCT, SELL_PCT, CHASE_PCT = 200, 3.0, 3.0, 20.0
SLEEVES = [  # name, weight, trend share, cost % a trade, TER % a year
    ("SPY", 0.45, 1.0, 0.06, 0.07),
    ("DAX", 0.30, 1.0, 0.12, 0.10),
    ("QQQ", 0.25, 0.0, 0.08, 0.20),
]
SLEEVES_NO_QQQ = [
    ("SPY", 0.60, 1.0, 0.06, 0.07),
    ("DAX", 0.40, 1.0, 0.12, 0.10),
    ("QQQ", 0.00, 0.0, 0.08, 0.20),
]
MIN_TREND = 10.0
STOCK_FEE, STOCK_SPREAD = 1.0, 0.1

LD_TH = 0.70
LD_DD_LO, LD_DD_HI = 0.15, 0.25
LD_REPEAT_DAYS = 252
LD_NAIVE_DAYS = 252

TAX_SCALE = [(6000, 19.0), (50000, 21.0), (200000, 23.0), (300000, 27.0), (None, 30.0)]
TAX_MONTH, LOSS_YEARS = 7, 4


def spanish_tax(base):
    tax, lo = 0.0, 0.0
    for hi, rate in TAX_SCALE:
        if base <= lo:
            break
        top = base if hi is None else min(base, hi)
        tax += (top - lo) * rate / 100.0
        lo = hi if hi is not None else base
    return tax


def xirr(flows):
    flows = sorted(flows, key=lambda x: x[0])
    if len(flows) < 2 or not (any(v < 0 for _, v in flows) and any(v > 0 for _, v in flows)):
        return None
    t0 = flows[0][0]
    npv = lambda r: sum(v / (1.0 + r) ** ((d - t0).days / 365.25) for d, v in flows)
    lo, hi = -0.99, 10.0
    if npv(lo) * npv(hi) > 0:
        return None
    for _ in range(200):
        mid = (lo + hi) / 2.0
        lo, hi = (mid, hi) if npv(mid) > 0 else (lo, mid)
    return (lo + hi) / 2.0


VARIANTS = [
    ("Trend alone", dict(leaders=False, tax=True)),
    ("Trend + LD Naive12m 3% (300-1k) sell+add", dict(leaders=True, ld_exit="naive_12m", ld_flat=(3.0, 100.0, 1000.0), short="sell+add", tax=True)),
    ("Trend + LD Naive12m 3% (300-5k) sell+add", dict(leaders=True, ld_exit="naive_12m", ld_flat=(3.0, 100.0, 5000.0), short="sell+add", tax=True)),
    ("Trend + LD Naive12m 5% (300-5k) sell+add", dict(leaders=True, ld_exit="naive_12m", ld_flat=(5.0, 100.0, 5000.0), short="sell+add", tax=True)),
    ("Trend + LD Naive12m 3% (300-5k) add", dict(leaders=True, ld_exit="naive_12m", ld_flat=(3.0, 100.0, 5000.0), short="add", tax=True)),
    ("Trend + LD 1/stk Leave 3% (300-1k) sell+add", dict(leaders=True, ld_exit="leave", ld_max_per=1, ld_flat=(3.0, 100.0, 1000.0), short="sell+add", tax=True)),
    ("Trend + LD 1/stk Leave 3% (300-5k) sell+add", dict(leaders=True, ld_exit="leave", ld_max_per=1, ld_flat=(3.0, 100.0, 5000.0), short="sell+add", tax=True)),
    ("Trend + LD 1/stk Leave 3% (300-5k) cap 50%", dict(leaders=True, ld_exit="leave", ld_max_per=1, ld_flat=(3.0, 50.0, 5000.0), short="sell+add", tax=True)),
    ("Trend + LD 1/stk Leave 3% (300-5k) add", dict(leaders=True, ld_exit="leave", ld_max_per=1, ld_flat=(3.0, 100.0, 5000.0), short="add", tax=True)),
    ("Trend + LD 1/stk Leave 3% (300-5k) exNVDA", dict(leaders=True, ld_exit="leave", ld_max_per=1, ld_flat=(3.0, 100.0, 5000.0), short="sell+add", tax=True, ld_exclude=("NVDA",))),
    ("Trend + LD Leave 252d 3% (300-5k) sell+add", dict(leaders=True, ld_exit="leave", ld_max_per=None, ld_flat=(3.0, 100.0, 5000.0), short="sell+add", tax=True)),
    ("Trend(60/40 noQQQ) + LD 1/stk Leave 3% 300-5k", dict(leaders=True, ld_exit="leave", ld_max_per=1, ld_flat=(3.0, 100.0, 5000.0), short="sell+add", tax=True, sleeves=SLEEVES_NO_QQQ)),
    ("Trend + LD 1/stk Leave 3% (300-5k) pre-tax", dict(leaders=True, ld_exit="leave", ld_max_per=1, ld_flat=(3.0, 100.0, 5000.0), short="sell+add", tax=False)),
]


class Closes:
    __slots__ = ("c",)

    def __init__(self, maxlen=260):
        self.c = deque(maxlen=maxlen)

    def push(self, px):
        if px is not None and px > 0 and not math.isnan(px):
            self.c.append(float(px))

    def ret252(self):
        return (self.c[-1] / self.c[-253] - 1.0) if len(self.c) >= 253 and self.c[-253] > 0 else None

    def below_high(self):
        if len(self.c) < 252:
            return None
        hi = max(list(self.c)[-252:])
        return (hi - self.c[-1]) / hi if hi > 0 else None

    def sma200(self):
        if len(self.c) < 200:
            return None
        return sum(list(self.c)[-200:]) / 200.0


class Account:
    def __init__(self, name, leaders=False, ld_exit="naive_12m", ld_max_per=None,
                 ld_trade=300.0, ld_flat=(3.0, 100.0, 5000.0), short="sell+add",
                 tax=True, sleeves=None, ld_exclude=()):
        self.name = name
        self.leaders = leaders
        self.ld_exit = ld_exit
        self.ld_max_per = ld_max_per
        self.ld_trade = ld_trade
        self.ld_flat = ld_flat
        self.short = short
        self.tax = tax
        self.sleeves = sleeves or SLEEVES
        self.ld_exclude = set(ld_exclude)
        self.reserve = RESERVE

        self.cash, self.accrued = 0.0, 0.0
        self.units = {n: 0.0 for n, *_ in self.sleeves}
        self.inv = {n: 0.0 for n, *_ in self.sleeves}
        self.down_sold = {n: False for n, *_ in self.sleeves}

        self.ld_lots = []
        self.ld_closed = []
        self.ld_last_buy = {}
        self.ld_pending_buys = []
        self.ld_pending_sells = []
        self.ld_flows, self.ld_spy = [], []

        self.flows, self.trend_flows = [], []
        self.gains, self.carry, self.taxed = defaultdict(float), [], set()
        self.extra = defaultdict(float)
        self.st = defaultdict(float)
        self.values = []  # (day, value, dep, spy_value)
        self.spy_units = 0.0
        self.today_dep = 0.0

    def w(self, n):
        return next(x[1] for x in self.sleeves if x[0] == n)

    def pct(self, n):
        return next(x[2] for x in self.sleeves if x[0] == n)

    def cost(self, n):
        return next(x[3] for x in self.sleeves if x[0] == n)

    def trend_inv(self):
        return sum(self.inv.values())

    def ld_inv(self):
        return sum(l["cost"] for l in self.ld_lots)

    def capital(self):
        return self.trend_inv() + self.cash - self.reserve

    def total_book(self):
        return self.trend_inv() + self.ld_inv() + self.cash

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
        self.units[n] += amount * (1.0 - self.cost(n) / 100.0) / px
        self.inv[n] += amount
        self.cash -= amount
        self.trend_flows.append((d, -amount))
        self.st["trend buys"] += 1

    def sell_fund(self, n, share, d, px, why="trend"):
        if self.units[n] <= 0 or share <= 0:
            return 0.0
        proceeds = self.units[n] * share * px * (1.0 - self.cost(n) / 100.0)
        self.gains[d.year] += proceeds - self.inv[n] * share
        self.units[n] *= 1.0 - share
        self.inv[n] *= 1.0 - share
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


class Stl2TrendLeaders(QCAlgorithm):

    def initialize(self):
        self.set_start_date(START.year - 1, 1, 2)
        self.set_end_date(END.year, END.month, END.day)
        self.set_cash(100000)
        self.universe_settings.resolution = Resolution.DAILY
        self.universe_settings.data_normalization_mode = DataNormalizationMode.ADJUSTED
        self.universe_settings.fill_forward = False

        eq = lambda t: self.add_equity(
            t, Resolution.DAILY, fill_forward=False,
            data_normalization_mode=DataNormalizationMode.ADJUSTED,
        ).symbol
        self.spy, self.qqq = eq("SPY"), eq("QQQ")
        if DAX == "CFD":
            self.dax = self.add_cfd("DE30EUR", Resolution.DAILY, Market.OANDA).symbol
            self.fx = self.add_forex("EURUSD", Resolution.DAILY, Market.OANDA).symbol
        else:
            self.dax, self.fx = eq("EWG"), None

        self.fund_sym = {"SPY": self.spy, "QQQ": self.qqq, "DAX": self.dax}
        self.fund_closes = {n: Closes(260) for n in self.fund_sym}
        self.fund_px = {n: {"open": None, "close": None, "day": None} for n in self.fund_sym}
        self.fx_rate = 1.0

        self.pool = set()
        self.pool_year = None
        self.pool_sizes = {}
        self._last_selected = set()
        self._qqq, self._qqq_year, self._spy, self._spy_year, self._spy_sent = set(), None, set(), None, False
        self.add_universe(self.universe.etf("QQQ", self.universe_settings, self.select_qqq))
        self.add_universe(self.universe.etf("SPY", self.universe_settings, self.select_spy))

        self.closes = {}
        self.last_close = {}
        self.last_bar_day = {}
        self.accounts = [Account(n, **k) for n, k in VARIANTS]
        self.prev_day = None
        self.day_n = 0
        self.seeded = False
        self.delisted = {}

    # ---------- QQQ ∩ SPY universe ----------

    def _keep(self):
        return {l["sym"] for a in self.accounts for l in a.ld_lots}

    def _finish(self, base):
        desired = set(base) | self._keep()
        if desired == self._last_selected:
            return Universe.UNCHANGED
        self._last_selected = desired
        return list(desired)

    def _intersect(self, yr):
        if self._qqq_year == yr and self._spy_year == yr and self._qqq and self._spy:
            self.pool, self.pool_year = self._qqq & self._spy, yr
            self.pool_sizes[yr] = len(self.pool)

    def select_qqq(self, cs):
        yr = self.time.year
        if self._qqq_year != yr:
            syms = {c.symbol for c in cs}
            if syms:
                self._qqq, self._qqq_year = syms, yr
                self._intersect(yr)
        return self._finish(self._qqq)

    def select_spy(self, cs):
        yr = self.time.year
        if self._spy_year != yr:
            syms = {c.symbol for c in cs}
            if syms:
                self._spy, self._spy_year = syms, yr
                self._intersect(yr)
        if self._spy_sent:
            return Universe.UNCHANGED
        self._spy_sent = True
        return []

    def on_securities_changed(self, changes):
        fund_vals = set(self.fund_sym.values()) | ({self.fx} if self.fx is not None else set())
        for sec in changes.removed_securities:
            if sec.symbol not in fund_vals:
                self.closes.pop(sec.symbol, None)
                self.last_bar_day.pop(sec.symbol, None)
        new = [s.symbol for s in changes.added_securities if s.symbol not in fund_vals and s.symbol not in self.closes]
        for s in new:
            self.closes[s] = Closes(260)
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
                if "close" not in sub.columns:
                    continue
                cl = self.closes[s]
                for c in sub["close"].tolist():
                    cl.push(float(c))
                if len(sub.index):
                    self.last_bar_day[s] = sub.index[-1].date()
                    self.last_close[s] = float(sub["close"].iloc[-1])

    # ---------- fund helpers ----------

    def _seed(self):
        self.seeded = True
        for n, sym in self.fund_sym.items():
            h = self.history(sym, 260, Resolution.DAILY)
            if h is not None and not h.empty and "close" in h.columns:
                for c in h["close"].tolist()[:-1]:
                    self.fund_closes[n].push(float(c))

    def _fund_bar(self, data, n):
        sym = self.fund_sym[n]
        b = data.bars[sym] if data.bars.contains_key(sym) else None
        if b is None and data.quote_bars.contains_key(sym):
            b = data.quote_bars[sym]
        if b is None or getattr(b, "is_fill_forward", False) or b.close <= 0:
            return
        d = b.end_time.date()
        p = self.fund_px[n]
        if p["day"] == d:
            return
        p.update(open=float(b.open), close=float(b.close), day=d)
        self.fund_closes[n].push(float(b.close))

    def usd(self, n, field="close"):
        px = self.fund_px[n][field]
        return px * self.fx_rate if (n == "DAX" and self.fx is not None) else px

    def zone(self, n):
        m = self.fund_closes[n].sma200()
        if m is None:
            return "none"
        c = self.fund_closes[n].c[-1]
        if c < m * (1.0 - SELL_PCT / 100.0):
            return "down"
        if c > m * (1.0 + CHASE_PCT / 100.0):
            return "expensive"
        if c > m * (1.0 + BUY_PCT / 100.0):
            return "up"
        return "flat"

    # ---------- daily loop ----------

    def on_data(self, data):
        if not self.seeded:
            self._seed()
        self._fund_bar(data, "DAX")
        for s, dl in data.delistings.items():
            if dl.type == DelistingType.DELISTED:
                self.delisted[s] = float(dl.price) if dl.price and dl.price > 0 else self.last_close.get(s, 0.0)
        if self.fx is not None and data.quote_bars.contains_key(self.fx):
            self.fx_rate = float(data.quote_bars[self.fx].close)
        if not data.bars.contains_key(self.spy):
            return
        spy = data.bars[self.spy]
        if getattr(spy, "is_fill_forward", False) or spy.close <= 0 or spy.open <= 0:
            return
        d = spy.end_time.date()
        if d == self.prev_day:
            return
        self.day_n += 1
        self._fund_bar(data, "SPY")
        self._fund_bar(data, "QQQ")

        # Handle delistings
        for s, px in self.delisted.items():
            for a in self.accounts:
                for l in [l for l in a.ld_lots if l["sym"] == s]:
                    self.sell_ld_lot(a, l, d, px, delisted=True)
        self.delisted = {}
        for a in self.accounts:
            for l in list(a.ld_lots):
                sec = self.securities[l["sym"]] if self.securities.contains_key(l["sym"]) else None
                if sec is not None and getattr(sec, "is_delisted", False):
                    self.sell_ld_lot(a, l, d, self.last_close.get(l["sym"], 0.0), delisted=True)

        live = d >= START
        if live:
            for a in self.accounts:
                self.start_day(a, d)
                if a.leaders:
                    self.leaders_open(a, d, data)
                self.trend_close(a, d)

        # Push today's stock closes
        fund_vals = set(self.fund_sym.values())
        for s, b in data.bars.items():
            if s in fund_vals or b is None or getattr(b, "is_fill_forward", False) or b.close <= 0:
                continue
            self.last_close[s] = float(b.close)
            cl = self.closes.get(s)
            if cl is None or self.last_bar_day.get(s) == d:
                continue
            self.last_bar_day[s] = d
            cl.push(float(b.close))

        # Evaluate Leaders signals on today's close for tomorrow's open
        pool_ready = (self.pool_year == d.year and len(self.pool) > 0)
        spy_ret = self.fund_closes["SPY"].ret252()
        spy_sma = self.fund_closes["SPY"].sma200()
        spy_close = self.fund_closes["SPY"].c[-1] if self.fund_closes["SPY"].c else None
        regime_ok = (spy_sma is not None and spy_close is not None and spy_close >= spy_sma)

        raw_buys = []
        if live and pool_ready and regime_ok and spy_ret is not None:
            for sym in self.pool:
                if not data.bars.contains_key(sym):
                    continue
                cl = self.closes.get(sym)
                if cl is None:
                    continue
                g, dd = cl.ret252(), cl.below_high()
                if g is None or dd is None or not (LD_DD_LO <= dd <= LD_DD_HI):
                    continue
                rs = g - spy_ret
                if g >= LD_TH and rs >= LD_TH:
                    raw_buys.append((sym, rs))

        if live:
            for a in self.accounts:
                if a.leaders:
                    sells = []
                    for l in a.ld_lots:
                        held = self.day_n - l["buy_day_n"]
                        left_idx = (pool_ready and d.year > l["day"].year and l["sym"] not in self.pool)
                        if a.ld_exit == "naive_12m" and held >= LD_NAIVE_DAYS:
                            sells.append(l)
                        elif a.ld_exit == "leave" and left_idx:
                            sells.append(l)
                    a.ld_pending_sells = sells
                    a.ld_pending_buys = list(raw_buys)
                self.end_day(a, d)

        self.prev_day = d

    def start_day(self, a, d):
        prev = self.prev_day if self.prev_day and self.prev_day >= START else None
        if prev:
            days = (d - prev).days
            if a.cash > 0:
                a.accrued += a.cash * ((1.0 + RATE / 100.0) ** (days / 365.0) - 1.0)
            for n, *_, ter in a.sleeves:
                a.units[n] *= (1.0 - ter / 100.0) ** (days / 365.0)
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

    def sell_ld_lot(self, a, l, d, px, delisted=False):
        if l not in a.ld_lots:
            return
        proceeds = max(0.0, l["units"] * px * (1.0 - STOCK_SPREAD / 100.0) - STOCK_FEE)
        a.gains[d.year] += proceeds - l["cost"]
        a.cash += proceeds
        a.ld_flows.append((d, proceeds))
        a.ld_spy.append((d, l["spy"] * self.usd("SPY", "open")))
        a.ld_lots.remove(l)
        a.ld_closed.append(dict(l, sold=d, proceeds=proceeds, delisted=delisted))
        a.st["ld delisted" if delisted else "ld sales"] += 1

    def leaders_open(self, a, d, data):
        for l in a.ld_pending_sells:
            b = data.bars[l["sym"]] if data.bars.contains_key(l["sym"]) else None
            px = float(b.open) if b is not None and b.open > 0 else self.last_close.get(l["sym"], 0.0)
            self.sell_ld_lot(a, l, d, px)
        a.ld_pending_sells = []

        for sym, _ in sorted(a.ld_pending_buys, key=lambda x: -x[1]):
            if sym.value in a.ld_exclude:
                continue
            b = data.bars[sym] if data.bars.contains_key(sym) else None
            if b is None or b.open <= 0:
                continue
            last_n = a.ld_last_buy.get(sym)
            if last_n is not None and self.day_n - last_n < LD_REPEAT_DAYS:
                continue
            if a.ld_max_per is not None:
                n_sym = sum(1 for l in a.ld_lots if l["sym"] == sym)
                if n_sym >= a.ld_max_per:
                    continue
            tot = a.total_book()
            pct_, lim_, max_usd = a.ld_flat
            if lim_ < 100 and tot > 0 and 100.0 * a.ld_inv() / tot >= lim_:
                a.st["ld capped"] += 1
                continue
            amount = max(a.ld_trade, pct_ / 100.0 * tot)
            if max_usd is not None:
                amount = min(amount, max_usd)
            if a.cash < amount:
                short = amount - max(a.cash, 0.0)
                if a.short == "sell+add":
                    self.sell_for_cash(a, short, d)
                    short = amount - max(a.cash, 0.0)
                if a.short in ("add", "sell+add") and short > 0:
                    a.today_dep += a.deposit(d, short, self.usd("SPY"))
                    a.st["extra deposits $"] += short
                    a.extra[d.year] += short
                elif a.short == "sell":
                    self.sell_for_cash(a, short, d)
            units = (amount - STOCK_FEE) * (1.0 - STOCK_SPREAD / 100.0) / float(b.open)
            a.cash -= amount
            a.ld_lots.append(dict(
                sym=sym, ticker=sym.value, units=units, cost=amount,
                day=d, buy_day_n=self.day_n, spy=amount / self.usd("SPY", "open"),
            ))
            a.ld_last_buy[sym] = self.day_n
            a.ld_flows.append((d, -amount))
            a.ld_spy.append((d, -amount))
            a.st["ld buys"] += 1
            a.st["ld bought $"] += amount
        a.ld_pending_buys = []
        a.st["ld max open lots"] = max(a.st["ld max open lots"], len(a.ld_lots))

    def sell_for_cash(self, a, short, d):
        cap = a.capital()
        cands = [n for n in a.units if a.pct(n) > 0 and a.units[n] > 0]
        cands.sort(key=lambda n: -(a.inv[n] - a.w(n) * cap))
        for n in cands:
            if short <= 0:
                break
            px = self.usd(n, "open")
            val = a.units[n] * px
            sellable = max(0.0, val - (1.0 - a.pct(n)) * a.w(n) * max(cap, 0.0))
            if sellable >= MIN_TREND:
                want = min(sellable, short / (1.0 - a.cost(n) / 100.0))
                short -= a.sell_fund(n, want / val, d, px, why="cash")

    def trend_close(self, a, d):
        cap = a.capital()
        for n in a.units:
            if self.fund_px[n]["close"] is None or a.w(n) <= 0:
                continue
            if self.zone(n) != "down":
                a.down_sold[n] = False
            elif not a.down_sold[n]:
                a.down_sold[n] = True
                floor = (1.0 - a.pct(n)) * a.w(n) * max(cap, 0.0)
                val = a.units[n] * self.usd(n)
                if a.pct(n) > 0 and val > floor:
                    a.sell_fund(n, 1.0 if a.pct(n) >= 1.0 else (val - floor) / val, d, self.usd(n))
        cap, avail = a.capital(), a.cash - a.reserve
        if avail <= 0:
            return
        wants = {}
        for n in a.units:
            if self.fund_px[n]["close"] is None or a.w(n) <= 0:
                continue
            target = a.w(n) * cap
            goal = target if self.zone(n) == "up" else (1.0 - a.pct(n)) * target
            if goal - a.inv[n] > 0:
                wants[n] = goal - a.inv[n]
        need = sum(wants.values())
        f = min(1.0, avail / need) if need else 0.0
        for n, want in wants.items():
            if want * f >= MIN_TREND:
                a.buy_fund(n, want * f, d, self.usd(n))

    def value(self, a):
        return (a.cash
                + sum(a.units[n] * self.usd(n) for n in a.units if self.fund_px[n]["close"])
                + sum(l["units"] * self.last_close.get(l["sym"], 0.0) for l in a.ld_lots))

    def end_day(self, a, d):
        v = self.value(a)
        a.values.append((d, v, a.today_dep, a.spy_units * self.usd("SPY")))
        tot = a.total_book()
        if tot > 0:
            a.st["ld max share %"] = max(a.st["ld max share %"], 100.0 * a.ld_inv() / tot)
            ldv = sum(l["units"] * self.last_close.get(l["sym"], 0.0) for l in a.ld_lots)
            a.st["ld max share val %"] = max(a.st["ld max share val %"], 100.0 * ldv / v if v > 0 else 0.0)

    # ---------- report ----------

    @staticmethod
    def risk(values, col):
        nav, peak, dd, years, prev = 1.0, 1.0, 0.0, {}, None
        for d, *row in values:
            v, dep = row[col], row[1]
            if prev and prev > 0:
                nav *= (v - dep) / prev
            prev = v
            peak, dd = max(peak, nav), min(dd, nav / peak - 1.0)
            years.setdefault(d.year, [None, nav])[1] = nav
        yr, last = {}, 1.0
        for y in sorted(years):
            yr[y] = years[y][1] / last - 1.0
            last = years[y][1]
        return dd, yr

    @staticmethod
    def pc(x):
        return "n/a" if x is None else f"{x * 100:.1f}%"

    def on_end_of_algorithm(self):
        lines = [
            f"\n=== STL2 TREND + LEADERS V2 (QQQ_AND_SPY, DAX {DAX}), {START} to {self.prev_day} ===",
            "Pool sizes: " + ", ".join(f"{y}:{n}" for y, n in sorted(self.pool_sizes.items())),
            "| Variant | Held | Sold (vs SPY) | End Sold $ | Max DD | 2022 | Put in (extra) | Sold Trend | Tax (paid/exit) | LD buys (del/max) | LD share (c/v) | LD IRR (SPY) |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|",
        ]
        for a in self.accounts:
            if not a.values:
                continue
            d = a.values[-1][0]
            v, spy_v = a.values[-1][1], a.values[-1][3]
            dd, yr = self.risk(a.values, 0)
            due = 0.0
            if a.tax:
                if d.year - 1 not in a.taxed and d.year - 1 >= START.year:
                    due += spanish_tax(a.taxable(d.year - 1))
                unreal = (sum(a.units[n] * self.usd(n) - a.inv[n] for n in a.units)
                          + sum(l["units"] * self.last_close.get(l["sym"], 0.0) - l["cost"] for l in a.ld_lots))
                due += spanish_tax(a.taxable(d.year, unreal, keep=True))
            irr_h = xirr(a.flows + [(d, v)])
            irr_s = xirr(a.flows + [(d, v - due)]) if a.tax else irr_h
            spy_due = spanish_tax(max(0.0, spy_v - a.st["deposited $"]))
            spy_s = xirr(a.flows + [(d, spy_v - spy_due)])
            edge = f"{(irr_s - spy_s) * 100:+.1f}" if (irr_s is not None and spy_s is not None) else "n/a"
            ld_str = "-"
            if a.leaders and a.ld_flows:
                lv = sum(l["units"] * self.last_close.get(l["sym"], 0.0) for l in a.ld_lots)
                lspy = sum(l["spy"] for l in a.ld_lots) * self.usd("SPY")
                ld_str = f"{self.pc(xirr(a.ld_flows + [(d, lv)]))} ({self.pc(xirr(a.ld_spy + [(d, lspy)]))})"
            lines.append(
                f"| {a.name} | {self.pc(irr_h)} | {self.pc(irr_s)} ({edge}) | ${v - due:,.0f} "
                f"| {dd * 100:.1f}% | {yr.get(2022, 0.0) * 100:.1f}% "
                f"| ${a.st['deposited $']:,.0f} (${a.st['extra deposits $']:,.0f}) | ${a.st['sold for cash $']:,.0f} "
                f"| ${a.st['tax paid $']:,.0f}/${due:,.0f} "
                f"| {int(a.st['ld buys'])} ({int(a.st['ld delisted'])}/{int(a.st['ld max open lots'])}) "
                f"| {a.st['ld max share %']:.0f}%/{a.st['ld max share val %']:.0f}% | {ld_str} |"
            )
        a0 = self.accounts[0]
        if a0.values:
            d = a0.values[-1][0]
            spy_v = a0.values[-1][3]
            spy_due = spanish_tax(max(0.0, spy_v - a0.st["deposited $"]))
            spy_h = xirr(a0.flows + [(d, spy_v)])
            spy_s = xirr(a0.flows + [(d, spy_v - spy_due)])
            sdd, syr = self.risk([(x[0], x[3], x[2], x[3]) for x in a0.values], 0)
            lines.append(
                f"| SPY same deposits | {self.pc(spy_h)} | {self.pc(spy_s)} (+0.0) | ${spy_v - spy_due:,.0f} "
                f"| {sdd * 100:.1f}% | {syr.get(2022, 0.0) * 100:.1f}% | ${a0.st['deposited $']:,.0f} ($0) | $0 "
                f"| $0/${spy_due:,.0f} | - | - | - |"
            )
        self.log("\n".join(lines))
