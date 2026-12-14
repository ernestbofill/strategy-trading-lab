"""The shared-budget account's bad years: Index trend against the always-in index.

Usage: python research/combined/combined_years.py [--runs <run>,<run>] [--labels '<label>;<label>'] [--out combined-years]

Reads each run's monthly values (research/out/<run>-at-work.csv, from research/combined/combined.py): the account is the three
strategies at value, the index funds and the cash, on each month's first trading day after its deposit. A month's return is
time-weighted, so the deposits don't count as gain: (next month's value − its deposit) / this month's value − 1. A year's
return chains its months, January to January; the drawdown is the largest fall of those chained returns, month to month.
SPY and the three indexes (equal shares, set back each month) on the same days are the reference.

Writes research/out/<out>.md (default combined-years.md: Index trend against the always-in index).
"""
import argparse, bisect, csv, datetime as dt
from collections import defaultdict

from combined import IDX, OUT, last_close, prices

LABEL = {'index20-80-cash3': 'Always-in index', 'index20-80-trend-cash3': 'Index trend',
         'index20-80': 'Always-in index', 'index20-80-trend': 'Index trend'}


def monthly(run):
    out = defaultdict(list)
    for r in csv.DictReader(open(OUT / f'{run}-at-work.csv', encoding='utf-8', newline='')):
        v = sum(float(r[k]) for k in ('index', 'cash', 'dip_value', 'comeback_value', 'bear_value'))
        out[r['period']].append((dt.date.fromisoformat(r['day']), v, float(r['put_in'])))
    return out


def returns(rows):
    """Each month's time-weighted return, dated by the month it starts."""
    return [(d0, (v1 - (p1 - p0)) / v0 - 1) for (d0, v0, p0), (d1, v1, p1) in zip(rows, rows[1:]) if v0 > 0]


def reference(days, symbols):
    """Equal shares of `symbols`, set back each month: the same months' returns."""
    return [(d0, sum(last_close(s, d1) / last_close(s, d0) for s in symbols) / len(symbols) - 1) for d0, d1 in zip(days, days[1:])]


def by_year(rets):
    years = defaultdict(lambda: 1.0)
    count = defaultdict(int)
    for d, r in rets:
        years[d.year] *= 1 + r
        count[d.year] += 1
    return {y: (g - 1, count[y]) for y, g in years.items()}


def drawdown(rets):
    level, peak, worst, at = 1.0, 1.0, 0.0, None
    for d, r in rets:
        level *= 1 + r
        peak = max(peak, level)
        if level / peak - 1 < worst:
            worst, at = level / peak - 1, d
    return worst, at


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--runs', default='combined-2000-500-bear400-index20-80-cash3,combined-2000-500-bear400-index20-80-trend-cash3')
    ap.add_argument('--labels', default='', help='a column name per run, separated by ; (default: from the run name)')
    ap.add_argument('--out', default='combined-years')
    a = ap.parse_args()
    runs = a.runs.split(',')
    data = {run: monthly(run) for run in runs}
    names = a.labels.split(';') if a.labels else [LABEL.get(run.split('bear400-')[-1], run) for run in runs]
    md = ['# The shared-budget account\'s bad years', '',
          'From `research/combined/combined_years.py` on the monthly values of ' + ', '.join(f'`{r}`' for r in runs) + ' (`research/combined/combined.py`). '
          'Time-weighted, so the deposits are not gain: each month\'s change in the account less the next deposit, chained '
          'January to January. The account is the three strategies at value plus the index funds and the cash. Drawdown: '
          'the largest fall of the chained monthly values (month-start values, so a fall within a month shows less). SPY and the '
          'three indexes (equal shares, set back monthly) on the same months for reference. The first and last years of a '
          'period are partial when a period starts or ends inside them; only full years (12 months) count for the worst year.', '']
    for period in data[runs[0]]:
        rows = {run: data[run][period] for run in runs}
        days = [d for d, _, _ in rows[runs[0]]]
        rets = {run: returns(rows[run]) for run in runs}
        ref = {'SPY': reference(days, ['SPY']), '3 indexes': reference(days, list(IDX))}
        yr = {k: by_year(v) for k, v in list(rets.items()) + list(ref.items())}
        cols = runs + list(ref)
        heads = names + list(ref)
        md += [f'## {period}', '', '| Year | ' + ' | '.join(heads) + ' |', '|---|' + '---|' * len(cols)]
        for y in sorted(yr[runs[0]]):
            n = yr[runs[0]][y][1]
            md.append(f'| {y}{"" if n == 12 else f" ({n} months)"} | ' + ' | '.join(f'{yr[c][y][0]:+.1%}' for c in cols) + ' |')
        full = {c: [(y, r) for y, (r, n) in yr[c].items() if n == 12] for c in cols}
        worst = {c: min(full[c], key=lambda x: x[1]) for c in cols}
        md.append('| **Worst full year** | ' + ' | '.join(f'**{worst[c][1]:+.1%}** ({worst[c][0]})' for c in cols) + ' |')
        dd = {c: drawdown(rets[c] if c in rets else ref[c]) for c in cols}
        md.append('| **Largest fall** | ' + ' | '.join(f'**{dd[c][0]:+.1%}** ({dd[c][1]:%Y-%m})' for c in cols) + ' |')
        lv = {}
        for c in cols:
            g = 1.0
            for _, r in (rets[c] if c in rets else ref[c]):
                g *= 1 + r
            lv[c] = g ** (12 / len(rets[runs[0]])) - 1
        md += ['| Time-weighted a year | ' + ' | '.join(f'{lv[c]:+.1%}' for c in cols) + ' |', '']
    (OUT / f'{a.out}.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print(f'Wrote research/out/{a.out}.md')


if __name__ == '__main__':
    main()
