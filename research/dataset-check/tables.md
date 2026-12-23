# Comeback and Leaders: QuantConnect against the local datasets

Made by `compare.py`: 2010-01-01 to 2026-09-15. The rules and sources are in its docstring.

## Comeback

### S&P 500, sold after 12 months

| Source | Buys (delisted) | Average / median | Index average | IRR vs index (edge) |
|---|---|---|---|---|
| QuantConnect | 108 (5) | +94.9% / +88.2% | +40.6% | 41.2% vs 31.6% (+9.6) |
| market-data | 107 (5) | +94.0% / +88.5% | +40.2% | 39.7% vs 31.6% (+8.0) |
| yahoo-dataset | 86 (0) | +108.8% / +100.0% | +42.7% | 52.9% vs 33.8% (+19.0) |

### S&P 500, sold after 18 months

| Source | Buys (delisted) | Average / median | Index average | IRR vs index (edge) |
|---|---|---|---|---|
| QuantConnect | 108 (7) | +106.9% / +89.3% | +57.3% | 41.5% vs 29.7% (+11.8) |
| market-data | 107 (7) | +107.4% / +88.5% | +56.7% | 38.8% vs 29.6% (+9.2) |
| yahoo-dataset | 86 (0) | +123.4% / +95.2% | +60.4% | 56.6% vs 31.2% (+25.3) |

### S&P 500, sold after 24 months

| Source | Buys (delisted) | Average / median | Index average | IRR vs index (edge) |
|---|---|---|---|---|
| QuantConnect | 108 (8) | +133.9% / +90.8% | +63.2% | 37.0% vs 25.8% (+11.2) |
| market-data | 107 (8) | +133.0% / +88.6% | +62.8% | 34.9% vs 25.9% (+8.9) |
| yahoo-dataset | 86 (0) | +149.1% / +105.1% | +66.4% | 43.7% vs 26.6% (+17.1) |

### S&P 500, sold after 36 months

| Source | Buys (delisted) | Average / median | Index average | IRR vs index (edge) |
|---|---|---|---|---|
| QuantConnect | 108 (9) | +131.7% / +79.4% | +64.1% | 28.7% vs 19.2% (+9.5) |
| market-data | 107 (10) | +133.8% / +78.9% | +64.3% | 28.6% vs 19.4% (+9.2) |
| yahoo-dataset | 86 (0) | +147.7% / +85.9% | +67.2% | 31.4% vs 18.9% (+12.5) |

Buys and average return by year (18 months):

| Year | QuantConnect | market-data | yahoo-dataset |
|---|---|---|---|
| 2010 | 1, +128.5% | 1, +128.4% | 1, +128.4% |
| 2011 | 6, +17.6% | 6, +0.0% | 3, +31.6% |
| 2012 | 3, +52.0% | 3, +48.7% | 1, +175.7% |
| 2018 | 1, -97.3% | 1, -97.3% | 0 |
| 2019 | 4, -10.8% | 4, -10.4% | 4, -10.4% |
| 2020 | 58, +166.9% | 56, +171.4% | 48, +172.1% |
| 2022 | 24, +33.0% | 24, +31.8% | 19, +45.4% |
| 2023 | 6, +36.8% | 7, +58.2% | 5, +108.4% |
| 2025 | 5, +120.1% | 5, +117.0% | 5, +117.0% |

### Nasdaq-100, sold after 12 months

| Source | Buys (delisted) | Average / median | Index average | IRR vs index (edge) |
|---|---|---|---|---|
| QuantConnect | 31 (0) | +33.3% / +29.6% | +26.3% | 18.9% vs 25.5% (-6.6) |
| market-data | 32 (0) | +30.7% / +15.2% | +26.5% | 18.4% vs 25.6% (-7.2) |

### Nasdaq-100, sold after 18 months

| Source | Buys (delisted) | Average / median | Index average | IRR vs index (edge) |
|---|---|---|---|---|
| QuantConnect | 31 (0) | +38.7% / +17.0% | +46.2% | 20.3% vs 24.4% (-4.1) |
| market-data | 32 (0) | +36.1% / +11.3% | +45.8% | 19.9% vs 24.4% (-4.5) |

### Nasdaq-100, sold after 24 months

| Source | Buys (delisted) | Average / median | Index average | IRR vs index (edge) |
|---|---|---|---|---|
| QuantConnect | 31 (0) | +63.0% / +3.8% | +62.8% | 26.2% vs 25.0% (+1.2) |
| market-data | 32 (0) | +59.3% / +2.9% | +62.3% | 25.8% vs 25.0% (+0.8) |

### Nasdaq-100, sold after 36 months

| Source | Buys (delisted) | Average / median | Index average | IRR vs index (edge) |
|---|---|---|---|---|
| QuantConnect | 31 (0) | +86.9% / +14.9% | +83.2% | 30.2% vs 22.6% (+7.6) |
| market-data | 32 (0) | +81.5% / +13.5% | +83.6% | 29.8% vs 22.6% (+7.2) |

Buys and average return by year (18 months):

| Year | QuantConnect | market-data |
|---|---|---|
| 2011 | 3, +0.6% | 3, +0.7% |
| 2016 | 2, +89.7% | 2, +89.7% |
| 2019 | 1, +21.7% | 1, +21.7% |
| 2020 | 4, +120.7% | 4, +120.8% |
| 2022 | 18, +28.0% | 18, +28.3% |
| 2023 | 1, -9.4% | 2, -28.6% |
| 2025 | 2, +9.2% | 2, +9.2% |

### Nasdaq-100 ∩ S&P 500, sold after 12 months

| Source | Buys (delisted) | Average / median | Index average | IRR vs index (edge) |
|---|---|---|---|---|
| QuantConnect | 17 (0) | +64.0% / +85.5% | +36.4% | 26.2% vs 32.3% (-6.1) |
| market-data | 17 (0) | +64.3% / +85.5% | +36.3% | 26.3% vs 32.3% (-6.0) |

### Nasdaq-100 ∩ S&P 500, sold after 18 months

| Source | Buys (delisted) | Average / median | Index average | IRR vs index (edge) |
|---|---|---|---|---|
| QuantConnect | 17 (0) | +67.8% / +61.9% | +57.9% | 24.5% vs 29.2% (-4.7) |
| market-data | 17 (0) | +68.1% / +62.1% | +57.5% | 24.6% vs 29.2% (-4.6) |

### Nasdaq-100 ∩ S&P 500, sold after 24 months

| Source | Buys (delisted) | Average / median | Index average | IRR vs index (edge) |
|---|---|---|---|---|
| QuantConnect | 17 (0) | +99.6% / +41.0% | +71.4% | 28.1% vs 27.8% (+0.3) |
| market-data | 17 (0) | +100.0% / +41.3% | +71.1% | 28.2% vs 27.8% (+0.4) |

### Nasdaq-100 ∩ S&P 500, sold after 36 months

| Source | Buys (delisted) | Average / median | Index average | IRR vs index (edge) |
|---|---|---|---|---|
| QuantConnect | 17 (0) | +107.0% / +57.5% | +87.7% | 21.6% vs 23.1% (-1.5) |
| market-data | 17 (0) | +107.1% / +57.5% | +87.3% | 21.6% vs 23.1% (-1.5) |

Buys and average return by year (18 months):

| Year | QuantConnect | market-data |
|---|---|---|
| 2011 | 1, -58.3% | 1, -58.3% |
| 2016 | 2, +89.7% | 2, +89.7% |
| 2019 | 1, +21.7% | 1, +21.7% |
| 2020 | 4, +120.7% | 4, +120.8% |
| 2022 | 8, +54.7% | 8, +55.2% |
| 2025 | 1, +90.0% | 1, +90.1% |

## Leaders

### S&P 500

| Source | Buys (delisted) | Average / median | Index average | IRR vs index (edge) |
|---|---|---|---|---|
| QuantConnect | 243 (2) | +35.1% / +0.1% | +23.0% | 14.0% vs 13.5% (+0.5) |
| market-data | 242 (2) | +35.0% / +0.1% | +23.0% | 14.0% vs 13.5% (+0.5) |
| yahoo-dataset | 199 (0) | +36.8% / +0.3% | +22.5% | 13.9% vs 13.4% (+0.5) |

Buys and average return by year:

| Year | QuantConnect | market-data | yahoo-dataset |
|---|---|---|---|
| 2010 | 75, +44.8% | 75, +44.4% | 54, +41.9% |
| 2011 | 8, +20.0% | 8, +19.9% | 6, -11.7% |
| 2013 | 5, +6.2% | 5, +6.3% | 4, +8.1% |
| 2014 | 8, +30.5% | 8, +30.2% | 6, +36.5% |
| 2015 | 2, +32.9% | 2, +33.0% | 2, +34.3% |
| 2016 | 5, +82.0% | 5, +82.2% | 3, +151.4% |
| 2017 | 8, +1.2% | 8, +1.2% | 6, +8.5% |
| 2018 | 5, +9.1% | 5, +9.0% | 5, +9.0% |
| 2019 | 1, -14.2% | 1, -14.2% | 0 |
| 2020 | 5, +13.6% | 5, +13.6% | 5, +13.6% |
| 2021 | 44, +23.0% | 43, +23.9% | 36, +28.9% |
| 2022 | 16, -4.4% | 16, -4.8% | 12, +0.1% |
| 2023 | 6, +150.2% | 6, +147.6% | 6, +147.6% |
| 2024 | 9, +24.4% | 9, +24.8% | 9, +24.8% |
| 2025 | 19, +86.7% | 19, +85.0% | 19, +85.0% |
| 2026 | 27, +16.1% | 27, +16.2% | 26, +16.5% |

### Nasdaq-100

| Source | Buys (delisted) | Average / median | Index average | IRR vs index (edge) |
|---|---|---|---|---|
| QuantConnect | 89 (0) | +70.3% / +5.7% | +33.7% | 22.1% vs 18.4% (+3.7) |
| market-data | 94 (1) | +67.4% / +6.0% | +33.1% | 22.0% vs 18.4% (+3.6) |

Buys and average return by year:

| Year | QuantConnect | market-data |
|---|---|---|
| 2010 | 15, +70.4% | 15, +71.4% |
| 2011 | 4, +28.7% | 4, +28.8% |
| 2012 | 1, +119.4% | 1, +119.4% |
| 2013 | 1, +59.4% | 1, +55.1% |
| 2014 | 5, +47.4% | 5, +47.4% |
| 2015 | 1, -5.4% | 1, -5.3% |
| 2016 | 2, +107.4% | 2, +107.4% |
| 2017 | 3, +27.1% | 3, +26.9% |
| 2018 | 3, -10.2% | 3, -10.2% |
| 2019 | 4, +100.3% | 4, +100.4% |
| 2020 | 6, +328.2% | 6, +330.1% |
| 2021 | 14, +36.4% | 15, +34.2% |
| 2022 | 3, -32.3% | 3, -32.2% |
| 2023 | 3, +225.2% | 3, +220.4% |
| 2024 | 4, +26.6% | 4, +26.7% |
| 2025 | 9, +65.5% | 10, +60.3% |
| 2026 | 11, +23.1% | 14, +22.0% |

### Nasdaq-100 ∩ S&P 500

| Source | Buys (delisted) | Average / median | Index average | IRR vs index (edge) |
|---|---|---|---|---|
| QuantConnect | 51 (0) | +105.3% / +28.8% | +38.5% | 25.4% vs 18.8% (+6.6) |
| market-data | 54 (0) | +102.3% / +30.2% | +36.7% | 25.5% vs 18.8% (+6.6) |

Buys and average return by year:

| Year | QuantConnect | market-data |
|---|---|---|
| 2010 | 7, +96.5% | 7, +96.3% |
| 2011 | 3, +26.3% | 3, +26.3% |
| 2014 | 3, +67.8% | 3, +67.7% |
| 2015 | 1, -5.4% | 1, -5.3% |
| 2016 | 1, +223.2% | 1, +223.2% |
| 2017 | 3, +27.1% | 3, +26.9% |
| 2018 | 2, -8.9% | 2, -9.0% |
| 2019 | 2, +60.2% | 2, +60.4% |
| 2020 | 3, +565.1% | 3, +568.8% |
| 2021 | 6, +112.0% | 6, +112.8% |
| 2022 | 1, -2.5% | 1, -2.6% |
| 2023 | 2, +347.6% | 2, +340.5% |
| 2024 | 3, +24.1% | 3, +24.2% |
| 2025 | 7, +89.4% | 7, +89.3% |
| 2026 | 7, +36.3% | 10, +40.9% |

## Lots delisted within 18 months (Comeback, S&P 500)

| Ticker | QuantConnect | market-data | yahoo-dataset |
|---|---|---|---|
| CHK | -97.3% | -97.3% | – |
| CXO | +76.4% | +76.3% | – |
| DISH | -61.1% | -61.1% | – |
| FRC | -93.9% | -88.2% | – |
| NBL | +41.3% | +41.3% | – |
| SBNY | -49.7% | -46.1% | – |
| SIVB | -54.8% | -54.8% | – |

## Members without prices on the first trading day of the year

| Year | market-data, S&P 500 | yahoo-dataset, S&P 500 | market-data, Nasdaq-100 | market-data, Nasdaq-100 ∩ S&P 500 |
|---|---|---|---|---|
| 2010 | 7 of 500 | 162 of 500 | 0 of 100 | 0 of 70 |
| 2011 | 5 of 500 | 152 of 500 | 0 of 100 | 0 of 75 |
| 2012 | 4 of 500 | 140 of 500 | 0 of 100 | 0 of 73 |
| 2013 | 2 of 500 | 129 of 500 | 0 of 100 | 0 of 78 |
| 2014 | 2 of 500 | 121 of 500 | 0 of 100 | 0 of 77 |
| 2015 | 2 of 502 | 117 of 502 | 0 of 106 | 0 of 82 |
| 2016 | 2 of 504 | 104 of 504 | 0 of 105 | 0 of 83 |
| 2017 | 1 of 505 | 85 of 505 | 0 of 104 | 0 of 84 |
| 2018 | 1 of 505 | 71 of 505 | 0 of 103 | 0 of 84 |
| 2019 | 0 of 505 | 61 of 505 | 0 of 103 | 0 of 87 |
| 2020 | 0 of 505 | 50 of 505 | 0 of 103 | 0 of 85 |
| 2021 | 0 of 505 | 43 of 505 | 0 of 102 | 0 of 79 |
| 2022 | 0 of 505 | 38 of 505 | 0 of 101 | 0 of 77 |
| 2023 | 0 of 503 | 28 of 503 | 0 of 101 | 0 of 81 |
| 2024 | 0 of 503 | 22 of 503 | 0 of 101 | 0 of 84 |
| 2025 | 0 of 503 | 16 of 503 | 0 of 101 | 0 of 85 |
| 2026 | 0 of 503 | 9 of 503 | 0 of 101 | 0 of 86 |
