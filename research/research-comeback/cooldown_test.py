"""Repeat-cooldown study for Comeback v2.

Tests dropping or shortening the 1-year repeat cooldown (repeat_cooldown_days = 252 trading days)
on the settled Comeback v2 spec (18-month default exit, plus 12m/24m check):
  - No cooldown (0d — every fresh False->True signal transition)
  - 21d (~1m), 42d (~2m), 63d (~3m), 126d (~6m) trading-day cooldowns
  - 252 trading days (1 year — current spec default)
  - Until sell (while open — 1 open position per stock at a time)
  - 0d / 21d with max 2 or 4 buys per stock per 252 trading days

Also inspects:
  - Marginal performance of the EXTRA repeat buys alone (vs the baseline first-in-year buys)
  - Single-stock concentration (max buys in one stock in a single year & top repeat stocks)
  - Both Nasdaq S&P 500 (vs QQQ) and out-of-sample Non-Nasdaq S&P 500 (vs SPY)

Writes research-comeback/out/cooldown-test.md.
Usage: python3 research/research-comeback/cooldown_test.py
"""
from __future__ import annotations

import bisect
import datetime as dt
import statistics
from collections import Counter, defaultdict

from comeback_engine import get_index_regime, get_precomputed, pct_from, shares_for, xirr
from exits_test import COSTS, SELL_FACTOR, bench_price_on, eval_exit_rule, pct, pts, simulate_exit
from qqq_pool_test import END_DATE, PER_TRADE, load_annual_pools, passes_regime
from run_study import OUT_DIR, md_table


def open_pos_stats(entries, bench: str, hold_days: int) -> dict:
    """Compute daily open trade counts (all trading days and active days) across 2007–END_DATE."""
    pre_b = get_precomputed(bench)
    assert pre_b is not None
    start_i = bisect.bisect_left(pre_b.dates, dt.date(2007, 1, 1))
    end_i = bisect.bisect_right(pre_b.dates, END_DATE)
    cal = pre_b.dates[start_i:end_i]

    intervals = []
    for sym, fill_i, _, fill_date, fill_open in entries:
        exit_date, _, was_sold = simulate_exit(sym, fill_i, fill_date, fill_open, 'time_days', hold_days)
        intervals.append((sym, fill_date, exit_date, was_sold))

    lots_all = []
    stocks_all = []
    max_lots = (-1, None)
    eras = {'08-10': 0, '11-19': 0, '20-21': 0, '22-24': 0, '25-26': 0}

    for d in cal:
        open_syms = [sym for sym, fd, ed, sold in intervals if fd <= d and (d < ed if sold else d <= ed)]
        nl = len(open_syms)
        lots_all.append(nl)
        stocks_all.append(len(set(open_syms)))
        if nl > max_lots[0]:
            max_lots = (nl, d)
        y = d.year
        era = '08-10' if y <= 2010 else ('11-19' if y <= 2019 else ('20-21' if y <= 2021 else ('22-24' if y <= 2024 else '25-26')))
        if nl > eras[era]:
            eras[era] = nl

    active = [x for x in lots_all if x > 0]
    return dict(
        pct_active=len(active) / len(cal) * 100,
        all_avg=statistics.mean(lots_all),
        all_med=statistics.median(lots_all),
        all_max=max_lots[0],
        peak_date=max_lots[1],
        act_avg=statistics.mean(active) if active else 0.0,
        act_med=statistics.median(active) if active else 0.0,
        stk_max=max(stocks_all) if stocks_all else 0,
        eras=eras,
    )


def get_v2_entries_cooldown(
    annual_pools: dict[int, list[str]],
    bench: str,
    cooldown_tr_days: int | None,  # None = until open 18m position sells
    max_per_year: int | None = None,
    exit_cal_days: int = 548,
) -> list[tuple[str, int, dt.date, dt.date, float]]:
    """Return Comeback v2 entries under a given trading-day cooldown (or until-sell) and optional 252-trading-day cap."""
    reg = get_index_regime(bench)
    sym_years: dict[str, set[int]] = defaultdict(set)
    for yr in range(2007, 2027):
        for s in annual_pools.get(yr, ()):
            sym_years[s].add(yr)

    entries = []
    for sym, yrs in sorted(sym_years.items()):
        pre = get_precomputed(sym)
        if pre is None:
            continue
        end_idx = bisect.bisect_right(pre.dates, END_DATE)
        if end_idx == 0:
            continue
        start = max(dt.date(2007, 1, 1), dt.date(min(yrs), 1, 1))
        y, mo = divmod(start.month - 1 - 15, 12)
        warm = dt.date(start.year + y, mo + 1, 1)
        if pre.dates[0] > warm + dt.timedelta(days=7) or pre.dates[end_idx - 1] < start:
            continue
        start_idx = bisect.bisect_left(pre.dates, start, 0, end_idx)
        recent_fill_idxs: list[int] = []
        open_fill_dates: list[dt.date] = []
        prev_sig = False

        for i in range(start_idx, end_idx - 1):
            today = pre.dates[i]
            # Close any open lots whose 18m hold matured on or before today
            open_fill_dates = [fd for fd in open_fill_dates if (today - fd).days < exit_cal_days]

            if i + 1 < 252 or today.year not in yrs:
                prev_sig = False
                continue
            h, lo, v5, v50 = pre.high252[i], pre.low90[i], pre.vol5[i], pre.vol50[i]
            c = pre.close[i]
            if h is None or lo is None or v5 is None or v50 is None or v50 <= 0:
                prev_sig = False
                continue
            sig = (pct_from(c, h) <= -60.0) and (c >= lo * 1.10) and ((v5 / v50) >= 1.2)
            new_buy = sig and not prev_sig
            prev_sig = sig
            if not new_buy or not passes_regime(reg, today, 'idx_dd15_90d'):
                continue
            if cooldown_tr_days is None:
                if open_fill_dates:
                    continue
            elif cooldown_tr_days > 0 and recent_fill_idxs and (i - recent_fill_idxs[-1]) < cooldown_tr_days:
                continue
            if max_per_year is not None:
                in_yr = [fi for fi in recent_fill_idxs if (i - fi) < 252]
                if len(in_yr) >= max_per_year:
                    continue
            fb = pre.bars[i + 1]
            recent_fill_idxs.append(i + 1)
            open_fill_dates.append(fb.date)
            entries.append((sym, i + 1, today, fb.date, fb.open))
    return sorted(entries, key=lambda x: (x[3], x[0]))


def max_buys_same_stock_yr(entries) -> tuple[int, str]:
    c: Counter[tuple[str, int]] = Counter((sym, fd.year) for sym, _, _, fd, _ in entries)
    if not c:
        return 0, '–'
    (sym, yr), cnt = c.most_common(1)[0]
    return cnt, f'{sym} {yr} ({cnt}x)'


COOLDOWNS = [
    ('No cooldown (0d)', 0, None),
    ('21 trading days (~1m)', 21, None),
    ('42 trading days (~2m)', 42, None),
    ('63 trading days (~3m)', 63, None),
    ('126 trading days (~6m)', 126, None),
    ('252 trading days (1y — spec default)', 252, None),
    ('Until sell (while 18m trade open)', None, None),
    ('0d, max 2 buys / stock / 252d', 0, 2),
    ('21d, max 2 buys / stock / 252d', 21, 2),
    ('21d, max 4 buys / stock / 252d', 21, 4),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    nq_by_yr, sp_by_yr = load_annual_pools()

    sections = [
        '# Comeback v2 Repeat-Cooldown Study',
        '',
        'Buy rule: `comeback.spec.md` (`QQQ −15% 90d` + `stock −60% today` + `≥ +10% off 90d low` + `vol5/vol50 ≥ 1.2`, $200/trade). '
        'Exit: **18 months** (spec default), 0.2% cost each way, no idle cash counted, no tax.',
    ]

    for uname, pools, bench in [
        ('Nasdaq S&P 500 (2007–26, vs. QQQ)', nq_by_yr, 'QQQ'),
        ('Non-Nasdaq S&P 500 — Out of Sample (2007–26, vs. SPY)', sp_by_yr, 'SPY'),
    ]:
        base_entries = get_v2_entries_cooldown(pools, bench, 252, None)
        base_keys = {(sym, fd) for sym, _, _, fd, _ in base_entries}

        rows = []
        extra_rows = []
        entries_by_label = {}

        for label, cd, cap in COOLDOWNS:
            entries = get_v2_entries_cooldown(pools, bench, cd, cap)
            entries_by_label[label] = entries
            r = eval_exit_rule(entries, bench, 'time_days', 548)
            max_cnt, max_str = max_buys_same_stock_yr(entries)
            rows.append([
                label,
                f"{len(entries)} ({len(entries)/20:.1f}/yr)",
                max_str,
                f"{pct(r['mean_ret'], True)} / {pct(r['med_ret'], True)}",
                f"{r['win']*100:.0f}% / {r['beat']*100:.0f}%",
                f"{pct(r['irr'])} vs {pct(r['b_irr'])} ({pts(r['irr'], r['b_irr'])})",
                f"${r['profit']:,.0f}",
                f"{pct(r['rot_irr'])} vs {pct(r['b_hold_irr'])} ({pts(r['rot_irr'], r['b_hold_irr'])})",
            ])

            if cd is not None and cd < 252:
                extras = [e for e in entries if (e[0], e[3]) not in base_keys]
                if extras:
                    re = eval_exit_rule(extras, bench, 'time_days', 548)
                    extra_rows.append([
                        f"Extra buys only ({label})",
                        str(len(extras)),
                        f"{pct(re['mean_ret'], True)} / {pct(re['med_ret'], True)}",
                        f"{re['win']*100:.0f}% / {re['beat']*100:.0f}%",
                        f"{pct(re['irr'])} vs {pct(re['b_irr'])} ({pts(re['irr'], re['b_irr'])})",
                        f"${re['profit']:,.0f}",
                    ])

        # Also add baseline row to marginal table for direct comparison
        rb = eval_exit_rule(base_entries, bench, 'time_days', 548)
        extra_rows.insert(0, [
            'Baseline buys only (252d spec)',
            str(len(base_entries)),
            f"{pct(rb['mean_ret'], True)} / {pct(rb['med_ret'], True)}",
            f"{rb['win']*100:.0f}% / {rb['beat']*100:.0f}%",
            f"{pct(rb['irr'])} vs {pct(rb['b_irr'])} ({pts(rb['irr'], rb['b_irr'])})",
            f"${rb['profit']:,.0f}",
        ])

        tbl = md_table(
            [
                'Cooldown rule (18m exit)',
                'Buys (per yr)',
                'Max 1 stock/yr',
                'Trade ret avg / med',
                'Win / Beat idx',
                f'Held IRR vs {bench} (edge)',
                'Trade profit',
                f'20y rotate→{bench} vs {bench} (edge)',
            ],
            rows,
        )
        tbl_extra = md_table(
            [
                'Subset (18m exit)',
                'n',
                'Trade ret avg / med',
                'Win / Beat idx',
                f'Held IRR vs {bench} (edge)',
                'Trade profit',
            ],
            extra_rows,
        )

        # Quick 12m / 18m / 24m check comparing 0d vs 252d
        h_rows = []
        for hlabel, hdays in [('12 months', 365), ('18 months', 548), ('24 months', 730)]:
            for clabel in ['No cooldown (0d)', '21 trading days (~1m)', '252 trading days (1y — spec default)']:
                ents = entries_by_label[clabel]
                rh = eval_exit_rule(ents, bench, 'time_days', hdays)
                h_rows.append([
                    hlabel,
                    clabel,
                    str(len(ents)),
                    f"{pct(rh['mean_ret'], True)} / {pct(rh['med_ret'], True)}",
                    f"{rh['win']*100:.0f}% / {rh['beat']*100:.0f}%",
                    f"{pct(rh['irr'])} vs {pct(rh['b_irr'])} ({pts(rh['irr'], rh['b_irr'])})",
                    f"${rh['profit']:,.0f}",
                ])
        tbl_h = md_table(
            ['Exit', 'Cooldown', 'Buys', 'Trade ret avg / med', 'Win / Beat idx', f'Held IRR vs {bench} (edge)', 'Trade profit'],
            h_rows,
        )

        # Open positions summary (18m exit) for key cooldowns
        op_rows = []
        for clabel in [
            '252 trading days (1y — spec default)',
            'Until sell (while 18m trade open)',
            '21d, max 2 buys / stock / 252d',
            'No cooldown (0d)',
        ]:
            ents = entries_by_label[clabel]
            s = open_pos_stats(ents, bench, 548)
            e = s['eras']
            op_rows.append([
                clabel,
                str(len(ents)),
                f"{s['pct_active']:.0f}%",
                f"{s['all_avg']:.1f} / {s['all_med']:.0f} / {s['all_max']}",
                f"{s['act_avg']:.1f} / {s['act_med']:.0f} / {s['all_max']}",
                f"{e['08-10']} / {e['20-21']} / {e['22-24']} / {e['25-26']}",
            ])
        tbl_op = md_table(
            ['Cooldown (18m exit)', 'Buys', 'Days active', 'All days: Avg / Med / Max', 'Active days: Avg / Med / Max', 'Crash peaks (08–10 / 20–21 / 22–24 / 25–26)'],
            op_rows,
        )

        # Show top repeat stocks for 0d
        e0 = entries_by_label['No cooldown (0d)']
        top_syrs = Counter((sym, fd.year) for sym, _, _, fd, _ in e0).most_common(8)
        top_str = ', '.join(f'`{s}` {y} ({n}×)' for (s, y), n in top_syrs)
        yr_counts_0 = Counter(fd.year for _, _, _, fd, _ in e0)
        yr_counts_252 = Counter(fd.year for _, _, _, fd, _ in base_entries)
        yr_str = ', '.join(f'{y}: {yr_counts_0[y]} (vs {yr_counts_252[y]})' for y in sorted(yr_counts_0))

        print(f'\n=== {uname} ===\n{tbl}\n\n--- Open Positions (18m exit) ---\n{tbl_op}\n', flush=True)
        sections.append(
            f'## {uname}\n\n'
            + tbl
            + '\n\n### Open positions (18m exit)\n\n'
            + tbl_op
            + f'\n\n**0d repeat clustering (top stock-years):** {top_str}\n\n'
            + f'**Buys by year (0d vs. 1y spec):** {yr_str}\n\n'
            + '### Marginal performance of the extra repeat buys alone (18m exit)\n\n'
            + tbl_extra
            + '\n\n### Across 12m / 18m / 24m exits\n\n'
            + tbl_h
        )

    out_path = OUT_DIR / 'cooldown-test.md'
    out_path.write_text('\n\n'.join(sections) + '\n', encoding='utf-8')
    print(f'Wrote {out_path}')


if __name__ == '__main__':
    main()
