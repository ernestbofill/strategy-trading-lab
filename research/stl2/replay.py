"""Replays Comeback's signals from one uncapped QuantConnect run (qc_signals.py) with any cap, trade size, start or
hold, on STL2's money model (Trend from Yahoo, as combined.py). No QuantConnect run needed per variant.

    python research/stl2/replay.py                       # signals/qc-signals.log -> replay.md
    python research/stl2/replay.py --yahoo               # the same, from Yahoo's signals (check against combined.py)

Each signal is a lot path from the log: bought at the next open, worth its multiple of the buy price at 30, 91, 182, 365, 548
and 730 days, its lowest close on its day, delisted on its day. Between those points the value is interpolated
(log-linear), so the account's largest fall is an estimate; IRR, cash, deposits and the share on cost are exact.
Rules not in the log are combined.py's: Trend, the reserve, deposits, costs, the sector cap, one lot per stock.
"""
import argparse, bisect, datetime as dt, math, re
from collections import defaultdict
from pathlib import Path

import combined as cb
import stl_data as sd

D = dt.date
HORIZONS = (30, 91, 182, 365, 548, 730)  # marks; a lot can be sold at the last four
LOG = cb.HERE / 'signals' / 'qc-signals.log'


class Track:
    """One signal's lot: its points (day, multiple of the buy price) and how it ends."""

    def __init__(self, sig, buy, ticker, cid, sector, dv, marks, low, low_day, delisted):
        self.sig, self.buy, self.ticker, self.cid, self.sector, self.dv = sig, buy, ticker, cid, sector, dv
        self.marks, self.low, self.low_day, self.delisted = marks, low, low_day, delisted
        pts = {buy: 1.0}
        for h, m in zip(HORIZONS, marks):
            if m is not None:
                pts[buy + dt.timedelta(days=h + 1)] = m
        if low_day and low is not None and low_day not in pts:
            pts[low_day] = low
        self.dl_mult = marks[-1] if delisted and marks else (low if delisted else None)
        if delisted:
            pts = {k: v for k, v in pts.items() if k <= delisted}
            pts[delisted] = self.dl_mult
        self.days = sorted(pts)
        self.vals = [max(pts[k], 1e-4) for k in self.days]

    def mult(self, d):
        """The lot's multiple on day d, log-linear between its points."""
        i = bisect.bisect_right(self.days, d) - 1
        if i < 0:
            return 1.0
        if i >= len(self.days) - 1:
            return self.vals[-1]
        a, b = self.days[i], self.days[i + 1]
        f = (d - a).days / (b - a).days
        return math.exp(math.log(self.vals[i]) * (1 - f) + math.log(self.vals[i + 1]) * f)

    def exit(self, hold):
        """(day, multiple) the lot is sold at a `hold`-day exit, or at its delisting; None if not reached."""
        k = HORIZONS.index(hold)
        if self.delisted and self.delisted <= self.buy + dt.timedelta(days=hold + 1):
            return self.delisted, self.dl_mult
        if len(self.marks) > k and self.marks[k] is not None:
            return self.buy + dt.timedelta(days=hold + 1), self.marks[k]
        return None


def parse_log(path):
    n = len(HORIZONS)
    tracks = []
    day = lambda x: D.fromisoformat(x) if x else None
    num = lambda x: float(x) if x else None
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        i = line.find('SIG ')
        if i < 0:
            continue
        for rec in line[i + 4:].split(';'):
            f = rec.strip().split(',')
            if len(f) < 9 + n or not f[1]:
                continue
            marks = [num(x) for x in f[6:6 + n]]
            while marks and marks[-1] is None:
                marks.pop()
            tracks.append(Track(day(f[0]), day(f[1]), f[2], f[3], f[4] or f'unknown:{f[2]}', float(f[5]) * 1e6,
                                marks, num(f[6 + n]), day(f[7 + n]), day(f[8 + n])))
    return tracks


def yahoo_tracks(mk):
    """The same records from Yahoo's prices (survivors only), to check the replay against combined.py."""
    out = []
    for d, sigs in mk.signals.items():
        for y, dv in sigs:
            s = mk.stocks[y]
            i = s.at(d)
            if i + 1 >= len(s.dates):
                continue
            buy, px = s.dates[i + 1], s.open[i + 1]
            marks, low, low_day, k = [], 1.0, None, i + 1
            for h in HORIZONS:
                while k < len(s.dates) and (s.dates[k - 1] - buy).days < h:
                    if s.close[k] / px < low:
                        low, low_day = s.close[k] / px, s.dates[k]
                    k += 1
                if k >= len(s.dates):
                    break
                marks.append(s.open[k] / px)
            out.append(Track(d, buy, y, y, mk.sector[y], dv, marks, low, low_day, None))
    return out


class Book(cb.Account):
    """combined.Account with Comeback's lots on the tracks."""

    def lot_value(self, l, d):
        return l['units'] * l['track'].mult(d)

    def comeback_open(self, d, pending, sells):
        a = self.a
        # lots due today: the hold is over (sold at today's open) or the stock was delisted
        due = [l for l in self.lots if (l['exit'] and l['exit'][0] <= d)]
        for l in due:
            proceeds = max(0.0, l['units'] * l['exit'][1] * (1 - cb.STOCK_SPREAD / 100) - cb.STOCK_FEE)
            self.cash += proceeds
            self.cb_flows.append((d, proceeds))
            self.cb_spy.append((d, l['spy'] * self.spy_open(d)))
            self.lots.remove(l)
            self.closed.append(dict(l, sold=d, proceeds=proceeds))
            self.st['comeback sales'] += 1
        held = {l['sym'] for l in self.lots}
        for t, _ in sorted(pending, key=lambda x: -x[1]):
            if t.buy != d or t.cid in held:
                self.st['skipped: held or no price'] += 1
                continue
            in_sector = sum(1 for l in self.lots if l['sector'] == t.sector)
            if in_sector >= max(cb.SECTOR_MIN, math.floor(cb.SECTOR_PCT / 100 * (len(self.lots) + 1))):
                self.st['sector capped'] += 1
                continue
            tot = self.trend_inv() + self.cb_inv() + self.cash
            if tot > 0 and 100 * self.cb_inv() / tot >= a.flat[1]:
                self.st['capped (dropped)'] += 1
                self.st[f'capped {d.year}'] += 1
                continue
            amount = min(max(a.trade, a.flat[0] / 100 * tot), a.flat[2])
            roll = getattr(a, 'roll', None)
            if roll:
                recent = sum(c for b, c in self.buys if (d - b).days < roll[0])
                room = roll[1] / 100 * tot - recent
                if room < a.trade:
                    self.st['rolling capped (dropped)'] += 1
                    self.st[f'rolling capped {d.year}'] += 1
                    continue
                if room < amount:
                    amount = room
                    self.st['rolling capped (cut)'] += 1
            if self.cash < amount:
                short = amount - max(self.cash, 0.0)
                self.st['buys short of cash'] += 1
                if a.short == 'sell+add':
                    self.sell_for_cash(short, d)
                    short = amount - max(self.cash, 0.0)
                if short > 0:
                    self.deposit(d, short)
                    self.st['extra deposits $'] += short
                    self.extra[d.year] += short
            units = (amount - cb.STOCK_FEE) * (1 - cb.STOCK_SPREAD / 100)  # in multiples of the buy price
            self.cash -= amount
            self.lots.append(dict(sym=t.cid, sector=t.sector, units=units, cost=amount, day=d, track=t,
                                  exit=t.exit(getattr(a, 'hold', 730)), spy=amount / self.spy_open(d)))
            held.add(t.cid)
            self.cb_flows.append((d, -amount))
            self.cb_spy.append((d, -amount))
            self.st['comeback buys'] += 1
            self.st[f'buys {d.year}'] += 1
            self.st['comeback bought $'] += amount
            self.buys.append((d, amount))
        self.st['max open lots'] = max(self.st['max open lots'], len(self.lots))
        self.st['max comeback invested $'] = max(self.st['max comeback invested $'], self.cb_inv())


def market(start, tracks_from):
    mk = cb.Market(start, with_stocks=tracks_from == 'yahoo')
    tracks = yahoo_tracks(mk) if tracks_from == 'yahoo' else parse_log(tracks_from)
    mk.signals = defaultdict(list)
    for t in tracks:
        mk.signals[t.sig].append((t, t.dv))
    return mk, tracks


def variants(start):
    A = lambda **k: argparse.Namespace(**{**dict(start=start, initial=5000.0, monthly=600.0, reserve=1000.0, rate=3.0,
                                                trade=300.0, flat=(2.0, 70.0, 5000.0), cap=100.0, short='sell+add',
                                                trend=True, comeback=True), **k})
    out = [('Now: 70% limit, no rolling cap', A())]
    for m, days in {4: 122, 6: 183, 9: 274}.items():
        for s in (33, 50, 67):
            out.append((f'{m} months, {s}% of the limit', A(roll=(days, s * 0.7))))
    out.append(('6 months, 50%, no 70% limit', A(flat=(2.0, 100.0, 5000.0), roll=(183, 35.0))))
    out.append(('Trend alone', A(comeback=False)))
    return out


def lot_years(acc):
    by = defaultdict(list)
    for l in acc.closed:
        by[l['day'].year].append(l['proceeds'] / l['cost'] - 1)
    for l in acc.lots:
        by[l['day'].year].append(acc.lot_value(l, acc.end) / l['cost'] - 1)
    return by


def table(mk, start):
    rows = []
    for name, args in variants(start):
        acc = Book(mk, args).run()
        r = cb.summarize(name, acc, mk)
        r['lots'] = lot_years(acc)
        rows.append(r)
    out = [sd.md_table(['Run', 'IRR', 'Value', 'Extra deposits', 'Sold from Trend', 'Largest fall', '2008', 'Buys',
                        'Dropped at 70% / by rolling cap', 'Comeback IRR (SPY same days)'],
                       [[r['run'], cb.pct(r['irr']), cb.money(r['value']), cb.money(r.get('extra deposits $', 0)),
                         cb.money(r.get('sold for cash $', 0)), cb.pct(r['max_dd']), cb.pct(r['years'].get(2008, 0)),
                         int(r.get('comeback buys', 0)),
                         f"{int(r.get('capped (dropped)', 0))} / {int(r.get('rolling capped (dropped)', 0))}",
                         f"{cb.pct(r['cb_irr'])} ({cb.pct(r['cb_spy_irr'])})" if 'cb_irr' in r else ''] for r in rows]), '']
    years = [y for y in range(2006, 2027) if any(r.get(f'buys {y}') for r in rows)]
    out += ['Buys by year / average return of those lots (sold, or at the last value if open):', '',
            sd.md_table(['Run'] + [str(y) for y in years],
                        [[r['run']] + [f"{int(r.get(f'buys {y}', 0))} / {cb.pct(sum(r['lots'][y]) / len(r['lots'][y]))}"
                                       if r['lots'].get(y) else '0' for y in years] for r in rows if 'cb_irr' in r]), '']
    return rows, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--log', default=str(LOG))
    ap.add_argument('--yahoo', action='store_true')
    ap.add_argument('--starts', default='2007-01-01,2010-01-01')
    ap.add_argument('--out', default=None)
    a = ap.parse_args()
    starts = [D.fromisoformat(s) for s in a.starts.split(',')]
    src = 'yahoo' if a.yahoo else a.log
    mk, tracks = market(min(starts), src)
    print(f'{len(tracks)} signals from {"Yahoo" if a.yahoo else a.log}', flush=True)
    lines = ['# Comeback replayed from one uncapped signal set', '',
             f'Made by `research/stl2/replay.py` from {"Yahoo" if a.yahoo else "QuantConnect (qc_signals.py)"}: '
             f'{len(tracks)} signals, {sum(1 for t in tracks if t.delisted)} delisted. Trend from Yahoo to {mk.days[-1]}. '
             '2% of invested amounts + cash a trade (300 to 5,000), no buy at a 70% share, Trend sold first when cash is '
             'short, then an extra deposit. Rolling cap: buys in the last 4, 6 or 9 months at most 33%, 50% or 67% of '
             'the 70% limit. The largest fall is an estimate (lots interpolated between their marks).', '']
    for start in starts:
        _, t = table(mk, start)
        lines += [f'## From {start}', ''] + t
        print(f'{start} done', flush=True)
    out = Path(a.out) if a.out else cb.HERE / ('replay-yahoo.md' if a.yahoo else 'replay.md')
    out.write_text('\n'.join(lines), encoding='utf-8')
    print(out)


if __name__ == '__main__':
    main()
