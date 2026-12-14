"""Further tests of Trend + Bear (research/trend-bear/trend_bear.py, rules in research/trend-bear/trend-bear.spec.md).

Usage: python research/trend-bear/trend_bear_tests.py

The same accounts (3,000 + 500 a month, cash at 3%, 20% tax paid each July, the account held at the end), on:
  1. Its parts: always in, the trend rules alone (no bear state), Trend + Bear; on QQQ, the DAX, SPY and the Nikkei 225
     (a price index: no dividends, which flatters the rules a little against always in). The 9 periods of 5 years from
     1999 and one account from 1999 to today.
  2. Robustness on QQQ and the DAX: cash at 0%, trades one day after the signal, and each rule's value moved one at a time.
  3. The SMA's length in finer steps, and the periods started in 2000 or 2001 instead of 1999.
  4. Variants: a close below the crash low pauses the bear's steps (the count kept) until a new 5% rebound, which resumes
     them at once, or at least 10 trading days after the last step.
  5. Against a fixed mix: 70% of each deposit bought, 30% kept as cash at 3%, back to 70/30 each January.
  6–8. Two crash legs; the KOSPI from 2007; eToro's ETF costs.
  9. A third leg: 20% below the close that started the second leg, all the cash plus 1,000 of outside money.

Costs a buy or sale: 0.15% on QQQ and SPY, 0 on the DAX and the Nikkei. Writes research/out/trend-bear-tests.md.
"""
import bisect, datetime as dt, statistics, sys
from pathlib import Path
from types import SimpleNamespace

sys.path.append(str(Path(__file__).resolve().parents[1]))  # research/: stl_data, after this folder
import trend_bear as tb
from stl_data import OUT, chart, md_table

D = dt.date
COST = {'QQQ': 0.15, 'DAX': 0.0, 'SPY': 0.15, 'N225': 0.0}
NAME = {'QQQ': 'QQQ', 'DAX': 'DAX', 'SPY': 'SPY', 'N225': 'Nikkei 225'}
LADDER = (25.0, 31.25, 37.5, 43.75, 50.0)  # The spec's ladder since 2026-12-12.
LEGS = dict(LADDER=None, LADDER_BUY_AFTER=False)  # The two legs, the spec before 2026-12-10 (sections 4, 6, 9, 11, 14, 15).
BASE = dict(TER=0.0, PAUSE=None, LEG1_CASH=50, LEG2_DROP=20.0, LEG3_DROP=None, LEG3_EXTRA=1000.0, END_SMA='now', DEPOSITS_AFTER='leg2', LADDER=LADDER, LADDER_WEIGHTS=None, LADDER_BUY_AFTER=True, LADDER_ANCHOR='sma', SMA=200, BUY=3.0, SELL=3.0, CHASE=20.0, CRASH=25.0, REBOUND=5.0, STEPS=5, EVERY=10, DELAY=0)


def sma_of(close, n):
    out, run_sum = [None] * len(close), 0.0
    for i, c in enumerate(close):
        run_sum += c - (close[i - n] if i >= n else 0)
        if i >= n - 1:
            out[i] = run_sum / n
    return out


def evaluate(days, close, cost, mode, cash_rate=3.0, first=1999, **over):
    """Per-period results and the one account 1999–today, with tb's rule values set from BASE and `over`."""
    for k, v in {**BASE, **over}.items():
        setattr(tb, k, v)
    sma = sma_of(close, tb.SMA)
    a = SimpleNamespace(initial=3000, monthly=500, cash_rate=cash_rate, tax=20)
    per = []
    for y in range(first, days[-1].year - 2, 3):
        i0, i1 = bisect.bisect_left(days, D(y, 1, 1)), bisect.bisect_left(days, D(y + 5, 1, 1))
        per.append(tb.run(days, close, sma, i0, i1, cost, a, mode))
    full = tb.run(days, close, sma, bisect.bisect_left(days, D(first, 1, 1)), len(days), cost, a, mode)
    for k in BASE:
        setattr(tb, k, BASE[k])
    return per, full


def summary(per):
    return dict(irr=statistics.mean(r['irr'] for r in per), irr_after=statistics.mean(r['irr_after'] for r in per),
                profit=sum(r['profit'] for r in per), profit_after=sum(r['profit_after'] for r in per),
                worst=min(r['irr'] for r in per), dd_max=min(r['max_dd'] for r in per),
                dd=statistics.mean(r['max_dd'] for r in per), worst_year=min((r['worst'] for r in per if r['worst']), key=lambda w: w[1]), trades=statistics.mean(r['trades'] for r in per),
                invested=statistics.mean(r['invested'] for r in per))


def fund_tables(funds):
    """Always in, trend only and Trend + Bear on each (Yahoo symbol, label, first year), 0.1% a trade: the two tables."""
    rows, rows_full = [], []
    for sym, label, first in funds:
        bars = chart(sym, D(1985, 1, 1))[0]
        days, close = [b['date'] for b in bars], [b['adj'] for b in bars]
        res = {}
        for name, mode in (('Always in', 'hold'), ('Trend only', 'trend'), ('Trend + Bear', 'rules')):
            per, full = evaluate(days, close, 0.1, mode, first=first)
            res[name] = per
            sm = summary(per)
            ahead = f'{sum(t["irr"] > h["irr"] for t, h in zip(per, res["Always in"]))} of {len(per)}' if mode != 'hold' else ''
            rows.append([label, name, f'{sm["irr"]:.1%}', f'{sm["irr_after"]:.1%}', f'{sm["profit"]:,.0f}',
                         f'{sm["profit_after"]:,.0f}', f'{sm["worst_year"][1]:+.0%} ({sm["worst_year"][0]})', f'{sm["dd_max"]:.0%}', ahead])
            rows_full.append([label, name, f'{full["irr"]:.1%}', f'{full["irr_after"]:.1%}', f'{full["profit"]:,.0f}',
                              f'{full["profit_after"]:,.0f}', f'{full["worst"][1]:+.0%} ({full["worst"][0]})', f'{full["max_dd"]:.0%}'])
    return [md_table(['Fund', 'Line', 'Average IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall', 'Ahead'], rows),
            '', 'One account, from the first year to today:', '',
            md_table(['Fund', 'Line', 'IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall'], rows_full), '']


def main():
    data = {}
    for index in COST:
        s = tb.series(index)
        data[index] = ([d for d, _ in s], [c for _, c in s])
    md = ['# Trend + Bear: further tests', '',
          'From `research/trend-bear/trend_bear_tests.py`. 3,000 + 500 a month in each index\'s own currency, cash at 3% a year, 20% tax '
          'on the gains sold and the interest, paid each July; the account held at the end (only the tax paid on the way '
          'counts). 9 periods of 5 years from 1999 (one every 3 years, the last to today) and one account from 1999 to today. '
          'IRR: money-weighted, a year; the periods\' average is a plain mean. Costs: 0.15% on QQQ and SPY, 0 on the DAX and '
          'the Nikkei. The Nikkei is a price index (no dividends): always in loses about 1.5% a year of dividends there.', '',
          '## 1. The parts, on four indexes', '',
          '*Trend + Bear*: the spec, with the price ladder (5 even steps from 25% to 50% below the crash day\'s SMA 200). *Trend only*: the trend rules with no bear state (out below the SMA 200 − 3% until it is 3% above). '
          '*Ahead*: periods with a higher IRR than always in.', '']
    rows, rows_full, heads = [], [], []
    modes = [('hold', 'Always in'), ('trend', 'Trend only'), ('rules', 'Trend + Bear')]
    for index in COST:
        days, close = data[index]
        res = {m: evaluate(days, close, COST[index], m) for m, _ in modes}
        hold = res['hold'][0]
        for m, n in modes:
            per, full = res[m]
            sm = summary(per)
            ahead = sum(r['irr'] > h['irr'] for r, h in zip(per, hold)) if m != 'hold' else None
            rows.append([NAME[index], n, f'{sm["irr"]:.1%}', f'{sm["irr_after"]:.1%}', f'{sm["profit"]:,.0f}',
                         '—' if ahead is None else f'{ahead} of {len(per)}', f'{sm["worst"]:.1%}',
                         f'{sm["worst_year"][1]:+.0%} ({sm["worst_year"][0]})', f'{sm["dd"]:.0%}',
                         f'{sm["trades"]:.0f} / {sm["invested"]:.0%}' if m != 'hold' else '—'])
            heads.append([NAME[index], n, f'{sm["irr"]:.1%}', f'{sm["irr_after"]:.1%}', f'{sm["profit"]:,.0f}',
                          f'{sm["profit_after"]:,.0f}', f'{sm["worst_year"][1]:+.0%} ({sm["worst_year"][0]})', f'{sm["dd_max"]:.0%}'])
            rows_full.append([NAME[index], n, f'{full["put_in"]:,.0f}', f'{full["value"]:,.0f}', f'{full["irr"]:.1%}',
                              f'{full["irr_after"]:.1%}', f'{full["tax_paid"]:,.0f}', f'{full["max_dd"]:.0%}',
                              f'{full["worst"][1]:+.0%} ({full["worst"][0]})'])
    md += ['### The headline measures', '',
           'Average IRR over the 9 periods, before and after tax; profit, the 9 periods added (after tax: less the tax paid '
           'on the way); the worst calendar year and the largest fall in any period (time-weighted).', '']
    md.append(md_table(['Index', 'Line', 'Average IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall'], heads))
    md += ['', '### More detail', '']
    md.append(md_table(['Index', 'Line', 'Average IRR', 'After tax', 'Profit, 9 periods', 'Ahead', 'Worst period',
                        'Worst year', 'Average largest fall', 'Trades a period / days invested'], rows))
    md += ['', '### One account, 1999 to today', '']
    md.append(md_table(['Index', 'Line', 'Put in', 'Account', 'IRR', 'After tax', 'Tax paid', 'Largest fall', 'Worst year'],
                       rows_full))
    md += ['', '## 2. Robustness on QQQ and the DAX', '',
           'Trend + Bear against always in, the average IRR of the 9 periods, one change at a time from the spec\'s values '
           '(SMA 200, buy and sell bands 3%, chase 20%, crash 25%, the ladder 25% to 50% below the crash day\'s SMA). *Edge*: points of '
           'IRR above always in (which only changes with the delay).', '']
    tests = [('The spec', {}, 3.0), ('Cash at 0%', {}, 0.0), ('Trades a day after the signal', dict(DELAY=1), 3.0),
             ('SMA 150', dict(SMA=150), 3.0), ('SMA 250', dict(SMA=250), 3.0),
             ('Bands 1%', dict(BUY=1.0, SELL=1.0), 3.0), ('Bands 5%', dict(BUY=5.0, SELL=5.0), 3.0),
             ('Chase 10%', dict(CHASE=10.0), 3.0), ('No chase limit', dict(CHASE=1000.0), 3.0),
             ('Crash 20%', dict(CRASH=20.0), 3.0), ('Crash 30%', dict(CRASH=30.0), 3.0),
             ('Two legs (the spec before 2026-12-10)', dict(LEGS), 3.0)]
    rows = []
    hold = {}
    for name, over, rate in tests:
        row = [name]
        for index in ('QQQ', 'DAX'):
            days, close = data[index]
            key = (index, over.get('DELAY', 0))
            if key not in hold:
                hold[key] = summary(evaluate(days, close, COST[index], 'hold', DELAY=over.get('DELAY', 0))[0])
            sm = summary(evaluate(days, close, COST[index], 'rules', cash_rate=rate, **over)[0])
            row += [f'{sm["irr"]:.1%} ({sm["irr"] - hold[key]["irr"]:+.1%})', f'{sm["irr_after"]:.1%}', f'{sm["dd"]:.0%}']
        rows.append(row)
    md.append(md_table(['Change', 'QQQ: IRR (edge)', 'QQQ: after tax', 'QQQ: average largest fall',
                        'DAX: IRR (edge)', 'DAX: after tax', 'DAX: average largest fall'], rows))
    md += ['', '## 3. The length of the SMA, and other period starts', '',
           'The average IRR of Trend + Bear and its edge over always in. Left: the SMA (for the trend and the crash) from 150 to '
           '250 days. Right: the 5-year periods started in 1999, 2000 or 2001 (one every 3 years each time).', '']
    rows = []
    for n in (150, 175, 190, 200, 210, 225, 250):
        row = [f'SMA {n}']
        for index in ('QQQ', 'DAX'):
            days, close = data[index]
            sm = summary(evaluate(days, close, COST[index], 'rules', SMA=n)[0])
            row.append(f'{sm["irr"]:.1%} ({sm["irr"] - hold[(index, 0)]["irr"]:+.1%})')
        rows.append(row)
    md.append(md_table(['SMA', 'QQQ: IRR (edge)', 'DAX: IRR (edge)'], rows))
    md.append('')
    rows = []
    for first in (1999, 2000, 2001):
        row = [str(first)]
        for index in ('QQQ', 'DAX', 'SPY'):
            days, close = data[index]
            h = evaluate(days, close, COST[index], 'hold', first=first)[0]
            t = evaluate(days, close, COST[index], 'rules', first=first)[0]
            ahead = sum(x['irr'] > y['irr'] for x, y in zip(t, h))
            row.append(f'{summary(t)["irr"]:.1%} against {summary(h)["irr"]:.1%}, ahead {ahead} of {len(t)}')
        rows.append(row)
    md.append(md_table(['First period', 'QQQ: Trend + Bear against always in', 'DAX', 'SPY'], rows))
    md.append('')
    md += ['## 4. Variants: a broken rebound pauses the steps (two legs)', '',
           'On the two legs (the spec before 2026-12-10; the ladder has no rebound). There, once the first rebound has started the steps go on every 10 days whatever the price. *Pause*: a close '
           'below the crash low pauses them; a new 5% rebound from the new low buys the next step at once and restarts the 10 '
           'days. *Pause, 10 days apart*: the same, but the step after a new rebound also waits until 10 trading days after '
           'the last one. The count is kept (3 left stay 3). Same measures as section 1; the one account from 1999 below.', '']
    rows, rows_full = [], []
    for index in COST:
        days, close = data[index]
        for name, over in (('Always in', None), ('Two legs', dict(LEGS)), ('Variant: pause', dict(LEGS, PAUSE='now')),
                           ('Variant: pause, 10 days apart', dict(LEGS, PAUSE='spaced'))):
            per, full = evaluate(days, close, COST[index], 'hold' if over is None else 'rules', **(over or {}))
            sm = summary(per)
            rows.append([NAME[index], name, f'{sm["irr"]:.1%}', f'{sm["irr_after"]:.1%}', f'{sm["profit"]:,.0f}',
                         f'{sm["profit_after"]:,.0f}', f'{sm["worst_year"][1]:+.0%} ({sm["worst_year"][0]})', f'{sm["dd_max"]:.0%}'])
            rows_full.append([NAME[index], name, f'{full["irr"]:.1%}', f'{full["irr_after"]:.1%}', f'{full["profit"]:,.0f}',
                              f'{full["profit_after"]:,.0f}', f'{full["worst"][1]:+.0%} ({full["worst"][0]})', f'{full["max_dd"]:.0%}'])
    md.append(md_table(['Index', 'Line', 'Average IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall'], rows))
    md += ['', 'One account, 1999 to today:', '']
    md.append(md_table(['Index', 'Line', 'IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall'], rows_full))
    md += ['', '## 5. Against a fixed mix of 70% stock and 30% cash', '',
           '*70/30*: 70% of each deposit bought, 30% kept as cash at 3%; on the first trading day of each year the account is '
           'brought back to 70% stock (a sale is taxed). No signals. Same measures as section 1; the one account from 1999 '
           'below.', '']
    rows, rows_full = [], []
    for index in COST:
        days, close = data[index]
        for name, mode in (('Always in', 'hold'), ('70/30', 'mix'), ('Trend + Bear', 'rules')):
            per, full = evaluate(days, close, COST[index], mode)
            sm = summary(per)
            rows.append([NAME[index], name, f'{sm["irr"]:.1%}', f'{sm["irr_after"]:.1%}', f'{sm["profit"]:,.0f}',
                         f'{sm["profit_after"]:,.0f}', f'{sm["worst_year"][1]:+.0%} ({sm["worst_year"][0]})', f'{sm["dd_max"]:.0%}'])
            rows_full.append([NAME[index], name, f'{full["irr"]:.1%}', f'{full["irr_after"]:.1%}', f'{full["profit"]:,.0f}',
                              f'{full["profit_after"]:,.0f}', f'{full["worst"][1]:+.0%} ({full["worst"][0]})', f'{full["max_dd"]:.0%}'])
    md.append(md_table(['Index', 'Line', 'Average IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall'], rows))
    md += ['', 'One account, 1999 to today:', '']
    md.append(md_table(['Index', 'Line', 'IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall'], rows_full))
    md += ['', '## 6. Two crash legs, and the bar for the second', '',
           "The two legs (the spec from 2026-12-08 to 2026-12-10): the first leg's 5 steps invest 50% of the cash held at its first step; the rest, and the deposits "
           "during the bear, wait. A second leg starts when the close is 20% below the close that set off the crash: leg 1's "
           'steps still to buy are dropped, and after a new 5% rebound from the new low 5 steps invest all the cash (cash / '
           'steps left), with deposits after them bought on arrival. Without a second leg the cash waits for the end of the '
           'bear, when the trend rules buy it. Against: one leg (all the cash in 5 steps, the spec before 2026-12-08) and a '
           'second leg at 25% or 15%. Same measures as section 1; the one account from 1999 below.', '']
    rows, rows_full, legs = [], [], []
    for index in COST:
        days, close = data[index]
        for name, over in (('Always in', None), ('One leg (the spec before)', dict(LEGS, LEG1_CASH=None)),
                           ('Second leg at 25%', dict(LEGS, LEG2_DROP=25.0)), ('Two legs (second leg at 20%)', dict(LEGS)),
                           ('Second leg at 15%', dict(LEGS, LEG2_DROP=15.0))):
            per, full = evaluate(days, close, COST[index], 'hold' if over is None else 'rules', **(over or {}))
            sm = summary(per)
            rows.append([NAME[index], name, f'{sm["irr"]:.1%}', f'{sm["irr_after"]:.1%}', f'{sm["profit"]:,.0f}',
                         f'{sm["profit_after"]:,.0f}', f'{sm["worst_year"][1]:+.0%} ({sm["worst_year"][0]})', f'{sm["dd_max"]:.0%}'])
            rows_full.append([NAME[index], name, f'{full["irr"]:.1%}', f'{full["irr_after"]:.1%}', f'{full["profit"]:,.0f}',
                              f'{full["profit_after"]:,.0f}', f'{full["worst"][1]:+.0%} ({full["worst"][0]})', f'{full["max_dd"]:.0%}'])
        log = []
        for k, v in {**BASE, **LEGS}.items():
            setattr(tb, k, v)
        i0 = bisect.bisect_left(days, D(1999, 1, 1))
        tb.run(days, close, sma_of(close, tb.SMA), i0, len(days), COST[index],
               SimpleNamespace(initial=3000, monthly=500, cash_rate=3.0, tax=20), 'rules', log)
        for e in log:
            if e['why'] in ('crash', 'second leg', 'bear ends'):
                legs.append([NAME[index], str(e['day']), e['why']])
    md.append(md_table(['Index', 'Line', 'Average IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall'], rows))
    md += ['', 'One account, 1999 to today:', '']
    md.append(md_table(['Index', 'Line', 'IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall'], rows_full))
    md += ['', 'Crashes, second legs (at 20%) and bear ends since 1999:', '']
    md.append(md_table(['Index', 'Day', 'Event'], legs))
    md.append('')
    md += ['## 7. The KOSPI, from 2007', '',
           'The KOSPI (^KS11, South Korea, a price index: always in misses its dividends, about 1.5–2% a year), in won units, '
           'cost 0. 5-year periods from 2007, one every 3 years (the last to today), and one account from 2007. Same '
           'measures as section 1.', '']
    s = tb.series('KOSPI')
    days, close = [d for d, _ in s], [c for _, c in s]
    rows, rows_full, per_rows = [], [], []
    res = {}
    for name, mode, over in (('Always in', 'hold', {}), ('Trend only', 'trend', {}), ('Trend + Bear', 'rules', {}),
                             ('Two legs (before 2026-12-10)', 'rules', dict(LEGS)), ('70/30', 'mix', {})):
        per, full = evaluate(days, close, 0.0, mode, first=2007, **over)
        res[name] = per
        sm = summary(per)
        rows.append(['KOSPI', name, f'{sm["irr"]:.1%}', f'{sm["irr_after"]:.1%}', f'{sm["profit"]:,.0f}',
                     f'{sm["profit_after"]:,.0f}', f'{sm["worst_year"][1]:+.0%} ({sm["worst_year"][0]})', f'{sm["dd_max"]:.0%}'])
        rows_full.append(['KOSPI', name, f'{full["irr"]:.1%}', f'{full["irr_after"]:.1%}', f'{full["profit"]:,.0f}',
                          f'{full["profit_after"]:,.0f}', f'{full["worst"][1]:+.0%} ({full["worst"][0]})', f'{full["max_dd"]:.0%}'])
    for k, y in enumerate(range(2007, days[-1].year - 2, 3)):
        h, t = res['Always in'][k], res['Trend + Bear'][k]
        per_rows.append([f'{y}–{str(min(y + 4, days[-1].year))[2:]}', f'{h["irr"]:.1%}', f'{h["max_dd"]:.0%}',
                         f'{h["worst"][1]:+.0%} ({h["worst"][0]})' if h['worst'] else '—', f'{t["irr"]:.1%} ({t["irr_after"]:.1%})',
                         f'{t["max_dd"]:.0%}', f'{t["worst"][1]:+.0%} ({t["worst"][0]})' if t['worst'] else '—'])
    md.append(md_table(['Index', 'Line', 'Average IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall'], rows))
    md += ['', 'Each period:', '']
    md.append(md_table(['Period', 'Always in: IRR', 'Largest fall', 'Worst year', 'Trend + Bear: IRR (after tax)',
                        'Largest fall', 'Worst year'], per_rows))
    md += ['', 'One account, 2007 to today:', '']
    md.append(md_table(['Index', 'Line', 'IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall'], rows_full))
    md.append('')
    md += ["## 8. With the costs of eToro's ETFs", '',
           'Each index as the ETF Ernest would buy on eToro, with its TER and spread. *TER* is taken from the units held, by '
           "calendar day; QQQ's and SPY's adjusted closes already carry their own fees (0.20% and 0.0945%), so only the "
           "difference is added (CSPX.L's 0.07% is below SPY's: none). *Spread*: the spec's margin over eToro's spread, paid on "
           "each buy and sale; eToro's live spreads on 8 December 2026 at midday were lower (CNDX.L 0.03%, CSPX.L 0.02%, "
           "CG1.PA 0.02%, FLXK.L 0.13%). "
           'The KOSPI stands in for FTSE Korea. *Before*: the costs of the sections above.', '']
    etfs = [('QQQ', 'CNDX.L', 0.30, 0.10, 0.08, 1999), ('SPY', 'CSPX.L', 0.07, 0.0, 0.06, 1999),
            ('DAX', 'CG1.PA', 0.10, 0.10, 0.12, 1999), ('KOSPI', 'FLXK.L', 0.09, 0.09, 0.15, 2007)]
    md.append(md_table(['Index', 'ETF', 'TER', 'Fee added', 'Spread a trade', 'From'],
                       [[NAME.get(ix, ix), t, f'{ter:.2f}%', f'{add:.2f}%', f'{sp:.2f}%', str(y)] for ix, t, ter, add, sp, y in etfs]))
    md.append('')
    rows, rows_full = [], []
    for ix, t, ter, add, sp, y in etfs:
        if ix in data:
            days, close = data[ix]
        else:
            s = tb.series(ix)
            days, close = [d for d, _ in s], [c for _, c in s]
        before = COST.get(ix, 0.0)
        for name, mode, cost, fee in (('Always in, before', 'hold', before, 0.0), ('Always in', 'hold', sp, add),
                                      ('Trend + Bear, before', 'rules', before, 0.0), ('Trend + Bear', 'rules', sp, add)):
            per, full = evaluate(days, close, cost, mode, first=y, TER=fee)
            sm = summary(per)
            rows.append([f'{NAME.get(ix, ix)} ({t})', name, f'{sm["irr"]:.1%}', f'{sm["irr_after"]:.1%}', f'{sm["profit"]:,.0f}',
                         f'{sm["profit_after"]:,.0f}', f'{sm["worst_year"][1]:+.0%} ({sm["worst_year"][0]})', f'{sm["dd_max"]:.0%}'])
            rows_full.append([f'{NAME.get(ix, ix)} ({t})', name, f'{full["irr"]:.1%}', f'{full["irr_after"]:.1%}', f'{full["profit"]:,.0f}',
                              f'{full["profit_after"]:,.0f}', f'{full["fees"]:,.0f}', f'{full["max_dd"]:.0%}'])
    md.append(md_table(['Index', 'Line', 'Average IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall'], rows))
    md += ['', 'One account, from the first year to today (spread paid in the last column; the TER is in the returns):', '']
    md.append(md_table(['Index', 'Line', 'IRR', 'After tax', 'Profit', 'After tax', 'Spread paid', 'Largest fall'], rows_full))
    md.append('')
    md += ['## 9. A third leg, with 1,000 more (two legs)', '',
           "The two legs (the spec before 2026-12-10), plus a third leg: when the close is 20% below the close that started the second leg, leg 2's steps "
           'still to buy are dropped, 1,000 of outside money is added that day, and after a new 5% rebound from the new low '
           '5 steps invest all the cash; deposits after them are bought on arrival. Nothing is held back for it. The 1,000 '
           'counts as money put in (in the IRR and the profit) and is left out of the worst year and the largest fall. No '
           'TER or spread: the costs of section 1. QQQ, the DAX, SPY and the Nikkei from 1999, the KOSPI from 2007 (cost 0). '
           'The bars, as a/b/c: the crash a% below the SMA 200, the second leg b% below the close that set off the crash, '
           'the third leg c% below the close that started the second leg.', '']
    rows, rows_full, events = [], [], []
    for index in ('QQQ', 'DAX', 'SPY', 'N225', 'KOSPI'):
        if index == 'KOSPI':
            s = tb.series('KOSPI')
            days, close, cost, first = [d for d, _ in s], [c for _, c in s], 0.0, 2007
        else:
            (days, close), cost, first = data[index], COST[index], 1999
        name_i = NAME.get(index, index)
        for name, mode, over in (('Always in', 'hold', {}), ('Two legs, 25/20', 'rules', dict(LEGS)),
                                 ('Third leg, 25/20/20', 'rules', dict(LEGS, LEG3_DROP=20.0)),
                                 ('Third leg, 20/15/10', 'rules', dict(LEGS, CRASH=20.0, LEG2_DROP=15.0, LEG3_DROP=10.0)),
                                 ('Third leg, 25/10/10', 'rules', dict(LEGS, LEG2_DROP=10.0, LEG3_DROP=10.0))):
            per, full = evaluate(days, close, cost, mode, first=first, **over)
            sm = summary(per)
            hit = [r for r in per if r['extra']]
            asked = sum(v for r in per for _, v in r['extra'])
            rows.append([name_i, name, f'{sm["irr"]:.1%}', f'{sm["irr_after"]:.1%}', f'{sm["profit"]:,.0f}',
                         f'{sm["profit_after"]:,.0f}', f'{sm["worst_year"][1]:+.0%} ({sm["worst_year"][0]})',
                         f'{sm["dd_max"]:.0%}', f'{len(hit)} of {len(per)}, {asked:,.0f}' if mode == 'rules' else ''])
            rows_full.append([name_i, name, f'{full["put_in"]:,.0f}', f'{full["irr"]:.1%}', f'{full["irr_after"]:.1%}',
                              f'{full["profit"]:,.0f}', f'{full["profit_after"]:,.0f}', f'{full["max_dd"]:.0%}',
                              f'{sum(v for _, v in full["extra"]):,.0f}' if mode == 'rules' else ''])
        log = []
        for k, v in {**BASE, **LEGS, 'LEG3_DROP': 20.0}.items():
            setattr(tb, k, v)
        i0 = bisect.bisect_left(days, D(first, 1, 1))
        tb.run(days, close, sma_of(close, tb.SMA), i0, len(days), cost,
               SimpleNamespace(initial=3000, monthly=500, cash_rate=3.0, tax=20), 'rules', log)
        for k in BASE:
            setattr(tb, k, BASE[k])
        for e in log:
            if e['why'] in ('crash', 'second leg', 'third leg', 'bear ends'):
                events.append([name_i, str(e['day']), e['why'], f'{e["price"]:,.2f}'])
    md.append(md_table(['Index', 'Line', 'Average IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall',
                        'Periods with a third leg, extra put in'], rows))
    md += ['', 'One account, from the first year to today:', '']
    md.append(md_table(['Index', 'Line', 'Put in', 'IRR', 'After tax', 'Profit', 'After tax', 'Largest fall', 'Extra put in'],
                       rows_full))
    md += ['', 'Crashes, legs and bear ends in the one account, with the third leg:', '']
    md.append(md_table(['Index', 'Day', 'Event', 'Close'], events))
    md.append('')
    md += ['## 10. The end of the bear: the SMA of today or of the crash', '',
           'The spec ends the bear when the close is more than 3% above the SMA 200 of that day, which has fallen during the '
           "bear. *Crash's SMA*: more than 3% above the SMA 200 of the day the crash was detected, a higher bar, so the bear "
           'lasts longer (no sales, steps and deposits as in the bear). Then the trend rules take over, with the SMA of the '
           'day: the cash is bought unless the close is more than 20% above it. Same measures as section 1.', '']
    rows, rows_full, ends = [], [], []
    for index in ('QQQ', 'DAX', 'SPY', 'N225', 'KOSPI'):
        if index == 'KOSPI':
            s = tb.series('KOSPI')
            days, close, cost, first = [d for d, _ in s], [c for _, c in s], 0.0, 2007
        else:
            (days, close), cost, first = data[index], COST[index], 1999
        name_i = NAME.get(index, index)
        for name, mode, over in (('Always in', 'hold', {}), ("Trend + Bear (today's SMA)", 'rules', {}),
                                 ("Crash's SMA", 'rules', dict(END_SMA='crash'))):
            per, full = evaluate(days, close, cost, mode, first=first, **over)
            sm = summary(per)
            rows.append([name_i, name, f'{sm["irr"]:.1%}', f'{sm["irr_after"]:.1%}', f'{sm["profit"]:,.0f}',
                         f'{sm["profit_after"]:,.0f}', f'{sm["worst_year"][1]:+.0%} ({sm["worst_year"][0]})', f'{sm["dd_max"]:.0%}'])
            rows_full.append([name_i, name, f'{full["irr"]:.1%}', f'{full["irr_after"]:.1%}', f'{full["profit"]:,.0f}',
                              f'{full["profit_after"]:,.0f}', f'{full["worst"][1]:+.0%} ({full["worst"][0]})', f'{full["max_dd"]:.0%}'])
        for end, label in (('now', "today's SMA"), ('crash', "crash's SMA")):
            log = []
            for k, v in {**BASE, 'END_SMA': end}.items():
                setattr(tb, k, v)
            i0 = bisect.bisect_left(days, D(first, 1, 1))
            tb.run(days, close, sma_of(close, tb.SMA), i0, len(days), cost,
                   SimpleNamespace(initial=3000, monthly=500, cash_rate=3.0, tax=20), 'rules', log)
            for k in BASE:
                setattr(tb, k, BASE[k])
            crash = None
            for e in log:
                if e['why'] == 'crash':
                    crash = e
                elif e['why'] == 'bear ends' and crash:
                    ends.append([name_i, label, f"{crash['day']} ({crash['price']:,.2f})", f"{e['day']} ({e['price']:,.2f})",
                                 f"{(e['day'] - crash['day']).days / 365.25:.1f}"])
                    crash = None
            if crash:
                ends.append([name_i, label, f"{crash['day']} ({crash['price']:,.2f})", 'not yet',
                             f"{(days[-1] - crash['day']).days / 365.25:.1f}"])
    md.append(md_table(['Index', 'Line', 'Average IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall'], rows))
    md += ['', 'One account, from the first year to today:', '']
    md.append(md_table(['Index', 'Line', 'IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall'], rows_full))
    md += ['', 'Each bear in the one account with each end (the close in brackets). A crash comes only from the trend state, '
           'so a bear that lasts longer can skip later crashes:', '']
    md.append(md_table(['Index', 'Bear ends 3% above', 'Crash', 'Ends', 'Years'], ends))
    md.append('')
    md += ["## 11. Deposits after a leg's 5 steps (two legs)", '',
           "The two legs (the spec before 2026-12-10): after the first leg's 5 steps, each deposit waits for a second leg or the bear's end; after the second "
           "leg's, each is bought the day it arrives. *Bought after either leg*: after leg 1's steps each deposit is bought "
           "on arrival too (the half held back still waits). *Wait after either leg*: no deposit is bought after the steps; "
           "they wait for the bear's end. Same measures as section 1.", '']
    rows, rows_full = [], []
    for index in ('QQQ', 'DAX', 'SPY', 'N225', 'KOSPI'):
        if index == 'KOSPI':
            s = tb.series('KOSPI')
            days, close, cost, first = [d for d, _ in s], [c for _, c in s], 0.0, 2007
        else:
            (days, close), cost, first = data[index], COST[index], 1999
        name_i = NAME.get(index, index)
        for name, mode, over in (('Always in', 'hold', {}), ('Two legs (bought after leg 2)', 'rules', dict(LEGS)),
                                 ('Bought after either leg', 'rules', dict(LEGS, DEPOSITS_AFTER='both')),
                                 ('Wait after either leg', 'rules', dict(LEGS, DEPOSITS_AFTER='none'))):
            per, full = evaluate(days, close, cost, mode, first=first, **over)
            sm = summary(per)
            rows.append([name_i, name, f'{sm["irr"]:.1%}', f'{sm["irr_after"]:.1%}', f'{sm["profit"]:,.0f}',
                         f'{sm["profit_after"]:,.0f}', f'{sm["worst_year"][1]:+.0%} ({sm["worst_year"][0]})', f'{sm["dd_max"]:.0%}'])
            rows_full.append([name_i, name, f'{full["irr"]:.1%}', f'{full["irr_after"]:.1%}', f'{full["profit"]:,.0f}',
                              f'{full["profit_after"]:,.0f}', f'{full["worst"][1]:+.0%} ({full["worst"][0]})', f'{full["max_dd"]:.0%}'])
    md.append(md_table(['Index', 'Line', 'Average IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall'], rows))
    md += ['', 'One account, from the first year to today:', '']
    md.append(md_table(['Index', 'Line', 'IRR', 'After tax', 'Profit', 'After tax', 'Worst year', 'Largest fall'], rows_full))
    md.append('')
    md += ['## 12. Out of sample: indexes the rules were not tuned on', '',
           "The spec's rules, unchanged, on four markets they were never tuned on, against the same deposits always in the "
           "same fund. iShares' MSCI country funds for the UK (EWU), France (EWQ) and Sweden (EWD, for the Nordics; Yahoo's "
           'Nordic indexes stop in 2015), in dollars from 1999; iShares STOXX Europe 600 Technology (EXV3.DE) for European '
           'tech, in euros from 2009, as it starts in 2008. Their prices include dividends and the fund fee. Costs 0.1% a '
           'trade. Same measures as section 1; *Ahead*: periods where Trend + Bear has the higher IRR.', '']
    md += fund_tables((('EWU', 'UK (EWU)', 1999), ('EWQ', 'France (EWQ)', 1999), ('EWD', 'Sweden (EWD)', 1999),
                       ('EXV3.DE', 'Europe tech (EXV3.DE)', 2009)))
    md += ['## 13. Out of sample: emerging markets and Israel', '',
           "The spec's rules on five more markets, against the same deposits always in the same fund: iShares' or WisdomTree's "
           'dollar funds for China (FXI, from 2006), Brazil (EWZ, from 2002), India (EPI, from 2010), Israel (EIS, from 2010) '
           'and Turkey (TUR, from 2010). Each test starts the January after the fund has 200 days of prices. Dividends and '
           'the fund fee are in the prices; costs 0.1% a trade. Same measures as section 12.', '']
    md += fund_tables((('FXI', 'China (FXI)', 2006), ('EWZ', 'Brazil (EWZ)', 2002), ('EPI', 'India (EPI)', 2010),
                       ('EIS', 'Israel (EIS)', 2010), ('TUR', 'Turkey (TUR)', 2010)))
    md += ['## 14. One leg at a 30%, 35% or 40% crash', '',
           "The two legs (the spec before 2026-12-10: a crash 25% below the SMA 200, two legs: 50% of the cash, then all of it 20% below the crash point) "
           'against one leg: all the cash in the 5 steps, and each deposit after them bought on arrival, with the crash at '
           '25%, 30%, 35% or 40% below the SMA 200. *Crashes*: closes that cross the crash line after a close above the SMA 200, from '
           'the first year. QQQ, the DAX, SPY and the Nikkei from 1999 (section 1 costs), the KOSPI from 2007 (cost 0), and '
           "sections 12 and 13's funds (0.1% a trade). *Ahead of the spec*: periods with a higher IRR than Trend + Bear.", '']
    markets = [(NAME[ix], data[ix][0], data[ix][1], COST[ix], 1999) for ix in ('QQQ', 'DAX', 'SPY', 'N225')]
    s_k = tb.series('KOSPI')
    markets.append(('KOSPI', [d for d, _ in s_k], [c for _, c in s_k], 0.0, 2007))
    for sym, label, first in (('EWU', 'UK', 1999), ('EWQ', 'France', 1999), ('EWD', 'Sweden', 1999),
                              ('EXV3.DE', 'Europe tech', 2009), ('FXI', 'China', 2006), ('EWZ', 'Brazil', 2002),
                              ('EPI', 'India', 2010), ('EIS', 'Israel', 2010), ('TUR', 'Turkey', 2010)):
        bars = chart(sym, D(1985, 1, 1))[0]
        markets.append((label, [b['date'] for b in bars], [b['adj'] for b in bars], 0.1, first))
    rows, rows_full = [], []
    for label, days, close, cost, first in markets:
        sma = sma_of(close, 200)
        i0 = bisect.bisect_left(days, D(first, 1, 1))

        def crashes(pct):
            n, armed = 0, False
            for i in range(i0, len(days)):
                if sma[i] is None:
                    continue
                if close[i] > sma[i]:
                    armed = True
                elif armed and close[i] <= sma[i] * (1 - pct / 100):
                    n, armed = n + 1, False
            return n
        spec = None
        for name, mode, over, crash in (('Always in', 'hold', {}, None), ('Trend + Bear (two legs)', 'rules', dict(LEGS), 25.0),
                                        ('One leg at 25%', 'rules', dict(LEGS, LEG1_CASH=None), 25.0),
                                        ('One leg at 30%', 'rules', dict(LEGS, LEG1_CASH=None, CRASH=30.0), 30.0),
                                        ('One leg at 35%', 'rules', dict(LEGS, LEG1_CASH=None, CRASH=35.0), 35.0),
                                        ('One leg at 40%', 'rules', dict(LEGS, LEG1_CASH=None, CRASH=40.0), 40.0)):
            per, full = evaluate(days, close, cost, mode, first=first, **over)
            sm = summary(per)
            if name.startswith('Trend'):
                spec = per
            ahead = f'{sum(a["irr"] > b["irr"] for a, b in zip(per, spec))} of {len(per)}' if name.startswith('One') else ''
            rows.append([label, name, f'{crashes(crash)}' if crash else '', f'{sm["irr"]:.1%}', f'{sm["irr_after"]:.1%}',
                         f'{sm["worst_year"][1]:+.0%} ({sm["worst_year"][0]})', f'{sm["dd_max"]:.0%}', ahead])
            rows_full.append([label, name, f'{full["irr"]:.1%}', f'{full["irr_after"]:.1%}', f'{full["profit_after"]:,.0f}',
                              f'{full["worst"][1]:+.0%} ({full["worst"][0]})', f'{full["max_dd"]:.0%}'])
    md += [md_table(['Market', 'Line', 'Crashes', 'Average IRR', 'After tax', 'Worst year', 'Largest fall', 'Ahead of the spec'], rows),
           '', 'One account, from the first year to today:', '',
           md_table(['Market', 'Line', 'IRR', 'After tax', 'Profit after tax', 'Worst year', 'Largest fall'], rows_full), '']
    md += ['## 15. A price ladder instead of the legs', '',
           'The bear buys one step at each of 25%, 35%, 40%, 45% and 50% (*Ladder 25-45*: 25%, 30%, 35%, 40% and 45%) '
           'below the SMA 200 of the crash\'s first day, at the '
           'close that reaches it (several on one day if the price gaps), with no rebound and no days between steps. *Equal*: '
           'each step buys the cash divided by the steps left. *Rising*: weights 1, 2, 3, 4 and 5, each step buying '
           'cash × its weight / the weights left. Deposits after the 5th step wait for the bear\'s end (*deposits bought*: bought the day they '
           'arrive); steps not reached are '
           'dropped there. Same markets and costs as section 14. *Steps*: ladder steps bought in the one account.', '']
    ladder = (25.0, 35.0, 40.0, 45.0, 50.0)
    rows, rows_full = [], []
    for label, days, close, cost, first in markets:
        spec = None
        for name, mode, over in (('Always in', 'hold', {}), ('Trend + Bear (two legs)', 'rules', dict(LEGS)),
                                 ('Ladder, equal', 'rules', dict(LADDER=ladder, LADDER_BUY_AFTER=False)),
                                 ('Ladder 25-45, equal', 'rules', dict(LADDER=(25.0, 30.0, 35.0, 40.0, 45.0), LADDER_BUY_AFTER=False)),
                                 ('Ladder, equal, deposits bought', 'rules', dict(LADDER=ladder, LADDER_BUY_AFTER=True)),
                                 ('Ladder 25-45, equal, deposits bought', 'rules',
                                  dict(LADDER=(25.0, 30.0, 35.0, 40.0, 45.0), LADDER_BUY_AFTER=True)),
                                 ('Ladder, rising', 'rules', dict(LADDER=ladder, LADDER_WEIGHTS=[1, 2, 3, 4, 5], LADDER_BUY_AFTER=False))):
            per, full = evaluate(days, close, cost, mode, first=first, **over)
            sm = summary(per)
            if name.startswith('Trend'):
                spec = per
            ahead = f'{sum(a["irr"] > b["irr"] for a, b in zip(per, spec))} of {len(per)}' if name.startswith('Ladder') else ''
            steps = ''
            if name.startswith('Ladder'):
                log = []
                for k, v in {**BASE, **over}.items():
                    setattr(tb, k, v)
                i0 = bisect.bisect_left(days, D(first, 1, 1))
                tb.run(days, close, sma_of(close, tb.SMA), i0, len(days), cost,
                       SimpleNamespace(initial=3000, monthly=500, cash_rate=3.0, tax=20), 'rules', log)
                for k in BASE:
                    setattr(tb, k, BASE[k])
                steps = str(sum(1 for r in log if 'bear step' in r['why']))
            rows.append([label, name, f'{sm["irr"]:.1%}', f'{sm["irr_after"]:.1%}',
                         f'{sm["worst_year"][1]:+.0%} ({sm["worst_year"][0]})', f'{sm["dd_max"]:.0%}', ahead])
            rows_full.append([label, name, f'{full["irr"]:.1%}', f'{full["irr_after"]:.1%}', f'{full["profit_after"]:,.0f}',
                              f'{full["max_dd"]:.0%}', steps])
    md += [md_table(['Market', 'Line', 'Average IRR', 'After tax', 'Worst year', 'Largest fall', 'Ahead of the spec'], rows),
           '', 'One account, from the first year to today:', '',
           md_table(['Market', 'Line', 'IRR', 'After tax', 'Profit after tax', 'Largest fall', 'Steps'], rows_full), '']
    md += ['## 16. The ladder measured from the 52-week high', '',
           "The spec's ladder (25%, 35%, 40%, 45% and 50% below the crash day's SMA 200, deposits after the 5th step bought) "
           'against the same ladder measured from the highest close of the 252 days up to the crash day, at 25–50% and at '
           '35–60% (35%, 45%, 50%, 55% and 60%). The crash (25% below the SMA 200) and the bear\'s end are unchanged. Same '
           'markets and costs as section 14.', '']
    rows, rows_full = [], []
    for label, days, close, cost, first in markets:
        spec = None
        for name, mode, over in (('Always in', 'hold', {}),
                                 ('Ladder from the SMA, 25-50 (the spec until 2026-12-12)', 'rules', dict(LADDER=ladder, LADDER_BUY_AFTER=True)),
                                 ('From the high, 25-50', 'rules', dict(LADDER=ladder, LADDER_BUY_AFTER=True, LADDER_ANCHOR='high')),
                                 ('From the high, 35-60', 'rules', dict(LADDER=(35.0, 45.0, 50.0, 55.0, 60.0), LADDER_BUY_AFTER=True,
                                                                        LADDER_ANCHOR='high'))):
            per, full = evaluate(days, close, cost, mode, first=first, **over)
            sm = summary(per)
            if name.startswith('Ladder'):
                spec = per
            ahead = f'{sum(a["irr"] > b["irr"] for a, b in zip(per, spec))} of {len(per)}' if name.startswith('From') else ''
            rows.append([label, name, f'{sm["irr"]:.1%}', f'{sm["irr_after"]:.1%}',
                         f'{sm["worst_year"][1]:+.0%} ({sm["worst_year"][0]})', f'{sm["dd_max"]:.0%}', ahead])
            rows_full.append([label, name, f'{full["irr"]:.1%}', f'{full["irr_after"]:.1%}', f'{full["profit_after"]:,.0f}',
                              f'{full["max_dd"]:.0%}'])
    md += [md_table(['Market', 'Line', 'Average IRR', 'After tax', 'Worst year', 'Largest fall', 'Ahead of the spec'], rows),
           '', 'One account, from the first year to today:', '',
           md_table(['Market', 'Line', 'IRR', 'After tax', 'Profit after tax', 'Largest fall'], rows_full), '']
    md += ['## 17. Evenly spaced ladders: 4 or 5 steps from 25% to 50%', '',
           "The spec's ladder (25%, 35%, 40%, 45% and 50% below the crash day's SMA 200) against even spacing over the same "
           'range: 5 steps (25%, 31.25%, 37.5%, 43.75% and 50%) or 4 steps (25%, 33.3%, 41.7% and 50%), and 5 even steps to 55% (25%, 32.5%, 40%, 47.5% and 55%). *Deposits wait*: deposits after the last step wait for the bear\'s end. Each step buys the cash '
           'divided by the steps left; deposits after the last step are bought. Same markets and costs as section 14.', '']
    rows, rows_full = [], []
    for label, days, close, cost, first in markets:
        spec = None
        for name, mode, over in (('Always in', 'hold', {}),
                                 ('Before 2026-12-12: 25, 35, 40, 45, 50', 'rules', dict(LADDER=ladder, LADDER_BUY_AFTER=True)),
                                 ('Even, 5 steps (the spec)', 'rules', dict(LADDER=(25.0, 31.25, 37.5, 43.75, 50.0), LADDER_BUY_AFTER=True)),
                                 ('Even, 4 steps', 'rules', dict(LADDER=(25.0, 100 / 3, 125 / 3, 50.0), LADDER_BUY_AFTER=True)),
                                 ('Even, 5 steps to 55%', 'rules', dict(LADDER=(25.0, 32.5, 40.0, 47.5, 55.0), LADDER_BUY_AFTER=True)),
                                 ('Even, 5 steps, deposits wait', 'rules', dict(LADDER=(25.0, 31.25, 37.5, 43.75, 50.0), LADDER_BUY_AFTER=False))):
            per, full = evaluate(days, close, cost, mode, first=first, **over)
            sm = summary(per)
            if name.startswith('Before'):
                spec = per
            ahead = f'{sum(a["irr"] > b["irr"] for a, b in zip(per, spec))} of {len(per)}' if name.startswith('Even') else ''
            rows.append([label, name, f'{sm["irr"]:.1%}', f'{sm["irr_after"]:.1%}',
                         f'{sm["worst_year"][1]:+.0%} ({sm["worst_year"][0]})', f'{sm["dd_max"]:.0%}', ahead])
            rows_full.append([label, name, f'{full["irr"]:.1%}', f'{full["irr_after"]:.1%}', f'{full["profit_after"]:,.0f}',
                              f'{full["max_dd"]:.0%}'])
    md += [md_table(['Market', 'Line', 'Average IRR', 'After tax', 'Worst year', 'Largest fall', 'Ahead of the spec'], rows),
           '', 'One account, from the first year to today:', '',
           md_table(['Market', 'Line', 'IRR', 'After tax', 'Profit after tax', 'Largest fall'], rows_full), '']
    (OUT / 'trend-bear-tests.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('Wrote research/out/trend-bear-tests.md')


if __name__ == '__main__':
    main()
