"""STL2 money model: Trend + Leaders v2 (and optionally Comeback v2) on one budget.

    python3 research/stl2/trend_leaders.py   # writes research/stl2/trend-leaders.md

Reuses STL2's exact Trend rules, deposit schedule, costs, cash interest, and Spanish progressive
savings tax from `combined.py`:
  - 5,000 initial deposit, 600 on the first trading day of each later month, 1,000 reserve, 3% cash interest.
  - Trend: SPY 45% and DAX 30% (trend share 100%, SMA 200 +3%/-3%/+20%), QQQ 25% (always in), in USD.
  - Costs: funds 0.06% (SPY), 0.12% (DAX), 0.08% (QQQ) + TER; stocks $1 + 0.1% spread.
  - Tax: Spain's 2025 savings scale (19-30%), 4-year FIFO loss carryforward, paid each July from cash
    (short: Trend sold first, then extra deposit). Reported both as held and sold at the end.

Leaders v2 rules (research/leaders/leaders.spec.md, verified in QuantConnect backtest cfe66a007840eca522a810de5fbc5af0):
  - Candidate pool (Yahoo offline proxy for QQQ ∩ SPY): Nasdaq-listed S&P 500 members of the day
    (`research/leaders/exchanges.csv` == NASDAQ + point-in-time S&P 500 membership).
  - Buy signal on close: SPY >= SMA 200, stock 252d return >= 70% + max(0, SPY 252d return),
    stock 15%-25% below its 252d high, >= 252 trading days since last buy of that stock (and
    optional max 1 open lot per stock). Executed at next trading day's open.
  - Sell rules tested (winners from QuantConnect):
      * `naive_12m`: sell at next open after 252 trading days held.
      * `leave` (and `1/stock + leave`): hold until the stock leaves the S&P 500 (Yahoo proxy for
        leaving QQQ ∩ SPY), executed at next open.

Limits: Yahoo lacks delisted S&P 500 stocks (affects 2008-09 Comeback heavily and long-hold Leaders
slightly — in QuantConnect only 2 of 59 buys delisted on Leave and 0 on Naive 12m). Use
`research/stl2/qc_trend_leaders.py` for the survivorship-free QuantConnect check on official QQQ ∩ SPY.
"""
import argparse
import csv
import datetime as dt
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

import combined as cb  # noqa: E402
import periods as pr  # noqa: E402
import stl_data as sd  # noqa: E402

D = dt.date
EXCHANGES_CSV = ROOT / 'leaders' / 'exchanges.csv'

# Leaders v2 defaults (settled spec)
LD_TH = 0.70
LD_DD_LO, LD_DD_HI = 0.15, 0.25
LD_REPEAT_DAYS = 252
LD_NAIVE_DAYS = 252


def load_nasdaq_set():
    out = set()
    with open(EXCHANGES_CSV, newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            if r.get('exchange', '').upper() == 'NASDAQ':
                out.add(r['symbol'])
    return out


class MarketWithLeaders(cb.Market):
    """Extends STL2's Market with precomputed Leaders v2 daily signals on Nasdaq-listed S&P 500."""

    def __init__(self, start):
        super().__init__(start, with_stocks=True)
        self.nasdaq = load_nasdaq_set()
        self.spy_ret252 = {}
        self.spy_above_sma200 = {}
        s = self.spy
        spy_sma = self.fund_sma['SPY']
        for i, d in enumerate(s.dates):
            if i >= 252 and s.close[i - 252] > 0:
                self.spy_ret252[d] = s.close[i] / s.close[i - 252] - 1.0
            if spy_sma[i] is not None:
                self.spy_above_sma200[d] = s.close[i] >= spy_sma[i]

        # Precompute raw Leaders signals by date: date -> list of (sym, rs, dv50)
        # Note: repeat cooldown and max_per_stock are enforced per Account at runtime.
        self.ld_signals = defaultdict(list)
        for y, st in self.stocks.items():
            if y not in self.nasdaq:
                continue
            c, v = st.close, st.volume
            n = len(c)
            if n < 260:
                continue
            h252 = cb.rolling_ext(c, 252, True)
            dv50 = cb.sma([c[i] * v[i] for i in range(n)], 50)
            for i, d in enumerate(st.dates):
                if i < 252 or d < start or h252[i] is None or h252[i] <= 0 or c[i - 252] <= 0:
                    continue
                if not self.spy_above_sma200.get(d, False):
                    continue
                spy_r = self.spy_ret252.get(d)
                if spy_r is None:
                    continue
                if not self.member(y, d):
                    continue
                g = c[i] / c[i - 252] - 1.0
                rs = g - spy_r
                if g < LD_TH or rs < LD_TH:
                    continue
                dd = (h252[i] - c[i]) / h252[i]
                if LD_DD_LO <= dd <= LD_DD_HI:
                    self.ld_signals[d].append((y, rs, dv50[i] or 0.0))


class CombinedAccount(cb.Account):
    """STL2 Account supporting Trend + Comeback v2 + Leaders v2 on one shared budget."""

    def __init__(self, mk, a):
        super().__init__(mk, a)
        self.ld_lots = []
        self.ld_closed = []
        self.ld_flows = []
        self.ld_spy = []
        self.ld_last_buy = {}  # sym -> trading day index k
        self.ld_share_year = defaultdict(float)

    def ld_inv(self):
        return sum(l['cost'] for l in self.ld_lots)

    def total_book(self):
        return self.trend_inv() + self.cb_inv() + self.ld_inv() + self.cash

    def value(self, d):
        return (self.cash
                + sum(self.fund_value(n, d) for n in self.units)
                + sum(self.lot_value(l, d) for l in self.lots)
                + sum(self.lot_value(l, d) for l in self.ld_lots))

    def exit_tax(self, d):
        due = 0.0
        for y in (d.year - 1,):
            if y >= self.a.start.year and y not in self.taxed:
                due += cb.spanish_tax(self.taxable(y))
        unreal = (sum(self.fund_value(n, d) - self.inv[n] for n in self.units)
                  + sum(self.lot_value(l, d) - l['cost'] for l in self.lots)
                  + sum(self.lot_value(l, d) - l['cost'] for l in self.ld_lots))
        return due + cb.spanish_tax(self.taxable(d.year, unreal, keep=True))

    def _fund_cash(self, amount, d, short_mode):
        if self.cash >= amount:
            return True
        short = amount - max(self.cash, 0.0)
        if short_mode == 'skip':
            return False
        self.st['ld short of cash'] += 1
        if short_mode == 'sell+add':
            self.sell_for_cash(short, d)
            short = amount - max(self.cash, 0.0)
        if short_mode in ('add', 'sell+add') and short > 0:
            self.deposit(d, short)
            self.st['extra deposits $'] += short
            self.extra[d.year] += short
        elif short_mode == 'sell':
            self.sell_for_cash(short, d)
        return True

    def leaders_open(self, d, day_idx, pending_buys, pending_sells):
        mk = self.mk
        # 1. Execute queued sells at today's open
        for l in pending_sells:
            s = mk.stocks[l['sym']]
            i = s.at(d)
            px = s.open[i] if s.dates[i] == d else s.close[i]
            proceeds = l['units'] * px * (1 - cb.STOCK_SPREAD / 100) - cb.STOCK_FEE
            self.gains[d.year] += proceeds - l['cost']
            self.cash += proceeds
            self.ld_flows.append((d, proceeds))
            self.ld_spy.append((d, l['spy'] * self.spy_open(d)))
            self.ld_lots.remove(l)
            self.ld_closed.append(dict(l, sold=d, proceeds=proceeds))
            self.st['ld sales'] += 1

        # 2. Execute queued buys at today's open (ranked by highest 12m RS, tie-break dv50)
        ld_flat = getattr(self.a, 'ld_flat', None)  # (pct, limit_share, max_usd)
        ld_trade = getattr(self.a, 'ld_trade', 300.0)
        ld_max_per = getattr(self.a, 'ld_max_per', None)
        ld_exclude = set(getattr(self.a, 'ld_exclude', ()))
        ld_short = getattr(self.a, 'ld_short', self.a.short)

        for sym, rs, dv50 in sorted(pending_buys, key=lambda x: (-x[1], -x[2])):
            if sym in ld_exclude:
                continue
            s = mk.stocks[sym]
            i = s.at(d)
            if s.dates[i] != d:
                continue
            last_k = self.ld_last_buy.get(sym)
            if last_k is not None and day_idx - last_k < LD_REPEAT_DAYS:
                continue
            if ld_max_per is not None:
                n_open_sym = sum(1 for l in self.ld_lots if l['sym'] == sym)
                if n_open_sym >= ld_max_per:
                    continue
            tot = self.total_book()
            amount = ld_trade
            if ld_flat:
                pct_, lim_, max_usd = ld_flat
                if lim_ < 100 and tot > 0 and 100 * self.ld_inv() / tot >= lim_:
                    self.st['ld capped'] += 1
                    continue
                amount = max(ld_trade, pct_ / 100 * tot)
                if max_usd is not None:
                    amount = min(amount, max_usd)
            if not self._fund_cash(amount, d, ld_short):
                self.st['ld skipped no cash'] += 1
                continue
            px = s.open[i]
            units = (amount - cb.STOCK_FEE) * (1 - cb.STOCK_SPREAD / 100) / px
            self.cash -= amount
            self.ld_lots.append(dict(
                sym=sym, sector=mk.sector[sym], units=units, cost=amount,
                day=d, buy_idx=day_idx, spy=amount / self.spy_open(d),
            ))
            self.ld_last_buy[sym] = day_idx
            self.ld_flows.append((d, -amount))
            self.ld_spy.append((d, -amount))
            self.st['ld buys'] += 1
            self.st[f'ld buys {d.year}'] += 1
            self.st['ld bought $'] += amount

        self.st['ld max open lots'] = max(self.st['ld max open lots'], len(self.ld_lots))
        self.st['ld max invested $'] = max(self.st['ld max invested $'], self.ld_inv())

    def run(self, end=None):
        mk, a = self.mk, self.a
        days = [d for d in mk.days if d >= a.start and (end is None or d <= end)]
        cb_pending = []
        ld_pending_buys = []
        ld_pending_sells = []
        prev = None
        ld_exit = getattr(a, 'ld_exit', 'naive_12m')
        for k, d in enumerate(days):
            dep, self.today_dep = 0.0, 0.0
            if prev and self.cash > 0:
                self.accrued += self.cash * ((1 + a.rate / 100) ** ((d - prev).days / 365) - 1)
            if prev:
                self.ter(d, prev)
            if k == 0:
                dep = a.initial
            elif d.month != prev.month:
                dep = a.monthly
            if dep:
                self.deposit(d, dep)
            if getattr(a, 'tax', False) and d.month >= cb.TAX_MONTH and d.year - 1 not in self.taxed and d.year - 1 >= a.start.year:
                self.pay_tax(d.year - 1, d)
            if a.comeback:
                cb_sells = [l for l in self.lots if prev and (prev - l['day']).days >= cb.HOLD_DAYS]
                self.comeback_open(d, cb_pending, cb_sells)
            if getattr(a, 'leaders', False):
                self.leaders_open(d, k, ld_pending_buys, ld_pending_sells)
            if a.trend:
                self.trend_close(d)

            # Evaluate signals on today's close for tomorrow's open
            cb_pending = list(mk.signals.get(d, [])) if a.comeback else []
            self.st['signals'] += len(cb_pending)
            if getattr(a, 'leaders', False):
                ld_pending_sells = []
                for l in self.ld_lots:
                    if ld_exit == 'naive_12m' and (k - l['buy_idx']) >= LD_NAIVE_DAYS:
                        ld_pending_sells.append(l)
                    elif ld_exit == 'leave' and not mk.member(l['sym'], d):
                        ld_pending_sells.append(l)
                ld_pending_buys = list(mk.ld_signals.get(d, []))
            else:
                ld_pending_sells = []
                ld_pending_buys = []

            v = self.value(d)
            self.values.append((d, v, self.today_dep))
            self.st['min cash $'] = min(self.st['min cash $'], self.cash)
            tot = self.total_book()
            if tot > 0:
                self.st['max comeback share %'] = max(self.st['max comeback share %'], 100 * self.cb_inv() / tot)
                self.share_year[d.year] = max(self.share_year[d.year], 100 * self.cb_inv() / tot)
                self.st['ld max share %'] = max(self.st['ld max share %'], 100 * self.ld_inv() / tot)
                self.ld_share_year[d.year] = max(self.ld_share_year[d.year], 100 * self.ld_inv() / tot)
                ldv = sum(self.lot_value(l, d) for l in self.ld_lots)
                self.st['ld max share value %'] = max(self.st['ld max share value %'], 100 * ldv / v if v > 0 else 0)
            prev = d
        self.end = prev
        return self


def summarize_full(name, acc, mk):
    r = cb.summarize(name, acc, mk)
    end = acc.end
    tax = acc.exit_tax(end) if acc.a.tax else 0.0
    r['exit_tax'] = tax
    r['irr_sold'] = cb.irr(acc.flows, r['value'] - tax, end) if acc.a.tax else r['irr']
    put = r['deposited']
    r['spy_sold'] = cb.irr(acc.flows, r['spy_value'] - cb.spanish_tax(max(0.0, r['spy_value'] - put)), end)
    if acc.ld_flows:
        lv = sum(acc.lot_value(l, end) for l in acc.ld_lots)
        r['ld_irr'] = cb.irr(acc.ld_flows, lv, end)
        su = sum(l['spy'] for l in acc.ld_lots)
        r['ld_spy_irr'] = cb.irr(acc.ld_spy, su * mk.spy.close[mk.spy.at(end)], end)
        r['ld_value'] = lv
        r['ld_profit'] = lv + sum(f for _, f in acc.ld_flows)
    return r


def make_ns(start, **kw):
    defaults = dict(
        start=start, initial=5000.0, monthly=600.0, reserve=1000.0, rate=3.0,
        trade=300.0, flat=(3.0, 100.0, 1000.0), cap=100.0, short='sell+add',
        trend=True, comeback=False, leaders=False, tax=True,
        ld_trade=300.0, ld_flat=(3.0, 100.0, 1000.0), ld_exit='naive_12m',
        ld_max_per=None, ld_exclude=(),
    )
    defaults.update(kw)
    return argparse.Namespace(**defaults)


def long_variants(start):
    return [
        ('Trend alone', make_ns(start)),
        ('Trend + Leaders (Naive 12m, 3% 300-1k, sell+add)',
         make_ns(start, leaders=True, ld_exit='naive_12m', ld_flat=(3.0, 100.0, 1000.0), short='sell+add')),
        ('Trend + Leaders (Naive 12m, 3% 300-5k, sell+add)',
         make_ns(start, leaders=True, ld_exit='naive_12m', ld_flat=(3.0, 100.0, 5000.0), short='sell+add')),
        ('Trend + Leaders (Naive 12m, 5% 300-5k, sell+add)',
         make_ns(start, leaders=True, ld_exit='naive_12m', ld_flat=(5.0, 100.0, 5000.0), short='sell+add')),
        ('Trend + Leaders (Naive 12m, 3% 300-5k, add only)',
         make_ns(start, leaders=True, ld_exit='naive_12m', ld_flat=(3.0, 100.0, 5000.0), short='add')),
        ('Trend + Leaders (1/stk + Leave, 3% 300-1k, sell+add)',
         make_ns(start, leaders=True, ld_exit='leave', ld_max_per=1, ld_flat=(3.0, 100.0, 1000.0), short='sell+add')),
        ('Trend + Leaders (1/stk + Leave, 3% 300-5k, sell+add)',
         make_ns(start, leaders=True, ld_exit='leave', ld_max_per=1, ld_flat=(3.0, 100.0, 5000.0), short='sell+add')),
        ('Trend + Leaders (1/stk + Leave, 3% 300-5k, cap 50%)',
         make_ns(start, leaders=True, ld_exit='leave', ld_max_per=1, ld_flat=(3.0, 50.0, 5000.0), short='sell+add')),
        ('Trend + Leaders (1/stk + Leave, 3% 300-5k, add only)',
         make_ns(start, leaders=True, ld_exit='leave', ld_max_per=1, ld_flat=(3.0, 100.0, 5000.0), short='add')),
        ('Trend + Leaders (1/stk + Leave, 3% 300-5k, ex-NVDA)',
         make_ns(start, leaders=True, ld_exit='leave', ld_max_per=1, ld_flat=(3.0, 100.0, 5000.0), short='sell+add', ld_exclude=('NVDA',))),
        ('Trend + Leaders (Leave 252d, 3% 300-5k, sell+add)',
         make_ns(start, leaders=True, ld_exit='leave', ld_max_per=None, ld_flat=(3.0, 100.0, 5000.0), short='sell+add')),
        ('Trend + Leaders (Leave 252d, 3% 300-5k, ex-NVDA)',
         make_ns(start, leaders=True, ld_exit='leave', ld_max_per=None, ld_flat=(3.0, 100.0, 5000.0), short='sell+add', ld_exclude=('NVDA',))),
        ('Trend + Comeback v2 (3% 300-1k, sell+add)',
         make_ns(start, comeback=True, flat=(3.0, 100.0, 1000.0), short='sell+add')),
        ('Trend + Comeback v2 (3% 300-5k, sell+add)',
         make_ns(start, comeback=True, flat=(3.0, 100.0, 5000.0), short='sell+add')),
        ('Trend + Comeback + Leaders Naive 12m (3% 300-5k)',
         make_ns(start, comeback=True, leaders=True, flat=(3.0, 100.0, 5000.0), ld_exit='naive_12m', ld_flat=(3.0, 100.0, 5000.0), short='sell+add')),
        ('Trend + Comeback + Leaders 1/stk Leave (3% 300-5k)',
         make_ns(start, comeback=True, leaders=True, flat=(3.0, 100.0, 5000.0), ld_exit='leave', ld_max_per=1, ld_flat=(3.0, 100.0, 5000.0), short='sell+add')),
        ('Trend (no QQQ: 60/40) + Leaders 1/stk Leave (3% 300-5k)',
         make_ns(start, leaders=True, ld_exit='leave', ld_max_per=1, ld_flat=(3.0, 100.0, 5000.0), short='sell+add', _no_qqq=True)),
    ]


def period_variants(start):
    """5-year period tests at Ernest's current STL2 sizing: 3% (300-1,000), sell Trend first, after Spanish tax."""
    return [
        ('Trend alone', make_ns(start, tax=True)),
        ('Trend + Leaders Naive 12m (3% 300-1k)',
         make_ns(start, leaders=True, ld_exit='naive_12m', ld_flat=(3.0, 100.0, 1000.0), short='sell+add', tax=True)),
        ('Trend + Leaders 1/stk Leave (3% 300-1k)',
         make_ns(start, leaders=True, ld_exit='leave', ld_max_per=1, ld_flat=(3.0, 100.0, 1000.0), short='sell+add', tax=True)),
        ('Trend + Comeback v2 (3% 300-1k)',
         make_ns(start, comeback=True, flat=(3.0, 100.0, 1000.0), short='sell+add', tax=True)),
        ('Trend + Comeback + Leaders Naive 12m',
         make_ns(start, comeback=True, leaders=True, flat=(3.0, 100.0, 1000.0), ld_exit='naive_12m', ld_flat=(3.0, 100.0, 1000.0), short='sell+add', tax=True)),
        ('Trend + Comeback + Leaders 1/stk Leave',
         make_ns(start, comeback=True, leaders=True, flat=(3.0, 100.0, 1000.0), ld_exit='leave', ld_max_per=1, ld_flat=(3.0, 100.0, 1000.0), short='sell+add', tax=True)),
    ]


def run_with_sleeves(mk, args, end=None):
    base = list(cb.SLEEVES)
    if getattr(args, '_no_qqq', False):
        cb.SLEEVES[:] = [
            ('SPY', 'SPY', 0.60, 1.0, 0.06, 0.07),
            ('DAX', '^GDAXI', 0.40, 1.0, 0.12, 0.10),
            ('QQQ', 'QQQ', 0.00, 0.0, 0.08, 0.20),
        ]
    try:
        acc = CombinedAccount(mk, args).run(end=end)
    finally:
        cb.SLEEVES[:] = base
    return acc


def fmt_edge(a, b):
    diff = (a - b) * 100
    return f"{'+' if diff >= 0 else ''}{diff:.1f}"


def main():
    mk = MarketWithLeaders(D(2007, 1, 1))
    last = mk.days[-1]
    n_nasdaq = sum(1 for y in mk.stocks if y in mk.nasdaq)
    print(f'{len(mk.stocks)} S&P 500 stocks ({n_nasdaq} Nasdaq), prices to {last}', flush=True)

    lines = [
        '# STL2: Trend + Leaders v2 on one budget',
        '',
        f'Made by `research/stl2/trend_leaders.py` (Yahoo dataset to {last}, Nasdaq-listed S&P 500 proxy for `QQQ ∩ SPY`). '
        'Same STL2 defaults as `combined.py` and `taxes.py`: $5,000 start + $600/month, $1,000 reserve, 3% cash, '
        'Trend (`SPY` 45% / `DAX` 30% trend-managed, `QQQ` 25% always in), Spain 2025 savings tax (19–30%, 4-year '
        'carryforward, paid every July). *Held*: tax paid along the way, account kept at end; *Sold*: after closing '
        'all open positions and paying exit tax. *SPY* buys every deposit (including extra deposits) into `SPY` and '
        'pays Spanish tax only at the end.',
        '',
        '> **Yahoo proxy caveat:** Yahoo lacks delisted stocks (especially 2008–09 Comeback; in QuantConnect Leaders v2 '
        'had only 2/59 delisted on `Leave` and 0/59 on `Naive 12m`). Use `research/stl2/qc_trend_leaders.py` to verify '
        'survivorship-free on official `QQQ ∩ SPY`.',
        '',
    ]

    # 1. Long runs: 2010-01-01 and 2007-01-01
    for start in (D(2010, 1, 1), D(2007, 1, 1)):
        print(f'\n=== Long run from {start} ===', flush=True)
        rows = []
        r0_flows = None
        for name, args in long_variants(start):
            acc = run_with_sleeves(mk, args)
            if r0_flows is None:
                r0_flows = list(acc.flows)
            r = summarize_full(name, acc, mk)
            rows.append(r)
            print(f"{name:55s} | held {r['irr']:.1%} | sold {r['irr_sold']:.1%} (vs SPY {fmt_edge(r['irr_sold'], r['spy_sold'])}) | DD {r['max_dd']:.1%} | 2022 {r['years'].get(2022, 0):.1%}", flush=True)

        r0 = rows[0]
        spy_yr22 = cb.risk(cb.spy_baseline(mk, r0_flows, last))[3].get(2022, 0.0)
        lines += [
            f'## From {start} (after Spanish tax)',
            '',
            sd.md_table(
                ['Variant', 'IRR held', 'IRR sold (vs SPY)', 'End sold $', 'Max DD', '2022',
                 'Put in (extra)', 'Sold Trend $', 'Tax paid / exit', 'LD buys (max lots)', 'LD peak share (cost/val)', 'LD IRR (SPY)'],
                [[
                    r['run'],
                    cb.pct(r['irr']),
                    f"{cb.pct(r['irr_sold'])} ({fmt_edge(r['irr_sold'], r['spy_sold'])})",
                    cb.money(r['value'] - r['exit_tax']),
                    cb.pct(r['max_dd']),
                    cb.pct(r['years'].get(2022, 0.0)),
                    f"{cb.money(r['deposited'])} ({cb.money(r.get('extra deposits $', 0))})",
                    cb.money(r.get('sold for cash $', 0)),
                    f"{cb.money(r.get('tax paid $', 0))} / {cb.money(r['exit_tax'])}",
                    f"{int(r.get('ld buys', 0))} ({int(r.get('ld max open lots', 0))})" if r.get('ld buys', 0) else '—',
                    f"{r.get('ld max share %', 0):.0f}% / {r.get('ld max share value %', 0):.0f}%" if r.get('ld buys', 0) else '—',
                    f"{cb.pct(r['ld_irr'])} ({cb.pct(r['ld_spy_irr'])})" if 'ld_irr' in r else '—',
                ] for r in rows] + [[
                    'SPY same deposits (never sold)',
                    cb.pct(r0['spy_irr']),
                    f"{cb.pct(r0['spy_sold'])} (+0.0)",
                    cb.money(r0['spy_value'] - cb.spanish_tax(max(0.0, r0['spy_value'] - r0['deposited']))),
                    cb.pct(r0['spy_dd']),
                    cb.pct(spy_yr22),
                    cb.money(r0['deposited']),
                    '0',
                    f"0 / {cb.money(cb.spanish_tax(max(0.0, r0['spy_value'] - r0['deposited'])))}",
                    '—', '—', '—',
                ]]
            ),
            '',
        ]

    # 2. Fresh 5-year periods from 2011 every 2 years (matching research/stl2/periods-5y.md)
    print('\n=== 5-year periods from 2011 (3% 300-1,000, sell+add, after Spanish tax sold) ===', flush=True)
    ps = pr.build_periods(last, length=5, step=2, start_year=2011)
    p_names = [n for n, _ in period_variants(ps[0]['start'])]
    per_results = []
    for p in ps:
        prows = []
        for name, args in period_variants(p['start']):
            acc = run_with_sleeves(mk, args, end=p['end'])
            prows.append(summarize_full(name, acc, mk))
        per_results.append((p, prows))
        print(f"{p['label']}: " + ' | '.join(f"{r['run'][:18]}={r['irr_sold']:.1%}" for r in prows) + f" | SPY={prows[0]['spy_sold']:.1%}", flush=True)

    lines += [
        '## Fresh 5-year periods from 2011 (3% 300–1,000, `sell+add`, after Spanish tax sold)',
        '',
        'Matches `research/stl2/periods-5y.md` (`2011–15` to `2023–27`). Each period is a fresh account ($5,000 + $600/mo). '
        'Cells show **after-tax sold IRR** (and max drawdown in brackets).',
        '',
        sd.md_table(
            ['Period', 'SPY sold (DD)', 'Trend alone', 'Trend + LD Naive 12m', 'Trend + LD 1/stk Leave',
             'Trend + Comeback', 'Trend + CB + LD Naive 12m', 'Trend + CB + LD 1/stk Leave', 'LD / CB buys'],
            [[
                p['label'] + (f' (to {last})' if p['partial'] else ''),
                f"{cb.pct(prows[0]['spy_sold'])} ({cb.pct(prows[0]['spy_dd'])})",
                f"{cb.pct(prows[0]['irr_sold'])} ({cb.pct(prows[0]['max_dd'])})",
                f"{cb.pct(prows[1]['irr_sold'])} ({cb.pct(prows[1]['max_dd'])})",
                f"{cb.pct(prows[2]['irr_sold'])} ({cb.pct(prows[2]['max_dd'])})",
                f"{cb.pct(prows[3]['irr_sold'])} ({cb.pct(prows[3]['max_dd'])})",
                f"{cb.pct(prows[4]['irr_sold'])} ({cb.pct(prows[4]['max_dd'])})",
                f"{cb.pct(prows[5]['irr_sold'])} ({cb.pct(prows[5]['max_dd'])})",
                f"{int(prows[1].get('ld buys', 0))} / {int(prows[3].get('comeback buys', 0))}",
            ] for p, prows in per_results]
        ),
        '',
    ]

    # Summary over the 7 periods
    summ = []
    for idx, name in enumerate(p_names):
        irrs = [prows[idx]['irr_sold'] for _, prows in per_results]
        edges = [prows[idx]['irr_sold'] - prows[idx]['spy_sold'] for _, prows in per_results]
        dds = [prows[idx]['max_dd'] for _, prows in per_results]
        extra_max = max(prows[idx].get('extra deposits $', 0.0) for _, prows in per_results)
        sold_mean = statistics.mean(prows[idx].get('sold for cash $', 0.0) for _, prows in per_results)
        summ.append([
            name,
            cb.pct(statistics.mean(irrs)),
            cb.pct(statistics.median(irrs)),
            f"{'+' if statistics.mean(edges) >= 0 else ''}{statistics.mean(edges) * 100:.1f} pts",
            f"{sum(e > 0 for e in edges)} / {len(edges)}",
            cb.pct(min(irrs)),
            cb.pct(min(dds)),
            cb.money(sold_mean),
            cb.money(extra_max),
        ])
    spy_irrs = [prows[0]['spy_sold'] for _, prows in per_results]
    spy_dds = [prows[0]['spy_dd'] for _, prows in per_results]
    summ.append([
        'SPY same deposits (sold)',
        cb.pct(statistics.mean(spy_irrs)),
        cb.pct(statistics.median(spy_irrs)),
        '+0.0 pts', '—', cb.pct(min(spy_irrs)), cb.pct(min(spy_dds)), '0', '0',
    ])

    lines += [
        '### Summary across all 7 five-year periods (after Spanish tax sold)',
        '',
        sd.md_table(
            ['Variant', 'Mean IRR', 'Median IRR', 'Mean vs SPY', 'Periods > SPY', 'Worst period', 'Worst DD',
             'Avg Trend sold $', 'Max extra dep $'],
            summ,
        ),
        '',
    ]

    # 3. Also check 5-year periods with 5% (300-1,500) for Naive 12m (since Naive 12m holds only ~3 lots avg)
    out_path = HERE / 'trend-leaders.md'
    out_path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'\nWrote {out_path}', flush=True)


if __name__ == '__main__':
    main()
