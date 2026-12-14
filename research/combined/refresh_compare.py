"""The list fixed for the period against refreshed every 9 or 15 months (6-year periods): averages and how much the periods spread.

Usage: python research/combined/refresh_compare.py   (after the runs in research/settings/*-6y*.json). Writes research/out/refresh-compare.md.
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
    ('Comeback, every 27 months, 60,000', 'comeback-leaders-6y-refresh27m'),
    ('Comeback, every 9 months, 80,000', 'comeback-leaders-6y-refresh9m-80k'),
    ('Comeback, every 15 months, 80,000', 'comeback-leaders-6y-refresh15m-80k'),
    ('Dip, fixed, 60,000', 'dip-leaders-6y'),
    ('Dip, every 9 months, 60,000', 'dip-leaders-6y-refresh9m'),
    ('Dip, every 15 months, 60,000', 'dip-leaders-6y-refresh15m'),
    ('Dip, every 27 months, 60,000', 'dip-leaders-6y-refresh27m'),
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
    md = ['# Refreshing the list: fixed, every 9, 15 or 27 months', '',
          'The comeback and the dip on the five 6-year periods (2005–10 to 2021–26), 4,000 a month at most. *Fixed*: the leaders '
          'drawn at the period\'s start. *Every N months*: drawn again every N months of the period (every 15 months: 5 draws, '
          'at months 0, 15, 30, 45 and 60, so the draw moves through the calendar; every 27 months: at 0, 27 and 54). A stock off the list is kept but no longer '
          'watched. Rates are money-weighted (IRR), a year. *Spread*: the standard deviation over the 5 periods.', '',
          '## The lists alone, against SPY', '',
          'Each list held in equal parts until the next refresh, against SPY held over the same days (a year, compounded).', '',
          '| | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | Average | Spread | Lowest |', '|---|---|---|---|---|---|---|---|---|']
    rows9, _ = draws_alone(9)
    rows15, _ = draws_alone(15)
    rows27, _ = draws_alone(27)
    for name, rows, key in (('Fixed list', rows9, 'fixed'), ('Every 9 months', rows9, 'refreshed'), ('Every 15 months', rows15, 'refreshed'),
                            ('Every 27 months', rows27, 'refreshed'),
                            ('SPY', rows9, 'spy')):
        v = [r[key] for r in rows]
        md.append(f'| {name} | ' + ' | '.join(pct(x) for x in v) + f' | {pct(st.mean(v))} | {sd(v)} | {pct(min(v))} |')
    for name, rows, key in (('Fixed − SPY, points', rows9, 'fixed'), ('Every 9 months − SPY', rows9, 'refreshed'),
                            ('Every 15 months − SPY', rows15, 'refreshed'), ('Every 27 months − SPY', rows27, 'refreshed')):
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
           'the money in it no longer follows the draw.',
           '5. **Every 27 months is the closest to fixed, still behind.** Comeback +15.1% (fixed +15.4%), dip +14.9% (+15.8%); '
           'over SPY +4.6 and +4.4 against +4.8 and +5.2. Their IRR spreads are the lowest of all (4.6 and 2.4) and the '
           "comeback's worst period is the best (+9.9%), but the spread of their lead over SPY is wider than fixed (3.4 and "
           '4.4 against 2.9 and 3.4). Held alone, its lists are the weakest (+3.0 over SPY), with the only period behind SPY: '
           '2009–14, whose second draw (April 2011) lagged (−0.7).', '']
    (OUT / 'refresh-compare.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('Wrote research/out/refresh-compare.md')
    starts()
    eight_years()


def compare(base, months, every, title, intro, findings, out, kind_label=None):
    """Fixed lists against lists drawn again every `every` months, over the `base` periods of `months` months."""
    refreshed = kind_label or f'Every {every} months'
    fixed_rows, _ = draws_alone(every, base, months)
    labels = [r['period'] for r in fixed_rows]
    head = '| | ' + ' | '.join(l[2:] for l in labels) + ' | Average | Spread | Lowest |'
    rule = '|---|' + '---|' * (len(labels) + 3)
    md = [f'# {title}', '', intro, '',
          '## The lists alone, against SPY', '', 'Each list held in equal parts until the next refresh, against SPY held over the '
          'same days (a year, compounded), and the list bought monthly against SPY bought monthly (IRR), as in the runs.', '',
          head, rule]
    for name, key in (('Fixed − SPY, held', 'fixed'), (f'{refreshed} − SPY, held', 'refreshed')):
        v = [r[key] - r['spy'] for r in fixed_rows]
        md.append(f'| {name} | ' + ' | '.join(pts(x) for x in v) + f' | {pts(st.mean(v))} | {sd(v)} | {pts(min(v))} |')
    runs = {}
    for strategy in ('comeback', 'dip'):
        for kind, name in (('Fixed', f'{strategy}-leaders-{base}'), (refreshed, f'{strategy}-leaders-{base}-refresh{every}m')):
            runs[(strategy, kind)] = run(name)
    for kind in ('Fixed', refreshed):
        lines, _ = runs[('dip', kind)]
        v = [float(lines[LIST_LINE][l]['rate']) - float(lines[SPY_LINE][l]['rate']) for l in labels]
        md.append(f'| {kind}: the list monthly − SPY monthly | ' + ' | '.join(pts(x) for x in v)
                  + f' | {pts(st.mean(v))} | {sd(v)} | {pts(min(v))} |')
    md += ['', '## The strategies', '', '| | IRR | Spread | Lowest | vs SPY monthly | Spread | Lowest | Own edge | Budget used | Unpaid | Gain |',
           '|---|' + '---|' * 10]
    for (strategy, kind), (lines, unpaid) in runs.items():
        rate = lambda line, l: float(lines[line][l]['rate'])
        s_ = [rate('Strategy', l) for l in labels]
        g = [rate('Strategy', l) - rate(SPY_LINE, l) for l in labels]
        own = [rate('Strategy', l) - rate(LIST_LINE, l) for l in labels]
        inv = sum(float(lines['Strategy'][l]['invested']) for l in labels)
        end = sum(float(lines['Strategy'][l]['end_value']) for l in labels)
        budget = sum(float(lines[SPY_LINE][l]['invested']) for l in labels)
        md.append(f'| {strategy.title()}, {kind.lower()} | {pct(st.mean(s_))} | {sd(s_)} | {pct(min(s_))} | {pts(st.mean(g))} | {sd(g)} | '
                  f'{pts(min(g))} | {pts(st.mean(own))} | {inv / budget:.0%} | {unpaid:,} | {end - inv:,.0f} ({end / inv - 1:+.0%}) |')
    md += ['', '### By period: the strategy minus SPY monthly, points a year', '', head.replace(' | Average | Spread | Lowest |', ' |'),
           '|---|' + '---|' * len(labels)]
    for (strategy, kind), (lines, _) in runs.items():
        md.append(f'| {strategy.title()}, {kind.lower()} | ' + ' | '.join(
            pts(float(lines['Strategy'][l]['rate']) - float(lines[SPY_LINE][l]['rate'])) for l in labels) + ' |')
    if findings:
        md += ['', '## What it shows', ''] + findings + ['']
    (OUT / out).write_text(chr(10).join(md) + chr(10), encoding='utf-8')
    print(f'Wrote research/out/{out}')


def starts():
    """The 12 four-year periods starting every 18 months: the fixed list against one drawn again every 15 months."""
    compare('18m', 48, 15, 'Refreshing the list on the 12 starts',
            'The 12 four-year periods starting every 18 months (July 2006 to January 2023, `starts-18m.md`), 48,000 a period, 4,000 '
            'a month at most. *Fixed*: the leaders drawn at the start. *Every 15 months*: drawn again at months 15, 30 and 45. A '
            'stock off the list is kept but no longer watched. *Spread*: the standard deviation over the 12 periods; *Lowest*: '
            'the worst period.',
            ["1. **The refresh doesn't protect against a weak draw.** In the four periods with the weakest fixed draws (the list "
           'monthly −0.6 to +0.9 over SPY: 2011–14, 2018–22, 2008–11, 2015–19), it lifts the strategies a little: the comeback '
           '+0.6 and the dip +0.9 points a year over SPY on average. It costs more where the fixed draw was strong: 2006–10 '
           '(−2.5 and −3.4) and 2012–16 (−6.7 and −2.7).',
           '2. **Each refresh is another draw, with its own luck.** Held alone, the refreshed lists beat SPY by +1.2 a year '
           'against +2.1 fixed, with a wider spread (2.5 against 2.0) and a worse lowest period (−2.9 against −1.2). Draws made '
           'in 2008–09 picked on 12-month momentum just before the 2009 rebound turned (2006–10 −1.1, 2008–11 −2.9).',
           '3. **The strategies come out a little lower and no steadier:** comeback +4.1 over SPY against +4.5 (spread 5.7 '
           'against 4.9), dip +2.0 against +2.7 (4.9 against 5.2). Their worst period over SPY improves (comeback −1.5 against '
           '−2.9, dip −4.1 against −4.6), but their lowest IRR falls (2006–10).',
           '4. **The own edge is unchanged** (comeback +2.4, dip +0.3): the refresh changes which stocks they trade, not how '
           'well they trade them. Both spend more of the budget (86% and 97%) and miss more signals.'], 'refresh-compare-18m.md')


def eight_years():
    """Four 8-year periods 4 years apart: the fixed list against one drawn again every 27 months."""
    compare('8y', 96, 27, 'Refreshing every 27 months on 8-year periods',
            'Four 8-year periods starting 4 years apart (2007–14, 2011–18, 2015–22, 2019–26; prices start in 2003, too late for '
            'a 2003 start), 96,000 a period, 4,000 a month at most, the picked settings otherwise (comeback 1 × 1,000, dip 3 × '
            '500). *Fixed*: the leaders drawn at the start. *Every 27 months*: drawn again at months 27, 54 and 81. A stock off '
            'the list is kept but no longer watched. *Spread*: the standard deviation over the 4 periods.',
            EIGHT_YEARS, 'refresh-compare-8y.md')


EIGHT_YEARS = [
    '1. **Over 8 years, the refresh evens out the draw.** Held alone, the refreshed lists beat SPY by +2.6 a year against +2.1 '
    'fixed, with a narrower spread (1.2 against 1.9) and a better worst period (+1.4 against +0.9); bought monthly, +2.6 against '
    '+2.3 (spread 0.5 against 0.8). Only the 2007–14 fixed draw did better than its refreshes (+4.9 against +1.4).',
    '2. **The comeback gains steadiness at the same rate:** +16.1% against +16.2%, +4.2 over SPY in both, but a spread of 1.8 '
    'against 3.2 and a worst period of +1.6 against −0.4 (2007–14). With one trade a stock the fixed list can spend at most '
    '45,000 of the 96,000 (43% used); refreshed, it spends 80% and gains 349,662 against 265,632.',
    '3. **The dip still loses a little:** +14.3% against +15.0%, +2.4 over SPY against +3.1, its own edge −0.2 against +0.7. '
    'It spends 96% of the budget and misses 1,975 signals; it gains more money (383,857 against 297,108) at a lower rate.',
    '4. **Only 4 periods,** overlapping by half: the steadier figures are a direction, not proof. On 6-year periods the same '
    '27-month refresh trailed the fixed list for both strategies.',
]


if __name__ == '__main__':
    main()
