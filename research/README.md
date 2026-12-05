# Research scripts

Strategy tests outside the app: draw the stock lists, build the price dataset, and compare, with CSV and Markdown outputs. Python 3, standard library only (`python3` on the Mac). They follow the backend's rules (membership, symbol map, eligibility, periods) but are studies, not the engine.

| Script | What | Outputs |
| --- | --- | --- |
| `leaders_draft.py` | Draws the leaders draft (`docs/backtest.md`, *The leaders draft*) at each period's start, and writes the price dataset | `out/leaders-draft.csv` (picks), `out/leaders-pools.csv` (every pool member), `out/leaders-draft.md`, and `data/draft.json` for the comparison |
| `compare_spy.py` | The leaders list bought and held against SPY, per period: lump sum and monthly (IRR) | `out/leaders-vs-spy.csv`, `out/leaders-vs-spy.md` |

```bash
python research/leaders_draft.py
python research/compare_spy.py
```

- **Data:** `data/` (gitignored). `data/yahoo/` caches Yahoo's answers (chart and search, one file per symbol), so only the first run downloads (about 1,400 requests, roughly 30 minutes); delete a file to fetch it again. `data/prices/SYMBOL.csv` is the dataset: every member drawable at a period's start, and SPY (`date,open,close,adj,volume`; `adj` is adjusted for splits and dividends, `open` by the same factor, `close` for splits only).
- **Membership:** read from `backend/src/StrategyTradingLab.Api/Backtest/Data/`. `research/industries.csv` gives the industry of a member Yahoo's search no longer lists (the symbols of the backend's `sectors.csv`).
- **Periods:** 16 years in 4-year periods back from today, as the app.
