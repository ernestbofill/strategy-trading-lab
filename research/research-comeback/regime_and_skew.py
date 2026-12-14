"""Clean regime analysis (excluding <60d year-end trades that distort annualized XIRR) and mean vs. median skew check.

Writes research-comeback/out/regime-and-skew.md.
Usage: python3 research/research-comeback/regime_and_skew.py
"""
from __future__ import annotations

import datetime as dt
import json
import statistics
from pathlib import Path

from comeback_engine import (
    eval_benchmark_same_days,
    eval_trades_unconstrained,
    last_close_on_or_before,
    shares_for,
)
from run_study import (
    DATA_DIR,
    OUT_DIR,
    PERIODS_MAIN,
    build_sp500_pools,
    eval_variant_on_draws,
    load_published_draws,
    md_table,
    pct,
    pts,
    run_variant_on_symbols,
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    meta = json.loads((DATA_DIR / 'meta.json').read_text(encoding='utf-8'))
    nq_draws = load_published_draws('comeback-nasdaq-draws-repeat-cap4.md')
    sp_draws = load_published_draws('comeback-sp500x-draws-repeat-cap4.md')
    _, nq_pools, sp_pools = build_sp500_pools(meta)

    sections: list[str] = ['# Clean Regime Analysis & Outlier-Skew Diagnostics']

    # 1. Clean Exp 4 (excluding trades < 60 calendar days before period end)
    regimes = [
        ('Unconstrained', 'all'),
        ('Index < SMA 200 (signal day)', 'idx_below_sma200'),
        ('Index < SMA 200 (within 90d)', 'idx_below_sma200_90d'),
        ('Index down >= 15% (within 90d)', 'idx_dd15_90d'),
        ('Index down >= 20% (within 90d)', 'idx_dd20_90d'),
        ('Idiosyncratic ONLY (bull market)', 'idiosyncratic_only'),
    ]
    strats = [
        ('Spec (DD 30%, legs 1–4)', dict(drawdown_pct=30, max_legs=4, min_leg=1, mode='standard')),
        ('Def A (skip leg 1, legs 2–4)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='standard')),
        ('Def B (same bear <SMA200)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='same_bear_no_sma200')),
        ('Single DD 45% (cap 4)', dict(drawdown_pct=45, max_legs=4, min_leg=1, mode='standard')),
        ('Single DD 50% (cap 1)', dict(drawdown_pct=50, max_legs=1, min_leg=1, mode='standard')),
    ]
    rows = []
    for sname, skw in strats:
        for rname, rcode in regimes:
            out_u = {}
            for uname, pools, bench in [('NQ', nq_pools, 'QQQ'), ('SPx', sp_pools, 'SPY')]:
                s_irrs, b_irrs, n_tot, p_used = [], [], 0, 0
                all_rets = []
                for lbl, start, end in PERIODS_MAIN:
                    ts, _, _ = run_variant_on_symbols(pools[lbl], start, end, bench, regime_filter=rcode, **skw)
                    ts = [t for t in ts if (end - t.fill_date).days >= 60]
                    n_tot += len(ts)
                    if ts:
                        p_used += 1
                        sr = eval_trades_unconstrained(ts, end, 200.0)
                        br = eval_benchmark_same_days([(t.fill_date, 200.0) for t in ts], end, bench)
                        if sr['irr'] is not None:
                            s_irrs.append(sr['irr'])
                        if br['irr'] is not None:
                            b_irrs.append(br['irr'])
                        for t in ts:
                            lc = last_close_on_or_before(t.symbol, end)
                            if lc:
                                all_rets.append(shares_for(200.0, t.fill_open) * lc[1] / 200.0 - 1.0)
                sa = statistics.mean(s_irrs) if s_irrs else None
                ba = statistics.mean(b_irrs) if b_irrs else None
                wr = sum(1 for x in all_rets if x > 0) / len(all_rets) if all_rets else None
                out_u[uname] = (n_tot, p_used, sa, ba, wr)
            nq, sp = out_u['NQ'], out_u['SPx']
            rows.append([
                sname, rname,
                f'{nq[0]} ({nq[1]}p)', pct(nq[2]), pct(nq[3]), pts(nq[2], nq[3]), pct(nq[4]),
                f'{sp[0]} ({sp[1]}p)', pct(sp[2]), pct(sp[3]), pts(sp[2], sp[3]), pct(sp[4]),
            ])
    sections.append(
        '## 1. Systemic vs. idiosyncratic (excluding trades <60 days before period end)\n\n'
        'Removes the December 26–28, 2018 single-trade XIRR artifact where a 3–4 day return annualized to −72%/−90% vs +64%/+118%.\n\n'
        + md_table(['Strategy', 'Regime', 'NQ n (per)', 'NQ IRR', 'QQQ SD', 'NQ edge', 'NQ win', 'SPx n (per)', 'SPx IRR', 'SPY SD', 'SPx edge', 'SPx win'], rows)
    )

    # 2. Mean vs. Median draw IRR across 25 draws
    c_rows = []
    for vname, kw in [
        ('Spec: DD 30% cap 4', dict(drawdown_pct=30, max_legs=4, min_leg=1, mode='standard')),
        ('Def A: skip leg 1 (legs 2–4)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='standard')),
        ('Def B: same bear (<SMA200)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='same_bear_no_sma200')),
        ('Def C: same DD (<52wH)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='same_bear_no_high')),
        ('Single DD 45% cap 4', dict(drawdown_pct=45, max_legs=4, min_leg=1, mode='standard')),
        ('Single DD 50% cap 4', dict(drawdown_pct=50, max_legs=4, min_leg=1, mode='standard')),
        ('Single DD 50% cap 1', dict(drawdown_pct=50, max_legs=1, min_leg=1, mode='standard')),
    ]:
        rnq = eval_variant_on_draws(nq_draws, PERIODS_MAIN, 'QQQ', **kw)
        rsp = eval_variant_on_draws(sp_draws, PERIODS_MAIN, 'SPY', **kw)
        nq_i = [d['strat']['irr'] for lbl in rnq['per_period_raw'] for d in rnq['per_period_raw'][lbl] if d['strat']['irr'] is not None]
        nq_b = [d['bench_sd']['irr'] for lbl in rnq['per_period_raw'] for d in rnq['per_period_raw'][lbl] if d['bench_sd']['irr'] is not None]
        sp_i = [d['strat']['irr'] for lbl in rsp['per_period_raw'] for d in rsp['per_period_raw'][lbl] if d['strat']['irr'] is not None]
        sp_b = [d['bench_sd']['irr'] for lbl in rsp['per_period_raw'] for d in rsp['per_period_raw'][lbl] if d['bench_sd']['irr'] is not None]
        nq_med_diff = statistics.median(a - b for a, b in zip(nq_i, nq_b))
        sp_med_diff = statistics.median(a - b for a, b in zip(sp_i, sp_b))
        c_rows.append([
            vname,
            pct(statistics.mean(nq_i)), pct(statistics.median(nq_i)), f'{nq_med_diff * 100:+.1f}',
            pct(statistics.mean(sp_i)), pct(statistics.median(sp_i)), f'{sp_med_diff * 100:+.1f}',
        ])
    sections.append(
        '## 2. Mean vs. median IRR across the 25 random draws (right-tail skew check)\n\n'
        + md_table(['Variant', 'NQ Mean IRR', 'NQ Median IRR', 'NQ Med edge', 'SPx Mean IRR', 'SPx Median IRR', 'SPx Med edge'], c_rows)
    )

    # 3. Right-tail trade concentration examples: NQ 2023-26 Def B & SPx 2003-06 Def B
    ts_23, _, _ = run_variant_on_symbols(nq_pools['2023–26'], dt.date(2023, 1, 1), dt.date(2026, 12, 4), 'QQQ', drawdown_pct=30, max_legs=4, min_leg=2, mode='same_bear_no_sma200')
    scored_23 = sorted(
        ((shares_for(200.0, t.fill_open) * last_close_on_or_before(t.symbol, dt.date(2026, 12, 4))[1] / 200.0 - 1.0, t) for t in ts_23),
        key=lambda x: x[0],
        reverse=True,
    )
    rows_23 = [[t.symbol, t.fill_date.isoformat(), f'{t.max_dd_before_signal:.1f}%', pct(r, signed=True)] for r, t in scored_23[:8] + scored_23[-5:]]
    sections.append(
        f"## 3. Right-tail concentration in `Def B` (Nasdaq 2023–26, {len(scored_23)} trades: median {pct(statistics.median(r for r, _ in scored_23))} vs. mean {pct(statistics.mean(r for r, _ in scored_23))})\n\n"
        + md_table(['Stock', 'Fill date', 'Max 52w DD', 'Return to 2026-12-04'], rows_23)
    )

    out_path = OUT_DIR / 'regime-and-skew.md'
    out_path.write_text('\n\n'.join(sections) + '\n', encoding='utf-8')
    print(f'Wrote {out_path}')


if __name__ == '__main__':
    main()
