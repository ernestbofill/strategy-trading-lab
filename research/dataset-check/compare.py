"""The saved QuantConnect runs of Comeback and Leaders, repeated here on two price datasets: market-data (EODHD, delisted
stocks included) and yahoo-dataset. It answers whether the datasets give the same trades and results as QuantConnect.

    python -m pip install duckdb
    python research/dataset-check/compare.py     # writes tables.md, and trades.csv (not committed)

market-data is the private repo ernestbofill/market-data, cloned next to this one, or at the path in MARKET_DATA.

The rules, costs and dates are those of comeback/qc_comeback_v2.py (as it was for runs 3-5: 12-month cooldown, no sector
cap) and leaders/qc_leaders.py: the pool is the index's members on the first trading day of each year, signals on the
adjusted close, trades at the next open, prices to QuantConnect's last day.
"""
from __future__ import annotations

import bisect
import csv
import datetime as dt
import os
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'stl2'))
import stl_data as sd  # noqa: E402

D = dt.date
MARKET_DATA = Path(os.environ.get('MARKET_DATA') or HERE.parents[2] / 'market-data')
START, END = D(2010, 1, 1), D(2026, 9, 15)
PER_TRADE, BUY_COST, SELL_COST = 200.0, 1.001 * 1.001, 0.999 * 0.999
HORIZONS = (365, 548, 730, 1095)
COOLDOWN = 365  # calendar days from the last buy

# What QuantConnect gave: comeback/out/qc-survivorship-free.md (runs 3-5) and out/qc-leaders.md.
# buys, delisted, average %, median %, index average %, IRR %, index IRR %
QC_COMEBACK = {
    'sp500': {365: (108, 5, 94.9, 88.2, 40.6, 41.2, 31.6), 548: (108, 7, 106.9, 89.3, 57.3, 41.5, 29.7),
              730: (108, 8, 133.9, 90.8, 63.2, 37.0, 25.8), 1095: (108, 9, 131.7, 79.4, 64.1, 28.7, 19.2)},
    'nasdaq100': {365: (31, 0, 33.3, 29.6, 26.3, 18.9, 25.5), 548: (31, 0, 38.7, 17.0, 46.2, 20.3, 24.4),
                  730: (31, 0, 63.0, 3.8, 62.8, 26.2, 25.0), 1095: (31, 0, 86.9, 14.9, 83.2, 30.2, 22.6)},
    'both': {365: (17, 0, 64.0, 85.5, 36.4, 26.2, 32.3), 548: (17, 0, 67.8, 61.9, 57.9, 24.5, 29.2),
             730: (17, 0, 99.6, 41.0, 71.4, 28.1, 27.8), 1095: (17, 0, 107.0, 57.5, 87.7, 21.6, 23.1)},
}
QC_COMEBACK_YEARS = {  # 18 months: buys, average %
    'sp500': {2010: (1, 128.5), 2011: (6, 17.6), 2012: (3, 52.0), 2018: (1, -97.3), 2019: (4, -10.8), 2020: (58, 166.9),
              2022: (24, 33.0), 2023: (6, 36.8), 2025: (5, 120.1)},
    'nasdaq100': {2011: (3, 0.6), 2016: (2, 89.7), 2019: (1, 21.7), 2020: (4, 120.7), 2022: (18, 28.0), 2023: (1, -9.4),
                  2025: (2, 9.2)},
    'both': {2011: (1, -58.3), 2016: (2, 89.7), 2019: (1, 21.7), 2020: (4, 120.7), 2022: (8, 54.7), 2025: (1, 90.0)},
}
QC_DELISTED = {'CHK': -97.3, 'CXO': 76.4, 'NBL': 41.3, 'DISH': -61.1, 'SIVB': -54.8, 'SBNY': -49.7, 'FRC': -93.9}
QC_LEADERS = {'sp500': (243, 2, 35.1, 0.1, 23.0, 14.0, 13.5), 'nasdaq100': (89, 0, 70.3, 5.7, 33.7, 22.1, 18.4),
              'both': (51, 0, 105.3, 28.8, 38.5, 25.4, 18.8)}
QC_LEADERS_YEARS = {'sp500': {2010: (75, 44.8), 2011: (8, 20.0), 2013: (5, 6.2), 2014: (8, 30.5), 2015: (2, 32.9), 2016: (5, 82.0),
                              2017: (8, 1.2), 2018: (5, 9.1), 2019: (1, -14.2), 2020: (5, 13.6), 2021: (44, 23.0), 2022: (16, -4.4),
                              2023: (6, 150.2), 2024: (9, 24.4), 2025: (19, 86.7), 2026: (27, 16.1)},
                    'nasdaq100': {2010: (15, 70.4), 2011: (4, 28.7), 2012: (1, 119.4), 2013: (1, 59.4), 2014: (5, 47.4), 2015: (1, -5.4),
                                  2016: (2, 107.4), 2017: (3, 27.1), 2018: (3, -10.2), 2019: (4, 100.3), 2020: (6, 328.2), 2021: (14, 36.4),
                                  2022: (3, -32.3), 2023: (3, 225.2), 2024: (4, 26.6), 2025: (9, 65.5), 2026: (11, 23.1)},
                    'both': {2010: (7, 96.5), 2011: (3, 26.3), 2014: (3, 67.8), 2015: (1, -5.4), 2016: (1, 223.2), 2017: (3, 27.1),
                             2018: (2, -8.9), 2019: (2, 60.2), 2020: (3, 565.1), 2021: (6, 112.0), 2022: (1, -2.5), 2023: (2, 347.6),
                             2024: (3, 24.1), 2025: (7, 89.4), 2026: (7, 36.3)}}
POOLS = {'sp500': 'S&P 500', 'nasdaq100': 'Nasdaq-100', 'both': 'Nasdaq-100 ∩ S&P 500'}


# ---------- the datasets: bars(id) -> a Series, pool(name, day) -> {id: ticker} ----------

class Series:
    def __init__(self, rows):
        """rows: (date, adjusted open, adjusted close, split-adjusted volume), oldest first."""
        self.dates = [r[0] for r in rows]
        self.open = [r[1] for r in rows]
        self.close = [r[2] for r in rows]
        self.volume = [r[3] for r in rows]
        self.index = {d: i for i, d in enumerate(self.dates)}


class MarketData:
    name = 'market-data'

    def __init__(self):
        sys.path.insert(0, str(MARKET_DATA))
        import market
        self.db = market.connect()
        self.cache = {}

    def load(self, ids):
        rows = defaultdict(list)
        for i, *r in self.db.execute('select id, date, open, close, volume from adjusted where list_contains(?, id) and date <= ? '
                                     'order by id, date', [sorted(ids), END]).fetchall():
            rows[i].append(r)
        self.cache.update({i: Series(rows[i]) if i in rows else None for i in ids})

    def bars(self, i):
        if i not in self.cache:
            self.load({i})
        return self.cache[i]

    def pool(self, name, day):
        table = 'both_on(?)' if name == 'both' else 'members_on(?, ?)'
        args = [day] if name == 'both' else [name, day]
        out = {i or f'{t} (no prices)': t for i, t in self.db.execute(f'select id, ticker from {table}', args).fetchall()}
        self.load({i for i in out if i not in self.cache})
        return out


class Yahoo:
    name = 'yahoo-dataset'

    def __init__(self):
        self.members, self.cache = sd.Membership(), {}

    def bars(self, s):
        if s not in self.cache:
            # Only the committed dataset: a symbol without prices there is a missing stock, not a download.
            row = sd.dataset_index().get(s)
            bars = sd.chart(s)[0] if row and int(row['bars']) else []
            bars = [b for b in bars if b['date'] <= END]
            self.cache[s] = Series([(b['date'], b['open'], b['adj'], b['volume']) for b in bars]) if bars else None
        return self.cache[s]

    def pool(self, name, day):
        assert name == 'sp500', 'yahoo-dataset has no Nasdaq-100 list'
        out = {}
        for t in self.members.on(day):
            y, _ = self.members.resolve(t, day)
            out[y or f'{t} (no symbol)'] = t
        return out


# ---------- the rules ----------

def rolling(values, n, best):
    from collections import deque
    out, q = [None] * len(values), deque()
    for i, v in enumerate(values):
        while q and best(v, values[q[-1]]) == v:
            q.pop()
        q.append(i)
        if q[0] <= i - n:
            q.popleft()
        if i >= n - 1:
            out[i] = values[q[0]]
    return out


def mean(values, n):
    out, s = [None] * len(values), 0.0
    for i, v in enumerate(values):
        s += v - (values[i - n] if i >= n else 0)
        if i >= n - 1:
            out[i] = s / n
    return out


def comeback_checks(s):
    """For each bar: do the stock's checks turn true on it."""
    c = s.close
    high, low, v5, v50 = rolling(c, 252, max), rolling(c, 90, min), mean(s.volume, 5), mean(s.volume, 50)
    on = [i >= 251 and bool(v50[i]) and c[i] <= high[i] * 0.40 and c[i] >= low[i] * 1.10 and v5[i] / v50[i] >= 1.2 for i in range(len(c))]
    return [x and not (i and on[i - 1]) for i, x in enumerate(on)]


class Lot:
    def __init__(self, i, ticker, day, px, index_px):
        self.id, self.ticker, self.day, self.px, self.index_px = i, ticker, day, px, index_px

    def sell(self, day, px, index_px, reason):
        cost = 1.0 if reason == 'open' else SELL_COST
        return dict(id=self.id, ticker=self.ticker, buy=self.day, sell=day, reason=reason, ret=px / self.px * cost / BUY_COST - 1,
                    index=index_px / self.index_px * cost / BUY_COST - 1)


class Test:
    def __init__(self, data, pool):
        self.data = data
        self.index = data.bars('SPY' if pool == 'sp500' else 'QQQ')
        self.days = [d for d in self.index.dates if START <= d <= END]
        first = {}
        for d in self.days:
            first.setdefault(d.year, d)
        self.pools = {y: data.pool(pool, d) for y, d in first.items()}
        self.missing = {y: sorted(t for i, t in p.items() if not self.traded(i, first[y])) for y, p in self.pools.items()}
        self.ids = {i for p in self.pools.values() for i in p if data.bars(i)}

    def traded(self, i, day):
        s = self.data.bars(i)
        return s is not None and s.dates[0] <= day <= s.dates[-1]

    def next_day(self, d):
        k = bisect.bisect_right(self.days, d)
        return self.days[k] if k < len(self.days) else None

    def index_at(self, d, field='open'):
        k = bisect.bisect_right(self.index.dates, d) - 1
        return getattr(self.index, field)[k]

    def sale(self, lot, s, due):
        """The lot sold at the first open from `due` on; at the last close if the stock stops trading before; still open at the end."""
        k = bisect.bisect_left(s.dates, due) if due else len(s.dates)
        if k < len(s.dates):
            return lot.sell(s.dates[k], s.open[k], self.index_at(s.dates[k]), 'rule')
        last = s.dates[-1]
        gone = (END - last).days > 10
        day = last if gone else END
        return lot.sell(day, s.close[-1], self.index_at(day, 'close'), 'delisted' if gone else 'open')

    def comeback(self):
        """{horizon: [trades]}. The buys are the same for every horizon."""
        ix = self.index
        high = rolling(ix.close, 252, max)
        low_day = [i for i, c in enumerate(ix.close) if high[i] and c <= high[i] * 0.85]
        def gate(d):
            i = ix.index[d]
            k = bisect.bisect_right(low_day, i) - 1
            return k >= 0 and i - low_day[k] <= 90
        out = {h: [] for h in HORIZONS}
        for i in sorted(self.ids):
            s, last = self.data.bars(i), None
            for k, turn in enumerate(comeback_checks(s)):
                d = s.dates[k]
                if not turn or d < START or d not in ix.index or i not in self.pools[d.year] or not gate(d):
                    continue
                if (last and (d - last).days < COOLDOWN) or k + 1 >= len(s.dates):
                    continue
                last = s.dates[k + 1]
                lot = Lot(i, self.pools[d.year][i], last, s.open[k + 1], self.index_at(last))
                for h in HORIZONS:
                    # The first close at least h days after the buy queues the sale for the next open.
                    due = next((x for x in s.dates[k + 1:] if (x - last).days >= h), None)
                    out[h].append(self.sale(lot, s, due and self.next_day(due)))
        return {h: sorted(t, key=lambda t: (t['buy'], t['id'])) for h, t in out.items()}

    def leaders(self):
        ix = self.index
        year = lambda s, k: s.close[k] / s.close[k - 252] - 1 if k >= 252 else None
        index_year = {d: year(ix, k) for d, k in ix.index.items()}
        number = {d: n for n, d in enumerate(ix.dates)}
        out = []
        for i in sorted(self.ids):
            s, last = self.data.bars(i), None
            high = rolling(s.close, 252, max)
            for k, d in enumerate(s.dates[:-1]):
                if d < START or index_year.get(d) is None or i not in self.pools[d.year]:
                    continue
                r = year(s, k)
                if r is None or r < 0.70 or r - index_year[d] < 0.70 or not 0.15 <= 1 - s.close[k] / high[k] <= 0.25:
                    continue
                if last is not None and number[d] - last < 252:
                    continue
                buy = s.dates[k + 1]
                last = number.get(buy, number[d] + 1)
                due = next((x for m, x in enumerate(s.dates[k + 1:], k + 1)
                            if index_year.get(x) is not None and year(s, m) - index_year[x] < -0.25), None)
                out.append(self.sale(Lot(i, self.pools[d.year][i], buy, s.open[k + 1], self.index_at(buy)), s, due and self.next_day(due)))
        return sorted(out, key=lambda t: (t['buy'], t['id']))


# ---------- the report ----------

def summary(trades):
    r, x = [t['ret'] for t in trades], [t['index'] for t in trades]
    irr = lambda k: sd.xirr([(t['buy'], -PER_TRADE) for t in trades] + [(t['sell'], PER_TRADE * (1 + t[k])) for t in trades])
    return (len(r), sum(t['reason'] == 'delisted' for t in trades), *(100 * v for v in (
        statistics.mean(r), statistics.median(r), statistics.mean(x), irr('ret'), irr('index'))))


def cells(v):
    p = lambda x, sign='+': f'{x:{sign}.1f}%'
    return [f'{v[0]} ({v[1]})', f'{p(v[2])} / {p(v[3])}', p(v[4]), f"{p(v[5], '')} vs {p(v[6], '')} ({v[5] - v[6]:+.1f})"]


def main():
    md, yh = MarketData(), Yahoo()
    lines, log = [], []
    tests = {(d.name, p): Test(d, p) for d, p in ((md, 'sp500'), (yh, 'sp500'), (md, 'nasdaq100'), (md, 'both'))}
    head = ['Source', 'Buys (delisted)', 'Average / median', 'Index average', 'IRR vs index (edge)']
    for rule in ('Comeback', 'Leaders'):
        lines += [f'## {rule}', '']
        for pool, label in POOLS.items():
            runs = {d.name: tests[d.name, pool] for d in (md, yh) if (d.name, pool) in tests}
            got = {n: t.comeback() if rule == 'Comeback' else {None: t.leaders()} for n, t in runs.items()}
            for h in HORIZONS if rule == 'Comeback' else (None,):
                qc = QC_COMEBACK[pool][h] if h else QC_LEADERS[pool]
                title = f'{label}, sold after {round(h / 30.4)} months' if h else label
                lines += [f'### {title}', '', sd.md_table(head, [['QuantConnect', *cells(qc)]] + [[n, *cells(summary(g[h]))] for n, g in got.items()]), '']
                for n, g in got.items():
                    log += [dict(rule=rule, pool=pool, months=round(h / 30.4) if h else '', source=n, **{**t, 'ret': f"{t['ret']:.4f}", 'index': f"{t['index']:.4f}"})
                            for t in g[h]]
            years = (QC_COMEBACK_YEARS if rule == 'Comeback' else QC_LEADERS_YEARS)[pool]
            by = {n: defaultdict(list) for n in got}
            for n, g in got.items():
                for t in g[548 if rule == 'Comeback' else None]:
                    by[n][t['buy'].year].append(100 * t['ret'])
            show = lambda v: f'{len(v)}, {statistics.mean(v):+.1f}%' if v else '0'
            lines += [f"Buys and average return by year{' (18 months)' if rule == 'Comeback' else ''}:", '',
                      sd.md_table(['Year', 'QuantConnect', *got], [[y, f'{years[y][0]}, {years[y][1]:+.1f}%' if y in years else '0', *(show(by[n][y]) for n in got)]
                                                                   for y in sorted(set(years) | {y for b in by.values() for y in b})]), '']
    gone = {n: {t['ticker']: 100 * t['ret'] for t in log_rows(log, n) if t['reason'] == 'delisted'} for n in (md.name, yh.name)}
    lines += ['## Lots delisted within 18 months (Comeback, S&P 500)', '',
              sd.md_table(['Ticker', 'QuantConnect', md.name, yh.name],
                          [[t, *(f'{v[t]:+.1f}%' if t in v else '–' for v in (QC_DELISTED, gone[md.name], gone[yh.name]))]
                           for t in sorted(set(QC_DELISTED) | set(gone[md.name]) | set(gone[yh.name]))]), '',
              '## Members without prices on the first trading day of the year', '',
              sd.md_table(['Year', *(f'{n}, {POOLS[p]}' for n, p in tests)],
                          [[y, *(f'{len(t.missing[y])} of {len(t.pools[y])}' for t in tests.values())] for y in range(START.year, END.year + 1)]), '']
    (HERE / 'tables.md').write_text('# Comeback and Leaders: QuantConnect against the local datasets\n\nMade by `compare.py`: 2010-01-01 to '
                                    f'{END}. The rules and sources are in its docstring.\n\n' + '\n'.join(lines), encoding='utf-8')
    sd.write_csv(HERE / 'trades.csv', log, ['rule', 'pool', 'months', 'source', 'id', 'ticker', 'buy', 'sell', 'reason', 'ret', 'index'])


def log_rows(log, source):
    return [{**t, 'ret': float(t['ret'])} for t in log if t['source'] == source and t['rule'] == 'Comeback' and t['pool'] == 'sp500' and t['months'] == 18]


if __name__ == '__main__':
    main()
