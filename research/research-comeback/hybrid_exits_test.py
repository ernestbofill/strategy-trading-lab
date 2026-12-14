"""Hybrid exit-condition study for Comeback v2.

Buy rule (locked in comeback.spec.md):
  QQQ -15% in last 90d + stock -60% today + >=+10% off 90d low + vol5/vol50 >= 1.2, 1 buy/stock/yr, $200/trade.

Tests hybrid exits against the fixed-time baselines (12m, 18m default, 24m, 36m, Hold forever):
  Group 1 — Cut losers at Year 1, hold winners:
    - Sell at 1y if losing (<= 0%), else hold to 2y / 3y / forever
    - Sell at 1y if lagging index (< QQQ or < SPY), else hold to 2y / 3y / forever
  Group 2 — Sell at Year 1 unless above 1-year SMA (SMA 252, plus SMA 200 reference):
    - From 1y onward, sell on first close <= SMA 252 (uncapped, max 2y, max 3y)
    - Same with -3% buffer (close <= 0.97 * SMA 252, uncapped & max 3y)
    - One-time check at 1y: sell if close <= SMA 252, else hold to fixed 2y / 3y
    - Reference with SMA 200 (from 1y onward: uncapped, max 2y, max 3y)

Also prints a Year-1 split diagnostic (what Year-1 winners vs losers, and above- vs below-SMA252
trades actually earn in Years 2–3 vs the index).

Evaluated on both:
  - Complete annual-refreshed Nasdaq S&P 500 pool (57 buys, 2007–26, vs QQQ)
  - Out-of-sample complete non-Nasdaq S&P 500 pool (172 buys, 2007–26, vs SPY)

Writes research-comeback/out/hybrid-exits-test.md.
Usage: python3 research/research-comeback/hybrid_exits_test.py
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


def simulate_hybrid_exit(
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

    yr1_checked = False
    keep_until_days: int | None = None  # None = forever (if kept past 1y)

    for j in range(fill_i, end_idx):
        d = pre.dates[j]
        c = pre.close[j]
        held_cal_days = (d - fill_date).days
        trigger = False

        if kind == 'time_days':
            if held_cal_days >= param:
                trigger = True

        elif kind == 'cut_losers_1y':
            # param = max hold days for winners (730, 1095, or None for forever)
            if not yr1_checked and held_cal_days >= 365:
                yr1_checked = True
                if shares * c <= PER_TRADE:
                    trigger = True
                else:
                    keep_until_days = param
            elif yr1_checked and keep_until_days is not None and held_cal_days >= keep_until_days:
                trigger = True

        elif kind == 'cut_laggards_1y':
            # Sell at 1y if stock return < benchmark return over Year 1; else hold to param (730, 1095, None)
            if not yr1_checked and held_cal_days >= 365:
                yr1_checked = True
                _, b_now_px = bench_price_on(bench, d)
                stk_ret = (shares * c) / PER_TRADE - 1.0
                b_ret = (b_now_px / b_fill_px) * (1.0 - COSTS) - 1.0
                if stk_ret < b_ret:
                    trigger = True
                else:
                    keep_until_days = param
            elif yr1_checked and keep_until_days is not None and held_cal_days >= keep_until_days:
                trigger = True

        elif kind == 'sma252_after1y':
            # param = (max_days_or_None, buffer_mult)
            max_days, mult = param
            if max_days is not None and held_cal_days >= max_days:
                trigger = True
            elif held_cal_days >= 365:
                s = sma252[j]
                if s is not None and c <= s * mult:
                    trigger = True

        elif kind == 'sma252_check1y_only':
            # One-time check at 1y: sell if close <= SMA252, else hold to fixed param days
            if not yr1_checked and held_cal_days >= 365:
                yr1_checked = True
                s = sma252[j]
                if s is not None and c <= s:
                    trigger = True
                else:
                    keep_until_days = param
            elif yr1_checked and keep_until_days is not None and held_cal_days >= keep_until_days:
                trigger = True

        elif kind == 'sma200_after1y':
            max_days, mult = param
            if max_days is not None and held_cal_days >= max_days:
                trigger = True
            elif held_cal_days >= 365:
                s = sma200[j]
                if s is not None and c <= s * mult:
                    trigger = True

        elif kind == 'losers1y_winners_sma252':
            # Sell losers (<=0%) at 1y; winners ride until close <= SMA 252 (with optional max_days)
            max_days = param
            if not yr1_checked and held_cal_days >= 365:
                yr1_checked = True
                if shares * c <= PER_TRADE:
                    trigger = True
            elif yr1_checked:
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


HYBRID_RULES = [
    # Baselines
    ('Baseline: 12 months', 'time_days', 365),
    ('Baseline: 18 months (spec default)', 'time_days', 548),
    ('Baseline: 24 months', 'time_days', 730),
    ('Baseline: 36 months', 'time_days', 1095),
    ('Baseline: Hold forever', 'hold', None),
    # Group 1: Cut losers at 1y, keep winners
    ('Sell losers (≤0%) at 1y, winners → 2y', 'cut_losers_1y', 730),
    ('Sell losers (≤0%) at 1y, winners → 3y', 'cut_losers_1y', 1095),
    ('Sell losers (≤0%) at 1y, winners → forever', 'cut_losers_1y', None),
    ('Sell < index at 1y, winners → 2y', 'cut_laggards_1y', 730),
    ('Sell < index at 1y, winners → 3y', 'cut_laggards_1y', 1095),
    ('Sell < index at 1y, winners → forever', 'cut_laggards_1y', None),
    ('Sell losers at 1y, winners ≤ SMA 252', 'losers1y_winners_sma252', None),
    ('Sell losers at 1y, winners ≤ SMA 252 (max 3y)', 'losers1y_winners_sma252', 1095),
    # Group 2: Sell at 1y unless above 1-year SMA (SMA 252)
    ('≥ 1y & close ≤ SMA 252 (uncapped)', 'sma252_after1y', (None, 1.0)),
    ('≥ 1y & close ≤ SMA 252 (max 2y)', 'sma252_after1y', (730, 1.0)),
    ('≥ 1y & close ≤ SMA 252 (max 3y)', 'sma252_after1y', (1095, 1.0)),
    ('≥ 1y & close ≤ SMA 252 −3% (uncapped)', 'sma252_after1y', (None, 0.97)),
    ('≥ 1y & close ≤ SMA 252 −3% (max 3y)', 'sma252_after1y', (1095, 0.97)),
    ('Check once at 1y: ≤ SMA 252 sell, else → 2y', 'sma252_check1y_only', 730),
    ('Check once at 1y: ≤ SMA 252 sell, else → 3y', 'sma252_check1y_only', 1095),
    # Reference: SMA 200
    ('≥ 1y & close ≤ SMA 200 (uncapped)', 'sma200_after1y', (None, 1.0)),
    ('≥ 1y & close ≤ SMA 200 (max 2y)', 'sma200_after1y', (730, 1.0)),
    ('≥ 1y & close ≤ SMA 200 (max 3y)', 'sma200_after1y', (1095, 1.0)),
]


def eval_hybrid_rule(entries, bench: str, kind: str, param) -> dict:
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
    sold_at_1y = 0
    tot_profit = 0.0
    rot_end_val = 0.0
    rot_tax_end_val = 0.0
    b_hold_end_val = 0.0
    trade_details = []

    for sym, fill_i, _, fill_date, fill_open in entries:
        exit_date, exit_val, was_sold = simulate_hybrid_exit(
            sym, fill_i, fill_date, fill_open, bench, kind, param
        )
        hm = (exit_date - fill_date).days / 30.4375
        hold_months.append(hm)
        if was_sold and (exit_date - fill_date).days <= 380:
            sold_at_1y += 1

        strat_flows.append((fill_date, -PER_TRADE))
        strat_flows.append((exit_date, exit_val))
        tot_profit += exit_val - PER_TRADE
        r = exit_val / PER_TRADE - 1.0
        rets.append(r)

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
            rot_sh = exit_val * (1.0 - COSTS) / bp1
            rot_val = rot_sh * b_end_px
            rot_end_val += rot_val
            gain = max(0.0, exit_val - PER_TRADE)
            net_after_tax = exit_val - 0.20 * gain
            rot_tax_end_val += (net_after_tax * (1.0 - COSTS) / bp1) * b_end_px
        else:
            rot_val = exit_val
            rot_end_val += exit_val
            rot_tax_end_val += exit_val

        trade_details.append((sym, fill_date, exit_date, hm, r, rot_val))

    rot_flows.append((b_end_date, rot_end_val))
    rot_tax_flows.append((b_end_date, rot_tax_end_val))
    b_hold_flows = [
        (bench_price_on(bench, fd)[0], -PER_TRADE) for _, _, _, fd, _ in entries
    ] + [(b_end_date, b_hold_end_val)]

    # Check top-1 and top-3 share of rotate-to-index wealth
    sorted_vals = sorted((td[5] for td in trade_details), reverse=True)
    top3_share = sum(sorted_vals[:3]) / rot_end_val if rot_end_val > 0 else 0.0

    return dict(
        n=len(entries),
        sold_at_1y=sold_at_1y,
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
        details=trade_details,
    )


def year1_split_diagnostics(entries, bench: str) -> str:
    """Split trades at Year 1 and measure what each bucket earns in Year 1->2 and Year 1->3 vs bench."""
    rows_data: dict[str, list[tuple[float, float, float, float]]] = {
        'Year-1 Winners (> 0%)': [],
        'Year-1 Losers (≤ 0%)': [],
        'Year-1 Beating index': [],
        'Year-1 Lagging index': [],
        'Year-1 Above SMA 252': [],
        'Year-1 Below SMA 252': [],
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

        i1 = idx_at_cal(365)
        i2 = idx_at_cal(730)
        i3 = idx_at_cal(1095)
        if i1 is None or i2 is None or i3 is None:
            continue

        d1, c1 = pre.dates[i1], pre.close[i1]
        d2, c2 = pre.dates[i2], pre.close[i2]
        d3, c3 = pre.dates[i3], pre.close[i3]

        _, b0 = bench_price_on(bench, fill_date)
        _, b1 = bench_price_on(bench, d1)
        _, b2 = bench_price_on(bench, d2)
        _, b3 = bench_price_on(bench, d3)

        r1 = (shares * c1) / PER_TRADE - 1.0
        b_r1 = (b1 / b0) * (1.0 - COSTS) - 1.0

        # Subsequent forward returns from Year 1 -> Year 2 and Year 1 -> Year 3
        s_1to2 = c2 / c1 - 1.0
        b_1to2 = b2 / b1 - 1.0
        s_1to3 = c3 / c1 - 1.0
        b_1to3 = b3 / b1 - 1.0

        tup = (s_1to2, b_1to2, s_1to3, b_1to3)
        rows_data['Year-1 Winners (> 0%)' if r1 > 0 else 'Year-1 Losers (≤ 0%)'].append(tup)
        rows_data['Year-1 Beating index' if r1 >= b_r1 else 'Year-1 Lagging index'].append(tup)
        s252 = sma252[i1]
        if s252 is not None:
            rows_data['Year-1 Above SMA 252' if c1 > s252 else 'Year-1 Below SMA 252'].append(tup)

    rows = []
    for label, items in rows_data.items():
        if not items:
            continue
        s12 = [x[0] for x in items]
        b12 = [x[1] for x in items]
        s13 = [x[2] for x in items]
        b13 = [x[3] for x in items]
        beat12 = sum(1 for s, b in zip(s12, b12) if s > b) / len(items)
        beat13 = sum(1 for s, b in zip(s13, b13) if s > b) / len(items)
        rows.append([
            label,
            str(len(items)),
            f"{pct(statistics.mean(s12), True)} (med {pct(statistics.median(s12), True)})",
            f"{pct(statistics.mean(b12), True)}",
            f"{beat12*100:.0f}%",
            f"{pct(statistics.mean(s13), True)} (med {pct(statistics.median(s13), True)})",
            f"{pct(statistics.mean(b13), True)}",
            f"{beat13*100:.0f}%",
        ])

    return md_table(
        [
            'Year-1 bucket (trades with full 3y history)',
            'n',
            'Yr 1→2 stock avg (med)',
            f'Yr 1→2 {bench}',
            'Beat idx (Yr 2)',
            'Yr 1→3 stock avg (med)',
            f'Yr 1→3 {bench}',
            'Beat idx (Yr 2–3)',
        ],
        rows,
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    nq_by_yr, sp_by_yr = load_annual_pools()

    sections = [
        '# Comeback v2 Hybrid Exits Study',
        '',
        'Buy rule: `comeback.spec.md` (`QQQ −15% 90d` + `stock −60% today` + `≥ +10% off 90d low` + `vol5/vol50 ≥ 1.2`, 1 buy/stock/year, $200/trade). '
        '0.2% cost on buy and on sell, no idle cash counted, no tax (20% Spanish tax shown separately in the final column). '
        '`Top-3 share` shows what fraction of 20y ending wealth comes from the 3 largest trades (high = lottery-ticket concentration).',
    ]

    for uname, pools, bench in [
        ('Nasdaq S&P 500 (57 buys, 2007–26, vs. QQQ)', nq_by_yr, 'QQQ'),
        ('Non-Nasdaq S&P 500 — Out of Sample (172 buys, 2007–26, vs. SPY)', sp_by_yr, 'SPY'),
    ]:
        entries = get_v2_entries(pools, bench)
        rows = []
        last_r = None
        for label, kind, param in HYBRID_RULES:
            r = eval_hybrid_rule(entries, bench, kind, param)
            last_r = r
            rows.append([
                label,
                f"{r['avg_mo']:.1f}m ({r['med_mo']:.0f}m)",
                f"{r['sold_at_1y']}/{r['n']}",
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
                'Sold ≤1y',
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
        diag = year1_split_diagnostics(entries, bench)
        print(f'\n=== {uname} ===\n{tbl}\n\n--- Year-1 Split Diagnostics ---\n{diag}\n', flush=True)
        sections.append(
            f'## {uname}\n\n'
            f'Invested: **${len(entries)*PER_TRADE:,.0f}** ({len(entries)} × $200). '
            f'Same buys into {bench} held to end: **${last_r["b_hold_end"]:,.0f}** (**{pct(last_r["b_hold_irr"])}**).\n\n'
            + tbl
            + '\n\n### What happens in Years 2–3 by Year-1 status?\n\n'
            + diag
        )

    out_path = OUT_DIR / 'hybrid-exits-test.md'
    out_path.write_text('\n\n'.join(sections) + '\n', encoding='utf-8')
    print(f'Wrote {out_path}')


if __name__ == '__main__':
    main()
