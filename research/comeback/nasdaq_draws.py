"""The comeback on random lists of Nasdaq stocks, every signal paid, against the same lists bought at the period's start.

Usage: python research/comeback/nasdaq_draws.py [--market nasdaq|other] [--draws 5] [--size 20] [--per-trade 200] [--seed 20261208]

--market other: the S&P 500 members not listed on the Nasdaq instead (NYSE and others), compared with SPY instead of QQQ.

Per 4-year period (2007–10 to 2023–26, data/draft.json), `draws` random lists of `size` stocks from the period's drawable
S&P 500 members listed on the Nasdaq (Yahoo's exchange today: NMS, NGM or NCM, from data/yahoo/search). Each list runs the
comeback rules of settings/comeback-leaders-8y-refresh27m.json through research/backtest with no budget limit (every signal
paid, `per-trade` a buy, one buy a stock). Against: `per-trade` of each stock on the list bought at the period's first close
and held. Fee and spread 0.1% each, on both. IRR: money-weighted on the money put in.
Writes data/draft-nasdaq-<n>.json, out/comeback-nasdaq-<n>.* (the backtest runs) and out/comeback-nasdaq-draws.md.
"""
import argparse, csv, datetime as dt, json, os, random, statistics, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # research/: stl_data and index_tests

from stl_data import md_table

RESEARCH = Path(__file__).resolve().parents[1]
NASDAQ = ('NMS', 'NGM', 'NCM')
COSTS = 0.002  # Fee and spread, 0.1% each.


def exchange(symbol):
    f = RESEARCH / 'data' / 'yahoo' / 'search' / f'{symbol}.json'
    if not f.exists():
        return None
    q = [x for x in json.loads(f.read_text(encoding='utf-8')).get('quotes', []) if x.get('symbol') == symbol]
    return q[0].get('exchange') if q else None


def prices(symbol):
    with open(RESEARCH / 'data' / 'prices' / f'{symbol}.csv', encoding='utf-8') as f:
        return [(dt.date.fromisoformat(r['date']), float(r['adj'])) for r in csv.DictReader(f)]


def xirr(flows):
    def npv(r):
        t0 = flows[0][0]
        return sum(v / (1 + r) ** ((d - t0).days / 365) for d, v in flows)
    lo, hi = -0.99, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if npv(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


def held(symbols, start, end, per_trade):
    """Each stock bought at its first close on or after start, held, valued at its last close on or before end."""
    flows, put_in, value, last = [], 0.0, 0.0, start
    for s in symbols:
        bars = [b for b in prices(s) if start <= b[0] <= end]
        if not bars:
            continue
        flows.append((bars[0][0], -per_trade))
        put_in += per_trade
        value += per_trade * (1 - COSTS) * bars[-1][1] / bars[0][1]
        last = max(last, bars[-1][0])
    flows.append((last, value))
    return put_in, value, xirr(sorted(flows))


def nasdaq(buys, end, bench='QQQ'):
    """The same money into the index fund: buys is [(day, amount)], valued at its last close on or before end."""
    bars = prices(bench)
    days = [d for d, _ in bars]
    import bisect
    def close_on(d):
        i = bisect.bisect_left(days, d)
        return bars[min(i, len(bars) - 1)]
    units, flows, put_in = 0.0, [], 0.0
    for d, amount in buys:
        day, px = close_on(d)
        units += amount * (1 - COSTS) / px
        flows.append((day, -amount))
        put_in += amount
    last = bars[bisect.bisect_right(days, end) - 1]
    value = units * last[1]
    return put_in, value, xirr(sorted(flows + [(last[0], value)]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--draws', type=int, default=5)
    ap.add_argument('--size', type=int, default=20)
    ap.add_argument('--per-trade', type=float, default=200)
    ap.add_argument('--seed', type=int, default=20261208)
    ap.add_argument('--edge', type=float, default=0, help='Keep a list only if, bought at the start and held, it ends at '
                    'least this %% above the average Nasdaq member of the period; else draw again (a better-than-random picker).')
    ap.add_argument('--repeat', action='store_true', help='A comeback ends with its trade; a new beatdown from the highest '
                    'close since then, and a new turn, buy again, 1 trade each.')
    ap.add_argument('--cap', type=int, default=0, help='With --repeat: at most this many comebacks a stock (0: no cap).')
    ap.add_argument('--market', choices=('nasdaq', 'other'), default='nasdaq', help='Draw from the S&P 500 members '
                    'listed on the Nasdaq, or from the others (and compare with SPY).')
    args = ap.parse_args()
    draft = json.loads((RESEARCH / 'data' / 'draft.json').read_text(encoding='utf-8'))
    other = args.market == 'other'
    market, bench, where = ('sp500x', 'SPY', 'not listed on the Nasdaq') if other else ('nasdaq', 'QQQ', 'listed on the Nasdaq')
    listed = lambda sym: (exchange(sym) is not None and exchange(sym) not in NASDAQ) if other else exchange(sym) in NASDAQ
    pools = {label: [c['symbol'] for c in p['eligible'] if listed(c['symbol'])] for label, p in draft.items()}
    tag = (f'-edge{args.edge:g}' if args.edge else '') + ('-repeat' if args.repeat else '') + (f'-cap{args.cap}' if args.repeat and args.cap else '')
    growth, bar, tries = {}, {}, {}
    if args.edge:  # Each member's end value per 1 bought at the start; the bar is the period's average, plus the edge.
        for label, pool in pools.items():
            start, end = dt.date.fromisoformat(draft[label]['start']), dt.date.fromisoformat(draft[label]['end'])
            growth[label] = {sym: held([sym], start, end, 1.0)[1] for sym in pool}
            bar[label] = statistics.mean(growth[label].values()) * (1 + args.edge / 100)
    rng = random.Random(args.seed)
    lists = {}

    def draw(label, pool):
        while True:
            tries[label] = tries.get(label, 0) + 1
            picked = rng.sample(pool, args.size)
            if not args.edge or statistics.mean(growth[label][x] for x in picked) >= bar[label]:
                return sorted(picked)

    for n in range(1, args.draws + 1):
        drawn = {label: draw(label, pool) for label, pool in pools.items()}
        lists[n] = drawn
        (RESEARCH / 'data' / f'draft-{market}{tag}-{n}.json').write_text(json.dumps(
            {label: dict(start=draft[label]['start'], end=draft[label]['end'], partial=draft[label]['partial'],
                         leaders=[dict(symbol=s, group='Random draw') for s in drawn[label]], eligible=[])
             for label in drawn}, indent=1), encoding='utf-8')
        subprocess.run(['dotnet', 'run', '--project', str(RESEARCH / 'backtest'), '--', str(RESEARCH / 'settings' / 'comeback-leaders-8y-refresh27m.json'),
                        '--set', 'yearsAPeriod=4', '--set', 'periodCount=null', '--set', 'periodStep=null', '--set', 'refreshMonths=0',
                        '--set', f'draft=draft-{market}{tag}-{n}.json', '--set', f'perTrade={args.per_trade:g}',
                        '--set', 'budget=1000000000', '--set', 'monthlyLimit=1000000000', '--name', f'comeback-{market}{tag}-{n}']
                       + (['--set', 'repeat=true', '--set', f'tradesAStock={args.cap or 50}'] if args.repeat else []),
                       check=True, stdout=subprocess.DEVNULL)

    rows, per_period, ndx = [], {}, {}
    for n in lists:
        with open(RESEARCH / 'out' / f'comeback-{market}{tag}-{n}-periods.csv', encoding='utf-8') as f:
            strat = {r['period']: r for r in csv.DictReader(f) if r['line'] == 'Strategy'}
        for label, syms in lists[n].items():
            p = draft[label]
            start, end = dt.date.fromisoformat(p['start']), dt.date.fromisoformat(p['end'])
            put_in, value, irr = held(syms, start, end, args.per_trade)
            s = strat.get(label)
            s_irr = float(s['rate']) if s and s['rate'] else None
            s_in, s_val = (float(s['invested']), float(s['end_value'])) if s else (0.0, 0.0)
            buys = int(s['trades']) if s else 0
            per_period.setdefault(label, []).append((s_irr, irr, buys, s_in, s_val, put_in, value))
            with open(RESEARCH / 'out' / f'comeback-{market}{tag}-{n}-trades.csv', encoding='utf-8') as f:
                days_in = [(dt.date.fromisoformat(r['date']), float(r['amount'])) for r in csv.DictReader(f)
                           if r['period'] == label and r['side'] == 'Buy']
            q_in, q_val, q_irr = nasdaq(days_in, end, bench) if days_in else (0.0, 0.0, None)
            ndx.setdefault(label, []).append((s_irr, q_irr, s_val - s_in, q_val - q_in))
            rows.append([label, str(n), ', '.join(syms), str(buys), f'{s_in:,.0f}', f'{s_val - s_in:,.0f}',
                         f'{s_irr:.1%}' if s_irr is not None else '–', f'{value - put_in:,.0f}', f'{irr:.1%}',
                         f'{(s_irr - irr) * 100:+.1f}' if s_irr is not None else '–'])

    summary = []
    for label, rs in per_period.items():
        got = [r for r in rs if r[0] is not None]
        summary.append([label, str(len(pools[label])), f'{statistics.mean(r[2] for r in rs):.1f}',
                        f'{statistics.mean(r[3] for r in rs):,.0f}',
                        f'{statistics.mean(r[0] for r in got):.1%}' if got else '–', f'{statistics.mean(r[1] for r in rs):.1%}',
                        f'{sum(r[0] > r[1] for r in got)} of {len(rs)}',
                        f'{statistics.mean(r[4] - r[3] for r in rs):,.0f}', f'{statistics.mean(r[6] - r[5] for r in rs):,.0f}'])
    allr = [r for rs in per_period.values() for r in rs if r[0] is not None]
    summary.append(['All', '', f'{statistics.mean(r[2] for rs in per_period.values() for r in rs):.1f}', '',
                    f'{statistics.mean(r[0] for r in allr):.1%}', f'{statistics.mean(r[1] for rs in per_period.values() for r in rs):.1%}',
                    f'{sum(r[0] > r[1] for r in allr)} of {sum(len(rs) for rs in per_period.values())}', '', ''])
    nrows = []
    for label, rs in ndx.items():
        p = draft[label]
        start, end = dt.date.fromisoformat(p['start']), dt.date.fromisoformat(p['end'])
        q_in, q_val, q_irr = nasdaq([(start, args.size * args.per_trade)], end, bench)
        got = [r for r in rs if r[1] is not None]
        nrows.append([label, f'{q_irr:.1%}', f'{q_val - q_in:,.0f}', f'{statistics.mean(r[0] for r in got):.1%}',
                      f'{statistics.mean(r[1] for r in got):.1%}', f'{sum(r[0] > r[1] for r in got)} of {len(got)}',
                      f'{statistics.mean(r[2] for r in got):,.0f}', f'{statistics.mean(r[3] for r in got):,.0f}'])
    picker = ([f'**A better-than-random picker:** a list is kept only if, bought at the start and held, it ends at least '
               f'{args.edge:g}% above the average Nasdaq member of the period (equal money in each); otherwise it is drawn again. '
               'Lists drawn for 5 kept: ' + ', '.join(f'{k} {v}' for k, v in tries.items()) + '.', ''] if args.edge else [])
    picker += (['**Repeat comebacks:** a comeback ends with its trade, and the stock stays watched: a '
                'new beatdown (a close 30% below its highest close since the buy, and below the SMA 200), then a new turn, buys again, '
                f'{args.per_trade:,.0f} each time' + (f', at most {args.cap} a stock' if args.cap else '') + '. *Buys* counts every trade.', ''] if args.repeat else [])
    md = ['# The comeback on random ' + ('S&P 500 (not Nasdaq)' if other else 'Nasdaq') + ' lists' + (f', {args.edge:g}% better than average' if args.edge else '')
          + (', repeat comebacks' if args.repeat else ''), '',
          f'From `research/comeback/nasdaq_draws.py` (seed {args.seed}). Per 4-year period, {args.draws} random lists of {args.size} stocks '
          f"from the drawable S&P 500 members {where} (Yahoo's exchange today). The comeback rules of "
          '`settings/comeback-leaders-8y-refresh27m.json`, every signal paid, '
          f'{args.per_trade:,.0f} a buy, one buy a stock. Against: {args.per_trade:,.0f} of each stock on the list bought at the '
          'period\'s first close and held. Fee and spread 0.1% each on both. IRR: money-weighted on the money put in, a year. '
          '2023–26 ends on the last price.', '',
          *picker,
          '## Each period, the average of the draws', '',
          md_table(['Period', 'Members', 'Buys', 'Put in', 'Comeback: IRR', 'Bought at the start: IRR',
                    'Comeback ahead', 'Comeback: profit', 'Bought at the start: profit'], summary), '',
          f'## Against the index fund ({bench})', '',
          f"*{bench} at the start*: {args.size * args.per_trade:,.0f} (a list's worth) bought at the period's first close and held. "
          f"*{bench}, same days*: each comeback buy's money put in {bench} that day instead. Averages of the draws.", '',
          md_table(['Period', f'{bench} at the start: IRR', 'Profit', 'Comeback: IRR', f'{bench}, same days: IRR', 'Comeback ahead',
                    'Comeback: profit', f'{bench}, same days: profit'], nrows), '',
          '## Each draw', '',
          md_table(['Period', 'Draw', 'Stocks', 'Buys', 'Put in', 'Profit', 'Comeback: IRR', 'At the start: profit',
                    'At the start: IRR', 'Points'], rows), '']
    (RESEARCH / 'out' / f'comeback-{market}-draws{tag}.md').write_text('\n'.join(md), encoding='utf-8')
    print('\n'.join(md[:12]))


if __name__ == '__main__':
    main()
