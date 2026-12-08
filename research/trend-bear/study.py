"""Index trend with a Bear markets switch, replayed on the Nasdaq. Findings: README.md in this folder.

Usage: python3 study.py DIR, where DIR holds the files fetch.py writes (QQQ.json, NDX.json, IXIC.json).

A study, not the engine: one account, all in or all out, signals at the close and trades at the next open, as
Engine/TrendRules.cs and Engine/BearRules.cs decide them with the templates' defaults. Idle cash earns nothing.
"""
import bisect, json, sys, datetime as dt
from dataclasses import dataclass, field

COST = 0.002                 # fee 0.1% + spread 0.1% a trade (docs/backtest.md)
SMA_DAYS, BAND, CHASE, COOLDOWN = 200, 0.03, 0.10, 10      # Index trend's defaults
HIGH_DAYS, REBOUND, STEP_EVERY, STEPS = 126, 0.05, 10, 5    # Bear markets' defaults


def load(path):
    r = json.load(open(path))['chart']['result'][0]
    q = r['indicators']['quote'][0]
    adj = r['indicators'].get('adjclose', [{}])[0].get('adjclose') or q['close']
    rows = []
    for t, o, c, a in zip(r['timestamp'], q['open'], q['close'], adj):
        if o and c and a:
            # Signals read the adjusted close; trades fill at the adjusted open (dividends in for QQQ).
            rows.append((dt.datetime.fromtimestamp(t, dt.timezone.utc).date(), o * a / c, a))
    return [x[0] for x in rows], [x[1] for x in rows], [x[2] for x in rows]


def sma(c, n):
    out, s = [None] * len(c), 0.0
    for i, v in enumerate(c):
        s += v
        if i >= n: s -= c[i - n]
        if i >= n - 1: out[i] = s / n
    return out


def rolling_high(c, n):
    return [max(c[max(0, i - n + 1):i + 1]) if i >= n - 1 else None for i in range(len(c))]


@dataclass
class Variant:
    name: str
    kind: str                  # 'hold', 'trend' or 'hybrid'
    drop: float = 0.25         # hybrid: Bear's switch, this far below the 126-day high
    end: str = 'trend'         # hybrid: Bear hands back when Trend's buy line is crossed ('trend') or the pre-drop high is back ('high')
    stop: float | None = None  # hybrid: sell and hand back when a close is this far under the drop's low (the bounce failed)
    fast: int | None = None    # hybrid: switch only when the 126-day high is at most this many trading days old (a crash)


@dataclass
class Run:
    equity: list = field(default_factory=list)      # (date, equity at the close, share of it invested)
    trades: list = field(default_factory=list)      # (date, 'buy'/'sell', by 'trend'/'bear', amount)
    bears: list = field(default_factory=list)       # (switch date, first buy, hand-back date, why)


def simulate(v, d, o, c, s, hi, start, end):
    """Replay one variant from bar `start` to `end` (inclusive) with 1.0 of fresh cash."""
    r = Run()
    cash, shares = 1.0, 0.0
    pending = None             # ('buy', amount, by) or ('sell', None, by), filled at the next open
    up, cooldown_until = False, None
    mode = 'trend'             # hybrid: 'trend', 'bear_wait' (fell, waiting for the bounce), 'bear_buy', 'bear_hold'
    peak = low = step_amt = 0.0
    since_last = steps = 0
    bear = None
    for i in range(start, end + 1):
        acted = False
        if pending:
            side, amt, by = pending
            if side == 'sell' and shares > 0:
                cash += shares * o[i] * (1 - COST); r.trades.append((d[i], 'sell', by, shares * o[i])); shares = 0.0
            elif side == 'buy':
                amt = min(amt, cash)
                if amt > 0:
                    shares += amt * (1 - COST) / o[i]; cash -= amt; r.trades.append((d[i], 'buy', by, amt))
            pending, acted = None, True
            cooldown_until = d[i] + dt.timedelta(days=COOLDOWN)
        price = c[i]
        last = i == end        # a signal on the last day trades after the run: nothing is done

        if v.kind == 'hold':
            if i == start: pending = ('buy', cash, 'hold')
        else:
            buy_line, sell_line, chase_line = s[i] * (1 + BAND), s[i] * (1 - BAND), s[i] * (1 + CHASE)
            if price > buy_line: up = True
            elif price < sell_line: up = False
            cooling = cooldown_until is not None and d[i] < cooldown_until

            # Bear in charge: no sells; it hands back to Trend when its end comes.
            if mode != 'trend':
                if mode != 'bear_hold': since_last += 1
                over = (up if v.end == 'trend' else price >= peak)
                failed = v.stop is not None and mode != 'bear_wait' and price < low * (1 - v.stop)
                if over or failed:
                    mode = 'trend'; bear[2] = d[i]; bear[3] = 'failed' if failed else 'trend up'
                    r.bears.append(tuple(bear)); bear = None
                    if failed and not last: pending = ('sell', None, 'bear')
                elif mode == 'bear_wait':
                    low = min(low, price)
                    if price >= low * (1 + REBOUND):
                        mode, steps, since_last, step_amt = 'bear_buy', 0, STEP_EVERY, cash / STEPS
                        bear[1] = d[i]
                if mode == 'bear_buy' and since_last >= STEP_EVERY and not last:
                    steps += 1; since_last = 0
                    pending = ('buy', step_amt, 'bear')
                    if steps >= STEPS: mode = 'bear_hold'

            if mode == 'trend' and not last and pending is None:
                invested = shares * price / (shares * price + cash)
                if shares > 0 and not up:
                    pending = ('sell', None, 'trend')
                elif invested < 0.99 and buy_line < price <= chase_line and not cooling and not acted:
                    pending = ('buy', cash, 'trend')
                elif (v.kind == 'hybrid' and shares == 0 and not up and hi[i] is not None
                      and price <= hi[i] * (1 - v.drop)):
                    # Trend is out and the fall is deep enough: Bear markets' rules take over. Its low counts from the high.
                    j = i - HIGH_DAYS + 1 + max(k for k, x in enumerate(c[i - HIGH_DAYS + 1:i + 1]) if x == hi[i])
                    if v.fast is None or i - j <= v.fast:
                        mode, peak, low = 'bear_wait', hi[i], min(c[j:i + 1])
                        bear = [d[i], None, None, None]
        r.equity.append((d[i], cash + shares * price, shares * price / (cash + shares * price)))
    if bear: r.bears.append(tuple(bear))
    return r


# ---- measures ---------------------------------------------------------------------------------------------------

def cagr(r):
    (d0, e0, _), (d1, e1, _) = r.equity[0], r.equity[-1]
    return (e1 / e0) ** (365.25 / (d1 - d0).days) - 1


def max_dd(r):
    top, worst = 0, 0
    for _, e, _ in r.equity:
        top = max(top, e); worst = min(worst, e / top - 1)
    return worst


def years(r):
    out, prev, year = {}, r.equity[0][1], r.equity[0][0].year
    for k, (day, e, _) in enumerate(r.equity):
        if day.year != year:
            out[year] = r.equity[k - 1][1] / prev - 1; prev, year = r.equity[k - 1][1], day.year
    out[year] = r.equity[-1][1] / prev - 1
    return out


def exposure(r):
    return sum(x for _, _, x in r.equity) / len(r.equity)


def value_on(r, day):
    for d_, e, _ in r.equity:
        if d_ >= day: return e
    return r.equity[-1][1]


def index_of(d, day):
    return bisect.bisect_left(d, day)


def crashes(d, c, start, end, depth=0.2):
    """The index's falls of `depth` or more from its running high: (peak day, trough day, day the peak is back or None)."""
    out, top, top_i, i = [], c[start], start, start
    while i <= end:
        if c[i] >= top:
            top, top_i = c[i], i
        elif c[i] <= top * (1 - depth):
            trough = j = top_i + 1
            while j <= end and c[j] < top:
                if c[j] < c[trough]: trough = j
                j += 1
            out.append((d[top_i], d[trough], d[j] if j <= end else None))
            top, top_i, i = c[min(j, end)], min(j, end), j
            continue
        i += 1
    return out


# ---- report -----------------------------------------------------------------------------------------------------

VARIANTS = [
    Variant('Hold the index', 'hold'),
    Variant('Index trend', 'trend'),
    Variant('Trend + Bear at −20%', 'hybrid', 0.20),
    Variant('Trend + Bear at −25%', 'hybrid', 0.25),
    Variant('Trend + Bear at −30%', 'hybrid', 0.30),
    Variant('Trend + Bear at −25%, ends at old high', 'hybrid', 0.25, 'high'),
    Variant('Trend + Bear at −25%, out under the low', 'hybrid', 0.25, stop=0.0),
    Variant('Trend + Bear at −25%, out 10% under the low', 'hybrid', 0.25, stop=0.10),
    Variant('Trend + Bear at −25%, crashes only (high ≤ 40 days old)', 'hybrid', 0.25, fast=40),
]
MAIN = VARIANTS[:2] + VARIANTS[3:4] + VARIANTS[8:9]
pct = lambda x: f'{x * 100:+.1f}%'


def summary(title, d, o, c, s, hi, a, b, variants=VARIANTS):
    print(f'\n### {title}: {d[a]} to {d[b]}\n')
    print('| Variant | A year | Worst year | Deepest fall | Invested | Trades |')
    print('| --- | --- | --- | --- | --- | --- |')
    runs = {}
    for v in variants:
        r = simulate(v, d, o, c, s, hi, a, b); runs[v.name] = r
        print(f'| {v.name} | {pct(cagr(r))} | {pct(min(years(r).values()))} | {pct(max_dd(r))} | {exposure(r) * 100:.0f}% | {len(r.trades)} |')
    return runs


def crash_table(title, d, c, a, b, runs):
    print(f'\n### {title}: each fall of 20% or more\n')
    names = [v.name for v in MAIN if v.kind != 'hold']   # holding is back to +0% by definition
    print('| Fall | Index peak → low | ' + ' | '.join(f'{n}: peak → back' for n in names) + ' |')
    print('| --- | --- | ' + ' | '.join('---' for _ in names) + ' |')
    for p, t, back in crashes(d, c, a, b):
        end = back or d[b]
        cells = [pct(value_on(runs[n], end) / value_on(runs[n], p) - 1) for n in names]
        fall = c[index_of(d, t)] / c[index_of(d, p)] - 1
        print(f'| {p:%Y-%m} → {(back.strftime("%Y-%m") if back else "not yet")} | {pct(fall)} | ' + ' | '.join(cells) + ' |')


def bear_log(title, runs, name='Trend + Bear at −25%'):
    print(f'\n### {title}: when Bear took over ({name})\n')
    print('| Switch | First buy | Hand-back | Why | Hold the index, switch → hand-back | Hybrid | Index trend |')
    print('| --- | --- | --- | --- | --- | --- | --- |')
    for sw, first, back, why in runs[name].bears:
        end = back or runs[name].equity[-1][0]
        row = [pct(value_on(runs[n], end) / value_on(runs[n], sw) - 1) for n in ('Hold the index', name, 'Index trend')]
        print(f'| {sw} | {first or "none"} | {back or "not yet"} | {why or ""} | ' + ' | '.join(row) + ' |')


def main(folder):
    data = {k: load(f'{folder}/{k}.json') for k in ('QQQ', 'NDX', 'IXIC')}
    prep = {}
    for k, (d, o, c) in data.items():
        prep[k] = (d, o, c, sma(c, SMA_DAYS), rolling_high(c, HIGH_DAYS))
    first = lambda k, y: index_of(prep[k][0], dt.date(y, 1, 1))
    end = lambda k: len(prep[k][0]) - 1
    last = lambda k, y: min(index_of(prep[k][0], dt.date(y + 1, 1, 1)) - 1, end(k))

    # QQQ, the fund one would trade: STL's periods, each a fresh start.
    runs = summary('QQQ (Nasdaq-100 fund, dividends in), all', *prep['QQQ'], first('QQQ', 2000), end('QQQ'))
    crash_table('QQQ', prep['QQQ'][0], prep['QQQ'][2], first('QQQ', 2000), end('QQQ'), runs)
    bear_log('QQQ', runs)
    bear_log('QQQ', runs, 'Trend + Bear at −25%, crashes only (high ≤ 40 days old)')
    for a, b in ((2000, 2012), (2013, 2019), (2020, 2026)):
        summary(f'QQQ {a}–{b}', *prep['QQQ'], first('QQQ', a), last('QQQ', b))

    # The indexes, for more crashes (price only: no dividends for any variant).
    for k, label, y in (('NDX', 'Nasdaq-100 (^NDX)', 1987), ('IXIC', 'Nasdaq Composite (^IXIC)', 1972)):
        runs = summary(label, *prep[k], first(k, y), end(k))
        crash_table(label, prep[k][0], prep[k][2], first(k, y), end(k), runs)
        bear_log(label, runs)
        bear_log(label, runs, 'Trend + Bear at −25%, crashes only (high ≤ 40 days old)')


if __name__ == '__main__':
    main(sys.argv[1])
