"""Compare 1-buy-only Comeback rules: Option A (2 beatdowns in same bear, cap 1) vs. deep single drops (50%–70%, cap 1).

Evaluates exact 1-year, 2-year, and 3-year forward returns vs. putting the same amount into the index
(QQQ / SPY / ^GDAXI) on the exact same days (no idle cash, no tax).

Writes research-comeback/out/one-buy-test.md.
Usage: python3 research/research-comeback/one_buy_test.py
"""
from __future__ import annotations

import datetime as dt
import json
import statistics
from pathlib import Path

from comeback_engine import get_precomputed
from fetch_data import EURO_LARGE_CAPS
from run_study import (
    DATA_DIR,
    OUT_DIR,
    PERIODS_EARLY,
    PERIODS_MAIN,
    build_sp500_pools,
    md_table,
)
from strong_signals import (
    bench_forward_return,
    filter_trades_for_candidate,
    forward_return,
)

RULES = [
    ('Option A: 2 beatdowns same bear + Idx -15% (1 buy)', dict(dd=30, max_legs=4, min_leg=2, max_buys=1, mode='same_bear_no_sma200', reg='idx_dd15_90d')),
    ('Option A2: 2 beatdowns same bear + Idx <SMA200 (1 buy)', dict(dd=30, max_legs=4, min_leg=2, max_buys=1, mode='same_bear_no_sma200', reg='idx_below_sma200')),
    ('Option B-50: Single -50% + Idx -15% (1 buy)', dict(dd=50, max_legs=1, min_leg=1, max_buys=1, mode='standard', reg='idx_dd15_90d')),
    ('Option B-55: Single -55% + Idx -15% (1 buy)', dict(dd=55, max_legs=1, min_leg=1, max_buys=1, mode='standard', reg='idx_dd15_90d')),
    ('Option B-60: Single -60% + Idx -15% (1 buy)', dict(dd=60, max_legs=1, min_leg=1, max_buys=1, mode='standard', reg='idx_dd15_90d')),
    ('Option B-65: Single -65% + Idx -15% (1 buy)', dict(dd=65, max_legs=1, min_leg=1, max_buys=1, mode='standard', reg='idx_dd15_90d')),
    ('Option B-70: Single -70% + Idx -15% (1 buy)', dict(dd=70, max_legs=1, min_leg=1, max_buys=1, mode='standard', reg='idx_dd15_90d')),
    ('Ref: Single -60% unconstrained (1 buy)', dict(dd=60, max_legs=1, min_leg=1, max_buys=1, mode='standard', reg='all')),
    ('Ref: Single -70% unconstrained (1 buy)', dict(dd=70, max_legs=1, min_leg=1, max_buys=1, mode='standard', reg='all')),
]


def eval_horizons(
    pools: dict[str, list[str]],
    periods: list[tuple[str, dt.date, dt.date]],
    bench: str,
    cfg: dict,
    max_end: dt.date,
    n_years: int,
) -> dict:
    tw, by_yr = filter_trades_for_candidate(pools, periods, bench, cfg)
    buys_20 = sum(w for _, _, w in tw)
    max_yr_buys = max(by_yr.values()) if by_yr else 0.0
    max_yr = max(by_yr, key=by_yr.get) if by_yr else 0

    horizons = {}
    for h in (1, 2, 3):
        recs = []
        for _, t, _ in tw:
            r = forward_return(t.symbol, t.fill_date, t.fill_open, h, max_end)
            b = bench_forward_return(bench, t.fill_date, h, max_end)
            if r is not None and b is not None:
                recs.append((r, b, r - b))
        if not recs:
            horizons[h] = None
            continue
        mr = statistics.mean(x[0] for x in recs)
        mb = statistics.mean(x[1] for x in recs)
        med_r = statistics.median(x[0] for x in recs)
        med_ex = statistics.median(x[2] for x in recs)
        wr = sum(1 for x in recs if x[0] > 0) / len(recs)
        br = sum(1 for x in recs if x[2] > 0) / len(recs)
        ar = (1.0 + mr) ** (1.0 / h) - 1.0 if mr > -1.0 else -1.0
        ab = (1.0 + mb) ** (1.0 / h) - 1.0 if mb > -1.0 else -1.0
        p_star = (mr - mb) / (mr + 1.0) if mr > mb else 0.0
        mr_z10 = 0.90 * mr - 0.10
        horizons[h] = dict(
            n=len(recs), mr=mr, mb=mb, ex=mr - mb,
            med_r=med_r, med_ex=med_ex, wr=wr, br=br,
            ar=ar, ab=ab, ann_ex=ar - ab,
            p_star=p_star, ex_z10=mr_z10 - mb,
        )
    return dict(
        buys_20=buys_20,
        buys_yr=buys_20 / n_years,
        max_yr_buys=max_yr_buys,
        max_yr=max_yr,
        by_yr=by_yr,
        horizons=horizons,
    )


def fmt_dollar(r: float) -> str:
    return f'${1000 * (1 + r):,.0f}'


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    meta = json.loads((DATA_DIR / 'meta.json').read_text(encoding='utf-8'))
    _, nq_pools, sp_pools = build_sp500_pools(meta)
    max_end = dt.date(2026, 12, 4)

    euro_pools = {}
    for plbl, pstart, _ in PERIODS_MAIN:
        y, mo = divmod(pstart.month - 1 - 15, 12)
        warm = dt.date(pstart.year + y, mo + 1, 1)
        euro_pools[plbl] = sorted(
            s for s in EURO_LARGE_CAPS
            if (pre := get_precomputed(s)) is not None and pre.dates[0] <= warm + dt.timedelta(days=7) and pre.dates[-1] >= pstart
        )

    sections = [
        '# One-Buy-Only Comparison: Option A vs. Deep Single Drops (50%–70%) at 1, 2, and 3 Years',
        '',
        'Every rule buys **at most 1 time per stock**. Outside-funded (no idle cash counted, no tax). '
        'Compared against putting the **exact same amount into the index on the exact same days** and holding for 1, 2, or 3 years.',
    ]

    for uni_name, pools, periods, bench, n_yrs in [
        ('Nasdaq S&P 500 (2007–26, vs. QQQ)', nq_pools, PERIODS_MAIN, 'QQQ', 20),
        ('Non-Nasdaq S&P 500 (2007–26, vs. SPY)', sp_pools, PERIODS_MAIN, 'SPY', 20),
        ('Eurozone Blue Chips (2007–26, vs. ^GDAXI TR)', euro_pools, PERIODS_MAIN, '^GDAXI', 20),
        ('Dot-Com Bust & Recovery: Nasdaq (2000–06, vs. QQQ)', nq_pools, PERIODS_EARLY, 'QQQ', 7),
    ]:
        rows = []
        for rname, cfg in RULES:
            res = eval_horizons(pools, periods, bench, cfg, max_end, n_yrs)
            h1, h2, h3 = res['horizons'][1], res['horizons'][2], res['horizons'][3]
            def cell(h, yrs):
                if h is None:
                    return '–'
                return f"{fmt_dollar(h['mr'])} vs {fmt_dollar(h['mb'])} ({h['ann_ex']*100:+.1f} pts/yr, n={h['n']})"
            p3 = f"{h3['p_star']*100:.0f}%" if h3 else '–'
            w3 = f"{h3['wr']*100:.0f}% / {h3['br']*100:.0f}%" if h3 else '–'
            rows.append([
                rname,
                f"{res['buys_20']:.1f} ({res['buys_yr']:.1f}/yr)",
                f"{res['max_yr_buys']:.1f} ({res['max_yr']})" if res['max_yr'] else '0',
                cell(h1, 1),
                cell(h2, 2),
                cell(h3, 3),
                w3,
                p3,
            ])
        tbl = md_table(
            ['Rule', '20-stock buys', 'Peak yr', '1 year ($1k vs idx)', '2 years ($1k vs idx)', '3 years ($1k vs idx)', '3y Win / Beat idx', '3y p*'],
            rows,
        )
        print(f'\n=== {uni_name} ===\n' + tbl, flush=True)
        sections.append(f'## {uni_name}\n\n' + tbl)

    # Year-by-year pace on 20-stock Nasdaq list for Option A vs B-55, B-60, B-65, B-70
    picks = [
        ('Opt A (-15%)', RULES[0][1]),
        ('Opt B-50', RULES[2][1]),
        ('Opt B-55', RULES[3][1]),
        ('Opt B-60', RULES[4][1]),
        ('Opt B-65', RULES[5][1]),
        ('Opt B-70', RULES[6][1]),
    ]
    yr_data = {lbl: eval_horizons(nq_pools, PERIODS_MAIN, 'QQQ', cfg, max_end, 20) for lbl, cfg in picks}
    yr_rows = []
    for yr in range(2007, 2027):
        row = [str(yr)]
        for lbl, _ in picks:
            v = yr_data[lbl]['by_yr'].get(yr, 0.0)
            row.append(f'{v:.1f}' if v >= 0.05 else '·')
        yr_rows.append(row)
    yr_rows.append(['**Total (20y)**'] + [f"**{yr_data[lbl]['buys_20']:.1f}**" for lbl, _ in picks])
    yr_rows.append(['**Peak yr ($500/buy)**'] + [f"**${yr_data[lbl]['max_yr_buys']*500:,.0f}**" for lbl, _ in picks])
    ytbl = md_table(['Year'] + [lbl for lbl, _ in picks], yr_rows)
    print('\n=== 20-Stock Nasdaq Pace by Year ===\n' + ytbl)
    sections.append('## Signal pace by year on a 20-stock Nasdaq watchlist (2007–26)\n\n' + ytbl)

    out_path = OUT_DIR / 'one-buy-test.md'
    out_path.write_text('\n\n'.join(sections) + '\n', encoding='utf-8')
    print(f'\nWrote {out_path}')


if __name__ == '__main__':
    main()
