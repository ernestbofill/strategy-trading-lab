"""STL2's money model after Spanish tax (Ernest, 2026-12-16): Comeback with no cap, 2% a trade, Trend sold first when
cash is short, then an extra deposit; against the 70% cap, Trend alone and SPY with the same deposits.

    python research/stl2/taxes.py  # writes research/stl2/taxes.md

Tax (combined.py): each year's realized gains (Trend sales on average cost, Comeback lots on cost) and interest, net of
losses carried up to 4 years, taxed at Spain's savings scale (19% to 6,000, 21% to 50,000, 23% to 200,000, 27% to
300,000, 30% above; the 2025 scale for every year, in USD as if EUR), paid from cash on the first trading day of July of
the next year (short of cash: Trend sold first, then an extra deposit). Two IRRs: with the tax paid along the way and
the account still held at the end, and after selling everything at the end (the tax on every unrealized gain).
SPY with the same deposits is never sold, so it is taxed only at the end. Dividends sit in the adjusted prices, untaxed
(about 0.3 points a year on SPY's). Yahoo prices: Comeback's 2008-09 is flattered (README).
"""
import argparse, datetime as dt
import combined as cb
import stl_data as sd

D = dt.date


def variants(start):
    A = lambda **k: argparse.Namespace(**{**dict(start=start, initial=5000.0, monthly=600.0, reserve=1000.0, rate=3.0,
                                                trade=300.0, flat=(2.0, 100.0, 5000.0), cap=100.0, short='sell+add',
                                                trend=True, comeback=True, tax=True), **k})
    return [('No cap, 2% (300-5,000)', A()),
            ('No cap, 2% (300-1,000)', A(flat=(2.0, 100.0, 1000.0))),
            ('70% cap, 2% (300-5,000)', A(flat=(2.0, 70.0, 5000.0))),
            ('Trend alone', A(comeback=False)),
            ('No cap, 2% (300-5,000), before tax', A(tax=False))]


def row(name, acc, mk):
    r = cb.summarize(name, acc, mk)
    end = acc.end
    tax = acc.exit_tax(end) if acc.a.tax else 0.0
    r['exit_tax'] = tax
    r['irr_sold'] = cb.irr(acc.flows, r['value'] - tax, end) if acc.a.tax else r['irr']
    put = r['deposited']
    r['spy_sold'] = cb.irr(acc.flows, r['spy_value'] - cb.spanish_tax(max(0.0, r['spy_value'] - put)), end)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--starts', default='2007-01-01,2010-01-01,2015-01-01,2020-01-01')
    a = ap.parse_args()
    starts = [D.fromisoformat(s) for s in a.starts.split(',')]
    mk = cb.Market(min(starts))
    lines = ['# STL2 after Spanish tax', '',
             f'Made by `research/stl2/taxes.py` (Yahoo prices to {mk.days[-1]}). The rules and the tax are in the '
             'script\'s docstring. *Held*: tax paid each July on the year before, the account held at the end. '
             '*Sold*: after selling everything at the end and paying that tax too. In USD.', '']
    for start in starts:
        rows = []
        for name, args in variants(start):
            rows.append(row(name, cb.Account(mk, args).run(), mk))
            print(f"{start} {name}: {rows[-1]['irr']:.1%} / {rows[-1]['irr_sold']:.1%}", flush=True)
        r0 = rows[0]
        lines += [f'## From {start}', '',
                  sd.md_table(['Run', 'IRR held', 'IRR sold', 'Value held', 'Tax paid', 'Tax at the end', 'Put in (extra)',
                               'Largest fall', 'Buys'],
                              [[r['run'], cb.pct(r['irr']), cb.pct(r['irr_sold']), cb.money(r['value']),
                                cb.money(r.get('tax paid $', 0)), cb.money(r['exit_tax']),
                                f"{cb.money(r['deposited'])} ({cb.money(r.get('extra deposits $', 0))})", cb.pct(r['max_dd']),
                                int(r.get('comeback buys', 0))] for r in rows]
                              + [['SPY, same deposits (never sold)', cb.pct(r0['spy_irr']), cb.pct(r0['spy_sold']),
                                  cb.money(r0['spy_value']), '0', cb.money(cb.spanish_tax(max(0.0, r0['spy_value'] - r0['deposited']))),
                                  cb.money(r0['deposited']), cb.pct(r0['spy_dd']), '']]), '']
    (cb.HERE / 'taxes.md').write_text('\n'.join(lines), encoding='utf-8')


if __name__ == '__main__':
    main()
