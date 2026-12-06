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
month-start values (research/combined_years.py). 4 periods of 8 years, 4 years apart (--length, --step, --count; a
period outside the 8-year bear runs takes their Nasdaq buys that fall in it).

Writes research/out/list-sell.md and list-sell.csv.
"""
import argparse, bisect, csv, json, statistics
from collections import defaultdict

from bear_sell import xirr
from combined import COST, OUT, RESEARCH, last_close, prices, read_trades, spy_only
from combined_years import by_year, drawdown, reference, returns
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
    st = dict(cash=0.0, turn=0, trades=0, fees=0.0)  # --min-trade: money waiting for a trade, the next stock's turn
    taxed = getattr(a, 'tax', False)  # Spanish tax on the gains sold (spain_tax), paid in full on 1 July of the next year
    basis = defaultdict(float)  # money paid for each held stock, fees included
    gains = defaultdict(float)  # gains less losses sold, by year
    tx = dict(year=start.year, carry=[], owed=0.0, due=None, paid={}, by_year={})  # paid: day -> tax, money from outside

    def now(day):
        return lists[starts[bisect.bisect_right(starts, day) - 1]]

    def buy(money, day):
        lst = now(day)
        if not a.min_trade:  # Split equally over the list, a percentage cost.
            for s in lst:
                units[s] += money / len(lst) * (1 - COST) / last_close(s, day)
                basis[s] += money / len(lst)
            return
        # Trades of at least `min_trade`, to the list's stocks in turn (alphabetical, continuing across draws).
        st['cash'] += money
        k = min(int(st['cash'] // a.min_trade), len(lst))
        if not k:
            return
        size, order = st['cash'] / k, sorted(lst)
        for _ in range(k):
            s = order[st['turn'] % len(order)]
            st['turn'] += 1
            units[s] += (size - a.fee) * (1 - a.spread / 100) / last_close(s, day)
            basis[s] += size
            st['trades'] += 1
            st['fees'] += a.fee + size * a.spread / 100
        st['cash'] = 0.0

    def sell(s, day):
        v = units.pop(s) * last_close(s, day)
        if not a.min_trade:
            money = v * (1 - COST)
        else:
            st['trades'] += 1
            st['fees'] += a.fee + v * a.spread / 100
            money = v * (1 - a.spread / 100) - a.fee
        gains[day.year] += money - basis.pop(s, 0.0)
        return money

    def value(day):
        return sum(u * last_close(s, day) for s, u in units.items()) + st['cash']

    def close_year(y):
        """The year's tax: its net gain less losses carried from the 4 years before; a net loss is carried."""
        net = gains.get(y, 0.0)
        if net < 0:
            tx['carry'].append([y, -net])
            tx['by_year'][y] = 0.0
            return 0.0
        for c in tx['carry']:
            if y - c[0] <= 4 and net > 0:
                use = min(net, c[1])
                net -= use
                c[1] -= use
        tx['by_year'][y] = spain_tax(net)
        return tx['by_year'][y]

    for day in sorted(set(days) | set(extra)):
        while taxed and day.year > tx['year']:  # A new year: the last one's tax is due from 1 July.
            tx['owed'] += close_year(tx['year'])
            tx['year'] += 1
            tx['due'] = type(day)(tx['year'], 7, 1)
        if day in lists and day != starts[0]:
            if rebalance:
                sold += sum(1 for s in units if s not in lists[day])
                money = sum(sell(s, day) for s in list(units))
                buy(money, day)
            elif after is not None:
                for s in list(units):
                    if s in lists[day]:
                        pending.pop(s, None)
                    elif s not in pending:
                        pending[s] = add_months(day, after)
        for s, when in list(pending.items()):
            if when <= day:
                money = sell(s, day)
                del pending[s]
                sold += 1
                buy(money, day)
        if day in deposits:
            put_in += deposits[day]
            if taxed and tx['owed'] and day >= tx['due']:  # Paid from outside money, so the deposits stay invested.
                tx['paid'][day] = tx['owed']
                tx['owed'] = 0.0
            buy(deposits[day], day)
            monthly.append((day, value(day), put_in))
        if day in extra:
            put_in += extra[day]
            buy(extra[day], day)
    dep = dict(deposits)
    for k, v in extra.items():
        dep[k] = dep.get(k, 0) + v
    last = days[-1]
    if monthly[-1][0] != last:  # The period's last day closes its last month, so its last year counts in full.
        monthly.append((last, value(last), put_in))
    out = dict(account=value(end), put_in=put_in, monthly=monthly, deposits=dep, sold=sold, held=len(units),
               trades=st['trades'], fees=st['fees'])
    if taxed:
        # Held: last year's tax not yet due plus this year's on the gains sold so far. Sold: everything on the last day,
        # this year's gains sold plus every gain still held, in one year's tax.
        carry = [c[:] for c in tx['carry']]
        held = tx['owed'] + close_year(tx['year'])
        tx['carry'] = carry
        unrealized = sum(u * last_close(s, end) * (1 - a.spread / 100) - a.fee - basis[s] for s, u in units.items())
        gains[tx['year']] += unrealized
        final = close_year(tx['year'])
        out.update(tax_paid=tx['paid'], tax_held=held, tax_by_year=dict(tx['by_year']),
                   after_tax=out['account'] - tx['owed'] - final, final_tax=final, unrealized=unrealized)
    return out


def spain_tax(base):
    """Spain's savings-income tax (state + region, common territory, 2025–2026): 19% to 6,000, 21% to 50,000, 23% to
    200,000, 27% to 300,000, 30% above. Euros and dollars taken as equal."""
    tax, low = 0.0, 0.0
    for top, rate in ((6000, .19), (50000, .21), (200000, .23), (300000, .27), (float('inf'), .30)):
        if base > low:
            tax += (min(base, top) - low) * rate
        low = top
    return tax


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--initial', type=float, default=3000)
    ap.add_argument('--monthly', type=float, default=500)
    ap.add_argument('--extra', type=float, default=500, help='the extra money a Nasdaq bear buy puts in (0: none)')
    ap.add_argument('--refresh', default='27')
    ap.add_argument('--after', default='12,15,18,21,24,28')
    ap.add_argument('--min-trade', type=float, default=0, help='trades of at least this, to the stocks in turn (0: equal split)')
    ap.add_argument('--fee', type=float, default=1, help='with --min-trade: fixed fee a buy or sale')
    ap.add_argument('--spread', type=float, default=0.05, help='with --min-trade: %% lost to the spread a buy or sale')
    ap.add_argument('--length', type=int, default=8, help='period length in years (draft-<length>y-refresh<N>m.json)')
    ap.add_argument('--exclude', default='', help='leave out the stocks of these groups (comma-separated, e.g. Semiconductors)')
    ap.add_argument('--exclude-industry', default='', help='and of every Yahoo industry containing this text (e.g. Semiconductor)')
    ap.add_argument('--step', type=int, default=4)
    ap.add_argument('--count', type=int, default=4)
    a = ap.parse_args()
    P = periods(length=a.length, step=a.step, count=a.count)
    bear = read_trades('bear')
    nasdaq = sorted({t['day'] for ts in bear.values() for t in ts if t['symbol'] == '^IXIC'})  # for periods not in the bear runs
    sd = prices('SPY')[0]
    variants = [(f'after {n}', int(n), False) for n in a.after.split(',')] + [('never', None, False), ('rebalance', None, True)]
    rows = []
    for refresh in (int(r) for r in a.refresh.split(',')):
        draft = json.loads((RESEARCH / 'data' / f'draft-{a.length}y-refresh{refresh}m.json').read_text(encoding='utf-8'))
        industry = {r['symbol']: r['industry'] for r in csv.DictReader(open(
            OUT / f'leaders-draft-{a.length}y-refresh{refresh}m.csv', encoding='utf-8', newline=''))}
        groups = set(filter(None, a.exclude.split(',')))

        def keep(x):
            return x['group'] not in groups and not (a.exclude_industry and a.exclude_industry in industry.get(x['symbol'], ''))
        for p in P:
            keys = [add_months(p['start'], refresh * k) for k in range(a.length * 12 // refresh + 1)]
            lists = {sd[bisect.bisect_left(sd, r)]: {x['symbol'] for x in draft[str(r)]['leaders'] if keep(x)} for r in keys if r <= p['end']}
            extra = defaultdict(float)
            if p['label'] in bear:
                signal_days = [t['day'] for t in bear[p['label']] if t['symbol'] == '^IXIC']
            else:  # The 8-year bear runs' Nasdaq buys that fall in the period.
                signal_days = [d for d in nasdaq if p['start'] <= d <= p['end']]
            for d in signal_days if a.extra else []:
                extra[d] += a.extra
            for name, after, reb in variants:
                r = run(p, lists, dict(extra), a, after, reb)
                flows = sorted((k, -x) for k, x in r['deposits'].items())
                rets = returns(r['monthly'])
                full = [(y, g) for y, (g, c) in by_year(rets).items() if c == 12]
                worst = min(full, key=lambda x: x[1])
                spy_irr = xirr(flows + [(p['end'], spy_only(r['deposits'], p['end']))])
                spy_full = [g for _, (g, c) in by_year(reference([d for d, _, _ in r['monthly']], ['SPY'])).items() if c == 12]
                rows.append(dict(refresh=refresh, sell=name, period=p['label'], put_in=round(r['put_in']),
                                 spy_irr=round(spy_irr, 4), spy_worst=round(min(spy_full), 4),
                                 account=round(r['account']), profit=round(r['account'] - r['put_in']),
                                 irr=round(xirr(flows + [(p['end'], r['account'])]), 4), worst=round(worst[1], 4),
                                 worst_year=worst[0], fall=round(drawdown(rets)[0], 4), sold=r['sold'], held=r['held'],
                                 trades=r['trades'], fees=round(r['fees'])))
    out = ('list-sell' + ('' if a.length == 8 else f'-{a.length}y') + (f'-min{a.min_trade:g}-fee{a.fee:g}' if a.min_trade else '')
           + ''.join('-no-' + g.lower().replace(' ', '-') for g in sorted(groups)) + (f'-no-{a.exclude_industry.lower()}' if a.exclude_industry else '')
           + ('' if a.extra else '-no-bear'))
    with open(OUT / f'{out}.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    md = ['# The leaders list as the account: selling and refreshing', '',
          f'From `research/list_sell.py`: {a.initial:,.0f} at the start and {a.monthly:,.0f} a month, plus {a.extra:,.0f} on each '
          'Nasdaq bear buy, each bought equally in the 45 leaders of the list in force; never rebalanced. *After N*: a stock '
          'off the list at a refresh is sold N months later unless a later refresh puts it back; *never*: held to the end; '
          '*rebalance*: everything sold and bought again equally at each refresh. A sale\'s money goes into the list in force. '
          + (f'Trades of at least {a.min_trade:,.0f}, each to the next stock of the list in turn (alphabetical), at {a.fee:g} a '
             f'buy or sale plus {a.spread:g}% for the spread. ' if a.min_trade else '0.2% a trade. ') + f' {len(P)} periods of {a.length} years, {a.step} apart. Profit and sales: the periods added; IRR: their '
          'average; worst year and largest fall: the worst of the periods, time-weighted on month-start values.', '',
          '| Refresh (months) | Sell | Profit | IRR (average) | IRR by period | Worst year | Largest fall | Sales | Held at the end (average) |',
          '|---|---|---|---|---|---|---|---|---|']
    for refresh in dict.fromkeys(r['refresh'] for r in rows):
        for name, _, _ in variants:
            rs = [r for r in rows if r['refresh'] == refresh and r['sell'] == name]
            md.append(f"| {refresh} | {name} | {sum(r['profit'] for r in rs):,} | {statistics.mean(r['irr'] for r in rs):.2%} | "
                      + ' / '.join(f"{r['irr']:.1%}" for r in rs) + f" | {min(r['worst'] for r in rs):+.1%} | "
                      f"{min(r['fall'] for r in rs):+.1%} | {sum(r['sold'] for r in rs)} | {statistics.mean(r['held'] for r in rs):.0f} |")
    md += ['', '**By period** (worst full year time-weighted):', '',
           '| Refresh | Sell | Period | Put in | Profit | IRR | SPY, same deposits | Worst year | SPY | Trades | Costs |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        md.append(f"| {r['refresh']} | {r['sell']} | {r['period']} | {r['put_in']:,} | {r['profit']:,} | {r['irr']:.1%} | "
                  f"{r['spy_irr']:.1%} | {r['worst']:+.1%} ({r['worst_year']}) | {r['spy_worst']:+.1%} | {r['trades']:,} | {r['fees']:,} |")
    (OUT / f'{out}.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print(f'Wrote research/out/{out}.md')


if __name__ == '__main__':
    main()
