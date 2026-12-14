"""Compare the 3-rule simple Comeback v2 spec against adding (up day + chase cap), adding (vol >= 1.2x), and both.

Evaluates on complete annual-refreshed Nasdaq S&P 500 (vs. QQQ) and non-Nasdaq S&P 500 (vs. SPY),
at -60% and -65%, over 1y / 2y / 3y annualized IRR and the 4y / 6y / 20y Leaders-spec windows.

Writes research-comeback/out/simple-variants.md.
Usage: python3 research/research-comeback/simple_variants.py
"""
from __future__ import annotations

import datetime as dt
import statistics
from collections import defaultdict

from comeback_engine import (
    Trade,
    eval_benchmark_same_days,
    eval_trades_unconstrained,
    get_index_regime,
)
from qqq_pool_test import END_DATE, PER_TRADE, PERIODS_4Y, PERIODS_6Y, load_annual_pools
from run_study import OUT_DIR, md_table, pct, pts
from simplify_test import generate_ablation_trades
from strong_signals import bench_forward_return, forward_return

VARIANTS = [
    ('Simple (3 rules)', dict(use_sma200=False, candidate_days=0, use_turn=True, use_volume=False, use_up_day=False, use_chase_cap=False, reg_code='idx_dd15_90d')),
    ('+ Up day & ≤22% chase cap', dict(use_sma200=False, candidate_days=0, use_turn=True, use_volume=False, use_up_day=True, use_chase_cap=True, reg_code='idx_dd15_90d')),
    ('+ Vol ≥ 1.2×', dict(use_sma200=False, candidate_days=0, use_turn=True, use_volume=True, use_up_day=False, use_chase_cap=False, reg_code='idx_dd15_90d')),
    ('+ Up day, ≤22% cap & Vol ≥ 1.2×', dict(use_sma200=False, candidate_days=0, use_turn=True, use_volume=True, use_up_day=True, use_chase_cap=True, reg_code='idx_dd15_90d')),
]


def run_periods_simple(annual_pools: dict[int, list[str]], periods, bench: str, dd_pct: float, kw: dict) -> dict:
    reg = get_index_regime(bench)
    s_irrs, b_irrs = [], []
    ahead, valid, tot = 0, 0, 0
    for lbl, start, end in periods:
        yrs = set(range(start.year, end.year + 1))
        trades: list[Trade] = []
        for sym in annual_pools[start.year]:
            ts = generate_ablation_trades(sym, yrs, reg, dd_pct=dd_pct, repeat_cooldown_days=99999, **kw)
            ts = [t for t in ts if start <= t.signal_date <= end and t.fill_date <= end]
            if ts:
                trades.append(ts[0])
        tot += len(trades)
        sr = eval_trades_unconstrained(trades, end, PER_TRADE)
        br = eval_benchmark_same_days([(t.fill_date, PER_TRADE) for t in trades], end, bench)
        if sr['irr'] is not None and br['irr'] is not None:
            s_irrs.append(sr['irr'])
            b_irrs.append(br['irr'])
            valid += 1
            if sr['irr'] > br['irr']:
                ahead += 1
    return dict(
        n=tot,
        s_irr=statistics.mean(s_irrs) if s_irrs else None,
        b_irr=statistics.mean(b_irrs) if b_irrs else None,
        ahead=f'{ahead}/{valid}',
    )


def eval_variant(annual_pools: dict[int, list[str]], bench: str, dd_pct: float, kw: dict) -> dict:
    reg = get_index_regime(bench)
    sym_years: dict[str, set[int]] = defaultdict(set)
    for yr in range(2007, 2027):
        for s in annual_pools.get(yr, ()):
            sym_years[s].add(yr)

    trades: list[Trade] = []
    by_yr: dict[int, int] = defaultdict(int)
    for sym, yrs in sorted(sym_years.items()):
        ts = generate_ablation_trades(sym, yrs, reg, dd_pct=dd_pct, repeat_cooldown_days=365, **kw)
        trades.extend(ts)
        for t in ts:
            by_yr[t.fill_date.year] += 1

    sr20 = eval_trades_unconstrained(trades, END_DATE, PER_TRADE)
    br20 = eval_benchmark_same_days([(t.fill_date, PER_TRADE) for t in trades], END_DATE, bench)

    horizons = {}
    for h in (1, 2, 3):
        recs = []
        for t in trades:
            r = forward_return(t.symbol, t.fill_date, t.fill_open, h, END_DATE)
            b = bench_forward_return(bench, t.fill_date, h, END_DATE)
            if r is not None and b is not None:
                recs.append((r, b, r - b))
        mr = statistics.mean(x[0] for x in recs)
        mb = statistics.mean(x[1] for x in recs)
        ar = (1.0 + mr) ** (1.0 / h) - 1.0
        ab = (1.0 + mb) ** (1.0 / h) - 1.0
        wr = sum(1 for x in recs if x[0] > 0) / len(recs)
        beat = sum(1 for x in recs if x[2] > 0) / len(recs)
        p_star = (mr - mb) / (mr + 1.0) if mr > mb else 0.0
        horizons[h] = dict(n=len(recs), mr=mr, mb=mb, ar=ar, ab=ab, edge=ar - ab, wr=wr, beat=beat, p_star=p_star)

    pk_yr = max(by_yr, key=by_yr.get) if by_yr else 0
    return dict(
        n=len(trades),
        by_yr=dict(by_yr),
        pk=(by_yr.get(pk_yr, 0), pk_yr),
        h=horizons,
        irr20=sr20['irr'],
        b20=br20['irr'],
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    nq_by_yr, sp_by_yr = load_annual_pools()

    sections = ['# Simple 3-Rule Comeback v2 vs. Optional Filters']

    for uni_name, pools, bench in [
        ('Nasdaq S&P 500 (vs. QQQ)', nq_by_yr, 'QQQ'),
        ('Non-Nasdaq S&P 500 — Out of Sample (vs. SPY)', sp_by_yr, 'SPY'),
    ]:
        for dd_pct in (60.0, 65.0):
            rows_h = []
            rows_w = []
            for vname, kw in VARIANTS:
                res = eval_variant(pools, bench, dd_pct, kw)
                h1, h2, h3 = res['h'][1], res['h'][2], res['h'][3]
                rows_h.append([
                    vname,
                    f"{res['n']} ({res['n']/20:.1f}/yr)",
                    f"{res['pk'][0]} ({res['pk'][1]})",
                    f"{h1['ar']*100:.1f}% vs {h1['ab']*100:.1f}% ({h1['edge']*100:+.1f})",
                    f"{h2['ar']*100:.1f}% vs {h2['ab']*100:.1f}% ({h2['edge']*100:+.1f})",
                    f"{h3['ar']*100:.1f}% vs {h3['ab']*100:.1f}% ({h3['edge']*100:+.1f})",
                    f"{h2['wr']*100:.0f}% / {h2['beat']*100:.0f}%",
                    f"{h2['p_star']*100:.0f}%",
                ])
                if bench == 'QQQ':
                    r4 = run_periods_simple(pools, PERIODS_4Y, bench, dd_pct, kw)
                    r6 = run_periods_simple(pools, PERIODS_6Y, bench, dd_pct, kw)
                    rows_w.append([
                        vname,
                        f"{r4['n']} | {pct(r4['s_irr'])} vs {pct(r4['b_irr'])} ({pts(r4['s_irr'], r4['b_irr'])}, {r4['ahead']})",
                        f"{r6['n']} | {pct(r6['s_irr'])} vs {pct(r6['b_irr'])} ({pts(r6['s_irr'], r6['b_irr'])}, {r6['ahead']})",
                        f"{res['n']} | {pct(res['irr20'])} vs {pct(res['b20'])} ({pts(res['irr20'], res['b20'])})",
                    ])
            th = md_table(
                [f'Variant (−{int(dd_pct)}%)', '20y buys', 'Peak yr', '1y IRR vs idx', '2y IRR/yr vs idx', '3y IRR/yr vs idx', '2y Win/Beat', '2y p*'],
                rows_h,
            )
            title = f'{uni_name} — −{int(dd_pct)}%'
            print(f'\n=== {title} ===\n' + th, flush=True)
            sections.append(f'## {title}\n\n' + th)
            if bench == 'QQQ':
                tw = md_table(['Variant (hold to window end)', 'Five 4y (2007–26)', 'Five 6y (2005–26)', 'Continuous 20y (2007–26)'], rows_w)
                print(tw, flush=True)
                sections.append(tw)

    # Also print yearly calendar for Simple -60% and Simple -65% on Nasdaq
    s60 = eval_variant(nq_by_yr, 'QQQ', 60.0, VARIANTS[0][1])
    s65 = eval_variant(nq_by_yr, 'QQQ', 65.0, VARIANTS[0][1])
    yrows = [[str(y), str(s60['by_yr'].get(y, 0)) if s60['by_yr'].get(y, 0) else '·', str(s65['by_yr'].get(y, 0)) if s65['by_yr'].get(y, 0) else '·'] for y in range(2007, 2027)]
    yrows.append(['**Total (20y)**', f"**{s60['n']}**", f"**{s65['n']}**"])
    yt = md_table(['Year', 'Simple −60%', 'Simple −65%'], yrows)
    print('\n=== Simple 3-Rule Annual Buys (Complete Nasdaq Pool) ===\n' + yt, flush=True)
    sections.append('## Annual buys on the complete Nasdaq pool (Simple 3-rule)\n\n' + yt)

    out_path = OUT_DIR / 'simple-variants.md'
    out_path.write_text('\n\n'.join(sections) + '\n', encoding='utf-8')
    print(f'\nWrote {out_path}')


if __name__ == '__main__':
    main()
