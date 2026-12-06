"""Sell the Bear markets buys once the bear is over: at the old high, or later when the uptrend weakens.

Usage: python research/bear_sell.py [--settings bear-indexes-6y] [--sma 200] [--above 3]

Reads the runs of research/index_tests.py (research/out/<settings>-runs/<index>-1-trades.csv) and the index prices. In each
period, the buys belong to one drop, whose peak is the recent high (`highDays` trading days) on the day the index fell
`drawdownPct` below it, as research/backtest's Bear rules see it. The first close at or above that peak after the first buy
ends the bear: the position becomes a sell candidate. Two exits, each selling the whole position at the next open with the
run's costs (fee 0.1% + spread 0.1%):

- High: sold at once (the next open after that close).
- SMA: held until the first close below the SMA `sma` plus `above`% (the uptrend weakens), then sold.

A position still unsold at the period's end is held, as the runs do. Each exit is compared with holding to the period's end:
the money from the sale kept as cash (no interest) to the end. The sale changes nothing else in the run: the freed budget
isn't spent on a later drop.

Writes research/out/bear-sell[-<settings suffix>].md and .csv.
"""
import argparse, bisect, csv, datetime as dt, json

from index_tests import INDEXES, EXCLUDED, slug
from stl_data import periods

from pathlib import Path

RESEARCH = Path(__file__).resolve().parent
OUT = RESEARCH / 'out'
COST = 0.002


def prices(symbol):
    rows = list(csv.DictReader(open(RESEARCH / 'data' / 'prices' / f'{symbol}.csv', encoding='utf-8')))
    return ([dt.date.fromisoformat(r['date']) for r in rows], [float(r['open']) for r in rows], [float(r['adj']) for r in rows])


def drop_peak(d, c, start, first_buy, rules, steps):
    """The peak of the drop the period's buys belong to: Bear rules' phases from the period's first day to the first buy."""
    hd, dd = rules['highDays'], rules['drawdownPct'] / 100
    i0 = bisect.bisect_left(d, start)
    phase, peak, age = 'normal', None, 0
    for i in range(i0, bisect.bisect_left(d, first_buy)):
        high = max(c[max(0, i - hd + 1):i + 1])
        if phase != 'normal':
            age += 1
        if phase == 'drawdown' and c[i] >= peak:
            phase = 'normal'
        if phase == 'normal' and c[i] <= high * (1 - dd):
            phase, peak, age = 'drawdown', high, 0
            if i == i0:  # a drop already under way on the first day: its peak is the same recent high
                pass
    if phase != 'drawdown':
        raise ValueError(f'No drop before the first buy {first_buy}')
    return peak


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--settings', default='bear-indexes-6y')
    ap.add_argument('--sma', type=int, default=200)
    ap.add_argument('--above', type=float, default=3)
    a = ap.parse_args()
    conf = json.loads((RESEARCH / 'settings' / f'{a.settings}.json').read_text(encoding='utf-8'))
    rules = conf['rules']
    P = periods(length=conf['yearsAPeriod'], step=conf['periodStep'], count=conf['periodCount'])
    runs = OUT / f'{a.settings}-runs'
    rows = []
    for name, symbol, _ in INDEXES:
        d, o, c = prices(symbol)
        trades = list(csv.DictReader(open(runs / f'{slug(symbol)}-1-trades.csv', encoding='utf-8', newline='')))
        for p in P:
            if (symbol, p['label']) in EXCLUDED:
                continue
            buys = [t for t in trades if t['period'] == p['label'] and t['side'] == 'Buy']
            if not buys:
                continue
            first = dt.date.fromisoformat(buys[0]['date'])
            last_buy = dt.date.fromisoformat(buys[-1]['date'])
            peak = drop_peak(d, c, p['start'], dt.date.fromisoformat(buys[0]['signal_date']), rules, conf['tradesAStock'])
            shares = sum(float(t['shares']) for t in buys)
            paid = sum(float(t['amount']) for t in buys)
            iend = bisect.bisect_right(d, p['end']) - 1
            held = shares * c[iend]
            i = bisect.bisect_left(d, first)
            cand = next((k for k in range(i, iend + 1) if c[k] >= peak), None)

            def sell_at(k):
                j = k + 1 if k + 1 <= iend else k
                return d[j], (o[j] if j > k else c[k])

            row = dict(index=name, symbol=symbol, period=p['label'], first_buy=first, last_buy=last_buy, buys=len(buys),
                       paid=round(paid, 2), peak=round(peak, 2), held=round(held, 2), candidate='', high_day='', high_price='',
                       high_cash='', sma_day='', sma_price='', sma_cash='')
            if cand is not None:
                row['candidate'] = d[cand]
                day, px = sell_at(cand)
                row.update(high_day=day, high_price=round(px, 4), high_cash=round(shares * px * (1 - COST), 2))
                for k in range(cand, iend + 1):
                    if k + 1 >= a.sma and c[k] < sum(c[k - a.sma + 1:k + 1]) / a.sma * (1 + a.above / 100):
                        day, px = sell_at(k)
                        row.update(sma_day=day, sma_price=round(px, 4), sma_cash=round(shares * px * (1 - COST), 2))
                        break
            rows.append(row)
    write(a, conf, rows)


def pct(x, base):
    return f'{x / base - 1:+.1%}'


def money(x):
    return f'{x:+,.0f}'


def write(a, conf, rows):
    suffix = a.settings.removeprefix('bear-indexes')
    tag = f'bear-sell{suffix}' + ('' if (a.sma, a.above) == (200, 3) else f'-sma{a.sma}-{a.above:g}')
    fields = list(rows[0])
    with open(OUT / f'{tag}.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fields)
        w.writeheader()
        w.writerows(rows)
    sma = f'SMA {a.sma} +{a.above:g}%'
    lines = [f'# Bear markets: selling once the bear is over', '',
             f'From `research/bear_sell.py` on the runs of `research/settings/{a.settings}.json` ({conf["yearsAPeriod"]}-year periods, '
             f'{conf["periodStep"]} years apart; {conf["tradesAStock"]} buys of {conf["perTrade"]} a period at most). '
             f'A period\'s buys become a sell candidate at the first close at or above the drop\'s peak (the {conf["rules"]["highDays"]}-day '
             f'high the index fell {conf["rules"]["drawdownPct"]}% from). Two exits, at the next open, costs 0.2%:', '',
             '- **High:** sold at once.',
             f'- **{sma}:** sold at the first close below the {sma.split(" +")[0]} plus {a.above:g}%.', '',
             'Each is compared with holding to the period\'s end, the sale money kept as cash. Every period that bought is listed; '
             'one that never got back to its peak is held whatever the exit.', '',
             '| Index | Period | Bought | Paid | Peak back | Held to end | High: sold | High − held | '
             f'{sma}: sold | {sma} − held |', '|---|---|---|---|---|---|---|---|---|---|']
    tot = dict(n=0, paid=0, held_c=0, high=0, sma=0, sma_n=0, high_w=0, sma_w=0)
    for r in rows:
        held = r['held']
        if r['candidate']:
            hi = r['high_cash'] - held
            sm = (r['sma_cash'] if r['sma_cash'] != '' else held) - held
            tot['n'] += 1; tot['held_c'] += held; tot['high'] += hi; tot['sma'] += sm
            tot['high_w'] += hi > 0; tot['sma_w'] += sm > 0; tot['sma_n'] += r['sma_cash'] != ''
            high_cell = f'{r["high_day"]} at {r["high_cash"]:,.0f} ({pct(r["high_cash"], r["paid"])})'
            sma_cell = (f'{r["sma_day"]} at {r["sma_cash"]:,.0f} ({pct(r["sma_cash"], r["paid"])})' if r['sma_cash'] != ''
                        else 'not sold')
            cells = [high_cell, money(hi), sma_cell, money(sm)]
        else:
            cells = ['—', '—', '—', '—']
        lines.append(f'| {r["index"]} | {r["period"]} | {r["first_buy"]}–{r["last_buy"]} ({r["buys"]}) | {r["paid"]:,.0f} | '
                     f'{r["candidate"] or "no"} | {held:,.0f} ({pct(held, r["paid"])}) | ' + ' | '.join(cells) + ' |')
    lines += ['', f'**Totals over the {tot["n"]} positions that got back to their peak** (held to the end: {tot["held_c"]:,.0f}):', '',
              f'- High: {money(tot["high"])} against holding ({tot["high"] / tot["held_c"]:+.1%}); better in {tot["high_w"]} of {tot["n"]}.',
              f'- {sma}: {money(tot["sma"])} ({tot["sma"] / tot["held_c"]:+.1%}); better in {tot["sma_w"]} of {tot["n"]}; '
              f'sold {tot["sma_n"]} of {tot["n"]}, the rest held to the end.', '']
    (OUT / f'{tag}.md').write_text('\n'.join(lines), encoding='utf-8')
    print(f'Wrote research/out/{tag}.md')


if __name__ == '__main__':
    main()
