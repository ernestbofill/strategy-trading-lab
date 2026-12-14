"""18-month hybrid exit-condition study for Comeback v2.

Tests the exact same hybrid ideas as hybrid_exits_test.py, but moving the decision checkpoint
from Year 1 (365 days) to 18 months (548 days):
  Group 1 — Cut losers at 18m, hold winners:
    - Sell at 18m if losing (<= 0%), else hold to 24m / 30m / 36m / forever
    - Sell at 18m if lagging index (< QQQ or < SPY), else hold to 24m / 36m / forever
    - Sell at 18m if losing (<= 0%), winners ride until close <= SMA 252 (uncapped / max 3y)
  Group 2 — Sell at 18m unless above 1-year SMA (SMA 252, plus SMA 200 reference):
    - From 18m onward, sell on first close <= SMA 252 (uncapped, max 2y, max 3y)
    - Same with -3% buffer (close <= 0.97 * SMA 252, uncapped & max 3y)
    - Check once at 18m: sell if close <= SMA 252, else hold to fixed 24m / 36m
    - Reference with SMA 200 (from 18m onward: uncapped, max 2y, max 3y)

Also prints an 18-month split diagnostic (what 18m winners vs losers and above- vs below-SMA252
trades earn from 18m->24m and 18m->36m vs the index).

Evaluated on both:
  - Complete annual-refreshed Nasdaq S&P 500 pool (57 buys, 2007–26, vs QQQ)
  - Out-of-sample complete non-Nasdaq S&P 500 pool (172 buys, 2007–26, vs SPY)

Writes research-comeback/out/hybrid-exits-18m-test.md.
Usage: python3 research/research-comeback/hybrid_exits_18m_test.py
"""
from __future__ import annotations

import bisect
import datetime as dt
import statistics

from comeback_engine import get_precomputed, shares_for, xirr
from exits_test import (
    COSTS,
    SELL_FACTOR,
    bench_price_on,
    get_sma,
    get_v2_entries,
    pct,
    pts,
)
from qqq_pool_test import END_DATE, PER_TRADE, load_annual_pools
from run_study import OUT_DIR, md_table

M18_DAYS = 548


def simulate_hybrid_18m(
    sym: str,
    fill_i: int,
    fill_date: dt.date,
    fill_open: float,
    bench: str,
    kind: str,
    param=None,
) -> tuple[dt.date, float, bool]:
    """Return (exit_date, exit_value_per_200, was_sold) for one entry."""
    pre = get_precomputed(sym)
    assert pre is not None
    end_idx = bisect.bisect_right(pre.dates, END_DATE) - 1
    shares = shares_for(PER_TRADE, fill_open)

    if kind == 'hold':
        return pre.dates[end_idx], shares * pre.close[end_idx], False

    sma252 = get_sma(sym, 252) if 'sma252' in kind else None
    sma200 = pre.sma200 if 'sma200' in kind else None
    _, b_fill_px = bench_price_on(bench, fill_date)

    checked = False
    keep_until_days: int | None = None

    for j in range(fill_i, end_idx):
        d = pre.dates[j]
        c = pre.close[j]
        held_cal_days = (d - fill_date).days
        trigger = False

        if kind == 'time_days':
            if held_cal_days >= param:
                trigger = True

        elif kind == 'cut_losers_18m':
            if not checked and held_cal_days >= M18_DAYS:
                checked = True
                if shares * c <= PER_TRADE:
                    trigger = True
                else:
                    keep_until_days = param
            elif checked and keep_until_days is not None and held_cal_days >= keep_until_days:
                trigger = True

        elif kind == 'cut_laggards_18m':
            if not checked and held_cal_days >= M18_DAYS:
                checked = True
                _, b_now_px = bench_price_on(bench, d)
                stk_ret = (shares * c) / PER_TRADE - 1.0
                b_ret = (b_now_px / b_fill_px) * (1.0 - COSTS) - 1.0
                if stk_ret < b_ret:
                    trigger = True
                else:
                    keep_until_days = param
            elif checked and keep_until_days is not None and held_cal_days >= keep_until_days:
                trigger = True

        elif kind == 'sma252_after18m':
            max_days, mult = param
            if max_days is not None and held_cal_days >= max_days:
                trigger = True
            elif held_cal_days >= M18_DAYS:
                s = sma252[j]
                if s is not None and c <= s * mult:
                    trigger = True

        elif kind == 'sma252_check18m_only':
            if not checked and held_cal_days >= M18_DAYS:
                checked = True
                s = sma252[j]
                if s is not None and c <= s:
                    trigger = True
                else:
                    keep_until_days = param
            elif checked and keep_until_days is not None and held_cal_days >= keep_until_days:
                trigger = True

        elif kind == 'sma200_after18m':
            max_days, mult = param
            if max_days is not None and held_cal_days >= max_days:
                trigger = True
            elif held_cal_days >= M18_DAYS:
                s = sma200[j]
                if s is not None and c <= s * mult:
                    trigger = True

        elif kind == 'losers18m_winners_sma252':
            max_days = param
            if not checked and held_cal_days >= M18_DAYS:
                checked = True
                if shares * c <= PER_TRADE:
                    trigger = True
            elif checked:
                if max_days is not None and held_cal_days >= max_days:
                    trigger = True
                else:
                    s = sma252[j]
                    if s is not None and c <= s:
                        trigger = True

        if trigger:
            sell_bar = pre.bars[j + 1]
            proceeds = shares * sell_bar.open * SELL_FACTOR
            return sell_bar.date, proceeds, True

    return pre.dates[end_idx], shares * pre.close[end_idx], False


HYBRID_18M_RULES = [
    # Baselines
    ('Baseline: 12 months', 'time_days', 365),
    ('Baseline: 18 months (spec default)', 'time_days', 548),
    ('Baseline: 24 months', 'time_days', 730),
    ('Baseline: 36 months', 'time_days', 1095),
    ('Baseline: Hold forever', 'hold', None),
    # Group 1: Cut losers at 18m, keep winners
    ('Sell losers (≤0%) at 18m, winners → 24m', 'cut_losers_18m', 730),
    ('Sell losers (≤0%) at 18m, winners → 30m', 'cut_losers_18m', 912),
    ('Sell losers (≤0%) at 18m, winners → 36m', 'cut_losers_18m', 1095),
    ('Sell losers (≤0%) at 18m, winners → forever', 'cut_losers_18m', None),
    ('Sell < index at 18m, winners → 24m', 'cut_laggards_18m', 730),
    ('Sell < index at 18m, winners → 36m', 'cut_laggards_18m', 1095),
    ('Sell < index at 18m, winners → forever', 'cut_laggards_18m', None),
    ('Sell losers at 18m, winners ≤ SMA 252', 'losers18m_winners_sma252', None),
    ('Sell losers at 18m, winners ≤ SMA 252 (max 3y)', 'losers18m_winners_sma252', 1095),
    # Group 2: Sell at 18m unless above 1-year SMA (SMA 252)
    ('≥ 18m & close ≤ SMA 252 (uncapped)', 'sma252_after18m', (None, 1.0)),
    ('≥ 18m & close ≤ SMA 252 (max 2y)', 'sma252_after18m', (730, 1.0)),
    ('≥ 18m & close ≤ SMA 252 (max 3y)', 'sma252_after18m', (1095, 1.0)),
    ('≥ 18m & close ≤ SMA 252 −3% (uncapped)', 'sma252_after18m', (None, 0.97)),
    ('≥ 18m & close ≤ SMA 252 −3% (max 3y)', 'sma252_after18m', (1095, 0.97)),
    ('Check once at 18m: ≤ SMA 252 sell, else → 24m', 'sma252_check18m_only', 730),
    ('Check once at 18m: ≤ SMA 252 sell, else → 36m', 'sma252_check18m_only', 1095),
    # Reference: SMA 200
    ('≥ 18m & close ≤ SMA 200 (uncapped)', 'sma200_after18m', (None, 1.0)),
    ('≥ 18m & close ≤ SMA 200 (max 2y)', 'sma200_after18m', (730, 1.0)),
    ('≥ 18m & close ≤ SMA 200 (max 3y)', 'sma200_after18m', (1095, 1.0)),
]


def eval_rule(entries, bench: str, kind: str, param) -> dict:
    pre_b = get_precomputed(bench)
    assert pre_b is not None
    b_end_i = bisect.bisect_right(pre_b.dates, END_DATE) - 1
    b_end_date, b_end_px = pre_b.dates[b_end_i], pre_b.close[b_end_i]

    strat_flows = []
    bench_matched_flows = []
    rot_flows = []
    rot_tax_flows = []

    hold_months = []
    rets = []
    b_rets = []
    sold_at_18m = 0
    tot_profit = 0.0
    rot_end_val = 0.0
    rot_tax_end_val = 0.0
    b_hold_end_val = 0.0
    rot_vals = []

    for sym, fill_i, _, fill_date, fill_open in entries:
        exit_date, exit_val, was_sold = simulate_hybrid_18m(
            sym, fill_i, fill_date, fill_open, bench, kind, param
        )
        hm = (exit_date - fill_date).days / 30.4375
        hold_months.append(hm)
        if was_sold and (exit_date - fill_date).days <= M18_DAYS + 15:
            sold_at_18m += 1

        strat_flows.append((fill_date, -PER_TRADE))
        strat_flows.append((exit_date, exit_val))
        tot_profit += exit_val - PER_TRADE
        rets.append(exit_val / PER_TRADE - 1.0)

        bd0, bp0 = bench_price_on(bench, fill_date)
        bd1, bp1 = bench_price_on(bench, exit_date)
        b_sh = PER_TRADE * (1.0 - COSTS) / bp0
        b_val = b_sh * bp1 * (SELL_FACTOR if was_sold else 1.0)
        bench_matched_flows.append((bd0, -PER_TRADE))
        bench_matched_flows.append((bd1, b_val))
        b_rets.append(b_val / PER_TRADE - 1.0)

        b_hold_end_val += b_sh * b_end_px

        rot_flows.append((fill_date, -PER_TRADE))
        rot_tax_flows.append((fill_date, -PER_TRADE))
        if was_sold:
            rot_val = (exit_val * (1.0 - COSTS) / bp1) * b_end_px
            rot_end_val += rot_val
            gain = max(0.0, exit_val - PER_TRADE)
            net_after_tax = exit_val - 0.20 * gain
            rot_tax_end_val += (net_after_tax * (1.0 - COSTS) / bp1) * b_end_px
        else:
            rot_val = exit_val
            rot_end_val += exit_val
            rot_tax_end_val += exit_val
        rot_vals.append(rot_val)

    rot_flows.append((b_end_date, rot_end_val))
    rot_tax_flows.append((b_end_date, rot_tax_end_val))
    b_hold_flows = [
        (bench_price_on(bench, fd)[0], -PER_TRADE) for _, _, _, fd, _ in entries
    ] + [(b_end_date, b_hold_end_val)]

    top3_share = sum(sorted(rot_vals, reverse=True)[:3]) / rot_end_val if rot_end_val > 0 else 0.0

    return dict(
        n=len(entries),
        sold_at_18m=sold_at_18m,
        avg_mo=statistics.mean(hold_months),
        med_mo=statistics.median(hold_months),
        mean_ret=statistics.mean(rets),
        med_ret=statistics.median(rets),
        win=sum(1 for r in rets if r > 0) / len(rets),
        beat=sum(1 for r, b in zip(rets, b_rets) if r > b) / len(rets),
        irr=xirr(strat_flows),
        b_irr=xirr(bench_matched_flows),
        profit=tot_profit,
        rot_irr=xirr(rot_flows),
        rot_tax_irr=xirr(rot_tax_flows),
        rot_end=rot_end_val,
        b_hold_irr=xirr(b_hold_flows),
        b_hold_end=b_hold_end_val,
        top3_share=top3_share,
    )


def m18_split_diagnostics(entries, bench: str) -> str:
    """Split trades at 18m and measure subsequent returns from 18m->24m and 18m->36m vs bench."""
    rows_data: dict[str, list[tuple[float, float, float, float]]] = {
        '18m Winners (> 0%)': [],
        '18m Losers (≤ 0%)': [],
        '18m Beating index': [],
        '18m Lagging index': [],
        '18m Above SMA 252': [],
        '18m Below SMA 252': [],
        '18m Above SMA 200': [],
        '18m Below SMA 200': [],
    }

    for sym, fill_i, _, fill_date, fill_open in entries:
        pre = get_precomputed(sym)
        assert pre is not None
        end_idx = bisect.bisect_right(pre.dates, END_DATE) - 1
        shares = shares_for(PER_TRADE, fill_open)
        sma252 = get_sma(sym, 252)

        def idx_at_cal(days: int) -> int | None:
            target = fill_date + dt.timedelta(days=days)
            i = bisect.bisect_left(pre.dates, target, fill_i, end_idx + 1)
            return i if i <= end_idx else None

        i18 = idx_at_cal(M18_DAYS)
        i24 = idx_at_cal(730)
        i36 = idx_at_cal(1095)
        if i18 is None or i24 is None or i36 is None:
            continue

        d18, c18 = pre.dates[i18], pre.close[i18]
        d24, c24 = pre.dates[i24], pre.close[i24]
        d36, c36 = pre.dates[i36], pre.close[i36]

        _, b0 = bench_price_on(bench, fill_date)
        _, b18 = bench_price_on(bench, d18)
        _, b24 = bench_price_on(bench, d24)
        _, b36 = bench_price_on(bench, d36)

        r18 = (shares * c18) / PER_TRADE - 1.0
        b_r18 = (b18 / b0) * (1.0 - COSTS) - 1.0

        tup = (c24 / c18 - 1.0, b24 / b18 - 1.0, c36 / c18 - 1.0, b36 / b18 - 1.0)
        rows_data['18m Winners (> 0%)' if r18 > 0 else '18m Losers (≤ 0%)'].append(tup)
        rows_data['18m Beating index' if r18 >= b_r18 else '18m Lagging index'].append(tup)
        s252 = sma252[i18]
        if s252 is not None:
            rows_data['18m Above SMA 252' if c18 > s252 else '18m Below SMA 252'].append(tup)
        s200 = pre.sma200[i18]
        if s200 is not None:
            rows_data['18m Above SMA 200' if c18 > s200 else '18m Below SMA 200'].append(tup)

    rows = []
    for label, items in rows_data.items():
        if not items:
            continue
        s1 = [x[0] for x in items]
        b1 = [x[1] for x in items]
        s2 = [x[2] for x in items]
        b2 = [x[3] for x in items]
        beat1 = sum(1 for s, b in zip(s1, b1) if s > b) / len(items)
        beat2 = sum(1 for s, b in zip(s2, b2) if s > b) / len(items)
        rows.append([
            label,
            str(len(items)),
            f"{pct(statistics.mean(s1), True)} (med {pct(statistics.median(s1), True)})",
            f"{pct(statistics.mean(b1), True)}",
            f"{beat1*100:.0f}%",
            f"{pct(statistics.mean(s2), True)} (med {pct(statistics.median(s2), True)})",
            f"{pct(statistics.mean(b2), True)}",
            f"{beat2*100:.0f}%",
        ])

    return md_table(
        [
            '18m bucket (trades with full 3y history)',
            'n',
            '18m→24m stock avg (med)',
            f'18m→24m {bench}',
            'Beat idx (18–24m)',
            '18m→36m stock avg (med)',
            f'18m→36m {bench}',
            'Beat idx (18–36m)',
        ],
        rows,
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    nq_by_yr, sp_by_yr = load_annual_pools()

    sections = [
        '# Comeback v2 Hybrid Exits Study (18-Month Checkpoint)',
        '',
        'Buy rule: `comeback.spec.md` (`QQQ −15% 90d` + `stock −60% today` + `≥ +10% off 90d low` + `vol5/vol50 ≥ 1.2`, 1 buy/stock/year, $200/trade). '
        'Same hybrid tests as `hybrid-exits-test.md`, moved from Year 1 to **18 months (548 days)**. '
        '0.2% cost on buy and on sell, no idle cash counted, no tax (20% Spanish tax shown separately in the final column).',
    ]

    for uname, pools, bench in [
        ('Nasdaq S&P 500 (57 buys, 2007–26, vs. QQQ)', nq_by_yr, 'QQQ'),
        ('Non-Nasdaq S&P 500 — Out of Sample (172 buys, 2007–26, vs. SPY)', sp_by_yr, 'SPY'),
    ]:
        entries = get_v2_entries(pools, bench)
        rows = []
        last_r = None
        for label, kind, param in HYBRID_18M_RULES:
            r = eval_rule(entries, bench, kind, param)
            last_r = r
            rows.append([
                label,
                f"{r['avg_mo']:.1f}m ({r['med_mo']:.0f}m)",
                f"{r['sold_at_18m']}/{r['n']}",
                f"{pct(r['mean_ret'], True)} / {pct(r['med_ret'], True)}",
                f"{r['win']*100:.0f}% / {r['beat']*100:.0f}%",
                f"{pct(r['irr'])} vs {pct(r['b_irr'])} ({pts(r['irr'], r['b_irr'])})",
                f"${r['profit']:,.0f}",
                f"{pct(r['rot_irr'])} ({pts(r['rot_irr'], r['b_hold_irr'])})",
                f"${r['rot_end']:,.0f}",
                f"{r['top3_share']*100:.0f}%",
                pct(r['rot_tax_irr']),
            ])
        assert last_r is not None
        tbl = md_table(
            [
                'Exit rule',
                'Hold avg (med)',
                'Sold ≤18m',
                'Trade ret avg / med',
                'Win / Beat idx',
                f'Held IRR vs {bench} (edge)',
                'Trade profit',
                f'20y IRR rotate→{bench}',
                f'20y end val (idx=${last_r["b_hold_end"]:,.0f})',
                'Top-3 share',
                'After 20% tax',
            ],
            rows,
        )
        diag = m18_split_diagnostics(entries, bench)
        print(f'\n=== {uname} ===\n{tbl}\n\n--- 18-Month Split Diagnostics ---\n{diag}\n', flush=True)
        sections.append(
            f'## {uname}\n\n'
            f'Invested: **${len(entries)*PER_TRADE:,.0f}** ({len(entries)} × $200). '
            f'Same buys into {bench} held to end: **${last_r["b_hold_end"]:,.0f}** (**{pct(last_r["b_hold_irr"])}**).\n\n'
            + tbl
            + '\n\n### What happens after 18 months by 18m status?\n\n'
            + diag
        )

    out_path = OUT_DIR / 'hybrid-exits-18m-test.md'
    out_path.write_text('\n\n'.join(sections) + '\n', encoding='utf-8')
    print(f'Wrote {out_path}')


if __name__ == '__main__':
    main()
