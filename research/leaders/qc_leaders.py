"""QuantConnect Cloud survivorship-bias-free Leaders study (official QQQ, QQQ ∩ SPY and SPY holdings, 2010–2026).

Why QuantConnect: the local tests (research/leaders/leaders_review.py) use Yahoo prices on the Nasdaq-listed S&P 500 as a
proxy for QQQ. Yahoo has no prices for many delisted stocks, and the proxy is not the real Nasdaq-100 (which has no
profitability rule and holds non-S&P 500 growth stocks and foreign ADRs). QuantConnect's AlgoSeek dataset includes
delisted stocks, and its ETF-constituent universes give the official QQQ and SPY holdings from June 2009. Its terms
(section 2.6) forbid exporting the raw data, so the study runs inside QuantConnect and prints only summary tables.

How to run (QuantConnect web IDE, free tier):
  1. Create a Python project and paste this whole file into `main.py`.
  2. Set `POOL` below. Run it three times: "QQQ_ETF", "QQQ_AND_SPY", "SPY_ETF".
  3. Click Backtest. Copy the Logs tab (all of it) back into the chat or a file.

Rules, as in research/leaders/leaders.spec.md:
  - Buy on a close where stock_12m >= TH and stock_12m - index_12m >= TH (TH = +70% in the spec;
    +50%, +60%, +80% run in parallel) and the close is 15%–25% below its 252-day high of closes.
  - 12-month return = close / close 252 trading days earlier - 1. Index = QQQ (QQQ pools) or SPY (SPY pool).
  - Repeat: another buy on the same stock needs 252 trading days since its last buy (overlapping lots allowed).
    A parallel variant rebuys only after the earlier lot is sold.
  - Sell a lot on a close where stock_12m - index_12m < -25%; or at once on a delisting.
  - Trades at the next trading day's adjusted open. $200 a buy, 0.1% fee + 0.1% spread each way.
  - Benchmark: the index bought and sold with the same $200 on the same days.
  - Tax: 20% on realized gains; proceeds after tax go into the index until the end.
  - Stocks that leave the pool keep their open lots (and the sell check) until sold.
"""
from __future__ import annotations

from collections import defaultdict, deque
import datetime as dt
import math
import statistics

from AlgorithmImports import *  # noqa: F401, F403  (QuantConnect LEAN runtime)


# ===================== CONFIGURATION =====================
#   "QQQ_ETF"      : official QQQ holdings (from June 2009), against QQQ
#   "QQQ_AND_SPY"  : QQQ holdings that are also in SPY (Nasdaq-100 ∩ S&P 500), against QQQ
#   "SPY_ETF"      : official SPY holdings (S&P 500), against SPY
POOL = "QQQ_ETF"

END_DATE = dt.date(2026, 12, 11)  # LEAN clamps it to the latest cloud data
TEST_START = dt.date(2010, 1, 1)  # ETF holdings start June 2009; the first months warm up the 252-day history

THRESHOLDS = (0.50, 0.60, 0.70, 0.80)
SPEC_TH = 0.70
PULLBACK_MIN = 0.15
PULLBACK_MAX = 0.25
SELL_RS = -0.25
REPEAT_DAYS = 252  # trading days

PER_TRADE = 200.0
BUY_COST = 1.001 * 1.001   # 0.1% fee + 0.1% spread
SELL_COST = 0.999 * 0.999
TAX_RATE = 0.20
MAX_LIST_ROWS = 15  # trades listed; the free tier caps a backtest's log at 10 KB
# =========================================================

VARIANTS = [(f"RS {th * 100:+.0f}%" + (" (spec)" if th == SPEC_TH else ""), th, "cooldown") for th in THRESHOLDS]
VARIANTS.append(("RS +70%, rebuy only after sale", SPEC_TH, "after_sell"))
SPEC = VARIANTS[THRESHOLDS.index(SPEC_TH)][0]


def xirr(flows):
    """Money-weighted annual return (same bisection as research/leaders/compare_leaders_comeback.py)."""
    if len(flows) < 2:
        return None
    flows = sorted(flows, key=lambda x: x[0])
    if not (any(v < 0 for _, v in flows) and any(v > 0 for _, v in flows)):
        return None
    t0 = flows[0][0]
    if flows[-1][0] <= t0:
        return None

    def npv(r):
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


class Closes:
    """Last 253 closes of one symbol: 12-month return and distance below the 252-day high."""

    __slots__ = ("c",)

    def __init__(self):
        self.c = deque(maxlen=253)

    def push(self, close):
        if close is not None and close > 0 and not math.isnan(close):
            self.c.append(float(close))

    def ret252(self):
        return self.c[-1] / self.c[0] - 1.0 if len(self.c) == 253 else None

    def below_high(self):
        if len(self.c) < 252:
            return None
        h = max(self.c[i] for i in range(len(self.c) - 252, len(self.c)))
        return 1.0 - self.c[-1] / h if h > 0 else None


class Lot:
    __slots__ = ("ticker", "buy_date", "buy_px", "shares", "b_shares", "b_buy_px", "last_px", "peak", "missed",
                 "exit_date", "exit_px", "b_exit_px", "sold", "reason", "pending")

    def __init__(self, ticker, buy_date, buy_px, b_buy_px):
        self.ticker = ticker
        self.buy_date = buy_date
        self.buy_px = buy_px
        self.shares = PER_TRADE / (BUY_COST * buy_px)
        self.b_buy_px = b_buy_px
        self.b_shares = PER_TRADE / (BUY_COST * b_buy_px)
        self.last_px = buy_px
        self.peak = buy_px
        self.missed = 0
        self.exit_date = None
        self.exit_px = None
        self.b_exit_px = None
        self.sold = False
        self.reason = "OPEN"
        self.pending = False

    def close(self, d, px, b_px, sold, reason):
        self.exit_date, self.exit_px, self.b_exit_px = d, px, b_px
        self.sold, self.reason, self.pending = sold, reason, False

    @property
    def is_open(self):
        return self.exit_date is None

    def value(self):
        f = SELL_COST if self.sold else 1.0
        return self.shares * self.exit_px * f

    def b_value(self):
        f = SELL_COST if self.sold else 1.0
        return self.b_shares * self.b_exit_px * f


class Variant:
    """One rule set, run in parallel with the others on the same data."""

    def __init__(self, name, th, rebuy):
        self.name, self.th, self.rebuy = name, th, rebuy
        self.lots = []
        self.open_by_sym = defaultdict(list)
        self.last_buy_day = {}
        self.pending_buys = {}
        # Daily book: (date, book return, same lots in the index, index return)
        self.daily = []
        self.max_open = (0, None)


class LeadersSurvivorshipFree(QCAlgorithm):

    def initialize(self):
        self.bench_ticker = "SPY" if POOL == "SPY_ETF" else "QQQ"
        self.set_start_date(2009, 1, 2)
        self.set_end_date(END_DATE.year, END_DATE.month, END_DATE.day)
        self.set_cash(100000)
        self.universe_settings.resolution = Resolution.DAILY
        self.universe_settings.data_normalization_mode = DataNormalizationMode.ADJUSTED
        self.universe_settings.fill_forward = False
        self.bench = self.add_equity(self.bench_ticker, Resolution.DAILY, fill_forward=False,
                                     data_normalization_mode=DataNormalizationMode.ADJUSTED).symbol

        self.pool = set()
        self.pool_year = None
        self.pool_sizes = {}
        self._last_selected = set()
        self._qqq, self._qqq_year, self._spy, self._spy_year, self._spy_sent = set(), None, set(), None, False
        if POOL == "QQQ_ETF":
            self.add_universe(self.universe.etf("QQQ", self.universe_settings, self.select_etf))
        elif POOL == "SPY_ETF":
            self.add_universe(self.universe.etf("SPY", self.universe_settings, self.select_etf))
        elif POOL == "QQQ_AND_SPY":
            self.add_universe(self.universe.etf("QQQ", self.universe_settings, self.select_qqq))
            self.add_universe(self.universe.etf("SPY", self.universe_settings, self.select_spy))
        else:
            raise ValueError(f"Unknown POOL: {POOL}")

        self.closes = {}
        self.last_bar_date = {}
        self.bench_closes = Closes()
        self.bench_prev = None
        self.bench_last = None
        self.day_n = 0
        self.last_market_date = None
        self.seeded = False
        self.variants = [Variant(n, th, rb) for n, th, rb in VARIANTS]

    # ---------- universe ----------

    def _keep(self):
        return {s for v in self.variants for s, ls in v.open_by_sym.items() if any(l.is_open for l in ls)}

    def _finish(self, base):
        desired = set(base) | self._keep()
        if desired == self._last_selected:
            return Universe.UNCHANGED
        self._last_selected = desired
        return list(desired)

    def select_etf(self, constituents):
        yr = self.time.year
        if self.pool_year != yr or not self.pool:
            syms = {c.symbol for c in constituents}
            if syms:
                self.pool, self.pool_year = syms, yr
                self.pool_sizes[yr] = len(syms)
        return self._finish(self.pool)

    def _intersect(self, yr):
        if self._qqq and self._spy:
            self.pool, self.pool_year = self._qqq & self._spy, yr
            self.pool_sizes[yr] = len(self.pool)

    def select_qqq(self, constituents):
        yr = self.time.year
        if self._qqq_year != yr:
            syms = {c.symbol for c in constituents}
            if syms:
                self._qqq, self._qqq_year = syms, yr
                self._intersect(yr)
        return self._finish(self._qqq)

    def select_spy(self, constituents):
        # SPY holdings are only a membership filter here: subscribe to none of them.
        yr = self.time.year
        if self._spy_year != yr:
            syms = {c.symbol for c in constituents}
            if syms:
                self._spy, self._spy_year = syms, yr
                self._intersect(yr)
        if self._spy_sent:
            return Universe.UNCHANGED
        self._spy_sent = True
        return []

    def on_securities_changed(self, changes):
        for sec in changes.removed_securities:
            if sec.symbol != self.bench:
                self.closes.pop(sec.symbol, None)
                self.last_bar_date.pop(sec.symbol, None)
        new = [s.symbol for s in changes.added_securities if s.symbol != self.bench and s.symbol not in self.closes]
        for s in new:
            self.closes[s] = Closes()
        for i in range(0, len(new), 100):
            batch = new[i:i + 100]
            hist = self.history(batch, 260, Resolution.DAILY)
            if hist is None or hist.empty or getattr(hist.index, "nlevels", 1) < 2:
                continue
            lvl0 = set(hist.index.get_level_values(0).unique())
            for sym in batch:
                key = next((k for k in (sym, str(sym.id), str(sym)) if k in lvl0), None)
                if key is None:
                    continue
                sub = hist.loc[key]
                if "close" not in sub.columns:
                    continue
                for c in sub["close"].tolist():
                    self.closes[sym].push(float(c))
                if len(sub.index) and hasattr(sub.index[-1], "date"):
                    self.last_bar_date[sym] = sub.index[-1].date()

    # ---------- daily loop ----------

    @staticmethod
    def _bar(slice_obj, sym):
        if sym not in slice_obj.bars:
            return None
        bar = slice_obj.bars[sym]
        return None if bar is None or getattr(bar, "is_fill_forward", False) else bar

    def on_data(self, slice):
        if not self.seeded:
            self.seeded = True
            hist = self.history(self.bench, 260, Resolution.DAILY)
            if hist is not None and not hist.empty and "close" in hist.columns:
                for c in hist["close"].tolist():
                    self.bench_closes.push(float(c))
                self.bench_last = self.bench_closes.c[-1] if self.bench_closes.c else None
        today = self.time.date()
        b_bar = self._bar(slice, self.bench)

        # Delistings close every open lot of the stock at once
        if len(slice.delistings) > 0:
            b_px = float(b_bar.close) if b_bar is not None and b_bar.close > 0 else self.bench_last
            for sym, dl in slice.delistings.items():
                if dl.type != DelistingType.DELISTED:
                    continue
                px = float(dl.price) if dl.price is not None and dl.price > 0 else None
                for v in self.variants:
                    for lot in v.open_by_sym.get(sym, []):
                        if lot.is_open and b_px:
                            lot.close(today, px or lot.last_px, b_px, True, "DELISTED")

        if b_bar is None or b_bar.open <= 0 or b_bar.close <= 0 or self.last_market_date == today:
            return
        self.last_market_date = today
        self.day_n += 1
        b_open, b_close = float(b_bar.open), float(b_bar.close)
        self.bench_prev = self.bench_last
        self.bench_closes.push(b_close)
        self.bench_last = b_close

        # 1. Sells and buys queued on yesterday's close, at today's open
        for v in self.variants:
            for sym, lots in v.open_by_sym.items():
                bar = self._bar(slice, sym)
                if bar is None or bar.open <= 0:
                    continue
                for lot in lots:
                    if lot.is_open and lot.pending:
                        lot.close(today, float(bar.open), b_open, True, "RS")
            for sym, ticker in v.pending_buys.items():
                bar = self._bar(slice, sym)
                if bar is None or bar.open <= 0:
                    continue
                lot = Lot(ticker, today, float(bar.open), b_open)
                v.lots.append(lot)
                v.open_by_sym[sym].append(lot)
                v.last_buy_day[sym] = self.day_n
            v.pending_buys = {}

        # 2. Today's closes
        for sym, bar in slice.bars.items():
            if sym == self.bench or getattr(bar, "is_fill_forward", False):
                continue
            if self.last_bar_date.get(sym) == today:
                continue
            cl = self.closes.get(sym)
            if cl is not None:
                cl.push(float(bar.close))
                self.last_bar_date[sym] = today

        idx_ret = self.bench_closes.ret252()
        in_test = today >= TEST_START
        b_day_ret = (b_close / self.bench_prev - 1.0) if self.bench_prev else 0.0

        # 3. Mark open lots, record the daily book, queue sells on the RS rule
        for v in self.variants:
            pnl = base = b_pnl = b_base = 0.0
            n_open = 0
            for sym, lots in v.open_by_sym.items():
                bar = self._bar(slice, sym)
                cl = self.closes.get(sym)
                rs = None
                if bar is not None and cl is not None and idx_ret is not None:
                    r = cl.ret252()
                    rs = (r - idx_ret) if r is not None else None
                for lot in lots:
                    exited_today = lot.exit_date == today
                    if not lot.is_open and not exited_today:
                        continue
                    # Return since yesterday's mark: to today's open for lots sold today, to today's close otherwise
                    b_prev = lot.b_buy_px if lot.buy_date == today else (self.bench_prev or b_close)
                    if exited_today:
                        px, bpx = lot.exit_px, lot.b_exit_px
                    elif bar is not None and bar.close > 0:
                        px, bpx = float(bar.close), b_close
                    else:
                        px, bpx = lot.last_px, b_close
                    base += lot.shares * lot.last_px
                    pnl += lot.shares * (px - lot.last_px)
                    b_base += lot.b_shares * b_prev
                    b_pnl += lot.b_shares * (bpx - b_prev)
                    if exited_today:
                        continue
                    n_open += 1
                    if bar is not None and bar.close > 0:
                        lot.last_px = float(bar.close)
                        lot.peak = max(lot.peak, lot.last_px)
                        lot.missed = 0
                    else:
                        lot.missed += 1
                        sec = self.securities[sym] if sym in self.securities else None
                        if lot.missed >= 20 and (sec is None or sec.is_delisted or not sec.is_tradable):
                            lot.close(today, lot.last_px, b_close, True, "DELISTED")
                            continue
                    if rs is not None and rs < SELL_RS:
                        lot.pending = True
            if in_test and base > 0:
                v.daily.append((today, pnl / base, b_pnl / b_base if b_base > 0 else 0.0, b_day_ret))
            if in_test and n_open > v.max_open[0]:
                v.max_open = (n_open, today)

        # 4. Buy signals on today's close
        if not in_test or idx_ret is None:
            return
        for sym in self.pool:
            if self._bar(slice, sym) is None:
                continue
            cl = self.closes.get(sym)
            if cl is None:
                continue
            g, dd = cl.ret252(), cl.below_high()
            if g is None or dd is None or not (PULLBACK_MIN <= dd <= PULLBACK_MAX):
                continue
            for v in self.variants:
                if g < v.th or g - idx_ret < v.th:
                    continue
                last = v.last_buy_day.get(sym)
                if last is not None and self.day_n - last < REPEAT_DAYS:
                    continue
                if v.rebuy == "after_sell" and any(l.is_open for l in v.open_by_sym.get(sym, [])):
                    continue
                v.pending_buys[sym] = sym.value

    # ---------- report ----------

    def _summary(self, label, lots):
        if not lots:
            return f"| {label} | 0 | – | – | – | – | – |"
        rets = [l.value() / PER_TRADE - 1 for l in lots]
        brets = [l.b_value() / PER_TRADE - 1 for l in lots]
        s = xirr([(l.buy_date, -PER_TRADE) for l in lots] + [(l.exit_date, l.value()) for l in lots])
        b = xirr([(l.buy_date, -PER_TRADE) for l in lots] + [(l.exit_date, l.b_value()) for l in lots])
        n_del = sum(1 for l in lots if l.reason == "DELISTED")
        edge = f"{(s - b) * 100:+.1f}" if s is not None and b is not None else "–"
        return (f"| {label} | {len(lots)} ({n_del}) | {statistics.mean(rets) * 100:+.1f}% / {statistics.median(rets) * 100:+.1f}% | "
                f"{statistics.mean(brets) * 100:+.1f}% | {sum(r > 0 for r in rets) / len(rets) * 100:.0f}% / "
                f"{sum(r > q for r, q in zip(rets, brets)) / len(rets) * 100:.0f}% | "
                f"{self._p(s)} vs {self._p(b)} ({edge}) | ${sum(l.value() - PER_TRADE for l in lots):,.0f} vs "
                f"${sum(l.b_value() - PER_TRADE for l in lots):,.0f} |")

    @staticmethod
    def _p(x):
        return f"{x * 100:+.1f}%" if x is not None else "–"

    def _tax(self, lots, end_date, b_end_px):
        """After 20% tax: proceeds go into the index; index line held (tax deferred) and both sold at the end."""
        s, liq, bh, bl = [], [], [], []
        vs = vl = vb = vbl = 0.0
        bench_opens = self._bench_open_by_date
        for l in lots:
            for f in (s, liq, bh, bl):
                f.append((l.buy_date, -PER_TRADE))
            bval = l.b_shares * b_end_px
            vb += bval
            vbl += bval * SELL_COST - max(0.0, bval * SELL_COST - PER_TRADE) * TAX_RATE
            if l.sold:
                net = l.value() - max(0.0, l.value() - PER_TRADE) * TAX_RATE
                ex_open = bench_opens.get(l.exit_date) or l.b_exit_px
                rot = net / (BUY_COST * ex_open) * b_end_px
                vs += rot
                vl += rot * SELL_COST - max(0.0, rot * SELL_COST - net) * TAX_RATE
            else:
                vs += l.value()
                sold = l.value() * SELL_COST
                vl += sold - max(0.0, sold - PER_TRADE) * TAX_RATE
        for f, v in ((s, vs), (liq, vl), (bh, vb), (bl, vbl)):
            f.append((end_date, v))
        a, b, c, d = xirr(s), xirr(bh), xirr(liq), xirr(bl)
        return (f"{self._p(a)} vs {self._p(b)} ({(a - b) * 100:+.1f})" if a is not None and b is not None else "–",
                f"{self._p(c)} vs {self._p(d)} ({(c - d) * 100:+.1f})" if c is not None and d is not None else "–")

    @staticmethod
    def _risk(daily):
        if len(daily) < 60:
            return None
        rs = [x[1] for x in daily]
        rb = [x[2] for x in daily]
        rq = [x[3] for x in daily]
        n = len(rs)
        mq, ms = statistics.mean(rq), statistics.mean(rs)
        var_q = statistics.pvariance(rq)
        cov = sum((a - ms) * (q - mq) for a, q in zip(rs, rq)) / n
        beta = cov / var_q if var_q > 0 else float("nan")

        def mdd(rets):
            v = pk = 1.0
            w = 0.0
            for r in rets:
                v *= 1.0 + r
                pk = max(pk, v)
                w = min(w, v / pk - 1.0)
            return w

        years = defaultdict(lambda: [1.0, 1.0])
        for d, a, b, _ in daily:
            years[d.year][0] *= 1.0 + a
            years[d.year][1] *= 1.0 + b
        worst = sorted((v[0] - 1, y, v[1] - 1) for y, v in years.items())[:3]
        return dict(beta=beta, alpha=(ms - beta * mq) * 252,
                    r2=(cov * cov) / (statistics.pvariance(rs) * var_q) if var_q > 0 else float("nan"),
                    vol=statistics.pstdev(rs) * math.sqrt(252), b_vol=statistics.pstdev(rb) * math.sqrt(252),
                    mdd=mdd(rs), b_mdd=mdd(rb), worst=worst)

    def on_end_of_algorithm(self):
        end_date = self.time.date()
        b_end = self.bench_last or 1.0
        for v in self.variants:
            for lot in v.lots:
                if lot.is_open:
                    lot.close(end_date, lot.last_px, b_end, False, "END")
        hist = self.history(self.bench, TEST_START - dt.timedelta(days=10), self.time, Resolution.DAILY)
        self._bench_open_by_date = {}
        if hist is not None and not hist.empty:
            for idx, row in hist.iterrows():
                t = idx[-1] if isinstance(idx, tuple) else idx
                self._bench_open_by_date[t.date()] = float(row["open"])

        b = self.bench_ticker
        head = f"| Variant | Buys (delisted) | Trade avg / med | {b} avg | Win / Beat | Held XIRR vs {b} (edge) | Profit vs {b} |"
        sep = "|---|---|---|---|---|---|---|"
        L = ["", f"================ LEADERS SURVIVORSHIP-FREE ({POOL} vs {b}), {TEST_START} to {end_date} ================",
             "Pool size each January: " + ", ".join(f"{y}:{n}" for y, n in sorted(self.pool_sizes.items())),
             "", "--- 1. Variants, all buys ---", head, sep]
        for v in self.variants:
            L.append(self._summary(v.name, v.lots))

        L += ["", "--- 2. After 20% tax on realized gains (proceeds into the index) ---",
              f"| Variant | After tax, {b} unsold (edge) | After tax, both sold at end (edge) |", "|---|---|---|"]
        for v in self.variants:
            t1, t2 = self._tax(v.lots, end_date, b_end)
            L.append(f"| {v.name} | {t1} | {t2} |")

        L += ["", "--- 3. Risk: daily book (open lots, idle cash left out) ---",
              f"| Variant | Beta (R²) | Alpha a year | Volatility vs same lots in {b} | Max drawdown vs {b} lots | Peak open lots | Three worst years (vs {b} lots) |",
              "|---|---|---|---|---|---|---|"]
        for v in self.variants:
            r = self._risk(v.daily)
            if r is None:
                L.append(f"| {v.name} | – | – | – | – | {v.max_open[0]} | – |")
                continue
            worst = "; ".join(f"{y}: {a * 100:+.1f}% vs {c * 100:+.1f}%" for a, y, c in r["worst"])
            L.append(f"| {v.name} | {r['beta']:.2f} ({r['r2']:.2f}) | {r['alpha'] * 100:+.1f}% | "
                     f"{r['vol'] * 100:.0f}% vs {r['b_vol'] * 100:.0f}% | {r['mdd'] * 100:.1f}% vs {r['b_mdd'] * 100:.1f}% | "
                     f"{v.max_open[0]} ({v.max_open[1]}) | {worst} |")

        spec = next(v for v in self.variants if v.name == SPEC)
        lots = spec.lots
        L += ["", f"--- 4. {SPEC}: by buy window ---", head, sep]
        for lbl, y0, y1 in (("2010–14", 2010, 2014), ("2015–19", 2015, 2019), ("2020–22", 2020, 2022), ("2023–26", 2023, 2026)):
            L.append(self._summary(lbl, [l for l in lots if y0 <= l.buy_date.year <= y1]))
        L += ["", f"--- 5. {SPEC}: by buy year ---", head, sep]
        for y in sorted({l.buy_date.year for l in lots}):
            L.append(self._summary(str(y), [l for l in lots if l.buy_date.year == y]))

        # Concentration
        prof = defaultdict(float)
        for l in lots:
            prof[l.ticker] += l.value() - PER_TRADE
        total = sum(prof.values())
        ranked = sorted(lots, key=lambda l: l.value() - PER_TRADE, reverse=True)
        ex3 = ranked[3:]
        top = sorted(prof.items(), key=lambda x: -x[1])[:5]
        L += ["", f"--- 6. {SPEC}: concentration and giveback ---"]
        if total > 0:
            L.append(f"Total profit ${total:,.0f}; top stocks: " + ", ".join(f"{t} ${p:,.0f} ({p / total * 100:.0f}%)" for t, p in top))
        L += [head, sep, self._summary("Without the 3 best trades", ex3)]
        if top:
            L.append(self._summary(f"Without {top[0][0]}", [l for l in lots if l.ticker != top[0][0]]))
        sold = [l for l in lots if l.reason == "RS"]
        big = [l for l in sold if l.peak / l.buy_px - 1 >= 0.5]
        if sold:
            fp = sorted(l.exit_px / l.peak - 1 for l in sold)
            L.append(f"Sold by RS: {len(sold)}; fall from peak to sale median {statistics.median(fp) * 100:+.1f}% (worst {fp[0] * 100:+.1f}%)")
        if big:
            L.append(f"Lots up 50%+ at peak: {len(big)}; median peak {statistics.median(l.peak / l.buy_px - 1 for l in big) * 100:+.1f}%, "
                     f"median at sale {statistics.median(l.exit_px / l.buy_px - 1 for l in big) * 100:+.1f}%")

        L += ["", f"--- 7. {SPEC}: first {MAX_LIST_ROWS} trades ---"]
        for l in lots[:MAX_LIST_ROWS]:
            L.append(f"  {l.buy_date} -> {l.exit_date} {l.reason:8s} {l.ticker:6s} ret={(l.value() / PER_TRADE - 1) * 100:+7.1f}% "
                     f"{b}={(l.b_value() / PER_TRADE - 1) * 100:+6.1f}% peak={(l.peak / l.buy_px - 1) * 100:+7.1f}%")
        chunk = []
        for line in L:  # log in ~3,500-character pieces, never splitting a line
            if chunk and sum(len(x) + 1 for x in chunk) + len(line) > 3500:
                self.log("\n".join(chunk))
                chunk = []
            chunk.append(line)
        if chunk:
            self.log("\n".join(chunk))
