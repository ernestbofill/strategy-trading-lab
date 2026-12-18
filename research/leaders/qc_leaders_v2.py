"""QuantConnect Cloud survivorship-bias-free Leaders v2 study (official QQQ ∩ SPY holdings, 2010–2026).

Follow-up to `research/leaders/qc_leaders.py` and `research/out/leaders-v2.md`.
Tests asymmetric tax-aware exits, market-regime pause (`QQQ >= SMA 200`), open-lot caps,
weakest-laggard replacement (`RS 12m < 0`), and true `Leaves QQQ ∩ SPY` exits on the official
ETF-constituent holdings with delisted stocks included.

How to run (QuantConnect web IDE, free tier):
  1. Create a Python project and paste this whole file into `main.py`.
  2. Default `POOL = "QQQ_AND_SPY"` (also accepts `"QQQ_ETF"` or `"SPY_ETF"`).
  3. Click Backtest. Copy the Logs tab (~5 KB, fits in free-tier 10 KB cap) back into the chat.

Tax models reported:
  - `4yCF` (Spanish IRPF ahorro): calendar-year 20% tax with FIFO 4-year loss carryforward,
    paid from rotated index shares at calendar year-end; both index-unsold and both-sold-at-end.
  - `NoOff`: v1 flat 20% per winning sale with $0 credit for losses (for 1:1 comparison with `qc-leaders.md`).
"""
from __future__ import annotations

from collections import Counter, defaultdict, deque
import datetime as dt
import math
import statistics

from AlgorithmImports import *  # noqa: F401, F403  (QuantConnect LEAN runtime)


# ===================== CONFIGURATION =====================
POOL = "QQQ_AND_SPY"  # "QQQ_AND_SPY" (recommended), "QQQ_ETF", or "SPY_ETF"

END_DATE = dt.date(2026, 12, 17)  # LEAN clamps to latest cloud data
TEST_START = dt.date(2010, 1, 1)

TH = 0.70
PULLBACK_MIN = 0.15
PULLBACK_MAX = 0.25
REPEAT_DAYS = 252  # trading days
MIN_HOLD_DAYS = 504  # ~2 trading years for 2y + < SMA 200

PER_TRADE = 200.0
BUY_COST = 1.001 * 1.001   # 0.1% fee + 0.1% spread
SELL_COST = 0.999 * 0.999
TAX_RATE = 0.20
LOSS_CARRY_YEARS = 4
# =========================================================


def xirr(flows):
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
    """Last 253 closes: 12-month return, distance below 252-day high, and SMA 200."""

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

    def sma200(self):
        if len(self.c) < 200:
            return None
        n = len(self.c)
        return sum(self.c[i] for i in range(n - 200, n)) / 200.0


class Lot:
    __slots__ = ("ticker", "sym", "buy_date", "buy_px", "buy_day_n", "shares", "b_shares", "b_buy_px",
                 "last_px", "peak", "missed", "exit_date", "exit_px", "b_exit_px", "sold", "reason", "pending")

    def __init__(self, sym, ticker, buy_date, buy_px, b_buy_px, buy_day_n):
        self.sym = sym
        self.ticker = ticker
        self.buy_date = buy_date
        self.buy_px = buy_px
        self.buy_day_n = buy_day_n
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
        self.pending = None

    def close(self, d, px, b_px, sold, reason):
        self.exit_date, self.exit_px, self.b_exit_px = d, px, b_px
        self.sold, self.reason, self.pending = sold, reason, None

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
    def __init__(self, name, stop_pct=None, winner_exit="rs", sell_rs=-0.25,
                 qqq_sma200=False, max_open=None, replace_rs=None, rebuy="cooldown"):
        self.name = name
        self.stop_pct = stop_pct
        self.winner_exit = winner_exit
        self.sell_rs = sell_rs
        self.qqq_sma200 = qqq_sma200
        self.max_open = max_open
        self.replace_rs = replace_rs
        self.rebuy = rebuy
        self.lots = []
        self.open_by_sym = defaultdict(list)
        self.last_buy_day = {}
        self.pending_buys = {}
        self.daily = []
        self.open_counts = []
        self.max_open_rec = (0, None)


VARIANTS = [
    dict(name="v1: RS < -25% (spec)", winner_exit="rs", sell_rs=-0.25),
    dict(name="RS < -50% (no stop)", winner_exit="rs", sell_rs=-0.50),
    dict(name="S-15% + RS<-50% + QQQ>=200 + max10", stop_pct=0.15, winner_exit="rs", sell_rs=-0.50, qqq_sma200=True, max_open=10),
    dict(name="S-20% + RS<-50% + QQQ>=200 + max10", stop_pct=0.20, winner_exit="rs", sell_rs=-0.50, qqq_sma200=True, max_open=10),
    dict(name="S-20% + Leave/2ySMA + QQQ>=200 + max10", stop_pct=0.20, winner_exit="leave_or_sma200_after", qqq_sma200=True, max_open=10),
    dict(name="Leave QQQnSPY (no stop)", winner_exit="leave"),
    dict(name="Leave QQQnSPY + 1/stock", winner_exit="leave", rebuy="after_sell"),
    dict(name="Leave + QQQ>=200 + max10 (repl<0)", winner_exit="leave", qqq_sma200=True, max_open=10, replace_rs=0.0),
    dict(name="Leave + QQQ>=200 + max12 (repl<0)", winner_exit="leave", qqq_sma200=True, max_open=12, replace_rs=0.0),
    dict(name="Hold forever", winner_exit="hold"),
]


class LeadersV2SurvivorshipFree(QCAlgorithm):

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
        self.variants = [Variant(**cfg) for cfg in VARIANTS]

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
        if self._qqq_year == yr and self._spy_year == yr and self._qqq and self._spy:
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

        # 1. Execute queued sells and buys at today's open
        for v in self.variants:
            for sym, lots in v.open_by_sym.items():
                bar = self._bar(slice, sym)
                if bar is None or bar.open <= 0:
                    continue
                for lot in lots:
                    if lot.is_open and lot.pending is not None:
                        lot.close(today, float(bar.open), b_open, True, lot.pending)
            for sym, ticker in v.pending_buys.items():
                bar = self._bar(slice, sym)
                if bar is None or bar.open <= 0:
                    continue
                lot = Lot(sym, ticker, today, float(bar.open), b_open, self.day_n)
                v.lots.append(lot)
                v.open_by_sym[sym].append(lot)
                v.last_buy_day[sym] = self.day_n
            v.pending_buys = {}

        # 2. Push today's closes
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
        idx_sma = self.bench_closes.sma200()
        in_test = today >= TEST_START
        b_day_ret = (b_close / self.bench_prev - 1.0) if self.bench_prev else 0.0
        pool_ready = (self.pool_year == today.year and len(self.pool) > 0)

        # 3. Mark open lots, record daily book, evaluate exit rules
        for v in self.variants:
            pnl = base = b_pnl = b_base = 0.0
            n_open = 0
            for sym, lots in v.open_by_sym.items():
                bar = self._bar(slice, sym)
                cl = self.closes.get(sym)
                rs = None
                sv200 = cl.sma200() if cl is not None else None
                if bar is not None and cl is not None and idx_ret is not None:
                    r = cl.ret252()
                    rs = (r - idx_ret) if r is not None else None
                for lot in lots:
                    exited_today = lot.exit_date == today
                    if not lot.is_open and not exited_today:
                        continue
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

                    c_px = float(bar.close) if (bar is not None and bar.close > 0) else None
                    if c_px is None:
                        continue
                    held = self.day_n - lot.buy_day_n
                    reason = None
                    if v.stop_pct is not None and c_px <= lot.buy_px * (1.0 - v.stop_pct):
                        reason = "STOP"
                    if reason is None and v.winner_exit != "hold":
                        left_idx = (pool_ready and today.year > lot.buy_date.year and sym not in self.pool)
                        below_sma = (sv200 is not None and c_px < sv200)
                        if v.winner_exit == "rs" and rs is not None and rs < v.sell_rs:
                            reason = "RS"
                        elif v.winner_exit == "leave" and left_idx:
                            reason = "LEAVE"
                        elif v.winner_exit == "leave_or_sma200_after":
                            if left_idx:
                                reason = "LEAVE"
                            elif held >= MIN_HOLD_DAYS and below_sma:
                                reason = "SMA200"
                    if reason is not None:
                        lot.pending = reason
            if in_test and base > 0:
                v.daily.append((today, pnl / base, b_pnl / b_base if b_base > 0 else 0.0, b_day_ret))
            if in_test:
                v.open_counts.append(n_open)
                if n_open > v.max_open_rec[0]:
                    v.max_open_rec = (n_open, today)

        # 4. Buy signals on today's close
        if not in_test or idx_ret is None or not pool_ready:
            return
        regime_ok_global = (idx_sma is not None and b_close >= idx_sma)
        raw_cands = []
        for sym in self.pool:
            if self._bar(slice, sym) is None:
                continue
            cl = self.closes.get(sym)
            if cl is None:
                continue
            g, dd = cl.ret252(), cl.below_high()
            if g is None or dd is None or not (PULLBACK_MIN <= dd <= PULLBACK_MAX):
                continue
            rs = g - idx_ret
            if g < TH or rs < TH:
                continue
            raw_cands.append((sym, rs))
        if not raw_cands:
            return
        raw_cands.sort(key=lambda x: (-x[1], x[0].value))

        for v in self.variants:
            if v.qqq_sma200 and not regime_ok_global:
                continue
            active = [l for ls in v.open_by_sym.values() for l in ls if l.is_open and l.pending is None]
            cur_open = len(active)
            for sym, rs in raw_cands:
                last = v.last_buy_day.get(sym)
                if last is not None and self.day_n - last < REPEAT_DAYS:
                    continue
                if v.rebuy == "after_sell" and any(l.is_open and l.pending is None for l in v.open_by_sym.get(sym, [])):
                    continue
                if v.max_open is not None and cur_open >= v.max_open:
                    if v.replace_rs is not None:
                        scored = []
                        for l in active:
                            cl = self.closes.get(l.sym)
                            lg = cl.ret252() if cl is not None else None
                            lrs = (lg - idx_ret) if lg is not None else 0.0
                            scored.append((lrs, l))
                        scored.sort(key=lambda x: x[0])
                        if scored and scored[0][0] < v.replace_rs:
                            victim = scored[0][1]
                            victim.pending = "REPL"
                            active.remove(victim)
                            cur_open -= 1
                        else:
                            continue
                    else:
                        continue
                v.pending_buys[sym] = sym.value
                cur_open += 1

    # ---------- report ----------

    @staticmethod
    def _p(x):
        return f"{x * 100:+.1f}%" if x is not None else "–"

    @staticmethod
    def _pts(a, b):
        return f"{(a - b) * 100:+.1f}" if (a is not None and b is not None) else "–"

    def _bench_close_on_or_before(self, target_d):
        dates = self._bench_dates
        lo, hi = 0, len(dates) - 1
        ans = 0
        while lo <= hi:
            mid = (lo + hi) // 2
            if dates[mid] <= target_d:
                ans = mid
                lo = mid + 1
            else:
                hi = mid - 1
        d = dates[ans]
        return d, self._bench_close_by_date[d]

    def _taxes(self, lots, end_date, b_end_px):
        if not lots:
            return None
        buy_flows = [(l.buy_date, -PER_TRADE) for l in lots]
        vb = vbl = va_h = va_l = 0.0
        for l in lots:
            bval = l.b_shares * b_end_px
            vb += bval
            sb = bval * SELL_COST
            vbl += sb - max(0.0, sb - PER_TRADE) * TAX_RATE
            v = l.value()
            if l.sold:
                net = v - max(0.0, v - PER_TRADE) * TAX_RATE
                ex_o = self._bench_open_by_date.get(l.exit_date) or l.b_exit_px
                rot = net / (BUY_COST * ex_o) * b_end_px
                va_h += rot
                sr = rot * SELL_COST
                va_l += sr - max(0.0, sr - net) * TAX_RATE
            else:
                va_h += v
                so = v * SELL_COST
                va_l += so - max(0.0, so - PER_TRADE) * TAX_RATE

        # Spanish 4y FIFO loss carryforward
        sold_by_yr = defaultdict(list)
        for l in lots:
            if l.sold:
                sold_by_yr[l.exit_date.year].append(l)
        yrs = sorted(sold_by_yr.keys())
        rot_sh = rot_cb = 0.0
        carry = []
        extra = []
        for yr in (range(min(yrs), end_date.year + 1) if yrs else []):
            carry = [[ly, rem] for ly, rem in carry if yr - ly <= LOSS_CARRY_YEARS]
            yr_net = 0.0
            for l in sold_by_yr.get(yr, ()):
                p = l.value()
                ex_o = self._bench_open_by_date.get(l.exit_date) or l.b_exit_px
                rot_sh += p / (BUY_COST * ex_o)
                rot_cb += p
                yr_net += p - PER_TRADE
            if yr_net < 0:
                carry.append([yr, -yr_net])
            elif yr_net > 0:
                taxable = yr_net
                for item in carry:
                    if taxable <= 0:
                        break
                    use = min(item[1], taxable)
                    item[1] -= use
                    taxable -= use
                carry = [c for c in carry if c[1] > 1e-9]
                if taxable > 0:
                    due = taxable * TAX_RATE
                    sd, spx = self._bench_close_on_or_before(min(dt.date(yr, 12, 31), end_date))
                    rv = rot_sh * spx
                    if rv >= due and rot_sh > 0:
                        frac = due / rv
                        rot_sh *= (1.0 - frac)
                        rot_cb *= (1.0 - frac)
                    else:
                        extra.append((sd, -due))

        open_v = sum(l.value() for l in lots if not l.sold)
        open_s = sum(l.value() * SELL_COST for l in lots if not l.sold)
        open_c = sum(PER_TRADE for l in lots if not l.sold)
        rv_end = rot_sh * b_end_px
        rs_end = rv_end * SELL_COST
        rem_cf = sum(rem for ly, rem in carry if end_date.year - ly <= LOSS_CARRY_YEARS)
        fin_tax = max(0.0, (open_s - open_c) + (rs_end - rot_cb) - rem_cf) * TAX_RATE
        vb_h = open_v + rv_end
        vb_l = open_s + rs_end - fin_tax

        return dict(
            bh=xirr(buy_flows + [(end_date, vb)]),
            bl=xirr(buy_flows + [(end_date, vbl)]),
            ah=xirr(buy_flows + [(end_date, va_h)]),
            al=xirr(buy_flows + [(end_date, va_l)]),
            cfh=xirr(buy_flows + extra + [(end_date, vb_h)]),
            cfl=xirr(buy_flows + extra + [(end_date, vb_l)]),
            end_l=vb_l,
            end_bl=vbl,
        )

    @staticmethod
    def _risk(daily):
        if len(daily) < 60:
            return None
        rs = [x[1] for x in daily]
        rq = [x[3] for x in daily]
        n = len(rs)
        mq, ms = statistics.mean(rq), statistics.mean(rs)
        var_q = statistics.pvariance(rq)
        cov = sum((a - ms) * (q - mq) for a, q in zip(rs, rq)) / n
        beta = cov / var_q if var_q > 0 else float("nan")
        v = pk = 1.0
        mdd = 0.0
        for r in rs:
            v *= 1.0 + r
            pk = max(pk, v)
            mdd = min(mdd, v / pk - 1.0)
        years = defaultdict(lambda: 1.0)
        for d, a, _, _ in daily:
            years[d.year] *= 1.0 + a
        yr_rets = {y: val - 1.0 for y, val in years.items()}
        worst = min((val, y) for y, val in yr_rets.items())
        return dict(beta=beta, alpha=(ms - beta * mq) * 252, mdd=mdd,
                    y2022=yr_rets.get(2022), worst=worst)

    def on_end_of_algorithm(self):
        end_date = self.time.date()
        b_end = self.bench_last or 1.0
        for v in self.variants:
            for lot in v.lots:
                if lot.is_open:
                    lot.close(end_date, lot.last_px, b_end, False, "END")

        hist = self.history(self.bench, TEST_START - dt.timedelta(days=10), self.time, Resolution.DAILY)
        self._bench_open_by_date = {}
        self._bench_close_by_date = {}
        if hist is not None and not hist.empty:
            for idx, row in hist.iterrows():
                t = idx[-1] if isinstance(idx, tuple) else idx
                d = t.date()
                self._bench_open_by_date[d] = float(row["open"])
                self._bench_close_by_date[d] = float(row["close"])
        self._bench_dates = sorted(self._bench_close_by_date.keys())

        b = self.bench_ticker
        L = [
            "",
            f"=== LEADERS V2 ({POOL} vs {b}), {TEST_START} to {end_date} ===",
            "Pool size: " + ", ".join(f"{y}:{n}" for y, n in sorted(self.pool_sizes.items())),
            "",
            "--- 1. Performance & Tax (4yCF vs NoOff) ---",
            "| Variant | Buys (del/S/L/R) | Hold | Held XIRR (edge) | 4yCF U (edge) | 4yCF S (edge) | NoOff S | exNVDA 4yCF S | End $ vs bench |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
        for v in self.variants:
            lots = v.lots
            if not lots:
                L.append(f"| {v.name} | 0 | – | – | – | – | – | – | – |")
                continue
            rc = Counter(l.reason for l in lots)
            sx = xirr([(l.buy_date, -PER_TRADE) for l in lots] + [(l.exit_date, l.value()) for l in lots])
            bx = xirr([(l.buy_date, -PER_TRADE) for l in lots] + [(l.exit_date, l.b_value()) for l in lots])
            hold = statistics.mean((l.exit_date - l.buy_date).days / 365.25 for l in lots)
            tx = self._taxes(lots, end_date, b_end)
            nx = self._taxes([l for l in lots if l.ticker != "NVDA"], end_date, b_end)
            L.append(
                f"| {v.name} | {len(lots)} ({rc['DELISTED']}/{rc['STOP']}/{rc['LEAVE']}/{rc['REPL']}) | {hold:.1f}y | "
                f"{self._p(sx)} ({self._pts(sx, bx)}) | {self._p(tx['cfh'])} ({self._pts(tx['cfh'], tx['bh'])}) | "
                f"{self._p(tx['cfl'])} ({self._pts(tx['cfl'], tx['bl'])}) | {self._pts(tx['al'], tx['bl'])} | "
                f"{self._pts(nx['cfl'], nx['bl']) if nx else '–'} | ${tx['end_l']:,.0f} vs ${tx['end_bl']:,.0f} |"
            )

        L += [
            "",
            "--- 2. Risk & Book Size ---",
            "| Variant | Beta | Alpha/yr | Max DD | 2022 | Worst yr | Open avg / max | Top stock share |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for v in self.variants:
            rk = self._risk(v.daily)
            if rk is None:
                L.append(f"| {v.name} | – | – | – | – | – | – | – |")
                continue
            prof = defaultdict(float)
            for l in v.lots:
                prof[l.ticker] += l.value() - PER_TRADE
            tot = sum(prof.values())
            top = max(prof.items(), key=lambda x: x[1]) if prof else ("–", 0.0)
            top_s = f"{top[0]} {top[1] / tot * 100:.0f}%" if tot > 0 else "–"
            oavg = statistics.mean(v.open_counts) if v.open_counts else 0.0
            L.append(
                f"| {v.name} | {rk['beta']:.2f} | {rk['alpha'] * 100:+.1f}% | {rk['mdd'] * 100:+.1f}% | "
                f"{self._p(rk['y2022'])} | {rk['worst'][0] * 100:+.1f}% ({rk['worst'][1]}) | "
                f"{oavg:.1f} / {v.max_open_rec[0]} | {top_s} |"
            )

        chunk = []
        for line in L:
            if chunk and sum(len(x) + 1 for x in chunk) + len(line) > 3500:
                self.log("\n".join(chunk))
                chunk = []
            chunk.append(line)
        if chunk:
            self.log("\n".join(chunk))
