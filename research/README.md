# Research

Strategy studies outside the app, one folder per study: its scripts, spec, verdict and a README. The shared tools, settings and data are here. Python 3, standard library only (`python3` on the Mac) except `dataset-check/`, which needs DuckDB; `backtest/` runs the app's own engine (.NET 10), so it can't drift from it. Not run by CI.

## Studies

| Study | Folder | Spec | Verdict | Status |
| --- | --- | --- | --- | --- |
| Comeback v2 | [comeback/](comeback/README.md) | [comeback.spec.md](comeback/comeback.spec.md) | The README | Spec settled; not in the app |
| Comeback v1 (the app's template, random lists) | [comeback/](comeback/README.md#comeback-v1-the-apps-template-on-random-lists) | Removed 2026-12-14 | [v1-report.md](comeback/v1-report.md) | Obsolete; its runs still feed *One budget* |
| *Bear markets*: first trade, spread, later trades, the sale | [bear/](bear/README.md) | The app's template | The README, *What it says* | Open: buy on the drop (`ROADMAP.md`) |
| Index trend with a *Bear markets* switch (Trend + Bear) | [trend-bear/](trend-bear/README.md) | [trend-bear.spec.md](trend-bear/trend-bear.spec.md); STL2's [trend.spec.md](trend-bear/trend.spec.md) | [trend-bear-conclusion.md](trend-bear/trend-bear-conclusion.md), [report](trend-bear/trend-bear-report.md) | Open: a guard for long bear markets (`ROADMAP.md`) |
| Leaders | [leaders/](leaders/README.md) | [leaders.spec.md](leaders/leaders.spec.md) | The spec, *Results* | Research only (#327) |
| One budget (dip, comeback, bear) and the leaders list | [combined/](combined/README.md) | Plan: [STL2.md](STL2.md) | [out/conclusions.md](out/conclusions.md) | Plan for STL2 |
| STL2's money model: Trend and Comeback v2 on one budget, the 70% cap | [stl2/](stl2/README.md) | stl2's `docs/stl2-plan.md` | The README, *What it says* | No cap, 3% a trade (min 300), alerts at 30/50/70% and 25% in 6m, plus a pause switch (Ernest, 2026-12-16–17) |
| Dataset check: the saved QuantConnect runs repeated on `market-data` (EODHD, delisted stocks included) and Yahoo | [dataset-check/](dataset-check/README.md) | | The README, *What it says* | Done: `market-data` matches QuantConnect; Yahoo flatters Comeback |

Outputs: the shared tools and the scripts of `combined/`, `leaders/`, `bear/bear_sell.py`, `comeback/nasdaq_draws.py` and `trend-bear/trend_*.py` write to `out/`. `comeback/` (v2) and `trend-bear/`'s first study (`study.py`, `periods.py`) keep their results in their folder.

## Shared tools

| Tool | What | Outputs |
| --- | --- | --- |
| `leaders_draft.py` | Draws the leaders draft (`docs/backtest.md`, *The leaders draft*) at each period's start, and writes the price dataset | `out/leaders-draft.csv` (picks), `out/leaders-pools.csv` (every pool member), `out/leaders-draft.md`, and `data/draft.json` |
| `index_tests.py` | A template on 9 world indexes, each alone, against the same index monthly; the settings list the lines (`settings/bear-indexes.json`, `settings/trend-indexes.json`) | `out/<settings>.{md,csv}`, runs in `out/<settings>-runs/` |
| `stl_data.py` | Shared helpers: the backend's S&P 500 membership, Yahoo prices (cached), periods, IRR (`xirr`) and Spanish tax | |
| `backtest/` | A template's rules through the app's `BacktestSimulator` and `TemplateRules`, with the settings in a JSON file | `out/<name>.md`, `<name>-periods.csv`, `<name>-stocks.csv`, `<name>-trades.csv` |

```bash
python research/leaders_draft.py
python research/leaders_draft.py --length 6 --step 4 --count 5   # 6-year periods 2 years apart: leaders-draft-6y.*, data/draft-6y.json
python research/leaders_draft.py --step-months 18 --count 12   # 4-year periods starting every 18 months: leaders-draft-18m.*, data/draft-18m.json
python research/leaders_draft.py --length 6 --step 4 --count 5 --refresh-months 9   # the list drawn again every 9 months: data/draft-6y-refresh9m.json
python research/leaders_draft.py --length 8 --step 4 --count 4 --refresh-months 15   # 8-year periods, drawn again every 15 months: data/draft-8y-refresh15m.json
python research/leaders_draft.py --length 8 --step 4 --count 4 --refresh-months 9    # and 12, 21, 24, 27: data/draft-8y-refresh<N>m.json (research/combined/list_sell.py)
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

- `yahoo-dataset/` holds the committed Yahoo daily prices and sectors (`prices/<SYMBOL>.csv.gz` and `symbols.csv`) for every S&P 500 member since 2006 (point in time, filtered by membership overlap and Wikipedia name matching) plus `SPY`, `QQQ`, `^GDAXI` and `EURUSD=X`, from 2003-01-01 ([yahoo-dataset/README.md](yahoo-dataset/README.md)). `stl_data.py`'s `chart()` and `search()` read it first, so new sessions run without downloading from Yahoo. Refresh with `python3 research/stl2/fetch.py --refresh`.
- `data/` holds the list drafts (`draft-6y*`, `draft-8y*` and `draft-18m*.json` are committed; `draft.json` and `nasdaq_draws.py`'s are not) and any extra downloads not in `yahoo-dataset/`, which are not committed: `data/yahoo/` caches raw Yahoo answers (chart and search, one file per symbol).
- `data/prices/SYMBOL.csv` is the dataset written by `leaders_draft.py` for the .NET backtest: every member drawable at a period's start, and SPY (`date,open,high,low,close,adj,volume`; `adj` is adjusted for splits and dividends, `open`, `high` and `low` by the same factor, `close` for splits only). The backtest reads `adj` as the close, as the app does.
- **Membership:** read from `backend/src/StrategyTradingLab.Api/Backtest/Data/`. `industries.csv` gives the industry of a member Yahoo's search no longer lists (the symbols of the backend's `sectors.csv`).
- **Periods:** 20 years in 4-year periods back from the last price (the app uses 16; 2007–10 adds the financial crisis). Prices from 2005.

**Overlapping periods:** a settings file with `"periodStep"` and `"periodCount"` runs that many periods of `yearsAPeriod` years, starting `periodStep` years (or `"periodStepMonths"` months) apart, the last one starting in January and ending at the last price; `"draft": "draft-6y.json"` picks their leaders (e.g. `settings/comeback-leaders-6y.json`, or `-18m.json` for 12 starts every 18 months). `"refreshMonths"` draws the list again every N months of a period: a stock off the list is no longer watched but its holding is kept (`settings/*-6y-refresh9m.json`).
