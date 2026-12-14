"""Index trend with monthly deposits, against the same deposits always in the fund.

Usage: python research/trend-bear/trend_deposits.py [--initial 3000] [--monthly 500] [--cash-rate 3] [--fee 1] [--spread 0.05]

One account per fund (QQQ, SPY) and period, two ways:
  - Always in: every deposit bought at the month's first open, never sold.
  - Index trend: the app's rules (TrendRules.cs) on the adjusted closes: up once the close is more than 3% above the SMA 200,
    down once more than 3% below; out of the market, a buy signal while up and at most 10% above the SMA, not within 10
    calendar days of the last trade; in it, a sell signal once down. Signals at the close, trades at the next open, all in and
    all out. Deposits arrive at the month's first open: bought at once while the account holds the fund, kept as cash while
    out (bought with the rest at the next buy).
Cash earns `cash-rate`% a year, by calendar day. Costs: `fee` + `spread`% a trade.
Spanish tax (list_sell.spain_tax): each year's gains less losses on the sales (losses carried 4 years) plus the interest,
paid on 1 July of the next year from outside money (counted as money put in). At the end everything is sold and taxed in
that year. Dividends are in the adjusted prices, untaxed, for both. Euros and dollars taken as equal.

A study in Python, not the app's engine. Writes research/out/trend-deposits.md.
"""
import argparse, bisect, datetime as dt, statistics, sys
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # research/: stl_data and index_tests
from stl_data import OUT, chart, md_table, spain_tax, xirr

D = dt.date
SMA, BAND, CHASE, COOL = 200, 3.0, 10.0, 10
PERIODS = [('2000–2026', D(2000, 1, 1)), ('2005–2026', D(2005, 1, 1)), ('2007–14', D(2007, 1, 1), D(2015, 1, 1)),
           ('2011–18', D(2011, 1, 1), D(2019, 1, 1)), ('2015–22', D(2015, 1, 1), D(2023, 1, 1)), ('2019–26', D(2019, 1, 1))]


def run(bars, start, end, a, trend):
    d = [b['date'] for b in bars]
    adj = [b['adj'] for b in bars]
    i0, i1 = bisect.bisect_left(d, start), bisect.bisect_left(d, end)
    cash = units = cost = 0.0
    up, last_trade, pending = False, None, None
    flows, taxes = [], []
    gains, interest = defaultdict(float), defaultdict(float)
    carry = []  # (year, loss) carried forward
    tax_due = {}
    trades = fees = 0
    days_in = 0
    nav, navs = 1.0, []
    prev_value, prev_day = None, None
    sma_sum = sum(adj[i0 - SMA:i0])

    def trade(px, buy, amount=None):
        nonlocal cash, units, cost, trades, fees
        trades += 1
        fees += a.fee
        if buy:
            spend = cash if amount is None else amount
            units += (spend - a.fee) / (px * (1 + a.spread / 100))
            cost += spend
            cash -= spend
        else:
            proceeds = units * px * (1 - a.spread / 100) - a.fee
            gains[cur.year] += proceeds - cost
            cash += proceeds
            units = cost = 0.0

    def year_tax(y):
        g = gains[y]
        if g > 0:
            for k in range(len(carry)):
                yy, loss = carry[k]
                if y - yy > 4 or loss <= 0:
                    continue
                use = min(loss, g)
                g -= use
                carry[k] = (yy, loss - use)
        elif g < 0:
            carry.append((y, -g))
            g = 0
        return spain_tax(g + interest[y])

    for i in range(i0, i1):
        cur = d[i]
        if prev_day:
            cash *= (1 + a.cash_rate / 100) ** ((cur - prev_day).days / 365)
            interest[cur.year] += cash - cash / (1 + a.cash_rate / 100) ** ((cur - prev_day).days / 365)
            if cur.year != prev_day.year:
                tax_due[prev_day.year] = year_tax(prev_day.year)
        for y in [y for y in tax_due if cur >= D(y + 1, 7, 1)]:
            if tax_due[y] > 0:
                taxes.append((cur, -tax_due[y]))
            del tax_due[y]
        dep = a.initial if i == i0 else (a.monthly if cur.month != prev_day.month else 0)
        if dep:
            cash += dep
            flows.append((cur, -dep))
        px = bars[i]['open']
        if pending == 'sell':
            trade(px, False)
            last_trade = cur
        elif pending == 'buy':
            trade(px, True)
            last_trade = cur
        elif dep and (not trend or units > 0):
            trade(px, True, dep)
        pending = None
        # The close: the SMA 200 of the adjusted closes, the trend's state, tomorrow's trade.
        sma_sum += adj[i] - adj[i - SMA]
        sma = sma_sum / SMA
        c = adj[i]
        if c > sma * (1 + BAND / 100):
            up = True
        elif c < sma * (1 - BAND / 100):
            up = False
        if trend and i + 1 < i1:
            cooling = last_trade is not None and (cur - last_trade).days < COOL
            if units > 0 and not up:
                pending = 'sell'
            elif units == 0 and up and c <= sma * (1 + CHASE / 100) and not cooling:
                pending = 'buy'
        days_in += units > 0
        value = cash + units * c
        if prev_value:
            nav *= (value - dep) / prev_value
        navs.append((cur, nav))
        prev_value, prev_day = value, cur

    last = d[i1 - 1]
    pretax_end = cash + (units * adj[i1 - 1] * (1 - a.spread / 100) - a.fee if units else 0)
    # Sold at the end: this year's gains with the sale, then the taxes still unpaid.
    if units:
        trade(adj[i1 - 1], False)
    unpaid = sum(tax_due.values()) + year_tax(last.year)
    put_in = -sum(v for _, v in flows)
    tax_paid = -sum(v for _, v in taxes) + unpaid
    irr = xirr(flows + [(last, pretax_end)])
    irr_tax = xirr(sorted(flows + taxes) + [(last, cash - unpaid)])
    yearly = {}
    for y in sorted({x.year for x, _ in navs}):
        pts = [n for x, n in navs if x.year == y]
        before = [n for x, n in navs if x.year < y]
        if before and len(pts) > 200:
            yearly[y] = pts[-1] / before[-1] - 1
    peak, fall = 0, 0
    for _, n in navs:
        peak = max(peak, n)
        fall = min(fall, n / peak - 1)
    return dict(put_in=put_in, end=pretax_end, after_tax=cash - tax_paid,
                tax=tax_paid, irr=irr, irr_tax=irr_tax, yearly=yearly, fall=fall, trades=trades, fees=fees,
                time_in=days_in / (i1 - i0), interest=sum(interest.values()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--initial', type=float, default=3000)
    ap.add_argument('--monthly', type=float, default=500)
    ap.add_argument('--cash-rate', type=float, default=3)
    ap.add_argument('--fee', type=float, default=1)
    ap.add_argument('--spread', type=float, default=0.05)
    a = ap.parse_args()
    md = ['# Index trend with monthly deposits, against always in', '',
          f'From `research/trend-bear/trend_deposits.py`: {a.initial:,.0f} at the start and {a.monthly:,.0f} a month into one fund. *Always '
          'in*: every deposit bought at the month\'s first open. *Trend*: the Index trend rules (all in above SMA 200 +3%, buy only '
          'up to +10%, all out below −3%, 10-day cooldown), deposits bought while in and kept as cash while out. '
          f'Cash at {a.cash_rate:g}% a year. Costs {a.fee:g} + {a.spread:g}% a trade. Spanish tax on the sales and the interest '
          'each year, paid the next July from outside money; everything sold and taxed at the end. Dividends in the prices, '
          'untaxed. Returns: IRR (money-weighted); worst year and largest fall time-weighted.', '']
    rows, years = [], {}
    for sym in ('QQQ', 'SPY'):
        bars, _ = chart(sym, since=D(1999, 1, 1))
        for per in PERIODS:
            label, start = per[0], per[1]
            end = per[2] if len(per) > 2 else bars[-1]['date'] + dt.timedelta(days=1)
            if bisect.bisect_left([b['date'] for b in bars], start) < SMA:
                continue
            h, t = run(bars, start, end, a, False), run(bars, start, end, a, True)
            if label == '2000–2026':
                years[sym] = (h['yearly'], t['yearly'])
            wy = lambda r: min(r['yearly'].items(), key=lambda kv: kv[1]) if r['yearly'] else (None, 0)
            rows.append([sym, label, f"{h['put_in']:,.0f}", f"{h['end']:,.0f}", f"{t['end']:,.0f}",
                         f"{h['irr']:.2%}", f"{t['irr']:.2%}", f"{h['irr_tax']:.2%}", f"{t['irr_tax']:.2%}",
                         f"{h['after_tax']:,.0f}", f"{t['after_tax']:,.0f}", f"{t['tax'] - h['tax']:+,.0f}",
                         f"{wy(h)[1]:+.1%} ({wy(h)[0]})", f"{wy(t)[1]:+.1%} ({wy(t)[0]})", f"{h['fall']:+.1%}", f"{t['fall']:+.1%}",
                         f"{t['time_in']:.0%}", f"{t['trades']}", f"{t['interest']:,.0f}"])
    md += [md_table(['Fund', 'Period', 'Put in', 'End: always in', 'End: trend', 'IRR: always in', 'IRR: trend',
                     'IRR after tax: always in', 'IRR after tax: trend', 'After all tax: always in', 'After all tax: trend',
                     'Trend tax − always-in tax', 'Worst year: always in', 'Worst year: trend', 'Largest fall: always in',
                     'Largest fall: trend', 'Trend: time in', 'Trend: trades', 'Trend: interest'], rows), '']
    for sym, (h, t) in years.items():
        md += [f'## {sym} each year (2000–2026)', '',
               md_table(['Year', 'Always in', 'Trend', 'Trend − always in'],
                        [[y, f'{h[y]:+.1%}', f'{t[y]:+.1%}', f'{(t[y] - h[y]) * 100:+.1f}'] for y in sorted(h) if y in t]), '']
    OUT.mkdir(exist_ok=True)
    (OUT / 'trend-deposits.md').write_text('\n'.join(md), encoding='utf-8')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
