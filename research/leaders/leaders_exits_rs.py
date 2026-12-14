"""Leaders follow-up study: (1) Relative strength vs reference index, and (2) Exit rules on strong signals.

Usage: python3 research/leaders/leaders_exits_rs.py

Builds on research/leaders/leaders_study.py using the same 5 four-year periods (2007-10 to 2023-26),
Nasdaq-listed S&P 500 (vs QQQ) and out-of-sample non-Nasdaq S&P 500 (vs SPY), $200/signal,
0.2% cost on each buy and each sell (0.1% fee + 0.1% spread), 1 buy per stock per period.

Writes research/out/leaders-exits-rs.md.
"""
import bisect
import datetime as dt
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

RESEARCH = Path(__file__).resolve().parents[1]
sys.path.append(str(RESEARCH))  # research/: stl_data, after this folder
import leaders_study as ls  # noqa: E402
from stl_data import md_table  # noqa: E402

PER_TRADE = ls.PER_TRADE
COSTS = ls.COSTS
CASH_RATE = 0.03  # Annual rate on idle sale proceeds (same 3% as STL2.md / trend-bear)


def run_period_rs_exit(symbols, start, end, stock_data, bench_data, cfg):
    """Run one 4-year period with optional relative-strength entry and optional exit rule."""
    min_gain = cfg.get('min_gain', 0.0)
    rs_add = cfg.get('rs_add', None)      # stock_ret_12m - idx_ret_12m >= rs_add
    rs_ratio = cfg.get('rs_ratio', None)  # (1+stock_ret_12m)/(1+idx_ret_12m) - 1 >= rs_ratio
    dd_lo = cfg['dd_lo']
    dd_hi = cfg['dd_hi']
    sma_n = cfg.get('sma', 120)
    idx_mode = cfg.get('idx_filter', 'sma200')
    exit_rule = cfg.get('exit', 'hold')   # see check_exit()

    b_dates = bench_data['dates']
    b_opens = bench_data['opens']
    b_adjs = bench_data['adjs']
    b_end_i = bisect.bisect_right(b_dates, end) - 1
    b_end_date = b_dates[b_end_i]
    b_end_px = b_adjs[b_end_i]

    trades = []
    for sym in symbols:
        sd = stock_data.get(sym)
        if not sd:
            continue
        dates, opens, adjs = sd['dates'], sd['opens'], sd['adjs']
        i0 = bisect.bisect_left(dates, start)
        i_end = bisect.bisect_right(dates, end) - 1
        if i0 >= len(dates) or i_end <= i0:
            continue

        ret_arr = sd['ret252']
        dd_arr = sd['dd252']
        sma_arr = sd['sma'][sma_n] if sma_n else None

        buy_i = None
        sig_date = None
        sig_gain = None
        sig_rs = None
        sig_dd = None

        for i in range(max(i0, 252), i_end):
            d = dates[i]
            g = ret_arr[i]
            dd = dd_arr[i]
            if g is None or dd is None:
                continue
            if g < min_gain:
                continue
            if dd < dd_lo or dd > dd_hi:
                continue
            if sma_arr is not None:
                sv = sma_arr[i]
                if sv is None or adjs[i] <= sv:
                    continue
            if not ls.index_filter_ok(bench_data, d, idx_mode):
                continue

            # Relative strength vs benchmark on signal date
            bi_sig = bench_data['date_idx'].get(d)
            if bi_sig is None:
                bi_sig = bisect.bisect_right(b_dates, d) - 1
            if bi_sig < 252:
                continue
            bg = bench_data['ret252'][bi_sig]
            if bg is None:
                continue
            add_rs = g - bg
            rat_rs = (1.0 + g) / (1.0 + bg) - 1.0
            if rs_add is not None and add_rs < rs_add:
                continue
            if rs_ratio is not None and rat_rs < rs_ratio:
                continue

            buy_i = i + 1
            sig_date = d
            sig_gain = g
            sig_rs = rat_rs if rs_ratio is not None else add_rs
            sig_dd = dd
            break

        if buy_i is None or buy_i > i_end:
            continue
        buy_date = dates[buy_i]
        buy_px = opens[buy_i]
        if buy_px <= 0:
            continue

        shares = PER_TRADE * (1.0 - COSTS) / buy_px

        # Walk forward from buy_i to check exit rule (signal on close[j], execute at open[j+1])
        sell_i = None
        peak_close = adjs[buy_i]
        if exit_rule != 'hold':
            kind, param = exit_rule
            for j in range(buy_i, i_end):
                c = adjs[j]
                if c > peak_close:
                    peak_close = c
                trig = False
                if kind == 'sma':
                    sv = sd['sma'][param][j]
                    trig = sv is not None and c < sv
                elif kind == 'sma_buf':
                    n_sma, buf = param
                    sv = sd['sma'][n_sma][j]
                    trig = sv is not None and c < sv * (1.0 - buf)
                elif kind == 'death_cross':
                    s50, s200 = sd['sma'][50][j], sd['sma'][200][j]
                    trig = s50 is not None and s200 is not None and s50 < s200
                elif kind == 'trail':
                    trig = c <= peak_close * (1.0 - param)
                elif kind == 'sl':
                    trig = c <= buy_px * (1.0 - param)
                elif kind == 'sl_or_sma200':
                    sl_pct = param
                    sv = sd['sma'][200][j]
                    trig = (c <= buy_px * (1.0 - sl_pct)) or (sv is not None and c < sv * 0.97)
                elif kind == 'idx_bear':
                    buf = param
                    dj = dates[j]
                    bj = bench_data['date_idx'].get(dj)
                    if bj is None:
                        bj = bisect.bisect_right(b_dates, dj) - 1
                    if bj >= 0:
                        bs200 = bench_data['sma'][200][bj]
                        trig = bs200 is not None and b_adjs[bj] < bs200 * (1.0 - buf)
                elif kind == 'days':
                    trig = (j - buy_i) >= param

                if trig:
                    sell_i = j + 1
                    break

        exited = sell_i is not None and sell_i <= i_end
        if exited:
            exit_date = dates[sell_i]
            exit_px = opens[sell_i]
            proceeds = shares * exit_px * (1.0 - COSTS)
            # Value of proceeds parked in 3% cash until period end
            yrs_left = max(0.0, (b_end_date - exit_date).days / 365.0)
            val_cash_end = proceeds * ((1.0 + CASH_RATE) ** yrs_left)
            # Value of proceeds moved into benchmark until period end
            bi_ex = min(bisect.bisect_left(b_dates, exit_date), len(b_dates) - 1)
            val_idx_end = proceeds * (1.0 - COSTS) * (b_end_px / b_opens[bi_ex])
        else:
            exit_date = b_end_date
            exit_px = adjs[i_end]
            proceeds = shares * exit_px
            val_cash_end = proceeds
            val_idx_end = proceeds

        # Benchmark bought on same buy_date: (a) held to period end, (b) exited on same exit_date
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
            b_exit_date = b_end_date
            b_proceeds = b_val_end

        # Fixed 1y forward return (unexited, for entry quality diagnostic)
        fwd1y = b_fwd1y = None
        if buy_i + 252 < len(adjs):
            fwd1y = (adjs[buy_i + 252] / buy_px) * (1.0 - COSTS) - 1.0
            bi_1y = bisect.bisect_left(b_dates, dates[buy_i + 252])
            if bi_1y < len(b_adjs):
                b_fwd1y = (b_adjs[bi_1y] / b_buy_px) * (1.0 - COSTS) - 1.0

        trades.append(dict(
            symbol=sym,
            signal_date=sig_date,
            buy_date=buy_date,
            buy_px=buy_px,
            exited=exited,
            exit_date=exit_date,
            exit_px=exit_px,
            shares=shares,
            proceeds=proceeds,
            val_cash_end=val_cash_end,
            val_idx_end=val_idx_end,
            ret=proceeds / PER_TRADE - 1.0,
            b_buy_date=b_buy_date,
            b_exit_date=b_exit_date,
            b_val_end=b_val_end,
            b_proceeds=b_proceeds,
            b_ret=b_val_end / PER_TRADE - 1.0,
            excess=proceeds / PER_TRADE - b_val_end / PER_TRADE,
            excess_matched=proceeds / PER_TRADE - b_proceeds / PER_TRADE,
            fwd1y=fwd1y,
            b_fwd1y=b_fwd1y,
            gain_at_sig=sig_gain,
            rs_at_sig=sig_rs,
            dd_at_sig=sig_dd,
            hold_days=(exit_date - buy_date).days,
        ))

    if trades:
        # 1. Realized money-weighted IRR (money leaves on sale)
        flows_real = [(t['buy_date'], -PER_TRADE) for t in trades] + [(t['exit_date'], t['proceeds']) for t in trades]
        b_flows_matched = [(t['b_buy_date'], -PER_TRADE) for t in trades] + [(t['b_exit_date'], t['b_proceeds']) for t in trades]
        # 2. Period-end IRR with sale proceeds parked at 3% cash
        flows_cash = [(t['buy_date'], -PER_TRADE) for t in trades] + [(b_end_date, sum(t['val_cash_end'] for t in trades))]
        # 3. Period-end IRR with sale proceeds rotated into benchmark
        flows_idx = [(t['buy_date'], -PER_TRADE) for t in trades] + [(b_end_date, sum(t['val_idx_end'] for t in trades))]
        # 4. Benchmark bought on same days and held to period end
        b_flows_hold = [(t['b_buy_date'], -PER_TRADE) for t in trades] + [(b_end_date, sum(t['b_val_end'] for t in trades))]

        irr_real = ls.xirr(flows_real)
        irr_cash = ls.xirr(flows_cash)
        irr_idx = ls.xirr(flows_idx)
        b_irr_hold = ls.xirr(b_flows_hold)
        b_irr_matched = ls.xirr(b_flows_matched)
    else:
        irr_real = irr_cash = irr_idx = b_irr_hold = b_irr_matched = None

    cal_twr = calendar_year_twr_with_exits(trades, start, b_end_date, stock_data, bench_data)

    return dict(
        trades=trades,
        n=len(trades),
        exits=sum(1 for t in trades if t['exited']),
        put_in=len(trades) * PER_TRADE,
        val_cash_end=sum(t['val_cash_end'] for t in trades),
        val_idx_end=sum(t['val_idx_end'] for t in trades),
        b_val_end=sum(t['b_val_end'] for t in trades),
        irr_real=irr_real,
        irr_cash=irr_cash,
        irr_idx=irr_idx,
        b_irr_hold=b_irr_hold,
        b_irr_matched=b_irr_matched,
        cal_twr=cal_twr,
    )


def calendar_year_twr_with_exits(trades, start, end, stock_data, bench_data):
    """Exact daily TWR of active holdings + 3% cash reserve from exited positions within the period."""
    if not trades:
        return {}
    b_dates = [d for d in bench_data['dates'] if start <= d <= end]
    buys_by_day = defaultdict(list)
    sells_by_day = defaultdict(list)
    for t in trades:
        buys_by_day[t['buy_date']].append(t)
        if t['exited']:
            sells_by_day[t['exit_date']].append(t)

    active = {}  # sym -> shares
    cash = 0.0
    yr_prod = defaultdict(lambda: 1.0)
    yr_days = defaultdict(int)
    prev_val = 0.0
    prev_d = None

    for d in b_dates:
        # Accrue 3% cash interest since previous trading day
        if prev_d is not None and cash > 0:
            cash *= (1.0 + CASH_RATE) ** ((d - prev_d).days / 365.0)

        # Open-of-day sells move stock into cash
        for t in sells_by_day.get(d, []):
            if t['symbol'] in active:
                del active[t['symbol']]
                cash += t['proceeds']

        # Open-of-day new buys are external inflows of PER_TRADE
        new_buys = buys_by_day.get(d, [])
        inflow = len(new_buys) * PER_TRADE
        for t in new_buys:
            active[t['symbol']] = t['shares']

        if not active and cash <= 0:
            prev_d = d
            continue

        stock_val = 0.0
        for sym, sh in active.items():
            sd = stock_data[sym]
            idx = sd['date_idx'].get(d)
            if idx is None:
                idx = bisect.bisect_right(sd['dates'], d) - 1
            if idx >= 0:
                stock_val += sh * sd['adjs'][idx]

        cur_val = stock_val + cash
        denom = prev_val + inflow
        if denom > 0:
            r = cur_val / denom - 1.0
            yr_prod[d.year] *= (1.0 + r)
            yr_days[d.year] += 1
        prev_val = cur_val
        prev_d = d

    return {y: yr_prod[y] - 1.0 for y in yr_prod if yr_days[y] >= 120}


def evaluate(periods_info, stock_data, bench_data, cfg):
    res = {}
    all_trades = []
    irrs_cash, irrs_real, irrs_idx, b_hold, b_match = [], [], [], [], []
    gaps_cash, gaps_real = [], []
    worst_yr = (None, None)
    for lbl, start, end, syms in periods_info:
        r = run_period_rs_exit(syms, start, end, stock_data, bench_data, cfg)
        res[lbl] = r
        all_trades.extend(r['trades'])
        if r['irr_cash'] is not None and r['b_irr_hold'] is not None:
            irrs_cash.append(r['irr_cash'])
            irrs_real.append(r['irr_real'])
            irrs_idx.append(r['irr_idx'])
            b_hold.append(r['b_irr_hold'])
            b_match.append(r['b_irr_matched'])
            gaps_cash.append(r['irr_cash'] - r['b_irr_hold'])
            gaps_real.append(r['irr_real'] - r['b_irr_matched'])
        for y, v in r['cal_twr'].items():
            if worst_yr[0] is None or v < worst_yr[0]:
                worst_yr = (v, y)

    # Ex-top-3 outlier check (on cash-end IRR vs bench hold)
    top3 = {(t['symbol'], t['buy_date']) for t in sorted(all_trades, key=lambda x: x['val_cash_end'] - x['b_val_end'], reverse=True)[:3]}
    ex3_gaps = []
    for lbl, _, end, _ in periods_info:
        rem = [t for t in res[lbl]['trades'] if (t['symbol'], t['buy_date']) not in top3]
        if rem:
            b_end = bench_data['dates'][bisect.bisect_right(bench_data['dates'], end) - 1]
            ir1 = ls.xirr([(t['buy_date'], -PER_TRADE) for t in rem] + [(b_end, sum(t['val_cash_end'] for t in rem))])
            ir2 = ls.xirr([(t['b_buy_date'], -PER_TRADE) for t in rem] + [(b_end, sum(t['b_val_end'] for t in rem))])
            if ir1 is not None and ir2 is not None:
                ex3_gaps.append(ir1 - ir2)

    fwd = [t['fwd1y'] - t['b_fwd1y'] for t in all_trades if t['fwd1y'] is not None and t['b_fwd1y'] is not None]
    tot_put = sum(r['put_in'] for r in res.values())
    tot_profit_cash = sum(r['val_cash_end'] - r['put_in'] for r in res.values())
    tot_profit_idx = sum(r['val_idx_end'] - r['put_in'] for r in res.values())
    tot_b_profit = sum(r['b_val_end'] - r['put_in'] for r in res.values())
    yr_counts = Counter(t['buy_date'].year for t in all_trades)

    return dict(
        periods=res,
        trades=all_trades,
        n=len(all_trades),
        exits=sum(1 for t in all_trades if t['exited']),
        avg_hold_mo=statistics.mean(t['hold_days'] for t in all_trades) / 30.44 if all_trades else None,
        irr_cash=statistics.mean(irrs_cash) if irrs_cash else None,
        irr_real=statistics.mean(irrs_real) if irrs_real else None,
        irr_idx=statistics.mean(irrs_idx) if irrs_idx else None,
        b_irr_hold=statistics.mean(b_hold) if b_hold else None,
        b_irr_matched=statistics.mean(b_match) if b_match else None,
        gap_cash=statistics.mean(gaps_cash) if gaps_cash else None,
        gap_real=statistics.mean(gaps_real) if gaps_real else None,
        ex3_gap=statistics.mean(ex3_gaps) if ex3_gaps else None,
        periods_ahead=f"{sum(g > 0 for g in gaps_cash)}/{len(gaps_cash)}",
        fwd1y_excess=statistics.mean(fwd) if fwd else None,
        beat_bench=sum(1 for t in all_trades if t['val_cash_end'] > t['b_val_end']) / len(all_trades) if all_trades else None,
        profit_cash=tot_profit_cash,
        profit_idx=tot_profit_idx,
        b_profit=tot_b_profit,
        put_in=tot_put,
        worst_yr=worst_yr,
        yr_counts=yr_counts,
        per_gaps=[ls.pts(res[lbl]['irr_cash'] - res[lbl]['b_irr_hold']) if res[lbl]['irr_cash'] is not None else '–' for lbl, _, _, _ in periods_info],
    )


def pct(v, sign=True):
    return ls.pct(v, sign=sign)


def pts(v):
    return ls.pts(v)


def main():
    draft = json.loads((RESEARCH / 'data' / 'draft-8y-refresh12m.json').read_text(encoding='utf-8'))
    qqq = ls.precompute(*ls.load_bars('QQQ'))
    spy = ls.precompute(*ls.load_bars('SPY'))
    last_date = qqq['dates'][-1]

    period_defs = [
        ('2007–10', dt.date(2007, 1, 1), dt.date(2010, 12, 31)),
        ('2011–14', dt.date(2011, 1, 1), dt.date(2014, 12, 31)),
        ('2015–18', dt.date(2015, 1, 1), dt.date(2018, 12, 31)),
        ('2019–22', dt.date(2019, 1, 1), dt.date(2022, 12, 31)),
        ('2023–26', dt.date(2023, 1, 1), last_date),
    ]
    all_syms = sorted({c['symbol'] for _, s, _ in period_defs for c in draft[str(s)]['eligible']})
    exchanges = {s: ls.load_exchange(s) for s in all_syms}
    stock_data = {s: ls.precompute(*b) for s in all_syms if (b := ls.load_bars(s))}

    nq_p, ot_p = [], []
    for label, start, end in period_defs:
        elig = [c['symbol'] for c in draft[str(start)]['eligible'] if c['symbol'] in stock_data]
        nq_p.append((label, start, end, [s for s in elig if exchanges.get(s) in ls.NASDAQ_EXCHANGES]))
        ot_p.append((label, start, end, [s for s in elig if exchanges.get(s) is not None and exchanges.get(s) not in ls.NASDAQ_EXCHANGES]))

    # =========================================================================
    # PART 1: RELATIVE STRENGTH VS INDEX (on strong-signal zones: 10-25% and 5-15%)
    # =========================================================================
    rs_cfgs = [
        # Raw baselines for reference
        ('Raw +80%, 10–25%', dict(min_gain=0.80, dd_lo=0.10, dd_hi=0.25, sma=120, idx_filter='sma200')),
        ('Raw +100%, 10–25%', dict(min_gain=1.00, dd_lo=0.10, dd_hi=0.25, sma=120, idx_filter='sma200')),
        # Additive RS (stock_12m - idx_12m) with floor min_gain=+40%
        ('RS add >= +40% (abs>=40%), 10–25%', dict(min_gain=0.40, rs_add=0.40, dd_lo=0.10, dd_hi=0.25, sma=120, idx_filter='sma200')),
        ('RS add >= +50% (abs>=50%), 10–25%', dict(min_gain=0.50, rs_add=0.50, dd_lo=0.10, dd_hi=0.25, sma=120, idx_filter='sma200')),
        ('RS add >= +60% (abs>=60%), 10–25%', dict(min_gain=0.60, rs_add=0.60, dd_lo=0.10, dd_hi=0.25, sma=120, idx_filter='sma200')),
        ('RS add >= +70% (abs>=70%), 10–25%', dict(min_gain=0.70, rs_add=0.70, dd_lo=0.10, dd_hi=0.25, sma=120, idx_filter='sma200')),
        ('RS add >= +80% (abs>=80%), 10–25%', dict(min_gain=0.80, rs_add=0.80, dd_lo=0.10, dd_hi=0.25, sma=120, idx_filter='sma200')),
        # Multiplicative RS ((1+stock)/(1+idx)-1)
        ('RS ratio >= +40% (abs>=50%), 10–25%', dict(min_gain=0.50, rs_ratio=0.40, dd_lo=0.10, dd_hi=0.25, sma=120, idx_filter='sma200')),
        ('RS ratio >= +50% (abs>=50%), 10–25%', dict(min_gain=0.50, rs_ratio=0.50, dd_lo=0.10, dd_hi=0.25, sma=120, idx_filter='sma200')),
        ('RS ratio >= +60% (abs>=60%), 10–25%', dict(min_gain=0.60, rs_ratio=0.60, dd_lo=0.10, dd_hi=0.25, sma=120, idx_filter='sma200')),
        # Also test RS on shallower 5-15% pullback
        ('RS ratio >= +50% (abs>=50%), 5–15%', dict(min_gain=0.50, rs_ratio=0.50, dd_lo=0.05, dd_hi=0.15, sma=120, idx_filter='sma200')),
        ('RS ratio >= +60% (abs>=60%), 5–15%', dict(min_gain=0.60, rs_ratio=0.60, dd_lo=0.05, dd_hi=0.15, sma=120, idx_filter='sma200')),
    ]

    rs_nq_rows, rs_ot_rows = [], []
    rs_nq_ev = {}
    for name, cfg in rs_cfgs:
        ev = evaluate(nq_p, stock_data, qqq, cfg)
        rs_nq_ev[name] = ev
        ev_o = evaluate(ot_p, stock_data, spy, cfg)
        wy = f"{ev['worst_yr'][0]*100:+.1f}% ({ev['worst_yr'][1]})" if ev['worst_yr'][0] is not None else '–'
        rs_nq_rows.append([
            name, ev['n'], ev['yr_counts'].get(2021, 0),
            pct(ev['irr_cash']), pct(ev['b_irr_hold']), pts(ev['gap_cash']),
            pts(ev['ex3_gap']), ev['periods_ahead'], pts(ev['fwd1y_excess']),
            wy, ', '.join(ev['per_gaps']),
        ])
        wy_o = f"{ev_o['worst_yr'][0]*100:+.1f}% ({ev_o['worst_yr'][1]})" if ev_o['worst_yr'][0] is not None else '–'
        rs_ot_rows.append([
            name, ev_o['n'],
            pct(ev_o['irr_cash']), pct(ev_o['b_irr_hold']), pts(ev_o['gap_cash']),
            ev_o['periods_ahead'], pts(ev_o['fwd1y_excess']), wy_o, ', '.join(ev_o['per_gaps']),
        ])

    t_rs_nq = md_table(
        ['Variant', 'Trades', '2021 #', 'IRR', 'QQQ same', 'Gap', 'Ex-top-3', 'Periods', '1y fwd', 'Worst yr', 'Period gaps'],
        rs_nq_rows,
    )
    t_rs_ot = md_table(
        ['Variant', 'Trades', 'IRR', 'SPY same', 'Gap', 'Periods', '1y fwd', 'Worst yr', 'Period gaps'],
        rs_ot_rows,
    )

    # =========================================================================
    # PART 2: EXIT RULES on 3 strong entries
    #   A) Raw +80%, 10-25%
    #   B) Raw +100%, 10-25%
    #   C) RS ratio >= +50% (abs>=50%), 10-25%
    # =========================================================================
    exit_specs = [
        ('Hold to period end (baseline)', 'hold'),
        ('Close < SMA 200', ('sma', 200)),
        ('Close < SMA 200 − 3%', ('sma_buf', (200, 0.03))),
        ('Close < SMA 120', ('sma', 120)),
        ('Death cross (SMA 50 < SMA 200)', ('death_cross', None)),
        ('Trailing stop −20%', ('trail', 0.20)),
        ('Trailing stop −25%', ('trail', 0.25)),
        ('Trailing stop −30%', ('trail', 0.30)),
        ('Trailing stop −35%', ('trail', 0.35)),
        ('Hard stop-loss −15% from buy', ('sl', 0.15)),
        ('Hard stop-loss −20% from buy', ('sl', 0.20)),
        ('Hard stop-loss −25% from buy', ('sl', 0.25)),
        ('Hard SL −20% or Close < SMA200−3%', ('sl_or_sma200', 0.20)),
        ('Index bear exit (idx < SMA200−3%)', ('idx_bear', 0.03)),
        ('Time exit: 12 months (252d)', ('days', 252)),
        ('Time exit: 18 months (378d)', ('days', 378)),
    ]

    entry_bases = [
        ('A. Raw +80%, 10–25%, SMA 120, idx > SMA 200', dict(min_gain=0.80, dd_lo=0.10, dd_hi=0.25, sma=120, idx_filter='sma200')),
        ('B. Raw +100%, 10–25%, SMA 120, idx > SMA 200', dict(min_gain=1.00, dd_lo=0.10, dd_hi=0.25, sma=120, idx_filter='sma200')),
        ('C. RS ratio >= +50% (abs>=50%), 10–25%, SMA 120, idx > SMA 200', dict(min_gain=0.50, rs_ratio=0.50, dd_lo=0.10, dd_hi=0.25, sma=120, idx_filter='sma200')),
    ]

    exit_sections = []
    exit_oos_sections = []
    winner_check_rows = []

    for title, base_cfg in entry_bases:
        nq_rows, ot_rows = [], []
        evs_for_diag = {}
        for ex_name, ex_rule in exit_specs:
            cfg = {**base_cfg, 'exit': ex_rule}
            ev = evaluate(nq_p, stock_data, qqq, cfg)
            evs_for_diag[ex_name] = ev
            wy = f"{ev['worst_yr'][0]*100:+.1f}% ({ev['worst_yr'][1]})" if ev['worst_yr'][0] is not None else '–'
            nq_rows.append([
                ex_name,
                f"{ev['exits']}/{ev['n']}",
                f"{ev['avg_hold_mo']:.1f}m",
                pct(ev['irr_real']),
                pts(ev['gap_real']),
                pct(ev['irr_cash']),
                pts(ev['gap_cash']),
                pct(ev['irr_idx']),
                f"{ev['profit_cash']:+,.0f}",
                wy,
            ])

            ev_o = evaluate(ot_p, stock_data, spy, cfg)
            wy_o = f"{ev_o['worst_yr'][0]*100:+.1f}% ({ev_o['worst_yr'][1]})" if ev_o['worst_yr'][0] is not None else '–'
            ot_rows.append([
                ex_name,
                f"{ev_o['exits']}/{ev_o['n']}",
                pct(ev_o['irr_real']),
                pts(ev_o['gap_real']),
                pct(ev_o['irr_cash']),
                pts(ev_o['gap_cash']),
                f"{ev_o['profit_cash']:+,.0f}",
                wy_o,
            ])

        exit_sections.append(f'### {title} (Nasdaq vs QQQ)\n\n' + md_table(
            ['Exit rule', 'Sold', 'Avg hold', 'Held IRR', 'vs QQQ matched', 'IRR (3% cash)', 'vs QQQ hold', 'IRR (to QQQ)', 'Profit ($ cash)', 'Worst yr'],
            nq_rows,
        ))
        exit_oos_sections.append(f'### {title} (Out-of-sample non-Nasdaq S&P 500 vs SPY)\n\n' + md_table(
            ['Exit rule', 'Sold', 'Held IRR', 'vs SPY matched', 'IRR (3% cash)', 'vs SPY hold', 'Profit ($ cash)', 'Worst yr'],
            ot_rows,
        ))

        if title.startswith('A.'):
            # Diagnostic: what happened to the top 6 winners of Hold under key exit rules?
            hold_trades = sorted(evs_for_diag['Hold to period end (baseline)']['trades'], key=lambda t: t['ret'], reverse=True)[:6]
            key_ex = ['Hold to period end (baseline)', 'Close < SMA 200 − 3%', 'Trailing stop −25%', 'Trailing stop −35%', 'Hard stop-loss −20% from buy', 'Index bear exit (idx < SMA200−3%)']
            by_ex = {k: {(t['symbol'], t['buy_date']): t for t in evs_for_diag[k]['trades']} for k in key_ex}
            for ht in hold_trades:
                k = (ht['symbol'], ht['buy_date'])
                row = [f"{ht['symbol']} ({ht['buy_date']})"]
                for en in key_ex:
                    t = by_ex[en][k]
                    tag = f"{t['ret']*100:+.0f}%" + (f" (sold {t['exit_date']:%Y-%m})" if t['exited'] else '')
                    row.append(tag)
                winner_check_rows.append(row)

    out = [
        '# Leaders follow-up: Relative strength & Exit rules',
        '',
        f'Generated by `research/leaders/leaders_exits_rs.py`. Prices through {last_date}, $200/trade, 0.2% cost on buy and on sell, 1 buy per stock per period.',
        '',
        '## Reading the exit columns',
        '',
        '- **Held IRR / vs QQQ matched:** money-weighted IRR only while money is invested (exited trades stop on sell day, compared against QQQ bought and sold on the exact same dates).',
        '- **IRR (3% cash) / vs QQQ hold:** sale proceeds sit in 3% cash until period end, compared against buying QQQ on the same buy days and holding QQQ to period end.',
        '- **IRR (to QQQ):** sale proceeds rotate into QQQ (minus 0.2% buy cost) until period end.',
        '- **Profit ($ cash):** total profit across all 5 periods when sale proceeds sit in 3% cash.',
        '',
        '## Part 1: Relative strength vs reference index (hold to period end)',
        '',
        '### Nasdaq-listed S&P 500 (vs QQQ)',
        '',
        t_rs_nq,
        '',
        '### Out-of-sample: non-Nasdaq S&P 500 (vs SPY)',
        '',
        t_rs_ot,
        '',
        '## Part 2: Exit rules on strong signals',
        '',
        *exit_sections,
        '',
        '### What exits did to the top 6 winners of Raw +80%, 10–25%',
        '',
        md_table(['Trade', 'Hold', 'SMA200−3%', 'Trail −25%', 'Trail −35%', 'Hard SL −20%', 'Idx bear'], winner_check_rows),
        '',
        '## Part 3: Exit rules out of sample (non-Nasdaq S&P 500 vs SPY)',
        '',
        *exit_oos_sections,
        '',
    ]

    out_path = RESEARCH / 'out' / 'leaders-exits-rs.md'
    out_path.write_text('\n'.join(out), encoding='utf-8')
    print('\n'.join(out))
    print(f'\nWrote {out_path}')


if __name__ == '__main__':
    main()
