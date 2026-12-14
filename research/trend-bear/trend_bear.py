"""Trend + Bear on one index with monthly deposits (research/trend-bear/trend-bear.spec.md), against the same deposits always in.

Usage: python research/trend-bear/trend_bear.py [--initial 3000] [--monthly 500] [--cash-rate 3] [--tax 20]

Indexes, each in its own currency: QQQ (adjusted closes; before its first day, 10 March 1999, the Nasdaq-100 index scaled to
it, so 1999 has an SMA 200) and the DAX (^GDAXI, a total-return index). Costs a buy or sale: 0.15% on QQQ, 0 on the DAX.
Periods of 5 years from 1999, one every 3 years (2 years overlap); the last runs to the last price.

Deposits: `initial` on the period's first trading day, `monthly` on the first trading day of each later month. Trades at the
close of the signal day. Idle cash earns `cash-rate`% a year, by calendar day.

Trend state (the default):
  - sell everything once the close is more than 3% below the SMA 200;
  - buy with all the cash while the close is more than 3% and at most 20% above it (a deposit then is bought that day).
Bear state (the spec since 2026-12-12): entered from the trend state when the close is 25% or more below the SMA 200.
A price ladder (LADDER): one step at the first close at or below each of 25%, 31.25%, 37.5%, 43.75% and 50% below the SMA
200 of the crash day, each buying the cash divided by the steps left; after the 5th step each deposit is bought the day it
arrives (LADDER_BUY_AFTER). The bear ends when the close is more than 3% above the SMA 200: the trend rules take over that
day and unreached steps are dropped. No sales in the bear state (the trend sale has run by then).
The two legs it replaced (LADDER=None, LADDER_BUY_AFTER=False): once the close is 5% above the crash low (rebound), a step
of cash / steps left every 10 trading days, 5 steps; the first leg's steps invest 50% of the cash, and a close 20% below
the crash's first close starts a second leg, whose 5 steps invest all the cash, with deposits after them bought.
Start: the state at the period's start comes from running the rules on the history before it; in a bear, the ladder
starts again for the new budget, buying on the first day a step for each level the price is already at or below. (Two
legs: in a crash it waits for the rebound, in a rebound the first step is bought at once and the rest every 10 days.)
Always in: every deposit bought at that close, never sold.

Tax (`tax`%, flat): each calendar year's gains less losses on the sales plus the interest, losses carried 4 years, paid on
the first trading day of July of the next year from outside money (counted as money put in, earning nothing). At the end
the account is held: only the tax paid on the way counts (none on the gains still held, nor on the last sales not yet due).

A study in Python, not the app's engine. Writes research/out/trend-bear.md and research/out/trend-bear-trades.csv.
"""
import argparse, bisect, datetime as dt, sys
from pathlib import Path
from collections import defaultdict

sys.path.append(str(Path(__file__).resolve().parents[1]))  # research/: stl_data, after this folder
from stl_data import OUT, chart, md_table, write_csv, xirr

D = dt.date
SMA, BUY, SELL, CHASE = 200, 3.0, 3.0, 20.0
CRASH, REBOUND, STEPS, EVERY = 25.0, 5.0, 5, 10
PAUSE = None  # Variants (trend_bear_tests.py): a close below the crash low pauses the steps until a new 5% rebound;
# 'now' resumes at that rebound, 'spaced' at the rebound but at least 10 days after the last step.
LEG1_CASH = 50  # Two legs (None: one leg, the spec before 2026-12-08): the first leg's steps invest that share of the cash
# at its first step; a second leg starts when the close is LEG2_DROP% below the close that set off the crash, and its steps
# (waiting for a new rebound) invest all the cash. Leg 1's unbought steps are dropped; its deposits after the steps wait.
LEG2_DROP = 20.0  # The second leg's drop %, below the close that set off the crash.
LEG3_DROP = None  # A third leg (None: none, the spec): a close this % below the one that started the second leg drops
# leg 2's unbought steps; after a new rebound 5 steps invest all the cash, topped up on that day by LEG3_EXTRA of outside money.
LEG3_EXTRA = 1000.0
DEPOSITS_AFTER = 'leg2'  # After a leg's last step, a deposit is bought on arrival after leg 2's only ('leg2', the
# spec), after either leg's ('both': after leg 1 only the deposit, the held-back cash still waits) or after neither ('none').
LADDER = (25.0, 31.25, 37.5, 43.75, 50.0)  # The spec's price ladder (None: the two legs, the spec before 2026-12-10): one
# step at each of these % below the SMA 200 of the crash's first day, each investing the cash divided by the steps left
# (weighted by LADDER_WEIGHTS), no rebound or days between steps.
LADDER_ANCHOR = 'sma'  # The ladder's levels below the SMA 200 of the crash day ('sma', the spec) or below the highest
# close of the 252 days up to the crash day ('high').
LADDER_BUY_AFTER = True  # After the ladder's last step, each deposit is bought the day it arrives (the spec); False: it waits
# for the bear's end.
LADDER_WEIGHTS = None  # None: equal; else one weight a step, each step buying cash * w / (sum of the weights left).
END_SMA = 'now'  # The bear ends 3% above the SMA 200 of the day ('now', the spec) or of the crash's first day ('crash').
MIX = 70  # Stock share of the 'mix' line (trend_bear_tests.py).
TER = 0.0  # Yearly fund fee %, taken from the units held by calendar day (trend_bear_tests.py, eToro's ETFs).
DELAY = 0  # Trading days between the signal's close and the trade's close (trend_bear_tests.py sets 1).
INDEXES = {'QQQ': 0.15, 'DAX': 0.0}  # cost % a buy or sale
CURRENCY = {'QQQ': 'USD', 'DAX': 'EUR'}


def series(index):
    """[(day, close)]: QQQ's adjusted closes, the Nasdaq-100 scaled to them before QQQ's start; the DAX's closes."""
    if index == 'QQQ':
        ndx, _ = chart('^NDX', D(1985, 1, 1))
        qqq, _ = chart('QQQ', D(1985, 1, 1))
        q0 = qqq[0]
        f = q0['adj'] / next(b['close'] for b in ndx if b['date'] == q0['date'])
        return [(b['date'], b['close'] * f) for b in ndx if b['date'] < q0['date']] + [(b['date'], b['adj']) for b in qqq]
    if index in ('SPY', 'N225', 'KOSPI'):  # For trend_bear_tests.py: SPY's adjusted closes; the Nikkei 225 and the
        # KOSPI (price indexes).
        return [(b['date'], b['adj']) for b in chart({'SPY': 'SPY', 'N225': '^N225', 'KOSPI': '^KS11'}[index], D(1985, 1, 1))[0]]
    return [(b['date'], b['adj']) for b in chart('^GDAXI', D(1985, 1, 1))[0]]


def settle(gain, carry, year, rate):
    """Tax on a year's net gain after the losses carried (oldest first, 4 years); a loss is carried."""
    carry[:] = [c for c in carry if year - c[0] <= 4]
    if gain < 0:
        carry.append([year, -gain])
        return 0.0
    for c in carry:
        use = min(c[1], gain)
        c[1] -= use
        gain -= use
    carry[:] = [c for c in carry if c[1] > 1e-9]
    return gain * rate / 100


def run(days, close, sma, i0, i1, cost, a, mode, log=None):
    """One account from day index i0 to i1 (exclusive). mode: 'hold' (always in), 'rules' (Trend + Bear),
    'trend' (the trend rules alone, no bear state) or 'mix' (MIX% of each deposit bought, the rest kept as cash, brought
    back to MIX% stock on the first trading day of each year)."""
    cash = units = basis = 0.0
    state, low, steps_left, next_step, last_step = 'trend', None, STEPS, None, None
    leg, crash_px, pool = 1, None, None  # Two legs: the leg, the close that set off the crash, leg 1's cash still to buy.
    crash_sma = None  # The SMA 200 on the day the crash was detected.
    leg2_px, extra = None, []  # The close that started leg 2; the third legs' top-ups (day, amount).
    shadow = None  # In a rebound: 'crash' once it has broken below the low, 'rebound' again 5% above the new low. Only a start reads it.
    deposits, tax_flows = [], []
    gains = defaultdict(float)
    carry, owed, due = [], 0.0, None
    trades = fees = 0
    invested_days = 0
    nav, peak, max_dd, prev_v = 1.0, 1.0, 0.0, None
    year_nav = {}

    def buy(amount, i, why):
        nonlocal cash, units, basis, trades, fees
        if amount <= 0.005 or i < i0:
            return
        px = close[min(i + DELAY, i1 - 1)]
        units += amount * (1 - cost / 100) / px
        basis += amount
        cash -= amount
        trades += 1
        fees += amount * cost / 100
        if log is not None:
            log.append(dict(mode=mode, day=days[i], side='buy', why=why, price=round(close[i], 4), amount=round(amount, 2)))

    def sell(i, why, share=1.0):
        nonlocal cash, units, basis, trades, fees
        if units <= 0 or i < i0:
            return
        px = close[min(i + DELAY, i1 - 1)]
        proceeds = share * units * px * (1 - cost / 100)
        gain = proceeds - share * basis
        gains[days[i].year] += gain
        fees += share * units * px * cost / 100
        if log is not None:
            log.append(dict(mode=mode, day=days[i], side='sell', why=why, price=round(close[i], 4), amount=round(proceeds, 2),
                            gain=round(gain, 2)))
        cash += proceeds
        units, basis = units * (1 - share), basis * (1 - share)
        trades += 1

    start_rules = SMA - 1 if mode not in ('hold', 'mix') else i0
    for i in range(start_rules, i1):
        c, s = close[i], sma[i]
        dep = 0.0
        if i == i0:
            dep = a.initial
            if state != 'trend':  # A fresh budget: 5 steps; in a rebound the first one now, in a broken one wait.
                if state == 'rebound' and shadow == 'crash':
                    state = 'crash'
                steps_left, pool = STEPS, None
                next_step = i if state == 'rebound' else None
                rung = 0  # A ladder buys the steps the price is already past.
        elif i > i0 and days[i].month != days[i - 1].month:
            dep = a.monthly
        if i >= i0:
            if days[i].year != days[i - 1].year and i > i0:
                owed += settle(gains[days[i - 1].year], carry, days[i - 1].year, a.tax)
                due = D(days[i].year, 7, 1)
            if i > i0 and units > 0 and TER:
                units *= (1 - TER / 100) ** ((days[i] - days[i - 1]).days / 365)
            if i > i0 and cash > 0:
                interest = cash * ((1 + a.cash_rate / 100) ** ((days[i] - days[i - 1]).days / 365) - 1)
                cash += interest
                gains[days[i].year] += interest
            if owed and due and days[i] >= due:
                tax_flows.append((days[i], owed))
                owed, due = 0.0, None
            cash += dep
            if dep:
                deposits.append((days[i], dep))
        if mode == 'hold':
            buy(cash, i, 'deposit')
        elif mode == 'mix':
            if i > i0 and days[i].year != days[i - 1].year:  # Back to MIX% stock once a year.
                target = (cash + units * c) * MIX / 100
                if units * c > target:
                    sell(i, 'rebalance', (units * c - target) / (units * c))
                else:
                    buy(min(cash, target - units * c), i, 'rebalance')
            buy(dep * MIX / 100, i, 'deposit')
        elif state == 'trend':
            if c < s * (1 - SELL / 100):
                sell(i, 'trend down')
            if mode == 'rules' and c <= s * (1 - CRASH / 100):
                state, low, steps_left, next_step, last_step = 'crash', c, STEPS, None, None
                leg, crash_px, pool, crash_sma, rung = 1, c, None, s, 0
                anchor = max(close[max(0, i - 251):i + 1]) if LADDER_ANCHOR == 'high' else s
                while LADDER and rung < len(LADDER) and c <= anchor * (1 - LADDER[rung] / 100):  # The crash day's steps.
                    w = LADDER_WEIGHTS or [1] * len(LADDER)
                    buy(cash * w[rung] / sum(w[rung:]), i, f'bear step {rung + 1} ({LADDER[rung]:g}% below the SMA)')
                    rung += 1
                if log is not None and i >= i0:
                    log.append(dict(mode=mode, day=days[i], side='', why='crash', price=round(c, 4)))
            elif s * (1 + BUY / 100) < c <= s * (1 + CHASE / 100):
                buy(cash, i, 'trend up')
        else:
            if c > (crash_sma if END_SMA == 'crash' else s) * (1 + BUY / 100):
                state = 'trend'
                if log is not None and i >= i0:
                    log.append(dict(mode=mode, day=days[i], side='', why='bear ends', price=round(c, 4)))
                if c <= s * (1 + CHASE / 100):
                    buy(cash, i, 'trend up')
            elif LADDER:
                while rung < len(LADDER) and c <= anchor * (1 - LADDER[rung] / 100):
                    w = LADDER_WEIGHTS or [1] * len(LADDER)
                    buy(cash * w[rung] / sum(w[rung:]), i, f'bear step {rung + 1} ({LADDER[rung]:g}% below the SMA)')
                    rung += 1
                if LADDER_BUY_AFTER and rung == len(LADDER):
                    buy(cash, i, 'deposit after the steps')
            else:
                if LEG1_CASH and leg == 1 and c <= crash_px * (1 - LEG2_DROP / 100):  # The second leg: a fresh crash, all the cash.
                    state, low, steps_left, next_step, last_step, shadow = 'crash', c, STEPS, None, None, None
                    leg, pool, leg2_px = 2, None, c
                    if log is not None and i >= i0:
                        log.append(dict(mode=mode, day=days[i], side='', why='second leg', price=round(c, 4)))
                elif LEG3_DROP and leg == 2 and c <= leg2_px * (1 - LEG3_DROP / 100):  # The third leg: all the cash, topped up.
                    state, low, steps_left, next_step, last_step, shadow = 'crash', c, STEPS, None, None, None
                    leg = 3
                    if i >= i0:
                        cash += LEG3_EXTRA
                        deposits.append((days[i], LEG3_EXTRA))
                        extra.append((days[i], LEG3_EXTRA))
                        dep += LEG3_EXTRA
                        if log is not None:
                            log.append(dict(mode=mode, day=days[i], side='', why='third leg', price=round(c, 4)))
                if state == 'crash':
                    low = min(low, c)
                    if c >= low * (1 + REBOUND / 100):
                        resume = i if PAUSE != 'spaced' or last_step is None else max(i, last_step + EVERY)
                        state, next_step, shadow = 'rebound', resume, 'rebound'
                elif PAUSE and c < low:
                    state, low, next_step = 'crash', c, None
                elif shadow == 'rebound' and c < low:
                    shadow, low = 'crash', c
                elif shadow == 'crash':
                    low = min(low, c)
                    if c >= low * (1 + REBOUND / 100):
                        shadow = 'rebound'
                if not steps_left and LEG1_CASH and leg == 1:
                    if DEPOSITS_AFTER == 'both' and dep:
                        buy(min(dep, cash), i, 'deposit after the steps')
                elif not steps_left and DEPOSITS_AFTER != 'none':
                    buy(cash, i, 'deposit after the steps')
                if state == 'rebound' and i == next_step and steps_left:
                    if LEG1_CASH and leg == 1:
                        if pool is None:
                            pool = cash * LEG1_CASH / 100
                        amount = pool / steps_left
                        pool -= amount
                    else:
                        amount = cash / steps_left
                    buy(amount, i, f'bear step {STEPS - steps_left + 1}' + (f', leg {leg}' if LEG1_CASH else ''))
                    steps_left -= 1
                    last_step, next_step = i, i + EVERY
        if i >= i0:
            v = cash + units * c
            nav_before = nav
            if prev_v:
                nav *= (v - dep) / prev_v
            prev_v = v
            peak = max(peak, nav)
            max_dd = min(max_dd, nav / peak - 1)
            year_nav.setdefault(days[i].year, [nav_before, nav])[1] = nav
            invested_days += units > 0
    end = days[i1 - 1]
    value = cash + units * close[i1 - 1]  # Held, not sold.
    put_in = sum(v for _, v in deposits)
    tax_paid = sum(v for _, v in tax_flows)
    flows = [(d, -v) for d, v in deposits]
    t_flows = sorted(flows + [(d, -v) for d, v in tax_flows])
    first = days[i0]
    years = {y: e / b - 1 for y, (b, e) in year_nav.items()}
    full = {y: r for y, r in years.items() if y > first.year or (first.month == 1 and first.day <= 7)}
    full = {y: r for y, r in full.items() if y < end.year or end.month == 12}
    return dict(put_in=put_in, value=value, profit=value - put_in, irr=xirr(flows + [(end, value)]),
                tax_paid=tax_paid, profit_after=value - put_in - tax_paid, irr_after=xirr(t_flows + [(end, value)]),
                trades=trades, fees=fees, max_dd=max_dd, worst=min(full.items(), key=lambda x: x[1]) if full else None,
                invested=invested_days / (i1 - i0), cash_end=cash, extra=extra)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--initial', type=float, default=3000)
    ap.add_argument('--monthly', type=float, default=500)
    ap.add_argument('--cash-rate', type=float, default=3)
    ap.add_argument('--tax', type=float, default=20)
    a = ap.parse_args()
    modes = [('hold', 'Always in'), ('rules', 'Trend + Bear')]
    md = ['# Trend + Bear on QQQ and the DAX, with monthly deposits', '',
          f'From `research/trend-bear/trend_bear.py` (rules: `research/trend-bear/trend-bear.spec.md`). {a.initial:,.0f} at the start and '
          f'{a.monthly:,.0f} a month, each index in its own currency (QQQ in dollars, the DAX in euros, no conversion). '
          'Periods of 5 years from 1999, one every 3 years; the last runs to the last price. Costs 0.15% a buy or sale on '
          f'QQQ, 0 on the DAX, for both lines. Trades at the close; idle cash earns {a.cash_rate:g}% a year. *Always in*: '
          'every deposit bought that day, never sold. *Trend + Bear*: the crash is 25% below the SMA 200. The account is '
          f'held at the end, not sold. Tax: {a.tax:g}% of the net gains on sales and the interest of each year (losses carried 4 '
          'years), paid every July from outside money (counted as money put in); only the tax paid on the way counts, none '
          'on the gains still held. IRR: money-weighted, a year. Largest fall and worst year: time-weighted (deposits taken '
          'out).', '']
    log = []
    for index, cost in INDEXES.items():
        s = series(index)
        days = [d for d, _ in s]
        close = [c for _, c in s]
        sma = [None] * len(close)
        run_sum = 0.0
        for i, c in enumerate(close):
            run_sum += c - (close[i - SMA] if i >= SMA else 0)
            if i >= SMA - 1:
                sma[i] = run_sum / SMA
        res = []
        for y in range(1999, days[-1].year - 2, 3):  # The last period has at least 3 years.
            i0 = bisect.bisect_left(days, D(y, 1, 1))
            i1 = bisect.bisect_left(days, D(y + 5, 1, 1))
            label = f'{y}–{str(y + 4)[2:]}' if i1 < len(days) else f'{y}–{str(days[-1].year)[2:]} (to {days[-1]})'
            res.append((label, {m: run(days, close, sma, i0, i1, cost, a, m, log if m != 'hold' else None)
                                for m, _ in modes}))
            for e in log:
                e.setdefault('index', index)
                e.setdefault('period', label)
        cur = CURRENCY[index]
        md += [f'## {index} ({cur})', '', '### Without tax', '']
        md.append(md_table(['Period', 'Put in'] + [f'{n}: profit / IRR' for _, n in modes],
                           [[p, f'{r["hold"]["put_in"]:,.0f}'] + [f'{r[m]["profit"]:,.0f} / {r[m]["irr"]:.1%}' for m, _ in modes]
                            for p, r in res]))
        tot = {m: sum(r[m]['profit'] for _, r in res) for m, _ in modes}
        wins = {m: sum(r[m]['irr'] > r['hold']['irr'] for _, r in res) for m, _ in modes if m != 'hold'}
        md += ['', f'Profit, all periods added: ' + '; '.join(f'{n} {tot[m]:,.0f}' for m, n in modes) + '. Periods ahead of '
               'always in (IRR): ' + '; '.join(f'{n} {wins[m]} of {len(res)}' for m, n in modes if m != 'hold') + '. Average IRR '
               'over the periods: ' + '; '.join(f'{n} {sum(r[m]["irr"] for _, r in res) / len(res):.1%}' for m, n in modes) + '.', '',
               f'### With {a.tax:g}% tax', '']
        md.append(md_table(['Period'] + [f'{n}: profit after tax / IRR' for _, n in modes] + [f'{n}: tax paid on the way' for m, n in modes if m != 'hold'],
                           [[p] + [f'{r[m]["profit_after"]:,.0f} / {r[m]["irr_after"]:.1%}' for m, _ in modes]
                            + [f'{r[m]["tax_paid"]:,.0f}' for m, _ in modes if m != 'hold'] for p, r in res]))
        tot = {m: sum(r[m]['profit_after'] for _, r in res) for m, _ in modes}
        wins = {m: sum(r[m]['irr_after'] > r['hold']['irr_after'] for _, r in res) for m, _ in modes if m != 'hold'}
        md += ['', f'Profit after tax, all periods added: ' + '; '.join(f'{n} {tot[m]:,.0f}' for m, n in modes)
               + '. Periods ahead of always in (IRR after tax): ' + '; '.join(f'{n} {wins[m]} of {len(res)}' for m, n in modes if m != 'hold')
               + '. Average IRR after tax over the periods: ' + '; '.join(f'{n} {sum(r[m]["irr_after"] for _, r in res) / len(res):.1%}' for m, n in modes) + '.',
               '', '### Risk and activity', '']
        md.append(md_table(['Period'] + [f'{n}: largest fall / worst year' for _, n in modes] + [f'{n}: trades / days invested' for m, n in modes if m != 'hold'],
                           [[p] + [f'{r[m]["max_dd"]:.1%} / ' + (f'{r[m]["worst"][1]:+.1%} ({r[m]["worst"][0]})' if r[m]['worst'] else '—') for m, _ in modes]
                            + [f'{r[m]["trades"]} / {r[m]["invested"]:.0%}' for m, _ in modes if m != 'hold'] for p, r in res]))
        md.append('')
    (OUT / 'trend-bear.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    write_csv(OUT / 'trend-bear-trades.csv', log, ['index', 'period', 'mode', 'day', 'side', 'why', 'price', 'amount', 'gain'])
    print('Wrote research/out/trend-bear.md and trend-bear-trades.csv')


if __name__ == '__main__':
    main()
