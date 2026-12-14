"""Exact Python port of STL's Comeback engine plus 2-beatdown, deep-drawdown, regime, budget, and Trend+Bear tests.

Mirrors backend/src/StrategyTradingLab.Api/Engine/ComebackRules.cs, BuyWindow.cs, RulesRunner.cs,
BacktestLine.cs, and research/backtest/Program.cs (Repeat). Validated against research/out/comeback-*-draws*.md.
"""
from __future__ import annotations

import bisect
import csv
import datetime as dt
import math
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
PRICE_DIR = HERE / 'data' / 'prices'

FEE_PCT = 0.1
SPREAD_PCT = 0.1


@dataclass(frozen=True)
class Bar:
    date: dt.date
    open: float
    high: float
    low: float
    close: float  # split- and dividend-adjusted close (matches Program.cs f[5])
    volume: float


@dataclass(frozen=True)
class Trade:
    symbol: str
    signal_date: dt.date
    fill_date: dt.date
    fill_open: float
    signal_close: float
    leg: int
    dd_at_signal: float  # % below 252d high on signal date (negative, e.g. -35.2)
    max_dd_before_signal: float  # deepest % below 252d high in the 90d window before signal
    reclaimed_sma200_before_leg: bool
    reclaimed_high_before_leg: bool


def safe_fname(symbol: str) -> str:
    return symbol.replace('^', '_IDX_').replace('/', '_')


_BAR_CACHE: dict[str, list[Bar] | None] = {}


def _read_csv_bars(symbol: str) -> list[Bar] | None:
    p = PRICE_DIR / f'{safe_fname(symbol)}.csv'
    if not p.exists():
        return None
    bars: list[Bar] = []
    with open(p, newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            bars.append(
                Bar(
                    date=dt.date.fromisoformat(r['date']),
                    open=float(r['open']),
                    high=float(r['high']),
                    low=float(r['low']),
                    close=float(r['adj']),
                    volume=float(r['volume']),
                )
            )
    return bars


def load_bars(symbol: str) -> list[Bar] | None:
    if symbol in _BAR_CACHE:
        return _BAR_CACHE[symbol]
    bars = _read_csv_bars(symbol)
    if bars is None:
        _BAR_CACHE[symbol] = None
        return None
    # Match trend-bear.spec.md: splice scaled ^NDX before QQQ's first day (1999-03-10) so 2000 has full warm-up.
    if symbol == 'QQQ' and bars:
        ndx = _read_csv_bars('^NDX')
        if ndx:
            first_q = bars[0]
            match = next((b for b in ndx if b.date == first_q.date), None)
            if match and match.close > 0:
                scale = first_q.close / match.close
                prefix = [
                    Bar(b.date, b.open * scale, b.high * scale, b.low * scale, b.close * scale, b.volume)
                    for b in ndx
                    if b.date < first_q.date
                ]
                bars = prefix + bars
    _BAR_CACHE[symbol] = bars
    return bars


# ---------- Indicators (Indicators.cs) ----------

def sma(values: list[float], days: int) -> list[float | None]:
    n = len(values)
    out: list[float | None] = [None] * n
    s = 0.0
    for i, v in enumerate(values):
        s += v
        if i >= days:
            s -= values[i - days]
        if i >= days - 1:
            out[i] = s / days
    return out


def rolling_extreme(values: list[float], days: int, want_max: bool) -> list[float | None]:
    n = len(values)
    out: list[float | None] = [None] * n
    dq: deque[int] = deque()
    for i, v in enumerate(values):
        if want_max:
            while dq and values[dq[-1]] <= v:
                dq.pop()
        else:
            while dq and values[dq[-1]] >= v:
                dq.pop()
        dq.append(i)
        if dq[0] <= i - days:
            dq.popleft()
        if i >= days - 1:
            out[i] = values[dq[0]]
    return out


def pct_from(val: float, ref: float) -> float:
    return (val / ref - 1.0) * 100.0


# ---------- Precomputed indicators per symbol ----------

@dataclass
class Precomputed:
    bars: list[Bar]
    dates: list[dt.date]
    close: list[float]
    sma200: list[float | None]
    high252: list[float | None]
    low90: list[float | None]
    vol5: list[float | None]
    vol50: list[float | None]


_PRE_CACHE: dict[str, Precomputed | None] = {}


def get_precomputed(symbol: str) -> Precomputed | None:
    if symbol in _PRE_CACHE:
        return _PRE_CACHE[symbol]
    bars = load_bars(symbol)
    if not bars:
        _PRE_CACHE[symbol] = None
        return None
    closes = [b.close for b in bars]
    vols = [b.volume for b in bars]
    pre = Precomputed(
        bars=bars,
        dates=[b.date for b in bars],
        close=closes,
        sma200=sma(closes, 200),
        high252=rolling_extreme(closes, 252, True),
        low90=rolling_extreme(closes, 90, False),
        vol5=sma(vols, 5),
        vol50=sma(vols, 50),
    )
    _PRE_CACHE[symbol] = pre
    return pre


# ---------- Index regime helper ----------

@dataclass
class IndexRegime:
    dates: list[dt.date]
    below_sma200: list[bool]
    below_sma200_90d: list[bool]
    dd15_now: list[bool]
    dd15_90d: list[bool]
    dd20_90d: list[bool]
    dd_pct: list[float]

    def at(self, d: dt.date) -> dict[str, bool | float]:
        i = bisect.bisect_right(self.dates, d) - 1
        if i < 0:
            return dict(
                below_sma200=False,
                below_sma200_90d=False,
                dd15_now=False,
                dd15_90d=False,
                dd20_90d=False,
                dd_pct=0.0,
            )
        return dict(
            below_sma200=self.below_sma200[i],
            below_sma200_90d=self.below_sma200_90d[i],
            dd15_now=self.dd15_now[i],
            dd15_90d=self.dd15_90d[i],
            dd20_90d=self.dd20_90d[i],
            dd_pct=self.dd_pct[i],
        )


_REGIME_CACHE: dict[str, IndexRegime] = {}


def get_index_regime(bench_symbol: str) -> IndexRegime:
    if bench_symbol in _REGIME_CACHE:
        return _REGIME_CACHE[bench_symbol]
    pre = get_precomputed(bench_symbol)
    assert pre is not None, f'Missing benchmark {bench_symbol}'
    n = len(pre.bars)
    below = [False] * n
    below_90 = [False] * n
    dd15_now = [False] * n
    dd15_90 = [False] * n
    dd20_90 = [False] * n
    dd_pct = [0.0] * n
    last_below = -10**9
    last_dd15 = -10**9
    last_dd20 = -10**9
    for i in range(n):
        c = pre.close[i]
        s200 = pre.sma200[i]
        h252 = pre.high252[i]
        if s200 is not None and c < s200:
            below[i] = True
            last_below = i
        if h252 is not None and h252 > 0:
            dd = pct_from(c, h252)
            dd_pct[i] = dd
            if dd <= -15.0:
                dd15_now[i] = True
                last_dd15 = i
            if dd <= -20.0:
                last_dd20 = i
        below_90[i] = (i - last_below) <= 90
        dd15_90[i] = (i - last_dd15) <= 90
        dd20_90[i] = (i - last_dd20) <= 90
    reg = IndexRegime(pre.dates, below, below_90, dd15_now, dd15_90, dd20_90, dd_pct)
    _REGIME_CACHE[bench_symbol] = reg
    return reg


# ---------- Core Comeback signal generator ----------

def _from_above(closes: list[float], vol50: list[float | None], i: int, lowest: float, buy_line: float, limit: float, low_days: int) -> bool:
    v50 = vol50[i]
    if v50 is None or v50 <= 0 or closes[i] < buy_line or closes[i] > limit:
        return False
    stop = max(-1, i - low_days)
    for k in range(i - 1, stop, -1):
        ck = closes[k]
        if ck > limit:
            return True
        if ck < buy_line or ck <= lowest:
            return False
    return False


def _deepest_dd_in_window(closes: list[float], high252: list[float | None], i: int, lookback: int = 90) -> float:
    best = 0.0
    for k in range(max(0, i - lookback), i + 1):
        h = high252[k]
        if h and h > 0:
            dd = pct_from(closes[k], h)
            if dd < best:
                best = dd
    return best


from functools import lru_cache


@lru_cache(maxsize=None)
def generate_comeback_trades(
    symbol: str,
    start: dt.date,
    end: dt.date,
    *,
    drawdown_pct: float = 30.0,
    below_sma200: bool = True,
    candidate_days: int = 90,
    low_days: int = 90,
    above_low_pct: float = 10.0,
    max_chase_pct: float = 12.0,
    volume_ratio: float = 1.2,
    cooldown_days: int = 10,
    max_legs: int = 4,
    mode: str = 'standard',
    # Modes:
    # - 'standard': exact port of ComebackRules + Repeat (legs 1..max_legs)
    # - 'same_bear_no_sma200': virtual leg 1 resets if stock closes >= sma200 before leg 2 fires; buys legs 2..max_legs
    # - 'same_bear_no_high': virtual leg 1 resets if stock closes >= pre-leg1 52w high before leg 2 fires; buys legs 2..max_legs
    # - 'two_drops_no_turn1': 1st beatdown (-dd% & <sma200), +10% bounce (no volume needed), 2nd beatdown (-dd% from bounce peak & <sma200), then turn buys (up to max_legs-1 buys; reset_on_sma200 controls whether reclaiming sma200 resets)
    reset_on_sma200: bool = False,
) -> tuple[list[Trade], bool]:
    """Generate all signal/fill trades for one stock in [start, end].

    Returns (trades, sat_out).
    """
    pre = get_precomputed(symbol)
    if pre is None:
        return [], True

    # Clip to <= end (exact match to BacktestSimulator.RunPeriod).
    end_idx = bisect.bisect_right(pre.dates, end)
    if end_idx == 0:
        return [], True

    # Warm-up check: 15 months before start + 7 days slack (BacktestPeriods.WarmUpMonths=15, WarmUpSlackDays=7).
    y, mo = divmod(start.month - 1 - 15, 12)
    warm = dt.date(start.year + y, mo + 1, 1)
    if pre.dates[0] > warm + dt.timedelta(days=7) or pre.dates[end_idx - 1] < start:
        return [], True

    closes = pre.close
    dates = pre.dates
    bars = pre.bars
    sma200 = pre.sma200
    high252 = pre.high252
    low90 = pre.low90
    vol5 = pre.vol5
    vol50 = pre.vol50

    # Precompute candidate[i] (exact match to ComebackRules.Candidates).
    cand = [False] * end_idx
    last_beaten = -10**9
    for i in range(end_idx):
        h = high252[i]
        s = sma200[i]
        if h is not None and pct_from(closes[i], h) <= -drawdown_pct and (not below_sma200 or (s is not None and closes[i] < s)):
            last_beaten = i
        cand[i] = (i - last_beaten) <= candidate_days

    start_idx = bisect.bisect_left(dates, start, 0, end_idx)
    if start_idx >= end_idx:
        return [], True

    min_history = max(252, low_days)

    if mode == 'two_drops_no_turn1':
        return _run_two_drops_no_turn1(
            symbol, bars, dates, closes, sma200, high252, low90, vol5, vol50,
            start_idx, end_idx, min_history,
            drawdown_pct, below_sma200, candidate_days, low_days,
            above_low_pct, max_chase_pct, volume_ratio, cooldown_days,
            max_buys=max(1, max_legs - 1), reset_on_sma200=reset_on_sma200,
        ), False

    # Exact state machine matching RulesRunner + BuyWindow + Repeat (and same-bear reset variants).
    trades: list[Trade] = []
    previous_status: str | None = None
    previous_step: int | None = None
    pending_buy = False
    pending_is_real_buy = False
    steps_bought = 0  # leg count within current cycle (or overall for standard)
    real_buys = 0  # actual buys counted for same-bear modes (legs >= 2)
    max_real_buys = max(1, max_legs - 1)
    last_buy_day: dt.date | None = None
    cooldown_until: dt.date | None = None

    # Repeat state
    bought_on: dt.date | None = None
    beaten_again = False
    peak = 0.0
    anchor_high252 = 0.0
    reclaimed_sma200 = False
    reclaimed_high = False

    same_bear_mode = mode in ('same_bear_no_sma200', 'same_bear_no_high')

    for i in range(start_idx, end_idx):
        today = dates[i]
        acted_now = pending_buy
        if pending_buy:
            steps_bought += 1
            if pending_is_real_buy:
                real_buys += 1
            last_buy_day = today
            cooldown_until = today + dt.timedelta(days=cooldown_days) if cooldown_days > 0 else None
            pending_buy = False
            pending_is_real_buy = False

        if i + 1 < min_history:
            previous_status = 'NotEnoughData'
            previous_step = None
            continue

        cooling = cooldown_until is not None and today < cooldown_until
        has_pos = steps_bought > 0
        full = (real_buys >= max_real_buys) if same_bear_mode else (steps_bought >= max_legs)

        # Update Repeat / same-bear state when tracking a prior leg.
        if has_pos and not full:
            c = closes[i]
            if bought_on != last_buy_day:
                bought_on = last_buy_day
                beaten_again = False
                peak = c
                reclaimed_sma200 = False
                reclaimed_high = False
                if steps_bought == 1:
                    anchor_high252 = high252[i] or c
            if last_buy_day is not None and today > last_buy_day:
                if c > peak:
                    peak = c
                s200 = sma200[i]
                if s200 is not None and c >= s200:
                    reclaimed_sma200 = True
                if anchor_high252 > 0 and c >= anchor_high252:
                    reclaimed_high = True
                # Same-bear reset: reclaiming SMA 200 (or old 52w high) ends the bear, resetting bear leg to 0.
                if mode == 'same_bear_no_sma200' and reclaimed_sma200:
                    steps_bought = 0
                    has_pos = False
                    bought_on = None
                    beaten_again = False
                    peak = 0.0
                    reclaimed_sma200 = False
                    reclaimed_high = False
                elif mode == 'same_bear_no_high' and reclaimed_high:
                    steps_bought = 0
                    has_pos = False
                    bought_on = None
                    beaten_again = False
                    peak = 0.0
                    reclaimed_sma200 = False
                    reclaimed_high = False
                else:
                    if (not below_sma200 or (s200 is not None and c < s200)) and c <= peak * (1.0 - drawdown_pct / 100.0):
                        beaten_again = True

        # Inner ComebackRules.Decide (always sees HasPosition=False in Repeat when not full).
        if full:
            status = 'Holding'
        else:
            lowest = low90[i]
            h252 = high252[i]
            s200 = sma200[i]
            if lowest is None or h252 is None or s200 is None:
                inner_status = 'NotCandidate'
            else:
                price = closes[i]
                buy_line = lowest * (1.0 + above_low_pct / 100.0)
                limit = lowest * (1.0 + (above_low_pct + max_chase_pct) / 100.0)
                from_above = _from_above(closes, vol50, i, lowest, buy_line, limit, low_days)
                v5, v50 = vol5[i], vol50[i]
                vol_ok = v5 is not None and v50 is not None and v50 > 0 and (v5 / v50) >= volume_ratio
                up_ok = i >= 1 and closes[i - 1] > 0 and closes[i] > closes[i - 1]
                entry_ok = (price >= buy_line) and (from_above or vol_ok) and (price > limit or up_ok)
                extended = price > limit
                is_cand = cand[i]
                if not is_cand:
                    inner_status = 'SignalEnded' if (previous_status == 'BuySignal' and not acted_now) else 'NotCandidate'
                elif cooling or acted_now:
                    inner_status = 'Watching'
                elif entry_ok and extended:
                    inner_status = 'SignalEnded' if previous_status in ('BuySignal', 'SignalEnded') else 'Watching'
                elif entry_ok:
                    inner_status = 'BuySignal'
                else:
                    inner_status = 'SignalEnded' if previous_status == 'BuySignal' else 'Watching'

            if not has_pos:
                status = inner_status
            else:
                if beaten_again and inner_status == 'BuySignal':
                    status = 'BuySignal'
                else:
                    status = 'Holding'

        step = (steps_bought + 1) if status == 'BuySignal' else None
        if step is not None and not same_bear_mode:
            step = min(step, max_legs)
        new_buy = step is not None and (
            previous_status != 'BuySignal' or previous_step != step or (acted_now and not cooling)
        )
        previous_status = status
        previous_step = step

        if new_buy:
            pending_buy = True
            pending_is_real_buy = (step >= 2) if same_bear_mode else True
            if i + 1 < end_idx:
                fill_bar = bars[i + 1]
                h252 = high252[i] or closes[i]
                trades.append(
                    Trade(
                        symbol=symbol,
                        signal_date=today,
                        fill_date=fill_bar.date,
                        fill_open=fill_bar.open,
                        signal_close=closes[i],
                        leg=step,
                        dd_at_signal=pct_from(closes[i], h252),
                        max_dd_before_signal=_deepest_dd_in_window(closes, high252, i, 90),
                        reclaimed_sma200_before_leg=reclaimed_sma200 if step >= 2 else False,
                        reclaimed_high_before_leg=reclaimed_high if step >= 2 else False,
                    )
                )

    return trades, False


def _run_two_drops_no_turn1(
    symbol: str,
    bars: list[Bar],
    dates: list[dt.date],
    closes: list[float],
    sma200: list[float | None],
    high252: list[float | None],
    low90: list[float | None],
    vol5: list[float | None],
    vol50: list[float | None],
    start_idx: int,
    end_idx: int,
    min_history: int,
    drawdown_pct: float,
    below_sma200: bool,
    candidate_days: int,
    low_days: int,
    above_low_pct: float,
    max_chase_pct: float,
    volume_ratio: float,
    cooldown_days: int,
    max_buys: int,
    reset_on_sma200: bool,
) -> list[Trade]:
    """Def D: 1st -30% beatdown -> >=10% bounce (no volume required) -> 2nd -30% beatdown from bounce peak -> confirmed turn buys."""
    trades: list[Trade] = []
    # State: 0 = watching for 1st beatdown, 1 = beaten once (tracking low1 for +10% bounce),
    # 2 = bounced (tracking peak1 for 2nd -30% beatdown), 3 = beaten twice (candidate for confirmed turn).
    state = 0
    low1 = 0.0
    peak1 = 0.0
    last_beat2 = -10**9
    buys_made = 0
    cooldown_until: dt.date | None = None
    prev_buy_signal = False
    pending_buy = False
    reclaimed_sma = False

    for i in range(start_idx, end_idx):
        today = dates[i]
        acted_now = pending_buy
        if pending_buy:
            buys_made += 1
            cooldown_until = today + dt.timedelta(days=cooldown_days) if cooldown_days > 0 else None
            pending_buy = False
            # After a buy, track next beatdown from post-buy peak (state=2)
            state = 2
            peak1 = closes[i]
            last_beat2 = -10**9
            reclaimed_sma = False

        if i + 1 < min_history or buys_made >= max_buys:
            prev_buy_signal = False
            continue

        c = closes[i]
        h252 = high252[i]
        s200 = sma200[i]
        lowest = low90[i]
        if h252 is None or s200 is None or lowest is None:
            continue

        if state > 0 and c >= s200:
            reclaimed_sma = True
            if reset_on_sma200 and buys_made == 0:
                state = 0
                reclaimed_sma = False

        if state == 0:
            if pct_from(c, h252) <= -drawdown_pct and (not below_sma200 or c < s200):
                state = 1
                low1 = c
                reclaimed_sma = False
        elif state == 1:
            if c < low1:
                low1 = c
            elif c >= low1 * (1.0 + above_low_pct / 100.0):
                state = 2
                peak1 = c
        elif state in (2, 3):
            if c > peak1:
                peak1 = c
            if c <= peak1 * (1.0 - drawdown_pct / 100.0) and (not below_sma200 or c < s200):
                state = 3
                last_beat2 = i

        is_cand = (state == 3) and ((i - last_beat2) <= candidate_days)
        cooling = cooldown_until is not None and today < cooldown_until

        buy_line = lowest * (1.0 + above_low_pct / 100.0)
        limit = lowest * (1.0 + (above_low_pct + max_chase_pct) / 100.0)
        from_above = _from_above(closes, vol50, i, lowest, buy_line, limit, low_days)
        v5, v50 = vol5[i], vol50[i]
        vol_ok = v5 is not None and v50 is not None and v50 > 0 and (v5 / v50) >= volume_ratio
        up_ok = i >= 1 and closes[i - 1] > 0 and closes[i] > closes[i - 1]
        entry_ok = (c >= buy_line) and (from_above or vol_ok) and (c > limit or up_ok)
        extended = c > limit

        buy_signal = is_cand and not cooling and not acted_now and entry_ok and not extended
        new_buy = buy_signal and (not prev_buy_signal or (acted_now and not cooling))
        prev_buy_signal = buy_signal

        if new_buy:
            pending_buy = True
            if i + 1 < end_idx:
                fill_bar = bars[i + 1]
                trades.append(
                    Trade(
                        symbol=symbol,
                        signal_date=today,
                        fill_date=fill_bar.date,
                        fill_open=fill_bar.open,
                        signal_close=c,
                        leg=buys_made + 2,  # 2nd beatdown = leg 2
                        dd_at_signal=pct_from(c, h252),
                        max_dd_before_signal=_deepest_dd_in_window(closes, high252, i, 90),
                        reclaimed_sma200_before_leg=reclaimed_sma,
                        reclaimed_high_before_leg=False,
                    )
                )

    return trades


# ---------- Financial math (XIRR, holdings, benchmarks, fixed budget, Trend+Bear) ----------

def xirr(flows: list[tuple[dt.date, float]]) -> float | None:
    """Money-weighted annual return matching nasdaq_draws.py / MoneyWeighted.cs."""
    if len(flows) < 2:
        return None
    flows = sorted(flows, key=lambda x: x[0])
    has_neg = any(v < 0 for _, v in flows)
    has_pos = any(v > 0 for _, v in flows)
    if not (has_neg and has_pos):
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


def shares_for(amount: float, price: float, fee_pct: float = FEE_PCT, spread_pct: float = SPREAD_PCT) -> float:
    return amount / (1.0 + fee_pct / 100.0) / (price * (1.0 + spread_pct / 100.0))


def last_close_on_or_before(symbol: str, end: dt.date) -> tuple[dt.date, float] | None:
    pre = get_precomputed(symbol)
    if pre is None:
        return None
    i = bisect.bisect_right(pre.dates, end) - 1
    if i < 0:
        return None
    return pre.dates[i], pre.close[i]


def eval_trades_unconstrained(
    trades: list[Trade],
    end: dt.date,
    per_trade: float = 200.0,
    zero_symbols: set[str] | None = None,
) -> dict:
    """Evaluate unconstrained trades (each funded with per_trade, held to end).

    If a trade's symbol is in zero_symbols, its end value is 0 (total loss).
    """
    if not trades:
        return dict(trades=0, invested=0.0, end_value=0.0, profit=0.0, irr=None, flows=[])
    zero_symbols = zero_symbols or set()
    flows: list[tuple[dt.date, float]] = []
    invested = 0.0
    end_value = 0.0
    last_day = trades[0].fill_date
    for t in trades:
        flows.append((t.fill_date, -per_trade))
        invested += per_trade
        sh = shares_for(per_trade, t.fill_open)
        if t.symbol in zero_symbols:
            val = 0.0
            lc = last_close_on_or_before(t.symbol, end)
            if lc:
                last_day = max(last_day, lc[0])
        else:
            lc = last_close_on_or_before(t.symbol, end)
            assert lc is not None
            last_day = max(last_day, lc[0])
            val = sh * lc[1]
        end_value += val
    # Valuation date: use last trading day across traded stocks (matching BacktestLine: period's last close)
    flows.append((last_day, end_value))
    irr_val = -1.0 if end_value <= 0.0 else xirr(flows)
    return dict(
        trades=len(trades),
        invested=invested,
        end_value=end_value,
        profit=end_value - invested,
        irr=irr_val,
        flows=flows,
    )


def eval_benchmark_same_days(
    buys: list[tuple[dt.date, float]],
    end: dt.date,
    bench: str,
) -> dict:
    """Exact match to nasdaq_draws.py's nasdaq() benchmark (0.2% cost, close on or after buy date)."""
    if not buys:
        return dict(invested=0.0, end_value=0.0, profit=0.0, irr=None)
    pre = get_precomputed(bench)
    assert pre is not None
    costs = 0.002
    units = 0.0
    flows: list[tuple[dt.date, float]] = []
    put_in = 0.0
    for d, amt in buys:
        i = bisect.bisect_left(pre.dates, d)
        i = min(i, len(pre.dates) - 1)
        day, px = pre.dates[i], pre.close[i]
        units += amt * (1.0 - costs) / px
        flows.append((day, -amt))
        put_in += amt
    last_i = bisect.bisect_right(pre.dates, end) - 1
    last_day, last_px = pre.dates[last_i], pre.close[last_i]
    val = units * last_px
    flows.append((last_day, val))
    return dict(invested=put_in, end_value=val, profit=val - put_in, irr=xirr(flows))


def eval_list_held(symbols: list[str], start: dt.date, end: dt.date, per_trade: float = 200.0) -> dict:
    """Exact match to nasdaq_draws.py's held()."""
    costs = 0.002
    flows: list[tuple[dt.date, float]] = []
    put_in = 0.0
    value = 0.0
    last = start
    for s in symbols:
        pre = get_precomputed(s)
        if pre is None:
            continue
        i0 = bisect.bisect_left(pre.dates, start)
        i1 = bisect.bisect_right(pre.dates, end) - 1
        if i0 > i1 or i0 >= len(pre.dates):
            continue
        flows.append((pre.dates[i0], -per_trade))
        put_in += per_trade
        value += per_trade * (1.0 - costs) * pre.close[i1] / pre.close[i0]
        last = max(last, pre.dates[i1])
    if not flows:
        return dict(invested=0.0, end_value=0.0, profit=0.0, irr=None)
    flows.append((last, value))
    return dict(invested=put_in, end_value=value, profit=value - put_in, irr=xirr(flows))


def eval_fixed_budget(
    trades: list[Trade],
    start: dt.date,
    end: dt.date,
    bench: str,
    *,
    budget: float = 4000.0,
    per_trade: float = 200.0,
    idle_mode: str = 'cash3',  # 'cash0', 'cash3', or 'index'
) -> dict:
    """Evaluate a strategy on a fixed initial budget deposited at `start`, counting idle money!

    - 'cash0': idle cash earns 0%.
    - 'cash3': idle cash earns 3%/yr (calendar days, matching trend-bear.spec.md).
    - 'index': idle money sits in `bench` (sold with 0.2% cost when a comeback buy fires).
    """
    pre_b = get_precomputed(bench)
    assert pre_b is not None
    i0 = bisect.bisect_left(pre_b.dates, start)
    i1 = bisect.bisect_right(pre_b.dates, end) - 1
    cal_dates = pre_b.dates[i0:i1 + 1]
    if not cal_dates:
        return dict(trades=0, unpaid=0, budget_at_work=0.0, end_value=budget, total_irr=0.0, max_dd=0.0)

    # Sort candidate trades by fill_date, symbol
    ordered = sorted(trades, key=lambda t: (t.fill_date, t.symbol))
    trades_by_day: dict[dt.date, list[Trade]] = {}
    for t in ordered:
        trades_by_day.setdefault(t.fill_date, []).append(t)

    cash = budget if idle_mode != 'index' else 0.0
    bench_shares = shares_for(budget, pre_b.close[i0]) if idle_mode == 'index' else 0.0
    holdings: dict[str, float] = {}  # symbol -> shares
    cost_deployed = 0.0
    paid = 0
    unpaid = 0

    prev_date = cal_dates[0]
    peak_val = budget
    max_dd = 0.0
    deployed_frac_sum = 0.0
    year_start_val: dict[int, float] = {}
    year_end_val: dict[int, float] = {}

    # Pre-index prices for held symbols on demand
    sym_pre: dict[str, Precomputed] = {}

    for idx_offset, today in enumerate(cal_dates):
        b_idx = i0 + idx_offset
        b_px = pre_b.close[b_idx]

        # Accrue 3% interest on cash
        if idle_mode == 'cash3' and cash > 0 and today > prev_date:
            cash *= 1.0 + 0.03 * (today - prev_date).days / 365.0
        prev_date = today

        # Execute today's fills
        for t in trades_by_day.get(today, ()):
            avail = cash if idle_mode != 'index' else (cash + bench_shares * b_px * (1.0 - 0.002))
            if avail + 1e-6 >= per_trade:
                if idle_mode == 'index':
                    # Sell exact bench shares needed to raise per_trade net of 0.2% cost
                    need_shares = per_trade / (b_px * (1.0 - 0.002))
                    bench_shares = max(0.0, bench_shares - need_shares)
                else:
                    cash = max(0.0, cash - per_trade)
                sh = shares_for(per_trade, t.fill_open)
                holdings[t.symbol] = holdings.get(t.symbol, 0.0) + sh
                if t.symbol not in sym_pre:
                    sym_pre[t.symbol] = get_precomputed(t.symbol)  # type: ignore
                cost_deployed += per_trade
                paid += 1
            else:
                unpaid += 1

        # Daily portfolio valuation
        eq_val = 0.0
        for sym, sh in holdings.items():
            sp = sym_pre[sym]
            j = bisect.bisect_right(sp.dates, today) - 1
            if j >= 0:
                eq_val += sh * sp.close[j]
        total_val = eq_val + cash + bench_shares * b_px
        if total_val > peak_val:
            peak_val = total_val
        dd = (total_val / peak_val - 1.0) if peak_val > 0 else 0.0
        if dd < max_dd:
            max_dd = dd
        deployed_frac_sum += min(1.0, eq_val / total_val) if total_val > 0 else 0.0

        yr = today.year
        if yr not in year_start_val:
            year_start_val[yr] = total_val
        year_end_val[yr] = total_val

    years = (cal_dates[-1] - cal_dates[0]).days / 365.0
    total_irr = (total_val / budget) ** (1.0 / years) - 1.0 if years > 0 and total_val > 0 else -1.0
    # Worst calendar year return (year-end over prior year-end, first year over budget)
    worst_yr = None
    prev_yr_end = budget
    for yr in sorted(year_end_val):
        r = year_end_val[yr] / prev_yr_end - 1.0
        if worst_yr is None or r < worst_yr[1]:
            worst_yr = (yr, r)
        prev_yr_end = year_end_val[yr]

    return dict(
        trades=paid,
        unpaid=unpaid,
        cost_deployed=cost_deployed,
        budget_at_work=deployed_frac_sum / len(cal_dates),
        end_value=total_val,
        profit=total_val - budget,
        total_irr=total_irr,
        max_dd=max_dd,
        worst_yr=worst_yr,
    )


# ---------- Trend + Bear + Opportunistic Comeback Sleeve (Shared Cash) ----------

def run_trend_bear_with_comeback(
    bench: str,
    stock_trades: list[Trade],
    start: dt.date,
    end: dt.date,
    *,
    initial_budget: float = 3000.0,
    monthly_deposit: float = 500.0,
    cost_pct: float = 0.15,
    cash_rate: float = 0.03,
    sleeve_enabled: bool = False,
    sleeve_per_trade: float = 300.0,
    sleeve_max_cash_frac: float = 0.50,  # cap stock sleeve cost at fraction of total account or available cash
    sleeve_only_in_cash_regime: bool = True,  # only buy comeback stocks when Trend+Bear is holding cash (not in uptrend)
    sleeve_sell_on_uptrend: bool = False,  # if True, sell sleeve stocks when Trend+Bear enters uptrend; else hold forever
) -> dict:
    """Exact Trend + Bear spec (research/trend-bear/trend-bear.spec.md) with optional Comeback stock sleeve funded from idle cash."""
    pre_b = get_precomputed(bench)
    assert pre_b is not None
    i0 = bisect.bisect_left(pre_b.dates, start)
    i1 = bisect.bisect_right(pre_b.dates, end) - 1
    cal = pre_b.dates[i0:i1 + 1]

    # Pre-warm Trend+Bear state on history before start (matching spec Start conditions).
    state = 'trend'
    crash_sma = 0.0
    ladder = [25.0, 35.0, 40.0, 45.0, 50.0]
    steps_done = 0

    for i in range(0, i0):
        c = pre_b.close[i]
        s200 = pre_b.sma200[i]
        if s200 is None:
            continue
        if state == 'trend':
            if c <= s200 * (1.0 - 0.25):
                state = 'bear'
                crash_sma = s200
                steps_done = sum(1 for lv in ladder if c <= crash_sma * (1.0 - lv / 100.0))
        else:
            if c > s200 * (1.0 + 0.03):
                state = 'trend'
                steps_done = 0

    # If starting in bear state, ladder restarts for new budget.
    if state == 'bear':
        steps_done = 0

    trades_by_day: dict[dt.date, list[Trade]] = {}
    for t in sorted(stock_trades, key=lambda x: (x.fill_date, x.symbol)):
        trades_by_day.setdefault(t.fill_date, []).append(t)

    cash = 0.0
    idx_shares = 0.0
    stock_holdings: dict[str, float] = {}
    sym_pre: dict[str, Precomputed] = {}
    flows: list[tuple[dt.date, float]] = []
    deposited = 0.0
    sleeve_buys = 0
    sleeve_invested = 0.0

    last_month: tuple[int, int] | None = None
    prev_date = cal[0]
    peak_val = 0.0
    max_dd = 0.0
    year_vals: dict[int, tuple[float, float]] = {}  # yr -> (start_val, end_val)

    for offset, today in enumerate(cal):
        bi = i0 + offset
        c = pre_b.close[bi]
        s200 = pre_b.sma200[bi]

        # Accrue 3% cash interest
        if cash > 0 and today > prev_date:
            cash *= 1.0 + cash_rate * (today - prev_date).days / 365.0
        prev_date = today

        # Deposit on first trading day of month (initial_budget on day 0)
        ym = (today.year, today.month)
        if last_month is None:
            cash += initial_budget
            deposited += initial_budget
            flows.append((today, -initial_budget))
            last_month = ym
        elif ym != last_month:
            cash += monthly_deposit
            deposited += monthly_deposit
            flows.append((today, -monthly_deposit))
            last_month = ym

        # Trend + Bear daily step (at close)
        in_uptrend = False
        if s200 is not None:
            if state == 'trend':
                # 1) Sell if below SMA by 3%
                if c < s200 * (1.0 - 0.03) and idx_shares > 0:
                    cash += idx_shares * c * (1.0 - cost_pct / 100.0)
                    idx_shares = 0.0
                # 2) Crash check (-25% below SMA)
                if c <= s200 * (1.0 - 0.25):
                    state = 'bear'
                    crash_sma = s200
                    steps_done = 0
                    for lv in ladder:
                        if c <= crash_sma * (1.0 - lv / 100.0):
                            rem = len(ladder) - steps_done
                            if cash > 0 and rem > 0:
                                amt = cash / rem
                                idx_shares += amt * (1.0 - cost_pct / 100.0) / c
                                cash -= amt
                            steps_done += 1
                # 3) Buy if uptrend (+3% to +20% above SMA)
                elif s200 * 1.03 < c <= s200 * 1.20:
                    in_uptrend = True
                    if sleeve_sell_on_uptrend and stock_holdings:
                        for sym, sh in list(stock_holdings.items()):
                            sp = sym_pre[sym]
                            j = bisect.bisect_right(sp.dates, today) - 1
                            if j >= 0:
                                cash += sh * sp.close[j] * (1.0 - 0.002)
                        stock_holdings.clear()
                    if cash > 0:
                        idx_shares += cash * (1.0 - cost_pct / 100.0) / c
                        cash = 0.0
            else:
                # Bear state: check if bear ends (> +3% above today's SMA)
                if c > s200 * 1.03:
                    state = 'trend'
                    steps_done = 0
                    if c <= s200 * 1.20:
                        in_uptrend = True
                        if sleeve_sell_on_uptrend and stock_holdings:
                            for sym, sh in list(stock_holdings.items()):
                                sp = sym_pre[sym]
                                j = bisect.bisect_right(sp.dates, today) - 1
                                if j >= 0:
                                    cash += sh * sp.close[j] * (1.0 - 0.002)
                            stock_holdings.clear()
                        if cash > 0:
                            idx_shares += cash * (1.0 - cost_pct / 100.0) / c
                            cash = 0.0
                else:
                    # Ladder rungs
                    while steps_done < len(ladder) and c <= crash_sma * (1.0 - ladder[steps_done] / 100.0):
                        rem = len(ladder) - steps_done
                        if cash > 0 and rem > 0:
                            amt = cash / rem
                            idx_shares += amt * (1.0 - cost_pct / 100.0) / c
                            cash -= amt
                        steps_done += 1
                    # After 5th step, deposits bought immediately
                    if steps_done >= len(ladder) and cash > 0:
                        idx_shares += cash * (1.0 - cost_pct / 100.0) / c
                        cash = 0.0

        # Opportunistic Comeback sleeve funded from available cash
        if sleeve_enabled and (not sleeve_only_in_cash_regime or not in_uptrend):
            day_trades = trades_by_day.get(today, ())
            if day_trades and cash >= sleeve_per_trade:
                # Current account value for sleeve cap check
                eq_val = 0.0
                for sym, sh in stock_holdings.items():
                    sp = sym_pre[sym]
                    j = bisect.bisect_right(sp.dates, today) - 1
                    if j >= 0:
                        eq_val += sh * sp.close[j]
                acct_val = cash + idx_shares * c + eq_val
                for t in day_trades:
                    if cash < sleeve_per_trade:
                        break
                    if eq_val + sleeve_per_trade > acct_val * sleeve_max_cash_frac:
                        break
                    cash -= sleeve_per_trade
                    sh = shares_for(sleeve_per_trade, t.fill_open)
                    stock_holdings[t.symbol] = stock_holdings.get(t.symbol, 0.0) + sh
                    if t.symbol not in sym_pre:
                        sym_pre[t.symbol] = get_precomputed(t.symbol)  # type: ignore
                    eq_val += sleeve_per_trade
                    sleeve_buys += 1
                    sleeve_invested += sleeve_per_trade

        # Daily valuation & drawdown
        eq_val = 0.0
        for sym, sh in stock_holdings.items():
            sp = sym_pre[sym]
            j = bisect.bisect_right(sp.dates, today) - 1
            if j >= 0:
                eq_val += sh * sp.close[j]
        total_val = cash + idx_shares * c + eq_val
        if total_val > peak_val:
            peak_val = total_val
        if peak_val > 0:
            dd = total_val / peak_val - 1.0
            if dd < max_dd:
                max_dd = dd

    flows.append((cal[-1], total_val))
    return dict(
        deposited=deposited,
        end_value=total_val,
        profit=total_val - deposited,
        irr=xirr(flows),
        max_dd=max_dd,
        sleeve_buys=sleeve_buys,
        sleeve_invested=sleeve_invested,
        final_sleeve_value=eq_val,
    )
