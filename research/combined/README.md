# One budget, and the leaders list

Studies of the leaders list (the draft drawn by `research/leaders_draft.py`) and of running the dip, the comeback (v1, the app's template) and *Bear markets* on one budget with monthly deposits. Ernest's conclusions are in [research/out/conclusions.md](../out/conclusions.md); the plan built on them is [STL2.md](../STL2.md). They write to the shared `research/out/` and read the prices and list drafts in `research/data/` (see [research/README.md](../README.md)).

## The list

**The list against SPY:** `python research/combined/compare_spy.py` holds the leaders list bought at each period's start against SPY, lump sum and monthly, by IRR (`out/leaders-vs-spy.csv`, `out/leaders-vs-spy.md`).

**The draw against the strategies:** `python research/combined/draw_vs_strategy.py` holds each list alone against SPY and correlates the list's edge with the dip's and the comeback's per period, from the runs in `out/` (`out/draw-vs-strategy.md`).

**Refresh compared:** `python research/combined/refresh_compare.py` puts the fixed, 9-month and 15-month refresh runs on the 6-year periods side by side, with the spread over the periods (`out/refresh-compare.md`).

**The momentum seats:** `python research/combined/momentum_seats.py [--base 6y-refresh12m] [--hold 12]` holds each draw's 10 momentum seats against SPY, the group seats, every member and 2,000 random sets of 10 from the same members (`out/momentum-seats-<base>.md`).

## Sales

**Selling a stock that leaves the list:** `python research/combined/sell_on_leave.py [--tp 30] [--sl 10] [--base 6y-refresh27m]` takes each stock a refresh drops while held, sells it at a take profit or stop loss from its last close before the refresh, and compares the sale (as cash or into SPY) with holding it to the period's end, from the comeback and dip runs in `out/` (`out/sell-on-leave.md` and `.csv`). `--rule lower-highs [--short 40] [--long 110]` sells instead when the 40-day high of the closes is below the 110-day high (`out/sell-on-leave-lower-highs-40-110.md`). `--rule after --months 28` sells a stock still off the list 28 months after it left (`out/sell-on-leave-after-28m.md`). `--base 8y-refresh27m` runs any of them on the 8-year periods (`out/sell-on-leave-8y-*.md`); the periods and budget come from the run's settings.

**The sales by IRR:** `python research/combined/sell_irr.py` pools the stocks each `sell-on-leave*.csv` sold, compares their IRR sold and held, and gives the rate the freed money must earn to match holding (`out/sell-on-leave-irr.md` and `.csv`).

## One budget

**The three on one budget:** `python research/combined/combined.py [--initial 1000] [--monthly 500] [--cap 50] [--cap-comeback 60 (0: no cap)] [--cap-dip 40] [--bear-trade 400] [--bear-topup] [--comeback-topup] [--index-max 80] [--index-min 10] [--index-trend]` runs the dip, the comeback and the bear on one budget with monthly deposits, no strategy above `cap`% of the money put in, with the decided sells (28 months off the list; the bear's old high), against every signal paid, by IRR, with the refused buys and the idle money (`--index-max`: the free money sits in the index strategy, SPY, the Nasdaq and the DAX, with `--index-min`% of the money put in kept for the bear; `--index-trend`: each fund on the Index trend rules, from the runs `combined-runs/trend-<index>`, made with `dotnet run --project research/backtest -- research/settings/trend-indexes-6y.json --set years=20 --set yearsAPeriod=8 --set periodCount=4 --set 'pool=["SPY"]' --name combined-runs/trend-spy` and the same for `^IXIC` and `^GDAXI`) (`out/combined.md`, `combined.csv`, `combined-refused.csv`, `combined-at-work.csv` with the money in each strategy and idle each month; other money or caps add their values to the name, e.g. `combined-1500-350-comeback60.md`). It reads three runs with an unlimited budget, made first:

```bash
U="--set budget=1000000000 --set monthlyLimit=1000000000"
dotnet run --project research/backtest -- research/settings/dip-leaders-8y-refresh27m.json $U --set perTrade=100 --name combined-runs/dip-unlimited
dotnet run --project research/backtest -- research/settings/comeback-leaders-8y-refresh27m.json $U --set perTrade=400 --name combined-runs/comeback-unlimited
dotnet run --project research/backtest -- research/settings/bear-indexes-6y.json $U --set perTrade=100 --set years=20 --set yearsAPeriod=8 --set periodCount=4 --set 'pool=["SPY","^IXIC","^GDAXI"]' --name combined-runs/bear-unlimited
```

**The account's bad years:** `python research/combined/combined_years.py [--runs <run>,<run>]` reads the monthly values of `combined.py` runs (`out/<run>-at-work.csv`) and gives each year's time-weighted return, the worst full year and the largest fall, with SPY and the three indexes for reference (`out/combined-years.md`; by default Index trend against the always-in index, 2,000 to start, cash at 3%).

**The leaders list as the account:** `python research/combined/combined_leaders.py` compares the shared-budget plan with the same deposits in the leaders list (`out/combined-leaders.md`). `python research/combined/leaders_bear.py [--new-money | --signals]` puts the deposits in the list refreshed every 27 months, with the bear paid by selling the list, by new money, or (`--signals`) each bear buy of SPY, the Nasdaq or all 3 as an extra deposit into the list (`out/leaders-bear*.md`). `python research/combined/list_sell.py [--refresh 9,12,15,21,24,27] [--after 12,15,18,21,24,28]` tests when to sell a stock that left the list and how often to draw it again, with the Nasdaq signal's extra deposits (`out/list-sell.md`, `list-sell.csv`). `python research/combined/list_edge.py` runs the chosen setting as one account 2005–2026 against SPY: the yearly excess, beta, a bootstrap, the costs, and Spanish tax on the stocks sold (`out/list-edge.md`); `--exclude <groups>` and `--extra 0` (no Nasdaq extra buys) add `-no-<group>` and `-no-bear` to the name, as in `list_sell.py`; `--bench QQQ` compares with QQQ instead (`-vs-qqq`). `python research/combined/pe_list.py [--size 10]` ranks the leaders at each January draw from 2011 by trailing P/E from the SEC's XBRL company facts (cached under `data/sec`, not committed) and runs the cheapest and dearest `size` as the whole list against the 45 and SPY (`out/pe-list.md`).
