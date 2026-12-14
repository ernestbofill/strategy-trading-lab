"""Long-horizon (20-year, 2007-2026) exit & momentum-decay study for the 2-rule Leaders strategy.

Usage: python3 research/leaders/leaders_long_exits.py

Universe: continuous 20-year timeline (2007-01-01 to last price in 2026), refreshed each Jan 1 from
research/data/draft-8y-refresh12m.json (Nasdaq-listed S&P 500 members, plus non-Nasdaq S&P 500 out of
sample). Once bought, a stock is tracked to exit or end of 2026 (even if it later leaves the index).

Entry (2-rule):
  1. stock_12m >= +70% + max(0, idx_12m)   (also checks +80%)
  2. close <= 0.90 * 52-week high          (at least 10% below 52w high)
  Execution: next trading day open, $200/trade, 0.2% cost on buy and on sell.
  1 buy per stock (no repeat buys unless explicitly testing re-entry; baseline = once ever per stock).

Outputs:
  1. Holding-year decay curve (Year 1, Year 2, ..., Year 10+): exact annualized return & excess vs QQQ
     in each year *after* entry — directly showing when momentum fades.
  2. Exit rule comparison (short-term & long-term: time horizons 1y-10y, deep trailing stops, sustained
     SMA200 breaks, relative-strength collapse, grace-period exits, leaving S&P 500):
     - Held IRR (vs QQQ matched)
     - Period-end IRR with proceeds in 3% cash or rotated into QQQ (pre-tax & after 20% Spanish tax)
     - Break-even reinvestment rate needed on freed cash to beat Hold
     - Total profit ($) and worst calendar year
  3. Out-of-sample check on non-Nasdaq S&P 500 (vs SPY).

Writes research/out/leaders-long-exits.md.
"""
import bisect
import datetime as dt
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

RESEARCH = Path(__file__).resolve().parents[1]
sys.path.append(str(RESEARCH))  # research/: stl_data, after this folder
import leaders_study as ls  # noqa: E402
from stl_data import md_table  # noqa: E402

PER_TRADE = 200.0
COSTS = 0.002
CASH_RATE = 0.03
TAX_RATE = 0.20  # Spanish capital gains tax on positive realized gains


def find_entries(annual_pools, stock_data, bench_data, th=0.70, dd_lo=0.10):
    """Find first entry per stock across the continuous 2007-2026 timeline (no look-ahead)."""
    b_dates = bench_data['dates']
    b_ret252 = bench_data['ret252']
    b_date_idx = bench_data['date_idx']
    end_date = b_dates[-1]

    # Map each symbol to the years it is eligible on Jan 1
    sym_years = defaultdict(set)
    for yr, syms in annual_pools.items():
        for s in syms:
            sym_years[s].add(yr)

    entries = []
    for sym, years in sorted(sym_years.items()):
        sd = stock_data.get(sym)
        if not sd:
            continue
        dates, opens, adjs = sd['dates'], sd['opens'], sd['adjs']
        ret252, dd252 = sd['ret252'], sd['dd252']

        for i in range(252, len(dates) - 1):
            d = dates[i]
            if d.year not in years:
                continue
            g = ret252[i]
            dd = dd252[i]
            if g is None or dd is None:
                continue
            if g < th or dd < dd_lo:
                continue
            bi = b_date_idx.get(d)
            if bi is None:
                bi = bisect.bisect_right(b_dates, d) - 1
            if bi < 252 or b_ret252[bi] is None:
                continue
            bg = b_ret252[bi]
            if g - bg < th:
                continue

            buy_i = i + 1
            buy_date = dates[buy_i]
            if buy_date > end_date or opens[buy_i] <= 0:
                continue
            entries.append(dict(
                symbol=sym,
                sig_date=d,
                buy_i=buy_i,
                buy_date=buy_date,
                buy_px=opens[buy_i],
                gain_at_sig=g,
                rs_at_sig=g - bg,
                dd_at_sig=dd,
                years_in_index=years,
            ))
            break  # 1 buy per stock across the 20-year run

    entries.sort(key=lambda e: (e['buy_date'], e['symbol']))
    return entries


def holding_year_decay(entries, stock_data, bench_data, max_year=10):
    """For each holding year k (1..max_year), compute annualized return of bought stocks vs QQQ during year k."""
    b_dates, b_opens, b_adjs = bench_data['dates'], bench_data['opens'], bench_data['adjs']
    rows = []
    cum_rows = []

    for k in range(1, max_year + 1):
        # Year k = trading day offset [(k-1)*252, k*252] from buy_i
        off0 = (k - 1) * 252
        off1 = k * 252
        s_rets, b_rets, exs = [], [], []
        c_s_rets, c_b_rets = [], []

        for e in entries:
            sd = stock_data[e['symbol']]
            adjs, dates = sd['adjs'], sd['dates']
            i0 = e['buy_i'] + off0
            i1 = e['buy_i'] + off1
            if i1 >= len(adjs):
                continue
            p0 = e['buy_px'] if k == 1 else adjs[i0]
            p1 = adjs[i1]
            sr = p1 / p0 - 1.0

            bi0 = min(bisect.bisect_left(b_dates, dates[i0]), len(b_dates) - 1)
            bi1 = min(bisect.bisect_left(b_dates, dates[i1]), len(b_dates) - 1)
            bp0 = b_opens[bi0] if k == 1 else b_adjs[bi0]
            bp1 = b_adjs[bi1]
            br = bp1 / bp0 - 1.0

            s_rets.append(sr)
            b_rets.append(br)
            exs.append(sr - br)

            # Cumulative annualized return from entry to end of year k
            c_sr = (p1 / e['buy_px']) ** (1.0 / k) - 1.0
            bi_start = min(bisect.bisect_left(b_dates, e['buy_date']), len(b_dates) - 1)
            c_br = (bp1 / b_opens[bi_start]) ** (1.0 / k) - 1.0
            c_s_rets.append(c_sr)
            c_b_rets.append(c_br)

        if not s_rets:
            continue
        # Equal-weight portfolio return in year k vs bench in year k
        ew_s = statistics.mean(s_rets)
        ew_b = statistics.mean(b_rets)
        med_ex = statistics.median(exs)
        beat = sum(1 for x in exs if x > 0) / len(exs)
        rows.append([
            f'Year {k}',
            len(s_rets),
            f'{ew_s*100:+.1f}%',
            f'{ew_b*100:+.1f}%',
            f'{(ew_s - ew_b)*100:+.1f}',
            f'{med_ex*100:+.1f}',
            f'{beat*100:.0f}%',
        ])
        cum_rows.append([
            f'0 → {k}y',
            len(c_s_rets),
            f'{statistics.mean(c_s_rets)*100:+.1f}%',
            f'{statistics.mean(c_b_rets)*100:+.1f}%',
            f'{(statistics.mean(c_s_rets) - statistics.mean(c_b_rets))*100:+.1f}',
        ])

    return (
        md_table(['Holding year', 'Stocks', 'Avg stock yr ret', 'Avg bench yr ret', 'Mean excess (pts)', 'Med excess (pts)', 'Beat bench'], rows),
        md_table(['Horizon', 'Stocks', 'Avg CAGR (stock)', 'Avg CAGR (bench)', 'CAGR gap (pts)'], cum_rows),
    )


def simulate_exit(entries, stock_data, bench_data, exit_rule, annual_pools):
    """Simulate an exit rule over the full 20-year continuous timeline (2007-2026)."""
    b_dates, b_opens, b_adjs = bench_data['dates'], bench_data['opens'], bench_data['adjs']
    b_ret252 = bench_data['ret252']
    b_date_idx = bench_data['date_idx']
    end_date = b_dates[-1]
    b_end_px = b_adjs[-1]

    trades = []
    for e in entries:
        sym = e['symbol']
        sd = stock_data[sym]
        dates, opens, adjs = sd['dates'], sd['opens'], sd['adjs']
        buy_i = e['buy_i']
        buy_date = e['buy_date']
        buy_px = e['buy_px']
        i_end = len(dates) - 1
        shares = PER_TRADE * (1.0 - COSTS) / buy_px

        sell_i = None
        peak_close = adjs[buy_i]
        below_sma_streak = 0
        underperf_streak = 0

        if exit_rule != 'hold':
            kind, param = exit_rule
            for j in range(buy_i, i_end):
                c = adjs[j]
                if c > peak_close:
                    peak_close = c
                held_days = j - buy_i
                trig = False

                if kind == 'days':
                    trig = held_days >= param
                elif kind == 'trail':
                    trig = c <= peak_close * (1.0 - param)
                elif kind == 'trail_after':
                    min_d, drop = param
                    trig = held_days >= min_d and c <= peak_close * (1.0 - drop)
                elif kind == 'sl':
                    trig = c <= buy_px * (1.0 - param)
                elif kind == 'sma_buf':
                    n_sma, buf = param
                    sv = sd['sma'][n_sma][j]
                    trig = sv is not None and c < sv * (1.0 - buf)
                elif kind == 'sma_streak':
                    n_sma, streak_req = param
                    sv = sd['sma'][n_sma][j]
                    if sv is not None and c < sv:
                        below_sma_streak += 1
                    else:
                        below_sma_streak = 0
                    trig = below_sma_streak >= streak_req
                elif kind == 'sma_after':
                    min_d, n_sma, buf = param
                    sv = sd['sma'][n_sma][j]
                    trig = held_days >= min_d and sv is not None and c < sv * (1.0 - buf)
                elif kind == 'rs_drop':
                    # 12m relative return vs bench drops below threshold (e.g. -0.30) after min_d days
                    min_d, rs_floor = param
                    if held_days >= min_d and sd['ret252'][j] is not None:
                        dj = dates[j]
                        bj = b_date_idx.get(dj)
                        if bj is None:
                            bj = bisect.bisect_right(b_dates, dj) - 1
                        if bj >= 252 and b_ret252[bj] is not None:
                            if sd['ret252'][j] - b_ret252[bj] <= rs_floor:
                                trig = True
                elif kind == 'rs_24m_lag':
                    # 24-month return lags bench by >= lag_pct after holding >= 504d
                    lag_pct = param
                    if held_days >= 504 and j >= 504:
                        s24 = adjs[j] / adjs[j - 504] - 1.0
                        dj = dates[j]
                        bj = b_date_idx.get(dj)
                        if bj is None:
                            bj = bisect.bisect_right(b_dates, dj) - 1
                        if bj >= 504:
                            b24 = b_adjs[bj] / b_adjs[bj - 504] - 1.0
                            if s24 - b24 <= -lag_pct:
                                trig = True
                elif kind == 'rs_streak_below':
                    # Stock 12m return < bench 12m return for N consecutive trading days after min_d
                    min_d, streak_req = param
                    if held_days >= min_d and sd['ret252'][j] is not None:
                        dj = dates[j]
                        bj = b_date_idx.get(dj)
                        if bj is None:
                            bj = bisect.bisect_right(b_dates, dj) - 1
                        if bj >= 252 and b_ret252[bj] is not None:
                            if sd['ret252'][j] < b_ret252[bj]:
                                underperf_streak += 1
                            else:
                                underperf_streak = 0
                            trig = underperf_streak >= streak_req
                elif kind == 'leave_index':
                    # Sold on first trading day of a year when no longer in Jan 1 S&P 500 list (with delay_years)
                    delay_yrs = param
                    yr = dates[j].year
                    if yr > buy_date.year and yr in annual_pools:
                        # Check if absent for delay_yrs consecutive Jan 1 draws
                        absent = all((yr - k) in annual_pools and sym not in annual_pools[yr - k] for k in range(delay_yrs))
                        if absent:
                            trig = True

                if trig:
                    sell_i = j + 1
                    break

        exited = sell_i is not None and sell_i <= i_end
        hold_val_end = shares * adjs[i_end]
        if exited:
            exit_date = dates[sell_i]
            exit_px = opens[sell_i]
            gross_proceeds = shares * exit_px * (1.0 - COSTS)
            tax = max(0.0, gross_proceeds - PER_TRADE) * TAX_RATE
            net_proceeds = gross_proceeds - tax
            yrs_left = max(0.0, (end_date - exit_date).days / 365.0)

            val_cash = gross_proceeds * ((1.0 + CASH_RATE) ** yrs_left)
            val_cash_tax = net_proceeds * ((1.0 + CASH_RATE * (1.0 - TAX_RATE)) ** yrs_left)

            bi_ex = min(bisect.bisect_left(b_dates, exit_date), len(b_dates) - 1)
            val_idx = gross_proceeds * (1.0 - COSTS) * (b_end_px / b_opens[bi_ex])
            val_idx_tax = net_proceeds * (1.0 - COSTS) * (b_end_px / b_opens[bi_ex])
        else:
            exit_date = end_date
            exit_px = adjs[i_end]
            gross_proceeds = hold_val_end
            net_proceeds = hold_val_end
            tax = 0.0
            val_cash = hold_val_end
            val_cash_tax = hold_val_end
            val_idx = hold_val_end
            val_idx_tax = hold_val_end

        # Benchmark bought on same buy_date
        bi = min(bisect.bisect_left(b_dates, buy_date), len(b_dates) - 1)
        b_buy_date = b_dates[bi]
        b_buy_px = b_opens[bi]
        b_shares = PER_TRADE * (1.0 - COSTS) / b_buy_px
        b_val_end = b_shares * b_end_px
        if exited:
            bi_ex = min(bisect.bisect_left(b_dates, exit_date), len(b_dates) - 1)
            b_exit_date = b_dates[bi_ex]
            b_proceeds = b_shares * b_opens[bi_ex] * (1.0 - COSTS)
        else:
            b_exit_date = end_date
            b_proceeds = b_val_end

        trades.append(dict(
            symbol=sym,
            buy_date=buy_date,
            exited=exited,
            exit_date=exit_date,
            hold_yrs=(exit_date - buy_date).days / 365.25,
            shares=shares,
            proceeds=gross_proceeds,
            net_proceeds=net_proceeds,
            tax=tax,
            hold_val_end=hold_val_end,
            val_cash=val_cash,
            val_cash_tax=val_cash_tax,
            val_idx=val_idx,
            val_idx_tax=val_idx_tax,
            b_buy_date=b_buy_date,
            b_exit_date=b_exit_date,
            b_proceeds=b_proceeds,
            b_val_end=b_val_end,
            ret=gross_proceeds / PER_TRADE - 1.0,
        ))

    # Break-even annual reinvestment rate r on freed proceeds (pre-tax) so sum(proceeds * (1+r)^yrs_left) == sum(hold_val_end)
    sold_trades = [t for t in trades if t['exited']]
    breakeven = None
    if sold_trades:
        target = sum(t['hold_val_end'] for t in sold_trades)
        def fv(r):
            return sum(t['proceeds'] * ((1.0 + r) ** max(0.0, (end_date - t['exit_date']).days / 365.0)) for t in sold_trades)
        lo, hi = -0.50, 1.50
        for _ in range(100):
            mid = (lo + hi) / 2
            if fv(mid) < target:
                lo = mid
            else:
                hi = mid
        breakeven = (lo + hi) / 2

    # IRRs across full 2007-2026 account
    flows_held = [(t['buy_date'], -PER_TRADE) for t in trades] + [(t['exit_date'], t['proceeds']) for t in trades]
    b_flows_matched = [(t['b_buy_date'], -PER_TRADE) for t in trades] + [(t['b_exit_date'], t['b_proceeds']) for t in trades]
    flows_cash = [(t['buy_date'], -PER_TRADE) for t in trades] + [(end_date, sum(t['val_cash'] for t in trades))]
    flows_idx = [(t['buy_date'], -PER_TRADE) for t in trades] + [(end_date, sum(t['val_idx'] for t in trades))]
    flows_idx_tax = [(t['buy_date'], -PER_TRADE) for t in trades] + [(end_date, sum(t['val_idx_tax'] for t in trades))]
    b_flows_hold = [(t['b_buy_date'], -PER_TRADE) for t in trades] + [(end_date, sum(t['b_val_end'] for t in trades))]

    irr_held = ls.xirr(flows_held)
    b_irr_matched = ls.xirr(b_flows_matched)
    irr_cash = ls.xirr(flows_cash)
    irr_idx = ls.xirr(flows_idx)
    irr_idx_tax = ls.xirr(flows_idx_tax)
    b_irr_hold = ls.xirr(b_flows_hold)

    # Worst full calendar year (on invested stock + 3% cash reserve)
    cal_twr = calendar_year_twr_20y(trades, dt.date(2007, 1, 1), end_date, stock_data, bench_data)
    worst_yr = min(((v, y) for y, v in cal_twr.items()), default=(None, None))

    put_in = len(trades) * PER_TRADE
    return dict(
        trades=trades,
        n=len(trades),
        sold=len(sold_trades),
        avg_hold_yr=statistics.mean(t['hold_yrs'] for t in trades),
        irr_held=irr_held,
        gap_held=irr_held - b_irr_matched if (irr_held is not None and b_irr_matched is not None) else None,
        irr_cash=irr_cash,
        irr_idx=irr_idx,
        irr_idx_tax=irr_idx_tax,
        b_irr_hold=b_irr_hold,
        gap_idx=irr_idx - b_irr_hold if (irr_idx is not None and b_irr_hold is not None) else None,
        breakeven=breakeven,
        profit_cash=sum(t['val_cash'] for t in trades) - put_in,
        profit_idx=sum(t['val_idx'] for t in trades) - put_in,
        profit_idx_tax=sum(t['val_idx_tax'] for t in trades) - put_in,
        tax_paid=sum(t['tax'] for t in trades),
        worst_yr=worst_yr,
    )


def calendar_year_twr_20y(trades, start, end, stock_data, bench_data):
    b_dates = [d for d in bench_data['dates'] if start <= d <= end]
    buys_by_day = defaultdict(list)
    sells_by_day = defaultdict(list)
    for t in trades:
        buys_by_day[t['buy_date']].append(t)
        if t['exited']:
            sells_by_day[t['exit_date']].append(t)

    active = {}
    cash = 0.0
    yr_prod = defaultdict(lambda: 1.0)
    yr_days = defaultdict(int)
    prev_val = 0.0
    prev_d = None

    for d in b_dates:
        if prev_d is not None and cash > 0:
            cash *= (1.0 + CASH_RATE) ** ((d - prev_d).days / 365.0)
        for t in sells_by_day.get(d, []):
            if t['symbol'] in active:
                del active[t['symbol']]
                cash += t['proceeds']
        new_buys = buys_by_day.get(d, [])
        inflow = len(new_buys) * PER_TRADE
        for t in new_buys:
            active[t['symbol']] = t['shares']
        if not active and cash <= 0:
            prev_d = d
            continue
        sval = 0.0
        for sym, sh in active.items():
            sd = stock_data[sym]
            idx = sd['date_idx'].get(d)
            if idx is None:
                idx = bisect.bisect_right(sd['dates'], d) - 1
            if idx >= 0:
                sval += sh * sd['adjs'][idx]
        cur_val = sval + cash
        denom = prev_val + inflow
        if denom > 0:
            yr_prod[d.year] *= (cur_val / denom)
            yr_days[d.year] += 1
        prev_val = cur_val
        prev_d = d

    return {y: yr_prod[y] - 1.0 for y in yr_prod if yr_days[y] >= 120}


def pct(v, sign=True):
    return ls.pct(v, sign=sign)


def pts(v):
    return ls.pts(v)


def main():
    draft = json.loads((RESEARCH / 'data' / 'draft-8y-refresh12m.json').read_text(encoding='utf-8'))
    qqq = ls.precompute(*ls.load_bars('QQQ'))
    spy = ls.precompute(*ls.load_bars('SPY'))
    last_date = qqq['dates'][-1]

    all_syms = sorted({c['symbol'] for v in draft.values() for c in v['eligible']})
    exchanges = {s: ls.load_exchange(s) for s in all_syms}
    stock_data = {s: ls.precompute(*b) for s in all_syms if (b := ls.load_bars(s))}

    nq_pools, ot_pools = {}, {}
    for k, v in sorted(draft.items()):
        yr = int(k[:4])
        elig = [c['symbol'] for c in v['eligible'] if c['symbol'] in stock_data]
        nq_pools[yr] = [s for s in elig if exchanges.get(s) in ls.NASDAQ_EXCHANGES]
        ot_pools[yr] = [s for s in elig if exchanges.get(s) is not None and exchanges.get(s) not in ls.NASDAQ_EXCHANGES]

    nq_entries_70 = find_entries(nq_pools, stock_data, qqq, th=0.70, dd_lo=0.10)
    nq_entries_80 = find_entries(nq_pools, stock_data, qqq, th=0.80, dd_lo=0.10)
    ot_entries_70 = find_entries(ot_pools, stock_data, spy, th=0.70, dd_lo=0.10)

    t_decay_70, t_cum_70 = holding_year_decay(nq_entries_70, stock_data, qqq, max_year=10)
    t_decay_80, _ = holding_year_decay(nq_entries_80, stock_data, qqq, max_year=10)
    t_decay_ot, _ = holding_year_decay(ot_entries_70, stock_data, spy, max_year=10)

    exit_rules = [
        ('Hold forever (to 2026)', 'hold'),
        # Time horizons
        ('Time: 1 year (252d)', ('days', 252)),
        ('Time: 2 years (504d)', ('days', 504)),
        ('Time: 3 years (756d)', ('days', 756)),
        ('Time: 4 years (1008d)', ('days', 1008)),
        ('Time: 5 years (1260d)', ('days', 1260)),
        ('Time: 6 years (1512d)', ('days', 1512)),
        ('Time: 8 years (2016d)', ('days', 2016)),
        ('Time: 10 years (2520d)', ('days', 2520)),
        # Short-term trend & trailing
        ('Close < SMA 200 − 3%', ('sma_buf', (200, 0.03))),
        ('Trailing stop −25%', ('trail', 0.25)),
        ('Hard stop-loss −25%', ('sl', 0.25)),
        # Long-term / slow structural exits
        ('Close < SMA 200 for 60d (~3m)', ('sma_streak', (200, 60))),
        ('Close < SMA 200 for 120d (~6m)', ('sma_streak', (200, 120))),
        ('Close < SMA 200 for 180d (~9m)', ('sma_streak', (200, 180))),
        ('Trailing stop −40%', ('trail', 0.40)),
        ('Trailing stop −50%', ('trail', 0.50)),
        ('Trailing stop −60%', ('trail', 0.60)),
        ('After 1y: Close < SMA 200 − 3%', ('sma_after', (252, 200, 0.03))),
        ('After 2y: Close < SMA 200 − 3%', ('sma_after', (504, 200, 0.03))),
        ('After 2y: Trailing stop −35%', ('trail_after', (504, 0.35))),
        ('After 3y: Trailing stop −35%', ('trail_after', (756, 0.35))),
        # Relative-strength collapse (lost momentum vs index)
        ('After 1y: RS 12m <= −30%', ('rs_drop', (252, -0.30))),
        ('After 1y: RS 12m <= −40%', ('rs_drop', (252, -0.40))),
        ('After 1y: 12m < idx for 120d', ('rs_streak_below', (252, 120))),
        ('After 1y: 12m < idx for 252d', ('rs_streak_below', (252, 252))),
        ('After 2y: 24m lags idx by >= 30%', ('rs_24m_lag', 0.30)),
        ('After 2y: 24m lags idx by >= 50%', ('rs_24m_lag', 0.50)),
        # Index membership
        ('Leaves S&P 500 (1st Jan off)', ('leave_index', 1)),
        ('Leaves S&P 500 (2nd Jan off)', ('leave_index', 2)),
    ]

    def build_exit_table(entries, pools, bench_data, bench_name):
        rows = []
        evs = {}
        for name, rule in exit_rules:
            ev = simulate_exit(entries, stock_data, bench_data, rule, pools)
            evs[name] = ev
            wy = f"{ev['worst_yr'][0]*100:+.1f}% ({ev['worst_yr'][1]})" if ev['worst_yr'][0] is not None else '–'
            rows.append([
                name,
                f"{ev['sold']}/{ev['n']}",
                f"{ev['avg_hold_yr']:.1f}y",
                pct(ev['irr_held']),
                pts(ev['gap_held']),
                pct(ev['irr_cash']),
                pct(ev['irr_idx']),
                pct(ev['irr_idx_tax']),
                pct(ev['breakeven'], sign=False),
                f"{ev['profit_idx']:+,.0f}",
                wy,
            ])
        head = [
            'Exit rule', 'Sold', 'Avg hold', 'Held IRR', f'vs {bench_name} matched',
            'IRR (3% cash)', f'IRR (to {bench_name})', f'to {bench_name} (−20% tax)',
            'Breakeven rate', f'Profit ($ to {bench_name})', 'Worst yr',
        ]
        return md_table(head, rows), evs

    t_ex_70, evs_70 = build_exit_table(nq_entries_70, nq_pools, qqq, 'QQQ')
    t_ex_80, _ = build_exit_table(nq_entries_80, nq_pools, qqq, 'QQQ')
    t_ex_ot, _ = build_exit_table(ot_entries_70, ot_pools, spy, 'SPY')

    # Diagnostic: show biggest 20y winners AND biggest peak-to-2026 round-trips in Hold forever (+70%)
    hold70 = evs_70['Hold forever (to 2026)']
    hold_trades = hold70['trades']
    top_winners = sorted(hold_trades, key=lambda t: t['ret'], reverse=True)[:10]
    # Round-trips: stocks that rose >100% after buy then ended way below their post-buy peak
    roundtrips = []
    for e, t in zip(nq_entries_70, hold_trades):
        sd = stock_data[e['symbol']]
        post = sd['adjs'][e['buy_i']:]
        pk = max(post)
        pk_gain = pk / e['buy_px'] - 1.0
        end_gain = t['ret']
        dd_from_pk = post[-1] / pk - 1.0
        if pk_gain >= 0.50 and dd_from_pk <= -0.45:
            roundtrips.append((e['symbol'], str(e['buy_date']), f'{pk_gain*100:+.0f}%', f'{end_gain*100:+.0f}%', f'{dd_from_pk*100:.0f}%', pk_gain - end_gain))
    roundtrips.sort(key=lambda x: x[5], reverse=True)

    out = [
        '# Leaders long-horizon exit & momentum-decay study (2007–2026)',
        '',
        f'Generated by `research/leaders/leaders_long_exits.py`. Continuous 20-year timeline (2007-01-01 to {last_date}), '
        'annual Jan 1 S&P 500 membership refresh, $200/trade, 0.2% cost on buy and on sell, 1 buy per stock.',
        '',
        f'- **Nasdaq +70% entries:** {len(nq_entries_70)} stocks (QQQ bought on same days & held to 2026: {pct(hold70["b_irr_hold"])} IRR).',
        f'- **Nasdaq +80% entries:** {len(nq_entries_80)} stocks.',
        f'- **Out-of-sample non-Nasdaq S&P 500 +70% entries:** {len(ot_entries_70)} stocks.',
        '',
        '## Reading the numbers',
        '',
        '- **Held IRR / vs QQQ matched:** IRR only while capital is in the stock, vs QQQ held over the exact same buy→sell dates.',
        '- **IRR (3% cash):** proceeds from sold stocks sit at 3%/yr cash until 2026.',
        '- **IRR (to QQQ) / (−20% tax):** proceeds rotate into QQQ (0.2% buy cost) until 2026, pre-tax and after 20% Spanish capital gains tax on winning sales.',
        '- **Breakeven rate:** annual return the freed cash must earn after the sale to end 2026 with the same dollars as simply holding. **If Breakeven < QQQ return (~17–18%), selling & moving to QQQ beats holding; if Breakeven > 20%, holding beats selling.**',
        '',
        '## 1. Momentum decay curve by holding year (Nasdaq +70%, 2-rule)',
        '',
        '### Year-by-year return after entry (Year k = months 12(k−1) to 12k)',
        '',
        t_decay_70,
        '',
        '### Cumulative annualized return from entry',
        '',
        t_cum_70,
        '',
        '### Year-by-year decay: Nasdaq +80%',
        '',
        t_decay_80,
        '',
        '### Year-by-year decay: Out-of-sample non-Nasdaq S&P 500 (+70% vs SPY)',
        '',
        t_decay_ot,
        '',
        '## 2. Exit rules over 20 years: Nasdaq +70% (2-rule)',
        '',
        t_ex_70,
        '',
        '## 3. Exit rules over 20 years: Nasdaq +80% (2-rule)',
        '',
        t_ex_80,
        '',
        '## 4. Exit rules over 20 years: Out-of-sample non-Nasdaq S&P 500 (+70% vs SPY)',
        '',
        t_ex_ot,
        '',
        '## 5. Biggest 20-year compounders vs biggest round-trips (Nasdaq +70%)',
        '',
        '### Top 10 compounders (Hold to 2026)',
        '',
        md_table(['Symbol', 'Buy date', 'Hold yrs', 'Return to 2026', 'QQQ same day'],
                 [[t['symbol'], str(t['buy_date']), f"{t['hold_yrs']:.1f}y", f"{t['ret']*100:+.0f}%", f"{(t['b_val_end']/PER_TRADE-1)*100:+.0f}%"] for t in top_winners]),
        '',
        '### Biggest peak-to-2026 round-trips (peaked >= +50%, ended >= 45% below post-buy peak)',
        '',
        md_table(['Symbol', 'Buy date', 'Peak gain', '2026 return', 'DD from peak'],
                 [list(r[:5]) for r in roundtrips[:15]]),
        '',
    ]

    out_path = RESEARCH / 'out' / 'leaders-long-exits.md'
    out_path.write_text('\n'.join(out), encoding='utf-8')
    print('\n'.join(out[:120]))
    print(f'\nWrote {out_path} ({len(out)} lines)')


if __name__ == '__main__':
    main()
