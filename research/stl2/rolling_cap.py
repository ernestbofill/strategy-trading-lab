"""Comeback's rolling cap (Ernest, 2026-12-16): besides the 70% limit on Comeback's share, its buys in any trailing
window (4, 6 or 9 months) are capped at a share of that limit (33%, 50% or 67% of 70%) of invested amounts + cash.
The idea: the first weeks of a crash no longer fill the whole 70%, so a second wave (2009) still finds room.

    python research/stl2/fetch.py        # first: prices (cached)
    python research/stl2/rolling_cap.py  # writes research/stl2/rolling-cap.md

The trade is the settled one (brief 2026-12-15): 2% of invested amounts + cash, 300 to 5,000, no buy at a 70% share,
Trend sold first when cash is short, then an extra deposit. Yahoo prices: Comeback's 2008-09 is flattered (see README).
"""
import argparse, datetime as dt
import combined as cb
import stl_data as sd

D = dt.date
LIMIT = 70.0
MONTHS = {4: 122, 6: 183, 9: 274}
SHARES = [33, 50, 67]


def variants(start):
    A = lambda **k: argparse.Namespace(**{**dict(start=start, initial=5000.0, monthly=600.0, reserve=1000.0, rate=3.0,
                                                trade=300.0, flat=(2.0, LIMIT, 5000.0), cap=100.0, short='sell+add',
                                                trend=True, comeback=True), **k})
    out = [('Now: 70% limit, no rolling cap', A())]
    for m, days in MONTHS.items():
        for s in SHARES:
            out.append((f'{m} months, {s}% of the limit', A(roll=(days, s * LIMIT / 100))))
    out.append(('6 months, 50%, no 70% limit', A(flat=(2.0, 100.0, 5000.0), roll=(183, 35.0))))
    out.append(('No cap, 2% (300-1,000)', A(flat=(2.0, 100.0, 1000.0))))  # Ernest 2026-12-16: no cap, alerts at 30/50/70%
    out.append(('No cap, 2% (300-5,000)', A(flat=(2.0, 100.0, 5000.0))))
    out.append(('Trend alone', A(comeback=False)))
    return out


def lot_years(acc, mk):
    """Comeback's lots by buy year: count and average return (closed at sale, open at the last close)."""
    by = {}
    for l in acc.closed:
        by.setdefault(l['day'].year, []).append(l['proceeds'] / l['cost'] - 1)
    for l in acc.lots:
        by.setdefault(l['day'].year, []).append(acc.lot_value(l, acc.end) / l['cost'] - 1)
    return by


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--starts', default='2007-01-01,2010-01-01')
    ap.add_argument('--sweep-from', type=int, default=2006)
    ap.add_argument('--sweep-to', type=int, default=2022)
    a = ap.parse_args()
    starts = [D.fromisoformat(s) for s in a.starts.split(',')]
    mk = cb.Market(min(starts + [D(a.sweep_from, 1, 1)]))
    lines = ['# Comeback with a rolling cap', '',
             f'Made by `research/stl2/rolling_cap.py` (Yahoo prices to {mk.days[-1]}). Each run: 2% of invested amounts + cash '
             'a trade (300 to 5,000), no buy at a 70% share, Trend sold first when cash is short, then an extra deposit. '
             'The rolling cap: Comeback\'s buys in the last 4, 6 or 9 months at most 33%, 50% or 67% of the 70% limit '
             '(23%, 35% or 47% of invested amounts + cash). Before tax.', '']
    for start in starts:
        rows, extra = [], []
        for name, args in variants(start):
            acc = cb.Account(mk, args).run()
            r = cb.summarize(name, acc, mk)
            r['lots'] = lot_years(acc, mk)
            rows.append(r)
            print(f"{start} {name}: IRR {r['irr']:.1%}", flush=True)
        lines += [f'## From {start}', '',
                  sd.md_table(['Run', 'IRR', 'Value', 'Extra deposits', 'Sold from Trend', 'Largest fall', '2008', 'Buys',
                               'Dropped at 70% / by rolling cap', 'Comeback IRR (SPY same days)'],
                              [[r['run'], cb.pct(r['irr']), cb.money(r['value']), cb.money(r.get('extra deposits $', 0)),
                                cb.money(r.get('sold for cash $', 0)), cb.pct(r['max_dd']), cb.pct(r['years'].get(2008, 0)),
                                int(r.get('comeback buys', 0)),
                                f"{int(r.get('capped (dropped)', 0))} / {int(r.get('rolling capped (dropped)', 0))}",
                                f"{cb.pct(r['cb_irr'])} ({cb.pct(r['cb_spy_irr'])})" if 'cb_irr' in r else '']
                               for r in rows]), '']
        years = [y for y in range(2007, 2027) if any(r.get(f'buys {y}') for r in rows)]
        lines += ['### Buys by year, and their average return', '',
                  'Each cell: buys / average return of those lots (sold, or at the last price if still open).', '',
                  sd.md_table(['Run'] + [str(y) for y in years],
                              [[r['run']] + [f"{int(r.get(f'buys {y}', 0))} / "
                                             f"{cb.pct(sum(r['lots'].get(y, [0])) / max(1, len(r['lots'].get(y, []))))}"
                                             for y in years] for r in rows if 'cb_irr' in r]), '']
    sweep = []
    picks = ['Now: 70% limit, no rolling cap', 'No cap, 2% (300-1,000)', 'No cap, 2% (300-5,000)',
             '6 months, 50% of the limit', '6 months, 33% of the limit', 'Trend alone']
    for y in range(a.sweep_from, a.sweep_to + 1):
        vs = dict(variants(D(y, 1, 1)))
        rs = [cb.summarize(n, cb.Account(mk, vs[n]).run(), mk) for n in picks]
        sweep.append([y] + [f"{cb.pct(r['irr'])} / {cb.pct(r['max_dd'])}" for r in rs])
        print(f'start {y} done', flush=True)
    lines += ['## Start year', '', 'Each start runs to the last price. Each cell: IRR / largest fall.', '',
              sd.md_table(['Start'] + picks, sweep), '']
    (cb.HERE / 'rolling-cap.md').write_text('\n'.join(lines), encoding='utf-8')


if __name__ == '__main__':
    main()
