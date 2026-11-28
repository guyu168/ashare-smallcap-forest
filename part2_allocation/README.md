# Part 2 · Does a low-turnover allocation reduce small-cap risk?

## Stock universe and monthly orders

Every month both strategies start with the eligible Shanghai and Shenzhen main boards. The candidate count ranges from 2,141 to 3,036. The listing-age, ST, trading-status, market-cap and liquidity filters match Part 1. This universe excludes ChiNext, STAR Market and the Beijing Stock Exchange. [Eligibility and execution](../part1_market/methods.md)

| Portfolio | Monthly selection | Target weights |
|---|---|---|
| Small-cap forest | Take the 60 smallest eligible stocks by prior-close total market cap. Rank them with the frozen Part 1 forest and buy the top 30. | Equal weight across 30 stocks |
| Broad low turnover | Buy the 30 stocks with the lowest positive average share turnover over the previous 20 sessions, requiring 20 valid observations. | Equal weight across 30 stocks |
| 50/50 blend | Combine the two target lists in one account and add the weights of overlapping holdings. | 50% of capital per sleeve |

The forest learned from the 60 smallest eligible members of a fixed **training** cohort of 500 stocks each month in 2010–2019. This allocation test uses the frozen model on later dates. It applies no training-cohort or test-cohort membership filter. Across 81 rebalances, the forest selected 378 distinct stocks, including 313 outside the original 500-stock test cohort. Monthly targets and daily standalone forest NAV match Part 1’s `size60_forest30` in both accounts. [Part 1 targets](../results/targets.csv.gz) · [Part 2 targets](monthly_sleeves.csv.gz)

## Performance after costs

![Portfolio values and drawdowns for the full main-board small-cap forest, broad low-turnover portfolio and their monthly 50/50 blend](risk_comparison.png)

Both windows start with CNY 1 million in cash and end September 30, 2026. Initial trade dates are January 2, 2020 and January 2, 2025. Orders execute at the monthly rebalance close, with transaction costs, price limits and 100-share lots.

| Portfolio | 2020-start CAGR | Volatility | Max drawdown | Sharpe | 2025-start CAGR | Max drawdown | Sharpe |
|---|---:|---:|---:|---:|---:|---:|---:|
| Small-cap forest | 27.71% | 30.00% | −48.00% | 0.999 | 31.10% | −29.02% | 1.111 |
| Broad low turnover | 9.73% | 13.99% | −15.82% | 0.759 | 5.75% | −12.74% | 0.556 |
| Monthly 50/50 blend | 19.83% | 18.68% | −23.29% | 1.100 | 18.21% | −17.81% | 1.106 |
| Rolling maximum-Sharpe weights | 14.90% | 19.74% | −35.57% | 0.830 | 6.02% | −22.18% | 0.470 |

Daily returns of the two standalone portfolios had a correlation of 0.393 over the longer window. The 50/50 blend reduced maximum drawdown by **24.71 percentage points** compared with the forest and raised Sharpe from **0.999 to 1.100**. Its annualized return fell by **7.88 points**. In the 2025-start account the blend also reduced drawdown, although its Sharpe of 1.106 was slightly below the forest’s 1.111.

The low-turnover positions were much larger. Across monthly targets, the median market cap was CNY 103.23 billion for low turnover and CNY 1.67 billion for the forest. CSI 300 members accounted for 64.28% and 0% of their respective stock-month positions. Both size and turnover exposures differed, which limits attribution of the drawdown reduction to turnover alone.

## Alternative weights

The rolling rule selects a forest weight from 0% to 100% in five-percentage-point steps using the previous 504 daily sleeve returns. It uses 50/50 until that much history is available. A separate test chose a fixed weight by ranking the realized stock-level portfolios on 2020–2024 Sharpe. That calibration selected 40% forest and 60% low turnover. From a fresh start in 2025 this portfolio earned **15.31% annualized**, with a **1.057 Sharpe** and **−16.51% maximum drawdown**. [Calibration grid](calibration.csv) · [All portfolio metrics](comparison.csv)

## Why the original study used 500 test stocks

The earlier study reserved a second fixed 500-stock cohort disjoint from training. Limiting the forest to this cohort tested whether it could rank previously unseen stock identities on later dates. The low-turnover portfolio already searched the eligible main boards. This earlier experiment answers a separate generalization question and remains available with its original table, figure and holdings. [Fixed-cohort experiment](fixed500/README.md) · [500 test stocks](../part3_factors/test_universe.csv)

## Reproduce

From the repository root, use the published holdings and daily quotes covering every target stock to replay both accounts. To rebuild the two holdings lists as well, pass the monthly full-market candidates created with Part 1's `features.py`. The forest picks come from the published Part 1 targets by default. Supply `--targets` to use regenerated Part 1 targets. [Daily quote fields](../part1_market/methods.md)

```bash
python -m part2_allocation.blend --quotes data/quotes.csv.gz
python -m part2_allocation.figures
```

To rebuild holdings and run the same replay:

```bash
python -m part2_allocation.blend --quotes data/quotes.csv.gz --market-candidates candidates.csv.gz
```

[2020-start daily NAV](daily_2020.csv) · [2025-start daily NAV](daily_2025.csv) · [Monthly holdings and execution order](monthly_sleeves.csv.gz)
