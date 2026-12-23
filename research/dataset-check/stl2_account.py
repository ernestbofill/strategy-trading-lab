"""STL2's account (stl2/combined.py) on yahoo-dataset and on market-data: the same rules, starts and last day. Yahoo has no
prices for about a third of the 2007-08 members; this shows what they change.

    python -m pip install duckdb
    python research/dataset-check/stl2_account.py     # writes stl2.md

Sectors, for the 30% cap, are Yahoo's. sectors.csv here gives the delisted stocks that signal, which Yahoo doesn't list.
"""
from __future__ import annotations

import csv
import statistics
import types
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

from compare import HERE, MarketData, sd
import combined as cb

PICKS = {'Trend + Comeback, 70% cap': 'Plan: cap 70%, sell Trend when short', '30% cap': 'Cap 30%',
         'Flat 2% (300–5,000), none at 70%': 'Flat 2% (300-5,000), none at 70%, sell Trend then extra deposit when short',
         'Trend alone': 'Trend alone (Comeback off)'}
CODES = {'^GDAXI': 'GDAXI.INDX', 'EURUSD=X': 'EURUSD.FOREX'}
STARTS = [sd.D(y, 1, 1) for y in (2007, 2010, 2015, 2020)]


def last_day():
    """The day before yahoo-dataset's last: that one was downloaded mid-session, so its prices aren't closes."""
    return sd.chart('SPY')[0][-2]['date']


def use_yahoo(last):
    def load(s):
        bars = [b for b in sd.chart(s)[0] if b['date'] <= last]
        return cb.Series(bars) if bars else None
    cb.load = load


def use_market_data(last):
    """Points combined.py's members, prices and sectors at market-data."""
    db = MarketData().db
    spans, tickers = defaultdict(list), {}
    for i, t, s, e in db.execute("""select id, ticker, start, "end" from membership where "index" = 'sp500' and id is not null
                                    and coalesce("end", date '2100-01-01') > date '2006-01-01'""").fetchall():
        spans[i].append((t, s, e))
        tickers.setdefault(i, (t, max(s, sd.D(2006, 1, 1))))
    bars = defaultdict(list)
    for i, d, o, c, v in db.execute('select id, date, open, close, volume from adjusted where list_contains(?, id) and date >= ? and '
                                    'date <= ? order by id, date', [[*spans, 'SPY', 'QQQ', *CODES.values()], sd.SINCE, last]).fetchall():
        bars[i].append(dict(date=d, open=o, adj=c, volume=v))
    for b in bars.values():
        if (last - b[-1]['date']).days > 10:  # delisted: combined.py sells the lot at the last bar's open
            b[-1]['open'] = b[-1]['adj']
    with open(HERE / 'sectors.csv', newline='', encoding='utf-8') as f:
        sectors = {r['id']: r['sector'] for r in csv.DictReader(f)}
    membership = sd.Membership()

    def search(i):
        row = i not in sectors and sd.dataset_index().get(membership.resolve(*tickers[i])[0])
        return sectors.get(i) or (row and row['sector']) or None, None

    cb.members = lambda: spans
    cb.load = lambda s: cb.Series(bars[CODES.get(s, s)]) if CODES.get(s, s) in bars else None
    cb.sd = types.SimpleNamespace(**{**vars(sd), 'search': search})


def run(source):
    (use_market_data if source == 'market-data' else use_yahoo)(last_day())
    mk = cb.Market(STARTS[0])
    out = {}
    for start in STARTS:
        args = dict(cb.runs(mk, start))
        for label, name in PICKS.items():
            acc = cb.Account(mk, args[name]).run()
            lots = defaultdict(list)
            for l in [*acc.closed, *acc.lots]:
                end = l['proceeds'] if 'proceeds' in l else acc.lot_value(l, mk.days[-1])
                lots[l['day'].year].append(100 * (end / l['cost'] - 1))
            out[start, label] = (cb.summarize(label, acc, mk), dict(lots))
    return mk.days[-1], sum(map(len, mk.signals.values())), len({y for v in mk.signals.values() for y, _ in v}), out


def main():
    sources = ('yahoo-dataset', 'market-data')
    with ProcessPoolExecutor(2) as pool:
        got = dict(zip(sources, pool.map(run, sources)))
    pct = lambda x: f'{100 * x:.1f}%'
    a, b = (got[s] for s in sources)
    lines = ['# STL2\'s account on both datasets', '',
             f'Made by `stl2_account.py`, to {a[0]}. IRR a year before tax / largest fall. Signals from 2007: {a[1]:,} on {a[2]} stocks with '
             f'yahoo-dataset, {b[1]:,} on {b[2]} with market-data.', '']
    body = [[s.year, label, *(f"{pct(g[3][s, label][0]['irr'])} / {pct(g[3][s, label][0]['max_dd'])}" for g in (a, b)),
             f"{pct(b[3][s, label][0]['spy_irr'])} / {pct(b[3][s, label][0]['spy_dd'])}"] for s in STARTS for label in PICKS]
    lines += [sd.md_table(['From', 'Run', *sources, 'SPY, same deposits'], body), '']
    for label in list(PICKS)[:3]:
        years = sorted({y for g in (a, b) for y in g[3][STARTS[0], label][1]})
        cell = lambda v: f'{len(v)}, {statistics.mean(v):+.0f}% / {statistics.median(v):+.0f}%' if v else '0'
        lines += [f'## Comeback lots by buy year, from 2007: {label}', '', 'Lots, average / median return.', '',
                  sd.md_table(['Year', *sources], [[y, *(cell(g[3][STARTS[0], label][1].get(y)) for g in (a, b))] for y in years]), '']
    (HERE / 'stl2.md').write_text('\n'.join(lines), encoding='utf-8')


if __name__ == '__main__':
    main()
