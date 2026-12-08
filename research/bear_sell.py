"""Sell the Bear markets buys once the bear is over: at the old high, or later when the uptrend weakens.

Usage: python research/bear_sell.py [--settings bear-indexes-6y] [--only SPY,^IXIC,^KS11,^GDAXI] [--sma 200] [--above 3]

Reads the runs of research/index_tests.py (research/out/<settings>-runs/<index>-1-trades.csv) and the index prices. In each
period, the buys belong to one drop, whose peak is the recent high (`highDays` trading days, 126 = 6 months) on the day the
index closed `drawdownPct` below it, as research/backtest's Bear rules see it. The first close at or above that peak after the
first buy ends the bear: the position becomes a sell candidate. Two exits, each selling the whole position at the next open
with the run's costs (fee 0.1% + spread 0.1%):

- High: sold at once (the next open after that close).
- SMA: held until the first close below the SMA `sma` plus `above`% (the uptrend weakens), then sold.

A position still unsold at the period's end is held, as the runs do. Each exit is compared with holding to the period's end,
money-weighted: the IRR of the buys and the sale (or the value at the end), so the money is counted only while invested and
the freed budget is left out. The money itself (the sale kept as cash) is shown too.

Writes research/out/bear-sell[-<settings suffix>][-<indexes>][-sma<n>-<above>].md and .csv.
"""
import argparse, bisect, csv, datetime as dt, json
from pathlib import Path

from index_tests import INDEXES, EXCLUDED, slug
from stl_data import periods

RESEARCH = Path(__file__).resolve().parent
OUT = RESEARCH / 'out'
COST = 0.002


def prices(symbol):
    rows = list(csv.DictReader(open(RESEARCH / 'data' / 'prices' / f'{symbol}.csv', encoding='utf-8')))
    return ([dt.date.fromisoformat(r['date']) for r in rows], [float(r['open']) for r in rows], [float(r['adj']) for r in rows])


def xirr(flows):
    """IRR a year of dated flows (negative = paid in), by bisection."""
    t0 = min(d for d, _ in flows)

    def npv(r):
        return sum(v / (1 + r) ** ((d - t0).days / 365.25) for d, v in flows)

    lo, hi = -0.99, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if npv(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


def drop_peak(d, c, start, first_signal, rules):
    """The peak of the drop the period's buys belong to: Bear rules' phases from the period's first day to the first signal."""
    hd, dd = rules['highDays'], rules['drawdownPct'] / 100
    phase, peak = 'normal', None
    for i in range(bisect.bisect_left(d, start), bisect.bisect_left(d, first_signal)):
        high = max(c[max(0, i - hd + 1):i + 1])
        if phase == 'drawdown' and c[i] >= peak:
            phase = 'normal'
        if phase == 'normal' and c[i] <= high * (1 - dd):
            phase, peak = 'drawdown', high
    if phase != 'drawdown':
        raise ValueError(f'No drop before the first signal {first_signal}')
    return peak


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--settings', default='bear-indexes-6y')
    ap.add_argument('--only', default='', help='Yahoo symbols, comma-separated (default: all 9 indexes)')
    ap.add_argument('--sma', type=int, default=200)
    ap.add_argument('--above', type=float, default=3)
    a = ap.parse_args()
    only = [s for s in a.only.split(',') if s]
    conf = json.loads((RESEARCH / 'settings' / f'{a.settings}.json').read_text(encoding='utf-8'))
    P = periods(length=conf['yearsAPeriod'], step=conf['periodStep'], count=conf['periodCount'])
    runs = OUT / f'{a.settings}-runs'
    rows = []
    for name, symbol, _ in INDEXES:
        if only and symbol not in only:
            continue
        d, o, c = prices(symbol)
        trades = list(csv.DictReader(open(runs / f'{slug(symbol)}-1-trades.csv', encoding='utf-8', newline='')))
        for p in P:
            if (symbol, p['label']) in EXCLUDED:
                continue
            buys = [t for t in trades if t['period'] == p['label'] and t['side'] == 'Buy']
            if not buys:
                continue
            peak = drop_peak(d, c, p['start'], dt.date.fromisoformat(buys[0]['signal_date']), conf['rules'])
            shares = sum(float(t['shares']) for t in buys)
            paid = [(dt.date.fromisoformat(t['date']), -float(t['amount'])) for t in buys]
            iend = bisect.bisect_right(d, p['end']) - 1
            held = shares * c[iend]
            i = bisect.bisect_left(d, paid[0][0])
            cand = next((k for k in range(i, iend + 1) if c[k] >= peak), None)
            row = dict(index=name, symbol=symbol, period=p['label'], first_buy=paid[0][0], last_buy=paid[-1][0], buys=len(buys),
                       paid=round(-sum(v for _, v in paid), 2), peak=round(peak, 2), candidate=d[cand] if cand is not None else '',
                       held=round(held, 2), held_irr=round(xirr(paid + [(d[iend], held)]), 4), _paid=paid, _end=d[iend])

            def sell(key, k):
                j = k + 1 if k + 1 <= iend else k
                cash = shares * (o[j] if j > k else c[k]) * (1 - COST)
                row.update({f'{key}_day': d[j], f'{key}_cash': round(cash, 2), f'{key}_irr': round(xirr(paid + [(d[j], cash)]), 4)})

            for key in ('high', 'sma'):
                row.update({f'{key}_day': '', f'{key}_cash': '', f'{key}_irr': ''})
            if cand is not None:
                sell('high', cand)
                k = next((k for k in range(cand, iend + 1)
                          if c[k] < sum(c[k - a.sma + 1:k + 1]) / a.sma * (1 + a.above / 100)), None)
                if k is not None:
                    sell('sma', k)
            rows.append(row)
    write(a, conf, only, rows)


def write(a, conf, only, rows):
    tag = ('bear-sell' + a.settings.removeprefix('bear-indexes') + ''.join(f'-{slug(s)}' for s in only)
           + ('' if (a.sma, a.above) == (200, 3) else f'-sma{a.sma}-{a.above:g}'))
    with open(OUT / f'{tag}.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, [k for k in rows[0] if not k.startswith('_')], extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    sma = f'SMA {a.sma} +{a.above:g}%'
    r_ = conf['rules']
    lines = ['# Bear markets: selling once the bear is over', '',
             f'From `research/bear_sell.py` on the runs of `research/settings/{a.settings}.json` ({conf["yearsAPeriod"]}-year periods, '
             f'{conf["periodStep"]} years apart; {conf["tradesAStock"]} buys of {conf["perTrade"]} a period at most). '
             f'A period\'s buys become a sell candidate at the first close at or above the drop\'s peak (the highest close of the '
             f'{r_["highDays"]} trading days, about 6 months, before the index closed {r_["drawdownPct"]}% below it). '
             'Two exits, at the next open, costs 0.2%:', '',
             '- **High:** sold at once.',
             f'- **{sma}:** sold at the first close below the {sma.split(" +")[0]} plus {a.above:g}%.', '',
             'Money-weighted: each line\'s IRR is of the buys and the sale, or the value at the period\'s end when held, so the '
             'money counts only while invested. A position that never got back to its peak is held whatever the exit.', '',
             f'| Index | Period | Bought (5) | Peak back | Held: end value | Held IRR | High: sold | High IRR | {sma}: sold | {sma} IRR |',
             '|---|---|---|---|---|---|---|---|---|---|']
    flows = {k: [] for k in ('held', 'high', 'sma')}
    money = dict(held=0, high=0, sma=0)
    wins = dict(high=0, sma=0)
    n = 0
    for r in rows:
        cells = [f'{r["held"]:,.0f}', f'{r["held_irr"]:+.1%}']
        if r['candidate']:
            n += 1
            for key in ('high', 'sma'):
                if r[f'{key}_day']:
                    cells += [f'{r[f"{key}_day"]} at {r[f"{key}_cash"]:,.0f}', f'**{r[f"{key}_irr"]:+.1%}**'
                              if r[f'{key}_irr'] > r['held_irr'] else f'{r[f"{key}_irr"]:+.1%}']
                    wins[key] += r[f'{key}_irr'] > r['held_irr']
                else:
                    cells += ['not sold', f'{r["held_irr"]:+.1%}']
        else:
            cells += ['—', '—', '—', '—']
        lines.append(f'| {r["index"]} | {r["period"]} | {r["first_buy"]}–{r["last_buy"]} | {r["candidate"] or "no"} | ' + ' | '.join(cells) + ' |')
    # Pooled: every candidate position's flows together, one IRR per exit.
    for r in (r for r in rows if r['candidate']):
        buys = r['_paid']
        flows['held'] += buys + [(r['_end'], r['held'])]
        money['held'] += r['held']
        for key in ('high', 'sma'):
            if r[f'{key}_day']:
                flows[key] += buys + [(r[f'{key}_day'], r[f'{key}_cash'])]
                money[key] += r[f'{key}_cash']
            else:
                flows[key] += buys + [(r['_end'], r['held'])]
                money[key] += r['held']
    lines += ['', f'**Pooled over the {n} positions that got back to their peak** (all their buys and sales in one IRR):', '',
              '| | IRR | Better than held | End money (sale kept as cash) |', '|---|---|---|---|',
              f'| Held to the end | {xirr(flows["held"]):+.1%} | | {money["held"]:,.0f} |',
              f'| High | {xirr(flows["high"]):+.1%} | {wins["high"]} of {n} | {money["high"]:,.0f} ({money["high"] - money["held"]:+,.0f}) |',
              f'| {sma} | {xirr(flows["sma"]):+.1%} | {wins["sma"]} of {n} | {money["sma"]:,.0f} ({money["sma"] - money["held"]:+,.0f}) |', '']
    (OUT / f'{tag}.md').write_text('\n'.join(lines), encoding='utf-8')
    print(f'Wrote research/out/{tag}.md')


if __name__ == '__main__':
    main()
