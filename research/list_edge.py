"""How solid is the list's edge over SPY? The chosen setting as one account, 2005 to today.

Usage: python research/list_edge.py [--min-trade 200] [--fee 1] [--spread 0.05]

The chosen setting (research/STL2.md): 3,000 at the start and 500 a month, 500 more on each Nasdaq bear buy, all bought in
the 45 leaders drawn every January (data/draft-6y-refresh12m.json), trades of at least `min-trade` to the stocks in turn at
`fee` plus `spread`% a buy or sale; a stock off the list at two draws in a row is sold (research/list_sell.py). One
account from 1 January 2005 to the last price, against the same deposits in SPY (no cost).

Measures, on the time-weighted monthly returns (deposits taken out): each calendar year's return and the excess over SPY;
the mean excess, its standard error and t-statistic over the full years; how often the list wins; a bootstrap of the years
(10,000 draws) for the chance the mean excess is above 0; beta and tracking error against SPY; the largest fall; the
money-weighted IRR and profit of both; and the same run with no costs, for what the costs take.

Writes research/out/list-edge.md.
"""
import argparse, bisect, json, random, statistics
from types import SimpleNamespace

from bear_sell import xirr
from combined import OUT, RESEARCH, prices, read_trades, spy_only
from combined_years import by_year, drawdown, reference, returns
from list_sell import run
from stl_data import periods


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--min-trade', type=float, default=200)
    ap.add_argument('--fee', type=float, default=1)
    ap.add_argument('--spread', type=float, default=0.05)
    a = ap.parse_args()
    p = periods(length=22, step=1, count=1)[0]
    draft = json.loads((RESEARCH / 'data' / 'draft-6y-refresh12m.json').read_text(encoding='utf-8'))
    sd = prices('SPY')[0]
    lists = {sd[bisect.bisect_left(sd, __import__('datetime').date.fromisoformat(k))]: {x['symbol'] for x in v['leaders']}
             for k, v in draft.items() if k[:2] == '20'}
    nasdaq = sorted({t['day'] for ts in read_trades('bear').values() for t in ts if t['symbol'] == '^IXIC'})
    extra = {d: 500.0 for d in nasdaq if p['start'] <= d <= p['end']}
    base = dict(initial=3000, monthly=500, extra=500)
    res = {}
    for name, cost in (('costs', dict(min_trade=a.min_trade, fee=a.fee, spread=a.spread)),
                       ('no costs', dict(min_trade=a.min_trade, fee=0, spread=0))):
        res[name] = run(p, lists, dict(extra), SimpleNamespace(**base, **cost), after=12)
    r = res['costs']
    days = [d for d, _, _ in r['monthly']]
    lst = returns(r['monthly'])
    spy = reference(days, ['SPY'])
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
    spy_end = spy_only(r['deposits'], p['end'])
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
          f'From `research/list_edge.py`: the chosen setting as one account from {p["start"]} to {p["end"]} ({n_years:.1f} years): '
          '3,000 + 500 a month and 500 on each Nasdaq bear buy, the 45 leaders drawn every January, a stock off two draws in a '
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
    (OUT / 'list-edge.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('Wrote research/out/list-edge.md')


if __name__ == '__main__':
    main()
