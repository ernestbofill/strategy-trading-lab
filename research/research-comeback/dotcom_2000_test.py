"""Dot-com 2000–02 deflationary bear market test, survivorship audit, and beta/funding analysis for Comeback v2.

Addresses three questions raised on Comeback v2 (research/research-comeback/comeback.spec.md):
  1. Survivorship audit (2000–2026): counts exact S&P 500 members on each Jan 1 vs. valid Yahoo price
     histories (separating truly missing/delisted symbols from <15m warm-up exclusions, and filtering
     reused tickers via Wikipedia name matching + pre-2007 known collisions).
  2. Multi-year deflationary bear test (2000–02): runs exact Comeback v2 rules (QQQ/SPY −15% 90d +
     stock −60% today + ≥ +10% off 90d low + vol5/vol50 ≥ 1.2, 1 buy/stock/year, 0.2% cost each way)
     through the 2000–02 dot-com bust and across the full 27-year window (2000–26), comparing exit
     horizons (6m, 12m, 18m default, 24m, 36m, hold forever) and cooldowns (365d vs. 548d until sell).
  3. Empirical beta & crash funding profile: measures capital-weighted realized daily beta (overall,
     up-days, down-days), trade-level beta-leverage vs. residual return attribution, peak concurrent
     funding demand, and worst open mark-to-market drawdown on both 2007–26 and 2000–26.

Writes research-comeback/out/dotcom-2000-test.md.
Usage: python3 research/research-comeback/dotcom_2000_test.py
"""
from __future__ import annotations

import bisect
import datetime as dt
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / 'research'))
sys.path.insert(0, str(HERE))

from comeback_engine import (
    get_index_regime,
    get_precomputed,
    pct_from,
    shares_for,
    xirr,
)
from exits_test import COSTS, SELL_FACTOR, bench_price_on, eval_exit_rule, pct, pts, simulate_exit
from qqq_pool_test import END_DATE, NASDAQ_EXCHANGES, PER_TRADE, load_annual_pools, passes_regime
from run_study import DATA_DIR, OUT_DIR, md_table
from stl_data import Membership, names_match

# Reused tickers removed before Wikipedia's post-2007 changes table (so wikipedia_name() is None)
# whose Yahoo history belongs to a different company today.
PRE2007_REUSED_TICKERS: dict[str, tuple[dt.date, str]] = {
    'CCU': (dt.date(2008, 7, 31), 'Clear Channel Communications (Yahoo CCU is Compania Cervecerias Unidas)'),
    'CSR': (dt.date(2000, 6, 16), 'Central & South West Corp (Yahoo CSR is Centerspace)'),
}


def build_sp500_annual_pools(
    start_year: int = 2000,
    end_year: int = 2026,
) -> tuple[dict[int, list[str]], dict[int, list[str]], dict[int, dict]]:
    """Build point-in-time Jan 1 Nasdaq and non-Nasdaq S&P 500 pools from sp500-membership.csv.

    Separates truly missing/delisted members (no map, zero Yahoo bars, reused ticker) from valid
    recent-IPO/spinoff members excluded only by the 15-month warm-up window.
    """
    mem = Membership()
    meta = json.loads((DATA_DIR / 'meta.json').read_text(encoding='utf-8'))

    nq_by_yr: dict[int, list[str]] = {}
    sp_by_yr: dict[int, list[str]] = {}
    audit_by_yr: dict[int, dict] = {}

    intervals_by_ticker: dict[str, list[tuple[dt.date, dt.date | None]]] = defaultdict(list)
    for t, s, e in mem.intervals:
        intervals_by_ticker[t].append((s, e))

    def end_date_for(ticker: str, d: dt.date) -> dt.date | None:
        for s, e in intervals_by_ticker.get(ticker, ()):
            if s <= d and (e is None or d < e):
                return e
        return None

    for yr in range(start_year, end_year + 1):
        d = dt.date(yr, 1, 1)
        y_w, mo_w = divmod(d.month - 1 - 15, 12)
        warm = dt.date(d.year + y_w, mo_w + 1, 1)

        members = mem.on(d)
        nq: list[str] = []
        sp: list[str] = []
        missing_delisted: list[tuple[str, str | None, dt.date | None]] = []
        excluded_warmup: list[tuple[str, str | None, dt.date | None]] = []

        for t in members:
            rem_date = end_date_for(t, d)
            wiki_name = mem.wikipedia_name(t, d)

            # Explicit pre-2007 ticker collision guard
            if t in PRE2007_REUSED_TICKERS and d < PRE2007_REUSED_TICKERS[t][0]:
                missing_delisted.append((t, PRE2007_REUSED_TICKERS[t][1], rem_date))
                continue

            y_sym, note = mem.resolve(t, d)
            if y_sym is None:
                missing_delisted.append((t, wiki_name or note, rem_date))
                continue

            m = meta.get(y_sym)
            if not m or m.get('bars', 0) == 0:
                missing_delisted.append((t, wiki_name, rem_date))
                continue

            if note is None and wiki_name and m.get('name'):
                if not names_match(wiki_name, m['name']):
                    missing_delisted.append((t, f'{wiki_name} != {m["name"]}', rem_date))
                    continue

            pre = get_precomputed(y_sym)
            if pre is None:
                missing_delisted.append((t, wiki_name, rem_date))
                continue

            # Match comeback_engine.py & exits_test.py: require bars within warm + 7 days and covering year start
            if pre.dates[-1] < d:
                missing_delisted.append((t, wiki_name, rem_date))
                continue
            if pre.dates[0] > warm + dt.timedelta(days=7):
                excluded_warmup.append((t, wiki_name, rem_date))
                continue

            ex = m.get('exchange')
            if ex in NASDAQ_EXCHANGES:
                nq.append(y_sym)
            elif ex is not None:
                sp.append(y_sym)
            else:
                missing_delisted.append((t, wiki_name, rem_date))

        nq_by_yr[yr] = sorted(set(nq))
        sp_by_yr[yr] = sorted(set(sp))
        audit_by_yr[yr] = dict(
            total=len(members),
            eligible=len(nq_by_yr[yr]) + len(sp_by_yr[yr]),
            nq=len(nq_by_yr[yr]),
            sp=len(sp_by_yr[yr]),
            missing_delisted=missing_delisted,
            excluded_warmup=excluded_warmup,
        )

    return nq_by_yr, sp_by_yr, audit_by_yr


def get_v2_entries_window(
    annual_pools: dict[int, list[str]],
    bench: str,
    start_year: int,
    end_year: int,
    *,
    cooldown_cal_days: int = 365,
    dd_pct: float = 60.0,
    above_low_pct: float = 10.0,
    vol_ratio: float = 1.2,
    regime: str = 'idx_dd15_90d',
) -> list[tuple[str, int, dt.date, dt.date, float, float]]:
    """Return Comeback v2 entries for [start_year, end_year]: (sym, fill_i, sig_date, fill_date, fill_open, sig_dd)."""
    reg = get_index_regime(bench)
    sym_years: dict[str, set[int]] = defaultdict(set)
    for yr in range(start_year, end_year + 1):
        for s in annual_pools.get(yr, ()):
            sym_years[s].add(yr)

    window_start = dt.date(start_year, 1, 1)
    window_end = min(END_DATE, dt.date(end_year, 12, 31))
    entries = []

    for sym, yrs in sorted(sym_years.items()):
        pre = get_precomputed(sym)
        if pre is None:
            continue
        end_idx = bisect.bisect_right(pre.dates, window_end)
        if end_idx == 0:
            continue
        start = max(window_start, dt.date(min(yrs), 1, 1))
        y_w, mo_w = divmod(start.month - 1 - 15, 12)
        warm = dt.date(start.year + y_w, mo_w + 1, 1)
        if pre.dates[0] > warm + dt.timedelta(days=7) or pre.dates[end_idx - 1] < start:
            continue
        start_idx = bisect.bisect_left(pre.dates, start, 0, end_idx)
        last_fill: dt.date | None = None
        prev_sig = False

        for i in range(start_idx, end_idx - 1):
            today = pre.dates[i]
            if i + 1 < 252 or today.year not in yrs:
                prev_sig = False
                continue
            h, lo, v5, v50 = pre.high252[i], pre.low90[i], pre.vol5[i], pre.vol50[i]
            c = pre.close[i]
            if h is None or lo is None or v5 is None or v50 is None or v50 <= 0:
                prev_sig = False
                continue
            dd = pct_from(c, h)
            sig = (dd <= -dd_pct) and (c >= lo * (1.0 + above_low_pct / 100.0)) and ((v5 / v50) >= vol_ratio)
            new_buy = sig and not prev_sig
            prev_sig = sig
            if not new_buy or not passes_regime(reg, today, regime):
                continue
            fb = pre.bars[i + 1]
            if fb.date > window_end:
                continue
            if last_fill is not None and (fb.date - last_fill).days < cooldown_cal_days:
                continue
            last_fill = fb.date
            entries.append((sym, i + 1, today, fb.date, fb.open, dd))

    return sorted(entries, key=lambda x: (x[3], x[0]))


def eval_entries_exit(
    entries: list[tuple[str, int, dt.date, dt.date, float, float]],
    bench: str,
    kind: str,
    param=None,
) -> dict:
    """Delegate to exits_test.eval_exit_rule and add matched benchmark mean/median trade returns."""
    if not entries:
        return dict(n=0)
    base5 = [(s, fi, sd, fd, fo) for s, fi, sd, fd, fo, _ in entries]
    res = eval_exit_rule(base5, bench, kind, param)
    b_rets = []
    for sym, fill_i, _, fill_date, fill_open in base5:
        exit_date, _, was_sold = simulate_exit(sym, fill_i, fill_date, fill_open, kind, param)
        _, bp0 = bench_price_on(bench, fill_date)
        _, bp1 = bench_price_on(bench, exit_date)
        b_val = (PER_TRADE * (1.0 - COSTS) / bp0) * bp1 * (SELL_FACTOR if was_sold else 1.0)
        b_rets.append(b_val / PER_TRADE - 1.0)
    res['b_mean_ret'] = statistics.mean(b_rets)
    res['b_med_ret'] = statistics.median(b_rets)
    return res


def compute_beta_and_funding(
    entries: list[tuple[str, int, dt.date, dt.date, float, float]],
    bench: str,
    hold_days: int,
    start_date: dt.date,
    end_date: dt.date,
) -> dict:
    """Compute capital-weighted (WLS) daily beta, up/down beta, vol, open funding peak, and worst MTM P/L.

    Daily observations are weighted by invested market value v0 (so 29 open lots in 2009 receive
    29x the regression weight of a single open lot in a quiet year).
    """
    pre_b = get_precomputed(bench)
    assert pre_b is not None
    b_map = {b.date: b.close for b in pre_b.bars}
    s_i = bisect.bisect_left(pre_b.dates, start_date)
    e_i = bisect.bisect_right(pre_b.dates, end_date)
    cal = pre_b.dates[s_i:e_i]

    # Filter entries whose fills fall within [start_date, end_date] for trade-level attribution
    slice_entries = [e for e in entries if start_date <= e[3] <= end_date]

    lots = []
    for sym, fill_i, _, fill_date, fill_open, _ in entries:
        exit_date, _, was_sold = simulate_exit(sym, fill_i, fill_date, fill_open, 'time_days', hold_days)
        # Skip lots that cannot overlap [start_date, end_date]
        if exit_date < start_date or fill_date > end_date:
            continue
        pre = get_precomputed(sym)
        assert pre is not None
        sh = shares_for(PER_TRADE, fill_open)
        px = {b.date: b.close for b in pre.bars}
        lots.append((sym, fill_date, exit_date, was_sold, sh, px))

    port_rets: list[float] = []
    bench_rets: list[float] = []
    weights: list[float] = []
    up_p, up_b, up_w = [], [], []
    dn_p, dn_b, dn_w = [], [], []
    open_counts: list[int] = []
    max_open = (0, None)
    worst_mtm_pct = 0.0
    worst_mtm_date = None
    worst_mtm_lots = 0

    for k in range(1, len(cal)):
        d_prev, d_cur = cal[k - 1], cal[k]
        bp0, bp1 = b_map.get(d_prev), b_map.get(d_cur)
        if not bp0 or not bp1:
            continue
        rb = bp1 / bp0 - 1.0

        active_today = [lot for lot in lots if lot[1] <= d_cur and (d_cur < lot[2] if lot[3] else d_cur <= lot[2])]
        n_open = len(active_today)
        open_counts.append(n_open)
        if n_open > max_open[0]:
            max_open = (n_open, d_cur)

        # Mark-to-market unrealized P/L vs cost basis when >= 3 priced lots are open
        priced_today = [lot for lot in active_today if d_cur in lot[5]]
        if len(priced_today) >= 3:
            val_cur = sum(lot[4] * lot[5][d_cur] for lot in priced_today)
            cost_cur = len(priced_today) * PER_TRADE
            mtm = val_cur / cost_cur - 1.0
            if mtm < worst_mtm_pct:
                worst_mtm_pct = mtm
                worst_mtm_date = d_cur
                worst_mtm_lots = len(priced_today)

        # Daily portfolio return (d_prev -> d_cur) on lots held across both closes, weighted by starting value v0
        v0, v1 = 0.0, 0.0
        for _, fd, ed, sold, sh, px in lots:
            if fd <= d_prev and (d_cur < ed if sold else d_cur <= ed):
                p0 = px.get(d_prev)
                p1 = px.get(d_cur)
                if p0 and p1:
                    v0 += sh * p0
                    v1 += sh * p1
        if v0 > 0:
            rp = v1 / v0 - 1.0
            port_rets.append(rp)
            bench_rets.append(rb)
            weights.append(v0)
            if rb >= 0:
                up_p.append(rp)
                up_b.append(rb)
                up_w.append(v0)
            else:
                dn_p.append(rp)
                dn_b.append(rb)
                dn_w.append(v0)

    def wls_beta(ys: list[float], xs: list[float], ws: list[float]) -> tuple[float, float, float, float]:
        if len(xs) < 10:
            return float('nan'), float('nan'), float('nan'), float('nan')
        sw = sum(ws)
        mx = sum(w * x for w, x in zip(ws, xs)) / sw
        my = sum(w * y for w, y in zip(ws, ys)) / sw
        cov = sum(w * (x - mx) * (y - my) for w, x, y in zip(ws, xs, ys)) / sw
        varx = sum(w * (x - mx) ** 2 for w, x in zip(ws, xs)) / sw
        vary = sum(w * (y - my) ** 2 for w, y in zip(ws, ys)) / sw
        beta = cov / varx if varx > 0 else float('nan')
        r2 = (cov ** 2) / (varx * vary) if (varx > 0 and vary > 0) else float('nan')
        return beta, r2, math.sqrt(vary) * math.sqrt(252), math.sqrt(varx) * math.sqrt(252)

    beta_all, r2_all, vol_p, vol_b = wls_beta(port_rets, bench_rets, weights)
    beta_up, _, _, _ = wls_beta(up_p, up_b, up_w)
    beta_dn, _, _, _ = wls_beta(dn_p, dn_b, dn_w)

    ev = eval_entries_exit(slice_entries, bench, 'time_days', hold_days) if slice_entries else dict(n=0)
    mean_ret = ev.get('mean_ret', 0.0)
    b_mean_ret = ev.get('b_mean_ret', 0.0)
    beta_explained_ret = beta_all * b_mean_ret if ev.get('n') else 0.0
    residual_ret = mean_ret - beta_explained_ret if ev.get('n') else 0.0

    return dict(
        active_days=len(port_rets),
        beta=beta_all,
        beta_up=beta_up,
        beta_dn=beta_dn,
        r2=r2_all,
        vol_p=vol_p,
        vol_b=vol_b,
        max_open=max_open[0],
        max_open_date=max_open[1],
        peak_cash=max_open[0] * PER_TRADE,
        avg_open=statistics.mean(open_counts) if open_counts else 0.0,
        worst_mtm_pct=worst_mtm_pct,
        worst_mtm_date=worst_mtm_date,
        worst_mtm_lots=worst_mtm_lots,
        mean_ret=mean_ret,
        b_mean_ret=b_mean_ret,
        beta_explained_ret=beta_explained_ret,
        residual_ret=residual_ret,
    )


def stress_test_survivorship(
    entries: list[tuple[str, int, dt.date, dt.date, float, float]],
    bench: str,
    hold_days: int = 548,
    loss_pct: float = -0.90,
) -> list[dict]:
    """Simulate adding synthetic delisted failures (loss = -90% at ~9m) with same-day matched benchmark exits."""
    ev_base = eval_entries_exit(entries, bench, 'time_days', hold_days)
    base_n = ev_base['n']
    base_mean = ev_base['mean_ret']

    base_flows = []
    bench_flows = []
    base_b_rets = []
    for sym, fill_i, _, fill_date, fill_open, _ in entries:
        exit_date, exit_val, was_sold = simulate_exit(sym, fill_i, fill_date, fill_open, 'time_days', hold_days)
        base_flows.append((fill_date, exit_date, exit_val))
        bd0, bp0 = bench_price_on(bench, fill_date)
        bd1, bp1 = bench_price_on(bench, exit_date)
        b_val = (PER_TRADE * (1.0 - COSTS) / bp0) * bp1 * (SELL_FACTOR if was_sold else 1.0)
        bench_flows.append((bd0, bd1, b_val))
        base_b_rets.append(b_val / PER_TRADE - 1.0)

    out = []
    for fail_share in (0.0, 0.10, 0.20, 0.25):
        extra_n = 0 if fail_share == 0.0 else round(base_n * fail_share / (1.0 - fail_share))
        sf = []
        bf = []
        all_b_rets = list(base_b_rets)
        for fd, ed, ev in base_flows:
            sf.append((fd, -PER_TRADE))
            sf.append((ed, ev))
        for bd0, bd1, bv in bench_flows:
            bf.append((bd0, -PER_TRADE))
            bf.append((bd1, bv))
        for k in range(extra_n):
            idx = int(k * base_n / extra_n)
            fd, ed, _ = base_flows[idx]
            # Bankrupt stock fails ~9m after buy; match benchmark exit on the exact same fail_ed date
            fail_ed = fd + dt.timedelta(days=min(270, max(30, (ed - fd).days)))
            sf.append((fd, -PER_TRADE))
            sf.append((fail_ed, PER_TRADE * (1.0 + loss_pct)))
            bd0, bp0 = bench_price_on(bench, fd)
            bdf, bpf = bench_price_on(bench, fail_ed)
            b_val_f = (PER_TRADE * (1.0 - COSTS) / bp0) * bpf * SELL_FACTOR
            bf.append((bd0, -PER_TRADE))
            bf.append((bdf, b_val_f))
            all_b_rets.append(b_val_f / PER_TRADE - 1.0)
        adj_mean = (base_n * base_mean + extra_n * loss_pct) / (base_n + extra_n)
        out.append(dict(
            fail_share=fail_share,
            extra_n=extra_n,
            tot_n=base_n + extra_n,
            mean_ret=adj_mean,
            b_mean_ret=statistics.mean(all_b_rets),
            irr=xirr(sf),
            b_irr=xirr(bf),
        ))
    return out


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    nq_full, sp_full, audit = build_sp500_annual_pools(2000, 2026)
    nq_ref, sp_ref = load_annual_pools()  # exact 2007–26 baseline pools from draft-6y-refresh12m.json

    sections = [
        '# Comeback v2: 2000–02 Dot-Com Bear Test, Survivorship Audit & Beta Analysis',
        'Rules tested: `comeback.spec.md` (`QQQ`/`SPY` −15% 90d + stock −60% today + ≥ +10% off 90d low + '
        '`vol5/vol50 ≥ 1.2`, 1 buy/stock/year, 18-month default exit, $200/trade, 0.2% cost each way). '
        'Pre-1999-03-10 `QQQ` warm-up splices scaled `^NDX` (already in `comeback_engine.py`).',
    ]

    # ---------- 1. Survivorship audit ----------
    audit_rows = []
    for yr in (2000, 2001, 2002, 2003, 2007, 2008, 2009, 2010, 2015, 2020, 2022, 2023, 2026):
        a = audit[yr]
        n_miss = len(a['missing_delisted'])
        n_warm = len(a['excluded_warmup'])
        d0 = dt.date(yr, 1, 1)
        d2 = dt.date(yr + 2, 1, 1)
        left_within_2y = sum(1 for _, _, rd in a['missing_delisted'] if rd is not None and d0 <= rd < d2)
        audit_rows.append([
            str(yr),
            str(a['total']),
            f"{a['eligible']} ({a['eligible']/a['total']*100:.0f}%)",
            f"{a['nq']} / {a['sp']}",
            f"{n_miss} ({n_miss/a['total']*100:.0f}%)",
            str(n_warm),
            str(left_within_2y),
        ])

    def list_removed_missing(yr_start: int, yr_end: int) -> list[str]:
        seen = {}
        d_lo = dt.date(yr_start, 1, 1)
        d_hi = dt.date(yr_end + 2, 1, 1)
        for yr in range(yr_start, yr_end + 1):
            for t, n, rd in audit[yr]['missing_delisted']:
                if rd and d_lo <= rd < d_hi and t not in seen:
                    seen[t] = (n or '', rd)
        return [f'`{t}` ({rd.year})' for t, (_, rd) in sorted(seen.items(), key=lambda x: x[1][1])]

    miss_00_02 = list_removed_missing(2000, 2002)
    miss_08_09 = list_removed_missing(2008, 2009)
    miss_22_23 = list_removed_missing(2022, 2023)

    tbl_audit = md_table(
        ['Jan 1', 'S&P 500 total', 'Eligible w/ Yahoo', 'Nasdaq / Non-NQ', 'Missing/delisted', 'Warm-up (<15m)', 'Missing removed <2y'],
        audit_rows,
    )
    sections.append(
        '## 1. Survivorship Audit (Point-in-Time S&P 500 vs. Yahoo Coverage)\n\n'
        + tbl_audit + '\n\n'
        + f'- **2000–02 missing/delisted stocks removed in 2000–03 ({len(miss_00_02)} names):** '
        + ', '.join(miss_00_02[:35]) + (' ...' if len(miss_00_02) > 35 else '') + '\n'
        + f'- **2008–09 missing/delisted stocks removed in 2008–10 ({len(miss_08_09)} names):** '
        + ', '.join(miss_08_09[:35]) + (' ...' if len(miss_08_09) > 35 else '') + '\n'
        + f'- **2022–23 missing/delisted stocks removed in 2022–24 ({len(miss_22_23)} names):** '
        + ', '.join(miss_22_23[:25])
    )
    print('\n=== 1. SURVIVORSHIP AUDIT ===\n' + tbl_audit, flush=True)
    print(f'Missing removed: 2000-03={len(miss_00_02)} | 2008-10={len(miss_08_09)} | 2022-24={len(miss_22_23)}', flush=True)

    # ---------- 2 & 3. 2000–02 Dot-Com Deflationary Bear Market Test ----------
    exits_to_test = [
        ('6 months', 'time_days', 182),
        ('12 months', 'time_days', 365),
        ('18 months (spec default)', 'time_days', 548),
        ('24 months', 'time_days', 730),
        ('36 months', 'time_days', 1095),
        ('Hold forever (to 2026)', 'hold', None),
    ]

    for sec_num, label, pools, bench in [
        (2, '2000–02 Nasdaq S&P 500 (vs. QQQ)', nq_full, 'QQQ'),
        (3, '2000–02 Non-Nasdaq S&P 500 (vs. SPY)', sp_full, 'SPY'),
    ]:
        entries_00_02 = get_v2_entries_window(pools, bench, 2000, 2002, cooldown_cal_days=365)
        entries_00_02_548 = get_v2_entries_window(pools, bench, 2000, 2002, cooldown_cal_days=548)
        rows = []
        for elbl, kind, param in exits_to_test:
            r = eval_entries_exit(entries_00_02, bench, kind, param)
            rows.append([
                elbl,
                str(r['n']),
                f"{pct(r['mean_ret'], True)} / {pct(r['med_ret'], True)}",
                f"{pct(r['b_mean_ret'], True)} / {pct(r['b_med_ret'], True)}",
                f"{r['win']*100:.0f}% / {r['beat']*100:.0f}%",
                f"{pct(r['irr'])} vs {pct(r['b_irr'])} ({pts(r['irr'], r['b_irr'])})",
                f"${r['profit']:,.0f}",
            ])
        r548 = eval_entries_exit(entries_00_02_548, bench, 'time_days', 548)
        rows.append([
            '18 months (cooldown = until sell / 548d)',
            str(r548['n']),
            f"{pct(r548['mean_ret'], True)} / {pct(r548['med_ret'], True)}",
            f"{pct(r548['b_mean_ret'], True)} / {pct(r548['b_med_ret'], True)}",
            f"{r548['win']*100:.0f}% / {r548['beat']*100:.0f}%",
            f"{pct(r548['irr'])} vs {pct(r548['b_irr'])} ({pts(r548['irr'], r548['b_irr'])})",
            f"${r548['profit']:,.0f}",
        ])
        tbl = md_table(
            ['Exit rule', 'Buys', 'Trade ret avg / med', f'{bench} ret avg / med', 'Win / Beat idx', f'Held IRR vs {bench} (edge)', 'Profit ($200/buy)'],
            rows,
        )
        print(f'\n=== {sec_num}. {label} (survivors only!) ===\n' + tbl, flush=True)
        sections.append(f'## {sec_num}. {label} (Surviving Yahoo Pool Only)\n\n' + tbl)

        yr_rows = []
        for yr in (2000, 2001, 2002):
            sub = [e for e in entries_00_02 if e[3].year == yr]
            if not sub:
                yr_rows.append([str(yr), '0', '–', '–', '–', '–'])
                continue
            ry = eval_entries_exit(sub, bench, 'time_days', 548)
            yr_rows.append([
                str(yr),
                str(ry['n']),
                f"{pct(ry['mean_ret'], True)} / {pct(ry['med_ret'], True)}",
                f"{pct(ry['b_mean_ret'], True)} / {pct(ry['b_med_ret'], True)}",
                f"{ry['win']*100:.0f}% / {ry['beat']*100:.0f}%",
                f"{pct(ry['irr'])} vs {pct(ry['b_irr'])} ({pts(ry['irr'], ry['b_irr'])})",
            ])
        tbl_yr = md_table(
            ['Entry year (18m exit)', 'Buys', 'Trade ret avg / med', f'{bench} ret avg / med', 'Win / Beat idx', f'Held IRR vs {bench} (edge)'],
            yr_rows,
        )
        print(f'\n--- {label} by entry year (18m exit) ---\n' + tbl_yr, flush=True)
        sections.append(f'### {label}: Breakdown by Entry Year (18-Month Exit)\n\n' + tbl_yr)

        if bench == 'QQQ':
            # Yahoo's exchange tag reflects TODAY's listing: 5 non-tech symbols below traded on NYSE in 2000-02
            # and moved to Nasdaq years later (GT, MAT, CAR, XRX, XEL). Note: several semis (TXN, AMD, MU, ADI, TER)
            # also traded on NYSE in 2000, while ORCL/CIEN switched from Nasdaq to NYSE later.
            switchers = {'GT', 'MAT', 'CAR', 'XRX', 'XEL'}
            tech_only = [e for e in entries_00_02 if e[0] not in switchers]
            tech_rows = []
            for elbl, kind, param in exits_to_test[:5]:
                rt = eval_entries_exit(tech_only, 'QQQ', kind, param)
                tech_rows.append([
                    elbl,
                    str(rt['n']),
                    f"{pct(rt['mean_ret'], True)} / {pct(rt['med_ret'], True)}",
                    f"{pct(rt['b_mean_ret'], True)} / {pct(rt['b_med_ret'], True)}",
                    f"{rt['win']*100:.0f}% / {rt['beat']*100:.0f}%",
                    f"{pct(rt['irr'])} vs {pct(rt['b_irr'])} ({pts(rt['irr'], rt['b_irr'])})",
                ])
            for yr in (2000, 2001, 2002):
                sub_t = [e for e in tech_only if e[3].year == yr]
                rt = eval_entries_exit(sub_t, 'QQQ', 'time_days', 548)
                tech_rows.append([
                    f'18m exit — {yr} entries only',
                    str(rt['n']),
                    f"{pct(rt['mean_ret'], True)} / {pct(rt['med_ret'], True)}",
                    f"{pct(rt['b_mean_ret'], True)} / {pct(rt['b_med_ret'], True)}",
                    f"{rt['win']*100:.0f}% / {rt['beat']*100:.0f}%",
                    f"{pct(rt['irr'])} vs {pct(rt['b_irr'])} ({pts(rt['irr'], rt['b_irr'])})",
                ])
            tbl_tech = md_table(
                ['Pure 2000–02 tech cohort (excl. 5 non-tech NYSE→NQ switchers)', 'Buys', 'Trade ret avg / med', 'QQQ ret avg / med', 'Win / Beat idx', 'Held IRR vs QQQ (edge)'],
                tech_rows,
            )
            sections.append(
                '### 2000–02 Nasdaq Excluding Non-Tech NYSE→Nasdaq Switchers (`GT`, `MAT`, `CAR`, `XRX`, `XEL`)\n\n'
                'Yahoo reports each stock\'s *current* exchange, so non-tech stocks that switched from NYSE to Nasdaq '
                'years later appear in the raw Nasdaq S&P 500 pool (similarly, `ORCL`/`CIEN` switched Nasdaq→NYSE later). '
                'Excluding the 5 non-tech switchers isolates the 2000–02 tech/semiconductor cohort:\n\n' + tbl_tech
            )

            t_rows = []
            for sym, fill_i, _, fill_date, fill_open, sig_dd in entries_00_02:
                r12 = simulate_exit(sym, fill_i, fill_date, fill_open, 'time_days', 365)[1] / PER_TRADE - 1.0
                ed18, ev18, _ = simulate_exit(sym, fill_i, fill_date, fill_open, 'time_days', 548)
                r18 = ev18 / PER_TRADE - 1.0
                r24 = simulate_exit(sym, fill_i, fill_date, fill_open, 'time_days', 730)[1] / PER_TRADE - 1.0
                r36 = simulate_exit(sym, fill_i, fill_date, fill_open, 'time_days', 1095)[1] / PER_TRADE - 1.0
                _, bp0 = bench_price_on('QQQ', fill_date)
                _, bp18 = bench_price_on('QQQ', ed18)
                q18 = (bp18 / bp0) * (1.0 - COSTS) * SELL_FACTOR - 1.0
                tag = ' (NYSE in 2000)' if sym in switchers else ''
                t_rows.append([
                    fill_date.isoformat(), f'{sym}{tag}', f'{sig_dd:.0f}%',
                    pct(r12, True), pct(r18, True), pct(q18, True), pct(r24, True), pct(r36, True),
                ])
            tbl_trades = md_table(
                ['Fill date', 'Stock', '52w DD', '12m ret', '18m ret', 'QQQ 18m', '24m ret', '36m ret'],
                t_rows,
            )
            sections.append('### All 2000–02 Nasdaq S&P 500 Trades (Surviving Yahoo Pool)\n\n' + tbl_trades)

    # ---------- 4. Full 27-Year Run (2000–2026) vs. 20-Year Run (2007–2026) ----------
    comp_rows = []
    for lbl, pools, bench, y0, y1 in [
        ('Nasdaq 2000–26 (27y, sp500-membership)', nq_full, 'QQQ', 2000, 2026),
        ('Nasdaq 2007–26 (20y, sp500-membership)', nq_full, 'QQQ', 2007, 2026),
        ('Nasdaq 2007–26 (20y, spec baseline pool)', nq_ref, 'QQQ', 2007, 2026),
        ('Non-Nasdaq 2000–26 (27y, sp500-membership)', sp_full, 'SPY', 2000, 2026),
        ('Non-Nasdaq 2007–26 (20y, sp500-membership)', sp_full, 'SPY', 2007, 2026),
        ('Non-Nasdaq 2007–26 (20y, spec baseline pool)', sp_ref, 'SPY', 2007, 2026),
    ]:
        ents = get_v2_entries_window(pools, bench, y0, y1, cooldown_cal_days=365)
        r = eval_entries_exit(ents, bench, 'time_days', 548)
        comp_rows.append([
            lbl,
            str(r['n']),
            f"{pct(r['mean_ret'], True)} / {pct(r['med_ret'], True)}",
            f"{r['win']*100:.0f}% / {r['beat']*100:.0f}%",
            f"{pct(r['irr'])} vs {pct(r['b_irr'])} ({pts(r['irr'], r['b_irr'])})",
            f"{pct(r['rot_irr'])} vs {pct(r['b_hold_irr'])} ({pts(r['rot_irr'], r['b_hold_irr'])})",
        ])
    tbl_comp = md_table(
        ['Window & pool (18m exit)', 'Buys', 'Trade ret avg / med', 'Win / Beat idx', 'Held IRR vs idx (edge)', 'Rotate→idx IRR (edge)'],
        comp_rows,
    )
    print('\n=== 4. FULL 27y (2000–26) vs 20y (2007–26) ===\n' + tbl_comp, flush=True)
    sections.append('## 4. Full 27-Year Run (2000–26) vs. 20-Year Baseline (2007–26)\n\n' + tbl_comp)

    # ---------- 5. Survivorship Stress Test (synthetic -90% failures, same-day matched exits) ----------
    stress_rows = []
    for lbl, pools, bench, y0, y1 in [
        ('Nasdaq 2000–02', nq_full, 'QQQ', 2000, 2002),
        ('Nasdaq 2007–26 (baseline)', nq_ref, 'QQQ', 2007, 2026),
        ('Nasdaq 2000–26 (full 27y)', nq_full, 'QQQ', 2000, 2026),
        ('Non-Nasdaq 2007–26 (baseline)', sp_ref, 'SPY', 2007, 2026),
    ]:
        ents = get_v2_entries_window(pools, bench, y0, y1, cooldown_cal_days=365)
        for row in stress_test_survivorship(ents, bench, hold_days=548, loss_pct=-0.90):
            stress_rows.append([
                lbl,
                f"{row['fail_share']*100:.0f}% (+{row['extra_n']} fails)",
                str(row['tot_n']),
                f"{pct(row['mean_ret'], True)} vs {pct(row['b_mean_ret'], True)}",
                f"{pct(row['irr'])} vs {pct(row['b_irr'])} ({pts(row['irr'], row['b_irr'])})",
            ])
    tbl_stress = md_table(
        ['Dataset (18m exit, −90% fail at 9m, same-day bench)', 'Added failure rate', 'Total buys', 'Adj avg ret vs idx', 'Held IRR vs idx (edge)'],
        stress_rows,
    )
    print('\n=== 5. SURVIVORSHIP STRESS TEST ===\n' + tbl_stress, flush=True)
    sections.append('## 5. Survivorship Sensitivity (Adding Synthetic −90% Delisted Failures)\n\n' + tbl_stress)

    # ---------- 6. Empirical Beta & Crash Funding Profile (capital-weighted WLS) ----------
    beta_rows = []
    for lbl, pools, bench, y0, y1 in [
        ('Nasdaq 2007–26 (spec baseline, 57 buys)', nq_ref, 'QQQ', 2007, 2026),
        ('Non-Nasdaq 2007–26 (spec baseline, 172 buys)', sp_ref, 'SPY', 2007, 2026),
        ('Nasdaq 2000–02 (dot-com crash)', nq_full, 'QQQ', 2000, 2002),
        ('Nasdaq 2000–26 (full 27y)', nq_full, 'QQQ', 2000, 2026),
        ('Non-Nasdaq 2000–26 (full 27y)', sp_full, 'SPY', 2000, 2026),
    ]:
        ents = get_v2_entries_window(pools, bench, y0, y1, cooldown_cal_days=365)
        sd = dt.date(y0, 1, 1)
        ed = min(END_DATE, dt.date(y1 + 2, 6, 30)) if y1 == 2002 else END_DATE
        b = compute_beta_and_funding(ents, bench, 548, sd, ed)
        beta_rows.append([
            lbl,
            f"{b['beta']:.2f} (up {b['beta_up']:.2f} / dn {b['beta_dn']:.2f})",
            f"{b['vol_p']*100:.0f}% vs {b['vol_b']*100:.0f}% (R²={b['r2']:.2f})",
            f"{pct(b['mean_ret'], True)} vs {pct(b['beta_explained_ret'], True)} β·idx ({pct(b['residual_ret'], True)} resid)",
            f"{b['max_open']} lots (${b['peak_cash']:,.0f}, {b['max_open_date']})",
            f"{b['worst_mtm_pct']*100:.1f}% ({b['worst_mtm_lots']} lots, {b['worst_mtm_date']})",
        ])
    tbl_beta = md_table(
        ['Pool (18m exit, capital-weighted WLS β)', 'Realized β (up / dn)', 'Ann vol vs idx', 'Avg trade = β·idx + resid*', 'Peak open funding', 'Worst open MTM P/L'],
        beta_rows,
    )

    crash_beta_rows = []
    ents_nq_ref = get_v2_entries_window(nq_ref, 'QQQ', 2007, 2026, cooldown_cal_days=365)
    ents_sp_ref = get_v2_entries_window(sp_ref, 'SPY', 2007, 2026, cooldown_cal_days=365)
    for ulbl, ents, bench in [('Nasdaq (vs QQQ)', ents_nq_ref, 'QQQ'), ('Non-Nasdaq (vs SPY)', ents_sp_ref, 'SPY')]:
        for elbl, sd, ed in [
            ('GFC 2008–10', dt.date(2008, 1, 1), dt.date(2010, 12, 31)),
            ('COVID 2020–21', dt.date(2020, 1, 1), dt.date(2021, 12, 31)),
            ('Bear 2022–24', dt.date(2022, 1, 1), dt.date(2024, 12, 31)),
        ]:
            b = compute_beta_and_funding(ents, bench, 548, sd, ed)
            crash_beta_rows.append([
                f'{ulbl} — {elbl}',
                f"{b['beta']:.2f} (up {b['beta_up']:.2f} / dn {b['beta_dn']:.2f})",
                f"{b['vol_p']*100:.0f}% vs {b['vol_b']*100:.0f}% (R²={b['r2']:.2f})",
                f"{b['max_open']} lots (${b['peak_cash']:,.0f}, {b['max_open_date']})",
                f"{b['worst_mtm_pct']*100:.1f}% ({b['worst_mtm_lots']} lots, {b['worst_mtm_date']})",
            ])
    tbl_crash_beta = md_table(
        ['Crash window (18m exit, capital-weighted WLS β)', 'Realized β (up / dn)', 'Ann vol vs idx', 'Peak open funding', 'Worst open MTM P/L'],
        crash_beta_rows,
    )
    print('\n=== 6. EMPIRICAL BETA & FUNDING PROFILE ===\n' + tbl_beta + '\n\n' + tbl_crash_beta, flush=True)
    sections.append(
        '## 6. Empirical Beta Leverage & Crash Funding Profile\n\n'
        'Daily basket returns are regressed against the benchmark using **capital-weighted WLS** (weighted by '
        'open portfolio value each day so a 29-lot crash day carries 29× the weight of a 1-lot quiet day). '
        '*`β·idx + resid` is a linear trade-level illustration multiplying capital-weighted β by average matched '
        '18-month index return.*\n\n'
        + tbl_beta + '\n\n### Per-Crash Beta & Unrealized Drawdown (2007–26 Baseline)\n\n'
        + tbl_crash_beta
    )

    out_path = OUT_DIR / 'dotcom-2000-test.md'
    out_path.write_text('\n\n'.join(sections) + '\n', encoding='utf-8')
    print(f'\nWrote {out_path}')


if __name__ == '__main__':
    main()
