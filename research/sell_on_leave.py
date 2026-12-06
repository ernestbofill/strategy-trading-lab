"""Sell a stock that leaves the leaders list: take profit or stop loss, from the price when it leaves.

Usage: python research/sell_on_leave.py [--tp 30] [--sl 10] [--base 6y-refresh27m]

Reads the runs comeback-leaders-<base> and dip-leaders-<base> in research/out and their draft (data/draft-<base>.json). A stock
held when a refresh drops it from the list becomes a sell candidate, from the last close before the refresh day (the
reference). After that, a close at +tp% or more (take profit) or -sl% or less (stop loss) sells the whole position at the
next open, with the run's costs (fee 0.1% + spread 0.1%). A stock back on the list at a later refresh before either is
watched again and not sold. The rest are held to the period's end, as the runs do.

Only the stocks sold are compared: the money from the sale (kept as cash, or put into SPY to the period's end) against
holding them to the period's end. The sale changes nothing else in the run (the strategy's budget doesn't get the money back).

Writes research/out/sell-on-leave[-<tp>-<sl>].md and .csv.
"""
import bisect, csv, datetime as dt, json, statistics as st, sys
from pathlib import Path

from stl_data import add_months, periods

RESEARCH = Path(__file__).resolve().parent
OUT = RESEARCH / 'out'
COST = 0.002
_px = {}


def prices(symbol):
    """Dates, opens and adjusted closes (the series the runs trade on)."""
    if symbol not in _px:
        rows = list(csv.DictReader(open(RESEARCH / 'data' / 'prices' / f'{symbol}.csv', encoding='utf-8')))
        d = [dt.date.fromisoformat(r['date']) for r in rows]
        _px[symbol] = (d, [float(r['open']) for r in rows], [float(r['adj']) for r in rows])  # open is stored adjusted
    return _px[symbol]


def close_before(symbol, day):
    d, _, c = prices(symbol)
    i = bisect.bisect_left(d, day) - 1
    return (d[i], c[i]) if i >= 0 else (None, None)


def events(base, strategy, tp, sl, refresh=27, length=6):
    draft = json.loads((RESEARCH / 'data' / f'draft-{base}.json').read_text(encoding='utf-8'))
    trades = list(csv.DictReader(open(OUT / f'{strategy}-leaders-{base}-trades.csv', encoding='utf-8', newline='')))
    out = []
    for p in periods(length=length, step=4, count=5):
        days = [add_months(p['start'], refresh * k) for k in range(length * 12 // refresh + 1)]
        days = [d for d in days if d <= p['end']]
        lists = [{x['symbol'] for x in draft[str(d)]['leaders']} for d in days]
        buys = [t for t in trades if t['period'] == p['label']]
        end = p['end']
        for k in range(1, len(days)):
            left = days[k]
            for s in sorted(lists[k - 1] - lists[k]):
                shares = sum(float(t['shares']) for t in buys if t['symbol'] == s and dt.date.fromisoformat(t['date']) < left)
                if not shares:
                    continue
                ref_day, ref = close_before(s, left)
                back = next((d for d, l in zip(days[k + 1:], lists[k + 1:]) if s in l), None)
                stop = min(back or end, end + dt.timedelta(days=1))
                d, o, c = prices(s)
                i0, i1 = bisect.bisect_left(d, left), bisect.bisect_left(d, stop)
                exit_ = sold = price = None
                for i in range(i0, i1):
                    if c[i] >= ref * (1 + tp / 100) or c[i] <= ref * (1 - sl / 100):
                        exit_ = 'TP' if c[i] >= ref else 'SL'
                        j = i + 1 if i + 1 < len(d) and d[i + 1] <= end else i
                        sold, price = d[j], (o[j] if j > i else c[i])
                        break
                last = bisect.bisect_right(d, end) - 1
                held = shares * c[last]
                row = dict(strategy=strategy, period=p['label'], symbol=s, left=left, ref_day=ref_day, ref=ref, shares=shares,
                           at_leave=shares * ref, outcome=exit_ or ('back' if back else 'held'), sold=sold, price=price,
                           held=held, end=d[last])
                if exit_:
                    sd, so, sc = prices('SPY')
                    a, b = bisect.bisect_left(sd, sold), bisect.bisect_right(sd, end) - 1
                    row['cash'] = shares * price * (1 - COST)
                    row['spy'] = row['cash'] * (1 - COST) * sc[b] / so[a]
                    row['days'] = (sold - left).days
                out.append(row)
    return out


def money(x):
    return f'{x:,.0f}'


def pct(x):
    return f'{x * 100:+.1f}%'


FINDINGS = ['## What it shows', '',
            "1. **Almost every stock that leaves the list hits one of the two exits, within months:** 184 of 191 for the comeback, "
            "172 of 180 for the dip, a median of about 4 months after the refresh. The stop loss comes first more often (102 and 101 "
            "against 82 and 71): −10% is within a leader's normal swings.",
            "2. **Selling costs money.** Against holding to the period's end, the sales give 22% less as cash and 6 to 7% less put "
            "into SPY: −23,962 for the comeback and −24,685 for the dip over the 5 periods, about a tenth of each run's gain "
            "(201,035 and 246,934).",
            "3. **The stop loss does most of the damage** (−11.5% and −9.7% into SPY, against −3.6% and −2.4% for the take profit): a "
            "leader that drops 10% after leaving the list more often recovers than keeps falling.",
            "4. **A coin flip with a long tail against it:** about half the sales beat holding (88 of 184, 87 of 172), but the ones "
            "that lose miss leaders that went on compounding (NVDA sold at +36% in 2023, +402% held; AMD sold at −11%, +360% held; "
            "GILD −11%, +344% held). The ones that win avoid falls of 30 to 60% (ALB, NFLX, WDC, AMD in 2021), smaller in money.",
            "5. **Leaving the list doesn't make a stock a laggard:** held to the end, the comeback's stocks sold end at 322,726, "
            "against 298,765 if their sale money had gone into SPY. As the refresh tests found, the stocks a refresh drops do about "
            "as well as the ones it adds.",
            "6. **Selling helps in 4 of 10 period runs** (the comeback in 2013–18 and 2021–26, the dip in 2009–14 and 2013–18), by "
            "4,449 at most, and costs up to 13,714 in the others.", '',
            '## Caveats', '',
            "- **The sale money isn't reinvested by the strategy:** with the list refreshed, both runs spend 93 to 100% of the "
            "budget and leave signals unpaid (446 comeback, 2,936 dip), so in the app the money would buy them. SPY to the period's "
            "end stands in for that.",
            "- **One pair of exits:** +30% / −10% from the last close before the refresh, as asked; not tuned.",
            "- **Same periods, one seed, survivorship** in the early draws, as for every run here. 2021–26 ends on 2026-12-04.", '']


def main():
    args = dict(zip(sys.argv[1::2], sys.argv[2::2]))
    tp, sl = float(args.get('--tp', 30)), float(args.get('--sl', 10))
    base = args.get('--base', '6y-refresh27m')
    refresh = int(base.split('refresh')[1].rstrip('m'))
    rows = [r for s in ('comeback', 'dip') for r in events(base, s, tp, sl, refresh)]
    tag = '' if (tp, sl) == (30, 10) else f'-{tp:g}-{sl:g}'
    with open(OUT / f'sell-on-leave{tag}.csv', 'w', encoding='utf-8', newline='') as f:
        keys = ['strategy', 'period', 'symbol', 'left', 'ref_day', 'ref', 'shares', 'at_leave', 'outcome', 'sold', 'price', 'days',
                'cash', 'spy', 'held', 'end']
        w = csv.DictWriter(f, keys, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)

    md = [f'# Selling a stock that leaves the list: +{tp:g}% / −{sl:g}%', '',
          f'The comeback and the dip on the five 6-year periods (2005–10 to 2021–26, overlapping by 2 years), 60,000 a period, '
          f'the leaders drawn again every {refresh} months (`comeback-leaders-{base}.md`, `dip-leaders-{base}.md`). A stock held '
          f'when a refresh drops it from the list becomes a sell candidate, from its last close before the refresh: a close at '
          f'+{tp:g}% or more (take profit, TP) or −{sl:g}% or less (stop loss, SL) sells it at the next open, with the runs\' '
          'costs (0.2% a trade). A stock back on the list at a later refresh first is watched again and kept. Script: '
          '`research/sell_on_leave.py`; every position in `sell-on-leave' + tag + '.csv`.', '',
          'Only the stocks sold are compared: the sale money, kept as cash or put into SPY to the period\'s end, against holding '
          'them to the period\'s end (the runs\' end value, no sale). Nothing else in the run changes.', '']

    md += ['## What happened to the stocks that left the list', '',
           '| | Positions | Value when they left | TP | SL | Neither (held to the end) | Back on the list |', '|---|---|---|---|---|---|---|']
    for s in ('comeback', 'dip'):
        r = [x for x in rows if x['strategy'] == s]
        n = lambda o: sum(x['outcome'] == o for x in r)
        md.append(f"| {s.title()} | {len(r)} | {money(sum(x['at_leave'] for x in r))} | {n('TP')} | {n('SL')} | {n('held')} | {n('back')} |")
    md.append('')

    md += ['## The stocks sold: sale against holding to the end', '',
           '| | Sold | Days to the sale, median | Value when they left | Sale money | Held to the end | Sale, cash − held | '
           'Sale into SPY | Into SPY − held | Sales better than holding |', '|---|---|---|---|---|---|---|---|---|---|']
    summary = {}
    for s in ('comeback', 'dip'):
        for o in ('TP', 'SL', 'All'):
            r = [x for x in rows if x['strategy'] == s and (x['outcome'] == o or (o == 'All' and x['outcome'] in ('TP', 'SL')))]
            if not r:
                continue
            a, c, h, y = (sum(x[k] for x in r) for k in ('at_leave', 'cash', 'held', 'spy'))
            better = sum(x['spy'] > x['held'] for x in r)
            summary[s, o] = (len(r), a, c, h, y, better)
            name = f'**{s.title()}, all sold**' if o == 'All' else f'{s.title()}, {o}'
            md.append(f"| {name} | {len(r)} | {st.median(x['days'] for x in r):.0f} | {money(a)} | {money(c)} | {money(h)} | "
                      f"{money(c - h)} ({pct(c / h - 1)}) | {money(y)} | {money(y - h)} ({pct(y / h - 1)}) | {better} of {len(r)} |")
    md.append('')

    md += ['## By period, all sold, sale into SPY − held', '', '| | ' + ' | '.join(p['label'] for p in periods(length=6, step=4, count=5)) + ' |',
           '|---|' + '---|' * 5]
    for s in ('comeback', 'dip'):
        cells = []
        for p in periods(length=6, step=4, count=5):
            r = [x for x in rows if x['strategy'] == s and x['period'] == p['label'] and x['outcome'] in ('TP', 'SL')]
            cells.append(f"{money(sum(x['spy'] - x['held'] for x in r))} ({len(r)})" if r else '–')
        md.append(f'| {s.title()} | ' + ' | '.join(cells) + ' |')
    md.append('')

    md += ['## Largest differences', '', '| Strategy | Period | Stock | Left | Exit | Sold | Held to the end | Sale into SPY − held |',
           '|---|---|---|---|---|---|---|---|']
    sold = sorted((x for x in rows if x['outcome'] in ('TP', 'SL')), key=lambda x: x['spy'] - x['held'])
    for x in sold[:8] + sold[-5:]:
        md.append(f"| {x['strategy'].title()} | {x['period']} | {x['symbol']} | {x['left']} | {x['outcome']} {x['sold']} | "
                  f"{pct(x['price'] / x['ref'] - 1)} | {pct(x['held'] / x['at_leave'] - 1)} | {money(x['spy'] - x['held'])} |")
    md.append('')
    if not tag:
        md += FINDINGS
    (OUT / f'sell-on-leave{tag}.md').write_text('\n'.join(md), encoding='utf-8')
    for k, v in summary.items():
        print(k, v)
    print(f'Wrote research/out/sell-on-leave{tag}.md')


if __name__ == '__main__':
    main()
