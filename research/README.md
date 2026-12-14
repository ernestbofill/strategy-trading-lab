# Research scripts

Strategy tests outside the app: draw the stock lists, build the price dataset, run the strategies, with CSV and Markdown outputs in `out/`. The data scripts are Python 3, standard library only (`python3` on the Mac). The strategy tests run the app's own engine and backtest (.NET 10), so they can't drift from it.

Two studies are separate subfolders, each with its own scripts, results and README:

- [research-comeback/](research-comeback/README.md): Comeback v2, its spec (`comeback.spec.md`) and the tests behind it. Its own engine and price cache, not the app's backtest.
- [research-bear/](research-bear/README.md): *Bear markets*' first trade, spread and later trades.

| Tool | What | Outputs |
| --- | --- | --- |
| `leaders_draft.py` | Draws the leaders draft (`docs/backtest.md`, *The leaders draft*) at each period's start, and writes the price dataset | `out/leaders-draft.csv` (picks), `out/leaders-pools.csv` (every pool member), `out/leaders-draft.md`, and `data/draft.json` |
| `compare_spy.py` | The leaders list bought and held against SPY, per period: lump sum and monthly (IRR) | `out/leaders-vs-spy.csv`, `out/leaders-vs-spy.md` |
| `index_tests.py` | A template on 9 world indexes, each alone, against the same index monthly; the settings list the lines (`settings/bear-indexes.json`, `settings/trend-indexes.json`) | `out/<settings>.{md,csv}`, runs in `out/<settings>-runs/` |
| `backtest/` | A template's rules through the app's `BacktestSimulator` and `TemplateRules`, with the settings in a JSON file | `out/<name>.md`, `<name>-periods.csv`, `<name>-stocks.csv`, `<name>-trades.csv` |

```bash
python research/leaders_draft.py
python research/leaders_draft.py --length 6 --step 4 --count 5   # 6-year periods 2 years apart: leaders-draft-6y.*, data/draft-6y.json
python research/leaders_draft.py --step-months 18 --count 12   # 4-year periods starting every 18 months: leaders-draft-18m.*, data/draft-18m.json
python research/leaders_draft.py --length 6 --step 4 --count 5 --refresh-months 9   # the list drawn again every 9 months: data/draft-6y-refresh9m.json
python research/leaders_draft.py --length 8 --step 4 --count 4 --refresh-months 15   # 8-year periods, drawn again every 15 months: data/draft-8y-refresh15m.json
python research/leaders_draft.py --length 8 --step 4 --count 4 --refresh-months 9    # and 12, 21, 24, 27: data/draft-8y-refresh<N>m.json (research/list_sell.py)
python research/compare_spy.py
python research/index_tests.py research/settings/bear-indexes.json
dotnet run --project research/backtest -- research/settings/dip-leaders.json
```

## Settings

One JSON file per test in `settings/`; the output takes the file's name. Copy one to keep a variant, or change a value for one run:

```bash
dotnet run --project research/backtest -- research/settings/dip-leaders.json --set budget=60000 --set rules.zoneEndPct=20 --name dip-zone20
```

| Key | Means | In the app |
| --- | --- | --- |
| `template` | `dip`, `comeback`, `bear`, `trend` | The template |
| `pool` | `leaders` (45), `groups` (the 35 group leaders, no momentum seats), `all` (every drawable member), or a list of symbols in `data/prices` | Stocks |
| `years`, `yearsAPeriod` | 20 and 4: 2007–10 to 2023–26 | Years, Years a period |
| `budget`, `perTrade`, `tradesAStock`, `monthlyLimit` | The money; `perTrade` null for all in (*Index trend*) | Budget, Per trade, Trades a stock, Each month at most |
| `feePct`, `spreadPct` | Costs of each trade | Fee %, Spread % |
| `seed` | Orders a day's signals when money is short | The draw's seed |
| `rules` | The template's params, as stored on a strategy (`backend/.../Templates/TemplateParams.cs`); a missing one takes the engine's default | Advanced settings |

Dollars, not euros: the tool runs with no exchange rate.

## Data

- `data/` (gitignored). `data/yahoo/` caches Yahoo's answers (chart and search, one file per symbol), so only the first run downloads (about 1,400 requests, roughly 30 minutes); delete a file to fetch it again.
- `data/prices/SYMBOL.csv` is the dataset: every member drawable at a period's start, and SPY (`date,open,high,low,close,adj,volume`; `adj` is adjusted for splits and dividends, `open`, `high` and `low` by the same factor, `close` for splits only). The backtest reads `adj` as the close, as the app does.
- **Membership:** read from `backend/src/StrategyTradingLab.Api/Backtest/Data/`. `industries.csv` gives the industry of a member Yahoo's search no longer lists (the symbols of the backend's `sectors.csv`).
- **Periods:** 20 years in 4-year periods back from the last price (the app uses 16; 2007–10 adds the financial crisis). Prices from 2005.

**Overlapping periods:** a settings file with `"periodStep"` and `"periodCount"` runs that many periods of `yearsAPeriod` years, starting `periodStep` years (or `"periodStepMonths"` months) apart, the last one starting in January and ending at the last price; `"draft": "draft-6y.json"` picks their leaders (e.g. `settings/comeback-leaders-6y.json`, or `-18m.json` for 12 starts every 18 months). `"refreshMonths"` draws the list again every N months of a period: a stock off the list is no longer watched but its holding is kept (`settings/*-6y-refresh9m.json`).

**The draw against the strategies:** `python research/draw_vs_strategy.py` holds each list alone against SPY and correlates the list's edge with the dip's and the comeback's per period, from the runs in `out/` (`out/draw-vs-strategy.md`).

**Refresh compared:** `python research/refresh_compare.py` puts the fixed, 9-month and 15-month refresh runs on the 6-year periods side by side, with the spread over the periods (`out/refresh-compare.md`).

**Selling a stock that leaves the list:** `python research/sell_on_leave.py [--tp 30] [--sl 10] [--base 6y-refresh27m]` takes each stock a refresh drops while held, sells it at a take profit or stop loss from its last close before the refresh, and compares the sale (as cash or into SPY) with holding it to the period's end, from the comeback and dip runs in `out/` (`out/sell-on-leave.md` and `.csv`). `--rule lower-highs [--short 40] [--long 110]` sells instead when the 40-day high of the closes is below the 110-day high (`out/sell-on-leave-lower-highs-40-110.md`). `--rule after --months 28` sells a stock still off the list 28 months after it left (`out/sell-on-leave-after-28m.md`). `--base 8y-refresh27m` runs any of them on the 8-year periods (`out/sell-on-leave-8y-*.md`); the periods and budget come from the run's settings.

**Leaders review:** `python3 research/research-comeback/fetch_data.py` (once, caches prices), then `python3 research/leaders_review.py`: risk, beta, tax, buy thresholds and pools for `leaders.spec.md` (`out/leaders-review.md`). `qc_leaders.py` runs the same rules in QuantConnect Cloud on the official `QQQ`, `QQQ ∩ SPY` and `SPY` holdings with delisted stocks (paste into a QuantConnect project; how to run is at its top).

**The comeback on random Nasdaq lists:** `python research/nasdaq_draws.py [--draws 5] [--size 20] [--per-trade 200]` draws random lists from each period's S&P 500 members listed on the Nasdaq, runs the comeback with every signal paid, and compares it with the list bought at the period's start and with QQQ (`out/comeback-nasdaq-draws.md`); `--edge 10` keeps only lists that end 10% above the period's average member, drawing again otherwise (`out/comeback-nasdaq-draws-edge10.md`). `--repeat` lets a stock buy again: a comeback ends with its trade, and a new 30% fall from the highest close since then, below the SMA 200, followed by a new turn, buys again (the backtest's `"repeat": true`; `out/comeback-nasdaq-draws[-edge10]-repeat.md`); `--cap 4` caps the comebacks a stock). `--market other` draws from the S&P 500 members not listed on the Nasdaq instead and compares with SPY (`out/comeback-sp500x-draws*.md`). This is Comeback v1, whose spec and verdict were removed on 2026-12-14 (in git history); Comeback v2 is in [research-comeback/](research-comeback/README.md).

**The momentum seats:** `python research/momentum_seats.py [--base 6y-refresh12m] [--hold 12]` holds each draw's 10 momentum seats against SPY, the group seats, every member and 2,000 random sets of 10 from the same members (`out/momentum-seats-<base>.md`).

**Index trend with deposits:** `python research/trend_deposits.py [--cash-rate 3]` runs 3,000 + 500 a month in QQQ and SPY, always in against the Index trend rules (cash at the rate while out), with Spanish tax (`out/trend-deposits.md`). `python research/trend_bear.py` tests the Trend + Bear rules of `trend-bear.spec.md` on QQQ and the DAX against always in, 5-year periods from 1999, cash at `--cash-rate` (3%), with and without a 20% tax paid each July (`out/trend-bear.md`, the trades in `trend-bear-trades.csv`). `python research/trend_bear_tests.py` tests its parts (trend only), SPY and the Nikkei, one account from 1999, and each rule's value one at a time (`out/trend-bear-tests.md`); the verdict is in `trend-bear-conclusion.md`. STL2's Trend (Trend only, its funds and weights, one trend share per fund) is in `trend.spec.md`.

**The sales by IRR:** `python research/sell_irr.py` pools the stocks each `sell-on-leave*.csv` sold, compares their IRR sold and held, and gives the rate the freed money must earn to match holding (`out/sell-on-leave-irr.md` and `.csv`).

**Selling the Bear markets buys:** `python research/bear_sell.py [--settings bear-indexes-6y] [--only SPY,^IXIC,^KS11,^GDAXI] [--sma 200] [--above 3]` takes each period's bear buys from `out/<settings>-runs/` (run `index_tests.py` first), makes them a sell candidate once the index closes back at the drop's peak, and compares two exits with holding to the period's end, by IRR and in money: sold at once, or at the first close below the SMA 200 + 3% (`out/bear-sell-6y[-<indexes>].md` and `.csv`).

**The three on one budget:** `python research/combined.py [--initial 1000] [--monthly 500] [--cap 50] [--cap-comeback 60 (0: no cap)] [--cap-dip 40] [--bear-trade 400] [--bear-topup] [--comeback-topup] [--index-max 80] [--index-min 10] [--index-trend]` runs the dip, the comeback and the bear on one budget with monthly deposits, no strategy above `cap`% of the money put in, with the decided sells (28 months off the list; the bear's old high), against every signal paid, by IRR, with the refused buys and the idle money (`--index-max`: the free money sits in the index strategy, SPY, the Nasdaq and the DAX, with `--index-min`% of the money put in kept for the bear; `--index-trend`: each fund on the Index trend rules, from the runs `combined-runs/trend-<index>`, made with `dotnet run --project research/backtest -- research/settings/trend-indexes-6y.json --set years=20 --set yearsAPeriod=8 --set periodCount=4 --set 'pool=["SPY"]' --name combined-runs/trend-spy` and the same for `^IXIC` and `^GDAXI`) (`out/combined.md`, `combined.csv`, `combined-refused.csv`, `combined-at-work.csv` with the money in each strategy and idle each month; other money or caps add their values to the name, e.g. `combined-1500-350-comeback60.md`). It reads three runs with an unlimited budget, made first:

```bash
U="--set budget=1000000000 --set monthlyLimit=1000000000"
dotnet run --project research/backtest -- research/settings/dip-leaders-8y-refresh27m.json $U --set perTrade=100 --name combined-runs/dip-unlimited
dotnet run --project research/backtest -- research/settings/comeback-leaders-8y-refresh27m.json $U --set perTrade=400 --name combined-runs/comeback-unlimited
dotnet run --project research/backtest -- research/settings/bear-indexes-6y.json $U --set perTrade=100 --set years=20 --set yearsAPeriod=8 --set periodCount=4 --set 'pool=["SPY","^IXIC","^GDAXI"]' --name combined-runs/bear-unlimited
```

**The account's bad years:** `python research/combined_years.py [--runs <run>,<run>]` reads the monthly values of `combined.py` runs (`out/<run>-at-work.csv`) and gives each year's time-weighted return, the worst full year and the largest fall, with SPY and the three indexes for reference (`out/combined-years.md`; by default Index trend against the always-in index, 2,000 to start, cash at 3%).

**The leaders list as the account:** `python research/combined_leaders.py` compares the shared-budget plan with the same deposits in the leaders list (`out/combined-leaders.md`). `python research/leaders_bear.py [--new-money | --signals]` puts the deposits in the list refreshed every 27 months, with the bear paid by selling the list, by new money, or (`--signals`) each bear buy of SPY, the Nasdaq or all 3 as an extra deposit into the list (`out/leaders-bear*.md`). `python research/list_sell.py [--refresh 9,12,15,21,24,27] [--after 12,15,18,21,24,28]` tests when to sell a stock that left the list and how often to draw it again, with the Nasdaq signal's extra deposits (`out/list-sell.md`, `list-sell.csv`). `python research/list_edge.py` runs the chosen setting as one account 2005–2026 against SPY: the yearly excess, beta, a bootstrap, the costs, and Spanish tax on the stocks sold (`out/list-edge.md`); `--exclude <groups>` and `--extra 0` (no Nasdaq extra buys) add `-no-<group>` and `-no-bear` to the name, as in `list_sell.py`; `--bench QQQ` compares with QQQ instead (`-vs-qqq`). `python research/pe_list.py [--size 10]` ranks the leaders at each January draw from 2011 by trailing P/E from the SEC's XBRL company facts (cached under `data/sec`, not committed) and runs the cheapest and dearest `size` as the whole list against the 45 and SPY (`out/pe-list.md`).

**The Leaders strategy:** `leaders.spec.md` defines the settled buy, repeat, and sell rules (`stock_12m >= 70% + max(0, QQQ_12m)`, `15%–25%` below the 52-week high, sell `RS 12m < −25%`, repeat every ≥252 trading days, `QQQ` candidate pool). `python research/leaders_study.py` sweeps gain thresholds, pullback zones, SMA floors and index filters on Nasdaq-listed S&P 500 stocks and out of sample on non-Nasdaq S&P 500 (`out/leaders-study.md`). `python research/leaders_exits_rs.py` tests relative-strength entries and short-term exits (`out/leaders-exits-rs.md`). `python research/leaders_long_exits.py` measures the 20-year holding-year momentum decay curve and short- vs long-term exits (`out/leaders-long-exits.md`). `python research/leaders_reentry.py` tests `Leaves S&P 500` + `SMA 200` exits, re-entry after exit and repeat buys on new `+70%` legs (`out/leaders-reentry.md`). `python research/compare_leaders_comeback.py` compares `Leaders`, `Comeback v2` (252-trading-day cooldown and until-sell contender), and the `Combined` book side by side on trade quality, outlier risk, spread over time/stocks/sectors, and annualized IRR (`out/leaders-vs-comeback.md`).
