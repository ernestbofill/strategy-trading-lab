"""Sell a stock that leaves the leaders list: take profit or stop loss, or on lower highs.

Usage: python research/combined/sell_on_leave.py [--tp 30] [--sl 10] [--base 6y-refresh27m]
       python research/combined/sell_on_leave.py --rule lower-highs [--short 40] [--long 110]
       python research/combined/sell_on_leave.py --rule after --months 28

Reads the runs comeback-leaders-<base> and dip-leaders-<base> in research/out and their draft (data/draft-<base>.json). A stock
held when a refresh drops it from the list becomes a sell candidate, from the last close before the refresh day (the
reference). After that, a close at +tp% or more (take profit) or -sl% or less (stop loss) sells the whole position at the
next open, with the run's costs (fee 0.1% + spread 0.1%). A stock back on the list at a later refresh before either is
watched again and not sold. The rest are held to the period's end, as the runs do.

--rule lower-highs: instead, the first close from the refresh day on where the highest close of the last `short` trading days
is below the highest close of the last `long` (the stock makes lower highs) sells it at the next open.
--rule after: a stock still off the list `months` after it left is sold at the next open after that day.

Only the stocks sold are compared: the money from the sale (kept as cash, or put into SPY to the period's end) against
holding them to the period's end. The sale changes nothing else in the run (the strategy's budget doesn't get the money back).

Writes research/out/sell-on-leave[-<tp>-<sl> | -lower-highs-<short>-<long> | -after-<months>m].md and .csv.
"""
import bisect, csv, datetime as dt, json, statistics as st, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # research/: stl_data and index_tests
from stl_data import add_months, periods

RESEARCH = Path(__file__).resolve().parents[1]
OUT = RESEARCH / 'out'
COST = 0.002
WORDS = {3: 'three', 4: 'four', 5: 'five', 6: 'six'}
_px = {}


def prices(symbol):
    """Dates, opens and adjusted closes (the series the runs trade on)."""
    if symbol not in _px:
        rows = list(csv.DictReader(open(RESEARCH / 'data' / 'prices' / f'{symbol}.csv', encoding='utf-8')))
        d = [dt.date.fromisoformat(r['date']) for r in rows]
        _px[symbol] = (d, [float(r['open']) for r in rows], [float(r['adj']) for r in rows])  # open is stored adjusted
    return _px[symbol]


def close_before(symbol, day):
    d, _, c = prices(symbol)
    i = bisect.bisect_left(d, day) - 1
    return (d[i], c[i]) if i >= 0 else (None, None)


def events(base, strategy, rule, refresh, P, length):
    draft = json.loads((RESEARCH / 'data' / f'draft-{base}.json').read_text(encoding='utf-8'))
    trades = list(csv.DictReader(open(OUT / f'{strategy}-leaders-{base}-trades.csv', encoding='utf-8', newline='')))
    out = []
    for p in P:
        days = [add_months(p['start'], refresh * k) for k in range(length * 12 // refresh + 1)]
        days = [d for d in days if d <= p['end']]
        lists = [{x['symbol'] for x in draft[str(d)]['leaders']} for d in days]
        buys = [t for t in trades if t['period'] == p['label']]
        end = p['end']
        gone = set()  # sold: later refreshes don't count it again (a buy back isn't modelled)
        for k in range(1, len(days)):
            left = days[k]
            for s in sorted(lists[k - 1] - lists[k] - gone):
                shares = sum(float(t['shares']) for t in buys if t['symbol'] == s and dt.date.fromisoformat(t['date']) < left)
                if not shares:
                    continue
                ref_day, ref = close_before(s, left)
                back = next((d for d, l in zip(days[k + 1:], lists[k + 1:]) if s in l), None)
                stop = min(back or end, end + dt.timedelta(days=1))
                d, o, c = prices(s)
                i0, i1 = bisect.bisect_left(d, left), bisect.bisect_left(d, stop)
                exit_ = sold = price = None
                for i in range(i0, i1):
                    exit_ = rule(d, c, i, ref, left)
                    if exit_:
                        j = i + 1 if i + 1 < len(d) and d[i + 1] <= end else i
                        sold, price = d[j], (o[j] if j > i else c[i])
                        break
                last = bisect.bisect_right(d, end) - 1
                held = shares * c[last]
                row = dict(strategy=strategy, period=p['label'], symbol=s, left=left, ref_day=ref_day, ref=ref, shares=shares,
                           at_leave=shares * ref, outcome=exit_ or ('back' if back else 'held'), sold=sold, price=price,
                           held=held, end=d[last])
                if exit_:
                    gone.add(s)
                    row['first_day'] = i == i0
                    sd, so, sc = prices('SPY')
                    a, b = bisect.bisect_left(sd, sold), bisect.bisect_right(sd, end) - 1
                    row['cash'] = shares * price * (1 - COST)
                    row['spy'] = row['cash'] * (1 - COST) * sc[b] / so[a]
                    row['days'] = (sold - left).days
                out.append(row)
    return out


def take_profit_stop_loss(tp, sl):
    def rule(d, c, i, ref, left):
        return 'TP' if c[i] >= ref * (1 + tp / 100) else 'SL' if c[i] <= ref * (1 - sl / 100) else None
    return rule


def lower_highs(short, long):
    def rule(d, c, i, ref, left):
        return 'LH' if max(c[i - short + 1:i + 1]) < max(c[i - long + 1:i + 1]) else None
    return rule


def after(months):
    def rule(d, c, i, ref, left):
        return 'Time' if d[i] >= add_months(left, months) else None
    return rule


def money(x):
    return f'{x:,.0f}'


def pct(x):
    return f'{x * 100:+.1f}%'


FINDINGS = {'': ['## What it shows', '',
            "1. **Almost every stock that leaves the list hits one of the two exits, within months:** 184 of 191 for the comeback, "
            "172 of 180 for the dip, a median of about 4 months after the refresh. The stop loss comes first more often (102 and 101 "
            "against 82 and 71): −10% is within a leader's normal swings.",
            "2. **Selling costs money.** Against holding to the period's end, the sales give 22% less as cash and 6 to 7% less put "
            "into SPY: −23,962 for the comeback and −24,685 for the dip over the 5 periods, about a tenth of each run's gain "
            "(201,035 and 246,934).",
            "3. **The stop loss does most of the damage** (−11.5% and −9.7% into SPY, against −3.6% and −2.4% for the take profit): a "
            "leader that drops 10% after leaving the list more often recovers than keeps falling.",
            "4. **A coin flip with a long tail against it:** about half the sales beat holding (88 of 184, 87 of 172), but the ones "
            "that lose miss leaders that went on compounding (NVDA sold at +36% in 2023, +402% held; AMD sold at −11%, +360% held; "
            "GILD −11%, +344% held). The ones that win avoid falls of 30 to 60% (ALB, NFLX, WDC, AMD in 2021), smaller in money.",
            "5. **Leaving the list doesn't make a stock a laggard:** held to the end, the comeback's stocks sold end at 322,726, "
            "against 298,765 if their sale money had gone into SPY. As the refresh tests found, the stocks a refresh drops do about "
            "as well as the ones it adds.",
            "6. **Selling helps in 4 of 10 period runs** (the comeback in 2013–18 and 2021–26, the dip in 2009–14 and 2013–18), by "
            "4,449 at most, and costs up to 13,714 in the others.", '',
            '## Caveats', '',
            "- **The sale money isn't reinvested by the strategy:** with the list refreshed, both runs spend 93 to 100% of the "
            "budget and leave signals unpaid (446 comeback, 2,936 dip), so in the app the money would buy them. SPY to the period's "
            "end stands in for that.",
            "- **One pair of exits:** +30% / −10% from the last close before the refresh, as asked; not tuned.",
            "- **Same periods, one seed, survivorship** in the early draws, as for every run here. 2021–26 ends on 2026-12-04.", ''],
            '-100-50': ['## What it shows', '',
            "1. **A third of the dropped stocks are sold, after more than a year:** 66 of 191 (comeback) and 68 of 180 (dip), a "
            "median of 16 months after the refresh; 117 and 101 are held to the end, and 8 and 11 come back on the list first.",
            "2. **It costs less in total, only because it sells less:** put into SPY, the sales end −15,563 (comeback) and −16,613 "
            "(dip) below holding over the 5 periods, against about −22,000 to −25,000 for +30% / −10% and lower highs. Per stock sold "
            "it is worse: −11.6% and −9.1% (+30% / −10%: −7.4% and −6.3%).",
            "3. **The −50% stop loss sells at the bottom:** −38.1% and −26.7% against holding, and only 7 of 28 and 9 of 32 stop-loss "
            "sales beat it. A leader down 50% is most often in a crash (FCX in March 2020, then +207% held; PHM in 2011), which it "
            "recovers from.",
            "4. **The +100% take profit still trails holding** (−3.7% and −3.4%, half the sales better): it sells the winners that "
            "keep going (NVDA, AMD and PWR sold at about +100%, then +295% to +402% held) and gains on those that stall (NOW, STZ, "
            "MAS, WYNN).",
            "5. **Selling helps in 2 of 9 period runs** with a sale (the comeback in 2021–26, the dip in 2013–18; the comeback sells "
            "nothing in 2013–18). Three exits tested, none beats holding a dropped leader.", '',
            '## Caveats', '',
            "- **The sale money isn't reinvested by the strategy** (SPY to the period's end stands in for it).",
            "- **Late leavers have little time:** a stock dropped at month 54 has 18 months left in its period, so it rarely reaches "
            "+100% or −50%.",
            "- **Same periods, one seed, survivorship**, as for every run here.", ''],
            '-after-28m': ['## What it shows', '',
            "1. **Only the stocks dropped at month 27 can be sold:** 28 months later is month 55, after the next refresh (month 54); "
            "a stock dropped at month 54 reaches 28 months after its period ends. Of the stocks dropped at month 27, 56 + 22 "
            "(comeback) and 60 + 28 (dip), about 3 in 10 came back on the list at month 54 and are kept; the rest are sold at "
            "month 55, with about 17 months of the period left.",
            "2. **About even with holding, the best of the four exits tested:** put into SPY, the sales end −3,962 (−4.3%) for the "
            "comeback and +1,415 (+1.2%) for the dip over the 5 periods; half the sales beat holding (28 of 56, 34 of 60).",
            "3. **No crash or rally decides it:** the differences are small, 3,392 at most (AMD, sold at +78% in August 2025, +360% "
            "held). By period it helps the dip in 3 of 5 (most in 2013–18, +4,734) and the comeback in 1 of 5.",
            "4. **So a stock that stays off the list for two refreshes is no worse than SPY from then on,** and no better: selling it "
            "frees money without a cost, but no gain either.", '',
            '## Caveats', '',
            "- **Little time after the sale:** about 17 months, so the effect is small by construction. On 8-year periods a sale at "
            "month 55 would leave 41 months.",
            "- **The sale money isn't reinvested by the strategy** (SPY to the period's end stands in for it); with the list "
            "refreshed, both runs leave signals unpaid, which the money would buy in the app.",
            "- **Same periods, one seed, survivorship**, as for every run here.", ''],
            '-8y-after-28m': ['## What it shows', '',
            "1. **More stocks are sold, with more time left:** refreshes at months 27, 54 and 81, so a stock dropped at month 27 is "
            "sold at month 55 (41 months left) and one dropped at month 54 at month 82 (14 months left); one dropped at month 81 "
            "reaches the period's end first. 114 of 254 comeback and 104 of 244 dip positions are sold; 47 and 50 came back on the "
            "list first and are kept.",
            "2. **Selling beats holding, a little:** put into SPY, the sales end +4,658 (+2.1%) for the comeback and +14,368 (+6.0%) "
            "for the dip over the 4 periods, about 1% and 4% of the runs' gain (349,662 and 383,857). Just over half the sales beat "
            "holding (60 of 114, 55 of 104).",
            "3. **Steady for the comeback, one period for the dip:** the comeback is ahead in 3 of 4 periods (−367 in the fourth). "
            "The dip's 2015–22 gives +11,152 of its +14,368 (ADBE, NFLX and INTU fell after it sold them); without it, +3,216.",
            "4. **The misses are smaller than with the price exits:** KLAC (sold at +51% in 2019, +343% held), FTNT and MU. After "
            "two refreshes off the list, few dropped stocks are still the leaders that run away.",
            "5. **Only with the money put to work:** kept as cash, the sales end 18.5% and 11.5% below holding. In the app the money "
            "would buy the signals the budget can't pay, which SPY stands in for here.",
            "6. **So on 8-year runs, selling a stock still off the list 28 months after it left pays a little;** on 6-year runs "
            "(`sell-on-leave-after-28m.md`) it was about even. It is the only exit tested that doesn't cost money.", '',
            '## Caveats', '',
            "- **Four periods overlapping by half,** and the dip's result rests on 2015–22.",
            "- **The sale money goes into SPY,** not back into the strategy's own signals.",
            "- **Same seed and survivorship** as every run here; 2019–26 ends on 2026-12-04, about 13 months after its last sales.", ''],
            '-8y-after-16m': ['## What it shows', '',
            "1. **The list drawn again every 15 months, a stock sold if still off it 16 months after it left** (one refresh missed). "
            "208 comeback and 207 dip positions are sold; 108 and 81 times a dropped stock came back at the next refresh first and "
            "was kept.",
            "2. **Selling costs money:** put into SPY, the sales end −31,501 (−7.0%) for the comeback and −20,107 (−4.1%) for the "
            "dip over the 4 periods, though just over half the sales beat holding (115 of 208, 120 of 207).",
            "3. **2019–26 decides it:** −27,853 and −26,577 there, from leaders sold after one missed refresh that went on to run "
            "(AMD sold at −33% in November 2022, +380% held; AVGO sold at +114% in 2021, +1,437% held; STX +1,035% held). Without "
            "2019–26: −3,647 (comeback) and +6,470 (dip).",
            "4. **One missed refresh is too soon:** a dropped leader is often only resting. Compare `sell-on-leave-8y-after-31m.md` "
            "(two missed refreshes).", '',
            '## Caveats', '',
            "- **A sold stock isn't bought back** if it comes back on the list later (the run doesn't model the sale).",
            "- **The sale money goes into SPY,** not back into the strategy's own signals.",
            "- **Four periods overlapping by half;** same seed and survivorship as every run here.", ''],
            '-8y-after-31m': ['## What it shows', '',
            "1. **The list drawn again every 15 months, a stock sold if still off it 31 months after it left** (two refreshes "
            "missed). 125 comeback and 131 dip positions are sold, a median of 31 months after leaving; 156 and 116 times a dropped "
            "stock came back first and was kept.",
            "2. **About even with holding, a little ahead for the dip:** put into SPY, the sales end +6 (0.0%) for the comeback and "
            "+5,305 (+2.0%) for the dip over the 4 periods; more than half the sales beat holding (73 of 125, 77 of 131).",
            "3. **Far better than selling at 16 months** (−31,501 and −20,107): the extra refresh keeps the leaders that were only "
            "resting (AMD, AVGO), and the misses left are smaller (STX, MU, KLAC: up to 8,244).",
            "4. **Not better than the 27-month list sold at 28 months** (`sell-on-leave-8y-after-28m.md`: +4,658 and +14,368), and "
            "the 15-month list itself does worse for the comeback (IRR +15.0% against +16.1% refreshed every 27 months; the dip "
            "+14.3% both).", '',
            '## Caveats', '',
            "- **A sold stock isn't bought back** if it comes back on the list later (the run doesn't model the sale).",
            "- **The sale money goes into SPY,** not back into the strategy's own signals.",
            "- **Four periods overlapping by half;** same seed and survivorship as every run here.", ''],
            '-lower-highs-40-110': ['## What it shows', '',
            "1. **It sells every stock that leaves the list, most within days:** all 191 comeback and 180 dip positions, 90 and 85 "
            "on the first day (median 7 and 13 days). A stock usually leaves the list because its momentum faded, so its 110-day "
            "high is already more than 40 days old: in practice the rule is close to selling on leaving the list.",
            "2. **Selling still costs money,** a little less than +30% / −10%: put into SPY, the sale money ends 6.7% (comeback) and "
            "5.3% (dip) below holding, −22,557 and −21,580 over the 5 periods (+30% / −10%: −23,962 and −24,685). As cash, 24.7% and "
            "23.2% below.",
            "3. **Again a coin flip with a long tail against it:** 94 of 191 and 95 of 180 sales beat holding. The misses are the "
            "same leaders (PWR sold at −1%, +295% held; NVDA in 2019 and 2023; AMD; GILD), the wins the same falls avoided (ALB, WDC, "
            "VLO, WHR).",
            "4. **Selling helps in 4 of 10 period runs** (the comeback in 2013–18 and 2021–26, the dip in 2009–14 and 2013–18), by "
            "3,738 at most, and costs up to 12,434 in the others.",
            "5. **So lower highs don't single out the dropped stocks that go on to fall.** Both exits tested lose to holding by about "
            "a tenth of the runs' gain, because a leader dropped from the list does about as well as SPY or better.", '',
            '## Caveats', '',
            "- **Closes, not intraday highs:** the 40 and 110-day highs are the highest adjusted closes.",
            "- **The rule counts from the refresh day, not from a new lower high:** a stock already making lower highs is sold the "
            "next day. Waiting for a high made after leaving would sell fewer.",
            "- **The sale money isn't reinvested by the strategy** (SPY to the period's end stands in for it); same periods, one "
            "seed, survivorship, as for every run here.", '']}


def main():
    args = dict(zip(sys.argv[1::2], sys.argv[2::2]))
    base = args.get('--base', '6y-refresh27m')
    refresh = int(base.split('refresh')[1].rstrip('m'))
    if args.get('--rule') == 'lower-highs':
        short, long = int(args.get('--short', 40)), int(args.get('--long', 110))
        rule, exits, tag = lower_highs(short, long), ('LH',), f'-lower-highs-{short}-{long}'
        title = f'lower highs ({short}-day high below the {long}-day high)'
        how = (f'on the first close from the refresh day on where the highest close of the last {short} trading days is below '
               f'the highest close of the last {long} (lower highs, LH), it is sold at the next open')
    elif args.get('--rule') == 'after':
        months = int(args.get('--months', 28))
        rule, exits, tag = after(months), ('Time',), f'-after-{months}m'
        title = f'after {months} months off the list'
        how = (f'if it is still off the list {months} months after it left, it is sold at the next open after the first close '
               "from that day on (the period's end comes first for a stock dropped at the last refresh)")
    else:
        tp, sl = float(args.get('--tp', 30)), float(args.get('--sl', 10))
        rule, exits, tag = take_profit_stop_loss(tp, sl), ('TP', 'SL'), '' if (tp, sl) == (30, 10) else f'-{tp:g}-{sl:g}'
        title = f'+{tp:g}% / −{sl:g}%'
        how = (f'from its last close before the refresh, a close at +{tp:g}% or more (take profit, TP) or −{sl:g}% or less '
               '(stop loss, SL) sells it at the next open')
    cfg = json.loads((RESEARCH / 'settings' / f'comeback-leaders-{base}.json').read_text(encoding='utf-8'))
    length, step = cfg['yearsAPeriod'], cfg['periodStep']
    P = periods(length=length, step=step, count=cfg['periodCount'])
    if base != '6y-refresh27m':
        tag = f"-{base.split('-refresh')[0]}{tag}"
    rows = [r for s in ('comeback', 'dip') for r in events(base, s, rule, refresh, P, length)]
    with open(OUT / f'sell-on-leave{tag}.csv', 'w', encoding='utf-8', newline='') as f:
        keys = ['strategy', 'period', 'symbol', 'left', 'ref_day', 'ref', 'shares', 'at_leave', 'outcome', 'first_day', 'sold', 'price', 'days',
                'cash', 'spy', 'held', 'end']
        w = csv.DictWriter(f, keys, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)

    md = [f'# Selling a stock that leaves the list: {title}', '',
          f'The comeback and the dip on the {WORDS[len(P)]} {length}-year periods ({P[0]["label"]} to {P[-1]["label"]}, overlapping by '
          f'{length - step} years), {cfg["budget"]:,} a period, '
          f'the leaders drawn again every {refresh} months (`comeback-leaders-{base}.md`, `dip-leaders-{base}.md`). A stock held '
          f'when a refresh drops it from the list becomes a sell candidate: {how}, with the runs\' '
          'costs (0.2% a trade). A stock back on the list at a later refresh first is watched again and kept. Script: '
          '`research/combined/sell_on_leave.py`; every position in `sell-on-leave' + tag + '.csv`.', '',
          'Only the stocks sold are compared: the sale money, kept as cash or put into SPY to the period\'s end, against holding '
          'them to the period\'s end (the runs\' end value, no sale). Nothing else in the run changes.', '']

    md += ['## What happened to the stocks that left the list', '',
           '| | Times a held stock left | Value when they left | ' + ' | '.join(exits) + ' | Sold on the first day | Neither (held to the end) | Back on the list |',
           '|---|---|---|' + '---|' * (len(exits) + 3)]
    for s in ('comeback', 'dip'):
        r = [x for x in rows if x['strategy'] == s]
        n = lambda o: sum(x['outcome'] == o for x in r)
        md.append(f"| {s.title()} | {len(r)} | {money(sum(x['at_leave'] for x in r))} | " + ' | '.join(str(n(e)) for e in exits)
                  + f" | {sum(bool(x.get('first_day')) for x in r)} | {n('held')} | {n('back')} |")
    md.append('')

    md += ['## The stocks sold: sale against holding to the end', '',
           '| | Sold | Days to the sale, median | Value when they left | Sale money | Held to the end | Sale, cash − held | '
           'Sale into SPY | Into SPY − held | Sales better than holding |', '|---|---|---|---|---|---|---|---|---|---|']
    summary = {}
    for s in ('comeback', 'dip'):
        for o in (exits + ('All',) if len(exits) > 1 else ('All',)):
            r = [x for x in rows if x['strategy'] == s and (x['outcome'] == o or (o == 'All' and x['outcome'] in exits))]
            if not r:
                continue
            a, c, h, y = (sum(x[k] for x in r) for k in ('at_leave', 'cash', 'held', 'spy'))
            better = sum(x['spy'] > x['held'] for x in r)
            summary[s, o] = (len(r), a, c, h, y, better)
            name = f'**{s.title()}, all sold**' if o == 'All' else f'{s.title()}, {o}'
            md.append(f"| {name} | {len(r)} | {st.median(x['days'] for x in r):.0f} | {money(a)} | {money(c)} | {money(h)} | "
                      f"{money(c - h)} ({pct(c / h - 1)}) | {money(y)} | {money(y - h)} ({pct(y / h - 1)}) | {better} of {len(r)} |")
    md.append('')

    md += ['## By period, all sold, sale into SPY − held', '', '| | ' + ' | '.join(p['label'] for p in P) + ' |',
           '|---|' + '---|' * len(P)]
    for s in ('comeback', 'dip'):
        cells = []
        for p in P:
            r = [x for x in rows if x['strategy'] == s and x['period'] == p['label'] and x['outcome'] in exits]
            cells.append(f"{money(sum(x['spy'] - x['held'] for x in r))} ({len(r)})" if r else '–')
        md.append(f'| {s.title()} | ' + ' | '.join(cells) + ' |')
    md.append('')

    md += ['## Largest differences', '', '| Strategy | Period | Stock | Left | Exit | Sold | Held to the end | Sale into SPY − held |',
           '|---|---|---|---|---|---|---|---|']
    sold = sorted((x for x in rows if x['outcome'] in exits), key=lambda x: x['spy'] - x['held'])
    for x in sold[:8] + sold[-5:]:
        md.append(f"| {x['strategy'].title()} | {x['period']} | {x['symbol']} | {x['left']} | {x['outcome']} {x['sold']} | "
                  f"{pct(x['price'] / x['ref'] - 1)} | {pct(x['held'] / x['at_leave'] - 1)} | {money(x['spy'] - x['held'])} |")
    md.append('')
    md += FINDINGS.get(tag, [])
    (OUT / f'sell-on-leave{tag}.md').write_text('\n'.join(md), encoding='utf-8')
    for k, v in summary.items():
        print(k, v)
    print(f'Wrote research/out/sell-on-leave{tag}.md')


if __name__ == '__main__':
    main()
