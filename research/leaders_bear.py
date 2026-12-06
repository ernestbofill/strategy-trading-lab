"""The leaders list refreshed, with the bear on top: the bear's buys are paid by selling the list.

Usage: python research/leaders_bear.py [--initial 3000] [--monthly 500] [--bear-trade 500]

Each deposit (`initial` on the period's first trading day, `monthly` on each month's first) is bought equally in the 45
leaders of the list in force, at that day's close; on each 27-month refresh the whole holding is sold and bought again
equally in the new list. The bear (5 trades a cycle on SPY, the Nasdaq and the DAX, from research/out/combined-runs/bear,
as research/combined.py reads it) pays each buy by selling the list pro rata that day; a cycle is sold at the drop's old
high (combined.bear_sales) and its money is bought back equally in the list in force. 0.2% a trade on the list and on the
bear's sales, as research/combined.py charges.

Against the list alone and SPY on the same deposits. IRR on the deposits and the value at the period's end; the worst year
and the largest fall time-weighted on month-start values (research/combined_years.py).

Writes research/out/leaders-bear.md.
"""
import argparse, bisect, json
from collections import defaultdict

from bear_sell import xirr
from combined import COST, OUT, REFRESH, RESEARCH, bear_cycles, bear_sales, last_close, prices, read_trades, spy_only
from combined_years import by_year, drawdown, reference, returns
from stl_data import add_months, periods


def run(p, lists, bear, a, with_bear):
    start, end = p['start'], p['end']
    sd = prices('SPY')[0]
    days = [x for x in sd if start <= x <= end]
    deposits = {days[0]: a.initial}
    for prev, x in zip(days, days[1:]):
        if x.month != prev.month:
            deposits[x] = a.monthly
    starts = sorted(lists)
    cycles = bear_cycles(bear, start) if with_bear else []
    bear_sales(cycles, end)
    buys = defaultdict(list)
    sells = defaultdict(list)
    for n, cyc in enumerate(cycles):
        for b in cyc['buys']:
            buys[b['day']].append((n, b))
        if cyc['sale']:
            sells[cyc['sale'][0]].append(n)
    units = defaultdict(float)
    held = defaultdict(float)  # bear shares per cycle
    bear_flows, sold_for_bear, monthly = [], 0.0, []

    def value(day):
        return sum(u * last_close(s, day) for s, u in units.items())

    def buy_list(money, day):
        now = lists[starts[bisect.bisect_right(starts, day) - 1]]
        for s in now:
            units[s] += money / len(now) * (1 - COST) / last_close(s, day)

    put_in = 0.0
    for day in sorted(set(days) | {d for d in buys if start <= d <= end} | {d for d in sells if start <= d <= end}):
        for n in sells.get(day, []):
            sh = held.pop(n, 0)
            if sh:
                money = sh * cycles[n]['sale'][1] * (1 - COST)
                bear_flows.append((day, money))
                buy_list(money, day)
        if day in lists and day != starts[0] and units:
            money = value(day) * (1 - COST)
            units.clear()
            buy_list(money, day)
        if day in deposits:
            put_in += deposits[day]
            buy_list(deposits[day], day)
            monthly.append((day, value(day) + sum(sh * last_close(cycles[n]['symbol'], day) for n, sh in held.items()), put_in))
        for n, b in buys.get(day, []):
            need = b['amount'] / (1 - COST)  # The list sale's cost on top.
            v = value(day)
            for s in units:
                units[s] *= 1 - need / v
            sold_for_bear += need
            held[n] += b['shares']
            bear_flows.append((day, -b['amount']))
    end_bear = sum(sh * last_close(cycles[n]['symbol'], end) for n, sh in held.items())
    account = value(end) + end_bear
    return dict(deposits=deposits, account=account, monthly=monthly, put_in=put_in, bear_flows=bear_flows,
                end_bear=end_bear, sold=sold_for_bear, end=end, days=[d for d, _, _ in monthly])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--initial', type=float, default=3000)
    ap.add_argument('--monthly', type=float, default=500)
    ap.add_argument('--bear-trade', type=float, default=500)
    a = ap.parse_args()
    conf = json.loads((RESEARCH / 'settings' / 'dip-leaders-8y-refresh27m.json').read_text(encoding='utf-8'))
    draft = json.loads((RESEARCH / 'data' / conf['draft']).read_text(encoding='utf-8'))
    P = periods(length=conf['yearsAPeriod'], step=conf['periodStep'], count=conf['periodCount'])
    bear = read_trades('bear')
    for t in (t for ts in bear.values() for t in ts):
        t['shares'] *= a.bear_trade / t['amount']
        t['amount'] = a.bear_trade
    sd = prices('SPY')[0]
    md = ['# The leaders list refreshed, with the bear on top', '',
          f'From `research/leaders_bear.py`: {a.initial:,.0f} at the start and {a.monthly:,.0f} a month, each deposit bought '
          'equally in the 45 leaders of the list in force, sold and bought again in each new list every 27 months. *With '
          f'the bear*: 5 trades of {a.bear_trade:,.0f} a cycle on SPY, the Nasdaq and the DAX, paid by selling the list pro rata; '
          'a cycle sold at the drop\'s old high goes back into the list. 0.2% a trade. Worst year and largest fall: '
          'time-weighted, month-start values, full years only.', '',
          '| Period | Put in | List | List + bear | SPY | IRR: list | list + bear | SPY | Bear IRR | Sold from the list for the bear | '
          'Worst year: list | list + bear | SPY | Largest fall: list | list + bear | SPY |', '|---|' + '---|' * 15]
    tot = defaultdict(float)
    for p in P:
        refresh = [add_months(p['start'], REFRESH * k) for k in range(conf['yearsAPeriod'] * 12 // REFRESH + 1)]
        lists = {sd[bisect.bisect_left(sd, r)]: {x['symbol'] for x in draft[str(r)]['leaders']} for r in refresh if r <= p['end']}
        res = {n: run(p, lists, bear[p['label']], a, wb) for n, wb in (('list', False), ('bear', True))}
        dep = res['list']['deposits']
        end = p['end']
        flows = sorted((k, -x) for k, x in dep.items())
        spy_end = spy_only(dep, end)
        ends = {'list': res['list']['account'], 'bear': res['bear']['account'], 'SPY': spy_end}
        irr = {n: xirr(flows + [(end, v)]) for n, v in ends.items()}
        b = res['bear']
        bear_irr = xirr(b['bear_flows'] + [(end, b['end_bear'])]) if b['bear_flows'] else float('nan')
        rets = {'list': returns(res['list']['monthly']), 'bear': returns(b['monthly']), 'SPY': reference(b['days'], ['SPY'])}
        worst, fall = {}, {}
        for n, r in rets.items():
            full = [(y, g) for y, (g, c) in by_year(r).items() if c == 12]
            worst[n] = min(full, key=lambda x: x[1])
            fall[n] = drawdown(r)[0]
        put = sum(dep.values())
        for n in ends:
            tot[n] += ends[n] - put
        tot['put'] += put
        o = ('list', 'bear', 'SPY')
        md.append(f"| {p['label']} | {put:,.0f} | " + ' | '.join(f'{ends[n]:,.0f}' for n in o) + ' | '
                  + ' | '.join(f'{irr[n]:+.1%}' for n in o) + f' | {bear_irr:+.1%} | {b["sold"]:,.0f} | '
                  + ' | '.join(f'{worst[n][1]:+.1%} ({worst[n][0]})' for n in o) + ' | '
                  + ' | '.join(f'{fall[n]:+.1%}' for n in o) + ' |')
    md += ['', f"**Profit, the 4 periods added** (on {tot['put']:,.0f} put in): list {tot['list']:,.0f}, list + bear "
           f"{tot['bear']:,.0f}, SPY {tot['SPY']:,.0f}."]
    (OUT / 'leaders-bear.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('Wrote research/out/leaders-bear.md')


if __name__ == '__main__':
    main()
