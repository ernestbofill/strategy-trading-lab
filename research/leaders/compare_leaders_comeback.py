"""Head-to-head comparison of Leaders (research/leaders/leaders.spec.md) vs. Comeback v2 (research/comeback/comeback.spec.md).

Runs both settled strategies (plus Comeback's until-sell contender and the Combined Leaders + Comeback book)
through one shared simulation and evaluation engine on the exact same:
  - point-in-time annual S&P 500 pools (research/data/draft-6y-refresh12m.json, split into Nasdaq vs. Non-Nasdaq)
  - adjusted daily price histories (research/comeback/data/prices/)
  - cost model ($200/trade, 0.1% fee + 0.1% spread on buy and on actual sells; 20% Spanish tax shown separately)
  - benchmark matching (QQQ / SPY bought at next-day open on each fill date, sold at next-day open on each exit date)
  - aligned trading-day repeat cooldown (252 trading days for both strategies)

Writes research/out/leaders-vs-comeback.md.
Usage: python3 research/leaders/compare_leaders_comeback.py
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

RESEARCH = Path(__file__).resolve().parents[1]
REPO = RESEARCH.parent
COMEBACK_DATA = RESEARCH / 'comeback' / 'data'
PRICE_DIR = COMEBACK_DATA / 'prices'
META_PATH = COMEBACK_DATA / 'meta.json'
DRAFT_PATH = RESEARCH / 'data' / 'draft-6y-refresh12m.json'
SP500_CSV = REPO / 'backend/src/StrategyTradingLab.Api/Backtest/Data/sp500-membership.csv'
OUT_PATH = RESEARCH / 'out' / 'leaders-vs-comeback.md'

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


def pctile(xs: list[float], p: float) -> float:
    ys = sorted(xs)
    k = (len(ys) - 1) * p
    f = int(k)
    c = min(f + 1, len(ys) - 1)
    return ys[f] + (ys[c] - ys[f]) * (k - f)


def gini(vals: list[int]) -> float:
    xs = sorted(vals)
    n = len(xs)
    s = sum(xs)
    if s == 0:
        return 0.0
    return sum((2 * i - n - 1) * x for i, x in enumerate(xs, 1)) / (n * s)


def eval_lots(
    lots: list[Lot],
    bench: StockSeries,
    start_date: dt.date,
    end_date: dt.date,
    fallen_syms: set[str],
    sym_sector: dict[str, str],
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
    tot_cost = n * PER_TRADE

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
    pct_ge3 = sum(1 for x in lots_daily if x >= 3) / len(cal_days) * 100.0 if cal_days else 0.0
    max_empty_d = cur_e = 0
    for x in lots_daily:
        if x == 0:
            cur_e += 1
            max_empty_d = max(max_empty_d, cur_e)
        else:
            cur_e = 0

    # Trade quality, return distribution & outlier concentration
    excs = [r - b for r, b in zip(rets, b_rets)]
    ann_rets = [(1.0 + r) ** (365.0 / d) - 1.0 for r, d in zip(rets, hold_days_list) if d >= 90]
    ann_b_rets = [(1.0 + b) ** (365.0 / d) - 1.0 for b, d in zip(b_rets, hold_days_list) if d >= 90]
    s_rets = sorted(rets)
    k10 = max(1, int(n * 0.10))
    trim10 = statistics.mean(s_rets[k10:-k10]) if n > 2 * k10 else statistics.mean(s_rets)
    wins = [r for r in rets if r > 0]
    losses = [r for r in rets if r <= 0]
    profits = [l.proceeds - PER_TRADE for l in lots]
    sum_gains = sum(p for p in profits if p > 0)
    sum_losses = abs(sum(p for p in profits if p < 0))
    profit_factor = (sum_gains / sum_losses) if sum_losses > 0 else float('inf')

    buckets = dict(
        big_loss=sum(1 for r in rets if r <= -0.30),
        mod_loss=sum(1 for r in rets if -0.30 < r <= 0.0),
        sm_win=sum(1 for r in rets if 0.0 < r <= 0.25),
        mid_win=sum(1 for r in rets if 0.25 < r <= 1.00),
        big_win=sum(1 for r in rets if 1.00 < r <= 3.00),
        home_run=sum(1 for r in rets if r > 3.00),
    )

    ranked = sorted(lots, key=lambda l: l.proceeds - PER_TRADE, reverse=True)
    top3_share = sum(l.proceeds - PER_TRADE for l in ranked[:3]) / tot_profit * 100.0 if tot_profit > 0 else 0.0
    top5_share = sum(l.proceeds - PER_TRADE for l in ranked[:5]) / tot_profit * 100.0 if tot_profit > 0 else 0.0
    top10_share = sum(l.proceeds - PER_TRADE for l in ranked[:10]) / tot_profit * 100.0 if tot_profit > 0 else 0.0
    top10pct_n = max(1, round(n * 0.10))
    top10pct_share = sum(l.proceeds - PER_TRADE for l in ranked[:top10pct_n]) / tot_profit * 100.0 if tot_profit > 0 else 0.0

    # Top single stock's share of total profit
    stk_prof: dict[str, float] = defaultdict(float)
    for l in lots:
        stk_prof[l.symbol] += l.proceeds - PER_TRADE
    top_stk_sym, top_stk_p = max(stk_prof.items(), key=lambda x: x[1])
    top_stk_profit_share = top_stk_p / tot_profit * 100.0 if tot_profit > 0 else 0.0

    ex3 = ranked[3:] if n > 3 else ranked
    ex5 = ranked[5:] if n > 5 else ranked
    ex10 = ranked[10:] if n > 10 else ranked
    ex3_irr = xirr([(l.buy_date, -PER_TRADE) for l in ex3] + [(l.exit_date, l.proceeds) for l in ex3])
    ex3_b_irr = xirr([(l.buy_date, -PER_TRADE) for l in ex3] + [(l.exit_date, l.b_proceeds) for l in ex3])
    ex5_mean_ret = statistics.mean(l.proceeds / PER_TRADE - 1.0 for l in ex5)
    ex5_b_mean_ret = statistics.mean(l.b_proceeds / PER_TRADE - 1.0 for l in ex5)
    ex10_mean_ret = statistics.mean(l.proceeds / PER_TRADE - 1.0 for l in ex10)
    ex10_b_mean_ret = statistics.mean(l.b_proceeds / PER_TRADE - 1.0 for l in ex10)

    ranked_exc = sorted(lots, key=lambda l: l.proceeds - l.b_proceeds, reverse=True)
    k_lose_edge = 0
    rem_p, rem_bp = tot_profit, tot_b_profit
    for l in ranked_exc:
        if rem_p <= rem_bp:
            break
        rem_p -= l.proceeds - PER_TRADE
        rem_bp -= l.b_proceeds - PER_TRADE
        k_lose_edge += 1

    k_zero_profit = 0
    rem_p2 = tot_profit
    for l in ranked:
        if rem_p2 <= 0:
            break
        rem_p2 -= l.proceeds - PER_TRADE
        k_zero_profit += 1

    # Trade spread across time, stocks, and sectors
    years = list(range(start_date.year, end_date.year + 1))
    yr_counts = Counter(l.buy_date.year for l in lots)
    y_vals = [yr_counts.get(y, 0) for y in years]
    peak_yr, peak_buys = yr_counts.most_common(1)[0]
    n_years = len(years)
    active_buy_years = sum(1 for v in y_vals if v > 0)
    zero_buy_years = n_years - active_buy_years
    max_zero_yr_streak = cur_z = 0
    for v in y_vals:
        if v == 0:
            cur_z += 1
            max_zero_yr_streak = max(max_zero_yr_streak, cur_z)
        else:
            cur_z = 0
    yr_gini = gini(y_vals)
    top2_yrs_share = sum(v for _, v in yr_counts.most_common(2)) / n * 100.0
    top3_yrs_share = sum(v for _, v in yr_counts.most_common(3)) / n * 100.0
    top3_yrs_str = ', '.join(f'{y}:{c}' for y, c in yr_counts.most_common(3))

    mc = Counter((l.buy_date.year, l.buy_date.month) for l in lots)
    qc = Counter((l.buy_date.year, (l.buy_date.month - 1) // 3 + 1) for l in lots)
    max_m_k, max_m_v = mc.most_common(1)[0]
    max_q_k, max_q_v = qc.most_common(1)[0]

    bdates = [start_date] + sorted(l.buy_date for l in lots) + [end_date]
    gaps = [((bdates[i + 1] - bdates[i]).days / 30.4375, bdates[i], bdates[i + 1]) for i in range(len(bdates) - 1)]
    max_drought_mo, d0, d1 = max(gaps, key=lambda x: x[0])

    stk_counts = Counter(l.symbol for l in lots)
    top5_stk_buy_share = sum(v for _, v in stk_counts.most_common(5)) / n * 100.0
    top4_stk_str = ', '.join(f'{s} {c}' for s, c in stk_counts.most_common(4))

    sec_counts = Counter(sym_sector.get(l.symbol, 'Unknown') for l in lots)
    top_sec_name, top_sec_n = sec_counts.most_common(1)[0]

    # Break-even bankruptcy rate p*
    mean_mult = statistics.mean(l.proceeds / PER_TRADE for l in lots)
    b_mean_mult = statistics.mean(l.b_proceeds / PER_TRADE for l in lots)
    p_star = max(0.0, 1.0 - b_mean_mult / mean_mult) if mean_mult > 0 else 0.0

    # Fallen S&P 500 members (left index before 2026)
    fallen_lots = [l for l in lots if l.symbol in fallen_syms]
    fallen_mean_ret = statistics.mean(l.proceeds / PER_TRADE - 1.0 for l in fallen_lots) if fallen_lots else None

    return dict(
        n=n,
        unique_stocks=len(stk_counts),
        overlapping=sum(1 for l in lots if l.overlapping),
        sold=sum(1 for l in lots if l.exited),
        fallen_n=len(fallen_lots),
        fallen_mean_ret=fallen_mean_ret,
        avg_mo=statistics.mean(hold_days_list) / 30.4375,
        med_mo=statistics.median(hold_days_list) / 30.4375,
        mean_ret=statistics.mean(rets),
        med_ret=statistics.median(rets),
        trim10_ret=trim10,
        b_mean_ret=statistics.mean(b_rets),
        b_med_ret=statistics.median(b_rets),
        med_excess=statistics.median(excs),
        ann_mean_ret=statistics.mean(ann_rets) if ann_rets else None,
        ann_med_ret=statistics.median(ann_rets) if ann_rets else None,
        ann_b_med_ret=statistics.median(ann_b_rets) if ann_b_rets else None,
        p10=pctile(rets, 0.10),
        p25=pctile(rets, 0.25),
        p50=pctile(rets, 0.50),
        p75=pctile(rets, 0.75),
        p90=pctile(rets, 0.90),
        win_rate=len(wins) / n,
        beat_rate=sum(1 for r, b in zip(rets, b_rets) if r > b) / n,
        avg_win=statistics.mean(wins) if wins else 0.0,
        avg_loss=statistics.mean(losses) if losses else 0.0,
        profit_factor=profit_factor,
        buckets=buckets,
        top3_share=top3_share,
        top5_share=top5_share,
        top10_share=top10_share,
        top10pct_n=top10pct_n,
        top10pct_share=top10pct_share,
        top_stk_sym=top_stk_sym,
        top_stk_profit_share=top_stk_profit_share,
        ex5_mean_ret=ex5_mean_ret,
        ex5_b_mean_ret=ex5_b_mean_ret,
        ex10_mean_ret=ex10_mean_ret,
        ex10_b_mean_ret=ex10_b_mean_ret,
        k_lose_edge=k_lose_edge,
        k_zero_profit=k_zero_profit,
        loss_30_rate=buckets['big_loss'] / n,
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
        pct_ge3=pct_ge3,
        max_empty_mo=max_empty_d / 21.0,
        open_avg=statistics.mean(lots_daily) if lots_daily else 0.0,
        open_med=statistics.median(lots_daily) if lots_daily else 0.0,
        open_max=max(lots_daily) if lots_daily else 0,
        open_stk_max=max(stocks_daily) if stocks_daily else 0,
        active_buy_years=active_buy_years,
        n_years=n_years,
        zero_buy_years=zero_buy_years,
        max_zero_yr_streak=max_zero_yr_streak,
        yr_min=min(y_vals),
        yr_med=statistics.median(y_vals),
        yr_mean=statistics.mean(y_vals),
        yr_max=max(y_vals),
        yr_gini=yr_gini,
        top2_yrs_share=top2_yrs_share,
        top3_yrs_share=top3_yrs_share,
        top3_yrs_str=top3_yrs_str,
        active_months=len(mc),
        active_quarters=len(qc),
        max_m_v=max_m_v,
        max_m_str=f'{max_m_k[0]}-{max_m_k[1]:02d}',
        max_q_v=max_q_v,
        max_q_str=f'{max_q_k[0]} Q{max_q_k[1]}',
        max_drought_mo=max_drought_mo,
        max_drought_span=f'{d0.strftime("%Y-%m")} → {d1.strftime("%Y-%m")}',
        top5_stk_buy_share=top5_stk_buy_share,
        top4_stk_str=top4_stk_str,
        n_sectors=len(sec_counts),
        top_sec_name=top_sec_name,
        top_sec_pct=top_sec_n / n * 100.0,
        peak_yr=peak_yr,
        peak_buys=peak_buys,
        ex3_irr=ex3_irr,
        ex3_b_irr=ex3_b_irr,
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
    assert qqq is not None and spy is not None, 'Missing QQQ/SPY prices in research/comeback/data/prices/'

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

    sym_sector: dict[str, str] = {}
    for v in d6.values():
        for item in v['eligible']:
            sym_sector[item['symbol']] = item.get('sector', 'Unknown')

    surv = survivorship_audit(nq_by_yr, sp_by_yr, d6)
    header_intro = [
        '# Leaders vs. Comeback v2 — Unified Comparison',
        '',
        f'Generated by `research/leaders/compare_leaders_comeback.py`. Prices through **{end_date.isoformat()}**.',
        'Both strategies run through the exact same pool (`research/data/draft-6y-refresh12m.json`, Jan 1 annual S&P 500 membership), '
        'same costs ($200/trade, 0.1% fee + 0.1% spread on buys and actual sells), same next-day open benchmark matching, '
        'and aligned **252 trading-day** repeat cooldown (plus Comeback\'s **until-sell** contender and the **Combined** book).',
    ]

    # 1. Survivorship audit section
    surv_rows = [
        [str(yr), str(mem), str(el), f'{nq} / {sp}', f'{miss} ({miss_pct:.1f}%)']
        for yr, mem, el, nq, sp, miss, miss_pct in surv['by_start']
    ]
    surv_section = (
        '## 1. Pool and survivorship audit\n\n'
        f'- Unique Nasdaq S&P 500 symbols (2005–26): **{len(surv["all_nq"])}** (**{len(surv["nq_fallen"])}** later left the S&P 500 before 2026).\n'
        f'- Unique non-Nasdaq S&P 500 symbols (2005–26): **{len(surv["all_sp"])}** (**{len(surv["sp_fallen"])}** later left the S&P 500 before 2026).\n'
        '- Point-in-time S&P 500 membership (`sp500-membership.csv` + `symbol-map.csv`) removes **index-membership survivorship bias** '
        '(fallen angels that stayed listed are included), while **Yahoo delistings** (acquisitions and bankruptcies without Yahoo price histories) remain missing.\n\n'
        + md_table(['Jan 1 year', 'S&P 500 members', 'Drawable', 'Nasdaq / Non-Nasdaq', 'Missing from Yahoo'], surv_rows)
    )

    uni_sections: list[str] = []
    summary_section = ''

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

        res20 = {name: eval_lots(lots, bench, start_20y, end_date, fallen_syms, sym_sector) for name, lots, _ in models}
        res6y = {name: eval_multi_periods(annual_pools, bench, bench_dd15_90d, periods_6y, rk) for name, _, rk in models}
        res4y = {name: eval_multi_periods(annual_pools, bench, bench_dd15_90d, periods_4y, rk) for name, _, rk in models}

        def row(lbl: str, fn) -> list[str]:
            return [lbl] + [fn(res20[name]) for name, _, _ in models]

        if bench_name == 'QQQ':
            rl = res20[models[0][0]]
            rc = res20[models[1][0]]
            rm = res20[models[3][0]]
            summary_rows = [
                [
                    '**Spread over time** (steady signals, short droughts, no bursty cash spikes)',
                    '**`Leaders`**',
                    f"Buys in {rl['active_buy_years']}/{rl['n_years']} years and {rl['active_quarters']}/80 quarters; "
                    f"max empty-book stretch is {rl['max_empty_mo']:.1f} months vs {rc['max_empty_mo']:.1f} months for `Comeback`.",
                ],
                [
                    '**Spread across stocks & sectors**',
                    '**`Comeback`**',
                    f"{rc['unique_stocks']/rc['n']*100:.0f}% unique stocks and balanced across {rc['n_sectors']} sectors "
                    f"(top sector {rc['top_sec_pct']:.0f}%); `Leaders` clusters {rl['top_sec_pct']:.0f}% in {rl['top_sec_name']} and repeats on serial winners.",
                ],
                [
                    '**Per-trade quality & low outlier risk**',
                    '**`Comeback`**',
                    f"{pct(rc['med_ret'])} median trade, {rc['win_rate']*100:.0f}% win rate, top 5 trades = {rc['top5_share']:.0f}% of profit; "
                    f"`Leaders` has a {pct(rl['med_ret'])} median, {rl['win_rate']*100:.0f}% win rate, and {rl['top_stk_profit_share']:.0f}% of 20-year profit from `{rl['top_stk_sym']}` alone.",
                ],
                [
                    '**Overall balance across all criteria**',
                    '**`Combined`**',
                    f"Cuts annual Gini to **{rm['yr_gini']:.2f}**, fires in **{rm['active_buy_years']}/{rm['n_years']} years** and **{rm['active_quarters']}/80 quarters**, "
                    f"keeps ≥ 3 positions open **{rm['pct_ge3']:.0f}%** of the time, keeps peak-year cash capped at **${rm['peak_buys']*200:,}**, "
                    f"and improves worst calendar year to **{pct(rm['worst_yr'][0])}** (better than either alone).",
                ],
            ]
            summary_section = (
                '## Summary: decision criteria (Nasdaq 2007–2026)\n\n'
                + md_table(['Criterion', 'Winner', 'Why'], summary_rows)
            )

        # 1. Trade quality, stability, and outlier risk table
        qual_rows = [
            row(f'Mean trade return (vs {bench_name})', lambda r: f"{pct(r['mean_ret'])} (vs {pct(r['b_mean_ret'])})"),
            row(f'Median trade return (vs {bench_name})', lambda r: f"{pct(r['med_ret'])} (vs {pct(r['b_med_ret'])})"),
            row('10%-trimmed mean (drops top/bottom 10%)', lambda r: pct(r['trim10_ret'])),
            row(f'Median excess vs {bench_name} per trade', lambda r: f"{r['med_excess']*100:+.1f} pts"),
            row('Per-trade annualized return (mean / med, ≥90d)', lambda r: f"{pct(r['ann_mean_ret'])} / {pct(r['ann_med_ret'])}"),
            row(f'Win rate (> 0%) / Beat {bench_name} rate', lambda r: f"{r['win_rate']*100:.0f}% / {r['beat_rate']*100:.0f}%"),
            row('Avg winner / Avg loser / Profit factor', lambda r: f"{pct(r['avg_win'])} / {pct(r['avg_loss'])} / {r['profit_factor']:.1f}×"),
            row('Percentiles (P10 / P25 / P50 / P75 / P90)', lambda r: f"{r['p10']*100:+.0f}% / {r['p25']*100:+.0f}% / {r['p50']*100:+.0f}% / {r['p75']*100:+.0f}% / {r['p90']*100:+.0f}%"),
            row('Profit from Top 3 / Top 5 / Top 10 trades', lambda r: f"{r['top3_share']:.0f}% / {r['top5_share']:.0f}% / {r['top10_share']:.0f}%"),
            row('Profit from Top 10% of trades', lambda r: f"{r['top10pct_share']:.0f}% ({r['top10pct_n']} trades)"),
            row('Top single stock share of total profit', lambda r: f"{r['top_stk_profit_share']:.0f}% (`{r['top_stk_sym']}`)"),
            row(f'Mean return ex-Top 5 (vs {bench_name})', lambda r: f"{pct(r['ex5_mean_ret'])} (vs {pct(r['ex5_b_mean_ret'])})"),
            row(f'Mean return ex-Top 10 (vs {bench_name})', lambda r: f"{pct(r['ex10_mean_ret'])} (vs {pct(r['ex10_b_mean_ret'])})"),
            row(f'Top winners to drop to lose {bench_name} edge', lambda r: f"{r['k_lose_edge']} ({r['k_lose_edge']/r['n']*100:.1f}%)"),
            row('Top winners to drop to hit $0 profit', lambda r: f"{r['k_zero_profit']} ({r['k_zero_profit']/r['n']*100:.0f}%)"),
            row('Worst trade / trades ≤ −30%', lambda r: f"{pct(r['worst_trade'])} / {r['loss_30_rate']*100:.0f}%"),
            row('Break-even bankruptcy rate p*', lambda r: f"{r['p_star']*100:.1f}%"),
        ]
        qual_tbl = md_table(['Trade-quality metric (2007–2026)'] + [m[0] for m in models], qual_rows)

        bucket_rows = [
            row('Big loss (≤ −30%)', lambda r: f"{r['buckets']['big_loss']/r['n']*100:.0f}% ({r['buckets']['big_loss']})"),
            row('Moderate loss (−30% to 0%)', lambda r: f"{r['buckets']['mod_loss']/r['n']*100:.0f}% ({r['buckets']['mod_loss']})"),
            row('Small win (0% to +25%)', lambda r: f"{r['buckets']['sm_win']/r['n']*100:.0f}% ({r['buckets']['sm_win']})"),
            row('Solid win (+25% to +100%)', lambda r: f"{r['buckets']['mid_win']/r['n']*100:.0f}% ({r['buckets']['mid_win']})"),
            row('Big win (+100% to +300%)', lambda r: f"{r['buckets']['big_win']/r['n']*100:.0f}% ({r['buckets']['big_win']})"),
            row('Home run (> +300%)', lambda r: f"{r['buckets']['home_run']/r['n']*100:.0f}% ({r['buckets']['home_run']})"),
        ]
        bucket_tbl = md_table(['Return bucket'] + [m[0] for m in models], bucket_rows)

        # 2. Trade spread across time, stocks, and sectors
        spread_rows = [
            row('Active buy years (of 20) / max empty streak', lambda r: f"{r['active_buy_years']}/{r['n_years']} (max {r['max_zero_yr_streak']}y in a row)"),
            row('Active months / quarters', lambda r: f"{r['active_months']}/240 mos · {r['active_quarters']}/80 qtrs"),
            row('Buys/yr (min / med / mean / max)', lambda r: f"{r['yr_min']} / {r['yr_med']:.1f} / {r['yr_mean']:.1f} / {r['yr_max']}"),
            row('Annual concentration (Gini, lower = evener)', lambda r: f"{r['yr_gini']:.2f}"),
            row('Share of buys in Top 2 / Top 3 years', lambda r: f"{r['top2_yrs_share']:.0f}% / {r['top3_yrs_share']:.0f}% ({r['top3_yrs_str']})"),
            row('Biggest burst (1 month / 1 quarter)', lambda r: f"{r['max_m_v']} ({r['max_m_str']}) / {r['max_q_v']} ({r['max_q_str']})"),
            row('Longest drought without a new buy', lambda r: f"{r['max_drought_mo']:.1f}m ({r['max_drought_span']})"),
            row('Days with ≥ 1 / ≥ 3 open positions', lambda r: f"{r['pct_active']:.1f}% / {r['pct_ge3']:.1f}%"),
            row('Longest streak with 0 open positions', lambda r: f"{r['max_empty_mo']:.1f} months"),
            row('Unique stocks (% of buys)', lambda r: f"{r['unique_stocks']} ({r['unique_stocks']/r['n']*100:.0f}%)"),
            row('Top-5 stocks\' share of buys', lambda r: f"{r['top5_stk_buy_share']:.0f}% ({r['top4_stk_str']})"),
            row('Top sector share (total sectors)', lambda r: f"{r['top_sec_pct']:.0f}% {r['top_sec_name']} ({r['n_sectors']} sectors)"),
        ]
        spread_tbl = md_table(['Spread metric (2007–2026)'] + [m[0] for m in models], spread_rows)

        # 3. Annualized IRR comparison table (Undiscounted IRR/yr first)
        irr_rows = []
        for name, _, _ in models:
            r20, r6, r4 = res20[name], res6y[name], res4y[name]
            irr_rows.append([
                name,
                f"{pct(r20['undisc_irr'])} vs {pct(r20['b_undisc_irr'])} ({pts(r20['undisc_irr'], r20['b_undisc_irr'])})",
                f"{pct(r20['xirr'])} vs {pct(r20['b_xirr'])} ({pts(r20['xirr'], r20['b_xirr'])})",
                f"{pct(r20['buy_yr_irr'])} vs {pct(r20['buy_yr_b_irr'])} ({pts(r20['buy_yr_irr'], r20['buy_yr_b_irr'])}) [{r20['buy_yr_count']}y]",
                f"{pct(r6['avg_irr'])} vs {pct(r6['avg_b_irr'])} ({pts(r6['avg_irr'], r6['avg_b_irr'])}, {r6['ahead']})",
                f"{pct(r4['avg_irr'])} vs {pct(r4['avg_b_irr'])} ({pts(r4['avg_irr'], r4['avg_b_irr'])}, {r4['ahead']})",
                f"{pct(r20['rot_irr'])} vs {pct(r20['b_hold_irr'])} ({pts(r20['rot_irr'], r20['b_hold_irr'])}; tax {pct(r20['rot_tax_irr'])})",
            ])
        irr_tbl = md_table(
            [
                'Strategy',
                f'20y Undiscounted IRR/yr vs {bench_name}',
                f'20y Held XIRR vs {bench_name}',
                f'Buy-year avg IRR vs {bench_name}',
                f'5×6y avg IRR vs {bench_name}',
                f'5×4y avg IRR vs {bench_name}',
                f'20y Rotate→{bench_name} (after 20% tax)',
            ],
            irr_rows,
        )

        # 4. Portfolio, book shape, and risk metrics (20y)
        metric_rows = [
            row('Buys (per yr)', lambda r: f"{r['n']} ({r['n']/20:.1f}/yr)"),
            row('Unique stocks / overlapping lots', lambda r: f"{r['unique_stocks']} / {r['overlapping']}"),
            row('Trades on former S&P 500 stocks (mean ret)', lambda r: f"{r['fallen_n']} ({r['fallen_n']/r['n']*100:.0f}%, {pct(r['fallen_mean_ret'])})"),
            row('Avg / median hold (months)', lambda r: f"{r['avg_mo']:.1f}m / {r['med_mo']:.1f}m"),
            row('Total trade profit (at $200/buy)', lambda r: f"${r['profit']:,.0f} (vs ${r['b_profit']:,.0f} {bench_name})"),
            row('Profit per $1,000 invested', lambda r: f"${r['profit_per_1k']:,.0f}"),
            row(f'20y Rotate→{bench_name} end value', lambda r: f"${r['rot_end']:,.0f} (vs ${r['b_hold_end']:,.0f})"),
            row('Open lots avg / med / max (max stocks)', lambda r: f"{r['open_avg']:.1f} / {r['open_med']:.0f} / {r['open_max']} ({r['open_stk_max']})"),
            row('Peak-year buys (cash at $200)', lambda r: f"{r['peak_buys']} in {r['peak_yr']} (${r['peak_buys']*200:,})"),
            row('Calendar-year avg MWR (active yrs)', lambda r: f"{pct(r['cal_yr_avg'])} vs {pct(r['cal_yr_b_avg'])} [{r['cal_yr_count']}y]"),
            row('Worst calendar year (MWR)', lambda r: f"{pct(r['worst_yr'][0])} ({r['worst_yr'][1]})" if r['worst_yr'][0] is not None else '–'),
            row('Ex-top-3 trades held XIRR (vs bench)', lambda r: f"{pct(r['ex3_irr'])} vs {pct(r['ex3_b_irr'])} ({pts(r['ex3_irr'], r['ex3_b_irr'])})"),
        ]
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

        # Overlap
        l_syms = {l.symbol for l in l_lots}
        c_syms = {l.symbol for l in c252_lots}
        shared_syms = sorted(l_syms & c_syms)
        same_yr_overlap = sorted({(l.symbol, l.buy_date.year) for l in l_lots} & {(c.symbol, c.buy_date.year) for c in c252_lots})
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
            '### Trade quality, stability, and outlier risk (2007–2026)',
            '',
            qual_tbl,
            '',
            '#### Return buckets',
            '',
            bucket_tbl,
            '',
            '### Trade spread across time, stocks, and sectors (2007–2026)',
            '',
            spread_tbl,
            '',
            '### Annualized IRR summary',
            '',
            irr_tbl,
            '',
            '### Portfolio, book shape, and risk metrics (2007–2026)',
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

        uni_sections.append('\n'.join(sec_body))

    sections = ['\n'.join(header_intro), summary_section, surv_section] + uni_sections
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    report = '\n\n'.join(sections) + '\n'
    OUT_PATH.write_text(report, encoding='utf-8')
    print(report)
    print(f'\nWrote {OUT_PATH}')


if __name__ == '__main__':
    main()
