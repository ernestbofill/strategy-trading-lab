"""The replay behind research-bear/README.md: Bear markets' first trade, after a bounce or on the drop itself.

Usage: python3 bear-entry-study.py DIR [DRAWDOWN_PCT ...]   (the first trade)
       python3 bear-entry-study.py --spread DIR [DRAWDOWN_PCT ...]   (the number of trades and their pace)
DIR holds one Yahoo chart file per symbol (SYMBOL.json), from
https://query2.finance.yahoo.com/v8/finance/chart/SYMBOL?period1=0&period2=<now>&interval=1d&events=div%2Csplit
for QQQ, ^KS11 (KOSPI) and ^GDAXI (DAX). DRAWDOWN_PCT defaults to 25 (the template's default since #303; it was 20).

It replays BearRules (backend/src/StrategyTradingLab.Api/Engine/BearRules.cs) per variant: a drop is the close at least
DRAWDOWN_PCT under the 126-day high, a cycle ends when the close is back at the drop's peak or, once its trades are done and
the drop is 126 trading days old, rearms for a second leg. Each cycle gets fresh money: 5 trades of 600. A signal on day i
fills at day i+1's open (the close when the open is missing), as the engine does. A study, not the engine: no fees, no
budget carried across cycles, no index fund to compare with.
"""
import json, sys, statistics as st, datetime as dt

SYMBOLS = [('QQQ', 'QQQ (Nasdaq-100)'), ('^KS11', 'KOSPI'), ('^GDAXI', 'DAX')]
HIGH_DAYS, TRADES, TOTAL = 126, 5, 3000.0
YEAR = 252


def load(d, s):
    r = json.load(open(f'{d}/{s}.json'))['chart']['result'][0]
    q = r['indicators']['quote'][0]
    rows = [(dt.datetime.fromtimestamp(t, dt.timezone.utc).date(), o, c)
            for t, o, c in zip(r['timestamp'], q['open'], q['close']) if c]
    dates = [x[0] for x in rows]
    close = [x[2] for x in rows]
    # An open more than 15% from its close is a bad print: fill at the close then.
    opn = [o if o and abs(o / c - 1) <= 0.15 else c for _, o, c in rows]
    return dates, opn, close


def rolling_high(c, n):
    return [max(c[i - n + 1:i + 1]) if i >= n - 1 else None for i in range(len(c))]


# Variants. `first`: when the first trade comes ('bounce' = the close ReboundPct above the drop's low, 'hit' = the day the
# drop is detected). `every`: trading days between trades after the first. `ladder`: instead of a pace, one trade at each
# of these % under the drop's peak (unfilled ones stay cash). `rebuy`: a later trade due on the pace while the close is under
# the last trade's close waits until the close is this % above the lowest close since that trade. `trades`: how many trades the budget is split into (5 by default).
VARIANTS = {
    'wait': dict(first='bounce', rebound=5, every=10, label='Now: wait for +5% off the low, then every 10 days'),
    'wait10': dict(first='bounce', rebound=10, every=10, label='Wait for +10% off the low, then every 10 days'),
    'wait15': dict(first='bounce', rebound=15, every=10, label='Wait for +15% off the low, then every 10 days'),
    'wait_rebuy': dict(first='bounce', rebound=5, every=10, rebuy=5,
                       label='Wait for +5%, then every 10 days; below the last trade, a new +5% bounce first'),
    'hit': dict(first='hit', every=10, label='Buy on the drop, then every 10 days'),
    'hit_rebuy': dict(first='hit', every=10, rebuy=5,
                      label='Buy on the drop, then every 10 days; below the last trade, a new +5% bounce first'),
    'hit20': dict(first='hit', every=20, label='Buy on the drop, then every 20 days'),
    'ladder': dict(ladder=None, label='Buy on the drop, then at each further 5% fall'),
}


def replay(dates, opn, close, dd, v):
    """Cycles of one variant: drop start, peak, the trades (day index of the signal, fill price)."""
    high = rolling_high(close, HIGH_DAYS)
    phase, cycles, cur = 'normal', [], None
    age = since = 0
    peak = low = since_low = 0.0
    rearmed = False
    n_trades = v.get('trades', TRADES)
    ladder = [dd + 5 * k for k in range(n_trades)] if 'ladder' in v else None
    for i in range(HIGH_DAYS - 1, len(close)):
        p, h = close[i], high[i]
        if phase != 'normal':
            age += 1
        if phase in ('accumulating', 'done'):
            since += 1
        rearm_today = False
        if (phase == 'done' or (ladder is not None and phase == 'drawdown')) and p >= peak:
            # Back at the drop's peak: the cycle is complete (as in the engine, only once its trades are done; a ladder's
            # unfilled rungs stay cash).
            cur['end'] = i
            phase = 'normal'
        elif phase == 'done' and age >= HIGH_DAYS:
            cur['end'] = i
            phase, rearmed, rearm_today = 'normal', True, True
        elif phase == 'normal' and rearmed and p >= peak:
            rearmed = False

        if phase == 'normal' and not rearm_today and p <= h * (1 - dd / 100):
            phase, peak, low, age = 'drawdown', h, p, 0
            rearmed = False
            cur = dict(start=i, peak=peak, hit=p, trades=[], end=None, amount=TOTAL / n_trades)
            cycles.append(cur)
            if ladder is None and v.get('first') == 'hit':
                phase, since = 'accumulating', 0
        elif phase == 'drawdown' and ladder is None:
            low = min(low, p)
            if p >= low * (1 + v['rebound'] / 100):
                phase, since = 'accumulating', 0

        if phase == 'drawdown' and ladder is not None:
            # Ladder: a trade for every rung the close has reached (each rung once).
            for rung in ladder[len(cur['trades']):]:
                if p <= peak * (1 - rung / 100) and i + 1 < len(close):
                    cur['trades'].append((i, opn[i + 1]))
            if len(cur['trades']) == n_trades:
                phase = 'done'
        elif phase == 'accumulating':
            since_low = min(since_low, p)
            due = not cur['trades'] or since >= v['every']
            if due and cur['trades'] and v.get('rebuy'):
                if p < close[cur['trades'][-1][0]] and p < since_low * (1 + v['rebuy'] / 100):
                    due = False  # fell under the last trade: wait for a new bounce off the low since then
            if due and i + 1 < len(close):
                cur['trades'].append((i, opn[i + 1]))
                since, since_low = 0, p
                if len(cur['trades']) == n_trades:
                    phase = 'done'
    return cycles


def value_at(cyc, close, j):
    """What the cycle's 3,000 is worth on day j: shares bought by then at that close, plus unspent cash."""
    a = cyc['amount']
    shares = sum(a / f for i, f in cyc['trades'] if i + 1 <= j)
    spent = a * sum(1 for i, _ in cyc['trades'] if i + 1 <= j)
    return shares * close[j] + TOTAL - spent


def worst_paper_loss(cyc, close, s):
    """The worst the position stood against the money in it, over the 3 years after the drop began."""
    a, worst, k, sh = cyc['amount'], 0.0, 0, 0.0
    trades = sorted(cyc['trades'])
    for j in range(s, min(len(close), s + 3 * YEAR)):
        while k < len(trades) and trades[k][0] + 1 <= j:
            sh += a / trades[k][1]
            k += 1
        if k:
            worst = min(worst, (sh * close[j] / (a * k) - 1) * 100)
    return worst


def summarise(dates, opn, close, dd):
    runs = {k: {c['start']: c for c in replay(dates, opn, close, dd, v)} for k, v in VARIANTS.items()}
    starts = sorted(runs['wait'])
    rows = []
    for s in starts:
        w = runs['wait'][s]
        end = w['end'] if w['end'] is not None else len(close) - 1
        lo_i = min(range(s, end + 1), key=lambda j: close[j])
        row = dict(start=dates[s], peak=w['peak'], hit=w['hit'], low=close[lo_i], low_date=dates[lo_i],
                   fell=(1 - close[lo_i] / w['peak']) * 100, recovered=w['end'] is not None and close[w['end']] >= w['peak'],
                   rearmed=w['end'] is not None and close[w['end']] < w['peak'], v={})
        for k in VARIANTS:
            c = runs[k].get(s)
            if c is None:
                row['v'][k] = None
                continue
            n = len(c['trades'])
            shares = sum(c['amount'] / f for _, f in c['trades'])
            r = dict(n=n, avg=(c['amount'] * n / shares) if n else None, shares=shares,
                     first_day=c['trades'][0][0] - s if n else None,
                     first_vs_hit=(c['trades'][0][1] / w['hit'] - 1) * 100 if n else None)
            for label, h in (('1y', YEAR), ('3y', 3 * YEAR)):
                j = s + h
                r[label] = (value_at(c, close, j) / TOTAL - 1) * 100 if j < len(close) else None
            r['worst'] = worst_paper_loss(c, close, s)
            row['v'][k] = r
        rows.append(row)
    return rows


def pct(x, d=1):
    return '–' if x is None else f'{x:+.{d}f}%'


def report(d, dd):
    print(f'\n## Drop of {dd}% from the 126-day high\n')
    allrows = []
    for sym, name in SYMBOLS:
        dates, opn, close = load(d, sym)
        rows = summarise(dates, opn, close, dd)
        allrows += [(name, r) for r in rows]
        print(f'### {name}, {dates[HIGH_DAYS - 1]} to {dates[-1]}: {len(rows)} cycles\n')
        print('| Drop began | Fell to (low) | Wait: 1st trade | Wait: avg cost vs drop | Buy on drop: avg cost vs drop '
              '| Shares, buy on drop vs wait | 3 years later: wait / on drop |')
        print('| --- | --- | --- | --- | --- | --- | --- |')
        skipped = 0
        for r in rows:
            w, h = r['v']['wait'], r['v']['hit']
            if not (w['n'] and h and h['n']):
                skipped += 1  # no matching cycle in Buy on the drop, or no trade before the data ends
                continue
            more = (h['shares'] / w['shares'] - 1) * 100
            tag = '' if r['recovered'] else (' (2nd leg next)' if r['rearmed'] else ' (open)')
            print(f"| {r['start']}{tag} | −{r['fell']:.0f}% ({r['low_date']}) | day {w['first_day']}, {pct(w['first_vs_hit'])} "
                  f"| {pct((w['avg'] / r['hit'] - 1) * 100)} | {pct((h['avg'] / r['hit'] - 1) * 100)} "
                  f"| **{pct(more)}** | {pct(w['3y'], 0)} / {pct(h['3y'], 0)} |")
        if skipped:
            print(f'\n{skipped} of Wait\'s cycles have no matching Buy on the drop cycle with trades: left out.')
        print()
    print('### All three, per variant\n')
    print('| Variant | Cycles | Average cost vs wait: mean | median | range | cheaper in | Value 1 year on | 3 years on '
          '| Worst paper loss (mean / worst) | Left in cash |')
    print('| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |')
    for k, v in VARIANTS.items():
        rs = [r for _, r in allrows if r['v'][k] and r['v'][k]['n'] and r['v']['wait']['n']]
        cost = [(r['v'][k]['avg'] / r['v']['wait']['avg'] - 1) * 100 for r in rs]
        y1 = [r['v'][k]['1y'] for r in rs if r['v'][k]['1y'] is not None]
        y3 = [r['v'][k]['3y'] for r in rs if r['v'][k]['3y'] is not None]
        worst = [r['v'][k]['worst'] for r in rs]
        cash = sum(v.get('trades', TRADES) - r['v'][k]['n'] for r in rs) / (v.get('trades', TRADES) * len(rs)) * 100
        cheaper = sum(1 for m in cost if m < -0.05)
        print(f"| {v['label']} | {len(rs)} | {pct(st.mean(cost))} | {pct(st.median(cost))} | {pct(min(cost))} to {pct(max(cost))} "
              f"| {cheaper} of {len(cost)} | {pct(st.mean(y1))} | {pct(st.mean(y3))} "
              f"| {pct(st.mean(worst), 0)} / {pct(min(worst), 0)} | {cash:.0f}% |")
    print('\nBuy on the drop (every 10 days) against wait, by index: average cost mean / median, cheaper in')
    for _, name in SYMBOLS:
        cost = [(r['v']['hit']['avg'] / r['v']['wait']['avg'] - 1) * 100 for n, r in allrows
                if n == name and r['v']['hit'] and r['v']['hit']['n'] and r['v']['wait']['n']]
        print(f"- {name}: {pct(st.mean(cost))} / {pct(st.median(cost))}, {sum(1 for m in cost if m < -0.05)} of {len(cost)}")
    w = [r['v']['wait'] for _, r in allrows if r['v']['wait']['n']]
    print(f"\nWait: the first trade came {st.median([x['first_day'] for x in w])} trading days after the drop (median), "
          f"{pct(st.median([x['first_vs_hit'] for x in w]))} from the drop's price; "
          f"above it in {sum(1 for x in w if x['first_vs_hit'] > 0)} of {len(w)} cycles.")


# The spread: the same 3,000 in N trades, one every D trading days, after either first trade.
SPREADS = [(1, 0), (3, 10), (3, 20), (5, 5), (5, 10), (5, 20), (5, 40), (8, 10), (10, 5), (10, 10), (10, 20)]


def spread_report(d, dd):
    print(f'\n## The spread, drop of {dd}%\n')
    for first, entry in (('bounce', 'wait for +5%'), ('hit', 'buy on the drop')):
        print(f'### First trade: {entry}\n')
        # Every column on the drops each spread shares with 5 × 10 (the same start day, all trades bought by both), so rows
        # compare like with like; the value columns also give 5 × 10's figure on those drops.
        print('| Trades × every | Spread over | Shared drops | Avg cost above the year\'s low: mean | worst '
              '| vs 5 × 10: mean | median | range | cheaper in | Value 1 year on (5 × 10) | 3 years on (5 × 10) '
              '| Worst paper loss (mean / worst) |')
        print('| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |')
        data = [load(d, sym) for sym, _ in SYMBOLS]
        base = [{c['start']: c for c in replay(*x, dd, dict(first=first, rebound=5, every=10))} for x in data]

        def avg_cost(c):
            return c['amount'] * len(c['trades']) / sum(c['amount'] / f for _, f in c['trades'])

        for n, every in SPREADS:
            v = dict(first=first, rebound=5, every=every or 1, trades=n)
            vs_low, vs_base, y1, y3, worst = [], [], [], [], []
            for (dates, opn, close), b in zip(data, base):
                for c in replay(dates, opn, close, dd, v):
                    bc = b.get(c['start'])
                    if len(c['trades']) < n or not bc or len(bc['trades']) < TRADES:
                        continue  # not shared with 5 × 10, or still buying at the data's end
                    s = c['start']
                    # Above the bottom: the lowest close of the year after the drop began.
                    vs_low.append((avg_cost(c) / min(close[s:s + YEAR]) - 1) * 100)
                    vs_base.append((avg_cost(c) / avg_cost(bc) - 1) * 100)
                    for h, out in ((YEAR, y1), (3 * YEAR, y3)):
                        if s + h < len(close):
                            out.append(tuple((value_at(x, close, s + h) / TOTAL - 1) * 100 for x in (c, bc)))
                    worst.append(worst_paper_loss(c, close, s))
            over = f'{(n - 1) * every} days' if n > 1 else 'one trade'
            print(f"| {n} × {every or '–'} | {over} | {len(vs_low)} | {pct(st.mean(vs_low))} | {pct(max(vs_low))} "
                  f"| {pct(st.mean(vs_base))} | {pct(st.median(vs_base))} | {pct(min(vs_base))} to {pct(max(vs_base))} "
                  f"| {sum(1 for x in vs_base if x < -0.05)} of {len(vs_base)} "
                  f"| {pct(st.mean(a for a, _ in y1))} ({pct(st.mean(b for _, b in y1))}) "
                  f"| {pct(st.mean(a for a, _ in y3))} ({pct(st.mean(b for _, b in y3))}) "
                  f"| {pct(st.mean(worst), 0)} / {pct(min(worst), 0)} |")
        print()


if __name__ == '__main__':
    if '--spread' in sys.argv:
        sys.argv.remove('--spread')
        for dd in [float(x) for x in sys.argv[2:]] or [25.0]:
            spread_report(sys.argv[1], int(dd) if dd == int(dd) else dd)
        sys.exit()
    D = sys.argv[1]
    for dd in [float(x) for x in sys.argv[2:]] or [25.0]:
        report(D, int(dd) if dd == int(dd) else dd)
