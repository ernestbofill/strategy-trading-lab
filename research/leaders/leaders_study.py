"""Leaders strategy study: strong 12-month winners bought on a pullback, hold to period end, 1 buy per stock.

Usage: python3 research/leaders/leaders_study.py

Universe: historical S&P 500 members at each 4-year period's start (2007-10 to 2023-26, from
research/data/draft-8y-refresh12m.json), split into Nasdaq-listed (primary, benchmarked against QQQ)
and non-Nasdaq S&P 500 (out of sample, benchmarked against SPY).

Execution: signal read on adjusted close on day t; trade bought at next trading day's adjusted open
(0.1% fee + 0.1% spread = 0.2% cost), fixed $200 per signal (no budget limit), 1 buy per stock per
period, held to period end.

Writes research/out/leaders-study.md and research/out/leaders-trades.csv.
"""
import bisect
import csv
import datetime as dt
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

RESEARCH = Path(__file__).resolve().parents[1]
sys.path.append(str(RESEARCH))  # research/: stl_data, after this folder
from stl_data import md_table  # noqa: E402

NASDAQ_EXCHANGES = ('NMS', 'NGM', 'NCM')
PER_TRADE = 200.0
COSTS = 0.002  # 0.1% fee + 0.1% spread


def load_exchange(symbol):
    for sub in ('chart', 'search'):
        p = RESEARCH / 'data' / 'yahoo' / sub / f'{symbol}.json'
        if not p.exists():
            continue
        j = json.loads(p.read_text(encoding='utf-8'))
        if sub == 'chart':
            try:
                ex = j['chart']['result'][0]['meta'].get('exchangeName')
                if ex:
                    return ex
            except (KeyError, IndexError, TypeError):
                pass
        else:
            for q in j.get('quotes', []):
                if q.get('symbol', '').upper() == symbol.upper():
                    return q.get('exchange')
    return None


def load_bars(symbol):
    p = RESEARCH / 'data' / 'prices' / f'{symbol}.csv'
    if not p.exists():
        return None
    dates, opens, adjs = [], [], []
    with open(p, encoding='utf-8') as f:
        for r in csv.DictReader(f):
            dates.append(dt.date.fromisoformat(r['date']))
            opens.append(float(r['open']))
            adjs.append(float(r['adj']))
    if not dates:
        return None
    return dates, opens, adjs


def rolling_sma(vals, n):
    out = [None] * len(vals)
    s = 0.0
    for i, v in enumerate(vals):
        s += v
        if i >= n:
            s -= vals[i - n]
        if i >= n - 1:
            out[i] = s / n
    return out


def rolling_high(vals, n):
    from collections import deque
    out = [None] * len(vals)
    dq = deque()
    for i, v in enumerate(vals):
        while dq and dq[0] <= i - n:
            dq.popleft()
        while dq and vals[dq[-1]] <= v:
            dq.pop()
        dq.append(i)
        if i >= n - 1:
            out[i] = vals[dq[0]]
    return out


def precompute(dates, opens, adjs):
    n = len(adjs)
    sma50 = rolling_sma(adjs, 50)
    sma120 = rolling_sma(adjs, 120)
    sma200 = rolling_sma(adjs, 200)
    hi252 = rolling_high(adjs, 252)
    ret252 = [None] * n
    peak_ret252 = [None] * n
    dd252 = [None] * n
    for i in range(252, n):
        base = adjs[i - 252]
        if base > 0:
            ret252[i] = adjs[i] / base - 1.0
            if hi252[i] is not None:
                peak_ret252[i] = hi252[i] / base - 1.0
        if hi252[i] and hi252[i] > 0:
            dd252[i] = 1.0 - adjs[i] / hi252[i]
    return dict(
        dates=dates,
        opens=opens,
        adjs=adjs,
        date_idx={d: i for i, d in enumerate(dates)},
        sma={50: sma50, 120: sma120, 200: sma200},
        hi252=hi252,
        ret252=ret252,
        peak_ret252=peak_ret252,
        dd252=dd252,
    )


def xirr(flows):
    """Annualized money-weighted return for [(date, amount)] sorted by date."""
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

    def npv(r):
        return sum(v / ((1.0 + r) ** ((d - t0).days / 365.0)) for d, v in flows)

    lo, hi = -0.99, 10.0
    if npv(lo) < 0:
        return -0.99
    while npv(hi) > 0 and hi < 1000:
        hi *= 2
    for _ in range(120):
        mid = (lo + hi) / 2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def index_filter_ok(idx_data, d, mode):
    if mode == 'off':
        return True
    i = idx_data['date_idx'].get(d)
    if i is None:
        i = bisect.bisect_right(idx_data['dates'], d) - 1
        if i < 0:
            return False
    c = idx_data['adjs'][i]
    s50 = idx_data['sma'][50][i]
    s120 = idx_data['sma'][120][i]
    s200 = idx_data['sma'][200][i]
    if mode == 'sma200':
        return s200 is not None and c > s200
    if mode == 'sma200+3':
        return s200 is not None and c > s200 * 1.03
    if mode == 'sma120':
        return s120 is not None and c > s120
    if mode == 'golden':
        return s50 is not None and s200 is not None and s50 > s200
    if mode == 'sma200_rising':
        prev = idx_data['sma'][200][i - 20] if i >= 20 else None
        return s200 is not None and prev is not None and c > s200 and s200 > prev
    raise ValueError(f'Unknown index filter: {mode}')


def run_period(symbols, start, end, stock_data, bench_data, cfg):
    """Run one 4-year period and return trades + metrics."""
    min_gain = cfg['min_gain']
    gain_mode = cfg.get('gain_mode', 'close')  # 'close' (ret252) or 'peak' (peak_ret252)
    dd_lo = cfg['dd_lo']
    dd_hi = cfg['dd_hi']
    sma_n = cfg['sma']  # None, 50, 120, 200
    sma_rising = cfg.get('sma_rising', False)
    stacked = cfg.get('stacked', False)  # sma50 > sma200
    up_day = cfg.get('up_day', False)
    idx_mode = cfg.get('idx_filter', 'off')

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

        ret_arr = sd['ret252'] if gain_mode == 'close' else sd['peak_ret252']
        dd_arr = sd['dd252']
        sma_arr = sd['sma'][sma_n] if sma_n else None
        s50_arr = sd['sma'][50]
        s200_arr = sd['sma'][200]

        for i in range(max(i0, 252), i_end):  # i_end is exclusive so i+1 <= i_end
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
                if sma_rising:
                    prev_sv = sma_arr[i - 20] if i >= 20 else None
                    if prev_sv is None or sv <= prev_sv:
                        continue
            if stacked:
                if s50_arr[i] is None or s200_arr[i] is None or s50_arr[i] <= s200_arr[i]:
                    continue
            if up_day and adjs[i] <= adjs[i - 1]:
                continue
            if not index_filter_ok(bench_data, d, idx_mode):
                continue

            # Signal fires on close[i]; buy at next trading day open[i+1]
            buy_i = i + 1
            buy_date = dates[buy_i]
            buy_px = opens[buy_i]
            if buy_px <= 0:
                continue
            end_px = adjs[i_end]
            end_date = dates[i_end]
            shares = PER_TRADE * (1.0 - COSTS) / buy_px
            val_end = shares * end_px
            t_ret = val_end / PER_TRADE - 1.0

            # Same-day benchmark buy at open
            bi = bisect.bisect_left(b_dates, buy_date)
            if bi >= len(b_dates):
                bi = len(b_dates) - 1
            b_buy_date = b_dates[bi]
            b_buy_px = b_opens[bi]
            b_shares = PER_TRADE * (1.0 - COSTS) / b_buy_px
            b_val_end = b_shares * b_end_px
            b_ret = b_val_end / PER_TRADE - 1.0

            # Fixed 1-year (252 trading days) forward return if available in full history
            fwd1y = None
            b_fwd1y = None
            if buy_i + 252 < len(adjs):
                fwd1y = (adjs[buy_i + 252] / buy_px) * (1.0 - COSTS) - 1.0
                bi_1y = bisect.bisect_left(b_dates, dates[buy_i + 252])
                if bi_1y < len(b_adjs):
                    b_fwd1y = (b_adjs[bi_1y] / b_buy_px) * (1.0 - COSTS) - 1.0

            trades.append(dict(
                symbol=sym,
                signal_date=d,
                buy_date=buy_date,
                buy_px=buy_px,
                end_date=end_date,
                end_px=end_px,
                shares=shares,
                val_end=val_end,
                ret=t_ret,
                b_buy_date=b_buy_date,
                b_val_end=b_val_end,
                b_ret=b_ret,
                excess=t_ret - b_ret,
                fwd1y=fwd1y,
                b_fwd1y=b_fwd1y,
                gain_at_sig=g,
                dd_at_sig=dd,
                delisted_early=end_date < b_end_date - dt.timedelta(days=14),
            ))
            break  # 1 buy per stock per period

    # Compute period IRRs (terminal value at period end date, matching nasdaq_draws.py)
    if trades:
        flows = [(t['buy_date'], -PER_TRADE) for t in trades] + [(b_end_date, sum(t['val_end'] for t in trades))]
        b_flows = [(t['b_buy_date'], -PER_TRADE) for t in trades] + [(b_end_date, sum(t['b_val_end'] for t in trades))]
        strat_irr = xirr(flows)
        bench_same_irr = xirr(b_flows)
    else:
        strat_irr = None
        bench_same_irr = None

    # Calendar-year daily TWR on invested holdings within this period
    cal_twr = calendar_year_twr(trades, start, b_end_date, stock_data, bench_data)

    return dict(
        trades=trades,
        n=len(trades),
        put_in=len(trades) * PER_TRADE,
        val_end=sum(t['val_end'] for t in trades),
        b_val_end=sum(t['b_val_end'] for t in trades),
        irr=strat_irr,
        bench_same_irr=bench_same_irr,
        cal_twr=cal_twr,
    )


def calendar_year_twr(trades, start, end, stock_data, bench_data):
    """Exact daily time-weighted return per full calendar year with open-of-day inflows."""
    if not trades:
        return {}
    b_dates = [d for d in bench_data['dates'] if start <= d <= end]
    by_day = defaultdict(list)
    for t in trades:
        by_day[t['buy_date']].append(t)

    # Active positions: sym -> (shares, last_known_px)
    active = {}
    yr_prod = defaultdict(lambda: 1.0)
    yr_days = defaultdict(int)
    prev_val = 0.0

    for d in b_dates:
        new_trades = by_day.get(d, [])
        inflow = len(new_trades) * PER_TRADE
        for t in new_trades:
            active[t['symbol']] = t['shares']

        if not active:
            continue

        cur_val = 0.0
        for sym, sh in active.items():
            sd = stock_data[sym]
            idx = sd['date_idx'].get(d)
            if idx is None:
                idx = bisect.bisect_right(sd['dates'], d) - 1
            if idx >= 0:
                cur_val += sh * sd['adjs'][idx]

        denom = prev_val + inflow
        if denom > 0:
            r = cur_val / denom - 1.0
            yr_prod[d.year] *= (1.0 + r)
            yr_days[d.year] += 1
        prev_val = cur_val

    return {y: yr_prod[y] - 1.0 for y in yr_prod if yr_days[y] >= 120}


def pool_and_bench_start(symbols, start, end, stock_data, bench_data):
    b_dates, b_opens, b_adjs = bench_data['dates'], bench_data['opens'], bench_data['adjs']
    bi0 = bisect.bisect_left(b_dates, start)
    bi1 = bisect.bisect_right(b_dates, end) - 1
    b_val = PER_TRADE * (1.0 - COSTS) * b_adjs[bi1] / b_opens[bi0]
    b_irr = xirr([(b_dates[bi0], -PER_TRADE), (b_dates[bi1], b_val)])

    flows, total_val = [], 0.0
    for sym in symbols:
        sd = stock_data.get(sym)
        if not sd:
            continue
        i0 = bisect.bisect_left(sd['dates'], start)
        i1 = bisect.bisect_right(sd['dates'], end) - 1
        if i0 >= len(sd['dates']) or i1 <= i0:
            continue
        flows.append((sd['dates'][i0], -PER_TRADE))
        total_val += PER_TRADE * (1.0 - COSTS) * sd['adjs'][i1] / sd['opens'][i0]
    flows.append((b_dates[bi1], total_val))
    p_irr = xirr(flows)
    return p_irr, b_irr


def evaluate_config(periods_info, stock_data, bench_data, cfg):
    res = {}
    all_trades = []
    irrs, b_irrs, gaps = [], [], []
    worst_yr = (None, None)
    for label, start, end, syms in periods_info:
        r = run_period(syms, start, end, stock_data, bench_data, cfg)
        res[label] = r
        all_trades.extend(r['trades'])
        if r['irr'] is not None and r['bench_same_irr'] is not None:
            irrs.append(r['irr'])
            b_irrs.append(r['bench_same_irr'])
            gaps.append(r['irr'] - r['bench_same_irr'])
        for y, v in r['cal_twr'].items():
            if worst_yr[0] is None or v < worst_yr[0]:
                worst_yr = (v, y)

    wins = sum(1 for t in all_trades if t['ret'] > 0)
    beat_b = sum(1 for t in all_trades if t['excess'] > 0)
    fwd = [t['fwd1y'] - t['b_fwd1y'] for t in all_trades if t['fwd1y'] is not None and t['b_fwd1y'] is not None]
    p_wins = sum(1 for g in gaps if g > 0)
    return dict(
        periods=res,
        trades=all_trades,
        total_trades=len(all_trades),
        avg_irr=statistics.mean(irrs) if irrs else None,
        avg_b_irr=statistics.mean(b_irrs) if b_irrs else None,
        avg_gap=statistics.mean(gaps) if gaps else None,
        periods_ahead=f'{p_wins}/{len(gaps)}',
        win_rate=wins / len(all_trades) if all_trades else None,
        beat_bench_rate=beat_b / len(all_trades) if all_trades else None,
        med_excess=statistics.median(t['excess'] for t in all_trades) if all_trades else None,
        avg_excess=statistics.mean(t['excess'] for t in all_trades) if all_trades else None,
        fwd1y_excess=statistics.mean(fwd) if fwd else None,
        fwd1y_med=statistics.median(fwd) if fwd else None,
        worst_yr=worst_yr,
    )


def pct(v, sign=True):
    if v is None:
        return '–'
    return f'{v * 100:+.1f}%' if sign else f'{v * 100:.1f}%'


def pts(v):
    return '–' if v is None else f'{v * 100:+.1f}'


def main():
    draft = json.loads((RESEARCH / 'data' / 'draft-8y-refresh12m.json').read_text(encoding='utf-8'))
    qqq_raw = load_bars('QQQ')
    spy_raw = load_bars('SPY')
    assert qqq_raw and spy_raw, 'Missing QQQ or SPY prices'
    qqq = precompute(*qqq_raw)
    spy = precompute(*spy_raw)
    last_date = qqq['dates'][-1]

    period_defs = [
        ('2007–10', dt.date(2007, 1, 1), dt.date(2010, 12, 31)),
        ('2011–14', dt.date(2011, 1, 1), dt.date(2014, 12, 31)),
        ('2015–18', dt.date(2015, 1, 1), dt.date(2018, 12, 31)),
        ('2019–22', dt.date(2019, 1, 1), dt.date(2022, 12, 31)),
        ('2023–26', dt.date(2023, 1, 1), last_date),
    ]

    all_syms = sorted({c['symbol'] for _, s, _ in period_defs for c in draft[str(s)]['eligible']})
    exchanges = {s: load_exchange(s) for s in all_syms}
    stock_data = {}
    for s in all_syms:
        b = load_bars(s)
        if b:
            stock_data[s] = precompute(*b)

    nasdaq_periods, other_periods = [], []
    for label, start, end in period_defs:
        elig = [c['symbol'] for c in draft[str(start)]['eligible'] if c['symbol'] in stock_data]
        nq = [s for s in elig if exchanges.get(s) in NASDAQ_EXCHANGES]
        ot = [s for s in elig if exchanges.get(s) is not None and exchanges.get(s) not in NASDAQ_EXCHANGES]
        nasdaq_periods.append((label, start, end, nq))
        other_periods.append((label, start, end, ot))

    # Baselines per period
    nq_base = {lbl: pool_and_bench_start(syms, s, e, stock_data, qqq) for lbl, s, e, syms in nasdaq_periods}
    ot_base = {lbl: pool_and_bench_start(syms, s, e, stock_data, spy) for lbl, s, e, syms in other_periods}

    def run_table(configs, periods_info, bench_data, bench_name):
        rows = []
        results = {}
        for name, cfg in configs:
            ev = evaluate_config(periods_info, stock_data, bench_data, cfg)
            results[name] = ev
            wy = f"{ev['worst_yr'][0]*100:+.1f}% ({ev['worst_yr'][1]})" if ev['worst_yr'][0] is not None else '–'
            rows.append([
                name,
                ev['total_trades'],
                pct(ev['avg_irr']),
                pct(ev['avg_b_irr']),
                pts(ev['avg_gap']),
                ev['periods_ahead'],
                pct(ev['beat_bench_rate'], sign=False),
                pts(ev['med_excess']),
                pts(ev['fwd1y_excess']),
                wy,
            ])
        head = [
            'Variant', 'Trades', 'IRR', f'{bench_name} same days', 'Gap (pts/yr)',
            'Periods ahead', f'Trades > {bench_name}', 'Med excess', '1y fwd excess', 'Worst year',
        ]
        return md_table(head, rows), results

    # 1. Core sweep: min 12m gain (point-to-point vs peak), with base zone 5-15%, SMA 120, QQQ > SMA 200
    base = dict(min_gain=0.60, gain_mode='close', dd_lo=0.05, dd_hi=0.15, sma=120, up_day=False, idx_filter='sma200')

    gain_cfgs = [
        ('12m close >= +50%', {**base, 'min_gain': 0.50}),
        ('12m close >= +60% (base)', {**base, 'min_gain': 0.60}),
        ('12m close >= +70%', {**base, 'min_gain': 0.70}),
        ('12m close >= +80%', {**base, 'min_gain': 0.80}),
        ('12m close >= +100%', {**base, 'min_gain': 1.00}),
        ('12m peak >= +60%', {**base, 'min_gain': 0.60, 'gain_mode': 'peak'}),
        ('12m peak >= +70%', {**base, 'min_gain': 0.70, 'gain_mode': 'peak'}),
        ('12m peak >= +80%', {**base, 'min_gain': 0.80, 'gain_mode': 'peak'}),
    ]

    # 2. Pullback zone sweep (at +60% close, SMA 120, QQQ > SMA 200)
    zone_cfgs = [
        ('Near high: 0%–5% below 52w high', {**base, 'dd_lo': 0.00, 'dd_hi': 0.05}),
        ('Shallow dip: 3%–12%', {**base, 'dd_lo': 0.03, 'dd_hi': 0.12}),
        ('Base dip: 5%–15%', {**base, 'dd_lo': 0.05, 'dd_hi': 0.15}),
        ('Wider dip: 5%–20%', {**base, 'dd_lo': 0.05, 'dd_hi': 0.20}),
        ('Mid dip: 8%–20%', {**base, 'dd_lo': 0.08, 'dd_hi': 0.20}),
        ('Deep dip: 10%–25%', {**base, 'dd_lo': 0.10, 'dd_hi': 0.25}),
        ('No upper cap: >= 5% below high', {**base, 'dd_lo': 0.05, 'dd_hi': 1.00}),
        ('No pullback rule: any 0%–100%', {**base, 'dd_lo': 0.00, 'dd_hi': 1.00}),
    ]

    # 3. Trend floor & entry trigger sweep (at +60% close, 5-15%, QQQ > SMA 200)
    trend_cfgs = [
        ('No stock SMA floor', {**base, 'sma': None}),
        ('Close > SMA 50', {**base, 'sma': 50}),
        ('Close > SMA 120 (base)', {**base, 'sma': 120}),
        ('Close > SMA 120 & rising', {**base, 'sma': 120, 'sma_rising': True}),
        ('Close > SMA 200', {**base, 'sma': 200}),
        ('Close > SMA 120 + SMA 50 > SMA 200', {**base, 'sma': 120, 'stacked': True}),
        ('Close > SMA 120 + up day', {**base, 'sma': 120, 'up_day': True}),
        ('Close > SMA 50 + up day', {**base, 'sma': 50, 'up_day': True}),
    ]

    # 4. Reference index filter sweep (at +60% close, 5-15%, SMA 120)
    idx_cfgs = [
        ('Index filter: Off', {**base, 'idx_filter': 'off'}),
        ('QQQ > SMA 200 (base)', {**base, 'idx_filter': 'sma200'}),
        ('QQQ > SMA 200 + 3%', {**base, 'idx_filter': 'sma200+3'}),
        ('QQQ > SMA 200 & rising', {**base, 'idx_filter': 'sma200_rising'}),
        ('QQQ > SMA 120', {**base, 'idx_filter': 'sma120'}),
        ('QQQ SMA 50 > SMA 200', {**base, 'idx_filter': 'golden'}),
    ]

    # 5. Selected combinations (both Nasdaq and Out-of-Sample non-Nasdaq S&P 500)
    key_cfgs = [
        ('Base (+60%, 5–15%, SMA120, idx>SMA200)', base),
        ('No idx filter (+60%, 5–15%, SMA120)', {**base, 'idx_filter': 'off'}),
        ('Near high (+60%, 0–5%, SMA120, idx>SMA200)', {**base, 'dd_lo': 0.00, 'dd_hi': 0.05}),
        ('Stronger (+70%, 5–15%, SMA120, idx>SMA200)', {**base, 'min_gain': 0.70}),
        ('Stronger + up day (+70%, 5–15%, SMA120, up, idx)', {**base, 'min_gain': 0.70, 'up_day': True}),
        ('Very strong (+80%, 5–15%, SMA120, idx>SMA200)', {**base, 'min_gain': 0.80}),
        ('Extreme (+100%, 5–15%, SMA120, idx>SMA200)', {**base, 'min_gain': 1.00}),
        ('Deep dip (+60%, 10–25%, SMA120, idx>SMA200)', {**base, 'dd_lo': 0.10, 'dd_hi': 0.25}),
        ('Strong + deep (+70%, 10–25%, SMA120, idx>SMA200)', {**base, 'min_gain': 0.70, 'dd_lo': 0.10, 'dd_hi': 0.25}),
        ('Very strong + deep (+80%, 10–25%, SMA120, idx)', {**base, 'min_gain': 0.80, 'dd_lo': 0.10, 'dd_hi': 0.25}),
        ('Extreme + deep (+100%, 10–25%, SMA120, idx)', {**base, 'min_gain': 1.00, 'dd_lo': 0.10, 'dd_hi': 0.25}),
        ('Dip-like (+50%, 5–15%, SMA50, stacked, no idx)', dict(min_gain=0.50, gain_mode='close', dd_lo=0.05, dd_hi=0.15, sma=50, stacked=True, idx_filter='off')),
    ]

    t_gain, r_gain = run_table(gain_cfgs, nasdaq_periods, qqq, 'QQQ')
    t_zone, r_zone = run_table(zone_cfgs, nasdaq_periods, qqq, 'QQQ')
    t_trend, r_trend = run_table(trend_cfgs, nasdaq_periods, qqq, 'QQQ')
    t_idx, r_idx = run_table(idx_cfgs, nasdaq_periods, qqq, 'QQQ')
    t_key_nq, r_key_nq = run_table(key_cfgs, nasdaq_periods, qqq, 'QQQ')
    t_key_ot, r_key_ot = run_table(key_cfgs, other_periods, spy, 'SPY')

    # Outlier check (ex-top-3 trades) + per-period gaps for key Nasdaq variants
    ex3_rows = []
    for name, _ in key_cfgs:
        ev = r_key_nq[name]
        top3 = {(t['symbol'], t['buy_date']) for t in sorted(ev['trades'], key=lambda x: x['excess'], reverse=True)[:3]}
        ex_gaps, per_gaps = [], []
        for lbl, _, end, _ in nasdaq_periods:
            r = ev['periods'][lbl]
            per_gaps.append(pts(r['irr'] - r['bench_same_irr']) if r['irr'] is not None else '–')
            rem = [t for t in r['trades'] if (t['symbol'], t['buy_date']) not in top3]
            if rem:
                b_end = qqq['dates'][bisect.bisect_right(qqq['dates'], end) - 1]
                ir1 = xirr([(t['buy_date'], -PER_TRADE) for t in rem] + [(b_end, sum(t['val_end'] for t in rem))])
                ir2 = xirr([(t['b_buy_date'], -PER_TRADE) for t in rem] + [(b_end, sum(t['b_val_end'] for t in rem))])
                if ir1 is not None and ir2 is not None:
                    ex_gaps.append(ir1 - ir2)
        ex3_rows.append([
            name,
            ev['total_trades'],
            pts(ev['avg_gap']),
            pts(statistics.mean(ex_gaps) if ex_gaps else None),
            ', '.join(per_gaps),
        ])
    t_ex3 = md_table(['Variant', 'Trades', 'Gap (pts/yr)', 'Ex-top-3 gap', 'Period gaps (07–10 .. 23–26)'], ex3_rows)

    # Per-period table for base and strongest variant on Nasdaq
    base_ev = r_key_nq['Base (+60%, 5–15%, SMA120, idx>SMA200)']
    s70_ev = r_key_nq['Stronger (+70%, 5–15%, SMA120, idx>SMA200)']
    noidx_ev = r_key_nq['No idx filter (+60%, 5–15%, SMA120)']
    yr_counts = defaultdict(int)
    for t in base_ev['trades']:
        yr_counts[t['buy_date'].year] += 1
    yr_line = ', '.join(f'{y}: {yr_counts[y]}' for y in sorted(yr_counts))

    def period_table(ev, periods_info, base_map, bench_name):
        rows = []
        for label, _, _, syms in periods_info:
            r = ev['periods'][label]
            p_irr, b_start_irr = base_map[label]
            gap = (r['irr'] - r['bench_same_irr']) if (r['irr'] is not None and r['bench_same_irr'] is not None) else None
            rows.append([
                label,
                len(syms),
                r['n'],
                f"{r['put_in']:,.0f}",
                pct(r['irr']),
                pct(r['bench_same_irr']),
                pts(gap),
                pct(p_irr),
                pct(b_start_irr),
                f"{r['val_end'] - r['put_in']:+,.0f}",
            ])
        return md_table([
            'Period', 'Pool', 'Trades', 'Put in', 'Leaders IRR', f'{bench_name} same days',
            'Gap (pts)', 'Pool at start', f'{bench_name} at start', 'Profit ($)',
        ], rows)

    # Top/bottom trades for base config (diagnostic)
    base_trades = sorted(base_ev['trades'], key=lambda t: t['excess'], reverse=True)
    delisted_cnt = sum(1 for t in base_ev['trades'] if t['delisted_early'])

    out = [
        '# Leaders strategy study',
        '',
        f'Generated by `research/leaders/leaders_study.py`. Prices through {last_date}, adjusted for splits and dividends, in dollars.',
        '',
        '## Setup',
        '',
        '- **Primary universe:** all eligible S&P 500 members listed on the Nasdaq at each 4-year period start '
        f"({', '.join(f'{lbl}: {len(syms)}' for lbl, _, _, syms in nasdaq_periods)}).",
        '- **Out-of-sample universe:** non-Nasdaq S&P 500 members at each period start '
        f"({', '.join(f'{lbl}: {len(syms)}' for lbl, _, _, syms in other_periods)}), benchmarked against SPY.",
        '- **Execution:** signal on day `t` adjusted close, bought at day `t+1` adjusted open, $200 per signal, no fixed budget, '
        '0.1% fee + 0.1% spread (0.2% total), **1 buy per stock per period**, held to period end.',
        '- **12-month gain:** point-to-point `close[t] / close[t-252] - 1` (also compared against `high_252[t] / close[t-252] - 1`).',
        '- **Benchmarks:** QQQ (or SPY) bought on the **exact same trade days** with the same $200 (`same days`), plus the pool and index bought at period start.',
        '- **1y fwd excess:** mean 252-trading-day forward return minus index forward return over the exact same 252 days (independent of when in the 4-year period the trade fired).',
        '',
        '## 1. 12-month gain threshold (5–15% below 52w high, close > SMA 120, QQQ > SMA 200)',
        '',
        t_gain,
        '',
        '## 2. Pullback zone below 52-week high (+60% 12m close, close > SMA 120, QQQ > SMA 200)',
        '',
        t_zone,
        '',
        '## 3. Stock uptrend floor and entry trigger (+60% 12m close, 5–15% pullback, QQQ > SMA 200)',
        '',
        t_trend,
        '',
        '## 4. Reference index bull filter (+60% 12m close, 5–15% pullback, close > SMA 120)',
        '',
        t_idx,
        '',
        '## 5. Per-period detail: Base (+60%, 5–15%, SMA 120, QQQ > SMA 200)',
        '',
        period_table(base_ev, nasdaq_periods, nq_base, 'QQQ'),
        '',
        f'- Delisted/acquired before period end in Base trades: {delisted_cnt} of {base_ev["total_trades"]}.',
        f'- Base trades by year: {yr_line}.',
        '',
        '## 6. Per-period detail: Stronger (+70%, 5–15%, SMA 120, QQQ > SMA 200)',
        '',
        period_table(s70_ev, nasdaq_periods, nq_base, 'QQQ'),
        '',
        '## 7. Per-period detail: No index filter (+60%, 5–15%, SMA 120)',
        '',
        period_table(noidx_ev, nasdaq_periods, nq_base, 'QQQ'),
        '',
        '## 8. Key variants: Nasdaq vs Out-of-sample (non-Nasdaq S&P 500)',
        '',
        '### Nasdaq-listed S&P 500 (vs QQQ)',
        '',
        t_key_nq,
        '',
        '### Outlier check (Nasdaq, dropping top 3 trades by excess)',
        '',
        t_ex3,
        '',
        '### Out-of-sample: non-Nasdaq S&P 500 (vs SPY)',
        '',
        t_key_ot,
        '',
        '## 9. Best and worst trades in Base (Nasdaq, sorted by excess vs QQQ)',
        '',
        md_table(
            ['Symbol', 'Buy date', '12m gain', 'DD from 52wH', 'Trade ret', 'QQQ ret', 'Excess'],
            [
                [t['symbol'], str(t['buy_date']), pct(t['gain_at_sig']), pct(-t['dd_at_sig']),
                 pct(t['ret']), pct(t['b_ret']), pct(t['excess'])]
                for t in (base_trades[:10] + base_trades[-10:])
            ],
        ),
        '',
    ]

    out_path = RESEARCH / 'out' / 'leaders-study.md'
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text('\n'.join(out), encoding='utf-8')

    # Save trade CSV for base config
    csv_path = RESEARCH / 'out' / 'leaders-base-trades.csv'
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        fields = ['symbol', 'signal_date', 'buy_date', 'buy_px', 'end_date', 'end_px', 'ret', 'b_ret', 'excess', 'fwd1y', 'b_fwd1y', 'gain_at_sig', 'dd_at_sig', 'delisted_early']
        w = csv.DictWriter(f, fields, extrasaction='ignore')
        w.writeheader()
        w.writerows(base_ev['trades'])

    print('\n'.join(out))
    print(f'\nWrote {out_path} and {csv_path}')


if __name__ == '__main__':
    main()
