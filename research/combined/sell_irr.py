"""The sell-on-leave exits, money-weighted: the IRR of the stocks sold, against holding them to the period's end.

Usage: python research/combined/sell_irr.py

Reads every research/out/sell-on-leave*.csv (from research/combined/sell_on_leave.py) and the runs' trades. For each stock sold, its
flows are its buys before it left the list and either the sale money (sold) or its value at the period's end (held). The IRR
pools every sold stock of a strategy and exit, so the money counts only while invested: a sale frees the budget, and what it
earns after is left out. The break-even is the rate a year the freed money must earn from the sale to the period's end for
the sale to end with the same money as holding.

Writes research/out/sell-on-leave-irr.md and .csv.
"""
import csv, datetime as dt, sys
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # research/: stl_data and index_tests
from sell_on_leave import OUT
from stl_data import xirr

TESTS = [  # (csv tag, runs' base, label)
    ('', '6y-refresh27m', '6 years, 27-month list: +30% / −10%'),
    ('-100-50', '6y-refresh27m', '6 years, 27-month list: +100% / −50%'),
    ('-lower-highs-40-110', '6y-refresh27m', '6 years, 27-month list: lower highs 40 / 110'),
    ('-after-28m', '6y-refresh27m', '6 years, 27-month list: after 28 months off'),
    ('-8y-after-28m', '8y-refresh27m', '8 years, 27-month list: after 28 months off'),
    ('-8y-after-16m', '8y-refresh15m', '8 years, 15-month list: after 16 months off'),
    ('-8y-after-31m', '8y-refresh15m', '8 years, 15-month list: after 31 months off'),
]
EXITS = {'TP', 'SL', 'LH', 'Time'}


def day(s):
    return dt.date.fromisoformat(s)


def break_even(sold):
    """The rate a year on the sale money, from the sale to the period's end, that ends with the money held."""
    def gap(r):
        return sum(x['cash'] * (1 + r) ** ((x['end'] - x['sold']).days / 365.25) - x['held'] for x in sold)
    lo, hi = -0.9, 2.0
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if gap(mid) < 0 else (lo, mid)
    return lo


def main():
    out = []
    for tag, base, label in TESTS:
        for strategy in ('comeback', 'dip'):
            trades = defaultdict(list)
            for t in csv.DictReader(open(OUT / f'{strategy}-leaders-{base}-trades.csv', encoding='utf-8', newline='')):
                if t['side'] == 'Buy':
                    trades[t['period'], t['symbol']].append((day(t['date']), -float(t['amount'])))
            sold = []
            for r in csv.DictReader(open(OUT / f'sell-on-leave{tag}.csv', encoding='utf-8', newline='')):
                if r['strategy'] != strategy or r['outcome'] not in EXITS:
                    continue
                buys = [b for b in trades[r['period'], r['symbol']] if b[0] < day(r['left'])]
                sold.append(dict(buys=buys, paid=-sum(v for _, v in buys), sold=day(r['sold']), cash=float(r['cash']),
                                 end=day(r['end']), held=float(r['held'])))
            held_irr = xirr([f for x in sold for f in x['buys'] + [(x['end'], x['held'])]])
            sold_irr = xirr([f for x in sold for f in x['buys'] + [(x['sold'], x['cash'])]])
            out.append(dict(test=label, strategy=strategy, sold=len(sold), paid=round(sum(x['paid'] for x in sold)),
                            held=round(sum(x['held'] for x in sold)), cash=round(sum(x['cash'] for x in sold)),
                            held_irr=round(held_irr, 4), sold_irr=round(sold_irr, 4),
                            years_left=round(sum((x['end'] - x['sold']).days for x in sold) / len(sold) / 365.25, 2),
                            break_even=round(break_even(sold), 4)))
    with open(OUT / 'sell-on-leave-irr.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    md = ['# Selling a stock that leaves the list: money-weighted', '',
          'From `research/combined/sell_irr.py` on the `sell-on-leave*.csv` of `research/combined/sell_on_leave.py`. Only the stocks sold: their '
          'buys before they left the list and the sale (sold) or their value at the period\'s end (held), pooled in one IRR per '
          'strategy and exit, so the money counts only while invested and what the freed money earns after the sale is left out. '
          '*Break-even*: the rate a year the sale money must earn to the period\'s end to match holding, in money.', '',
          '| Exit | Strategy | Sold | Paid | IRR held | IRR sold | Sold − held | Held to the end | Sale money | Years left after the sale | Break-even |',
          '|---|---|---|---|---|---|---|---|---|---|---|']
    for r in out:
        md.append(f"| {r['test']} | {r['strategy'].title()} | {r['sold']} | {r['paid']:,} | {r['held_irr']:+.1%} | "
                  f"{r['sold_irr']:+.1%} | {(r['sold_irr'] - r['held_irr']) * 100:+.1f} | {r['held']:,} | {r['cash']:,} | "
                  f"{r['years_left']:.1f} | {r['break_even']:+.1%} |")
    (OUT / 'sell-on-leave-irr.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('Wrote research/out/sell-on-leave-irr.md')


if __name__ == '__main__':
    main()
