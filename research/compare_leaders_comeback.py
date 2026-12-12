"""Head-to-head comparison of Leaders (research/leaders.spec.md) vs. Comeback v2 (research-comeback/comeback.spec.md).

Runs both settled strategies (plus Comeback's until-sell contender and the Combined Leaders + Comeback book)
through one shared simulation and evaluation engine on the exact same:
  - point-in-time annual S&P 500 pools (research/data/draft-6y-refresh12m.json, split into Nasdaq vs. Non-Nasdaq)
  - adjusted daily price histories (research-comeback/data/prices/)
  - cost model ($200/trade, 0.1% fee + 0.1% spread on buy and on actual sells; 20% Spanish tax shown separately)
  - benchmark matching (QQQ / SPY bought at next-day open on each fill date, sold at next-day open on each exit date)
  - aligned trading-day repeat cooldown (252 trading days for both strategies)

Writes research/out/leaders-vs-comeback.md.
Usage: python3 research/compare_leaders_comeback.py
"""
from __future__ import annotations

import bisect
import csv
import datetime as dt
import json
import math
import statistics
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
COMEBACK_DATA = REPO / 'research-comeback' / 'data'
PRICE_DIR = COMEBACK_DATA / 'prices'
META_PATH = COMEBACK_DATA / 'meta.json'
DRAFT_PATH = HERE / 'data' / 'draft-6y-refresh12m.json'
SP500_CSV = REPO / 'backend/src/StrategyTradingLab.Api/Backtest/Data/sp500-membership.csv'
OUT_PATH = HERE / 'out' / 'leaders-vs-comeback.md'

NASDAQ_EXCHANGES = {'NMS', 'NGM', 'NCM'}
PER_TRADE = 200.0
FEE = 0.001
SPREAD = 0.001
BUY_FACTOR = (1.0 - FEE) / (1.0 + SPREAD)   # matches comeback_engine.shares_for (≈ 0.998002)
SELL_FACTOR = (1.0 - FEE) * (1.0 - SPREAD)  # 0.998001
TAX_RATE = 0.20


@dataclass
class StockSeries:
    symbol: str
    dates: list[dt.date]
    opens: list[float]
    closes: list[float]  # split- and dividend-adjusted close (adj)
    volumes: list[float]
    date_idx: dict[dt.date, int]
    high252: list[float | None]
    low90: list[float | None]
    vol5: list[float | None]
    vol50: list[float | None]
    ret252: list[float | None]
    dd252: list[float | None]  # positive fraction below 252d high, e.g. 0.20 = -20%


@dataclass
class Lot:
    strategy: str
    symbol: str
    sig_date: dt.date
    buy_i: int
    buy_date: dt.date
    buy_px: float
    shares: float
    exited: bool
    exit_i: int
    exit_date: dt.date
    exit_px: float
    proceeds: float
    b_buy_px: float
    b_exit_px: float
    b_proceeds: float
    overlapping: bool = False


def rolling_extreme(vals: list[float], n: int, want_max: bool) -> list[float | None]:
    out: list[float | None] = [None] * len(vals)
    dq: deque[int] = deque()
    for i, v in enumerate(vals):
        if want_max:
            while dq and vals[dq[-1]] <= v:
                dq.pop()
        else:
            while dq and vals[dq[-1]] >= v:
                dq.pop()
        dq.append(i)
        if dq[0] <= i - n:
            dq.popleft()
        if i >= n - 1:
            out[i] = vals[dq[0]]
    return out


def rolling_mean(vals: list[float], n: int) -> list[float | None]:
    out: list[float | None] = [None] * len(vals)
    s = 0.0
    for i, v in enumerate(vals):
        s += v
        if i >= n:
            s -= vals[i - n]
        if i >= n - 1:
            out[i] = s / n
    return out


_CACHE: dict[str, StockSeries | None] = {}


def load_series(symbol: str) -> StockSeries | None:
    if symbol in _CACHE:
        return _CACHE[symbol]
    fn = symbol.replace('^', '_IDX_').replace('/', '_')
    p = PRICE_DIR / f'{fn}.csv'
    if not p.exists():
        _CACHE[symbol] = None
        return None
    dates: list[dt.date] = []
    opens: list[float] = []
    closes: list[float] = []
    vols: list[float] = []
    with open(p, newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            dates.append(dt.date.fromisoformat(r['date']))
            opens.append(float(r['open']))
            closes.append(float(r['adj']))
            vols.append(float(r['volume']))
    if not dates:
        _CACHE[symbol] = None
        return None
    n = len(dates)
    high252 = rolling_extreme(closes, 252, True)
    low90 = rolling_extreme(closes, 90, False)
    vol5 = rolling_mean(vols, 5)
    vol50 = rolling_mean(vols, 50)
    ret252: list[float | None] = [None] * n
    dd252: list[float | None] = [None] * n
    for i in range(n):
        if i >= 252 and closes[i - 252] > 0:
            ret252[i] = closes[i] / closes[i - 252] - 1.0
        h = high252[i]
        if h is not None and h > 0:
            dd252[i] = 1.0 - closes[i] / h
    ss = StockSeries(
        symbol=symbol,
        dates=dates,
        opens=opens,
        closes=closes,
        volumes=vols,
        date_idx={d: i for i, d in enumerate(dates)},
        high252=high252,
        low90=low90,
        vol5=vol5,
        vol50=vol50,
        ret252=ret252,
        dd252=dd252,
    )
    _CACHE[symbol] = ss
    return ss


def bench_index_on_or_before(bench: StockSeries, d: dt.date) -> int:
    i = bench.date_idx.get(d)
    if i is not None:
        return i
    return bisect.bisect_right(bench.dates, d) - 1


def bench_index_on_or_after(bench: StockSeries, d: dt.date) -> int:
    i = bench.date_idx.get(d)
    if i is not None:
        return i
    return min(bisect.bisect_left(bench.dates, d), len(bench.dates) - 1)


def compute_bench_dd15_90d(bench: StockSeries) -> list[bool]:
    out = [False] * len(bench.dates)
    last_dd15 = -10**9
    for i, dd in enumerate(bench.dd252):
        if dd is not None and dd >= 0.15:
            last_dd15 = i
        out[i] = (i - last_dd15) <= 90
    return out


def xirr(flows: list[tuple[dt.date, float]]) -> float | None:
    if not flows:
        return None
    flows = sorted(flows, key=lambda x: x[0])
    t0 = flows[0][0]
    if flows[-1][0] <= t0:
        return None
    pos = sum(v for _, v in flows if v > 0)
    neg = sum(v for _, v in flows if v < 0)
    if pos <= 0 or neg >= 0:
        return None

    def npv(r: float) -> float:
        return sum(v / ((1.0 + r) ** ((d - t0).days / 365.0)) for d, v in flows)

    lo, hi = -0.999, 10.0
    if npv(lo) < 0:
        return -0.999
    while npv(hi) > 0 and hi < 10000:
        hi *= 2.0
    if npv(hi) > 0:
        return None
    for _ in range(140):
        mid = (lo + hi) / 2.0
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def load_annual_pools() -> tuple[dict[int, list[str]], dict[int, list[str]], dict]:
    d6 = json.loads(DRAFT_PATH.read_text(encoding='utf-8'))
    meta = json.loads(META_PATH.read_text(encoding='utf-8'))
    nq_by_yr: dict[int, list[str]] = {}
    sp_by_yr: dict[int, list[str]] = {}
    for k, v in sorted(d6.items()):
        yr = int(k[:4])
        nq, sp = [], []
        for item in v['eligible']:
            sym = item['symbol']
            ex = meta.get(sym, {}).get('exchange')
            if load_series(sym) is None:
                continue
            if ex in NASDAQ_EXCHANGES:
                nq.append(sym)
            elif ex is not None:
                sp.append(sym)
        nq_by_yr[yr] = sorted(set(nq))
        sp_by_yr[yr] = sorted(set(sp))
    return nq_by_yr, sp_by_yr, d6


def make_lot(
    strategy: str,
    sym: str,
    sig_date: dt.date,
    buy_i: int,
    buy_date: dt.date,
    buy_px: float,
    exited: bool,
    exit_i: int,
    exit_date: dt.date,
    exit_px: float,
    bench: StockSeries,
    overlapping: bool,
) -> Lot:
    shares = PER_TRADE * BUY_FACTOR / buy_px
    proceeds = shares * exit_px * (SELL_FACTOR if exited else 1.0)
    bi0 = bench_index_on_or_after(bench, buy_date)
    b_buy_px = bench.opens[bi0]
    b_sh = PER_TRADE * BUY_FACTOR / b_buy_px
    if exited:
        bi1 = bench_index_on_or_after(bench, exit_date)
        b_exit_px = bench.opens[bi1]
        b_proceeds = b_sh * b_exit_px * SELL_FACTOR
    else:
        bi1 = bench_index_on_or_before(bench, exit_date)
        b_exit_px = bench.closes[bi1]
        b_proceeds = b_sh * b_exit_px
    return Lot(
        strategy=strategy,
        symbol=sym,
        sig_date=sig_date,
        buy_i=buy_i,
        buy_date=buy_date,
        buy_px=buy_px,
        shares=shares,
        exited=exited,
        exit_i=exit_i,
        exit_date=exit_date,
        exit_px=exit_px,
        proceeds=proceeds,
        b_buy_px=b_buy_px,
        b_exit_px=b_exit_px,
        b_proceeds=b_proceeds,
        overlapping=overlapping,
    )


def run_leaders(
    sym_years_map: dict[str, set[int]],
    bench: StockSeries,
    start_date: dt.date,
    end_date: dt.date,
    repeat_tr_days: int = 252,
) -> list[Lot]:
    """Run settled Leaders spec: RS +70% (and gain >= 70%), 15%-25% pullback, sell RS 12m < -25%, 252 trading-day cooldown."""
    lots: list[Lot] = []
    for sym, yrs in sorted(sym_years_map.items()):
        sd = load_series(sym)
        if sd is None:
            continue
        end_idx = bisect.bisect_right(sd.dates, end_date) - 1
        if end_idx < 252 or sd.dates[end_idx] < start_date:
            continue
        start_idx = max(252, bisect.bisect_left(sd.dates, start_date, 0, end_idx + 1))

        open_lots: list[dict] = []
        last_buy_i = -10**9

        for i in range(start_idx, end_idx):
            d = sd.dates[i]
            # 1. Check exits on currently open lots (signal on close[i], execute on open[i+1])
            g = sd.ret252[i]
            bi = bench_index_on_or_before(bench, d)
            bg = bench.ret252[bi] if bi >= 252 else None
            rs = (g - bg) if (g is not None and bg is not None) else None

            still_open = []
            for ol in open_lots:
                if i >= ol['buy_i'] and rs is not None and rs < -0.25:
                    sell_i = i + 1
                    lots.append(make_lot(
                        'Leaders', sym, ol['sig_date'], ol['buy_i'], ol['buy_date'], ol['buy_px'],
                        True, sell_i, sd.dates[sell_i], sd.opens[sell_i], bench, ol['overlapping'],
                    ))
                else:
                    still_open.append(ol)
            open_lots = still_open

            # 2. Check entry if eligible in d.year
            if d.year not in yrs:
                continue
            if (i - last_buy_i) < repeat_tr_days:
                continue
            dd = sd.dd252[i]
            if g is None or dd is None or rs is None:
                continue
            if g >= 0.70 and rs >= 0.70 and 0.15 <= dd <= 0.25:
                buy_i = i + 1
                buy_date = sd.dates[buy_i]
                buy_px = sd.opens[buy_i]
                if buy_date <= end_date and buy_px > 0:
                    open_lots.append(dict(
                        sig_date=d,
                        buy_i=buy_i,
                        buy_date=buy_date,
                        buy_px=buy_px,
                        overlapping=len(open_lots) > 0,
                    ))
                    last_buy_i = buy_i

        for ol in open_lots:
            lots.append(make_lot(
                'Leaders', sym, ol['sig_date'], ol['buy_i'], ol['buy_date'], ol['buy_px'],
                False, end_idx, sd.dates[end_idx], sd.closes[end_idx], bench, ol['overlapping'],
            ))

    return sorted(lots, key=lambda l: (l.buy_date, l.symbol))


def run_comeback(
    sym_years_map: dict[str, set[int]],
    bench: StockSeries,
    bench_dd15_90d: list[bool],
    start_date: dt.date,
    end_date: dt.date,
    cooldown_mode: str = 'tr_252',  # 'tr_252', 'cal_365', 'until_sell'
    exit_cal_days: int = 548,
    label: str = 'Comeback',
) -> list[Lot]:
    """Run Comeback v2 spec with configurable repeat cooldown (252 trading days, 365 cal days, or until sell)."""
    lots: list[Lot] = []
    for sym, yrs in sorted(sym_years_map.items()):
        sd = load_series(sym)
        if sd is None:
            continue
        end_idx = bisect.bisect_right(sd.dates, end_date) - 1
        if end_idx < 252 or sd.dates[end_idx] < start_date:
            continue
        # Warm-up check matching exits_test.py: prices from at least 15m before first eligible year
        first_elig = max(start_date, dt.date(min(yrs), 1, 1))
        y, mo = divmod(first_elig.month - 1 - 15, 12)
        warm = dt.date(first_elig.year + y, mo + 1, 1)
        if sd.dates[0] > warm + dt.timedelta(days=7):
            continue

        start_idx = max(252, bisect.bisect_left(sd.dates, start_date, 0, end_idx + 1))

        open_lots: list[dict] = []
        last_buy_i = -10**9
        last_buy_date: dt.date | None = None
        prev_sig = False

        for i in range(start_idx, end_idx):
            d = sd.dates[i]

            # 1. Check exits on currently open lots (signal on close[i], execute on open[i+1])
            still_open = []
            for ol in open_lots:
                if i >= ol['buy_i'] and (d - ol['buy_date']).days >= exit_cal_days:
                    sell_i = i + 1
                    lots.append(make_lot(
                        label, sym, ol['sig_date'], ol['buy_i'], ol['buy_date'], ol['buy_px'],
                        True, sell_i, sd.dates[sell_i], sd.opens[sell_i], bench, ol['overlapping'],
                    ))
                else:
                    still_open.append(ol)
            open_lots = still_open

            # 2. Check entry if eligible in d.year
            if d.year not in yrs:
                prev_sig = False
                continue
            h = sd.high252[i]
            lo = sd.low90[i]
            v5 = sd.vol5[i]
            v50 = sd.vol50[i]
            c = sd.closes[i]
            if h is None or lo is None or v5 is None or v50 is None or v50 <= 0 or h <= 0:
                prev_sig = False
                continue
            sig = ((c / h - 1.0) <= -0.60) and (c >= lo * 1.10) and ((v5 / v50) >= 1.2)
            new_buy = sig and not prev_sig
            prev_sig = sig
            if not new_buy:
                continue
            bi = bench_index_on_or_before(bench, d)
            if bi < 0 or not bench_dd15_90d[bi]:
                continue

            buy_i = i + 1
            buy_date = sd.dates[buy_i]
            buy_px = sd.opens[buy_i]
            if buy_date > end_date or buy_px <= 0:
                continue

            if cooldown_mode == 'tr_252':
                if (i - last_buy_i) < 252:
                    continue
            elif cooldown_mode == 'cal_365':
                if last_buy_date is not None and (buy_date - last_buy_date).days < 365:
                    continue
            elif cooldown_mode == 'until_sell':
                if len(open_lots) > 0:
                    continue
            else:
                raise ValueError(cooldown_mode)

            open_lots.append(dict(
                sig_date=d,
                buy_i=buy_i,
                buy_date=buy_date,
                buy_px=buy_px,
                overlapping=len(open_lots) > 0,
            ))
            last_buy_i = buy_i
            last_buy_date = buy_date

        for ol in open_lots:
            lots.append(make_lot(
                label, sym, ol['sig_date'], ol['buy_i'], ol['buy_date'], ol['buy_px'],
                False, end_idx, sd.dates[end_idx], sd.closes[end_idx], bench, ol['overlapping'],
            ))

    return sorted(lots, key=lambda l: (l.buy_date, l.symbol))


def calendar_year_mwr(lots: list[Lot], bench: StockSeries, years: range) -> dict[int, tuple[float | None, float | None]]:
    """Money-weighted return per calendar year on active portfolio (held capital, idle cash left out)."""
    out: dict[int, tuple[float | None, float | None]] = {}
    for yr in years:
        y_start = dt.date(yr, 1, 1)
        y_end = dt.date(yr, 12, 31)
        prev_end_i = bisect.bisect_left(bench.dates, y_start) - 1
        cur_end_i = bisect.bisect_right(bench.dates, y_end) - 1
        if prev_end_i < 0 or cur_end_i <= prev_end_i:
            continue
        d0 = bench.dates[prev_end_i]
        d1 = bench.dates[cur_end_i]
        if d1.year != yr:
            continue

        s_flows: list[tuple[dt.date, float]] = []
        b_flows: list[tuple[dt.date, float]] = []
        start_val_s = 0.0
        end_val_s = 0.0
        start_val_b = 0.0
        end_val_b = 0.0

        for l in lots:
            # Active at all during yr?
            if l.buy_date > d1:
                continue
            if l.exited and l.exit_date <= d0:
                continue
            sd = load_series(l.symbol)
            assert sd is not None
            b_sh = PER_TRADE * BUY_FACTOR / l.b_buy_px

            # Opening valuation if held entering year yr
            if l.buy_date <= d0:
                si0 = bisect.bisect_right(sd.dates, d0) - 1
                if si0 >= 0:
                    start_val_s += l.shares * sd.closes[si0]
                start_val_b += b_sh * bench.closes[prev_end_i]
            else:
                s_flows.append((l.buy_date, -PER_TRADE))
                b_flows.append((l.buy_date, -PER_TRADE))

            # Closing valuation or exit during year yr
            if l.exited and l.exit_date <= d1:
                s_flows.append((l.exit_date, l.proceeds))
                b_flows.append((l.exit_date, l.b_proceeds))
            else:
                si1 = bisect.bisect_right(sd.dates, d1) - 1
                if si1 >= 0:
                    end_val_s += l.shares * sd.closes[si1]
                end_val_b += b_sh * bench.closes[cur_end_i]

        if start_val_s > 0:
            s_flows.append((d0, -start_val_s))
            b_flows.append((d0, -start_val_b))
        if end_val_s > 0:
            s_flows.append((d1, end_val_s))
            b_flows.append((d1, end_val_b))

        if not s_flows:
            out[yr] = (None, None)
            continue

        s_flows_sorted = sorted(s_flows, key=lambda x: x[0])
        span_days = (s_flows_sorted[-1][0] - s_flows_sorted[0][0]).days
        if span_days < 30:
            put_in = -sum(v for _, v in s_flows if v < 0)
            got_out = sum(v for _, v in s_flows if v > 0)
            b_put = -sum(v for _, v in b_flows if v < 0)
            b_out = sum(v for _, v in b_flows if v > 0)
            rs = (got_out / put_in - 1.0) if put_in > 0 else None
            rb = (b_out / b_put - 1.0) if b_put > 0 else None
            out[yr] = (rs, rb)
        else:
            xs = xirr(s_flows)
            xb = xirr(b_flows)
            frac = min(1.0, span_days / 365.0)
            rs = ((1.0 + xs) ** frac - 1.0) if xs is not None else None
            rb = ((1.0 + xb) ** frac - 1.0) if xb is not None else None
            out[yr] = (rs, rb)
    return out


def eval_lots(
    lots: list[Lot],
    bench: StockSeries,
    start_date: dt.date,
    end_date: dt.date,
    fallen_syms: set[str],
) -> dict:
    if not lots:
        return dict(n=0)

    b_end_i = bench_index_on_or_before(bench, end_date)
    b_end_date = bench.dates[b_end_i]
    b_end_px = bench.closes[b_end_i]

    s_flows: list[tuple[dt.date, float]] = []
    b_flows: list[tuple[dt.date, float]] = []
    rot_flows: list[tuple[dt.date, float]] = []
    rot_tax_flows: list[tuple[dt.date, float]] = []
    b_hold_flows: list[tuple[dt.date, float]] = []

    rets: list[float] = []
    b_rets: list[float] = []
    hold_days_list: list[int] = []
    tot_profit = 0.0
    tot_b_profit = 0.0
    rot_end = 0.0
    rot_tax_end = 0.0
    b_hold_end = 0.0

    for l in lots:
        s_flows.append((l.buy_date, -PER_TRADE))
        s_flows.append((l.exit_date, l.proceeds))
        b_flows.append((l.buy_date, -PER_TRADE))
        b_flows.append((l.exit_date, l.b_proceeds))

        rets.append(l.proceeds / PER_TRADE - 1.0)
        b_rets.append(l.b_proceeds / PER_TRADE - 1.0)
        hold_days_list.append(max(1, (l.exit_date - l.buy_date).days))
        tot_profit += l.proceeds - PER_TRADE
        tot_b_profit += l.b_proceeds - PER_TRADE

        b_sh = PER_TRADE * BUY_FACTOR / l.b_buy_px
        b_hold_flows.append((l.buy_date, -PER_TRADE))
        b_hold_end += b_sh * b_end_px

        rot_flows.append((l.buy_date, -PER_TRADE))
        rot_tax_flows.append((l.buy_date, -PER_TRADE))
        if l.exited:
            bi_ex = bench_index_on_or_after(bench, l.exit_date)
            b_ex_open = bench.opens[bi_ex]
            rot_end += (l.proceeds * BUY_FACTOR / b_ex_open) * b_end_px
            tax = max(0.0, l.proceeds - PER_TRADE) * TAX_RATE
            rot_tax_end += ((l.proceeds - tax) * BUY_FACTOR / b_ex_open) * b_end_px
        else:
            rot_end += l.proceeds
            rot_tax_end += l.proceeds

    rot_flows.append((b_end_date, rot_end))
    rot_tax_flows.append((b_end_date, rot_tax_end))
    b_hold_flows.append((b_end_date, b_hold_end))

    n = len(lots)
    avg_hold_yrs = statistics.mean(hold_days_list) / 365.0
    tot_cost = n * PER_TRADE
    tot_proc = sum(l.proceeds for l in lots)
    tot_b_proc = sum(l.b_proceeds for l in lots)

    # True undiscounted compound IRR/yr: solve sum(PER_TRADE * (1 + r)^t_k) = sum(proceeds)
    # Weights each trade by its actual holding duration t_k without discounting later calendar years.
    def solve_undisc_irr(pairs: list[tuple[float, float]]) -> float | None:
        if not pairs:
            return None
        target = sum(p for _, p in pairs)
        if target <= 0:
            return -0.999
        lo, hi = -0.999, 5.0
        while sum(PER_TRADE * ((1.0 + hi) ** t) for t, _ in pairs) < target and hi < 1000:
            hi *= 2.0
        for _ in range(120):
            mid = (lo + hi) / 2.0
            val = sum(PER_TRADE * ((1.0 + mid) ** t) for t, _ in pairs)
            if val < target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2.0

    undisc_irr = solve_undisc_irr([(d / 365.0, l.proceeds) for d, l in zip(hold_days_list, lots)])
    b_undisc_irr = solve_undisc_irr([(d / 365.0, l.b_proceeds) for d, l in zip(hold_days_list, lots)])

    # Equal-weight buy-year cohort IRR (annualized held IRR per calendar buy year, averaged across active buy years)
    by_yr: dict[int, list[Lot]] = defaultdict(list)
    for l in lots:
        by_yr[l.buy_date.year].append(l)

    buy_yr_irrs: list[float] = []
    buy_yr_b_irrs: list[float] = []
    buy_yr_detail: dict[int, dict] = {}
    for yr, ylots in sorted(by_yr.items()):
        ys_flows = [(l.buy_date, -PER_TRADE) for l in ylots] + [(l.exit_date, l.proceeds) for l in ylots]
        yb_flows = [(l.buy_date, -PER_TRADE) for l in ylots] + [(l.exit_date, l.b_proceeds) for l in ylots]
        max_hold = max((l.exit_date - l.buy_date).days for l in ylots)
        y_mean_ret = statistics.mean(l.proceeds / PER_TRADE - 1.0 for l in ylots)
        yb_mean_ret = statistics.mean(l.b_proceeds / PER_TRADE - 1.0 for l in ylots)
        # Only annualize cohorts with >= 90 days max hold (avoids late-2026 2-week trades blowing up annualization)
        yi = xirr(ys_flows) if max_hold >= 90 else None
        ybi = xirr(yb_flows) if max_hold >= 90 else None
        if yi is not None and ybi is not None:
            buy_yr_irrs.append(yi)
            buy_yr_b_irrs.append(ybi)
        buy_yr_detail[yr] = dict(n=len(ylots), irr=yi, b_irr=ybi, mean_ret=y_mean_ret, b_mean_ret=yb_mean_ret)

    # Calendar-year MWR (portfolio return each calendar year)
    cal_mwr = calendar_year_mwr(lots, bench, range(start_date.year, end_date.year + 1))
    active_cal_s = [v[0] for v in cal_mwr.values() if v[0] is not None]
    active_cal_b = [v[1] for v in cal_mwr.values() if v[0] is not None and v[1] is not None]
    worst_yr = min(((v[0], yr) for yr, v in cal_mwr.items() if v[0] is not None), default=(None, None))

    # Daily open-position stats
    s_i = bisect.bisect_left(bench.dates, start_date)
    e_i = bisect.bisect_right(bench.dates, end_date)
    cal_days = bench.dates[s_i:e_i]
    lots_daily = []
    stocks_daily = []
    for d in cal_days:
        open_syms = [l.symbol for l in lots if l.buy_date <= d and (d < l.exit_date if l.exited else d <= l.exit_date)]
        lots_daily.append(len(open_syms))
        stocks_daily.append(len(set(open_syms)))
    active_days = [x for x in lots_daily if x > 0]

    # Peak year buys
    yr_counts = Counter(l.buy_date.year for l in lots)
    peak_yr, peak_buys = yr_counts.most_common(1)[0]
    n_years = end_date.year - start_date.year + 1
    zero_buy_years = n_years - len(yr_counts)

    # Concentration: ex-top-3 trades
    ranked = sorted(lots, key=lambda l: l.proceeds, reverse=True)
    ex3 = ranked[3:] if len(ranked) > 3 else ranked
    ex3_s_flows = [(l.buy_date, -PER_TRADE) for l in ex3] + [(l.exit_date, l.proceeds) for l in ex3]
    ex3_b_flows = [(l.buy_date, -PER_TRADE) for l in ex3] + [(l.exit_date, l.b_proceeds) for l in ex3]
    ex3_irr = xirr(ex3_s_flows)
    ex3_b_irr = xirr(ex3_b_flows)
    ex3_mean_ret = statistics.mean(l.proceeds / PER_TRADE - 1.0 for l in ex3)

    # Break-even bankruptcy rate p*: fraction of trades going to $0 that brings mean trade value down to benchmark mean
    mean_mult = statistics.mean(l.proceeds / PER_TRADE for l in lots)
    b_mean_mult = statistics.mean(l.b_proceeds / PER_TRADE for l in lots)
    p_star = max(0.0, 1.0 - b_mean_mult / mean_mult) if mean_mult > 0 else 0.0

    # Fallen S&P 500 members (left index before 2026)
    fallen_lots = [l for l in lots if l.symbol in fallen_syms]
    fallen_mean_ret = statistics.mean(l.proceeds / PER_TRADE - 1.0 for l in fallen_lots) if fallen_lots else None

    return dict(
        n=n,
        unique_stocks=len({l.symbol for l in lots}),
        overlapping=sum(1 for l in lots if l.overlapping),
        sold=sum(1 for l in lots if l.exited),
        fallen_n=len(fallen_lots),
        fallen_mean_ret=fallen_mean_ret,
        avg_mo=statistics.mean(hold_days_list) / 30.4375,
        med_mo=statistics.median(hold_days_list) / 30.4375,
        mean_ret=statistics.mean(rets),
        med_ret=statistics.median(rets),
        b_mean_ret=statistics.mean(b_rets),
        win_rate=sum(1 for r in rets if r > 0) / n,
        beat_rate=sum(1 for r, b in zip(rets, b_rets) if r > b) / n,
        loss_30_rate=sum(1 for r in rets if r <= -0.30) / n,
        worst_trade=min(rets),
        best_trade=max(rets),
        profit=tot_profit,
        b_profit=tot_b_profit,
        profit_per_1k=tot_profit / (tot_cost / 1000.0),
        xirr=xirr(s_flows),
        b_xirr=xirr(b_flows),
        undisc_irr=undisc_irr,
        b_undisc_irr=b_undisc_irr,
        buy_yr_irr=statistics.mean(buy_yr_irrs) if buy_yr_irrs else None,
        buy_yr_b_irr=statistics.mean(buy_yr_b_irrs) if buy_yr_b_irrs else None,
        buy_yr_count=len(buy_yr_irrs),
        buy_yr_detail=buy_yr_detail,
        cal_yr_avg=statistics.mean(active_cal_s) if active_cal_s else None,
        cal_yr_b_avg=statistics.mean(active_cal_b) if active_cal_b else None,
        cal_yr_count=len(active_cal_s),
        worst_yr=worst_yr,
        rot_irr=xirr(rot_flows),
        rot_tax_irr=xirr(rot_tax_flows),
        rot_end=rot_end,
        b_hold_irr=xirr(b_hold_flows),
        b_hold_end=b_hold_end,
        pct_active=len(active_days) / len(cal_days) * 100.0 if cal_days else 0.0,
        open_avg=statistics.mean(lots_daily) if lots_daily else 0.0,
        open_med=statistics.median(lots_daily) if lots_daily else 0.0,
        open_max=max(lots_daily) if lots_daily else 0,
        open_stk_max=max(stocks_daily) if stocks_daily else 0,
        peak_yr=peak_yr,
        peak_buys=peak_buys,
        zero_buy_years=zero_buy_years,
        ex3_irr=ex3_irr,
        ex3_b_irr=ex3_b_irr,
        ex3_mean_ret=ex3_mean_ret,
        p_star=p_star,
    )


def eval_multi_periods(
    annual_pools: dict[int, list[str]],
    bench: StockSeries,
    bench_dd15_90d: list[bool],
    periods: list[tuple[str, dt.date, dt.date]],
    runner_kind: str,
) -> dict:
    """Evaluate multi-year windows with annual Jan 1 pool refresh (matching real-life QQQ membership tracking)."""
    p_rows = []
    s_irrs, b_irrs = [], []
    ahead = 0
    tot_buys = 0
    for lbl, start, end in periods:
        sym_yrs: dict[str, set[int]] = defaultdict(set)
        for yr in range(start.year, end.year + 1):
            for s in annual_pools.get(yr, ()):
                sym_yrs[s].add(yr)
        if runner_kind == 'leaders':
            lots = run_leaders(sym_yrs, bench, start, end, repeat_tr_days=252)
        elif runner_kind == 'comeback_252':
            lots = run_comeback(sym_yrs, bench, bench_dd15_90d, start, end, cooldown_mode='tr_252')
        elif runner_kind == 'comeback_until_sell':
            lots = run_comeback(sym_yrs, bench, bench_dd15_90d, start, end, cooldown_mode='until_sell')
        elif runner_kind == 'combined':
            lots = sorted(
                run_leaders(sym_yrs, bench, start, end, repeat_tr_days=252)
                + run_comeback(sym_yrs, bench, bench_dd15_90d, start, end, cooldown_mode='tr_252'),
                key=lambda l: (l.buy_date, l.symbol),
            )
        else:
            raise ValueError(runner_kind)

        tot_buys += len(lots)
        if not lots:
            p_rows.append(dict(label=lbl, n=0, s_irr=None, b_irr=None))
            continue
        s_flows = [(l.buy_date, -PER_TRADE) for l in lots] + [(l.exit_date, l.proceeds) for l in lots]
        b_flows = [(l.buy_date, -PER_TRADE) for l in lots] + [(l.exit_date, l.b_proceeds) for l in lots]
        si = xirr(s_flows)
        bi = xirr(b_flows)
        if si is not None and bi is not None:
            s_irrs.append(si)
            b_irrs.append(bi)
            if si > bi:
                ahead += 1
        p_rows.append(dict(label=lbl, n=len(lots), s_irr=si, b_irr=bi))
    return dict(
        tot_buys=tot_buys,
        avg_irr=statistics.mean(s_irrs) if s_irrs else None,
        avg_b_irr=statistics.mean(b_irrs) if b_irrs else None,
        ahead=f'{ahead} of {len(s_irrs)}',
        periods=p_rows,
    )


def survivorship_audit(nq_by_yr: dict[int, list[str]], sp_by_yr: dict[int, list[str]], d6: dict) -> dict:
    with open(SP500_CSV, newline='', encoding='utf-8') as f:
        sp_rows = list(csv.DictReader(f))
    cur_2026 = {item['symbol'] for item in d6['2026-01-01']['eligible']}
    all_nq = {s for syms in nq_by_yr.values() for s in syms}
    all_sp = {s for syms in sp_by_yr.values() for s in syms}
    nq_fallen = all_nq - cur_2026
    sp_fallen = all_sp - cur_2026

    by_start = []
    for yr in (2005, 2007, 2011, 2015, 2019, 2023, 2026):
        iso = f'{yr}-01-01'
        members = {r['ticker'] for r in sp_rows if r['start'] <= iso and (not r['end'] or iso < r['end'])}
        nq_n = len(nq_by_yr.get(yr, []))
        sp_n = len(sp_by_yr.get(yr, []))
        elig_n = nq_n + sp_n
        miss_n = len(members) - elig_n
        by_start.append((yr, len(members), elig_n, nq_n, sp_n, miss_n, miss_n / len(members) * 100.0))
    return dict(
        all_nq=all_nq,
        all_sp=all_sp,
        nq_fallen=nq_fallen,
        sp_fallen=sp_fallen,
        by_start=by_start,
    )


def pct(x: float | None, signed: bool = True) -> str:
    if x is None:
        return '–'
    return f'{x * 100:+.1f}%' if signed else f'{x * 100:.1f}%'


def pts(a: float | None, b: float | None) -> str:
    if a is None or b is None:
        return '–'
    return f'{(a - b) * 100:+.1f}'


def md_table(head: list[str], body: list[list[str]]) -> str:
    return '\n'.join(
        ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
        + ['| ' + ' | '.join(str(c) for c in row) + ' |' for row in body]
    )


def main() -> None:
    nq_by_yr, sp_by_yr, d6 = load_annual_pools()
    qqq = load_series('QQQ')
    spy = load_series('SPY')
    assert qqq is not None and spy is not None, 'Missing QQQ/SPY prices in research-comeback/data/prices/'

    end_date = min(qqq.dates[-1], spy.dates[-1])
    start_20y = dt.date(2007, 1, 1)

    periods_4y = [
        ('2007–10', dt.date(2007, 1, 1), dt.date(2010, 12, 31)),
        ('2011–14', dt.date(2011, 1, 1), dt.date(2014, 12, 31)),
        ('2015–18', dt.date(2015, 1, 1), dt.date(2018, 12, 31)),
        ('2019–22', dt.date(2019, 1, 1), dt.date(2022, 12, 31)),
        ('2023–26', dt.date(2023, 1, 1), end_date),
    ]
    periods_6y = [
        ('2005–10', dt.date(2005, 1, 1), dt.date(2010, 12, 31)),
        ('2009–14', dt.date(2009, 1, 1), dt.date(2014, 12, 31)),
        ('2013–18', dt.date(2013, 1, 1), dt.date(2018, 12, 31)),
        ('2017–22', dt.date(2017, 1, 1), dt.date(2022, 12, 31)),
        ('2021–26', dt.date(2021, 1, 1), end_date),
    ]

    surv = survivorship_audit(nq_by_yr, sp_by_yr, d6)
    sections = [
        '# Leaders vs. Comeback v2 — Unified Comparison',
        '',
        f'Generated by `research/compare_leaders_comeback.py`. Prices through **{end_date.isoformat()}**.',
        'Both strategies run through the exact same pool (`research/data/draft-6y-refresh12m.json`, Jan 1 annual S&P 500 membership), '
        'same costs ($200/trade, 0.1% fee + 0.1% spread on buys and actual sells), same next-day open benchmark matching, '
        'and aligned **252 trading-day** repeat cooldown (plus Comeback\'s **until-sell** contender and the **Combined** book).',
    ]

    # 1. Survivorship audit section
    surv_rows = [
        [str(yr), str(mem), str(el), f'{nq} / {sp}', f'{miss} ({miss_pct:.1f}%)']
        for yr, mem, el, nq, sp, miss, miss_pct in surv['by_start']
    ]
    sections.append(
        '## 1. Pool and survivorship audit\n\n'
        f'- Unique Nasdaq S&P 500 symbols (2005–26): **{len(surv["all_nq"])}** (**{len(surv["nq_fallen"])}** later left the S&P 500 before 2026).\n'
        f'- Unique non-Nasdaq S&P 500 symbols (2005–26): **{len(surv["all_sp"])}** (**{len(surv["sp_fallen"])}** later left the S&P 500 before 2026).\n'
        '- Point-in-time S&P 500 membership (`sp500-membership.csv` + `symbol-map.csv`) removes **index-membership survivorship bias** '
        '(fallen angels that stayed listed are included), while **Yahoo delistings** (acquisitions and bankruptcies without Yahoo price histories) remain missing.\n\n'
        + md_table(['Jan 1 year', 'S&P 500 members', 'Drawable', 'Nasdaq / Non-Nasdaq', 'Missing from Yahoo'], surv_rows)
    )

    for uni_name, annual_pools, bench, bench_name, fallen_syms in [
        ('Nasdaq S&P 500 (QQQ proxy)', nq_by_yr, qqq, 'QQQ', surv['nq_fallen']),
        ('Non-Nasdaq S&P 500 (Out of sample, vs. SPY)', sp_by_yr, spy, 'SPY', surv['sp_fallen']),
    ]:
        bench_dd15_90d = compute_bench_dd15_90d(bench)
        sym_yrs_20y: dict[str, set[int]] = defaultdict(set)
        for yr in range(2007, 2027):
            for s in annual_pools.get(yr, ()):
                sym_yrs_20y[s].add(yr)

        l_lots = run_leaders(sym_yrs_20y, bench, start_20y, end_date, repeat_tr_days=252)
        c252_lots = run_comeback(sym_yrs_20y, bench, bench_dd15_90d, start_20y, end_date, cooldown_mode='tr_252', label='Comeback (252d)')
        c365_lots = run_comeback(sym_yrs_20y, bench, bench_dd15_90d, start_20y, end_date, cooldown_mode='cal_365', label='Comeback (365cal)')
        c_sell_lots = run_comeback(sym_yrs_20y, bench, bench_dd15_90d, start_20y, end_date, cooldown_mode='until_sell', label='Comeback (until sell)')
        comb_lots = sorted(l_lots + c252_lots, key=lambda l: (l.buy_date, l.symbol))

        # Check 252 trading days vs 365 calendar days diff
        k252 = {(l.symbol, l.buy_date) for l in c252_lots}
        k365 = {(l.symbol, l.buy_date) for l in c365_lots}
        diff_note = (
            f'Aligning Comeback repeat cooldown from 365 calendar days to 252 trading days: '
            f'**{len(c252_lots)} vs {len(c365_lots)} buys** '
            f'(added: {sorted(k252 - k365) or "none"}, removed: {sorted(k365 - k252) or "none"}).'
        )

        models = [
            ('Leaders (252d cd, RS < −25%)', l_lots, 'leaders'),
            ('Comeback (252d cd, 18m exit)', c252_lots, 'comeback_252'),
            ('Comeback (until sell, 18m exit)', c_sell_lots, 'comeback_until_sell'),
            ('Combined (Leaders + Comeback)', comb_lots, 'combined'),
        ]

        res20 = {name: eval_lots(lots, bench, start_20y, end_date, fallen_syms) for name, lots, _ in models}
        res6y = {name: eval_multi_periods(annual_pools, bench, bench_dd15_90d, periods_6y, rk) for name, _, rk in models}
        res4y = {name: eval_multi_periods(annual_pools, bench, bench_dd15_90d, periods_4y, rk) for name, _, rk in models}

        # Main IRR comparison table
        irr_rows = []
        for name, _, _ in models:
            r20, r6, r4 = res20[name], res6y[name], res4y[name]
            irr_rows.append([
                name,
                f"{pct(r20['buy_yr_irr'])} vs {pct(r20['buy_yr_b_irr'])} ({pts(r20['buy_yr_irr'], r20['buy_yr_b_irr'])}) [{r20['buy_yr_count']}y]",
                f"{pct(r6['avg_irr'])} vs {pct(r6['avg_b_irr'])} ({pts(r6['avg_irr'], r6['avg_b_irr'])}, {r6['ahead']})",
                f"{pct(r4['avg_irr'])} vs {pct(r4['avg_b_irr'])} ({pts(r4['avg_irr'], r4['avg_b_irr'])}, {r4['ahead']})",
                f"{pct(r20['xirr'])} vs {pct(r20['b_xirr'])} ({pts(r20['xirr'], r20['b_xirr'])})",
                f"{pct(r20['undisc_irr'])} vs {pct(r20['b_undisc_irr'])} ({pts(r20['undisc_irr'], r20['b_undisc_irr'])})",
                f"{pct(r20['rot_irr'])} vs {pct(r20['b_hold_irr'])} ({pts(r20['rot_irr'], r20['b_hold_irr'])}; tax {pct(r20['rot_tax_irr'])})",
            ])
        irr_tbl = md_table(
            [
                'Strategy',
                f'Buy-year avg IRR vs {bench_name}',
                f'5×6y avg IRR vs {bench_name}',
                f'5×4y avg IRR vs {bench_name}',
                f'20y Held XIRR vs {bench_name}',
                f'20y Undiscounted IRR/yr',
                f'20y Rotate→{bench_name} (after 20% tax)',
            ],
            irr_rows,
        )

        # Full comparison metrics table (20y)
        metric_rows = []
        def row(lbl: str, fn) -> list[str]:
            return [lbl] + [fn(res20[name]) for name, _, _ in models]

        metric_rows.extend([
            row('Buys (per yr)', lambda r: f"{r['n']} ({r['n']/20:.1f}/yr)"),
            row('Unique stocks / overlapping lots', lambda r: f"{r['unique_stocks']} / {r['overlapping']}"),
            row('Trades on former S&P 500 stocks (mean ret)', lambda r: f"{r['fallen_n']} ({r['fallen_n']/r['n']*100:.0f}%, {pct(r['fallen_mean_ret'])})"),
            row('Avg / median hold (months)', lambda r: f"{r['avg_mo']:.1f}m / {r['med_mo']:.1f}m"),
            row('Mean / median trade return', lambda r: f"{pct(r['mean_ret'])} / {pct(r['med_ret'])}"),
            row(f'Win rate / beat {bench_name} rate', lambda r: f"{r['win_rate']*100:.0f}% / {r['beat_rate']*100:.0f}%"),
            row('Total trade profit (at $200/buy)', lambda r: f"${r['profit']:,.0f} (vs ${r['b_profit']:,.0f} {bench_name})"),
            row('Profit per $1,000 invested', lambda r: f"${r['profit_per_1k']:,.0f}"),
            row(f'20y Rotate→{bench_name} end value', lambda r: f"${r['rot_end']:,.0f} (vs ${r['b_hold_end']:,.0f})"),
            row('Active trading days / 0-buy years', lambda r: f"{r['pct_active']:.1f}% / {r['zero_buy_years']} of 20"),
            row('Open lots avg / med / max (max stocks)', lambda r: f"{r['open_avg']:.1f} / {r['open_med']:.0f} / {r['open_max']} ({r['open_stk_max']})"),
            row('Peak-year buys (cash at $200)', lambda r: f"{r['peak_buys']} in {r['peak_yr']} (${r['peak_buys']*200:,})"),
            row('Calendar-year avg MWR (active yrs)', lambda r: f"{pct(r['cal_yr_avg'])} vs {pct(r['cal_yr_b_avg'])} [{r['cal_yr_count']}y]"),
            row('Worst calendar year (MWR)', lambda r: f"{pct(r['worst_yr'][0])} ({r['worst_yr'][1]})" if r['worst_yr'][0] is not None else '–'),
            row('Worst trade / trades ≤ −30%', lambda r: f"{pct(r['worst_trade'])} / {r['loss_30_rate']*100:.0f}%"),
            row('Ex-top-3 trades held XIRR (vs bench)', lambda r: f"{pct(r['ex3_irr'])} vs {pct(r['ex3_b_irr'])} ({pts(r['ex3_irr'], r['ex3_b_irr'])})"),
            row('Break-even bankruptcy rate p*', lambda r: f"{r['p_star']*100:.1f}%"),
        ])
        full_tbl = md_table(['Metric (2007–2026)'] + [m[0] for m in models], metric_rows)

        # Period-by-period 6y and 4y breakdown
        p6_rows = []
        for idx, (lbl, _, _) in enumerate(periods_6y):
            p6_rows.append(
                [lbl]
                + [
                    f"{res6y[name]['periods'][idx]['n']} · {pct(res6y[name]['periods'][idx]['s_irr'])} ({pts(res6y[name]['periods'][idx]['s_irr'], res6y[name]['periods'][idx]['b_irr'])})"
                    for name, _, _ in models
                ]
            )
        p6_tbl = md_table(['6-year window (buys · IRR, edge vs bench)'] + [m[0] for m in models], p6_rows)

        p4_rows = []
        for idx, (lbl, _, _) in enumerate(periods_4y):
            p4_rows.append(
                [lbl]
                + [
                    f"{res4y[name]['periods'][idx]['n']} · {pct(res4y[name]['periods'][idx]['s_irr'])} ({pts(res4y[name]['periods'][idx]['s_irr'], res4y[name]['periods'][idx]['b_irr'])})"
                    for name, _, _ in models
                ]
            )
        p4_tbl = md_table(['4-year window (buys · IRR, edge vs bench)'] + [m[0] for m in models], p4_rows)

        # Overlap & year-by-year table (for Nasdaq primary)
        l_syms = {l.symbol for l in l_lots}
        c_syms = {l.symbol for l in c252_lots}
        shared_syms = sorted(l_syms & c_syms)
        same_yr_overlap = sorted({(l.symbol, l.buy_date.year) for l in l_lots} & {(c.symbol, c.buy_date.year) for c in c252_lots})
        # Simultaneous open same-stock days
        sim_same_stock = []
        for ll in l_lots:
            for cl in c252_lots:
                if ll.symbol == cl.symbol and ll.buy_date <= cl.exit_date and cl.buy_date <= ll.exit_date:
                    sim_same_stock.append((ll.symbol, ll.buy_date, cl.buy_date))

        overlap_txt = (
            f'- **Cooldown alignment check:** {diff_note}\n'
            f'- **Overlap (`Leaders` vs. `Comeback 252d`):** {len(shared_syms)} stocks bought by both over 20y '
            f'({len(same_yr_overlap)} stock-year overlaps; {len(sim_same_stock)} simultaneous open-position overlaps on the same stock).'
        )

        sec_body = [
            f'## {uni_name}',
            '',
            overlap_txt,
            '',
            '### Year-averaged IRR and annualized return summary',
            '',
            irr_tbl,
            '',
            '### Full comparison metrics (20-year continuous run, 2007–2026)',
            '',
            full_tbl,
            '',
            '### Period-by-period breakdown (6-year and 4-year windows)',
            '',
            p6_tbl,
            '',
            p4_tbl,
        ]

        if bench_name == 'QQQ':
            yr_rows = []
            lr_d = res20[models[0][0]]['buy_yr_detail']
            cr_d = res20[models[1][0]]['buy_yr_detail']
            for yr in range(2007, 2027):
                ld = lr_d.get(yr)
                cd = cr_d.get(yr)
                ln = ld['n'] if ld else 0
                cn = cd['n'] if cd else 0
                l_txt = f"{ln} ({pct(ld['irr'])})" if (ld and ld['irr'] is not None) else (f"{ln} (ret {pct(ld['mean_ret'])})" if ld else '·')
                c_txt = f"{cn} ({pct(cd['irr'])})" if (cd and cd['irr'] is not None) else (f"{cn} (ret {pct(cd['mean_ret'])})" if cd else '·')
                yr_rows.append([str(yr), str(len(annual_pools.get(yr, []))), l_txt, c_txt, str(ln + cn)])
            sec_body.extend([
                '',
                '### Year-by-year buys and cohort held IRR (Nasdaq 2007–2026)',
                '',
                md_table(['Year', 'Pool', 'Leaders (buys, cohort IRR)', 'Comeback 252d (buys, cohort IRR)', 'Combined buys'], yr_rows),
            ])

        sections.append('\n'.join(sec_body))

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    report = '\n\n'.join(sections) + '\n'
    OUT_PATH.write_text(report, encoding='utf-8')
    print(report)
    print(f'\nWrote {OUT_PATH}')


if __name__ == '__main__':
    main()
