"""The leaders draft against SPY, per period, with no strategy: does the list alone beat the index?

Usage: python research/combined/compare_spy.py   (after leaders_draft.py)

Two ways to buy, both with the backtest's 0.1% fee and 0.1% spread, nothing sold, valued at the period's last close
(a stock whose prices stop keeps its last value):
  - Lump sum: the budget in equal parts at the first open of the period. Rate: a year, compounded; worst calendar year.
  - Monthly (the backtest's baseline 3 against baseline 1): an equal share of the budget every month of the period, at the month's first open, split evenly over
    the pool's stocks trading that day. Rate: money-weighted (IRR), as the app shows.
Lines: SPY, the leaders (45), the 35 group leaders without the momentum seats, the momentum seats, every drawable member
(equal weight), and each group. Outputs research/out/leaders-vs-spy.csv and .md.
"""
import json, sys
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # research/: stl_data and index_tests
from stl_data import CACHE, D, OUT, read_prices, write_csv, md_table

FEE = SPREAD = 0.001
BUDGET = 6000.0

_cache = {}


def prices(s):
    if s not in _cache:
        _cache[s] = read_prices(s)
    return _cache[s]


def lump(pool, start, end, cal):
    """Daily value of the budget spread evenly at the first open; returns (dates, values)."""
    day0 = next(d for d in cal if d >= start)
    days = [d for d in cal if day0 <= d <= end]
    total = [0.0] * len(days)
    n = 0
    for s in pool:
        bars = [b for b in prices(s) if b['date'] <= end]
        first = next((b for b in bars if b['date'] >= day0), None)
        if not first or first['date'] > day0.fromordinal(day0.toordinal() + 7):
            continue
        n += 1
        shares = (1 - FEE) / (first['open'] * (1 + SPREAD))
        by = {b['date']: b['adj'] for b in bars}
        last = first['open']
        for i, d in enumerate(days):
            last = by.get(d, last)
            total[i] += shares * last
    return days, [v / n * BUDGET for v in total] if n else None, n


def cagr(days, values):
    years = (days[-1] - days[0]).days / 365.25
    return (values[-1] / BUDGET) ** (1 / years) - 1


def worst_year(days, values):
    out, prev = [], BUDGET
    for i, d in enumerate(days):
        if i == len(days) - 1 or days[i + 1].year != d.year:
            out.append(values[i] / prev - 1); prev = values[i]
    return min(out)


def monthly(pool, start, end, cal):
    """Baseline 3 (baseline 1 when the pool is SPY): flows and final value, as an IRR."""
    firsts = []
    for d in cal:
        if start <= d <= end and (not firsts or d.month != firsts[-1].month):
            firsts.append(d)
    series = {s: {b['date']: b for b in prices(s) if b['date'] <= end} for s in pool}
    holdings, flows = defaultdict(float), []
    for d in firsts:
        live = [s for s in pool if d in series[s]]
        if not live:
            continue
        part = BUDGET / len(firsts) / len(live)
        for s in live:
            holdings[s] += part * (1 - FEE) / (series[s][d]['open'] * (1 + SPREAD))
        flows.append((d, -BUDGET / len(firsts)))
    last = max(d for d in cal if d <= end)
    value = sum(sh * series[s][max(x for x in series[s])]['adj'] for s, sh in holdings.items())
    flows.append((last, value))
    return irr(flows)


def irr(flows):
    t0 = flows[0][0]
    f = lambda r: sum(a * (1 + r) ** (-(d - t0).days / 365.25) for d, a in flows)
    lo, hi = -0.99, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return mid


def pct(x):
    return f'{x * 100:+.1f}%'


def main():
    draft = json.loads((CACHE / 'draft.json').read_text(encoding='utf-8'))
    cal = [b['date'] for b in prices('SPY')]
    rows, by_line = [], defaultdict(dict)
    for label, p in draft.items():
        start, end = D.fromisoformat(p['start']), D.fromisoformat(p['end'])
        leaders = [c['symbol'] for c in p['leaders']]
        groups = defaultdict(list)
        for c in p['leaders']:
            groups[c['group']].append(c['symbol'])
        lines = {'SPY': ['SPY'], 'Leaders (all seats)': leaders,
                 'Leaders without momentum seats': [c['symbol'] for c in p['leaders'] if c['group'] != 'Momentum'],
                 'All drawable members (equal weight)': [c['symbol'] for c in p['eligible']]}
        lines.update({f'Group: {g}': s for g, s in groups.items()})
        for name, pool in lines.items():
            days, values, n = lump(pool, start, end, cal)
            if values is None:
                continue  # No stock of the pool could be bought.
            r = dict(period=label, line=name, stocks=n, lump_cagr=cagr(days, values), lump_worst_year=worst_year(days, values),
                     monthly_irr=monthly(pool, start, end, cal))
            rows.append(r)
            by_line[name][label] = r
    labels = list(draft)
    write_csv(OUT / 'leaders-vs-spy.csv', [dict(r, lump_cagr=f"{r['lump_cagr']:.4f}", lump_worst_year=f"{r['lump_worst_year']:.4f}",
                                                 monthly_irr=f"{r['monthly_irr']:.4f}") for r in rows],
              ['period', 'line', 'stocks', 'lump_cagr', 'lump_worst_year', 'monthly_irr'])

    def avg(name, k):
        xs = [by_line[name][l][k] for l in labels if l in by_line[name]]
        return sum(xs) / len(xs)
    md = ['# The leaders draft against SPY', '',
          'From `research/combined/compare_spy.py`: no strategy, the list bought and held. Fee 0.1% and spread 0.1% a trade, nothing sold. '
          '*All* is the average of the periods. ' + ' '.join(f"{l}{' (partial)' if draft[l]['partial'] else ''}" for l in labels) + '.', '']
    for k, title in [('lump_cagr', 'Lump sum at the start: a year, compounded'),
                     ('monthly_irr', 'Monthly, an equal share every month of the period: money-weighted (IRR), as the app'),
                     ('lump_worst_year', 'Lump sum: worst calendar year')]:
        md += [f'## {title}', '']
        body = []
        for name in by_line:
            cells = [pct(by_line[name][l][k]) if l in by_line[name] else '–' for l in labels]
            all_ = avg(name, k) if k != 'lump_worst_year' else min(by_line[name][l][k] for l in labels if l in by_line[name])
            body.append([name, *cells, pct(all_)])
        md += [md_table(['Line', *labels, 'All'], body), '']
    md += ['## Leaders minus SPY, points a year', '']
    body = []
    for name in ['Leaders (all seats)', 'Leaders without momentum seats', 'All drawable members (equal weight)']:
        for k, how in [('lump_cagr', 'lump sum'), ('monthly_irr', 'monthly')]:
            d = [by_line[name][l][k] - by_line['SPY'][l][k] for l in labels]
            body.append([f'{name}, {how}', *[f'{x * 100:+.1f}' for x in d], f'{sum(d) / len(d) * 100:+.1f}'])
    md += [md_table(['Line', *labels, 'All'], body), '']
    (OUT / 'leaders-vs-spy.md').write_text('\n'.join(md), encoding='utf-8')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
