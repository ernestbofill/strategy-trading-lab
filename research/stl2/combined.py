"""STL2's money model tested: Trend and Comeback v2 on one budget from 2007 (STL2's docs/stl2-plan.md, sections 3–5).

    python research/stl2/fetch.py      # first: prices and sectors (cached)
    python research/stl2/combined.py   # writes research/stl2/results.md and results.csv

One account in USD, the plan's defaults (Ernest, 2026-12-14):
  - 5,000 on the first trading day, 600 on the first trading day of each later month, a 1,000 reserve. Cash earns 3% a
    year by calendar day, posted on the first trading day of each month; negative cash earns nothing.
  - Trend (docs/trend.spec.md, STL2 block): SPY 45% and the DAX 30% at trend share 100%, QQQ 25% at 0% (always in).
    Weights on invested amounts (cost), D23. Trend's capital = Trend's invested amounts + (cash - reserve). A sleeve's
    free money = weight x capital - its invested amount; in the uptrend zone it buys all of it, in the other zones up
    to its always-in part. When the cash above the reserve can't cover every buy, it is split in proportion. A buy
    under $10 waits. On the close a sleeve enters the downtrend zone it sells down to its always-in part (once per
    downtrend). Signals on the index (SPY adjusted, ^GDAXI, QQQ adjusted), trades at that close. The DAX sleeve is
    held in USD: the DAX times EUR/USD.
  - Comeback v2 (docs/comeback.spec.md): the S&P 500 members of the day (the backend's point-in-time list); a fresh
    signal (the 4 checks turn true on a close) buys 250 at the next open; one open lot per stock; 30% sector cap
    (min 3 lots), same-day signals by 50-day dollar volume; each lot sold at the next open after 730 days.
  - The cap (D20, D23): Comeback's invested amount / (all invested amounts + cash) at most `cap`%. A buy above it is cut
    to the room left; under $50 of room it is dropped (*capped*).
  - Cash short for a Comeback buy (`--short`): `add` records an extra deposit for the shortfall (the plan's *Add funds*),
    with `trade_short` (if set) as the trade size when the cash can't cover the full one;
    `sell` (default) sells the Trend sleeve furthest above its weight, from
    its trend share only (never QQQ), at that open, and borrows the rest; `borrow` lets cash go negative, repaid by the
    next deposits (Trend doesn't buy while cash is below the reserve); `skip` drops the buy.
  - Costs a trade: the spec's eToro margins on the funds (SPY/CSPX.L 0.06%, the DAX/CG1.PA 0.12%, QQQ/EQQS.L 0.08%)
    and their yearly TER (0.07%, 0.10%, 0.20%) taken from the units by calendar day; stocks $1 a trade plus 0.1% spread.
  - No tax (the plan's v1 shows profit before tax).

Baseline: every deposit bought into SPY that day (the plan's account baseline). Yahoo has no prices for stocks
delisted since (a third of the 2007-08 members): Comeback's 2008-09 results are flattered. See results.md.
A study in Python, not the app's engine.
"""
import argparse, bisect, csv, datetime as dt, math, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import stl_data as sd  # noqa: E402
from fetch import members  # noqa: E402

D = dt.date
SMA, BUY, SELL, CHASE = 200, 3.0, 3.0, 20.0
SLEEVES = [  # name, signal series, weight, trend share, cost % a trade, TER % a year
    ('SPY', 'SPY', 0.45, 1.0, 0.06, 0.07),
    ('DAX', '^GDAXI', 0.30, 1.0, 0.12, 0.10),
    ('QQQ', 'QQQ', 0.25, 0.0, 0.08, 0.20),
]
STOCK_FEE, STOCK_SPREAD = 1.0, 0.1
MIN_TREND, MIN_CB = 10.0, 50.0
CB_DD, CB_LOW, CB_VOL, IDX_DD, IDX_DAYS, HOLD_DAYS = 60.0, 10.0, 1.2, 15.0, 90, 730
SECTOR_PCT, SECTOR_MIN = 30, 3
# Spain's savings-income scale (base del ahorro, Ley 7/2024, from 2025; applied to every year, in USD as if EUR):
TAX_SCALE = [(6000, 19.0), (50000, 21.0), (200000, 23.0), (300000, 27.0), (None, 30.0)]
TAX_MONTH, LOSS_YEARS = 7, 4  # a year's tax is paid on the first trading day of July the next year; losses carry 4 years


def spanish_tax(base):
    """Tax on a year's net savings income (gains + interest) by TAX_SCALE."""
    tax, lo = 0.0, 0.0
    for hi, rate in TAX_SCALE:
        if base <= lo:
            break
        top = base if hi is None else min(base, hi)
        tax += (top - lo) * rate / 100
        lo = hi if hi is not None else base
    return tax


# ---------- data ----------

def sma(values, n):
    out, s = [None] * len(values), 0.0
    for i, v in enumerate(values):
        s += v
        if i >= n:
            s -= values[i - n]
        if i >= n - 1:
            out[i] = s / n
    return out


def rolling_ext(values, n, want_max):
    from collections import deque
    out, dq = [None] * len(values), deque()
    for i, v in enumerate(values):
        while dq and (values[dq[-1]] <= v if want_max else values[dq[-1]] >= v):
            dq.pop()
        dq.append(i)
        if dq[0] <= i - n:
            dq.popleft()
        if i >= n - 1:
            out[i] = values[dq[0]]
    return out


class Series:
    """A symbol's bars on its own calendar, looked up on or before a day."""

    def __init__(self, bars):
        self.dates = [b['date'] for b in bars]
        self.close = [b['adj'] for b in bars]
        self.open = [b['open'] for b in bars]
        self.volume = [b['volume'] for b in bars]

    def at(self, d):
        """Index of the last bar on or before d, or -1."""
        return bisect.bisect_right(self.dates, d) - 1


def load(sym):
    bars, _ = sd.chart(sym)
    return Series(bars) if bars else None


class Market:
    def __init__(self, start, with_stocks=True):
        self.spy = load('SPY')
        self.days = [d for d in self.spy.dates if d >= D(2005, 1, 1)]
        self.start = start
        self.funds = {name: load(sym) for name, sym, *_ in SLEEVES}
        self.fx = load('EURUSD=X')
        self.fund_sma = {k: sma(s.close, SMA) for k, s in self.funds.items()}
        # SPY's crash gate: a close 15% below its 252-day high in the last 90 trading days.
        s = self.spy
        h = rolling_ext(s.close, 252, True)
        last, self.gate = -10 ** 9, {}
        for i, d in enumerate(s.dates):
            if h[i] and s.close[i] <= h[i] * (1 - IDX_DD / 100):
                last = i
            self.gate[d] = i - last <= IDX_DAYS
        # signals: the closes where a stock's checks turn true; matches: every close where they hold (STL2's rule since 2026-12-22).
        self.stocks, self.signals, self.matches, self.sector, self.membership = {}, defaultdict(list), defaultdict(list), {}, {}
        if with_stocks:
            self._stocks()

    def _stocks(self):
        sectors = {r['symbol']: r['sector'] for r in sd.rows('sectors.csv')}
        for y, spans in members().items():
            st = load(y)
            if st is None or len(st.dates) < 300:
                continue
            self.stocks[y] = st
            self.membership[y] = [(s, e) for _, s, e in spans]
            self.sector[y] = sd.search(y)[0] or sectors.get(y) or f'unknown:{y}'
            c, v = st.close, st.volume
            h, lo, v5, v50 = rolling_ext(c, 252, True), rolling_ext(c, 90, False), sma(v, 5), sma(v, 50)
            dv = [c[i] * v[i] for i in range(len(c))]
            dv50 = sma(dv, 50)
            prev = False
            for i, d in enumerate(st.dates):
                if i < 251 or h[i] is None or lo[i] is None or not v50[i]:
                    prev = False
                    continue
                sig = c[i] <= h[i] * (1 - CB_DD / 100) and c[i] >= lo[i] * (1 + CB_LOW / 100) and v5[i] / v50[i] >= CB_VOL
                if sig and d >= self.start and self.gate.get(d) and self.member(y, d):
                    self.matches[d].append((y, dv50[i] or 0.0))
                    if not prev:
                        self.signals[d].append((y, dv50[i] or 0.0))
                prev = sig

    def member(self, y, d):
        return any(s <= d and (e is None or d < e) for s, e in self.membership[y])

    def fund_px(self, name, d, field='close'):
        s = self.funds[name]
        i = s.at(d)
        px = (s.open if field == 'open' else s.close)[i]
        if name == 'DAX':
            px *= self.fx.close[self.fx.at(d)]
        return px

    def zone(self, name, d):
        s = self.funds[name]
        i = s.at(d)
        c, m = s.close[i], self.fund_sma[name][i]
        if m is None:
            return 'none'
        if c < m * (1 - SELL / 100):
            return 'down'
        if c > m * (1 + CHASE / 100):
            return 'expensive'
        if c > m * (1 + BUY / 100):
            return 'up'
        return 'flat'


def ladder_pct(share, start=3.5):
    """Ernest's sizing: the trade as a % of the account's invested amounts + cash, by Comeback's share (cost, D23):
    below 20%, `start` (2026-12-15: 3.5%), or from 2.5% rising to 3% at 20% (start=None, his revision the same day);
    3% down to 1% from 20% to 60%; 1% to 75%; no buy at 75% or more."""
    if share < 20:
        return 2.5 + 0.5 * share / 20 if start is None else start
    if share < 60:
        return 3.0 - 2.0 * (share - 20) / 40
    if share < 75:
        return 1.0
    return None


# ---------- the account ----------

class Account:
    def __init__(self, mk, a):
        self.mk, self.a = mk, a
        self.cash = 0.0
        self.units = {n: 0.0 for n, *_ in SLEEVES}
        self.inv = {n: 0.0 for n, *_ in SLEEVES}
        self.down_sold = {n: False for n, *_ in SLEEVES}
        self.lots, self.closed = [], []  # dict sym, sector, units, cost, day (spy: SPY units same day); closed: + sold, proceeds
        self.flows = []  # account (day, amount) deposits negative
        self.trend_flows, self.cb_flows, self.cb_spy = [], [], []  # strategy trade flows; SPY same days: each lot's
        # amount into SPY at its buy's open, out at its sale's open
        self.st = defaultdict(float)
        self.values = []  # (day, value, deposit)
        self.accrued = 0.0
        self.extra = defaultdict(float)  # extra deposits by year (--short add)
        self.share_year = defaultdict(float)  # Comeback's peak share (cost, D23) by year
        self.buys = []  # (day, cost) of every Comeback buy, for the rolling cap
        self.gains = defaultdict(float)  # realized gains + interest by year (taxable, Spain's savings income)
        self.carry = []  # [year, loss left] to offset later gains, LOSS_YEARS years
        self.taxed = set()  # years whose tax is paid
        self.tax_year = defaultdict(float)

    # money
    def weight(self, n):
        return next(w for m, _, w, *_ in SLEEVES if m == n)

    def pct(self, n):
        return next(p for m, _, _, p, *_ in SLEEVES if m == n)

    def cost(self, n):
        return next(c for m, *_, c, _ in SLEEVES if m == n)

    def trend_inv(self):
        return sum(self.inv.values())

    def cb_inv(self):
        return sum(l['cost'] for l in self.lots)

    def capital(self):
        return self.trend_inv() + self.cash - self.a.reserve

    def spy_open(self, d):
        return self.mk.spy.open[self.mk.spy.at(d)]

    def buy_fund(self, n, amount, d, field='close'):
        px = self.mk.fund_px(n, d, field)
        self.units[n] += amount * (1 - self.cost(n) / 100) / px
        self.inv[n] += amount
        self.cash -= amount
        self.trend_flows.append((d, -amount))
        self.st['trend buys'] += 1

    def sell_fund(self, n, share, d, field='close', why='trend'):
        if self.units[n] <= 0 or share <= 0:
            return 0.0
        px = self.mk.fund_px(n, d, field)
        proceeds = self.units[n] * share * px * (1 - self.cost(n) / 100)
        self.gains[d.year] += proceeds - self.inv[n] * share  # average cost (Spain uses FIFO per fund: close enough)
        self.units[n] *= 1 - share
        self.inv[n] *= 1 - share
        self.cash += proceeds
        self.trend_flows.append((d, proceeds))
        self.st['trend sales' if why == 'trend' else 'sales for cash'] += 1
        if why != 'trend':
            self.st['sold for cash $'] += proceeds
        return proceeds

    def fund_value(self, n, d):
        return self.units[n] * self.mk.fund_px(n, d)

    def lot_value(self, l, d):
        s = self.mk.stocks[l['sym']]
        return l['units'] * s.close[s.at(d)]

    def value(self, d):
        return self.cash + sum(self.fund_value(n, d) for n in self.units) + sum(self.lot_value(l, d) for l in self.lots)

    # the day
    def deposit(self, d, amount):
        if self.accrued:
            self.cash += self.accrued
            self.st['interest $'] += self.accrued
            self.gains[d.year] += self.accrued
            self.accrued = 0.0
        self.cash += amount
        self.flows.append((d, -amount))
        self.st['deposited $'] += amount
        self.today_dep = getattr(self, 'today_dep', 0.0) + amount  # every deposit of the day, extra ones too

    def comeback_open(self, d, pending, sells):
        mk = self.mk
        for l in sells:
            s = mk.stocks[l['sym']]
            i = s.at(d)
            proceeds = l['units'] * s.open[i] * (1 - STOCK_SPREAD / 100) - STOCK_FEE
            self.gains[d.year] += proceeds - l['cost']
            self.cash += proceeds
            self.cb_flows.append((d, proceeds))
            self.cb_spy.append((d, l['spy'] * self.spy_open(d)))
            self.lots.remove(l)
            self.closed.append(dict(l, sold=d, proceeds=proceeds))
            self.st['comeback sales'] += 1
        held = {l['sym'] for l in self.lots}
        for sym, _ in sorted(pending, key=lambda x: -x[1]):
            s = mk.stocks[sym]
            i = s.at(d)
            if s.dates[i] != d or sym in held:
                self.st['skipped: held or no price'] += 1
                continue
            sector = mk.sector[sym]
            in_sector = sum(1 for l in self.lots if l['sector'] == sector)
            if in_sector >= max(SECTOR_MIN, math.floor(SECTOR_PCT / 100 * (len(self.lots) + 1))):
                self.st['sector capped'] += 1
                continue
            amount = self.a.trade
            if getattr(self.a, 'flat', None):  # (pct, limit): pct of invested amounts + cash; no buy at limit% or more
                tot = self.trend_inv() + self.cb_inv() + self.cash
                if tot > 0 and 100 * self.cb_inv() / tot >= self.a.flat[1]:
                    self.st['capped (dropped)'] += 1
                    self.st[f'capped {d.year}'] += 1
                    continue
                amount = max(self.a.trade, self.a.flat[0] / 100 * tot)
                if len(self.a.flat) > 2: amount = min(amount, self.a.flat[2])
            elif getattr(self.a, 'ladder', False):
                tot = self.trend_inv() + self.cb_inv() + self.cash
                pct_ = ladder_pct(100 * self.cb_inv() / tot if tot > 0 else 0.0, getattr(self.a, 'ladder_start', 3.5))
                if pct_ is None:
                    self.st['capped (dropped)'] += 1
                    continue
                amount = max(self.a.trade, pct_ / 100 * tot)
            elif getattr(self.a, 'trade_pct', None):  # A share of the account's value at the last close, at least `trade`.
                base = self.a.trade_pct / 100 * (self.values[-1][1] if self.values else 0.0)
                taper = getattr(self.a, 'taper', None)  # (share %, floor): scaled down linearly as Comeback's share
                if taper:  # (cost, D23) nears `share`, to `floor` of the size at or above it
                    tot = self.trend_inv() + self.cb_inv() + self.cash
                    sh = 100 * self.cb_inv() / tot if tot > 0 else 0.0
                    base *= max(taper[1], 1 - sh / taper[0])
                amount = max(self.a.trade, base)
            roll = getattr(self.a, 'roll', None)  # (days, %): Comeback's buys in the last `days` at most % of invested
            if roll:  # amounts + cash (the rolling cap, Ernest 2026-12-16); a buy is cut to the room, dropped under `trade`
                tot = self.trend_inv() + self.cb_inv() + self.cash
                recent = sum(c for b, c in self.buys if (d - b).days < roll[0])
                room = roll[1] / 100 * tot - recent
                if room < self.a.trade:
                    self.st['rolling capped (dropped)'] += 1
                    self.st[f'rolling capped {d.year}'] += 1
                    continue
                if room < amount:
                    amount = room
                    self.st['rolling capped (cut)'] += 1
            if self.a.short == 'add' and getattr(self.a, 'trade_short', None) and self.cash < amount:  # noqa
                amount = self.a.trade_short  # Cash can't cover the full trade: a smaller one, topped up by an extra deposit.
            if self.a.cap < 100:
                total = self.trend_inv() + self.cb_inv() + self.cash
                # Buying x moves x from cash to Comeback: the share after is (cb + x) / total, so the room is cap x total - cb.
                room = self.a.cap / 100 * total - self.cb_inv()
                if room < MIN_CB:
                    self.st['capped (dropped)'] += 1
                    continue
                if room < amount:
                    amount = room
                    self.st['capped (cut)'] += 1
            if self.cash < amount:
                short = amount - max(self.cash, 0.0)
                if self.a.short == 'skip':
                    self.st['skipped: no cash'] += 1
                    continue
                self.st['buys short of cash'] += 1
                if self.a.short == 'sell+add':  # Sell Trend first, an extra deposit for what is still short.
                    self.sell_for_cash(short, d)
                    short = amount - max(self.cash, 0.0)
                if self.a.short in ('add', 'sell+add') and short > 0:
                    self.deposit(d, short)
                    self.st['extra deposits $'] += short
                    self.extra[d.year] += short
                if self.a.short == 'sell':
                    self.sell_for_cash(short, d)
            px = s.open[i]
            units = (amount - STOCK_FEE) * (1 - STOCK_SPREAD / 100) / px
            self.cash -= amount
            self.lots.append(dict(sym=sym, sector=sector, units=units, cost=amount, day=d, spy=amount / self.spy_open(d)))
            held.add(sym)
            self.cb_flows.append((d, -amount))
            self.cb_spy.append((d, -amount))
            self.st['comeback buys'] += 1
            self.st[f'buys {d.year}'] += 1
            self.buys.append((d, amount))
            self.st['comeback bought $'] += amount
        self.st['max open lots'] = max(self.st['max open lots'], len(self.lots))
        self.st['max comeback invested $'] = max(self.st['max comeback invested $'], self.cb_inv())

    def taxable(self, year, extra=0.0, keep=False):
        """The year's tax base after the losses carried in (and the carry updated unless `keep`)."""
        net = self.gains.get(year, 0.0) + extra
        carry = [list(c) for c in self.carry if year - c[0] <= LOSS_YEARS and c[1] > 0]
        if net < 0:
            carry.append([year, -net])
            net = 0.0
        for c in carry:
            if net <= 0:
                break
            use = min(c[1], net)
            c[1] -= use
            net -= use
        if not keep:
            self.carry = carry
        return net

    def pay_tax(self, year, d):
        """Pays `year`'s tax from cash; short of cash, as a Comeback buy (Trend sold first, then an extra deposit)."""
        self.taxed.add(year)
        tax = spanish_tax(self.taxable(year))
        if tax <= 0:
            return
        if self.cash < tax:
            short = tax - max(self.cash, 0.0)
            if self.a.short in ('sell', 'sell+add'):
                self.sell_for_cash(short, d)
                short = tax - max(self.cash, 0.0)
            if self.a.short in ('add', 'sell+add') and short > 0:
                self.deposit(d, short)
                self.st['extra deposits $'] += short
                self.extra[d.year] += short
        self.cash -= tax
        self.st['tax paid $'] += tax
        self.tax_year[year] += tax

    def exit_tax(self, d):
        """The tax still due if everything were sold on d: last year's if unpaid, and this year's with every unrealized
        gain (funds on average cost, lots on cost)."""
        due = 0.0
        for y in (d.year - 1,):
            if y >= self.a.start.year and y not in self.taxed:
                due += spanish_tax(self.taxable(y))
        unreal = sum(self.fund_value(n, d) - self.inv[n] for n in self.units) + sum(self.lot_value(l, d) - l['cost'] for l in self.lots)
        return due + spanish_tax(self.taxable(d.year, unreal, keep=True))

    def sell_for_cash(self, short, d):
        """Sell the Trend sleeve furthest above its weight (invested amounts), from its trend share, at this open."""
        cap = self.capital()
        cands = [n for n in self.units if self.pct(n) > 0 and self.units[n] > 0]
        cands.sort(key=lambda n: -(self.inv[n] - self.weight(n) * cap))
        for n in cands:
            if short <= 0:
                break
            val = self.units[n] * self.mk.fund_px(n, d, 'open')
            floor = (1 - self.pct(n)) * self.weight(n) * max(cap, 0)
            sellable = max(0.0, val - floor)
            if sellable < MIN_TREND:
                continue
            want = min(sellable, short / (1 - self.cost(n) / 100))
            short -= self.sell_fund(n, want / val, d, 'open', why='cash')

    def trend_close(self, d):
        cap = self.capital()
        for n in self.units:
            z = self.mk.zone(n, d)
            if z != 'down':
                self.down_sold[n] = False
            elif not self.down_sold[n]:
                self.down_sold[n] = True
                floor = (1 - self.pct(n)) * self.weight(n) * max(cap, 0)
                val = self.fund_value(n, d)
                if val > floor and self.pct(n) > 0:
                    self.sell_fund(n, 1.0 if self.pct(n) >= 1 else (val - floor) / val, d)
        cap = self.capital()
        avail = self.cash - self.a.reserve
        if avail <= 0:
            return
        wants = {}
        for n in self.units:
            target = self.weight(n) * cap
            z = self.mk.zone(n, d)
            goal = target if z == 'up' else (1 - self.pct(n)) * target
            if goal - self.inv[n] > 0:
                wants[n] = goal - self.inv[n]
        need = sum(wants.values())
        if not need:
            return
        f = min(1.0, avail / need)
        for n, w in wants.items():
            if w * f >= MIN_TREND:
                self.buy_fund(n, w * f, d)

    def ter(self, d, prev):
        days = (d - prev).days
        for n, *_, ter in SLEEVES:
            self.units[n] *= (1 - ter / 100) ** (days / 365)

    def run(self, end=None):
        mk, a = self.mk, self.a
        days = [d for d in mk.days if d >= a.start and (end is None or d <= end)]
        pending, prev = [], None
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
            if getattr(a, 'tax', False) and d.month >= TAX_MONTH and d.year - 1 not in self.taxed and d.year - 1 >= a.start.year:
                self.pay_tax(d.year - 1, d)
            if a.comeback:
                sells = [l for l in self.lots if prev and (prev - l['day']).days >= HOLD_DAYS]
                self.comeback_open(d, pending, sells)
            if a.trend:
                self.trend_close(d)
            pending = list(mk.signals.get(d, [])) if a.comeback else []
            self.st['signals'] += len(pending)
            v = self.value(d)
            self.values.append((d, v, self.today_dep))  # extra deposits counted (they read as gains before 2026-12-16)
            self.st['min cash $'] = min(self.st['min cash $'], self.cash)
            tot = self.trend_inv() + self.cb_inv() + self.cash
            if tot > 0:
                self.st['max comeback share %'] = max(self.st['max comeback share %'], 100 * self.cb_inv() / tot)
                self.share_year[d.year] = max(self.share_year[d.year], 100 * self.cb_inv() / tot)
                cbv = sum(self.lot_value(l, d) for l in self.lots)
                self.st['max comeback share of value %'] = max(self.st['max comeback share of value %'], 100 * cbv / v if v > 0 else 0)
            prev = d
        self.end = prev
        return self


# ---------- figures ----------

def twr(values):
    """Daily time-weighted index from (day, value, deposit that day)."""
    out, nav = [], 1.0
    for k, (d, v, dep) in enumerate(values):
        if k:
            pv = values[k - 1][1]
            if pv > 0:
                nav *= (v - dep) / pv
        out.append((d, nav))
    return out


def risk(values):
    idx = twr(values)
    peak, dd = 0.0, 0.0
    for _, n in idx:
        peak = max(peak, n)
        dd = min(dd, n / peak - 1)
    years = {}
    for d, n in idx:
        years.setdefault(d.year, [n, n])[1] = n
    yr = {}
    prev = None
    for y in sorted(years):
        first = prev if prev is not None else years[y][0]
        yr[y] = years[y][1] / first - 1
        prev = years[y][1]
    worst = min(yr, key=yr.get)
    return dd, worst, yr[worst], yr


def spy_baseline(mk, flows, end):
    units, vals = 0.0, []
    dep = dict()
    for d, f in flows:
        dep[d] = dep.get(d, 0) - f
    for d in mk.days:
        if d < flows[0][0] or d > end:
            continue
        px = mk.spy.close[mk.spy.at(d)]
        units += dep.get(d, 0) / px
        vals.append((d, units * px, dep.get(d, 0)))
    return vals


def irr(flows, end_value, end):
    return sd.xirr(flows + [(end, end_value)])


def summarize(name, acc, mk):
    end = acc.end
    v = acc.value(end)
    dep = acc.st['deposited $']
    r = irr(acc.flows, v, end)
    dd, wy, wr, yr = risk(acc.values)
    base = spy_baseline(mk, acc.flows, end)
    rb = irr(acc.flows, base[-1][1], end)
    bdd, bwy, bwr, _ = risk(base)
    put, peak, fall, fall_day = 0.0, 0.0, 0.0, None
    for d, val, dp in acc.values:
        put += dp
        peak = max(peak, val - put)
        if val - put - peak < fall:
            fall, fall_day = val - put - peak, d
    row = dict(run=name, deposited=dep, value=v, profit=v - dep, irr=r, spy_value=base[-1][1], spy_irr=rb, fall_usd=fall, fall_day=fall_day,
               worst_year=wy, worst_year_ret=wr, max_dd=dd, spy_worst_year=bwy, spy_worst=bwr, spy_dd=bdd)
    if acc.trend_flows:
        tv = sum(acc.fund_value(n, end) for n in acc.units)
        row['trend_irr'] = irr(acc.trend_flows, tv, end)
        row['trend_value'] = tv
    if acc.cb_flows:
        cv = sum(acc.lot_value(l, end) for l in acc.lots)
        row['cb_irr'] = irr(acc.cb_flows, cv, end)
        su = sum(l['spy'] for l in acc.lots)
        row['cb_spy_irr'] = irr(acc.cb_spy, su * mk.spy.close[mk.spy.at(end)], end)
        row['cb_value'] = cv
        row['cb_profit'] = cv + sum(f for _, f in acc.cb_flows)
    row.update({k: acc.st[k] for k in acc.st})
    row['cash'] = acc.cash
    row['years'] = yr
    return row


def runs(mk, start):
    A = lambda **k: argparse.Namespace(**{**dict(start=start, initial=5000.0, monthly=600.0, reserve=1000.0, rate=3.0,
                                                trade=250.0, cap=70.0, short='sell', trend=True, comeback=True), **k})
    return [
        ('Plan: cap 70%, sell Trend when short', A()),
        ('No cap', A(cap=100.0)),
        ('Cap 50%', A(cap=50.0)),
        ('Cap 30%', A(cap=30.0)),
        ('No cap, skip when short (no borrowing)', A(cap=100.0, short='skip')),
        ('Cap 70%, borrow when short', A(short='borrow')),
        ('Cap 70%, skip when short', A(short='skip')),
        ('Trade 200, no cap, extra deposit when short', A(trade=200.0, cap=100.0, short='add')),
        ('Trade 200, cap 70%, extra deposit when short', A(trade=200.0, short='add')),
        ('300 from cash, 200 with an extra deposit, no cap', A(trade=300.0, trade_short=200.0, cap=100.0, short='add')),
        ('1% of the account (min 100), extra deposit when short, no cap', A(trade=100.0, trade_pct=1.0, cap=100.0, short='add')),
        ('3% of the account, to the min 100 as Comeback nears 70%, extra deposit when short',
         A(trade=100.0, trade_pct=3.0, taper=(70.0, 0.0), cap=100.0, short='add')),
        ("Ernest's scaling (3.5% / 3-1% / 1% / none at 75%, min 150), extra deposit when short",
         A(trade=150.0, ladder=True, cap=100.0, short='add')),
        ("Ernest's scaling v2 (2.5-3% / 3-1% / 1% / none at 75%, min 150), extra deposit when short",
         A(trade=150.0, ladder=True, ladder_start=None, cap=100.0, short='add')),
        ("Ernest's scaling v2, sell Trend then extra deposit when short",
         A(trade=150.0, ladder=True, ladder_start=None, cap=100.0, short='sell+add')),
        ('Flat 2% (min 150), none at 70%, extra deposit when short', A(trade=150.0, flat=(2.0, 70.0), cap=100.0, short='add')),
        ('Flat 2% (300-5,000), none at 70%, extra deposit when short', A(trade=300.0, flat=(2.0, 70.0, 5000.0), cap=100.0, short='add')),
        ('Flat 2% (300-5,000), none at 70%, sell Trend then extra deposit when short', A(trade=300.0, flat=(2.0, 70.0, 5000.0), cap=100.0, short='sell+add')),
        ('Trend alone (Comeback off)', A(comeback=False)),
        ('Comeback alone (rest in cash)', A(trend=False, cap=100.0, short='borrow')),
        ('Trend all always in (no sales)', A(comeback=False, _held=True)),
    ]


def pct(x):
    return f'{x * 100:.1f}%'


def money(x):
    return f'{x:,.0f}'


def report(results, last):
    lines = [f'# STL2: Trend and Comeback on one budget', '',
             f'Made by `research/stl2/combined.py` (prices to {last}). The rules, defaults and costs are in the script\'s '
             'docstring and the README. Before tax, in USD.', '']
    for start, rows in results:
        lines += [f'## From {start}', '',
                  sd.md_table(['Run', 'Put in', 'Value', 'Profit', 'IRR', 'SPY (same deposits)', 'Worst year', 'Largest fall',
                               'Largest profit lost ($, by)'],
                              [[r['run'], money(r['deposited']), money(r['value']), money(r['profit']), pct(r['irr']),
                                f"{pct(r['spy_irr'])} ({money(r['spy_value'])})", f"{pct(r['worst_year_ret'])} ({r['worst_year']})",
                                pct(r['max_dd']), f"{money(r['fall_usd'])} ({r['fall_day']})"] for r in rows]), '',
                  f"SPY with the same deposits: worst year {pct(rows[0]['spy_worst'])} ({rows[0]['spy_worst_year']}), "
                  f"largest fall {pct(rows[0]['spy_dd'])}.", '',
                  '### Comeback in each run', '',
                  sd.md_table(['Run', 'Signals', 'Bought', 'Capped (dropped / cut)', 'Sector capped', 'Short of cash',
                               'Sold from Trend for cash', 'Extra deposits', 'Lowest cash', 'Peak lots', 'Peak in Comeback', 'Peak share (cost / value)',
                               'Comeback IRR vs SPY same days', 'Comeback profit'],
                              [[r['run'], int(r.get('signals', 0)), int(r.get('comeback buys', 0)),
                                f"{int(r.get('capped (dropped)', 0))} / {int(r.get('capped (cut)', 0))}", int(r.get('sector capped', 0)),
                                int(r.get('buys short of cash', 0)) + int(r.get('skipped: no cash', 0)),
                                f"{money(r.get('sold for cash $', 0))} ({int(r.get('sales for cash', 0))})", money(r.get('extra deposits $', 0)),
                                money(r.get('min cash $', 0)),
                                int(r.get('max open lots', 0)), money(r.get('max comeback invested $', 0)),
                                f"{r.get('max comeback share %', 0):.0f}% / {r.get('max comeback share of value %', 0):.0f}%",
                                f"{pct(r['cb_irr'])} vs {pct(r['cb_spy_irr'])}" if 'cb_irr' in r else '',
                                money(r['cb_profit']) if 'cb_profit' in r else ''] for r in rows if 'cb_irr' in r]), '']
        sel = [rows[0], rows[14], rows[16], rows[17], rows[18]]
        names = [r['run'] for r in sel]
        years = sorted(rows[0]['years'])
        lines += ['### Each year (time-weighted)', '',
                  sd.md_table(['Year'] + names, [[y] + [pct(r['years'][y]) for r in sel] for y in years]), '']
    return '\n'.join(lines) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--starts', default='2007-01-01,2010-01-01')
    ap.add_argument('--sweep-from', type=int, default=2006)
    ap.add_argument('--sweep-to', type=int, default=2022)
    a = ap.parse_args()
    starts = [D.fromisoformat(s) for s in a.starts.split(',')]
    mk = Market(min(starts + [D(a.sweep_from, 1, 1)]))
    print(f'{len(mk.stocks)} stocks with prices, {sum(len(v) for v in mk.signals.values())} signals', flush=True)
    global SLEEVES
    base = list(SLEEVES)
    results, flat = [], []
    for start in starts:
        rows = []
        for name, args in runs(mk, start):
            SLEEVES = [(n, s, w, 0.0, c, t) for n, s, w, _, c, t in base] if getattr(args, '_held', False) else base
            acc = Account(mk, args).run()
            rows.append(summarize(name, acc, mk))
            flat.append({'start': start, **{k: v for k, v in rows[-1].items() if k != 'years'}})
            print(f"{start} {name}: value {rows[-1]['value']:,.0f}, IRR {rows[-1]['irr']:.1%}", flush=True)
        SLEEVES = base
        results.append((start, rows))
    sweep = []
    picks = ['Plan: cap 70%, sell Trend when short', 'No cap, skip when short (no borrowing)', 'Cap 30%',
             '300 from cash, 200 with an extra deposit, no cap', '1% of the account (min 100), extra deposit when short, no cap',
             '3% of the account, to the min 100 as Comeback nears 70%, extra deposit when short',
             "Ernest's scaling (3.5% / 3-1% / 1% / none at 75%, min 150), extra deposit when short",
             "Ernest's scaling v2, sell Trend then extra deposit when short",
             'Trend alone (Comeback off)']
    for y in range(a.sweep_from, a.sweep_to + 1):
        start = D(y, 1, 1)
        rs = dict(runs(mk, start))
        rows = [summarize(n, Account(mk, rs[n]).run(), mk) for n in picks]
        sweep.append([y, f"{pct(rows[0]['spy_irr'])} / {pct(rows[0]['spy_dd'])}"]
                     + [f"{pct(r['irr'])} / {pct(r['max_dd'])} / {r.get('max comeback share %', 0):.0f}%" for r in rows])
        print(f'start {y} done', flush=True)
    text = report(results, mk.days[-1])
    text += '\n'.join(['## Start year', '', 'Each start runs to the last price. Each cell: IRR / largest fall / Comeback\'s peak share '
                       '(cost, D23).', '', sd.md_table(['Start', 'SPY (same deposits)'] + picks, sweep), ''])
    (HERE / 'results.md').write_text(text, encoding='utf-8')
    keys = list(dict.fromkeys(k for r in flat for k in r))
    sd.write_csv(HERE / 'results.csv', flat, keys)
    return mk, results


if __name__ == '__main__':
    main()
