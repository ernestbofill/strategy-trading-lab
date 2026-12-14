"""The shared-budget plan against putting the same deposits in the leaders list.

Usage: python research/combined/combined_leaders.py [combined.py's options for the plan]

Runs research/combined/combined.py's shared budget with the options given (default: the STL2 plan, research/STL2.md) and takes its
deposits, the new money for the bear included. The same deposits go into the leaders list in two ways:

- **Held:** each deposit is split equally over the 45 stocks of the list in force that day (the 27-month refreshes) and
  bought at that day's close; nothing is sold.
- **Refreshed:** the same, and on each refresh the whole holding is sold and bought again equally in the new list.

Both pay 0.2% a trade, as the strategies do. IRR on the deposits and the value at the period's end; the worst year and the
largest fall are time-weighted on month-start values, as research/combined/combined_years.py does for the plan and SPY.

Writes research/out/combined-leaders.md.
"""
import bisect, sys
from pathlib import Path
from collections import defaultdict

sys.path.append(str(Path(__file__).resolve().parents[1]))  # research/: stl_data, after this folder
import combined
from stl_data import xirr
from combined import COST, OUT, last_close
from combined_years import by_year, drawdown, monthly, reference, returns

PLAN = ('--initial 3000 --bear-trade 500 --cap-comeback 60 --index-max 100 --index-min 10 --index-funds SPY --bear-topup '
        '--priority').split()


def run_plan(argv):
    cap = {}
    combined.write = lambda a, P, rows, refused, results, trades: cap.update(P=P, results=results, lists=LISTS)
    sys.argv = ['combined.py'] + argv
    combined.main()
    return cap


LISTS = {}
_simulate = combined.simulate


def simulate(p, trades, lists, refresh_days, a, shared, trend=None):
    LISTS[p['label']] = lists  # Keep each period's lists for the comparison.
    return _simulate(p, trades, lists, refresh_days, a, shared, trend)


combined.simulate = simulate


def leaders(deposits, lists, days, end, refreshed):
    """The value on each of `days` (and the end) of the deposits bought equally in the list in force, held or refreshed."""
    starts = sorted(lists)
    units = defaultdict(float)
    values, k = {}, 0
    events = sorted(set(deposits) | (set(starts) if refreshed else set()) | set(days) | {end})
    for day in events:
        if refreshed and day in lists and day != starts[0] and units:
            money = sum(u * last_close(s, day) for s, u in units.items()) * (1 - COST)
            units.clear()
            for s in lists[day]:
                units[s] += money / len(lists[day]) * (1 - COST) / last_close(s, day)
        if day in deposits:
            now = lists[starts[bisect.bisect_right(starts, day) - 1]]
            for s in now:
                units[s] += deposits[day] / len(now) * (1 - COST) / last_close(s, day)
        values[day] = sum(u * last_close(s, day) for s, u in units.items())
    return values


def main():
    argv = sys.argv[1:] or PLAN
    cap = run_plan(argv)
    md = ['# The plan against the same deposits in the leaders list', '',
          'From `research/combined/combined_leaders.py`: `research/combined/combined.py ' + ' '.join(argv) + '` (the shared budget, idle money '
          'in SPY) against its deposits, the new money for the bear included, put in the 45 leaders of the list in force '
          '(*held*: bought equally and never sold; *refreshed*: sold and bought again equally in each new list). 0.2% a '
          'trade on the lists, none on SPY. Worst year and largest fall: time-weighted, month-start values; only full years.',
          '', '| Period | Put in | Plan | SPY | List held | List refreshed | IRR: plan | SPY | held | refreshed | '
          'Worst year: plan | SPY | held | refreshed | Largest fall: plan | SPY | held | refreshed |',
          '|---|' + '---|' * 17]
    totals = defaultdict(float)
    for p in cap['P']:
        res = cap['results'][p['label'], 'shared']
        dep, end = res['deposits'], res['end']
        mon = [(m['day'], sum(m[k] for k in ('index', 'cash', 'dip_value', 'comeback_value', 'bear_value')), m['put_in'])
               for m in res['monthly']]
        days = [d for d, _, _ in mon]
        cols = {'plan': (mon, res['account'])}
        cols['SPY'] = None
        for name, refreshed in (('held', False), ('refreshed', True)):
            v = leaders(dep, cap['lists'][p['label']], days, end, refreshed)
            put = 0.0
            rows = []
            for d in days:
                put = sum(x for k, x in dep.items() if k <= d)
                rows.append((d, v[d], put))
            cols[name] = (rows, v[end])
        spy_end = combined.spy_only(dep, end)
        put_in = sum(dep.values())
        flows = sorted((k, -x) for k, x in dep.items())
        irr = {n: xirr(flows + [(end, c[1])]) for n, c in cols.items() if c}
        irr['SPY'] = xirr(flows + [(end, spy_end)])
        rets = {n: returns(c[0]) for n, c in cols.items() if c}
        rets['SPY'] = reference(days, ['SPY'])
        worst, fall = {}, {}
        for n, r in rets.items():
            full = [(y, g) for y, (g, cnt) in by_year(r).items() if cnt == 12]
            worst[n] = min(full, key=lambda x: x[1])
            fall[n] = drawdown(r)[0]
        order = ('plan', 'SPY', 'held', 'refreshed')
        ends = {'plan': res['account'], 'SPY': spy_end, 'held': cols['held'][1], 'refreshed': cols['refreshed'][1]}
        for n in order:
            totals[n] += ends[n] - put_in
        totals['put'] += put_in
        md.append(f"| {p['label']} | {put_in:,.0f} | " + ' | '.join(f'{ends[n]:,.0f}' for n in order) + ' | '
                  + ' | '.join(f'{irr[n]:+.1%}' for n in order) + ' | '
                  + ' | '.join(f'{worst[n][1]:+.1%} ({worst[n][0]})' for n in order) + ' | '
                  + ' | '.join(f'{fall[n]:+.1%}' for n in order) + ' |')
    md += ['', f"**Profit, the 4 periods added** (on {totals['put']:,.0f} put in): plan {totals['plan']:,.0f}, SPY "
           f"{totals['SPY']:,.0f}, list held {totals['held']:,.0f}, list refreshed {totals['refreshed']:,.0f}."]
    (OUT / 'combined-leaders.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('Wrote research/out/combined-leaders.md')


if __name__ == '__main__':
    main()
