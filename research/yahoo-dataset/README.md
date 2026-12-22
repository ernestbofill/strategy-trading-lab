# Committed Yahoo dataset

Daily prices and Yahoo sectors for every point-in-time S&P 500 member since 2006 plus the STL2 funds (`SPY`, `QQQ`, `^GDAXI`, `EURUSD=X`), from `2003-01-01` to `2026-12-17`. Committed so research scripts and new sessions run offline without re-downloading ~1,500 Yahoo requests.

`research/stl_data.py`'s `chart()` and `search()` read this folder first (for `since >= 2003-01-01`).

## How it is built and filtered

Built by `python3 research/stl2/fetch.py --refresh` from `backend/src/StrategyTradingLab.Api/Backtest/Data/`:

1. **Point-in-time membership (`sp500-membership.csv` + `symbol-map.csv`):** uses historical S&P 500 membership rather than today's constituents, so fallen angels that stayed listed or OTC on Yahoo (such as `FMCC`, `FNMA`, `MTG`, `DDS`, `MTW`, `UIS`) are included and renamed companies (`FB` → `META`, `ANTM` → `ELV`, `BK` → `BNY`, etc.) map to their current ticker.
2. **Reused-ticker filtering (Wikipedia + overlap checks):**
   - `symbol-map.csv` excludes known reused tickers (`S`, `BBBY`, `SHLD`, etc.).
   - Any symbol whose Yahoo bars do not overlap its post-2006 S&P 500 membership span is excluded (`status=no_overlap`), catching later ETFs and IPOs that reused old tickers.
   - Symbols without a `symbol-map.csv` row are checked against Wikipedia's company name (`wikipedia-current.csv` / `wikipedia-changes.csv` via `stl_data.names_match`), excluding overlapping collisions (`KG`, `SII`; `status=name_differs:...`).
   - Known pre-Wikipedia overlapping collision (`CCU`: Clear Channel vs. Compañía Cervecerías Unidas) is excluded (`status=reused_pre_wiki:...`).
   - `SITC` (Developers Diversified until 2009) is excluded: its `adj` jumps 236% on 2009-03-10 while the close rises 32% (`status=bad_adjusted:...`).
   - Recently delisted tickers where Yahoo dropped history to fewer than 30 bars are excluded (`status=too_short`).

**Remaining survivorship bias:** Yahoo keeps no history for about 250 delisted/bankrupt/acquired former members (Lehman, Bear Stearns, Washington Mutual, SVB, First Republic, etc.). Those stay in `symbols.csv` with `bars=0` and `status=no_prices` so `chart()` returns `[]` immediately without hitting the network. For survivorship-free verification, use QuantConnect (`research/stl2/qc_stl2.py`).

## Files

- `symbols.csv`: 958 symbols, 30 of them old tickers the map no longer resolves (`symbol,name,first,last,bars,sector,industry,status`): 635 `ok` (631 stocks + 4 funds), 275 `no_prices`, 37 `no_overlap`, 7 `too_short`, 2 `name_differs` (`KG`, `SII`), 1 `reused_pre_wiki` (`CCU`), 1 `bad_adjusted` (`SITC`).
- `prices/<SYMBOL>.csv.gz`: 635 gzipped CSVs (`date,open,close,adj,volume`, 6 significant digits, `mtime=0`, ~48 MB total). `adj` is split- and dividend-adjusted close; `open` is adjusted by the same factor (`adj / close`); `close` is split-adjusted close. `DHR`, `XRX` and `ABT` have `adj` and `open` corrected before a spin-off Yahoo counts twice (`stl_data.COUNTED_TWICE`). Intraday `high` and `low` are omitted to save ~20 MB (no research script uses them); `stl_data.chart()` fills them as `max`/`min(open, adj)` for schema compatibility.

## Refreshing

After the membership or the symbol map changed, download the symbols the dataset lacks or holds without prices, up to its last day (the ones with prices stay as they are):

```bash
python3 research/stl2/fetch.py --missing
```

For newer prices, delete `research/data/yahoo/` (to pull newer bars from Yahoo) and run:

```bash
python3 research/stl2/fetch.py --refresh
```
