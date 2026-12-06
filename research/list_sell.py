"""The leaders list as the account: when to sell a stock that left the list, and how often to draw the list again.

Usage: python research/list_sell.py [--initial 3000] [--monthly 500] [--extra 500] [--refresh 27,15,...] [--after 12,15,...]

Each deposit (`initial` on the period's first trading day, `monthly` on each month's first) and each Nasdaq bear buy (an
extra `extra` that day, up to 5 a cycle, from research/out/combined-runs/bear) is bought equally in the 45 leaders of the
list in force, at that day's close. Stocks are never rebalanced. On each refresh (the list drawn again every `refresh`
months, data/draft-8y-refresh<N>m.json from research/leaders_draft.py), a held stock off the new list is sold `after`
months later at that day's close, unless a later refresh puts it back on the list first; its money is bought equally in the
list in force. Variants:

- *after N*: as above;
- *never*: nothing is sold (a stock off the list is held to the period's end);
- *rebalance*: on each refresh everything is sold and bought again equally in the new list.

0.2% a trade. IRR on all the deposits and the value at the period's end; worst year and largest fall time-weighted on
month-start values (research/combined_years.py). 4 periods of 8 years, 4 years apart.

Writes research/out/list-sell.md and list-sell.csv.
"""
import argparse, bisect, csv, json, statistics
from collections import defaultdict

from bear_sell import xirr
from combined import COST, OUT, RESEARCH, last_close, prices, read_trades
from combined_years import by_year, drawdown, returns
from stl_data import add_months, periods


def run(p, lists, extra, a, after, rebalance=False):
    start, end = p['start'], p['end']
    sd = prices('SPY')[0]
    days = [x for x in sd if start <= x <= end]
    deposits = {days[0]: a.initial}
    for prev, x in zip(days, days[1:]):
        if x.month != prev.month:
            deposits[x] = a.monthly
    starts = sorted(lists)
    units = defaultdict(float)
    pending = {}  # symbol -> sale day
    monthly, sold, put_in = [], 0, 0.0

    def now(day):
        return lists[starts[bisect.bisect_right(starts, day) - 1]]

    def buy(money, day):
        lst = now(day)
        for s in lst:
            units[s] += money / len(lst) * (1 - COST) / last_close(s, day)

    def value(day):
        return sum(u * last_close(s, day) for s, u in units.items())

    for day in sorted(set(days) | set(extra)):
        if day in lists and day != starts[0]:
            if rebalance:
                money = value(day) * (1 - COST)
                sold += sum(1 for s in units if s not in lists[day])
                units.clear()
                buy(money, day)
            elif after is not None:
                for s in list(units):
                    if s in lists[day]:
                        pending.pop(s, None)
                    elif s not in pending:
                        pending[s] = add_months(day, after)
        for s, when in list(pending.items()):
            if when <= day:
                money = units.pop(s) * last_close(s, day) * (1 - COST)
                del pending[s]
                sold += 1
                buy(money, day)
        if day in deposits:
            put_in += deposits[day]
            buy(deposits[day], day)
            monthly.append((day, value(day), put_in))
        if day in extra:
            put_in += extra[day]
            buy(extra[day], day)
    dep = dict(deposits)
    for k, v in extra.items():
        dep[k] = dep.get(k, 0) + v
    return dict(account=value(end), put_in=put_in, monthly=monthly, deposits=dep, sold=sold, held=len(units))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--initial', type=float, default=3000)
    ap.add_argument('--monthly', type=float, default=500)
    ap.add_argument('--extra', type=float, default=500, help='the extra money a Nasdaq bear buy puts in (0: none)')
    ap.add_argument('--refresh', default='27')
    ap.add_argument('--after', default='12,15,18,21,24,28')
    a = ap.parse_args()
    P = periods(length=8, step=4, count=4)
    bear = read_trades('bear')
    sd = prices('SPY')[0]
    variants = [(f'after {n}', int(n), False) for n in a.after.split(',')] + [('never', None, False), ('rebalance', None, True)]
    rows = []
    for refresh in (int(r) for r in a.refresh.split(',')):
        draft = json.loads((RESEARCH / 'data' / f'draft-8y-refresh{refresh}m.json').read_text(encoding='utf-8'))
        for p in P:
            keys = [add_months(p['start'], refresh * k) for k in range(8 * 12 // refresh + 1)]
            lists = {sd[bisect.bisect_left(sd, r)]: {x['symbol'] for x in draft[str(r)]['leaders']} for r in keys if r <= p['end']}
            extra = defaultdict(float)
            for t in bear[p['label']] if a.extra else []:
                if t['symbol'] == '^IXIC':
                    extra[t['day']] += a.extra
            for name, after, reb in variants:
                r = run(p, lists, dict(extra), a, after, reb)
                flows = sorted((k, -x) for k, x in r['deposits'].items())
                rets = returns(r['monthly'])
                full = [(y, g) for y, (g, c) in by_year(rets).items() if c == 12]
                worst = min(full, key=lambda x: x[1])
                rows.append(dict(refresh=refresh, sell=name, period=p['label'], put_in=round(r['put_in']),
                                 account=round(r['account']), profit=round(r['account'] - r['put_in']),
                                 irr=round(xirr(flows + [(p['end'], r['account'])]), 4), worst=round(worst[1], 4),
                                 worst_year=worst[0], fall=round(drawdown(rets)[0], 4), sold=r['sold'], held=r['held']))
    with open(OUT / 'list-sell.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    md = ['# The leaders list as the account: selling and refreshing', '',
          f'From `research/list_sell.py`: {a.initial:,.0f} at the start and {a.monthly:,.0f} a month, plus {a.extra:,.0f} on each '
          'Nasdaq bear buy, each bought equally in the 45 leaders of the list in force; never rebalanced. *After N*: a stock '
          'off the list at a refresh is sold N months later unless a later refresh puts it back; *never*: held to the end; '
          '*rebalance*: everything sold and bought again equally at each refresh. A sale\'s money goes into the list in force. '
          '0.2% a trade. Profit and sales: the 4 periods added; IRR: their average; worst year and largest fall: the worst of '
          'the 4 periods (2008), time-weighted on month-start values.', '',
          '| Refresh (months) | Sell | Profit | IRR (average) | IRR by period | Worst year | Largest fall | Sales | Held at the end (average) |',
          '|---|---|---|---|---|---|---|---|---|']
    for refresh in dict.fromkeys(r['refresh'] for r in rows):
        for name, _, _ in variants:
            rs = [r for r in rows if r['refresh'] == refresh and r['sell'] == name]
            md.append(f"| {refresh} | {name} | {sum(r['profit'] for r in rs):,} | {statistics.mean(r['irr'] for r in rs):.2%} | "
                      + ' / '.join(f"{r['irr']:.1%}" for r in rs) + f" | {min(r['worst'] for r in rs):+.1%} | "
                      f"{min(r['fall'] for r in rs):+.1%} | {sum(r['sold'] for r in rs)} | {statistics.mean(r['held'] for r in rs):.0f} |")
    (OUT / 'list-sell.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('Wrote research/out/list-sell.md')


if __name__ == '__main__':
    main()
