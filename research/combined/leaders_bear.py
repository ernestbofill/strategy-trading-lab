"""The leaders list refreshed, with the bear on top: the bear's buys are paid by selling the list.

Usage: python research/combined/leaders_bear.py [--initial 3000] [--monthly 500] [--bear-trade 500] [--new-money | --signals]

Each deposit (`initial` on the period's first trading day, `monthly` on each month's first) is bought equally in the 45
leaders of the list in force, at that day's close; on each 27-month refresh the whole holding is sold and bought again
equally in the new list. The bear (5 trades a cycle on SPY, the Nasdaq and the DAX, from research/out/combined-runs/bear,
as research/combined/combined.py reads it) pays each buy by selling the list pro rata that day; a cycle is sold at the drop's old
high (combined.bear_sales) and its money is bought back equally in the list in force. 0.2% a trade on the list and on the
bear's sales, as research/combined/combined.py charges.

Against the list alone and SPY on the same deposits. IRR on the deposits and the value at the period's end; the worst year
and the largest fall time-weighted on month-start values (research/combined/combined_years.py).

--new-money: the bear is paid with new money put in that day instead, against the same deposits (the new money
included) in the list and in SPY.

--signals: no bear position; each bear buy of SPY, of the Nasdaq or of all 3 is a deposit into the list instead.

Writes research/out/leaders-bear.md (--new-money: leaders-bear-new-money.md; --signals: leaders-bear-signals.md).
"""
import argparse, bisect, json, sys
from pathlib import Path
from collections import defaultdict

sys.path.append(str(Path(__file__).resolve().parents[1]))  # research/: stl_data, after this folder
from combined import COST, OUT, REFRESH, RESEARCH, bear_cycles, bear_sales, last_close, prices, read_trades, spy_only
from combined_years import by_year, drawdown, reference, returns
from stl_data import add_months, periods, xirr


def run(p, lists, bear, a, with_bear, new_money=False, extra=None):
    """new_money: the bear is paid with new money put in that day; extra: more deposits by day, bought in the list."""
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

    extra = extra or {}
    topups = defaultdict(float)
    put_in = 0.0
    for day in sorted(set(days) | set(extra) | {d for d in buys if start <= d <= end} | {d for d in sells if start <= d <= end}):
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
        if day in extra:
            put_in += extra[day]
            buy_list(extra[day], day)
        for n, b in buys.get(day, []):
            if new_money:
                put_in += b['amount']
                topups[day] += b['amount']
                held[n] += b['shares']
                bear_flows.append((day, -b['amount']))
                continue
            need = b['amount'] / (1 - COST)  # The list sale's cost on top.
            v = value(day)
            for s in units:
                units[s] *= 1 - need / v
            sold_for_bear += need
            held[n] += b['shares']
            bear_flows.append((day, -b['amount']))
    end_bear = sum(sh * last_close(cycles[n]['symbol'], end) for n, sh in held.items())
    account = value(end) + end_bear
    return dict(deposits=deposits, topups=dict(topups), all_deposits={k: deposits.get(k, 0) + extra.get(k, 0) + topups.get(k, 0)
                for k in set(deposits) | set(extra) | set(topups)}, account=account, monthly=monthly, put_in=put_in, bear_flows=bear_flows,
                end_bear=end_bear, sold=sold_for_bear, end=end, days=[d for d, _, _ in monthly])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--initial', type=float, default=3000)
    ap.add_argument('--monthly', type=float, default=500)
    ap.add_argument('--bear-trade', type=float, default=500)
    ap.add_argument('--new-money', action='store_true', help='the bear is paid with new money, not by selling the list')
    ap.add_argument('--signals', action='store_true', help='each bear buy of one index is a deposit into the list')
    a = ap.parse_args()
    if a.signals:
        return main_signals(a)
    if a.new_money:
        return main_new_money(a)
    conf = json.loads((RESEARCH / 'settings' / 'dip-leaders-8y-refresh27m.json').read_text(encoding='utf-8'))
    draft = json.loads((RESEARCH / 'data' / conf['draft']).read_text(encoding='utf-8'))
    P = periods(length=conf['yearsAPeriod'], step=conf['periodStep'], count=conf['periodCount'])
    bear = read_trades('bear')
    for t in (t for ts in bear.values() for t in ts):
        t['shares'] *= a.bear_trade / t['amount']
        t['amount'] = a.bear_trade
    sd = prices('SPY')[0]
    md = ['# The leaders list refreshed, with the bear on top', '',
          f'From `research/combined/leaders_bear.py`: {a.initial:,.0f} at the start and {a.monthly:,.0f} a month, each deposit bought '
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


def main_new_money(a):
    """The bear paid with new money on top of the list, against the same deposits (the new money included) in the list."""
    conf = json.loads((RESEARCH / 'settings' / 'dip-leaders-8y-refresh27m.json').read_text(encoding='utf-8'))
    draft = json.loads((RESEARCH / 'data' / conf['draft']).read_text(encoding='utf-8'))
    P = periods(length=conf['yearsAPeriod'], step=conf['periodStep'], count=conf['periodCount'])
    bear = read_trades('bear')
    for t in (t for ts in bear.values() for t in ts):
        t['shares'] *= a.bear_trade / t['amount']
        t['amount'] = a.bear_trade
    sd = prices('SPY')[0]
    md = ['# The leaders list refreshed, with the bear paid by new money', '',
          f'From `research/combined/leaders_bear.py --new-money`: {a.initial:,.0f} at the start and {a.monthly:,.0f} a month into the 45 '
          f'leaders of the list in force, refreshed every 27 months; the bear (5 trades of {a.bear_trade:,.0f} a cycle on SPY, '
          'the Nasdaq and the DAX) is paid with new money put in that day, and its sale at the drop\'s old high goes into the '
          'list. Against the same deposits, the new money included, all in the list (*list*) or all in SPY. 0.2% a trade. '
          'Worst year and largest fall: time-weighted, month-start values, full years only.', '',
          '| Period | Put in | New money | List | List + bear | SPY | IRR: list | list + bear | SPY | Bear IRR | '
          'Worst year: list | list + bear | SPY | Largest fall: list | list + bear | SPY |', '|---|' + '---|' * 15]
    tot = defaultdict(float)
    for p in P:
        refresh = [add_months(p['start'], REFRESH * k) for k in range(conf['yearsAPeriod'] * 12 // REFRESH + 1)]
        lists = {sd[bisect.bisect_left(sd, r)]: {x['symbol'] for x in draft[str(r)]['leaders']} for r in refresh if r <= p['end']}
        b = run(p, lists, bear[p['label']], a, True, new_money=True)
        l = run(p, lists, bear[p['label']], a, False, extra=b['topups'])
        dep, end = b['all_deposits'], p['end']
        flows = sorted((k, -x) for k, x in dep.items())
        ends = {'list': l['account'], 'bear': b['account'], 'SPY': spy_only(dep, end)}
        irr = {n: xirr(flows + [(end, v)]) for n, v in ends.items()}
        bear_irr = xirr(b['bear_flows'] + [(end, b['end_bear'])]) if b['bear_flows'] else float('nan')
        rets = {'list': returns(l['monthly']), 'bear': returns(b['monthly']), 'SPY': reference(b['days'], ['SPY'])}
        worst, fall = {}, {}
        for n, r in rets.items():
            full = [(y, g) for y, (g, c) in by_year(r).items() if c == 12]
            worst[n] = min(full, key=lambda x: x[1])
            fall[n] = drawdown(r)[0]
        put = sum(dep.values())
        new = sum(b['topups'].values())
        for n in ends:
            tot[n] += ends[n] - put
        tot['put'] += put
        tot['new'] += new
        o = ('list', 'bear', 'SPY')
        md.append(f"| {p['label']} | {put:,.0f} | {new:,.0f} | " + ' | '.join(f'{ends[n]:,.0f}' for n in o) + ' | '
                  + ' | '.join(f'{irr[n]:+.1%}' for n in o) + f' | {bear_irr:+.1%} | '
                  + ' | '.join(f'{worst[n][1]:+.1%} ({worst[n][0]})' for n in o) + ' | '
                  + ' | '.join(f'{fall[n]:+.1%}' for n in o) + ' |')
    md += ['', f"**Profit, the 4 periods added** (on {tot['put']:,.0f} put in, {tot['new']:,.0f} of it new money for the bear): "
           f"list {tot['list']:,.0f}, list + bear {tot['bear']:,.0f}, SPY {tot['SPY']:,.0f}."]
    (OUT / 'leaders-bear-new-money.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('Wrote research/out/leaders-bear-new-money.md')


def main_signals(a):
    """Each bear buy of one index (SPY, the Nasdaq, or all 3) becomes a deposit of `bear_trade` into the list that day."""
    conf = json.loads((RESEARCH / 'settings' / 'dip-leaders-8y-refresh27m.json').read_text(encoding='utf-8'))
    draft = json.loads((RESEARCH / 'data' / conf['draft']).read_text(encoding='utf-8'))
    P = periods(length=conf['yearsAPeriod'], step=conf['periodStep'], count=conf['periodCount'])
    bear = read_trades('bear')
    sd = prices('SPY')[0]
    signals = (('SPY', {'SPY'}), ('Nasdaq', {'^IXIC'}), ('All 3', {'SPY', '^IXIC', '^GDAXI'}))
    md = ['# The bear as a signal to put more in the list', '',
          f'From `research/combined/leaders_bear.py --signals`: {a.initial:,.0f} at the start and {a.monthly:,.0f} a month into the 45 '
          'leaders of the list in force, refreshed every 27 months. Each bear buy of the index (5 a cycle) '
          f'is a deposit of {a.bear_trade:,.0f} into the list that day; nothing is bought in the index. *Gain on '
          'the extra*: profit above the list with no extra money, per 1 of extra money; *IRR of the extra*: the rate a year of that money'
          ' from its deposits to the end of the period (the account less the account with no extra money). IRR on all the deposits. Worst year: '
          'time-weighted, month-start values, full years only.', '',
          '| Period | Signal | Cycles | Extra money | Put in | Profit | Gain on the extra | IRR of the extra | IRR | Worst year | Largest fall |',
          '|---|---|---|---|---|---|---|---|---|---|---|']
    tot = defaultdict(lambda: defaultdict(float))
    for p in P:
        refresh = [add_months(p['start'], REFRESH * k) for k in range(conf['yearsAPeriod'] * 12 // REFRESH + 1)]
        lists = {sd[bisect.bisect_left(sd, r)]: {x['symbol'] for x in draft[str(r)]['leaders']} for r in refresh if r <= p['end']}
        base = run(p, lists, [], a, False)
        base_profit = base['account'] - base['put_in']
        rows = [('None', 0, base, {})]
        for name, syms in signals:
            mine = [t for t in bear[p['label']] if t['symbol'] in syms]
            extra = defaultdict(float)
            for t in mine:
                extra[t['day']] += a.bear_trade
            rows.append((name, sum(1 for t in mine if t['no'] == 1), run(p, lists, [], a, False, extra=dict(extra)), dict(extra)))
        for name, cycles, r, extra in rows:
            dep = r['all_deposits']
            flows = sorted((k, -x) for k, x in dep.items())
            irr = xirr(flows + [(p['end'], r['account'])])
            rets = returns(r['monthly'])
            full = [(y, g) for y, (g, c) in by_year(rets).items() if c == 12]
            worst = min(full, key=lambda x: x[1])
            ex = r['put_in'] - base['put_in']
            profit = r['account'] - r['put_in']
            gain = (profit - base_profit) / ex if ex else 0
            ex_irr = xirr(sorted((k, -x) for k, x in extra.items()) + [(p['end'], r['account'] - base['account'])]) if ex else 0
            t0 = tot[name].setdefault('flows', [])
            t0 += [(k, -x) for k, x in extra.items()] + ([(p['end'], r['account'] - base['account'])] if ex else [])
            t = tot[name]
            t['cycles'] += cycles; t['extra'] += ex; t['put'] += r['put_in']; t['profit'] += profit; t['gain'] += profit - base_profit
            md.append(f"| {p['label']} | {name} | {cycles} | {ex:,.0f} | {r['put_in']:,.0f} | {profit:,.0f} | "
                      + (f'{gain:.2f} | {ex_irr:+.1%}' if ex else '– | –') + f" | {irr:+.1%} | {worst[1]:+.1%} ({worst[0]}) | {drawdown(rets)[0]:+.1%} |")
    md += ['', '**The 4 periods added:**', '', '| Signal | Cycles | Extra money | Profit | Profit above no extra | Gain on the extra | IRR of the extra (pooled) |',
           '|---|---|---|---|---|---|---|']
    for name in ['None'] + [n for n, _ in signals]:
        t = tot[name]
        md.append(f"| {name} | {t['cycles']:.0f} | {t['extra']:,.0f} | {t['profit']:,.0f} | {t['gain']:,.0f} | "
                  + (f"{t['gain'] / t['extra']:.2f} | {xirr(sorted(t['flows'])):+.1%}" if t['extra'] else '– | –') + ' |')
    (OUT / 'leaders-bear-signals.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('Wrote research/out/leaders-bear-signals.md')


if __name__ == '__main__':
    main()
