"""The dip, the comeback and the bear on one shared budget with monthly deposits, against every signal paid.

Usage: python research/combined/combined.py [--initial 1000] [--monthly 500] [--cap 50] [--cap-comeback 60] [--cap-dip 40] [--bear-trade 400] [--seed 20261125]

Reads three runs of research/backtest with an unlimited budget, so their trades are every signal the rules give
(research/out/combined-runs/, see research/README.md): the dip (100 a trade, 3 a stock) and the comeback (400, 1 a stock) on
the leaders list of the 8-year periods drawn again every 27 months, and the bear (100, 5 a cycle) on SPY, the Nasdaq and the
DAX. The sell rules decided in research/out/conclusions.md apply:

- Dip and comeback: a stock still off the list 28 months after a refresh dropped it is sold at the next open.
- Bear: a cycle's buys are sold at the next open after the index closes back at the drop's peak (the highest close of the
  126 trading days before the index closed 25% below it).

Two runs per period:

- Shared: the budget is `initial` at the start plus `monthly` on each month's first trading day. A buy is paid when the
  budget not in a position covers it and its strategy's positions (at cost) stay at most `cap`% of the money put in so far;
  otherwise it is refused and lost (the app would retry it while its window is open, so this undercounts what a short
  budget buys late). Sales give their money back to the budget. A day's buys are paid in a seeded order.
- Unlimited: every signal paid.

With --index-max, the index strategy is the cash allocation: each month it holds the free money (not in a position) up to
`index-max`% of the money put in, split equally over SPY, the Nasdaq and the DAX; the rest stays cash. A buy draws on the
cash, then sells index funds pro rata, instantly and at no cost. The dip and the comeback may not take the free money below
`index-min`% of the money put in (10%): that part is kept for the bear. Sales go to cash until the next month.
With --index-trend, each fund follows the Index trend rules (runs combined-runs/trend-<index>, research/README.md): a fund
out of its trend holds its share as cash; it is sold at the trend's sell and bought back with its share at the trend's buy,
at those days' opens, still at no cost. --index-funds SPY: the index strategy holds SPY only. --bear-topup: a bear buy the
budget can't pay is paid with new money put in that day (counted as put in, and in the SPY comparison).
--comeback-topup: the same for a comeback buy, short of the budget or of the bear's reserve (the reserve is kept whole).
--cap-comeback 0: no cap on the comeback. --priority: a day's buys go the bear first, then the comeback, then the dip.
--wait 10 --wait-band 5: a dip or comeback buy refused waits, as in the app while its window is open; here the window is
approximated as up to 10 trading days while the last close stays within 5% of the buy's price (the runs don't record the
rules' windows). It is bought at the open of the first day the money is there; a new signal of the stock replaces it.
--cash-reserve 10: each month 10% of the money put in is kept as cash (earning --cash-rate) instead of in the funds; the
bear pays from the cash first, the dip and the comeback from the funds first. --cash-rate: the cash outside the index funds earns this % a year (with --index-max).

Money-weighted: each strategy's IRR on its buys, sales and the value held at the period's end. The idle budget is assumed to
sit in SPY (the index strategy), so the shared run's whole account (positions + idle money in SPY) is compared with putting
every deposit into SPY. Costs 0.2% a trade on the strategies, none on the SPY moves.

Writes research/out/combined[-<initial>-<monthly>][-cap<n>][-comeback<n>][-bear<n>].md and .csv (one line per period, run and
strategy) -refused.csv and -at-work.csv (the shared run's
money each month: put in, idle, each strategy at cost and at value).
"""
import argparse, bisect, csv, datetime as dt, json, random, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # research/: stl_data and index_tests

from stl_data import add_months, periods, xirr

RESEARCH = Path(__file__).resolve().parents[1]
OUT = RESEARCH / 'out'
RUNS = OUT / 'combined-runs'
COST = 0.002
REFRESH, AFTER = 27, 28
BEAR = dict(drawdown=0.25, high_days=126)
STRATS = ('dip', 'comeback', 'bear')
RANK = {'bear': 0, 'comeback': 1, 'dip': 2}  # --priority: same-day order
IDX = ('SPY', '^IXIC', '^GDAXI')  # The index strategy's funds, the bear's indexes
_px = {}


def prices(symbol):
    if symbol not in _px:
        rows = list(csv.DictReader(open(RESEARCH / 'data' / 'prices' / f'{symbol}.csv', encoding='utf-8')))
        _px[symbol] = ([dt.date.fromisoformat(r['date']) for r in rows], [float(r['open']) for r in rows],
                       [float(r['adj']) for r in rows])
    return _px[symbol]


def last_close(symbol, day):
    d, _, c = prices(symbol)
    return c[bisect.bisect_right(d, day) - 1]


def next_open(symbol, day, end):
    """The first open on or after `day` within the period, with its date; None after the period's end."""
    d, o, _ = prices(symbol)
    j = bisect.bisect_left(d, day)
    return (d[j], o[j]) if j < len(d) and d[j] <= end else None


def read_trades(name):
    out = defaultdict(list)
    for t in csv.DictReader(open(RUNS / f'{name}-unlimited-trades.csv', encoding='utf-8', newline='')):
        out[t['period']].append(dict(strategy=name, symbol=t['symbol'], signal=dt.date.fromisoformat(t['signal_date']),
                                     day=dt.date.fromisoformat(t['date']), no=int(t['trade_no']), amount=float(t['amount']),
                                     shares=float(t['shares'])))
    return out


def bear_cycles(buys, start):
    """Each bear cycle's buys and the drop's peak, replaying the Bear rules' phases (with the rearm) from the period's start."""
    out = []
    for symbol in sorted({b['symbol'] for b in buys}):
        mine = sorted((b for b in buys if b['symbol'] == symbol), key=lambda b: b['day'])
        cycles = []
        for b in mine:
            if b['no'] == 1 or not cycles:
                cycles.append([])
            cycles[-1].append(b)
        d, _, c = prices(symbol)
        phase, peak, age, rearmed_at = 'normal', None, 0, None
        i = bisect.bisect_left(d, start)
        for cyc in cycles:
            first, last = cyc[0]['signal'], cyc[-1]['signal']
            while d[i] <= first:
                high = max(c[max(0, i - BEAR['high_days'] + 1):i + 1])
                rearm_today = False
                if phase != 'normal':
                    age += 1
                if phase in ('drawdown', 'done') and c[i] >= peak:
                    phase = 'normal'
                elif phase == 'done' and age >= BEAR['high_days']:
                    phase, rearm_today = 'normal', True
                if phase == 'normal' and not rearm_today and c[i] <= high * (1 - BEAR['drawdown']):
                    phase, peak, age = 'drawdown', high, 0
                i += 1
            out.append(dict(symbol=symbol, buys=cyc, peak=peak))
            # The cycle's buys run to its last signal: then it is done (5 buys) until the peak or the rearm.
            while d[i] <= last:
                age += 1
                i += 1
            phase = 'done'
    return out


def bear_sales(cycles, end):
    """The day and price each cycle is sold: the next open after the first close at or above its peak."""
    for cyc in cycles:
        d, o, c = prices(cyc['symbol'])
        i = bisect.bisect_left(d, cyc['buys'][0]['day'])
        k = next((k for k in range(i, bisect.bisect_right(d, end)) if c[k] >= cyc['peak']), None)
        cyc['sale'] = next_open(cyc['symbol'], d[k] + dt.timedelta(days=1), end) if k is not None else None


def simulate(p, trades, lists, refresh_days, a, shared, trend=None):
    """One period: returns per-strategy flows and stats, refused buys and the account's daily trace."""
    start, end = p['start'], p['end']
    cycles = bear_cycles(trades['bear'], start)
    bear_sales(cycles, end)
    cycle_of = {id(b): n for n, cyc in enumerate(cycles) for b in cyc['buys']}
    # Events by day: deposits, refreshes (they schedule the dip and comeback sales), bear sales, buys.
    sd, so, sc = prices('SPY')
    period_days = [x for x in sd if start <= x <= end]
    deposits = {period_days[0]: a.initial}
    for prev, x in zip(period_days, period_days[1:]):
        if x.month != prev.month:
            deposits[x] = a.monthly
    buys = sorted((b for s in STRATS for b in trades[s]), key=lambda b: b['day'])
    rng = random.Random(f'{a.seed}-{p["label"]}')
    by_day = defaultdict(list)
    for b in buys:
        by_day[b['day']].append(b)
    for k in by_day:
        by_day[k].sort(key=lambda b: (b['strategy'], b['symbol']))
        rng.shuffle(by_day[k])
        if a.priority:  # --priority: the bear first, then the comeback, then the dip (seeded order within each)
            by_day[k].sort(key=lambda b: RANK[b['strategy']])
    bear_sale_days = defaultdict(list)
    for n, cyc in enumerate(cycles):
        if cyc['sale']:
            bear_sale_days[cyc['sale'][0]].append(n)
    switches = defaultdict(list)  # Index trend: day -> (fund, 'Buy' or 'Sell', price)
    for t in trend or []:
        switches[t[0]].append(t[1:])
    days = sorted(set(deposits) | set(by_day) | set(bear_sale_days) | {r for r in refresh_days if start < r <= end}
                  | set(period_days) | set(switches))

    put_in = 0.0
    cash = 0.0  # The budget not in a position (in SPY for the account view; with --index-max, cash outside the index).
    use_idx = shared and a.index_max is not None
    funds = tuple(a.index_funds.split(','))
    idx = dict.fromkeys(funds, 0.0)  # units of each index fund
    in_trend = {sym: trend is None for sym in funds}
    topups = defaultdict(float)  # --bear-topup, --comeback-topup: new money put in to pay a buy the budget can't
    topups_by = defaultdict(lambda: defaultdict(float))  # the same, by strategy
    idx_flows = []  # the index strategy's money: moved in (negative), drawn out (positive)

    def idx_value(day):
        return sum(u * last_close(sym, day) for sym, u in idx.items())

    def draw(need, day):
        """Sells index funds pro rata, at no cost, for a buy the cash doesn't cover."""
        v = idx_value(day)
        for sym in idx:
            idx[sym] *= 1 - need / v if v else 0
        idx_flows.append((day, need))
    spy_units = 0.0
    hold = {s: defaultdict(float) for s in STRATS}  # shares per symbol (dip, comeback) or per cycle (bear)
    cost = {s: defaultdict(float) for s in STRATS}
    flows = {s: [] for s in STRATS}
    refused, sales = [], []
    pending = {}  # (strategy, symbol) -> sale day, for the dip and comeback
    trace, monthly = [], []
    paid = {s: 0 for s in STRATS}
    late = {s: 0 for s in STRATS}  # --wait: paid after waiting
    waiting = {}  # --wait: (strategy, symbol) -> the refused buy, its last day and its price

    def todays(today):
        """The day's buys: the new ones and the waiting ones still in their window, the bear first with --priority."""
        new = by_day.get(today, [])
        for b in new:
            waiting.pop((b['strategy'], b['symbol']), None)  # A new signal of the stock replaces the waiting one.
        retry = []
        for key, w in list(waiting.items()):
            d, o, _ = prices(key[1])
            j = bisect.bisect_left(d, today)
            if today > w['until'] or j >= len(d) or j == 0:
                del waiting[key]
                continue
            if d[j] != today:
                continue  # The stock doesn't trade today.
            if abs(last_close(key[1], today - dt.timedelta(days=1)) / w['price'] - 1) > a.wait_band / 100:
                del waiting[key]  # Out of its window.
                continue
            retry.append(dict(w['b'], day=today, shares=w['b']['amount'] / o[j], waited=True))
        out = retry + list(new)
        if a.priority:
            out.sort(key=lambda b: (RANK[b['strategy']], not b.get('waited')))
        return out
    prev = None
    for today in days:
        spy = last_close('SPY', today)
        if use_idx and a.cash_rate and prev and cash > 0:  # Interest on the cash since the last day.
            cash *= (1 + a.cash_rate / 100) ** ((today - prev).days / 365.25)
        prev = today
        # Sales first, at today's open.
        for n in bear_sale_days.get(today, []):
            sh = hold['bear'].pop(n, 0)
            if sh:
                money = sh * cycles[n]['sale'][1] * (1 - COST)
                cash += money
                spy_units += money / spy
                flows['bear'].append((today, money))
                cost['bear'].pop(n, None)
                sales.append(dict(strategy='bear', symbol=cycles[n]['symbol'], day=today, cash=round(money, 2)))
        for key, when in list(pending.items()):
            if when[0] == today:
                s, sym = key
                sh = hold[s].pop(sym, 0)
                money = sh * when[1] * (1 - COST)
                cash += money
                spy_units += money / spy
                flows[s].append((today, money))
                cost[s].pop(sym, None)
                sales.append(dict(strategy=s, symbol=sym, day=today, cash=round(money, 2)))
                del pending[key]
        # A refresh: a held stock off the new list is sold 28 months later unless it is back on the list first.
        if today in refresh_days:
            for s in ('dip', 'comeback'):
                for sym in list(hold[s]):
                    if sym in lists[today]:
                        pending.pop((s, sym), None)
                    elif (s, sym) not in pending:
                        sale = next_open(sym, add_months(today, AFTER), end)
                        if sale:
                            pending[(s, sym)] = sale
        for sym, side, price in switches.get(today, []) if use_idx else []:
            if side == 'Sell' and idx[sym]:
                cash += idx[sym] * price
                idx_flows.append((today, idx[sym] * price))
                idx[sym] = 0.0
            elif side == 'Buy':
                share = min(cash, min(cash + idx_value(today), put_in * a.index_max / 100) / len(funds))
                if share > 0.005:
                    idx[sym] = share / price
                    cash -= share
                    idx_flows.append((today, -share))
            in_trend[sym] = side == 'Buy'
        if today in deposits:
            put_in += deposits[today]
            cash += deposits[today]
            spy_units += deposits[today] / spy
        for b in todays(today):
            s = b['strategy']
            if s != 'bear' and (s, b['symbol']) in pending:
                continue  # Off the list: not watched (can't happen in the runs, kept as a guard).
            reason = None
            if shared:
                free = cash + (idx_value(today) if use_idx else 0)
                reserve = put_in * a.index_min / 100 if use_idx and s != 'bear' else 0
                if b['amount'] > free + 0.005:
                    reason = 'budget'
                elif b['amount'] > free - reserve + 0.005:
                    reason = 'reserve'
                elif sum(cost[s].values()) + b['amount'] > put_in * a.caps[s] / 100 + 0.005:
                    reason = 'cap'
                if (reason == 'budget' and s == 'bear' and a.bear_topup
                        or reason in ('budget', 'reserve') and s == 'comeback' and a.comeback_topup):
                    extra = b['amount'] - (free - reserve)  # the comeback leaves the bear's reserve whole
                    topups[today] += extra
                    topups_by[s][today] += extra
                    put_in += extra
                    cash += extra
                    spy_units += extra / spy
                    reason = None
            if reason and a.wait and s != 'bear':
                key = (s, b['symbol'])
                if not b.get('waited'):
                    d, _, _ = prices(b['symbol'])
                    j = bisect.bisect_left(d, today)
                    waiting[key] = dict(b=b, price=b['amount'] / b['shares'], until=d[min(j + a.wait, len(d) - 1)])
                    refused.append(dict(period=p['label'], strategy=s, symbol=b['symbol'], day=today, amount=b['amount'],
                                        reason=reason, cash=round(cash, 2), free=round(free, 2), put_in=put_in))
                continue
            if reason:
                refused.append(dict(period=p['label'], strategy=s, symbol=b['symbol'], day=today, amount=b['amount'],
                                    reason=reason, cash=round(cash, 2), free=round(free, 2), put_in=put_in))
                continue
            key = cycle_of[id(b)] if s == 'bear' else b['symbol']
            hold[s][key] += b['shares']
            cost[s][key] += b['amount']
            if use_idx and a.cash_reserve and s != 'bear':  # The cash is the bear's: the others sell index funds first.
                take = min(b['amount'], idx_value(today))
                if take > 0.005:
                    draw(take, today)
                    cash += take
            cash -= b['amount']
            spy_units -= b['amount'] / spy
            if use_idx and cash < 0:
                draw(-cash, today)
                cash = 0.0
            flows[s].append((today, -b['amount']))
            paid[s] += 1
            if b.get('waited'):
                late[s] += 1
                waiting.pop((s, b['symbol']), None)
        if use_idx and today in deposits:
            # Each month the index takes the free money, up to `index_max`% of the money put in, split equally.
            v = idx_value(today)
            target = min(cash + v, put_in * a.index_max / 100)
            if a.cash_reserve:  # Keep `cash_reserve`% of the money put in as cash, the rest in the funds.
                target = max(0.0, cash + v - put_in * a.cash_reserve / 100)
            for sym in idx:  # A fund out of its trend keeps its share as cash.
                idx[sym] = target / len(funds) / last_close(sym, today) if in_trend[sym] else 0.0
            invested = idx_value(today)
            if abs(invested - v) > 0.005:
                idx_flows.append((today, v - invested))
            cash += v - invested
        if today in sd and sd[bisect.bisect_left(sd, today)] == today:
            iv = idx_value(today) if use_idx else 0
            trace.append((today, cash + iv, put_in, {s: sum(cost[s].values()) for s in STRATS} | {'index': iv}))
            if today in deposits:  # Monthly: what each strategy holds, at cost and at value.
                monthly.append(dict(day=today, put_in=put_in, idle=round(cash + iv, 2), **({'index': round(iv, 2), 'cash': round(cash, 2)} if use_idx else {}),
                                    **{f'{s}_cost': round(sum(cost[s].values()), 2) for s in STRATS},
                                    **{f'{s}_value': round(sum(sh * last_close(cycles[k]['symbol'] if s == 'bear' else k, today)
                                                               for k, sh in hold[s].items()), 2) for s in STRATS}))

    # The period's end: what is held, at the last close.
    endv = {}
    for s in STRATS:
        v = 0.0
        for key, sh in hold[s].items():
            sym = cycles[key]['symbol'] if s == 'bear' else key
            v += sh * last_close(sym, end)
        endv[s] = v
    last = trace[-1][0]
    if use_idx:
        flows['index'] = idx_flows
        endv['index'] = idx_value(end)
        account = sum(endv.values()) + cash
    else:
        account = sum(endv.values()) + spy_units * last_close('SPY', end)
    return dict(flows=flows, endv=endv, end=last, refused=refused, sales=sales, trace=trace, monthly=monthly, paid=paid, late=late, put_in=put_in,
                deposits={k: deposits.get(k, 0) + topups.get(k, 0) for k in sorted(set(deposits) | set(topups))},
                topups=dict(topups), topups_by={k: dict(v) for k, v in topups_by.items()}, account=account, cash=cash)


def spy_only(deposits, end):
    units = sum(v / last_close('SPY', k) for k, v in deposits.items())
    return units * last_close('SPY', end)


def mix_only(deposits, end):
    """Every deposit split equally over the index strategy's funds."""
    return sum(v / len(IDX) / last_close(sym, k) * last_close(sym, end) for k, v in deposits.items() for sym in IDX)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--initial', type=float, default=1000)
    ap.add_argument('--monthly', type=float, default=500)
    ap.add_argument('--cap', type=float, default=50)
    ap.add_argument('--cap-comeback', type=float, help='the comeback cap (default: --cap)')
    ap.add_argument('--cap-dip', type=float, help='the dip cap (default: --cap)')
    ap.add_argument('--bear-trade', type=float, default=100, help='the bear amount a trade (the run 100, scaled)')
    ap.add_argument('--index-max', type=float, help='the index strategy holds the free money up to this %% of the money put in')
    ap.add_argument('--index-min', type=float, default=10, help='%% of the money put in that only the bear may draw from the index')
    ap.add_argument('--index-trend', action='store_true', help='each index fund follows the Index trend rules')
    ap.add_argument('--cash-rate', type=float, default=0, help='%% a year the cash outside the index funds earns')
    ap.add_argument('--index-funds', default=','.join(IDX), help='funds of the index strategy, comma-separated')
    ap.add_argument('--bear-topup', action='store_true', help='a bear buy the budget cannot pay is paid with new money')
    ap.add_argument('--comeback-topup', action='store_true', help='the same for a comeback buy (the bear reserve kept)')
    ap.add_argument('--cash-reserve', type=float, default=0, help='%% of the money put in kept as cash for the bear (with --index-max)')
    ap.add_argument('--priority', action='store_true', help='same-day buys: the bear, then the comeback, then the dip')
    ap.add_argument('--wait', type=int, default=0, help='a refused dip or comeback buy waits up to this many trading days')
    ap.add_argument('--wait-band', type=float, default=5, help='... while the last close stays within this %% of its price')
    ap.add_argument('--seed', default='20261125')
    a = ap.parse_args()
    a.caps = {s: a.cap for s in STRATS} | {'comeback': (a.cap_comeback or float('inf')) if a.cap_comeback is not None else a.cap, 'dip': a.cap_dip or a.cap}
    conf = json.loads((RESEARCH / 'settings' / 'dip-leaders-8y-refresh27m.json').read_text(encoding='utf-8'))
    draft = json.loads((RESEARCH / 'data' / conf['draft']).read_text(encoding='utf-8'))
    P = periods(length=conf['yearsAPeriod'], step=conf['periodStep'], count=conf['periodCount'])
    trades = {s: read_trades(s) for s in STRATS}
    for t in (t for ts in trades['bear'].values() for t in ts):  # The signals don't depend on the amount: scale it.
        t['shares'] *= a.bear_trade / t['amount']
        t['amount'] = a.bear_trade
    trend = defaultdict(list)
    for sym in IDX if a.index_trend else ():
        for t in csv.DictReader(open(RUNS / f'trend-{sym.lstrip("^").lower()}-trades.csv', encoding='utf-8', newline='')):
            trend[t['period']].append((dt.date.fromisoformat(t['date']), sym, t['side'], float(t['price'])))
    rows, refused_all, results = [], [], {}
    for p in P:
        refresh_days = [add_months(p['start'], REFRESH * k) for k in range(conf['yearsAPeriod'] * 12 // REFRESH + 1)]
        refresh_days = [r for r in refresh_days if r <= p['end']]
        # A refresh day may not trade: the list applies from the first trading day on or after it.
        sd = prices('SPY')[0]
        lists = {}
        for r in refresh_days:
            day = sd[bisect.bisect_left(sd, r)]
            lists[day] = {x['symbol'] for x in draft[str(r)]['leaders']}
        per = {s: trades[s][p['label']] for s in STRATS}
        for run, shared in (('shared', True), ('unlimited', False)):
            res = simulate(p, per, lists, set(lists), a, shared, trend[p['label']] if a.index_trend else None)
            results[p['label'], run] = res
            for s in STRATS + (('index',) if 'index' in res['flows'] else ()) + ('all',):
                fl = [f for x in (STRATS if s == 'all' else (s,)) for f in res['flows'][x]]
                ev = sum(res['endv'][x] for x in STRATS) if s == 'all' else res['endv'][s]
                if not fl:
                    continue
                spent = -sum(v for _, v in fl if v < 0)
                got = sum(v for _, v in fl if v > 0)
                rows.append(dict(period=p['label'], run=run, strategy=s,
                                 signals=sum(len(per[x]) for x in (STRATS if s == 'all' else (s,)) if x in per),
                                 paid=sum(res['paid'][x] for x in (STRATS if s == 'all' else (s,)) if x in res['paid']),
                                 spent=round(spent), sales=round(got), held=round(ev),
                                 gain=round(got + ev - spent), irr=round(xirr(fl + [(res['end'], ev)]), 4),
                                 peak_at_cost=round(max(sum(t[3][x] for x in (STRATS if s == 'all' else (s,))) for t in res['trace']))))
            refused_all += res['refused']
    write(a, P, rows, refused_all, results, trades)


FINDINGS = ['', '## What it shows', '',
    "1. **The budget never runs out; the 50% cap is the only limit.** On no day of the 4 periods is the money not in a "
    "position below 100, and it is below 400 (a comeback) on 39 days. All 268 buys refused are refused by the cap.",
    "2. **The cap bites early and in crashes:** in each period's first year or two, when 50% of the money put in is a few "
    "thousand (dip 2007, 2011, 2015; comeback 2008, 2011), and in 2020–22 (comeback 2020, dip 2021: 75 refused). The bear is "
    "never refused: 500 a cycle, at most 1,500 at cost.",
    "3. **It pays 78% of the signals** (969 of 1,237): the bear 100%, the dip 82%, the comeback 64% (a 400 trade hits the cap "
    "first).",
    "4. **The IRR is no worse than with every signal paid:** 16.6% against 15.9% pooled, and the three together within 1.2 "
    "points in each period. The exception is "
    "the comeback in the crashes: 17.7% against 21.1% in 2019–26 (23 comebacks refused in 2020) and 17.5% against 18.2% in "
    "2015–22. The cap costs gain in money because less is invested: 125,954 against 202,006 over the 4 periods, on 156,300 "
    "bought against 216,100.",
    "5. **Half the deposits stay idle.** The three strategies hold 18,600 to 37,000 at cost at most, against 48,500 put in; "
    "22,298 to 35,034 is idle at each period's end. So the index strategy is not a side detail: it holds about half the "
    "account.",
    "6. **The whole account beats putting every deposit into SPY in all 4 periods,** by 2.0 to 3.6 points of IRR a year "
    "(12.7–18.4% against 9.9–14.8%), 7,265 to 14,358 more at the end on 48,500 put in.", '',
    '## Caveats', '',
    "- **A refused buy is lost here.** The app retries it while its window is open, so with the cap a little more would be "
    "bought later; the shared run undercounts the paid signals in the crash months.",
    "- **The idle money moves into and out of SPY at no cost,** and the 50% cap counts positions at cost, not at value.",
    "- **The bear mixes currencies** (the DAX in euros, with no exchange rate); KOSPI is left out for its 2026 prices.",
    "- **Same leaders draws, seed and survivorship** as every run here; 2019–26 ends on 2026-12-04.", '']


def write(a, P, rows, refused, results, trades):
    tag = ('combined' + ('' if (a.initial, a.monthly) == (1000, 500) else f'-{a.initial:g}-{a.monthly:g}')
           + ('' if a.cap == 50 else f'-cap{a.cap:g}') + ('' if a.caps['comeback'] == a.cap else (f'-comeback{a.caps["comeback"]:g}' if a.cap_comeback else '-comeback-nocap'))
           + ('' if a.caps['dip'] == a.cap else f'-dip{a.caps["dip"]:g}')
           + ('' if a.bear_trade == 100 else f'-bear{a.bear_trade:g}')
           + ('' if a.index_max is None else f'-index{a.index_min:g}-{a.index_max:g}') + ('-trend' if a.index_trend else '')
           + (f'-cash{a.cash_rate:g}' if a.cash_rate and a.index_max is not None else '')
           + ('' if a.index_funds == ','.join(IDX) or a.index_max is None else '-' + '-'.join(f.lstrip('^').lower() for f in a.index_funds.split(',')))
           + (f'-cashres{a.cash_reserve:g}' if a.cash_reserve and a.index_max is not None else '')
           + ('-topup' if a.bear_topup else '') + ('-cbtopup' if a.comeback_topup else '')
           + ('-priority' if a.priority else '') + (f'-wait{a.wait}-{a.wait_band:g}' if a.wait else ''))
    with open(OUT / f'{tag}.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(OUT / f'{tag}-at-work.csv', 'w', newline='', encoding='utf-8') as f:
        m = [dict(period=p['label'], **x) for p in P for x in results[p['label'], 'shared']['monthly']]
        w = csv.DictWriter(f, list(m[0]))
        w.writeheader()
        w.writerows(m)
    with open(OUT / f'{tag}-refused.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(refused[0]) if refused else ['period'])
        w.writeheader()
        w.writerows(refused)
    R = {(r['period'], r['run'], r['strategy']): r for r in rows}
    md = ['# The dip, the comeback and the bear on one budget', '',
          f'From `research/combined/combined.py`. {a.initial:,.0f} at the start and {a.monthly:,.0f} on each month\'s first trading day; '
          f'no strategy holds more than {a.cap:g}% of the money put in so far (at cost)' + (('' if a.cap_comeback is None else f', the comeback {a.caps["comeback"]:g}%' if a.cap_comeback else ', the comeback no cap')) + (f', the dip {a.caps["dip"]:g}%' if a.caps['dip'] != a.cap else '') + '. ' + f'Dip 100 a trade (3 a stock), comeback '
          f'400 (1 a stock), both on the leaders list drawn again every 27 months; bear {a.bear_trade:,.0f} a trade (5 a cycle) on SPY, the '
          'Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop\'s old high. 8-year '
          'periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy\'s buys, sales and the value held at '
          'the end; the idle budget is assumed in SPY.', '',
          '## Money-weighted, by period', '',
          '| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |',
          '|---|---|---|---|---|---|---|---|---|---|']
    for p in P:
        for s in STRATS + ('index', 'all'):
            sh, un = R.get((p['label'], 'shared', s)), R.get((p['label'], 'unlimited', s))
            if s == 'index' and sh:
                md.append(f"| {p['label']} | Index | – | – | {sh['irr']:+.1%} | – | {sh['gain']:,} | – | {sh['peak_at_cost']:,} (value) | – |")
            if not un:
                continue
            md.append(f"| {p['label']} | {s.title() if s != 'all' else '**All three**'} | {un['signals']} | "
                      f"{sh['paid'] if sh else 0} | {sh['irr']:+.1%} | {un['irr']:+.1%} | "
                      f"{sh['gain']:,} | {un['gain']:,} | {sh['peak_at_cost']:,} | {un['peak_at_cost']:,} |"
                      if sh else f"| {p['label']} | {s.title()} | {un['signals']} | 0 | – | {un['irr']:+.1%} | – | {un['gain']:,} | – | {un['peak_at_cost']:,} |")
    # Pooled over the periods.
    md += ['', '## Pooled over the 4 periods', '', '| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |', '|---|---|---|---|---|']
    for s in STRATS + (('index',) if a.index_max is not None else ()) + ('all',):
        out = []
        for run in ('shared', 'unlimited'):
            fl = []
            for p in P:
                res = results[p['label'], run]
                ss = STRATS if s == 'all' else (s,)
                f = [x for y in ss for x in res['flows'].get(y, [])]
                if f:
                    fl += f + [(res['end'], sum(res['endv'][y] for y in ss))]
            out.append(xirr(fl) if fl else None)
        if s == 'index':
            md.append(f"| Index | – | – | {out[0]:+.1%} | – |")
            continue
        sig = sum(R[(p['label'], 'unlimited', s)]['signals'] for p in P if (p['label'], 'unlimited', s) in R)
        pd = sum(R[(p['label'], 'shared', s)]['paid'] for p in P if (p['label'], 'shared', s) in R)
        md.append(f"| {s.title() if s != 'all' else '**All three**'} | {sig} | {pd} ({pd / sig:.0%}) | {out[0]:+.1%} | {out[1]:+.1%} |")
    # The account: positions + idle money in SPY, against every deposit in SPY.
    idle = ('in the index strategy, up to {a.index_max:g}%' if a.index_max is not None else 'in SPY').format(a=a) + (', following the Index trend rules' if a.index_trend else '')
    md += ['', f'## The whole account (shared run, idle money {idle}) against every deposit in SPY or in the 3 indexes', '',
           '| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |',
           '|---|---|---|---|---|---|---|---|---|']
    for p in P:
        res = results[p['label'], 'shared']
        dep = [(k, -v) for k, v in res['deposits'].items()]
        spy = spy_only(res['deposits'], p['end'])
        mix = mix_only(res['deposits'], p['end'])
        free = res['trace'][-1][1]
        md.append(f"| {p['label']} | {res['put_in']:,.0f} | {res['account']:,.0f} | {xirr(dep + [(res['end'], res['account'])]):+.1%} | "
                  f"{spy:,.0f} | {xirr(dep + [(res['end'], spy)]):+.1%} | {mix:,.0f} | {xirr(dep + [(res['end'], mix)]):+.1%} | {free:,.0f} |")
    # Bottlenecks.
    md += ['', '## Bottlenecks (shared run)', '',
           '| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |',
           '|---|---|---|---|---|---|---|---|']
    for p in P:
        res = results[p['label'], 'shared']
        rf = [r for r in refused if r['period'] == p['label']]
        by = ', '.join(f"{s} {sum(1 for r in rf if r['strategy'] == s and r['reason'] in ('budget', 'reserve'))} / "
                       f"{sum(1 for r in rf if r['strategy'] == s and r['reason'] == 'cap')}" for s in STRATS)
        tr = res['trace']
        low = [t for t in tr if t[1] < 100]
        md.append(f"| {p['label']} | {sum(1 for r in rf if r['reason'] in ('budget', 'reserve'))} | {sum(1 for r in rf if r['reason'] == 'cap')} | "
                  f"{by} | {len(low)} of {len(tr)} | {sum(1 for t in tr if t[1] < 400)} | {low[0][0] if low else '—'} | "
                  f"{max(t[1] for t in tr):,.0f} |")
    if a.wait:
        md += ['', f'**Paid after waiting** (up to {a.wait} trading days, the last close within {a.wait_band:g}% of its price; '
               'each one is also among the refused above, on its first day):', '']
        for p in P:
            lt = results[p['label'], 'shared']['late']
            md.append(f"- {p['label']}: dip {lt['dip']}, comeback {lt['comeback']}")
    for s, on in (('bear', a.bear_topup), ('comeback', a.comeback_topup)):
        if not on:
            continue
        md += ['', f'**New money put in for the {s}** (for {s} buys the budget could not pay):', '']
        for p in P:
            t = results[p['label'], 'shared']['topups_by'].get(s, {})
            md.append(f"- {p['label']}: " + (f"{sum(t.values()):,.0f} on {len(t)} day{'s' if len(t) > 1 else ''}"
                      + (' (' + ', '.join(f'{k}: {v:,.0f}' for k, v in sorted(t.items())) + ')' if len(t) <= 8 else '')
                      if t else 'none'))
    md += ['', '**Refused by year** (budget / cap):', '', '| Period | ' + ' | '.join(str(y) for y in range(2007, 2027)) + ' |',
           '|---|' + '---|' * 20]
    for p in P:
        rf = [r for r in refused if r['period'] == p['label']]
        cells = []
        for y in range(2007, 2027):
            b = sum(1 for r in rf if r['day'].year == y and r['reason'] in ('budget', 'reserve'))
            c = sum(1 for r in rf if r['day'].year == y and r['reason'] == 'cap')
            cells.append(f'{b} / {c}' if b or c else ('' if not p['start'].year <= y <= p['end'].year else '0'))
        md.append(f"| {p['label']} | " + ' | '.join(cells) + ' |')
    if tag == 'combined':
        md += FINDINGS
    (OUT / f'{tag}.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print(f'Wrote research/out/{tag}.md')


if __name__ == '__main__':
    main()
