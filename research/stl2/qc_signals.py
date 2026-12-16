"""Every Comeback v2 signal from 2007 on QuantConnect's survivorship-free data, with how each lot would have ended:
one uncapped run that the local tester (research/stl2/replay.py) replays with any cap, trade size, period or start.

Paste this file into a new Python project on QuantConnect Cloud as main.py and run a backtest. It places no orders.
The log holds one `SIG` line per signal, a few per log line; copy the whole log into research/stl2/signals/qc-signals.log (committed: derived values, not prices)
(Download logs on the backtest page). Then: python research/stl2/replay.py.

A signal is the spec's (docs/comeback.spec.md): SPY 15% below its 252-day high in the last 90 days; the stock 60% below
its 252-day high, 10% above its 90-day low, 5-day volume 1.2x the 50-day; fresh (the 4 checks turn true on the close).
Pool: the 500 US stocks with the highest dollar volume (no ETFs), drawn each quarter (`US_TOP500_COARSE`, as qc_stl2.py).
No other filter: no lot per stock, no sector cap, no share cap, no cash. Those are the tester's job.

Each signal line: signal day, buy day (the next open), ticker, QuantConnect id, Morningstar sector, 50-day dollar
volume ($M), then the lot's value as a multiple of its buy price (total return, adjusted prices) at the next open after
30, 91, 182, 365, 548 and 730 days, its lowest close multiple and that day, and the delisting day if it was delisted first
(the later multiples are then the delisting price). Blank: not reached by the end of the data.

Only derived values (dates, multiples), no prices: QuantConnect's terms don't allow exporting price data through logs.
Log size: about 90 characters a signal. Over your tier's log quota per backtest, split the run with SIGNALS_FROM /
SIGNALS_TO (e.g. 2007-2009 and 2010-2026); each part still warms up a year before.
"""
from AlgorithmImports import *
from collections import deque
from itertools import islice
import datetime as dt
import math

SIGNALS_FROM = dt.date(2007, 1, 1)
SIGNALS_TO = dt.date(2026, 12, 11)
END = dt.date(2026, 12, 11)
GATE_ONLY = True  # False also logs the signals while SPY's gate is off (flag g0), for testing the gate; about twice the log

IDX_DD, IDX_DAYS, CB_DD, LOW_DAYS, CB_LOW, VOL_RATIO = 15.0, 90, 60.0, 90, 10.0, 1.2
HORIZONS = (30, 91, 182, 365, 548, 730)
PER_LINE = 40

COMMON_ETFS = frozenset("SPY QQQ IWM DIA VTI VOO IVV MDY IJH IJR XLF XLE XLK XLI XLV XLY XLP XLU XLB XLRE XLC EEM EFA FXI EWZ "
                        "EWJ EWY EWT EWW EWC EWG EWU VEA VWO GLD SLV GDX GDXJ USO UNG DBC TLT IEF SHY AGG BND LQD HYG JNK TIP "
                        "SDS SSO UPRO SPXU SPXL SPXS QID QLD TQQQ SQQQ SKF UYG FAZ FAS SRS URE DRV DRN TNA TZA UWM TWM DXD DDM "
                        "SDOW UDOW DIG DUG ERX ERY NUGT DUST VXX UVXY SVXY VNQ IYR OIH SMH SOXL SOXS RTH BBH IBB XBI XRT XHB "
                        "XOP XME KRE KBE ARKK JEPI SCHD".split())
SEC_FALLBACK = {"LEH": 103, "BSC": 103, "WM": 103, "WAMU": 103, "WB": 103, "MER": 103, "CFC": 103, "FNM": 103, "FRE": 103,
                "CIT": 103, "ABK": 103, "SOV": 103, "AIG": 103, "NCC": 103, "MBI": 103, "SIVB": 103, "SBNY": 103,
                "FRC": 103, "GM": 102, "CC": 102, "NT": 311}


class Stats:
    """A stock's last 252 closes and 50 volumes; eval() is True on a fresh signal (the 4 checks turn true)."""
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


class Track:
    """One signal's lot, followed from its buy to 730 days (or its delisting)."""
    __slots__ = ("sym", "sig", "gate", "sector", "dv", "buy", "px", "marks", "low", "low_day", "delisted")

    def __init__(self, sym, sig, gate, sector, dv):
        self.sym, self.sig, self.gate, self.sector, self.dv = sym, sig, gate, sector, dv
        self.buy, self.px, self.marks, self.low, self.low_day, self.delisted = None, None, [], 1.0, None, None

    def line(self):
        m = [f"{x:.4f}" for x in self.marks] + [""] * (len(HORIZONS) - len(self.marks))
        f = [self.sig.isoformat(), self.buy.isoformat() if self.buy else "", self.sym.value, str(self.sym.id),
             str(self.sector), f"{self.dv / 1e6:.1f}"] + m + [f"{self.low:.4f}", self.low_day.isoformat() if self.low_day else "",
                                                              self.delisted.isoformat() if self.delisted else ""]
        if not GATE_ONLY:
            f.append("g1" if self.gate else "g0")
        return ",".join(f)


class ComebackSignals(QCAlgorithm):
    def initialize(self):
        self.set_start_date(SIGNALS_FROM.year - 1, 1, 2)  # a year of warm-up for the 252-day highs
        self.set_end_date(END.year, END.month, END.day)
        self.set_cash(100000)  # unused: no orders
        self.universe_settings.resolution = Resolution.DAILY
        self.universe_settings.data_normalization_mode = DataNormalizationMode.ADJUSTED
        self.universe_settings.fill_forward = False
        self.spy = self.add_equity("SPY", Resolution.DAILY, fill_forward=False,
                                   data_normalization_mode=DataNormalizationMode.ADJUSTED).symbol
        self.add_universe(self.select_coarse)
        self.pool, self.pool_q, self.sectors = set(), None, {}
        self.stats, self.last_close, self.last_bar_day = {}, {}, {}
        self.spy_252, self.gate_age = deque(maxlen=252), 10 ** 9
        self.waiting, self.open, self.out = [], [], []  # tracks to buy at the next open; held; finished lines
        self.delisted = {}
        self.prev_day, self.seeded = None, False
        self.n = dict(signals=0, no_buy=0, delisted=0)

    # ---------- the pool ----------
    def _quarter(self):
        return (self.time.year, (self.time.month - 1) // 3)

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
        return list(self.pool | {t.sym for t in self.open + self.waiting})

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
        return sc or 0

    def on_securities_changed(self, changes):
        new = [s.symbol for s in changes.added_securities if s.symbol != self.spy]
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

    def _seed(self):
        self.seeded = True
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

    def _finish(self, t):
        self.open.remove(t)
        self.out.append(t.line())
        if len(self.out) >= PER_LINE:
            self._flush()

    def _flush(self):
        if self.out:
            self.log("SIG " + ";".join(self.out))
            self.out = []

    # ---------- the day ----------
    def on_data(self, data):
        if not self.seeded:
            self._seed()
        for s, dl in data.delistings.items():
            if dl.type == DelistingType.DELISTED:
                self.delisted[s] = float(dl.price) if dl.price and dl.price > 0 else self.last_close.get(s, 0.0)
        if not data.bars.contains_key(self.spy):
            return
        d = data.bars[self.spy].end_time.date()
        if d == self.prev_day:
            return
        self._gate(float(data.bars[self.spy].close))
        prev = self.prev_day
        # yesterday's signals buy at today's open
        for t in self.waiting:
            b = data.bars[t.sym] if data.bars.contains_key(t.sym) else None
            if b is None or b.open <= 0:
                self.n["no_buy"] += 1
                self.out.append(t.line())
                continue
            t.buy, t.px = d, float(b.open)
            self.open.append(t)
        self.waiting = []
        # delistings since the last day: the lot ends at the delisting price
        for s, px in self.delisted.items():
            for t in [t for t in self.open if t.sym == s]:
                m = px / t.px if t.px else 0.0
                t.delisted = d
                if m < t.low:
                    t.low, t.low_day = m, d
                t.marks += [m] * (len(HORIZONS) - len(t.marks))
                self.n["delisted"] += 1
                self._finish(t)
        self.delisted = {}
        for t in list(self.open):
            sec = self.securities[t.sym] if self.securities.contains_key(t.sym) else None
            if sec is not None and getattr(sec, "is_delisted", False):
                m = self.last_close.get(t.sym, 0.0) / t.px
                t.delisted = d
                t.marks += [m] * (len(HORIZONS) - len(t.marks))
                self.n["delisted"] += 1
                self._finish(t)
        # marks at the next open after each horizon, and the lowest close
        for t in list(self.open):
            b = data.bars[t.sym] if data.bars.contains_key(t.sym) else None
            while prev and len(t.marks) < len(HORIZONS) and (prev - t.buy).days >= HORIZONS[len(t.marks)]:
                px = float(b.open) if b is not None and b.open > 0 else self.last_close.get(t.sym, t.px)
                t.marks.append(px / t.px)
            if len(t.marks) == len(HORIZONS):
                self._finish(t)
            elif b is not None and b.close > 0 and b.close / t.px < t.low:
                t.low, t.low_day = float(b.close) / t.px, d
        # today's closes: stats and fresh signals
        gate = self.gate_age <= IDX_DAYS
        for s, b in data.bars.items():
            if s == self.spy or b is None or getattr(b, "is_fill_forward", False) or b.close <= 0:
                continue
            self.last_close[s] = float(b.close)
            st = self.stats.get(s)
            if st is None or self.last_bar_day.get(s) == b.end_time.date():
                continue
            self.last_bar_day[s] = b.end_time.date()
            st.push(float(b.close), float(b.volume))
            if st.eval() and SIGNALS_FROM <= d <= SIGNALS_TO and s in self.pool and (gate or not GATE_ONLY):
                self.waiting.append(Track(s, d, gate, self.sector(s), st.dv50()))
                self.n["signals"] += 1
        self.prev_day = d

    def on_end_of_algorithm(self):
        for t in list(self.open):
            self._finish(t)
        for t in self.waiting:
            self.out.append(t.line())
        self._flush()
        self.log(f"END {self.prev_day} signals {self.n['signals']}, no buy price {self.n['no_buy']}, "
                 f"delisted {self.n['delisted']}, from {SIGNALS_FROM} to {SIGNALS_TO}, gate only {GATE_ONLY}")
