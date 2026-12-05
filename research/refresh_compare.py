"""The list fixed for the period against refreshed every 9 or 15 months (6-year periods): averages and how much the periods spread.

Usage: python research/refresh_compare.py   (after the runs in research/settings/*-6y*.json). Writes research/out/refresh-compare.md.
"""
import csv, re, statistics as st

from draw_vs_strategy import OUT, draws_alone, pct, pts


def sd(v):  # A spread in points: no sign.
    return f'{st.stdev(v) * 100:.1f}'

SPY_LINE, LIST_LINE = '1 · S&P 500 (SPY), monthly', '3 · The pool, monthly'
RUNS = [  # (label, run)
    ('Comeback, fixed, 60,000', 'comeback-leaders-6y'),
    ('Comeback, every 9 months, 60,000', 'comeback-leaders-6y-refresh9m'),
    ('Comeback, every 15 months, 60,000', 'comeback-leaders-6y-refresh15m'),
    ('Comeback, every 9 months, 80,000', 'comeback-leaders-6y-refresh9m-80k'),
    ('Comeback, every 15 months, 80,000', 'comeback-leaders-6y-refresh15m-80k'),
    ('Dip, fixed, 60,000', 'dip-leaders-6y'),
    ('Dip, every 9 months, 60,000', 'dip-leaders-6y-refresh9m'),
    ('Dip, every 15 months, 60,000', 'dip-leaders-6y-refresh15m'),
    ('Dip, every 9 months, 80,000 × 300', 'dip-leaders-6y-refresh9m-80k-300'),
    ('Dip, every 15 months, 80,000 × 300', 'dip-leaders-6y-refresh15m-80k-300'),
]


def run(name):
    lines = {}
    with open(OUT / f'{name}-periods.csv', encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            lines.setdefault(r['line'], {})[r['period']] = r
    md = (OUT / f'{name}.md').read_text(encoding='utf-8')
    unpaid = sum(int(m) for m in re.findall(r'^\| \d{4}–\d\d \| \d+ \| \d+ \| [\d,]+ \| [\d,]+ \| (\d+) \|', md, re.M))
    return lines, unpaid


def main():
    md = ['# Refreshing the list: fixed, every 9 months, every 15 months', '',
          'The comeback and the dip on the five 6-year periods (2005–10 to 2021–26), 4,000 a month at most. *Fixed*: the leaders '
          'drawn at the period\'s start. *Every N months*: drawn again every N months of the period (every 15 months: 5 draws, '
          'at months 0, 15, 30, 45 and 60, so the draw moves through the calendar). A stock off the list is kept but no longer '
          'watched. Rates are money-weighted (IRR), a year. *Spread*: the standard deviation over the 5 periods.', '',
          '## The lists alone, against SPY', '',
          'Each list held in equal parts until the next refresh, against SPY held over the same days (a year, compounded).', '',
          '| | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | Average | Spread | Lowest |', '|---|---|---|---|---|---|---|---|---|']
    rows9, _ = draws_alone(9)
    rows15, _ = draws_alone(15)
    for name, rows, key in (('Fixed list', rows9, 'fixed'), ('Every 9 months', rows9, 'refreshed'), ('Every 15 months', rows15, 'refreshed'),
                            ('SPY', rows9, 'spy')):
        v = [r[key] for r in rows]
        md.append(f'| {name} | ' + ' | '.join(pct(x) for x in v) + f' | {pct(st.mean(v))} | {sd(v)} | {pct(min(v))} |')
    for name, rows, key in (('Fixed − SPY, points', rows9, 'fixed'), ('Every 9 months − SPY', rows9, 'refreshed'),
                            ('Every 15 months − SPY', rows15, 'refreshed')):
        v = [r[key] - r['spy'] for r in rows]
        md.append(f'| {name} | ' + ' | '.join(pts(x) for x in v) + f' | {pts(st.mean(v))} | {sd(v)} | {pts(min(v))} |')

    md += ['', '## The strategies', '',
           '| | IRR | Spread | Lowest period | vs SPY monthly | Spread | Lowest | Own edge (vs the list monthly) | The list monthly vs SPY '
           '| Budget used | Budget at work | Unpaid signals | Gain |', '|---|' + '---|' * 12]
    per = []
    for label, name in RUNS:
        lines, unpaid = run(name)
        periods = list(lines['Strategy'])
        rate = lambda line, p: float(lines[line][p]['rate'])
        s = [rate('Strategy', p) for p in periods]
        g = [rate('Strategy', p) - rate(SPY_LINE, p) for p in periods]
        own = [rate('Strategy', p) - rate(LIST_LINE, p) for p in periods]
        draw = [rate(LIST_LINE, p) - rate(SPY_LINE, p) for p in periods]
        inv = sum(float(lines['Strategy'][p]['invested']) for p in periods)
        end = sum(float(lines['Strategy'][p]['end_value']) for p in periods)
        budget = sum(float(lines[SPY_LINE][p]['invested']) for p in periods)
        at_work = st.mean(float(lines['Strategy'][p]['budget_at_work']) for p in periods)
        md.append(f'| {label} | {pct(st.mean(s))} | {sd(s)} | {pct(min(s))} | {pts(st.mean(g))} | {sd(g)} | '
                  f'{pts(min(g))} | {pts(st.mean(own))} | {pts(st.mean(draw))} | {inv / budget:.0%} | {at_work:.0%} | {unpaid:,} | '
                  f'{end - inv:,.0f} ({end / inv - 1:+.0%}) |')
        per.append((label, s))
    md += ['', '### IRR a year by period', '', '| | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 |', '|---|---|---|---|---|---|']
    md += [f'| {label} | ' + ' | '.join(pct(x) for x in s) + ' |' for label, s in per]
    md += ['', '## What it shows', '',
           "1. **Refreshing evens out the list's edge, at a cost.** The lists alone beat SPY by +4.3 points a year fixed, +3.3 "
           'every 9 months and +4.4 every 15 months, with a spread over the periods of 2.4, 0.8 and 2.0. Every 15 months keeps '
           "the fixed list's edge; every 9 months evens it most but gives up a point.",
           '2. **These 5 fixed draws had no unlucky one to rescue:** the weakest fixed draw (2009–14, +1.9 over SPY) stays as weak '
           'refreshed (+2.3 and +2.0). The evening out comes from trimming the best one (2005–10, +8.1 to +3.2 and +6.3). '
           'The 12 starts every 18 months had weaker draws (−0.6, +0.2, +0.7 over SPY bought monthly).',
           "3. **The strategies don't even out:** their spread over the periods is the market's (2005–10 against the rest) and "
           'stays about the same refreshed (comeback 5.4 fixed, 6.3 and 5.5; dip 2.6, 3.6 and 2.5).',
           '4. **And their rate falls:** every 15 months, the comeback makes +13.9% (fixed +15.4%) and the dip +13.5% (fixed '
           '+15.8%), with no edge left over the list bought monthly (+0.2 and −0.2). Bought monthly, a refreshed list is about '
           "0.8 points a year behind the fixed one, though held it isn't: a stock that leaves the list is kept, not sold, so "
           'the money in it no longer follows the draw.', '']
    (OUT / 'refresh-compare.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('Wrote research/out/refresh-compare.md')


if __name__ == '__main__':
    main()
