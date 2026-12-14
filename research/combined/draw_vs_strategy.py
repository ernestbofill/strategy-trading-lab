"""Does the leaders draw explain the dip's and the comeback's results?

Usage: python research/combined/draw_vs_strategy.py

1. The draws alone: on the 6-year periods with the list drawn again every 9 months (data/draft-6y-refresh9m.json), each list
   held in equal parts until the next refresh, against SPY held over the same days (price returns with dividends, adjusted).
2. Every run already in research/out: per period, the list bought monthly minus SPY bought monthly (the draw's edge) against
   the strategy minus SPY monthly, and the strategy minus the list monthly (the strategy's own edge).

Writes research/out/draw-vs-strategy.md.
"""
import bisect, csv, datetime as dt, json, statistics as st, sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))  # research/: stl_data, after this folder
from stl_data import add_months

RESEARCH = Path(__file__).resolve().parents[1]
OUT = RESEARCH / 'out'
LAST = None
_px = {}


def prices(symbol):
    if symbol not in _px:
        f = RESEARCH / 'data' / 'prices' / f'{symbol}.csv'
        rows = list(csv.DictReader(open(f, encoding='utf-8'))) if f.exists() else []
        _px[symbol] = ([dt.date.fromisoformat(r['date']) for r in rows], [float(r['adj']) for r in rows])
    return _px[symbol]


def held(symbol, a, b):
    """The return of a stock bought at the first close on or after a and valued at the last close before b."""
    d, p = prices(symbol)
    i, j = bisect.bisect_left(d, a), bisect.bisect_left(d, b) - 1
    return p[j] / p[i] - 1 if d and i < len(d) and j > i else None


def pct(x):
    return '–' if x is None else f'{x * 100:+.1f}%'


def pts(x):
    return '–' if x is None else f'{x * 100:+.1f}'


def draws_alone(every=9, base='6y', months=72):
    draft = json.loads((RESEARCH / 'data' / f'draft-{base}-refresh{every}m.json').read_text(encoding='utf-8'))
    fixed = json.loads((RESEARCH / 'data' / f'draft-{base}.json').read_text(encoding='utf-8'))
    last = prices('SPY')[0][-1]
    rows, windows = [], []
    for label, f in fixed.items():
        start = dt.date.fromisoformat(f['start'])
        end = min(add_months(start, months), last + dt.timedelta(days=1))
        days = [add_months(start, every * k) for k in range(months // every + 1) if add_months(start, every * k) < end]
        start_list = [x['symbol'] for x in f['leaders']]
        lst, ref, spy = 1.0, 1.0, 1.0
        for k, day in enumerate(days):
            nxt = days[k + 1] if k + 1 < len(days) else end
            cur = [x['symbol'] for x in draft[str(day)]['leaders']]
            r = [x for x in (held(s, day, nxt) for s in cur) if x is not None]
            r0 = [x for x in (held(s, day, nxt) for s in start_list) if x is not None]
            w, w0, ws = st.mean(r), st.mean(r0), held('SPY', day, nxt)
            windows.append(dict(period=label, k=k, day=day, list=w, start=w0, spy=ws))
            lst *= 1 + w
            ref *= 1 + w0
            spy *= 1 + ws
        years = (end - start).days / 365.25
        rows.append(dict(period=label, refreshed=lst ** (1 / years) - 1, fixed=ref ** (1 / years) - 1, spy=spy ** (1 / years) - 1))
    return rows, windows


# Runs in research/out: (name, comeback run, dip run).
SETS = [
    ('4-year periods, fixed list', 'comeback-leaders-cap4000', 'dip-leaders'),
    ('12 starts every 18 months, fixed list', 'comeback-leaders-18m', 'dip-leaders-18m'),
    ('6-year periods, fixed list', 'comeback-leaders-6y', 'dip-leaders-6y'),
    ('6-year periods, refreshed list, 60,000', 'comeback-leaders-6y-refresh9m', 'dip-leaders-6y-refresh9m'),
]
SPY_LINE, LIST_LINE = '1 · S&P 500 (SPY), monthly', '3 · The pool, monthly'


def per_period(run):
    rates = {}
    with open(OUT / f'{run}-periods.csv', encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            rates.setdefault(r['period'], {})[r['line']] = float(r['rate']) if r['rate'] else None
    return {p: (v['Strategy'], v[SPY_LINE], v[LIST_LINE]) for p, v in rates.items()}


def main():
    rows, windows = draws_alone()
    md = ['# Does the draw explain the results?', '',
          'Two checks of how much of the dip\'s and the comeback\'s results comes from the leaders list itself. Script: '
          '`research/combined/draw_vs_strategy.py`.', '',
          '## 1. The draws alone, against SPY', '',
          'The 6-year periods with the list drawn again every 9 months: each list held in equal parts until the next refresh, '
          'against SPY held over the same days. *Fixed*: the start-of-period list held all period, rebalanced at the same days. '
          'A year, compounded (time-weighted, not IRR: no monthly buying).', '',
          '| | ' + ' | '.join(r['period'] for r in rows) + ' | Average |', '|---|' + '---|' * (len(rows) + 1)]
    for key, name in (('refreshed', 'Refreshed list'), ('fixed', 'Fixed list'), ('spy', 'SPY')):
        md.append(f'| {name} | ' + ' | '.join(pct(r[key]) for r in rows) + f' | {pct(st.mean(r[key] for r in rows))} |')
    md.append('| Refreshed − SPY, points | ' + ' | '.join(pts(r['refreshed'] - r['spy']) for r in rows)
              + f" | {pts(st.mean(r['refreshed'] - r['spy'] for r in rows))} |")
    beat = sum(w['list'] > w['spy'] for w in windows)
    beat0 = sum(w['start'] > w['spy'] for w in windows)
    md += ['', f'Over the {len(windows)} windows of 9 months: the current list beat SPY in {beat}, by '
           f"{pts(st.mean(w['list'] - w['spy'] for w in windows))} points a window on average; the start list in {beat0}, by "
           f"{pts(st.mean(w['start'] - w['spy'] for w in windows))}.", '',
           '### Does a draw get old?', '',
           "The start list's lead over SPY in each 9-month window after its draw, averaged over the 5 periods (2021–26 has 8 "
           'windows, the last one partial), against the list just drawn at that window.', '',
           '| Months since the start draw | ' + ' | '.join(f'{9 * k}–{9 * k + 9}' for k in range(8)) + ' |', '|---|' + '---|' * 8]
    for key, name in (('start', 'Start list − SPY, points'), ('list', 'Fresh list − SPY, points')):
        md.append(f'| {name} | ' + ' | '.join(pts(st.mean(w[key] - w['spy'] for w in windows if w['k'] == k)) for k in range(8)) + ' |')
    md.append('')

    md += ['## 2. The draw against the strategy, period by period', '',
           'Every period of the runs below. *Draw*: the list bought monthly minus SPY bought monthly (IRR, points a year). '
           '*Strategy*: the strategy minus SPY monthly. *Own edge*: the strategy minus the list monthly. Correlation across the '
           'periods: does a period with a good draw also give the strategy a good result?', '']
    points = {'Comeback': [], 'Dip': []}
    for name, comeback, dip in SETS:
        md += [f'### {name}', '', '| Period | Draw | Comeback | Comeback own edge | Dip | Dip own edge |', '|---|---|---|---|---|---|']
        c, d = per_period(comeback), per_period(dip)
        for p in c:
            (cs, spy, lst), (ds, _, _) = c[p], d[p]
            md.append(f'| {p} | {pts(lst - spy)} | {pts(cs - spy)} | {pts(cs - lst)} | {pts(ds - spy)} | {pts(ds - lst)} |')
            points['Comeback'].append((lst - spy, cs - spy, name))
            points['Dip'].append((lst - spy, ds - spy, name))
        md.append('')
    md += ['### Summary, all the periods above', '',
           'Overlapping periods count the same years more than once, so the periods are not independent; take the correlations as '
           'a direction, not a test.', '',
           '| | Periods | Correlation, draw vs strategy | Slope | Average draw | Average strategy | Average own edge | Draw share |',
           '|---|---|---|---|---|---|---|---|']
    for s, ps in points.items():
        x, y = [p[0] for p in ps], [p[1] for p in ps]
        slope = st.covariance(x, y) / st.variance(x)
        md.append(f'| {s} | {len(ps)} | {st.correlation(x, y):+.2f} | {slope:.2f} | {pts(st.mean(x))} | {pts(st.mean(y))} | '
                  f'{pts(st.mean(y) - st.mean(x))} | {st.mean(x) / st.mean(y):.0%} |')
    md += ['', '*Slope*: points of strategy result per point of draw. *Draw share*: the average draw edge over the average strategy '
           'edge, how much of the strategy\'s lead over SPY the list alone gives.', '']
    md += ['## What it shows', '',
           '1. **The draw has an edge of its own:** held alone, the list beats SPY by about 3 to 4 points a year in every 6-year '
           'period (refreshed +3.3, fixed +4.3).',
           "2. **No sign a draw gets old within 6 years:** the start list's lead over SPY doesn't fall with its age, and a list just "
           'drawn is no better at any age. A refresh swaps like for like; the 6-year runs give no reason to refresh.',
           "3. **The dip's results are mostly the draw:** correlation +0.75, about 1.4 points of dip result per point of draw, and "
           "the list alone gives 84% of the dip's lead over SPY. Its own edge is +0.6 a year, negative in 12 of 27 periods.",
           "4. **The comeback is more its own behaviour:** correlation +0.50, and the list gives 63% of its lead; its own edge is "
           '+1.9 a year, negative in 10 of 27 periods. It is a timing bet: −4.2 in 2007–10 (false bottoms in 2008), +10.7 in '
           '2017–20 (the 2020 turn).',
           '5. **So** a good or bad draw decides most of a period for the dip; the comeback adds a timing edge on top, which pays in '
           "sharp recoveries and costs in long falls.", '']
    (OUT / 'draw-vs-strategy.md').write_text('\n'.join(md), encoding='utf-8')
    print('Wrote research/out/draw-vs-strategy.md')


if __name__ == '__main__':
    main()
