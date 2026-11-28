# Archived experiment · Low-turnover allocation with 500 held-out stocks

The forest here ranked small stocks inside a fixed group of 500 stocks disjoint from its training cohort. The low-turnover sleeve used all eligible main-board stocks. [Current full main-board allocation](../README.md) · [Held-out stock list](../../part3_factors/test_universe.csv)

This reproduces the earlier allocation experiment. Its forest selects 30 stocks from the smallest 60 eligible members of the **fixed 500-stock test cohort**. Part 1 applies the frozen forest to the full main-board universe. The forest leg here therefore earned 22.77% annualized over the long window, compared with 27.71% for Part 1's market-wide small-cap screen.

The standalone low-turnover rule searches the eligible main boards and selects the 30 stocks with the lowest positive 20-session average share turnover (20 valid observations required). The forest and low-turnover sleeves each target equal weights internally. The fixed blend assigns 50% of capital to each, adds overlapping stock weights, and executes the resulting stock orders in a single account at the monthly close. Returns include trading costs and position constraints.

![Growth of one unit of capital and drawdowns for the forest, low-turnover sleeve and 50/50 blend](risk_comparison.png)

| Portfolio | 2020-start CAGR | Volatility | Max drawdown | Sharpe | 2025-start CAGR | Max drawdown | Sharpe |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed-cohort small-cap forest | 22.77% | 26.52% | −42.73% | 0.938 | 32.39% | −26.77% | 1.307 |
| Broad low turnover | 9.73% | 13.99% | −15.82% | 0.759 | 5.75% | −12.74% | 0.556 |
| Monthly 50/50 blend | 16.97% | 17.42% | −20.53% | 1.023 | 18.68% | −15.95% | 1.245 |
| Rolling maximum-Sharpe weights | 12.38% | 18.37% | −28.90% | 0.752 | 6.27% | −21.40% | 0.496 |

The two accounts begin January 2 of 2020 and 2025 respectively and end September 30, 2026. The rolling rule estimates weights using only the previous 504 daily sleeve returns, searches forest weights from 0% to 100% in five-point steps, and uses 50/50 before it has enough history. A separate fixed allocation chosen using 2020–2024 Sharpe assigned 35% to the forest. In the fresh 2025 account, it earned 14.73% annualized with a 1.149 Sharpe and a −14.57% drawdown.

**Risk and return.** Over the long window the low-turnover sleeve's volatility was about half the forest's, and the 50/50 blend reduced maximum drawdown by 22.20 percentage points versus the forest. The two daily sleeve returns had a correlation of 0.464. The reduction in risk came with lower annualized returns. The rolling optimizer also realized a lower Sharpe than fixed 50/50 in both windows.

**What the test can establish.** The low-turnover holdings were also much larger: their median total market cap was about CNY 103.2 billion, versus CNY 2.3 billion for the forest. About 64% of low-turnover stock-months were CSI 300 constituents, compared with 0% for the forest. These portfolios show a historical drawdown difference; attributing it specifically to turnover would require comparing low and high turnover at matched market caps.

## Reproduce

Replay the original accounts with `python -m part2_allocation.blend --quotes data/quotes.csv.gz --members part2_allocation/fixed500/monthly_sleeves.csv.gz --output replay_fixed500`. The archived figure appears above. [Original plotting code](https://github.com/guyu168/ashare-smallcap-forest/blob/ef6cb96bd6e36be56d8ba6580bb0df04b2088ab2/part2_allocation/figures.py) · [Quote fields](../../part1_market/methods.md). [Monthly sleeve holdings](monthly_sleeves.csv.gz) · [Summary](comparison.csv) · [2020 NAV](daily_2020.csv) · [2025 NAV](daily_2025.csv) · [Weight calibration](calibration.csv)
