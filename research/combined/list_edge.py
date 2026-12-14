"""How solid is the list's edge over SPY? The chosen setting as one account, 2005 to today.

Usage: python research/combined/list_edge.py [--min-trade 200] [--fee 1] [--spread 0.05] [--exclude Momentum] [--extra 0] [--bench QQQ]

The chosen setting (research/STL2.md): 3,000 at the start and 500 a month, 500 more on each Nasdaq bear buy, all bought in
the 45 leaders drawn every January (data/draft-6y-refresh12m.json), trades of at least `min-trade` to the stocks in turn at
`fee` plus `spread`% a buy or sale; a stock off the list at two draws in a row is sold (research/combined/list_sell.py). One
account from 1 January 2005 to the last price, against the same deposits in SPY (no cost).

Measures, on the time-weighted monthly returns (deposits taken out): each calendar year's return and the excess over SPY;
the mean excess, its standard error and t-statistic over the full years; how often the list wins; a bootstrap of the years
(10,000 draws) for the chance the mean excess is above 0; beta and tracking error against SPY; the largest fall; the
money-weighted IRR and profit of both; and the same run with no costs, for what the costs take. `--bench` puts another fund
in SPY's place (QQQ: the Nasdaq-100), in every line.

Writes research/out/list-edge[-no-<group>][-no-bear][-vs-<bench>].md.
"""
import argparse, bisect, json, random, statistics, sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # research/: stl_data and index_tests
from combined import OUT, RESEARCH, last_close, prices, read_trades
from combined_years import by_year, drawdown, reference, returns
from list_sell import run
from stl_data import periods, spain_tax, xirr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--min-trade', type=float, default=200)
    ap.add_argument('--fee', type=float, default=1)
    ap.add_argument('--spread', type=float, default=0.05)
    ap.add_argument('--exclude', default='', help='leave out the stocks of these groups (comma-separated, e.g. Momentum)')
    ap.add_argument('--extra', type=float, default=500, help='the extra money a Nasdaq bear buy puts in (0: none)')
    ap.add_argument('--bench', default='SPY', help='the fund to compare with (SPY, QQQ)')
    a = ap.parse_args()
    B = a.bench
    groups = set(filter(None, a.exclude.split(',')))
    report = 'list-edge' + ''.join('-no-' + g.lower().replace(' ', '-') for g in sorted(groups)) + ('' if a.extra else '-no-bear') + ('' if B == 'SPY' else f'-vs-{B.lower()}')
    p = periods(length=22, step=1, count=1)[0]
    draft = json.loads((RESEARCH / 'data' / 'draft-6y-refresh12m.json').read_text(encoding='utf-8'))
    sd = prices('SPY')[0]
    lists = {sd[bisect.bisect_left(sd, __import__('datetime').date.fromisoformat(k))]: {x['symbol'] for x in v['leaders'] if x['group'] not in groups}
             for k, v in draft.items() if k[:2] == '20'}
    nasdaq = sorted({t['day'] for ts in read_trades('bear').values() for t in ts if t['symbol'] == '^IXIC'})
    extra = {d: a.extra for d in nasdaq if p['start'] <= d <= p['end'] and a.extra}
    base = dict(initial=3000, monthly=500, extra=a.extra)
    res = {}
    for name, cost in (('costs', dict(min_trade=a.min_trade, fee=a.fee, spread=a.spread)),
                       ('no costs', dict(min_trade=a.min_trade, fee=0, spread=0)),
                       ('taxed', dict(min_trade=a.min_trade, fee=a.fee, spread=a.spread, tax=True))):
        res[name] = run(p, lists, dict(extra), SimpleNamespace(**base, **cost), after=12)
    r = res['costs']
    days = [d for d, _, _ in r['monthly']]
    lst = returns(r['monthly'])
    spy = reference(days, [B])
    ly, sy = by_year(lst), by_year(spy)
    years = sorted(y for y in ly if ly[y][1] == 12)
    ex = [ly[y][0] - sy[y][0] for y in years]
    mean, sdv = statistics.mean(ex), statistics.stdev(ex)
    se = sdv / len(ex) ** 0.5
    rng = random.Random(20261206)
    boot = [statistics.mean(rng.choices(ex, k=len(ex))) for _ in range(10000)]
    m_l = [x for _, x in lst]
    m_s = [x for _, x in spy]
    cov = statistics.covariance(m_l, m_s)
    beta = cov / statistics.variance(m_s)
    te = statistics.stdev([x - y for x, y in zip(m_l, m_s)]) * 12 ** 0.5
    alpha = (statistics.mean(m_l) - beta * statistics.mean(m_s)) * 12
    flows = sorted((k, -v) for k, v in r['deposits'].items())
    spy_end = sum(v / last_close(B, k) for k, v in r['deposits'].items()) * last_close(B, p['end'])
    irr = {n: xirr(flows + [(p['end'], x['account'])]) for n, x in res.items()}
    irr_spy = xirr(flows + [(p['end'], spy_end)])
    n_years = (p['end'] - p['start']).days / 365.25
    g_l = 1.0
    for x in m_l:
        g_l *= 1 + x
    g_s = 1.0
    for x in m_s:
        g_s *= 1 + x
    tw_l, tw_s = g_l ** (1 / n_years) - 1, g_s ** (1 / n_years) - 1
    md = ['# How solid is the list\'s edge over SPY?', '',
          f'From `research/combined/list_edge.py`: the chosen setting as one account from {p["start"]} to {p["end"]} ({n_years:.1f} years): '
          f'3,000 + 500 a month and {a.extra:,.0f} on each Nasdaq bear buy, the leaders drawn every January'
          + (f' without {", ".join(sorted(groups))}' if groups else '') + ', a stock off two draws in a '
          f'row sold, trades of at least {a.min_trade:,.0f} in turn at {a.fee:g} + {a.spread:g}%. Against the same deposits in SPY '
          '(no cost). Returns time-weighted (deposits taken out), month-start values; full calendar years only.', '',
          '## Each year', '', '| Year | List | SPY | Excess |', '|---|---|---|---|']
    md += [f'| {y} | {ly[y][0]:+.1%} | {sy[y][0]:+.1%} | {ly[y][0] - sy[y][0]:+.1%} |' for y in years]
    md += ['', '## The edge', '', '| Measure | Value |', '|---|---|',
           f'| Put in | {r["put_in"]:,.0f} |',
           f'| Account at the end: list / SPY | {r["account"]:,.0f} / {spy_end:,.0f} |',
           f'| Profit: list / SPY | {r["account"] - r["put_in"]:,.0f} / {spy_end - r["put_in"]:,.0f} |',
           f'| IRR: list / SPY | {irr["costs"]:.2%} / {irr_spy:.2%} |',
           f'| Time-weighted a year: list / SPY | {tw_l:.2%} / {tw_s:.2%} |',
           f'| Years the list beats SPY | {sum(e > 0 for e in ex)} of {len(ex)} |',
           f'| Mean excess a year (arithmetic) | {mean:+.2%} |',
           f'| Median excess a year | {statistics.median(ex):+.2%} |',
           f'| Standard deviation of the yearly excess | {sdv:.2%} |',
           f'| Standard error of the mean / t-statistic | {se:.2%} / {mean / se:.2f} |',
           f'| Bootstrap: chance the mean excess > 0 | {sum(b > 0 for b in boot) / len(boot):.1%} |',
           f'| Bootstrap 90% range of the mean excess | {sorted(boot)[500]:+.2%} to {sorted(boot)[9500]:+.2%} |',
           f'| Beta to SPY (monthly) | {beta:.2f} |',
           f'| Alpha a year (monthly regression) | {alpha:+.2%} |',
           f'| Tracking error a year | {te:.2%} |',
           f'| Largest fall: list / SPY | {drawdown(lst)[0]:+.1%} / {drawdown(spy)[0]:+.1%} |',
           f'| Worst year: list / SPY | {min(ly[y][0] for y in years):+.1%} / {min(sy[y][0] for y in years):+.1%} |',
           f'| Trades / costs paid | {r["trades"]:,} / {r["fees"]:,.0f} |',
           f'| IRR with no costs | {irr["no costs"]:.2%} (costs take {(irr["no costs"] - irr["costs"]) * 100:.2f} points) |',
           f'| Profit with no costs | {res["no costs"]["account"] - r["put_in"]:,.0f} |']
    t = res['taxed']
    spy_tax = spain_tax(max(0.0, spy_end - t['put_in']))
    spy_after = spy_end - spy_tax
    t_flows = sorted(flows + [(d, -v) for d, v in t['tax_paid'].items()])  # The tax is money put in that earns nothing.
    t_irr = xirr(t_flows + [(p['end'], t['account'] - t['tax_held'])])
    t_irr_after = xirr(t_flows + [(p['end'], t['after_tax'])])
    spy_irr_after = xirr(flows + [(p['end'], spy_after)])
    years_tax = {y: v for y, v in t['tax_by_year'].items() if v > 0}
    md += ['', '## With Spanish tax on the gains sold', '',
           "Each year's gains less losses from the stocks sold, after losses carried from the 4 years before, taxed at Spain's "
           'savings rates (19% to 6,000, 21% to 50,000, 23% to 200,000, 27% to 300,000, 30% above; 2025–2026, taken for every '
           'year) and paid in full on 1 July of the next year from outside money (the deposits stay invested; the tax counts as '
           'money put in that earns nothing). SPY is never sold, '
           'so it pays nothing until the end. *Sold at the end*: everything sold on the last day, all gains still held taxed in '
           'that one year. Dividends left out for both (the prices include them untaxed). Euros and dollars taken as equal.', '',
           '| Measure | List | SPY |', '|---|---|---|',
           f'| Tax paid during the {n_years:.0f} years | {sum(t["tax_paid"].values()):,.0f} | 0 |',
           f'| Tax due on the gains sold so far, not yet paid | {t["tax_held"]:,.0f} | 0 |',
           f'| Account, held, less that tax | {t["account"] - t["tax_held"]:,.0f} | {spy_end:,.0f} |',
           f'| IRR, held | {t_irr:.2%} (untaxed {irr["costs"]:.2%}) | {irr_spy:.2%} |',
           f'| Gains still held at the end | {t["unrealized"]:,.0f} | {spy_end - t["put_in"]:,.0f} |',
           f'| Tax if sold at the end | {t["final_tax"]:,.0f} | {spy_tax:,.0f} |',
           f'| Account after selling and tax | {t["after_tax"]:,.0f} | {spy_after:,.0f} |',
           f'| Profit after all tax (less the tax paid on the way) | {t["after_tax"] - t["put_in"] - sum(t["tax_paid"].values()):,.0f} | {spy_after - t["put_in"]:,.0f} |',
           f'| IRR after all tax | {t_irr_after:.2%} | {spy_irr_after:.2%} |',
           '', 'Tax by year (list; the last is the sale of everything): ' + ', '.join(f'{y}: {v:,.0f}' for y, v in sorted(years_tax.items())) + '.']
    md = [x.replace('SPY', B) for x in md]
    (OUT / f'{report}.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print(f'Wrote research/out/{report}.md')


if __name__ == '__main__':
    main()
