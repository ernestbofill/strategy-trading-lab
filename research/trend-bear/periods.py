"""Index trend, Bear markets and the switch between them, as accounts with monthly deposits, in 6-year periods.

Usage: python3 periods.py DIR [--cash-rate 3] [--start 2007], where DIR holds the files fetch.py writes. Writes
results-6y.md here (results-6y-cash0.md, results-6y-from1999.md for other options).

Periods: 6 years, starting every 4 years from `start` (2 years of overlap), the last one starting in 2023 and ending at the
last price (shorter). QQQ before its first day (1999-03-10) is the Nasdaq-100 index (^NDX, price only), scaled to it. Each starts fresh with 3,000 and adds 500 at each month's first trading day. Conventions of the
research branch's trend_deposits.py: costs 1 + 0.05% a trade, cash earns `cash-rate`% a year, one currency (an index point
taken as one unit of money), no tax. Returns are IRR (money-weighted) on the money put in; the worst year and the largest
fall are time-weighted (deposits taken out).

Accounts, signals at the close and trades at the next open (the templates' defaults, as in study.py):
  - Always in: each deposit bought at once.
  - Index trend: all in and all out on Trend's rules; deposits bought while in, kept as cash while out.
  - Bear markets: Bear's rules (25% under the 126-day high, a 5% bounce, 5 trades 10 trading days apart, rearm); each trade
    buys the cash divided by the trades left; never sells; the rest of the time the money waits in cash.
  - Trend + Bear: Index trend; once it is out and the close is 25% under the 126-day high, Bear's 5 trades, no sells, until
    the close is back over Trend's buy line. Deposits: bought while in, spread over Bear's trades still to come, else cash.
  - Two budgets: half the money in Index trend, half in Bear markets (the sum of two half accounts).
"""
import argparse, datetime as dt, sys
from pathlib import Path

from study import load, sma, rolling_high, index_of

FEE, SPREAD = 1.0, 0.0005
SMA_DAYS, BAND, CHASE, COOLDOWN = 200, 0.03, 0.10, 10
DROP, HIGH_DAYS, REBOUND, STEP_EVERY, STEPS = 0.25, 126, 0.05, 10, 5
INITIAL, MONTHLY = 3000.0, 500.0
FUNDS = [('QQQ', 'QQQ (Nasdaq-100 fund)'), ('SPY', 'SPY (S&P 500 fund)'), ('GDAXI', 'DAX (^GDAXI)'), ('KS11', 'KOSPI (^KS11)')]


class Bear:
    """BearRules.cs's cycle: normal → drawdown → accumulating → done, reset at the old peak or rearmed after HighDays."""

    def __init__(self, c, hi):
        self.c, self.hi = c, hi
        self.phase, self.age, self.since, self.steps, self.peak, self.low, self.rearmed = 'normal', 0, 0, 0, 0.0, 0.0, False
        self.first = None

    def day(self, i):
        """True when today's close makes a buy signal (trade number self.steps)."""
        c, high = self.c[i], self.hi[i]
        if self.first is None: self.first = i
        if self.phase != 'normal': self.age += 1
        if self.phase in ('accumulating', 'done'): self.since += 1
        rearmed_today = False
        if self.phase == 'done':
            if c >= self.peak:
                self.phase = 'normal'
            elif self.age >= HIGH_DAYS:
                self.phase, self.rearmed, rearmed_today = 'normal', True, True
        elif self.phase == 'normal' and self.rearmed and c >= self.peak:
            self.rearmed = False
        if self.phase == 'normal' and not rearmed_today and c <= high * (1 - DROP):
            self.phase, self.peak, self.low, self.age, self.rearmed = 'drawdown', high, c, 0, False
            if i == self.first:   # a drop already under way on the first day: its low counts from the high
                j = i - 1
                while j > i - HIGH_DAYS and j >= 0 and self.c[j] < high:
                    self.low = min(self.low, self.c[j]); j -= 1
        elif self.phase == 'drawdown':
            self.low = min(self.low, c)
            if c >= self.low * (1 + REBOUND):
                self.phase, self.steps, self.since = 'accumulating', 0, 0
                self.steps = 1
                if self.steps >= STEPS: self.phase = 'done'
                return True
        if self.phase == 'accumulating' and self.since >= STEP_EVERY:
            self.steps += 1; self.since = 0
            if self.steps >= STEPS: self.phase = 'done'
            return True
        return False


def account(kind, d, o, c, s, hi, a, b, rate):
    """One account from bar a to bar b. Returns the daily (date, value, deposit) list and the time in the market."""
    cash = units = 0.0
    pending = None                     # ('buy', amount) or ('sell',)
    up, last_trade = False, None
    mode, low, left, since = 'trend', 0.0, 0, 0  # the switch: 'trend', 'wait' (fell, no bounce yet), 'buy' (trades left), 'hold'
    bear = Bear(c, hi)
    out, days_in = [], 0

    def buy(px, amt):
        nonlocal cash, units
        amt = min(amt, cash)
        if amt > FEE:
            units += (amt - FEE) / (px * (1 + SPREAD)); cash -= amt

    for i in range(a, b + 1):
        if i > a: cash *= (1 + rate) ** ((d[i] - d[i - 1]).days / 365)
        dep = INITIAL if i == a else (MONTHLY if d[i].month != d[i - 1].month else 0.0)
        cash += dep
        # The open: yesterday's signal, then today's deposit where the account is in the market.
        if pending:
            if pending[0] == 'sell' and units:
                cash += units * o[i] * (1 - SPREAD) - FEE; units = 0.0
            elif pending[0] == 'buy':
                buy(o[i], cash if pending[1] is None else pending[1])
            last_trade, pending = d[i], None
        elif dep and (kind == 'hold' or (kind in ('trend', 'switch') and units and mode in ('trend', 'hold'))):
            buy(o[i], dep)
        price, last = c[i], i == b

        if kind == 'bear':
            if bear.day(i) and not last:
                pending = ('buy', cash / (STEPS - bear.steps + 1))
        elif kind in ('trend', 'switch'):
            buy_line, sell_line = s[i] * (1 + BAND), s[i] * (1 - BAND)
            if price > buy_line: up = True
            elif price < sell_line: up = False
            if mode != 'trend':
                if up:
                    mode = 'trend'
                elif mode == 'wait':
                    low = min(low, price)
                    if price >= low * (1 + REBOUND): mode, left, since = 'buy', STEPS, STEP_EVERY
                if mode == 'buy':
                    since += 1
                    if since > STEP_EVERY and not last:
                        pending = ('buy', cash / left); left -= 1; since = 1
                        if left == 0: mode = 'hold'
            if mode == 'trend' and not last:
                cooling = last_trade is not None and (d[i] - last_trade).days < COOLDOWN
                if units and not up:
                    pending = ('sell',)
                elif cash > 0.01 * (cash + units * price) and up and price <= s[i] * (1 + CHASE) and not cooling:
                    pending = ('buy', None)   # all the cash, today's deposit included
                elif (kind == 'switch' and not units and not up and price <= hi[i] * (1 - DROP)):
                    j = i - HIGH_DAYS + 1 + max(k for k, x in enumerate(c[i - HIGH_DAYS + 1:i + 1]) if x == hi[i])
                    mode, low = 'wait', min(c[j:i + 1])
        days_in += units > 0
        out.append((d[i], cash + units * price, dep))
    return out, days_in / (b - a + 1)


def spliced(folder):
    """QQQ, with the Nasdaq-100 index before QQQ's first day, scaled to QQQ's first close."""
    d, o, c = load(f'{folder}/QQQ.json')
    nd, no, nc = load(f'{folder}/NDX.json')
    k = index_of(nd, d[0])
    f = c[0] / nc[k]
    return nd[:k] + d, [x * f for x in no[:k]] + o, [x * f for x in nc[:k]] + c


# ---- measures ---------------------------------------------------------------------------------------------------

def xirr(flows):
    """flows: (date, amount), money put in negative, the end value positive."""
    t0 = flows[0][0]
    f = lambda r: sum(v / (1 + r) ** ((t - t0).days / 365.25) for t, v in flows)
    lo, hi = -0.99, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) > 0: lo = mid
        else: hi = mid
    return (lo + hi) / 2


def measures(series):
    flows = [(t, -dep) for t, _, dep in series if dep] + [(series[-1][0], series[-1][1])]
    nav, navs, prev = 1.0, [], None
    for t, v, dep in series:
        if prev: nav *= (v - dep) / prev
        navs.append((t, nav)); prev = v
    top, fall = 0.0, 0.0
    for _, n in navs:
        top = max(top, n); fall = min(fall, n / top - 1)
    years, worst = sorted({t.year for t, _ in navs}), None
    for y in years:
        pts = [n for t, n in navs if t.year == y]
        before = [n for t, n in navs if t.year < y]
        if len(pts) > 200:
            r = pts[-1] / (before[-1] if before else 1.0) - 1
            worst = r if worst is None else min(worst, r)
    put_in, gap = 0.0, 0.0
    for _, v, dep in series:
        put_in += dep; gap = min(gap, v / put_in - 1)
    return dict(irr=xirr(flows), put_in=put_in, end=series[-1][1], fall=fall, worst=worst, gap=gap)


def halves(x, y):
    return [(t, (v1 + v2) / 2, (d1 + d2) / 2) for (t, v1, d1), (_, v2, d2) in zip(x, y)]


KINDS = [('hold', 'Always in'), ('trend', 'Index trend'), ('bear', 'Bear markets'), ('switch', 'Trend + Bear (switch)'),
         ('split', 'Two budgets (½ Trend, ½ Bear)')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder')
    ap.add_argument('--cash-rate', type=float, default=3)
    ap.add_argument('--start', type=int, default=2007)
    args = ap.parse_args()
    starts = list(range(args.start, 2024, 4))
    rate = args.cash_rate / 100
    md = ['# Index trend, Bear markets and the switch, with monthly deposits, in 6-year periods', '',
          f'From `periods.py`: {INITIAL:,.0f} at the start and {MONTHLY:,.0f} a month, 6-year periods 4 years apart from {args.start} '
          f'(the last one to the latest price). Costs {FEE:g} + {SPREAD * 100:g}% a trade, cash at {args.cash_rate:g}% a year, no tax. '
          'IRR on the money put in; worst year and largest fall time-weighted.', '']
    summary, versus = {}, {}
    for key, label in FUNDS:
        d, o, c = spliced(args.folder) if key == 'QQQ' else load(f'{args.folder}/{key}.json')
        s, hi = sma(c, SMA_DAYS), rolling_high(c, HIGH_DAYS)
        rows = []
        for y in starts:
            a = index_of(d, dt.date(y, 1, 1))
            b = min(index_of(d, dt.date(y + 6, 1, 1)), len(d)) - 1
            name = f'{y}–{str(d[b].year)[2:]}'
            runs = {k: account(k, d, o, c, s, hi, a, b, rate) for k, _ in KINDS if k != 'split'}
            series = {k: r[0] for k, r in runs.items()}
            series['split'] = halves(series['trend'], series['bear'])
            for k, kl in KINDS:
                m = measures(series[k])
                t_in = runs[k][1] if k in runs else (runs['trend'][1] + runs['bear'][1]) / 2
                summary.setdefault((label, k), []).append(m['irr'])
                versus.setdefault(label, {}).setdefault(name, {})[k] = m
                rows.append(f"| {name} | {kl} | {m['irr'] * 100:+.1f}% | {m['put_in']:,.0f} | {m['end']:,.0f} | "
                            f"{m['worst'] * 100:+.1f}% | {m['fall'] * 100:+.1f}% | {t_in * 100:.0f}% |")
        md += [f'## {label}', '', '| Period | Account | IRR | Put in | End | Worst year | Largest fall | In the market |',
               '| --- | --- | --- | --- | --- | --- | --- | --- |'] + rows + ['']
    md += ['## IRR by period, all funds', '', '| Fund | Account | ' + ' | '.join(f'{y}–' for y in starts) + ' | Average |',
           '| --- | --- | ' + ' | '.join('---' for _ in starts) + ' | --- |']
    for (label, k), irrs in summary.items():
        kl = dict(KINDS)[k]
        md.append(f'| {label} | {kl} | ' + ' | '.join(f'{x * 100:+.1f}%' for x in irrs) + f' | {sum(irrs) / len(irrs) * 100:+.1f}% |')
    md += ['', '## Always in against Trend + Bear', '',
           'Largest fall and worst year are time-weighted (deposits taken out). "Under money put in": the account\'s lowest value '
           'against the money put in by that day.', '',
           '| Fund | Period | IRR: always in | IRR: switch | Largest fall: always in | switch | Worst year: always in | switch '
           '| Under money put in: always in | switch |', '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for label, per in versus.items():
        for name, ms in per.items():
            h, w = ms['hold'], ms['switch']
            pc = lambda x: f'{x * 100:+.1f}%'
            md.append(f"| {label} | {name} | {pc(h['irr'])} | {pc(w['irr'])} | {pc(h['fall'])} | {pc(w['fall'])} | "
                      f"{pc(h['worst'])} | {pc(w['worst'])} | {pc(h['gap'])} | {pc(w['gap'])} |")
    text = '\n'.join(md) + '\n'
    name = 'results-6y' + ('' if args.cash_rate == 3 else f'-cash{args.cash_rate:g}') + ('' if args.start == 2007 else f'-from{args.start}') + '.md'
    (Path(__file__).parent / name).write_text(text, encoding='utf-8')
    print(text)


if __name__ == '__main__':
    main()
