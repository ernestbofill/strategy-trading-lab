"""Leaders follow-up: (1) Leaves S&P 500 + Close < SMA200-3% exits, and (2) Re-entry & repeat +70% legs.

Usage: python3 research/leaders/leaders_reentry.py

Continuous 20-year timeline (2007-01-01 to last price in 2026), annual Jan 1 S&P 500 membership refresh.
Entry (2-rule): stock_12m >= +70% + max(0, idx_12m) AND close <= 0.90 * 52-week high.
Next-day open execution, $200/trade, 0.2% cost on buy and on sell, 20% Spanish tax on positive realized gains.

Tests:
  Part 1: Exit combinations around "Leaves S&P 500" and "Close < SMA 200 - 3%" (1 buy per stock).
  Part 2: Re-entry after an exit (Time 1y, Close < SMA200-3%, Leaves S&P 500 + SMA200-3%), with both:
          - Per-signal ($200 each, proceeds to 3% cash or QQQ)
          - Cash-recycled pool (sale proceeds pay for future $200 buys first, reducing new money put in)
  Part 3: Repeat buys on new +70% legs while holding (Hold forever & Leaves S&P 500 + SMA200-3%):
          - Time cooldown (1y / 2y / 3y between buys of same stock)
          - New +70% leg above last buy price (+ min 1y)
          - Reset after trend break (close < SMA 200 since last buy)
          - With caps (2, 3, 4, unlimited) and ex-top-3-stocks check + out-of-sample non-Nasdaq S&P 500.

Writes research/out/leaders-reentry.md.
"""
import bisect
import datetime as dt
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

RESEARCH = Path(__file__).resolve().parents[1]
sys.path.append(str(RESEARCH))  # research/: stl_data, after this folder
import leaders_study as ls  # noqa: E402
import leaders_long_exits as lle  # noqa: E402
from stl_data import md_table  # noqa: E402

PER_TRADE = 200.0
COSTS = 0.002
CASH_RATE = 0.03
TAX_RATE = 0.20


def signal_ok(sd, bench_data, i, th=0.70, dd_lo=0.10):
    g = sd['ret252'][i]
    dd = sd['dd252'][i]
    if g is None or dd is None or g < th or dd < dd_lo:
        return False
    d = sd['dates'][i]
    bi = bench_data['date_idx'].get(d)
    if bi is None:
        bi = bisect.bisect_right(bench_data['dates'], d) - 1
    if bi < 252:
        return False
    bg = bench_data['ret252'][bi]
    return bg is not None and (g - bg) >= th


def exit_triggered(sd, j, buy_i, buy_date, annual_pools, sym, exit_mode):
    if exit_mode == 'hold':
        return False
    kind, param = exit_mode
    dates, adjs = sd['dates'], sd['adjs']
    c = adjs[j]
    held_days = j - buy_i
    sv200 = sd['sma'][200][j]

    def left_sp500(delay=1):
        yr = dates[j].year
        return yr > buy_date.year and yr in annual_pools and all(
            (yr - k) in annual_pools and sym not in annual_pools[yr - k] for k in range(delay)
        )

    if kind == 'leave':
        return left_sp500(param)
    if kind == 'sma200_buf':
        return sv200 is not None and c < sv200 * (1.0 - param)
    if kind == 'leave_and_sma200':
        delay, buf = param
        return left_sp500(delay) and sv200 is not None and c < sv200 * (1.0 - buf)
    if kind == 'leave_or_sma200':
        delay, buf = param
        return left_sp500(delay) or (sv200 is not None and c < sv200 * (1.0 - buf))
    if kind == 'leave_or_sma200_after':
        delay, min_d, buf = param
        return left_sp500(delay) or (held_days >= min_d and sv200 is not None and c < sv200 * (1.0 - buf))
    if kind == 'days':
        return held_days >= param
    if kind == 'days_or_sma200':
        max_d, buf = param
        return held_days >= max_d or (sv200 is not None and c < sv200 * (1.0 - buf))
    raise ValueError(exit_mode)


def simulate_stock_lots(sym, sd, bench_data, annual_pools, sym_years, cfg):
    """Simulate all buy/sell lots for one stock across 2007-2026 under entry, exit, and re-entry/repeat rules."""
    th = cfg.get('th', 0.70)
    dd_lo = cfg.get('dd_lo', 0.10)
    exit_mode = cfg.get('exit', 'hold')
    reentry = cfg.get('reentry', 'none')
    # reentry modes:
    #   'none'            : 1 buy ever per stock
    #   'after_exit'      : may re-buy after previous lot exited (optional exit_cooldown_days)
    #   'repeat_cd'       : may add another lot while holding (or after exit) after repeat_days trading days
    #   'repeat_leg'      : may add another lot when close >= last_buy_px * (1 + leg_gain) AND >= repeat_days
    #   'repeat_reset'    : may add another lot after close dipped < SMA 200 since last buy (and >= repeat_days)
    exit_cd = cfg.get('exit_cd', 0)
    repeat_days = cfg.get('repeat_days', 252)
    leg_gain = cfg.get('leg_gain', 0.70)
    max_buys = cfg.get('max_buys', 999)

    dates, opens, adjs = sd['dates'], sd['opens'], sd['adjs']
    b_dates, b_opens, b_adjs = bench_data['dates'], bench_data['opens'], bench_data['adjs']
    end_date = b_dates[-1]
    b_end_px = b_adjs[-1]
    i_end = len(dates) - 1

    open_lots = []   # list of active lots (dicts)
    closed_lots = [] # finished lots
    total_buys = 0
    last_buy_i = -10**9
    last_buy_px = None
    last_exit_i = -10**9
    reset_seen = False  # close < SMA 200 seen since last buy

    for i in range(252, i_end):
        d = dates[i]
        # Track reset condition for repeat_reset
        if total_buys > 0 and not reset_seen:
            sv = sd['sma'][200][i]
            if sv is not None and adjs[i] < sv:
                reset_seen = True

        # 1. Check exits on currently open lots (signal at close[i], execute at open[i+1])
        still_open = []
        for lot in open_lots:
            if i >= lot['buy_i'] and exit_triggered(sd, i, lot['buy_i'], lot['buy_date'], annual_pools, sym, exit_mode):
                sell_i = i + 1
                lot['exited'] = True
                lot['exit_i'] = sell_i
                lot['exit_date'] = dates[sell_i]
                lot['exit_px'] = opens[sell_i]
                closed_lots.append(lot)
                last_exit_i = max(last_exit_i, sell_i)
            else:
                still_open.append(lot)
        open_lots = still_open

        # 2. Check entry if eligible in year d.year
        if d.year not in sym_years or total_buys >= max_buys:
            continue

        can_buy = False
        if total_buys == 0:
            can_buy = True
        elif reentry == 'none':
            can_buy = False
        elif reentry == 'after_exit':
            can_buy = (len(open_lots) == 0) and ((i - last_exit_i) >= exit_cd)
        elif reentry == 'repeat_cd':
            can_buy = (i - last_buy_i) >= repeat_days
        elif reentry == 'repeat_leg':
            can_buy = ((i - last_buy_i) >= repeat_days) and (adjs[i] >= last_buy_px * (1.0 + leg_gain))
        elif reentry == 'repeat_reset':
            can_buy = ((i - last_buy_i) >= repeat_days) and reset_seen

        if can_buy and signal_ok(sd, bench_data, i, th=th, dd_lo=dd_lo):
            buy_i = i + 1
            buy_date = dates[buy_i]
            buy_px = opens[buy_i]
            if buy_date <= end_date and buy_px > 0:
                shares = PER_TRADE * (1.0 - COSTS) / buy_px
                open_lots.append(dict(
                    symbol=sym,
                    buy_i=buy_i,
                    buy_date=buy_date,
                    buy_px=buy_px,
                    shares=shares,
                    exited=False,
                    exit_i=i_end,
                    exit_date=end_date,
                    exit_px=adjs[i_end],
                ))
                total_buys += 1
                last_buy_i = buy_i
                last_buy_px = buy_px
                reset_seen = False

    all_lots = closed_lots + open_lots
    # Enrich lots with proceeds, tax, and benchmark comparisons
    for lot in all_lots:
        if lot['exited']:
            gross = lot['shares'] * lot['exit_px'] * (1.0 - COSTS)
            tax = max(0.0, gross - PER_TRADE) * TAX_RATE
            net = gross - tax
            yrs_left = max(0.0, (end_date - lot['exit_date']).days / 365.0)
            lot['proceeds'] = gross
            lot['net_proceeds'] = net
            lot['tax'] = tax
            lot['val_cash'] = gross * ((1.0 + CASH_RATE) ** yrs_left)
            bi_ex = min(bisect.bisect_left(b_dates, lot['exit_date']), len(b_dates) - 1)
            lot['val_idx'] = gross * (1.0 - COSTS) * (b_end_px / b_opens[bi_ex])
            lot['val_idx_tax'] = net * (1.0 - COSTS) * (b_end_px / b_opens[bi_ex])
        else:
            val = lot['shares'] * lot['exit_px']
            lot['proceeds'] = val
            lot['net_proceeds'] = val
            lot['tax'] = 0.0
            lot['val_cash'] = val
            lot['val_idx'] = val
            lot['val_idx_tax'] = val

        bi = min(bisect.bisect_left(b_dates, lot['buy_date']), len(b_dates) - 1)
        lot['b_buy_date'] = b_dates[bi]
        b_sh = PER_TRADE * (1.0 - COSTS) / b_opens[bi]
        lot['b_val_end'] = b_sh * b_end_px
        if lot['exited']:
            bi_ex = min(bisect.bisect_left(b_dates, lot['exit_date']), len(b_dates) - 1)
            lot['b_exit_date'] = b_dates[bi_ex]
            lot['b_proceeds'] = b_sh * b_opens[bi_ex] * (1.0 - COSTS)
        else:
            lot['b_exit_date'] = end_date
            lot['b_proceeds'] = lot['b_val_end']
        lot['hold_yrs'] = (lot['exit_date'] - lot['buy_date']).days / 365.25

    return all_lots


def simulate_recycled_pool(lots, stock_data, bench_data, park_in='cash', apply_tax=True):
    """Self-funding pool: sale proceeds (net of 20% tax if apply_tax) pay future $200 buys first;
    only shortfalls require new external deposits. Idle pool sits in 3% cash or QQQ/SPY."""
    b_dates, b_opens, b_adjs = bench_data['dates'], bench_data['opens'], bench_data['adjs']
    end_date = b_dates[-1]
    b_end_px = b_adjs[-1]

    events_buy = defaultdict(list)
    events_sell = defaultdict(list)
    for lot in lots:
        events_buy[lot['buy_date']].append(lot)
        if lot['exited']:
            events_sell[lot['exit_date']].append(lot)

    all_days = sorted(set(events_buy) | set(events_sell))
    pool_cash = 0.0
    pool_idx_sh = 0.0
    prev_d = None
    ext_flows = []  # (date, -new_deposit)
    total_new_money = 0.0

    for d in all_days:
        if prev_d is not None and park_in == 'cash' and pool_cash > 0:
            rate = CASH_RATE * (1.0 - TAX_RATE) if apply_tax else CASH_RATE
            pool_cash *= (1.0 + rate) ** ((d - prev_d).days / 365.0)

        # Sells arrive first at open
        for lot in events_sell.get(d, []):
            amt = lot['net_proceeds'] if apply_tax else lot['proceeds']
            if park_in == 'cash':
                pool_cash += amt
            else:
                bi = min(bisect.bisect_left(b_dates, d), len(b_dates) - 1)
                pool_idx_sh += amt * (1.0 - COSTS) / b_opens[bi]

        # Buys draw from pool first, then ask for new money
        need = len(events_buy.get(d, [])) * PER_TRADE
        if need > 0:
            if park_in == 'cash':
                take = min(pool_cash, need)
                pool_cash -= take
                shortfall = need - take
            else:
                bi = min(bisect.bisect_left(b_dates, d), len(b_dates) - 1)
                idx_val = pool_idx_sh * b_opens[bi] * (1.0 - COSTS)
                take = min(idx_val, need)
                if idx_val > 0 and take > 0:
                    pool_idx_sh *= (1.0 - take / idx_val)
                shortfall = need - take
            if shortfall > 0.01:
                ext_flows.append((d, -shortfall))
                total_new_money += shortfall
        prev_d = d

    # End value at 2026
    if prev_d is not None and park_in == 'cash' and pool_cash > 0:
        rate = CASH_RATE * (1.0 - TAX_RATE) if apply_tax else CASH_RATE
        pool_cash *= (1.0 + rate) ** ((end_date - prev_d).days / 365.0)
    pool_end = pool_cash if park_in == 'cash' else (pool_idx_sh * b_end_px)
    open_end = sum(lot['proceeds'] for lot in lots if not lot['exited'])
    total_end = open_end + pool_end

    # Benchmark: invest exact same external deposits into benchmark on those same days
    b_sh_total = 0.0
    for d, neg_amt in ext_flows:
        bi = min(bisect.bisect_left(b_dates, d), len(b_dates) - 1)
        b_sh_total += (-neg_amt) * (1.0 - COSTS) / b_opens[bi]
    b_end = b_sh_total * b_end_px

    irr = ls.xirr(ext_flows + [(end_date, total_end)]) if ext_flows else None
    b_irr = ls.xirr(ext_flows + [(end_date, b_end)]) if ext_flows else None
    return dict(
        new_money=total_new_money,
        end_val=total_end,
        profit=total_end - total_new_money,
        b_end_val=b_end,
        irr=irr,
        b_irr=b_irr,
        gap=(irr - b_irr) if (irr is not None and b_irr is not None) else None,
    )


def evaluate_strategy(annual_pools, stock_data, bench_data, cfg):
    sym_years = defaultdict(set)
    for yr, syms in annual_pools.items():
        for s in syms:
            sym_years[s].add(yr)

    lots = []
    for sym, yrs in sorted(sym_years.items()):
        sd = stock_data.get(sym)
        if not sd:
            continue
        lots.extend(simulate_stock_lots(sym, sd, bench_data, annual_pools, yrs, cfg))
    lots.sort(key=lambda x: (x['buy_date'], x['symbol']))

    end_date = bench_data['dates'][-1]
    n = len(lots)
    uniq = len({x['symbol'] for x in lots})
    sold = sum(1 for x in lots if x['exited'])
    put_in = n * PER_TRADE

    flows_held = [(x['buy_date'], -PER_TRADE) for x in lots] + [(x['exit_date'], x['proceeds']) for x in lots]
    b_flows_matched = [(x['b_buy_date'], -PER_TRADE) for x in lots] + [(x['b_exit_date'], x['b_proceeds']) for x in lots]
    flows_idx = [(x['buy_date'], -PER_TRADE) for x in lots] + [(end_date, sum(x['val_idx'] for x in lots))]
    flows_idx_tax = [(x['buy_date'], -PER_TRADE) for x in lots] + [(end_date, sum(x['val_idx_tax'] for x in lots))]
    b_flows_hold = [(x['b_buy_date'], -PER_TRADE) for x in lots] + [(end_date, sum(x['b_val_end'] for x in lots))]

    irr_held = ls.xirr(flows_held)
    b_irr_m = ls.xirr(b_flows_matched)
    irr_idx = ls.xirr(flows_idx)
    irr_idx_tax = ls.xirr(flows_idx_tax)
    b_irr_hold = ls.xirr(b_flows_hold)

    # Recycled pool (cash & QQQ, after 20% tax)
    rec_cash = simulate_recycled_pool(lots, stock_data, bench_data, park_in='cash', apply_tax=True)
    rec_idx = simulate_recycled_pool(lots, stock_data, bench_data, park_in='idx', apply_tax=True)

    # Ex-top-3 symbols outlier check (on per-signal to-QQQ pre-tax IRR)
    by_sym_ex = defaultdict(float)
    for x in lots:
        by_sym_ex[x['symbol']] += (x['val_idx'] - x['b_val_end'])
    top3_syms = {s for s, _ in sorted(by_sym_ex.items(), key=lambda kv: kv[1], reverse=True)[:3]}
    rem = [x for x in lots if x['symbol'] not in top3_syms]
    ex3_gap = None
    if rem:
        ir1 = ls.xirr([(x['buy_date'], -PER_TRADE) for x in rem] + [(end_date, sum(x['val_idx'] for x in rem))])
        ir2 = ls.xirr([(x['b_buy_date'], -PER_TRADE) for x in rem] + [(end_date, sum(x['b_val_end'] for x in rem))])
        if ir1 is not None and ir2 is not None:
            ex3_gap = ir1 - ir2

    # Worst full calendar year (using daily TWR on active stock lots + 3% cash)
    cal_twr = calendar_year_twr_lots(lots, dt.date(2007, 1, 1), end_date, stock_data, bench_data)
    worst_yr = min(((v, y) for y, v in cal_twr.items()), default=(None, None))

    return dict(
        lots=lots,
        n=n,
        uniq=uniq,
        sold=sold,
        avg_hold=statistics.mean(x['hold_yrs'] for x in lots) if lots else 0,
        put_in=put_in,
        irr_held=irr_held,
        gap_held=(irr_held - b_irr_m) if (irr_held is not None and b_irr_m is not None) else None,
        irr_idx=irr_idx,
        irr_idx_tax=irr_idx_tax,
        b_irr_hold=b_irr_hold,
        gap_idx=(irr_idx - b_irr_hold) if (irr_idx is not None and b_irr_hold is not None) else None,
        gap_idx_tax=(irr_idx_tax - b_irr_hold) if (irr_idx_tax is not None and b_irr_hold is not None) else None,
        ex3_gap=ex3_gap,
        profit_idx=sum(x['val_idx'] for x in lots) - put_in,
        profit_idx_tax=sum(x['val_idx_tax'] for x in lots) - put_in,
        rec_cash=rec_cash,
        rec_idx=rec_idx,
        worst_yr=worst_yr,
    )


def calendar_year_twr_lots(lots, start, end, stock_data, bench_data):
    """Daily TWR supporting multiple lots per symbol."""
    b_dates = [d for d in bench_data['dates'] if start <= d <= end]
    buys_by_day = defaultdict(list)
    sells_by_day = defaultdict(list)
    for idx_lot, lot in enumerate(lots):
        buys_by_day[lot['buy_date']].append((idx_lot, lot))
        if lot['exited']:
            sells_by_day[lot['exit_date']].append((idx_lot, lot))

    active = {}  # lot_id -> (sym, shares)
    cash = 0.0
    yr_prod = defaultdict(lambda: 1.0)
    yr_days = defaultdict(int)
    prev_val = 0.0
    prev_d = None

    for d in b_dates:
        if prev_d is not None and cash > 0:
            cash *= (1.0 + CASH_RATE) ** ((d - prev_d).days / 365.0)
        for lid, lot in sells_by_day.get(d, []):
            if lid in active:
                del active[lid]
                cash += lot['proceeds']
        new_buys = buys_by_day.get(d, [])
        inflow = len(new_buys) * PER_TRADE
        for lid, lot in new_buys:
            active[lid] = (lot['symbol'], lot['shares'])
        if not active and cash <= 0:
            prev_d = d
            continue
        sval = 0.0
        for sym, sh in active.values():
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

    def table_for(cfgs, pools, bench, bench_name):
        rows = []
        evs = {}
        for name, cfg in cfgs:
            ev = evaluate_strategy(pools, stock_data, bench, cfg)
            evs[name] = ev
            wy = f"{ev['worst_yr'][0]*100:+.1f}% ({ev['worst_yr'][1]})" if ev['worst_yr'][0] is not None else '–'
            rc = ev['rec_cash']
            ri = ev['rec_idx']
            rows.append([
                name,
                f"{ev['n']} ({ev['uniq']})",
                ev['sold'],
                f"{ev['avg_hold']:.1f}y",
                pct(ev['irr_held']),
                pts(ev['gap_held']),
                pct(ev['irr_idx']),
                pts(ev['gap_idx']),
                pct(ev['irr_idx_tax']),
                pts(ev['ex3_gap']),
                f"${rc['new_money']:,.0f}",
                f"{pct(rc['irr'])} / {pct(ri['irr'])}",
                f"{ev['profit_idx_tax']:+,.0f}",
                wy,
            ])
        head = [
            'Variant', 'Buys (stocks)', 'Sold', 'Avg hold', 'Held IRR', f'vs {bench_name} match',
            f'to {bench_name}', 'Gap', '−20% tax', 'Ex-top-3',
            'Recycled new $', f'Recycled IRR (cash/{bench_name})', 'Profit ($ −tax)', 'Worst yr',
        ]
        return md_table(head, rows), evs

    # PART 1: Leaves S&P 500 combined with Close < SMA 200 - 3% (1 buy ever)
    p1_cfgs = [
        ('Hold forever (baseline)', dict(exit='hold', reentry='none')),
        ('Leaves S&P 500 (1st Jan off)', dict(exit=('leave', 1), reentry='none')),
        ('Leaves S&P 500 AND Close < SMA200−3%', dict(exit=('leave_and_sma200', (1, 0.03)), reentry='none')),
        ('Leaves S&P 500 (2nd Jan) AND Close < SMA200−3%', dict(exit=('leave_and_sma200', (2, 0.03)), reentry='none')),
        ('Close < SMA200−3% alone', dict(exit=('sma200_buf', 0.03), reentry='none')),
        ('Leaves S&P 500 OR Close < SMA200−3%', dict(exit=('leave_or_sma200', (1, 0.03)), reentry='none')),
        ('Leaves S&P 500 OR (After 2y: <SMA200−3%)', dict(exit=('leave_or_sma200_after', (1, 504, 0.03)), reentry='none')),
        ('Leaves S&P 500 OR (After 4y: <SMA200−3%)', dict(exit=('leave_or_sma200_after', (1, 1008, 0.03)), reentry='none')),
        ('Leaves S&P 500 OR (After 5y: <SMA200−3%)', dict(exit=('leave_or_sma200_after', (1, 1260, 0.03)), reentry='none')),
        ('Leaves S&P 500 OR (After 8y: <SMA200−3%)', dict(exit=('leave_or_sma200_after', (1, 2016, 0.03)), reentry='none')),
    ]

    # PART 2: Re-entry after exit (Time 1y, SMA200-3%, Leaves+SMA200-3%)
    p2_cfgs = [
        ('Hold forever (1 buy/stock baseline)', dict(exit='hold', reentry='none')),
        ('Time 1y exit + re-enter immediately', dict(exit=('days', 252), reentry='after_exit', exit_cd=0)),
        ('Time 1y exit + re-enter after 1y wait', dict(exit=('days', 252), reentry='after_exit', exit_cd=252)),
        ('Close < SMA200−3% + re-enter immediately', dict(exit=('sma200_buf', 0.03), reentry='after_exit', exit_cd=0)),
        ('Close < SMA200−3% + re-enter after 60d wait', dict(exit=('sma200_buf', 0.03), reentry='after_exit', exit_cd=60)),
        ('Close < SMA200−3% + re-enter after 1y wait', dict(exit=('sma200_buf', 0.03), reentry='after_exit', exit_cd=252)),
        ('Time 1y OR <SMA200−3% + re-enter', dict(exit=('days_or_sma200', (252, 0.03)), reentry='after_exit', exit_cd=0)),
        ('Leaves AND <SMA200−3% + re-enter', dict(exit=('leave_and_sma200', (1, 0.03)), reentry='after_exit', exit_cd=0)),
    ]

    # PART 3: Repeat buys on new +70% legs while holding
    p3_cfgs = [
        ('Hold forever, 1 buy/stock (baseline)', dict(exit='hold', reentry='none')),
        ('Repeat every >=1y cooldown (hold)', dict(exit='hold', reentry='repeat_cd', repeat_days=252)),
        ('Repeat every >=2y cooldown (hold)', dict(exit='hold', reentry='repeat_cd', repeat_days=504)),
        ('Repeat every >=3y cooldown (hold)', dict(exit='hold', reentry='repeat_cd', repeat_days=756)),
        ('New +70% leg above last buy (>=1y, hold)', dict(exit='hold', reentry='repeat_leg', repeat_days=252, leg_gain=0.70)),
        ('New +70% leg above last buy (no time cd, hold)', dict(exit='hold', reentry='repeat_leg', repeat_days=10, leg_gain=0.70)),
        ('New +70% leg, cap 3 buys/stock (hold)', dict(exit='hold', reentry='repeat_leg', repeat_days=252, leg_gain=0.70, max_buys=3)),
        ('New leg after <SMA200 reset (>=1y, hold)', dict(exit='hold', reentry='repeat_reset', repeat_days=252)),
        ('New +70% leg (>=1y) + Leaves AND <SMA200−3%', dict(exit=('leave_and_sma200', (1, 0.03)), reentry='repeat_leg', repeat_days=252, leg_gain=0.70)),
        ('New leg after <SMA200 reset + Leaves AND <SMA200−3%', dict(exit=('leave_and_sma200', (1, 0.03)), reentry='repeat_reset', repeat_days=252)),
        ('Repeat >=1y + Leaves AND <SMA200−3%', dict(exit=('leave_and_sma200', (1, 0.03)), reentry='repeat_cd', repeat_days=252)),
        ('Repeat >=1y + Leaves OR (After 5y: <SMA200−3%)', dict(exit=('leave_or_sma200_after', (1, 1260, 0.03)), reentry='repeat_cd', repeat_days=252)),
    ]

    t1_nq, ev1_nq = table_for(p1_cfgs, nq_pools, qqq, 'QQQ')
    t2_nq, ev2_nq = table_for(p2_cfgs, nq_pools, qqq, 'QQQ')
    t3_nq, ev3_nq = table_for(p3_cfgs, nq_pools, qqq, 'QQQ')

    # Out-of-sample check on key strategies from Parts 1-3
    oos_cfgs = [
        ('Hold forever (1 buy/stock)', dict(exit='hold', reentry='none')),
        ('Leaves AND <SMA200−3% (1 buy)', dict(exit=('leave_and_sma200', (1, 0.03)), reentry='none')),
        ('Time 1y + re-enter immediately', dict(exit=('days', 252), reentry='after_exit', exit_cd=0)),
        ('Close < SMA200−3% + re-enter', dict(exit=('sma200_buf', 0.03), reentry='after_exit', exit_cd=0)),
        ('Repeat >=1y cooldown (hold)', dict(exit='hold', reentry='repeat_cd', repeat_days=252)),
        ('New +70% leg (>=1y, hold)', dict(exit='hold', reentry='repeat_leg', repeat_days=252, leg_gain=0.70)),
        ('New leg after <SMA200 reset (hold)', dict(exit='hold', reentry='repeat_reset', repeat_days=252)),
        ('New +70% leg + Leaves AND <SMA200−3%', dict(exit=('leave_and_sma200', (1, 0.03)), reentry='repeat_leg', repeat_days=252, leg_gain=0.70)),
    ]
    t_oos, _ = table_for(oos_cfgs, ot_pools, spy, 'SPY')

    # Diagnostic: which stocks were sold by "Leaves S&P 500 AND Close < SMA200-3%"?
    leave_and_lots = [x for x in ev1_nq['Leaves S&P 500 AND Close < SMA200−3%']['lots'] if x['exited']]
    leave_only_lots = [x for x in ev1_nq['Leaves S&P 500 (1st Jan off)']['lots'] if x['exited']]
    # Diagnostic: which stocks got repeat buys in "New +70% leg (>=1y, hold)"?
    by_sym_leg = defaultdict(list)
    for x in ev3_nq['New +70% leg above last buy (>=1y, hold)']['lots']:
        by_sym_leg[x['symbol']].append(x)
    multi_leg = sorted(((s, ls_) for s, ls_ in by_sym_leg.items() if len(ls_) > 1), key=lambda kv: -len(kv[1]))

    out = [
        '# Leaders: Leaves S&P 500 + SMA 200 exits, re-entry, and repeat +70% legs (2007–2026)',
        '',
        f'Generated by `research/leaders/leaders_reentry.py`. Continuous 20-year timeline (2007-01-01 to {last_date}), '
        'annual Jan 1 S&P 500 membership refresh, 2-rule entry (`stock_12m >= +70% + max(0, idx_12m)`, `>= 10%` off 52w high), '
        '$200/buy, 0.2% cost on buy and sell, 20% Spanish tax on positive realized gains.',
        '',
        '## Columns',
        '',
        '- **to QQQ / Gap / −20% tax:** per-signal financing ($200 each), sale proceeds rotated into QQQ until 2026 (pre-tax & after 20% tax).',
        '- **Recycled new $ / Recycled IRR (cash / QQQ):** self-funding pool where after-tax sale proceeds pay future $200 buys first; idle pool sits in 3% cash or QQQ.',
        '',
        '## Part 1: "Leaves S&P 500" combined with "Close < SMA 200 − 3%" (Nasdaq, 1 buy/stock)',
        '',
        t1_nq,
        '',
        f'- `Leaves S&P 500 (1st Jan off)` sold {len(leave_only_lots)} stocks; `Leaves S&P 500 AND Close < SMA200−3%` sold {len(leave_and_lots)} stocks:',
        '',
        md_table(['Symbol', 'Buy date', 'Exit date', 'Exit return', 'Hold to 2026 return'],
                 [[x['symbol'], str(x['buy_date']), str(x['exit_date']),
                   f"{(x['proceeds']/PER_TRADE-1)*100:+.0f}%",
                   f"{(x['shares']*stock_data[x['symbol']]['adjs'][-1]/PER_TRADE-1)*100:+.0f}%"]
                  for x in leave_and_lots]),
        '',
        '## Part 2: Re-entry after exit (Nasdaq)',
        '',
        t2_nq,
        '',
        '## Part 3: Repeat buys on new +70% legs while holding (Nasdaq)',
        '',
        t3_nq,
        '',
        '### Multi-buy stocks in `New +70% leg above last buy (>=1y, hold)`',
        '',
        md_table(['Symbol', 'Buys', 'Buy dates', 'Total put in', '2026 value', 'Multiple'],
                 [[s, len(ls_), ', '.join(str(x['buy_date']) for x in ls_),
                   f"${len(ls_)*PER_TRADE:,.0f}", f"${sum(x['proceeds'] for x in ls_):,.0f}",
                   f"{sum(x['proceeds'] for x in ls_)/(len(ls_)*PER_TRADE):.1f}x"]
                  for s, ls_ in multi_leg]),
        '',
        '## Part 4: Out-of-sample check (non-Nasdaq S&P 500 vs SPY)',
        '',
        t_oos,
        '',
    ]

    out_path = RESEARCH / 'out' / 'leaders-reentry.md'
    out_path.write_text('\n'.join(out), encoding='utf-8')
    print(f'Wrote {out_path} ({len(out)} lines)')


if __name__ == '__main__':
    main()
