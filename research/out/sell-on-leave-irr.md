# Selling a stock that leaves the list: money-weighted

From `research/sell_irr.py` on the `sell-on-leave*.csv` of `research/sell_on_leave.py`. Only the stocks sold: their buys before they left the list and the sale (sold) or their value at the period's end (held), pooled in one IRR per strategy and exit, so the money counts only while invested and what the freed money earns after the sale is left out. *Break-even*: the rate a year the sale money must earn to the period's end to match holding, in money.

| Exit | Strategy | Sold | Paid | IRR held | IRR sold | Sold − held | Held to the end | Sale money | Years left after the sale | Break-even |
|---|---|---|---|---|---|---|---|---|---|---|
| 6 years, 27-month list: +30% / −10% | Comeback | 184 | 184,000 | +14.1% | +12.7% | -1.4 | 322,726 | 249,891 | 2.0 | +14.7% |
| 6 years, 27-month list: +30% / −10% | Dip | 172 | 219,000 | +12.3% | +13.3% | +1.0 | 394,016 | 307,254 | 2.2 | +12.6% |
| 6 years, 27-month list: +100% / −50% | Comeback | 66 | 66,000 | +16.8% | +12.3% | -4.4 | 133,599 | 103,598 | 1.5 | +23.1% |
| 6 years, 27-month list: +100% / −50% | Dip | 68 | 88,000 | +13.3% | +12.1% | -1.2 | 183,378 | 148,214 | 1.7 | +15.8% |
| 6 years, 27-month list: lower highs 40 / 110 | Comeback | 191 | 191,000 | +14.1% | +13.5% | -0.7 | 335,853 | 252,835 | 2.3 | +13.9% |
| 6 years, 27-month list: lower highs 40 / 110 | Dip | 180 | 228,000 | +12.3% | +14.3% | +2.0 | 409,583 | 314,760 | 2.4 | +11.8% |
| 6 years, 27-month list: after 28 months off | Comeback | 56 | 56,000 | +11.0% | +8.5% | -2.5 | 92,037 | 76,899 | 1.4 | +13.8% |
| 6 years, 27-month list: after 28 months off | Dip | 60 | 73,000 | +9.1% | +8.6% | -0.5 | 113,601 | 101,135 | 1.4 | +8.7% |
| 8 years, 27-month list: after 28 months off | Comeback | 114 | 114,000 | +10.8% | +11.1% | +0.3 | 221,807 | 180,838 | 2.2 | +9.7% |
| 8 years, 27-month list: after 28 months off | Dip | 104 | 136,000 | +9.7% | +11.1% | +1.4 | 239,950 | 212,311 | 2.1 | +6.4% |
| 8 years, 15-month list: after 16 months off | Comeback | 208 | 208,000 | +11.8% | +9.5% | -2.3 | 448,266 | 294,559 | 2.9 | +15.3% |
| 8 years, 15-month list: after 16 months off | Dip | 207 | 254,500 | +11.0% | +9.4% | -1.6 | 492,884 | 355,565 | 2.7 | +13.8% |
| 8 years, 15-month list: after 31 months off | Comeback | 125 | 125,000 | +9.4% | +7.4% | -2.1 | 238,978 | 172,238 | 2.3 | +14.6% |
| 8 years, 15-month list: after 31 months off | Dip | 131 | 160,000 | +8.9% | +7.6% | -1.3 | 270,901 | 211,994 | 2.2 | +11.8% |
