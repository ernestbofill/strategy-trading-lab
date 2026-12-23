"""STL2's golden figures for Comeback: Trend and Comeback on one account with the app's rules and settings, written as fixtures for
STL2's engine tests.

    python research/stl2/golden_comeback.py   # writes research/stl2/golden/comeback/

`golden.py`'s account (its Trend, reserve, deposits and interest) with Comeback v2 on the shared cash, as the app counts it (STL2 spec,
sections 4 and 5):
  - the book value is all invested amounts at cost (Trend's and Comeback's) + cash; the reserve is 6% of it; Trend's capital is its own
    invested amounts + cash - the reserve;
  - a stock with no open lot has a signal on every close where its four checks hold (Ernest, 2026-12-22; before, only on the close they
    turned true); it buys at the next open, same-day signals by 50-day dollar volume, unless its sector is at the cap (30% of the open
    lots, at least 3): then it is tried again after the next close where they still hold;
  - a buy is 3% of the book value, at least 300 and at most 5,000; $1 of it is eToro's fee, which isn't part of the lot's cost, and a sale pays
    another $1; no spread;
  - short of cash, one Trend fund is sold for it at that open: the one furthest above its weight, or with none above, the one with the
    most to sell; only the part above its always-in part goes. What is still missing is borrowed;
  - a lot is sold at the open after the first close 24 calendar months (not 730 days) after its buy;
  - the share alerts (30, 50 and 70% of the book value) and the spending alert (the last 6 months' buys over 25% of it), read at each
    close: each fires once on the way up.
From 2018-01-02 to 2024-12-31 on the committed Yahoo dataset. `prices.csv.gz` holds the closes and volumes of the stocks that signal in
that time, from 2016-11-01, and the opens of the days one is traded.
"""
import csv, gzip, io, json
from collections import defaultdict

import golden as g  # sets the app's funds and minimum trade on combined.py
from golden import cb, D, START, END, PRICES_FROM

OUT = g.OUT / 'comeback'
TRADE_PCT, MIN_TRADE, MAX_TRADE, FEE, EXIT_MONTHS = 3.0, 300.0, 5000.0, 1.0, 24
LEVELS, SPEND_PCT, SPEND_MONTHS = (30, 50, 70), 25.0, 6


def months_after(d, n):
    """The same day n months later, or that month's last day (.NET's AddMonths)."""
    y, m = divmod(d.month - 1 + n, 12)
    y, m = d.year + y, m + 1
    for last in range(d.day, 27, -1):
        try:
            return D(y, m, last)
        except ValueError:
            pass
    return D(y, m, min(d.day, 28))


class ComebackAccount(g.AppAccount):
    def __init__(self, mk, a):
        super().__init__(mk, a)
        self.cb_trades, self.signals, self.alerts = [], [], []
        self.above, self.spending = set(), False

    def book(self):
        return self.trend_inv() + self.cb_inv() + self.cash

    def reserve(self):
        return g.RESERVE_PCT / 100 * self.book()

    def fund_to_sell(self, d):
        """The fund sold for a short buy and what it can give at today's open, as the app picks it (SignalEndpoints.SellForCashAsync)."""
        cap, options = self.capital(), []
        for n in self.units:
            target = self.weight(n) * max(cap, 0)
            floor = (1 - self.pct(n)) * target
            if self.pct(n) <= 0 or self.units[n] <= 0 or self.inv[n] <= floor:
                continue
            options.append((n, self.inv[n] - target, self.units[n] * self.mk.fund_px(n, d, 'open') * (self.inv[n] - floor) / self.inv[n]))
        above = [o for o in options if o[1] > 0]
        return max(above, key=lambda o: o[1]) if above else max(options, key=lambda o: o[2], default=None)

    def opens(self, d, due, pending):
        mk = self.mk
        for l in due:
            s = mk.stocks[l['sym']]
            i = s.at(d)
            proceeds = l['units'] * s.open[i] - FEE
            self.cash += proceeds
            self.lots.remove(l)
            self.cb_trades.append((d, l['sym'], 'sell', proceeds, l['units'], s.open[i], ''))
        for sig in sorted(pending, key=lambda x: -x['volume']):
            sym, sector = sig['sym'], mk.sector[sig['sym']]
            s = mk.stocks[sym]
            i = s.at(d)
            assert s.dates[i] == d, (sym, d)
            in_sector = sum(l['sector'] == sector for l in self.lots)
            if in_sector >= max(cb.SECTOR_MIN, cb.math.floor(cb.SECTOR_PCT / 100 * (len(self.lots) + 1))):
                sig['outcome'] = 'sector cap'
                continue
            sig['outcome'] = 'bought'
            amount = min(MAX_TRADE, max(MIN_TRADE, TRADE_PCT / 100 * self.book()))
            short, paid = amount - self.cash, ''
            if short > 0:
                paid = 'borrow'
                pick = self.fund_to_sell(d)
                if pick:
                    n, _, sellable = pick
                    paid = f'sell {n}' if sellable >= short else f'sell {n} and borrow'
                    self.sell_fund(n, min(short, sellable) / self.fund_value_open(n, d), d, 'open', why='cash')
            units = (amount - FEE) / s.open[i]
            self.cash -= amount
            self.lots.append(dict(sym=sym, sector=sector, units=units, cost=amount - FEE, day=d))
            self.buys.append((d, amount - FEE))
            self.cb_trades.append((d, sym, 'buy', amount, units, s.open[i], paid))

    def fund_value_open(self, n, d):
        return self.units[n] * self.mk.fund_px(n, d, 'open')

    def alert(self, d):
        share = 100 * self.cb_inv() / self.book()
        for level in LEVELS:
            if share >= level and level not in self.above:
                self.alerts.append((d, f'share {level}'))
            (self.above.add if share >= level else self.above.discard)(level)
        spent = sum(c for b, c in self.buys if b > months_after(d, -SPEND_MONTHS))
        over = spent > SPEND_PCT / 100 * self.book()
        if over and not self.spending:
            self.alerts.append((d, 'spending'))
        self.spending = over
        self.st['max share %'] = max(self.st['max share %'], share)

    def run(self, end=None):
        mk, a, prev, pending = self.mk, self.a, None, []
        for d in [d for d in mk.days if a.start <= d <= end]:
            if prev and self.cash > 0:
                self.accrued += self.cash * ((1 + a.rate / 100) ** ((d - prev).days / 365) - 1)
            if prev is None or d.month != prev.month:
                self.deposit(d, a.initial if prev is None else a.monthly)
            self.opens(d, [l for l in self.lots if prev >= months_after(l['day'], EXIT_MONTHS)] if prev else [], pending)
            self.trend_close(d)
            self.alert(d)
            held = {l['sym'] for l in self.lots}
            pending = []
            for sym, volume in mk.matches.get(d, []):
                if sym not in held:
                    pending.append(dict(day=d, sym=sym, volume=volume, outcome='after the end'))
            self.signals += pending
            self.st['min cash $'] = min(self.st['min cash $'], self.cash)
            self.st['max open lots'] = max(self.st['max open lots'], len(self.lots))
            prev = d
        self.end = prev
        return self


def results(acc, mk, end):
    """Section 7's results for Comeback from its trades alone, as `golden.py`'s `results` has Trend's: SPY at the close of each trade's day."""
    spy = lambda d: mk.spy.close[mk.spy.at(d)]  # noqa: E731
    by_day = defaultdict(list)
    for t in acc.cb_trades:
        by_day[t[0]].append(t)
    units, spy_units, flows, spy_flows, values, put = {}, {}, [], [], [], 0.0
    first = acc.cb_trades[0][0]
    for d in [d for d in mk.days if first <= d <= end]:
        net = 0.0
        for _, sym, side, amount, u, _, _ in by_day[d]:
            if side == 'buy':
                units[sym], spy_units[sym] = u, amount / spy(d)
                flows.append((d, -amount)); spy_flows.append((d, -amount))
                put += amount
                net += amount
            else:
                units.pop(sym)
                flows.append((d, amount)); spy_flows.append((d, spy_units.pop(sym) * spy(d)))
                net -= amount
        close = lambda sym: mk.stocks[sym].close[mk.stocks[sym].at(d)]  # noqa: E731
        values.append((d, sum(u * close(sym) for sym, u in units.items()), net))
    value, spy_value = values[-1][1], sum(spy_units.values()) * spy(end)
    fall, worst, worst_return, _ = cb.risk(values)
    return dict(first=first.isoformat(), put=round(put, 2), value=round(value, 2), profit=round(value + sum(a for _, a in flows), 2),
                irr=round(cb.irr(flows, value, end), 6), spy_value=round(spy_value, 2),
                spy_profit=round(spy_value + sum(a for _, a in spy_flows), 2), spy_irr=round(cb.irr(spy_flows, spy_value, end), 6),
                largest_fall=round(fall, 6), worst_year=worst, worst_year_return=round(worst_return, 6))


def write(name, head, rows):
    with open(OUT / name, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def main():
    mk = cb.Market(START)
    args = cb.argparse.Namespace(start=START, initial=5000.0, monthly=600.0, rate=3.0)
    acc = ComebackAccount(mk, args).run(END)
    end = acc.end
    OUT.mkdir(parents=True, exist_ok=True)
    syms = sorted({s['sym'] for s in acc.signals})
    traded = {(t[1], t[0]) for t in acc.cb_trades}
    # No timestamp in the gzip header: the same run writes the same file.
    with open(OUT / 'prices.csv.gz', 'wb') as raw, gzip.GzipFile('', 'wb', 9, raw, mtime=0) as z, io.TextIOWrapper(z, newline='') as f:
        w = csv.writer(f)
        w.writerow(['symbol', 'day', 'close', 'volume', 'open'])
        for sym in syms:
            s = mk.stocks[sym]
            for day, close, volume, opened in zip(s.dates, s.close, s.volume, s.open):
                if PRICES_FROM <= day <= END:
                    w.writerow([sym, day.isoformat(), f'{close:.6g}', int(volume), f'{opened:.6g}' if (sym, day) in traded else ''])
    # The funds' opens on the days one is sold for a buy; their closes are Trend's fixtures (golden/prices.csv).
    fund_days = sorted({t[0] for t in acc.cb_trades if t[6].startswith('sell')})
    write('fund-opens.csv', ['fund', 'day', 'open'], [[n, d.isoformat(), f'{mk.fund_px(n, d, "open"):.6f}'] for d in fund_days for n in acc.units])
    write('stocks.csv', ['symbol', 'sector', 'member_from', 'member_to'],
          [[y, mk.sector[y], s.isoformat(), e.isoformat() if e else ''] for y in syms for s, e in mk.membership[y]])
    write('signals.csv', ['day', 'symbol', 'dollar_volume', 'outcome'],
          [[s['day'].isoformat(), s['sym'], f'{s["volume"]:.0f}', s['outcome']] for s in acc.signals])
    write('trades.csv', ['day', 'symbol', 'side', 'amount', 'units', 'price', 'paid'],
          [[d.isoformat(), y, side, f'{amount:.4f}', f'{units:.6f}', f'{px:.6f}', paid] for d, y, side, amount, units, px, paid in acc.cb_trades])
    write('trend-trades.csv', ['day', 'fund', 'side', 'amount'], [[t[0].isoformat(), t[1], t[2], f'{t[3]:.2f}'] for t in acc.trades])
    write('alerts.csv', ['day', 'alert'], [[d.isoformat(), what] for d, what in acc.alerts])
    value = acc.value(end)
    summary = dict(start=START.isoformat(), end=end.isoformat(), reserve_pct=g.RESERVE_PCT, min_fund_trade=g.MIN_TRADE, rate_pct=3.0,
                   initial=5000.0, monthly=600.0, trade_pct=TRADE_PCT, min_trade=MIN_TRADE, max_trade=MAX_TRADE, fee=FEE,
                   exit_months=EXIT_MONTHS, max_sector_pct=cb.SECTOR_PCT, sector_min_lots=cb.SECTOR_MIN,
                   deposited=round(acc.st['deposited $'], 2), interest=round(acc.st['interest $'], 2), cash=round(acc.cash, 2),
                   lowest_cash=round(acc.st['min cash $'], 2), value=round(value, 2), irr=round(cb.irr(acc.flows, value, end), 6),
                   signals=len(acc.signals), buys=sum(t[2] == 'buy' for t in acc.cb_trades), sales=sum(t[2] == 'sell' for t in acc.cb_trades),
                   open_lots=len(acc.lots), max_open_lots=int(acc.st['max open lots']), max_share_pct=round(acc.st['max share %'], 4),
                   invested=round(acc.cb_inv(), 2))
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    (OUT / 'results.json').write_text(json.dumps(results(acc, mk, end), indent=2) + '\n')
    print(json.dumps(summary, indent=2), json.dumps(results(acc, mk, end), indent=2))


if __name__ == '__main__':
    main()
