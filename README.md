# Can a random forest improve small-cap stock selection in China?

A monthly forest selecting 30 of the 60 smallest eligible Chinese main-board stocks earned **27.71% annualized after costs** from January 2020 through September 2026. The pure small-cap baseline earned **25.94%**, but led the forest when both accounts started again in January 2025. This project examines how much of the result depends on the benchmark, the stock universe, and the seven factors used to rank stocks.

Applying the same forest across the entire eligible main-board universe produced the smallest drawdown of the three strategies in both windows. It also delivered their lowest annualized return.

| Study | Research question | Code and evidence |
|---|---|---|
| [1 · Market portfolios and the CSI 300](part1_market/README.md) | How did each of three selection rules perform against the index? | Individual benchmark and excess-return charts, four-line comparison, daily values, and execution code. |
| [2 · Low-turnover allocation](part2_allocation/README.md) | How much drawdown did a low-turnover sleeve absorb? | Stock-level portfolio construction, standalone sleeves, fixed and rolling allocations. |
| [3 · Forest factors](part3_factors/README.md) | Which omissions mattered most, and which subsets earned the highest CAGR? | Seven leave-one-out tests and all 127 nonempty subsets in each of two small-cap universes. |

[Feature definitions and training](#what-the-forest-learned) · [Data and trading assumptions](#data-and-trading-assumptions) · [Reproduction](#reproduce-the-model-and-an-example-selection) · [Related work](#related-work)

## Part 1 · How did the three strategies perform against the CSI 300?

### The three portfolios

Every portfolio starts with CNY 1 million, targets 30 equal-weight positions, and rebalances at the close of the first trading day of each month. The universe covers the Shanghai and Shenzhen main boards, with 2,141 to 3,036 eligible stocks per month during the backtest.

| Strategy | Eligible universe | Monthly selection |
|---|---|---|
| Small-cap baseline · `size30` | All eligible stocks | Buy the 30 smallest by previous-close total market cap. |
| Market-wide forest · `forest30` | All eligible stocks | Buy the 30 highest forest scores. |
| Small-cap forest · `size60_forest30` | The 60 smallest eligible stocks | Buy the 30 highest scores from the same frozen forest. |

### Each portfolio against the benchmark

![Three side-by-side panels comparing each strategy's cumulative return with the CSI 300 and its cumulative excess return, 2020 to 2026](part1_market/strategies_side_by_side.png)

Every panel covers January 2, 2020 through September 30, 2026, with the same percentage scale. Blue shows the strategy’s cumulative return after costs, dashed black shows the CSI 300 price return, and dash-dot orange shows cumulative excess return. Excess is **strategy NAV / index NAV − 1**. For example, +100% means the strategy grew to twice the benchmark wealth.

[Enlarge the small-cap baseline](part1_market/size30_vs_csi300.png) · [Enlarge the market-wide forest](part1_market/forest30_vs_csi300.png) · [Enlarge the small-cap forest](part1_market/size60_forest30_vs_csi300.png)

### The three portfolios together

![Three portfolio NAVs and the CSI 300 price index on the same scale](part1_market/overview.png)

The colors now distinguish portfolios. The dashed black line is the CSI 300 price index. All four series show the value of one unit of starting capital.

![Cumulative log returns of the three portfolios and the CSI 300 from January 2020 to September 2026](part1_market/cumulative_log_returns.png)

Cumulative log return is the natural logarithm of wealth relative to initial capital. A rise of 0.693 corresponds to a doubling of wealth. The portfolios include first-day trading costs.

### Backtest results

Each window starts with cash and includes commissions, slippage, and sell-side stamp duty. The recent window starts from cash inside the longer period, so the evidence from the two windows overlaps.

| Window | Strategy | Annualized return | Sharpe | Max drawdown | Annual one-way turnover |
|---|---|---:|---:|---:|---:|
| Jan 2, 2020 – Sep 30, 2026 · 81 rebalances | Small-cap baseline | 25.94% | 0.931 | −47.37% | 4.52× |
| | Market-wide forest | 14.53% | 0.733 | −36.44% | 10.99× |
| | Small-cap forest | 27.71% | 0.999 | −48.00% | 7.60× |
| Jan 2, 2025 – Sep 30, 2026 · 21 rebalances | Small-cap baseline | 34.76% | 1.180 | −29.02% | 3.11× |
| | Market-wide forest | 27.10% | 1.339 | −17.75% | 10.52× |
| | Small-cap forest | 31.10% | 1.111 | −29.02% | 6.08× |

The small-cap forest gained **1.77 percentage points** in annualized return over the baseline in the longer window and trailed by **3.66 points** in the recent window. A paired circular block bootstrap of daily returns (20-trading-day blocks, 4,000 draws) puts the longer-window annualized difference between **−5.92 and +8.68 percentage points** at the 95% level. The market-wide forest also changed the portfolio's size exposure. Its target stocks ranked 802nd by market cap on average, counting from the smallest up.

[Performance summary](results/comparison.csv) · [Daily NAV from 2020](results/daily_2020.csv) · [Daily NAV from 2025](results/daily_2025.csv) · [Monthly target stocks](results/targets.csv.gz)

<details>
<summary>Original chart for the two account start dates (2020 and 2025)</summary>

![Net portfolio values for the three strategies, with separate accounts started in 2020 and 2025](results/net_value.png)

</details>

[Benchmark sources, charts and daily excess returns](part1_market/README.md)

## Part 2 · Risk and portfolio allocation

![Forest, low-turnover, and 50/50 portfolios with drawdowns](part2_allocation/risk_comparison.png)

**After-cost performance, January 2, 2020 to September 30, 2026**

| Strategy | Annualized return | Sharpe ratio | Maximum drawdown |
|---|---:|---:|---:|
| Main-board small-cap forest | **27.71%** | 0.999 | −48.00% |
| Main-board low turnover | 9.73% | 0.759 | −15.82% |
| Monthly 50/50 blend | 19.83% | **1.100** | −23.29% |

Both sleeves now select from the eligible Shanghai and Shenzhen main boards. The small-cap sleeve uses exactly the Part 1 forest holdings. From January 2020 to September 2026 its maximum drawdown was **48.00%**, compared with **15.82%** for broad low turnover and **23.29%** for their monthly 50/50 blend. The blend earned **19.83% annualized** versus **27.71%** for the forest, and increased Sharpe from **0.999 to 1.100**. From a fresh 2025 start the blend had a lower drawdown and a slightly lower Sharpe than the forest. [Full-market allocation, weights and results](part2_allocation/README.md) · [Original fixed-500 experiment](part2_allocation/fixed500/README.md)

## Part 3 · Which forest factors affected the results?

### Leave one factor out, January 2020 to September 2026

Each row removes one input and refits the forest on the same pre-2020 training sample. Both pools select 30 of their 60 smallest eligible stocks. **Market** uses the full main boards. **Fixed cohort** uses the separate 500-stock test universe. Changes are annualized percentage points relative to the seven-feature model in the same column.

| Removed feature | Market CAGR | Change (pp) | Sharpe | Fixed-cohort CAGR | Change (pp) | Sharpe |
|---|---:|---:|---:|---:|---:|---:|
| **None (all seven)** | **27.71%** | — | **0.999** | **22.77%** | — | **0.938** |
| 1-day return (`mom1`) | 26.14% | -1.57 | 0.961 | 21.90% | -0.87 | 0.907 |
| 5-day return (`mom5`) | 26.62% | -1.09 | 0.971 | 20.63% | -2.14 | 0.864 |
| 20-day return (`mom20`) | 29.47% | +1.76 | 1.054 | 18.85% | -3.92 | 0.813 |
| 20-day volatility (`vol20`) | 27.16% | -0.55 | 0.985 | 22.75% | -0.02 | 0.935 |
| 20-day average turnover (`turn20`) | 26.53% | -1.18 | 0.965 | 21.67% | -1.10 | 0.893 |
| Relative turnover (`turn5_over_20`) | 28.39% | +0.68 | 1.018 | 22.89% | +0.13 | 0.941 |
| 20-day illiquidity (`illiquidity20`) | 26.75% | -0.96 | 0.974 | 21.79% | -0.98 | 0.902 |

The largest absolute change in both pools came from removing the 20-day return. That removal raised annualized return by **1.76 points** in the market pool and lowered it by **3.92 points** in the fixed cohort. The largest loss in the market pool came from removing the 1-day return.

### Highest annualized return among all 127 subsets, January 2020 to September 2026

| Candidate pool | Highest-CAGR subset in the 2020-start account | Net CAGR | Sharpe | Max drawdown |
|---|---|---:|---:|---:|
| Full-market small caps | 1-day return + 20-day volatility + 20-day illiquidity | **30.50%** | 1.078 | −48.45% |
| Fixed-cohort small caps | 20-day volatility + relative turnover | **25.30%** | 1.011 | −43.27% |

### Choose factors through 2024, then start a fresh account in 2025

| Candidate pool | Subset selected through 2024 | 2020–2024 CAGR | Subsequent CAGR | Subsequent Sharpe | Seven-feature subsequent CAGR |
|---|---|---:|---:|---:|---:|
| Full-market small caps | 1-day return + volatility + illiquidity | 30.04% | 31.29% | 1.118 | 31.10% |
| Fixed-cohort small caps | 1-, 5- and 20-day returns + volatility | 22.73% | 32.82% | 1.305 | 32.39% |

The full-market winner selected through 2024 returned 31.29% annualized in the later account, close to the seven-feature forest at 31.10% and below the pure small-cap baseline at 34.76%. The later account ends September 30, 2026. Rankings computed across the full period use hindsight.

[Full factor study and 2025-start ablations](part3_factors/README.md) · [All 127 subsets in both pools and all three evaluation windows](part3_factors/subset_results.csv)

## What the forest learned

On January 4, 2010, 500 Shanghai and Shenzhen main-board stocks were sampled without replacement (seed 42) from securities with a valid opening price, active trading, and consistent price records. Each month, training used the 60 smallest eligible members of that fixed cohort. This yielded **7,080 stock-month observations across 118 months and 283 distinct stocks**. Entry dates ran from February 1, 2010 through November 1, 2019. The last training label was realized on December 2, 2019. From 2020 onward the forest stayed fixed, and any eligible main-board stock could enter the Part 1 and Part 2 portfolios, including members of the original cohort. [Training cohort](examples/training_universe.csv)

The target is whether a stock's adjusted close-to-close return between consecutive monthly rebalances exceeds the median among that month's 60 candidates. Each feature uses information through the previous trading session's close.

| Feature | Definition |
|---|---|
| `mom1` | Adjusted close-to-close return over 1 trading session, expressed as a decimal. |
| `mom5` | Adjusted close-to-close return over 5 trading sessions, expressed as a decimal. |
| `mom20` | Adjusted close-to-close return over 20 trading sessions, expressed as a decimal. |
| `vol20` | Sample standard deviation of daily adjusted returns over 20 sessions. |
| `turn20` | Mean daily share turnover over 20 sessions, in percentage points. |
| `turn5_over_20` | Five-session mean share turnover divided by the 20-session mean. |
| `illiquidity20` | 20-session mean of absolute daily return divided by daily traded value in units of CNY 100 million. |

Each of the 64 bootstrap trees samples one feature at each node and searches its legal thresholds for the largest reduction in squared error. Maximum depth is three, and leaves contain at least 80 samples. A leaf stores the fraction of training observations that beat their pool median. The portfolio ranks stocks by the average of those leaf values. A higher recent return can raise or lower a score depending on the learned splits. Ties favor smaller stocks, then stock code.

## Reproduce the model and an example selection

Training, scoring, and trade execution use Python's standard library, NumPy, and pandas. Figures use Matplotlib. The frozen model runs immediately on the included January 2, 2020 cross-section.

```bash
python -m pip install -r requirements.txt
python select_stocks.py --model models/forest.json --output targets.csv
```

- [train.py](train.py) selects the 60 smallest eligible members of the published training cohort each month, constructs close-to-close labels, calculates imputation medians on training data, and fits the trees. Retraining on the original local observations reproduced all 64 trees and seven medians in [the frozen model](models/forest.json) in the tested environment (Python 3.12, NumPy 2.5.2, pandas 2.3.3).
- [select_stocks.py](select_stocks.py) loads that JSON and applies all three rules. Running it on the [example candidates](examples/candidates.csv.gz) produces 90 target rows across the three portfolios. The complete historical run matches all 7,290 published target rows.
- [features.py](features.py) builds eligible monthly feature snapshots from normalized daily bars. [backtest.py](backtest.py) replays monthly targets against daily quotes. The published daily NAVs and six sets of performance statistics were checked against the original research run.

To rebuild the forest and rerun both backtests from your own historical data, supply the inputs below. The first command fits the model and the third loads the fitted file. To replay the published holdings directly, run the final command and omit `--targets`.

```bash
python train.py --bars-dir data/by_symbol --calendar data/calendar.csv --master data/master.csv --output forest_retrained.json
python features.py --bars-dir data/by_symbol --calendar data/calendar.csv --master data/master.csv --output candidates.csv.gz
python select_stocks.py --model forest_retrained.json --candidates candidates.csv.gz --output all_targets.csv.gz
python backtest.py --quotes data/quotes.csv.gz --targets all_targets.csv.gz --output replay
```

To redraw the figures from the published daily results, run these commands from the repository root.

```bash
python -m part1_market.figures
python -m part2_allocation.figures
```

## Data and trading assumptions

The research panel uses a Qlib-format Tushare archive for main-board daily prices, adjustment factors, total market capitalization, and historical ST designations. Share turnover comes first from the project's daily history, which incorporates Sina and Sohu market data. Missing turnover is estimated using volume, raw close, and circulating market capitalization after unit conversion. A historical trading calendar and listing/delisting dates define monthly eligibility. The repository includes the frozen model, the training cohort, a single-month feature snapshot, portfolio targets, and backtest results. Rebuilding the training observations requires the historical inputs below. A full execution replay requires daily quotes. [Qlib-format data source](https://huggingface.co/datasets/joshuaxql/qlib_data) · [Tushare daily indicator definitions](https://tushare.pro/document/2?doc_id=32)

| External input | Required fields and conventions |
|---|---|
| `calendar.csv`, `master.csv` | The calendar contains `date` in ascending order, including at least 21 pre-start sessions. The security master contains `symbol,list_date,delist_date` and retains stocks delisted during the period. Example symbol format: `sh600000`. |
| `by_symbol/<symbol>.csv` | One row per trading session with `date,close,adj_factor,trade_status,volume,price_conflict,turnover_pct,amount_yuan,total_market_cap_yuan,is_st,st_conflict`. Close, traded value, and total market cap use CNY units. Status and conflict fields are 0/1. Supply split- and dividend-adjustment factors and the original unadjusted close. |
| `quotes.csv.gz` | `date,symbol,close,adj_factor,up_limit,down_limit,delist_date`. Supply every backtest session and coverage for all target stocks. Use raw closes and raw price limits. Exclude suspended observations and those with zero volume, invalid adjustment factors, or conflicting prices. Positions carry their last valid mark across missing quotes. Remaining delisted positions are valued at zero after delisting. |

Eligibility requires at least 365 calendar days since listing, active trading, a positive prior-close total market cap, and no ST designation or unresolved ST conflict. All 20 preceding sessions must have traded-value data, averaging at least CNY 20 million per day. The simulator trades 100-share lots, respects price limits and cash constraints, and reevaluates blocked orders at scheduled rebalances. Commission is 3 basis points and slippage is 2 basis points per side. Sell-side stamp duty is 10 basis points before August 28, 2023 and 5 thereafter. Sharpe uses net daily returns, 252 sessions per year, and a zero risk-free rate.

<a id="related-research"></a>

## Related work

- Yue, Li & Ruan (2023) sort Chinese stocks by prior-month return and share turnover. Their sample exhibits short-term reversal. Their results motivate testing a 20-day return feature that can capture reversal as well as continuation. [Does short-term momentum exist in China?](https://doi.org/10.1016/j.pacfin.2022.101920)
- Yang, Gebka & Hudson (2019) compare competing momentum specifications for Chinese A-shares. They document stronger reversals among smaller stocks and time variation in momentum profits. Both observations motivate reporting the stock universe and entry dates explicitly. [Momentum effects in China](https://doi.org/10.1016/j.ribaf.2018.07.003)
- Lee & Swaminathan (2000) study how past share turnover relates to the magnitude and persistence of price momentum. Here we test whether a frozen ranker improves monthly selection among the 60 smallest eligible Chinese main-board stocks after trading costs. [Price Momentum and Trading Volume](https://doi.org/10.1111/0022-1082.00280)
- Tan, Yan & Zhu (2019) apply random forests to Chinese stock selection using both fundamental and technical features and a separate momentum specification. Their study provides a direct reference for the ranking method used here. [Stock selection with random forest](https://doi.org/10.1016/j.heliyon.2019.e02310)
