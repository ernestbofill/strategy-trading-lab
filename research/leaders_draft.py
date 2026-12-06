"""The leaders draft (ROADMAP item 59, docs/backtest.md *The leaders draft*), drawn outside the app.

Usage: python research/leaders_draft.py [--length 6 --step 4 --count 5 | --step-months 18 --count 12] [--refresh-months 9]
  (default: 20 years in 4-year periods; with the options, `count` periods of `length` years, starting `step` years (or `step-months` months) apart,
  written to leaders-draft-<length>y.* and data/draft-<length>y.json; --refresh-months draws the list again every N months of
  each period, keyed by the refresh day, in *-refresh<N>m files)

Fetches every S&P 500 member of each period's start from Yahoo (cached in research/data/yahoo, so a re-run is fast), writes the
price dataset (research/data/prices/SYMBOL.csv for every drawable member and SPY), and draws, per period:
  - 35 leaders in 9 industry groups: a pool of the 2 x seats largest members by traded value, seats to the best 12-1 momentum;
  - 10 momentum seats from the members left, at most 3 per Yahoo sector.
Outputs in research/out: leaders-draft.csv (the picks), leaders-pools.csv (every pool member, picked or not),
leaders-draft.md (the report); research/data/draft.json (picks and all drawable members per period, read by compare_spy.py).
"""
import json, sys
from collections import defaultdict
from stl_data import CACHE, D, Membership, add_months, periods, chart, search, write_prices, write_csv, md_table, names_match, OUT

GROUPS = [  # name, seats, Yahoo industries (docs/backtest.md, *The groups*)
    ('Semiconductors', 5, ['Semiconductors', 'Semiconductor Equipment & Materials']),
    ('Software', 5, ['Software—Application', 'Software—Infrastructure']),
    ('Grid and power equipment', 5, ['Electrical Equipment & Parts', 'Specialty Industrial Machinery', 'Engineering & Construction']),
    ('Utilities and renewables', 4, ['Utilities—Diversified', 'Utilities—Independent Power Producers', 'Utilities—Regulated Electric',
                                     'Utilities—Regulated Gas', 'Utilities—Regulated Water', 'Utilities—Renewable', 'Solar']),
    ('Oil and gas', 3, ['Oil & Gas Integrated', 'Oil & Gas E&P', 'Oil & Gas Midstream']),
    ('Banks', 3, ['Banks—Diversified', 'Capital Markets']),
    ('Big pharma', 3, ['Drug Manufacturers—General']),
    ('Hardware', 3, ['Consumer Electronics', 'Computer Hardware', 'Communication Equipment', 'Electronic Components']),
    ('Internet and platforms', 4, ['Internet Content & Information', 'Internet Retail', 'Entertainment', 'Auto Manufacturers']),
]
MOMENTUM_SEATS, PER_SECTOR = 10, 3
TRADED_DAYS, MIN_TRADED_DAYS, WARMUP_SLACK = 60, 40, 7
INDUSTRY_GROUP = {i: g for g, _, inds in GROUPS for i in inds}


def adj_on(bars_by_date, dates, d):
    """The adjusted close on d, or the last one up to 7 days before."""
    for k in range(8):
        x = d.fromordinal(d.toordinal() - k)
        if x in bars_by_date:
            return bars_by_date[x]['adj']
    return None


def main():
    m = Membership()
    spy, _ = chart('SPY')
    write_prices('SPY', spy)
    cal = [b['date'] for b in spy]
    args = dict(zip(sys.argv[1::2], map(int, sys.argv[2::2])))
    length = args.get('--length', 4)
    P = periods(today=cal[-1], length=length, step=args.get('--step'), count=args.get('--count'),
                step_months=args.get('--step-months'))  # Back from the last price, as research/backtest does.
    tag = (f'-{length}y' if length != 4 else '') + (f"-{args['--step-months']}m" if '--step-months' in args else '')
    if '--refresh-months' in args:
        # The list drawn again every N months of each period: one draw per refresh day, keyed by that day.
        n = args['--refresh-months']
        days = sorted({add_months(p['start'], n * k) for p in P for k in range(12 * length // n + 1)
                       if add_months(p['start'], n * k) <= p['end']})
        P = [dict(label=str(d), start=d, end=d, warm=add_months(d, -15), partial=False) for d in days]
        tag += f'-refresh{n}m'
    since = P[0]['warm']

    # Every member of every start, fetched once per Yahoo symbol.
    wanted = {}
    for p in P:
        for t in m.on(p['start']):
            sym, note = m.resolve(t, p['start'])
            wanted.setdefault(p['label'], []).append((t, sym, note))
    symbols = sorted({s for v in wanted.values() for _, s, _ in v if s})
    print(f'{len(symbols)} Yahoo symbols over {len(P)} starts (cached ones are instant)')
    info = {}
    for i, s in enumerate(symbols):
        if i % 50 == 0:
            print(f'  {i}/{len(symbols)} {s}')
        bars, name = chart(s)
        sector = industry = None
        if bars:
            sector, industry = search(s)
        info[s] = dict(bars=bars, name=name, sector=sector or m.sectors.get(s), industry=industry or m.industries.get(s),
                       by_date={b['date']: b for b in bars})

    draft, pool_rows, pick_rows, report = {}, [], [], []
    class_of = {}
    for p in P:
        start = p['start']
        before = [d for d in cal if d < start]
        window = before[-TRADED_DAYS:]
        t12, t1 = (before[-252], before[-21]) if len(before) >= 252 else (None, None)
        missing = defaultdict(list)
        cands = []
        for t, s, note in wanted[p['label']]:
            if not s:
                missing['no Yahoo symbol'].append(t); continue
            x = info[s]
            if not x['bars']:
                missing['no prices'].append(t); continue
            wn = m.wikipedia_name(t, start)
            if note is None and wn and x['name'] and not names_match(wn, x['name']):
                missing['name differs'].append(t); continue
            if not x['sector']:
                missing['no sector'].append(t); continue
            first, last = x['bars'][0]['date'], x['bars'][-1]['date']
            if first > p['warm'].fromordinal(p['warm'].toordinal() + WARMUP_SLACK) or last < start:
                missing['no prices over the warm-up'].append(t); continue
            days = [x['by_date'][d] for d in window if d in x['by_date']]
            if len(days) < MIN_TRADED_DAYS:
                missing['too few traded days'].append(t); continue
            traded = sum(b['close'] * b['volume'] for b in days) / len(days)
            mom = None
            if t12:
                a12, a1 = adj_on(x['by_date'], cal, t12), adj_on(x['by_date'], cal, t1)
                mom = a1 / a12 - 1 if a12 and a1 else None
            cands.append(dict(ticker=t, symbol=s, name=x['name'], sector=x['sector'], industry=x['industry'], traded=traded, mom=mom,
                              company=m.company(t, start)))
        # One share class per company: the one kept before, else the most traded.
        by_co = defaultdict(list)
        for c in cands:
            by_co[c['company']].append(c)
        eligible = []
        for co, cs in by_co.items():
            keep = next((c for c in cs if class_of.get(co) == c['symbol']), None) or max(cs, key=lambda c: c['traded'])
            class_of[co] = keep['symbol']
            eligible.append(keep)
            missing['other share class'] += [c['ticker'] for c in cs if c is not keep]
        # Two tickers, one symbol: count once.
        eligible = list({c['symbol']: c for c in sorted(eligible, key=lambda c: c['traded'])}.values())

        picks, taken, open_seats = [], set(), []
        rank = lambda c: (-c['mom'], c['symbol'])
        for g, seats, inds in GROUPS:
            members = sorted((c for c in eligible if c['industry'] in inds), key=lambda c: (-c['traded'], c['symbol']))
            pool = members[:2 * seats]
            chosen = sorted((c for c in pool if c['mom'] is not None), key=rank)[:seats]
            if len(chosen) < seats:
                open_seats.append(f'{g}: {seats - len(chosen)}')
            for i, c in enumerate(pool, 1):
                pool_rows.append(dict(period=p['label'], group=g, size_rank=i, **row(c), picked=c in chosen))
            for c in chosen:
                picks.append(dict(c, group=g)); taken.add(c['symbol'])
        per_sector = defaultdict(int)
        momentum = []
        for c in sorted((c for c in eligible if c['symbol'] not in taken and c['mom'] is not None), key=rank):
            if len(momentum) == MOMENTUM_SEATS:
                break
            if per_sector[c['sector']] < PER_SECTOR:
                per_sector[c['sector']] += 1
                momentum.append(c)
        for c in momentum:
            picks.append(dict(c, group='Momentum'))
        for c in picks:
            pick_rows.append(dict(period=p['label'], group=c['group'], **row(c)))
        unlisted = sorted({c['industry'] or '(none)' for c in eligible if c['industry'] not in INDUSTRY_GROUP})
        draft[p['label']] = dict(start=str(start), end=str(p['end']), partial=p['partial'],
                                 leaders=[dict(symbol=c['symbol'], group=c['group']) for c in picks],
                                 eligible=[dict(symbol=c['symbol'], sector=c['sector'], industry=c['industry']) for c in eligible])
        report.append((p, len(wanted[p['label']]), eligible, picks, open_seats, missing, unlisted))

    for s in {c['symbol'] for v in draft.values() for c in v['eligible']}:
        write_prices(s, info[s]['bars'])

    OUT.mkdir(exist_ok=True)
    fields = ['period', 'group', 'size_rank', 'symbol', 'ticker', 'name', 'sector', 'industry', 'traded_musd', 'momentum_pct', 'picked']
    write_csv(OUT / f'leaders-draft{tag}.csv', pick_rows, fields)
    write_csv(OUT / f'leaders-pools{tag}.csv', pool_rows, fields)
    (CACHE / f'draft{tag}.json').write_text(json.dumps(draft, indent=1), encoding='utf-8')
    (OUT / f'leaders-draft{tag}.md').write_text(markdown(report), encoding='utf-8')
    print(f'Wrote {OUT}/leaders-draft{tag}.csv, leaders-pools{tag}.csv, leaders-draft{tag}.md, draft{tag}.json')


def row(c):
    return dict(symbol=c['symbol'], ticker=c['ticker'], name=c['name'], sector=c['sector'], industry=c['industry'],
                traded_musd=f"{c['traded'] / 1e6:.1f}", momentum_pct='' if c['mom'] is None else f"{c['mom'] * 100:.1f}")


def markdown(report):
    out = ['# The leaders draft', '',
           'Drawn by `research/leaders_draft.py` (docs/backtest.md, *The leaders draft*). Pools: the 2 × seats largest members by traded '
           'value (60 trading days before the start); seats: best 12-1 momentum. Momentum seats: the best 12-1 of the members left, at most 3 per sector.', '']
    for p, n, eligible, picks, open_seats, missing, unlisted in report:
        out += [f"## {p['label']} (start {p['start']})", '',
                f'{n} members, {len(eligible)} drawable, {len(picks)} leaders. Open seats: {", ".join(open_seats) or "none"}.', '']
        out.append(md_table(['Group', 'Leaders (12-1 momentum)'],
                            [[g, ', '.join(f"{c['symbol']} ({c['mom'] * 100:+.0f}%)" for c in picks if c['group'] == g)]
                             for g in [g for g, _, _ in GROUPS] + ['Momentum']]))
        out += ['', 'Not drawable: ' + '; '.join(f'{k} {len(v)}' for k, v in sorted(missing.items())) + '.', '',
                'Industries in no group: ' + ', '.join(unlisted) + '.', '']
    return '\n'.join(out)


if __name__ == '__main__':
    main()
