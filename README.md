# Can a random forest improve small-cap stock selection in China?

A forest trained on small stocks earned **27.71% annualized after costs** when it picked 30 of the 60 smallest eligible A-shares, versus **25.94%** for buying the smallest 30 outright. That advantage reversed in the account started in January 2025. Giving the same forest the entire main-board universe produced a smaller drawdown in both windows, but also a lower annualized return.

## The three portfolios

Every portfolio starts with CNY 1 million, targets 30 equal-weight positions, and rebalances at the close of the first trading day of each month. The universe covers the Shanghai and Shenzhen main boards, with 2,141 to 3,036 eligible stocks per month during the backtest.

| Strategy | Eligible universe | Monthly selection |
|---|---|---|
| Small-cap baseline · `size30` | All eligible stocks | Buy the 30 smallest by previous-close total market cap. |
| Market-wide forest · `forest30` | All eligible stocks | Buy the 30 highest forest scores. |
| Small-cap forest · `size60_forest30` | The 60 smallest eligible stocks | Buy the 30 highest scores from the same frozen forest. |

## Backtest results

Each window starts with cash and includes commissions, slippage, and sell-side stamp duty. The recent window overlaps the longer one and provides a second entry date rather than independent evidence.

| Window | Strategy | Annualized return | Sharpe | Max drawdown | Annual one-way turnover |
|---|---|---:|---:|---:|---:|
| Jan 2, 2020 – Sep 30, 2026 · 81 rebalances | Small-cap baseline | 25.94% | 0.931 | −47.37% | 4.52× |
| | Market-wide forest | 14.53% | 0.733 | −36.44% | 10.99× |
| | Small-cap forest | 27.71% | 0.999 | −48.00% | 7.60× |
| Jan 2, 2025 – Sep 30, 2026 · 21 rebalances | Small-cap baseline | 34.76% | 1.180 | −29.02% | 3.11× |
| | Market-wide forest | 27.10% | 1.339 | −17.75% | 10.52× |
| | Small-cap forest | 31.10% | 1.111 | −29.02% | 6.08× |

![Net portfolio values for the three strategies, with separate accounts started in 2020 and 2025](results/net_value.png)

The small-cap forest gained **1.77 percentage points** in annualized return over the baseline in the longer window and trailed by **3.66 points** in the recent window. A paired circular block bootstrap of daily returns (20-trading-day blocks, 4,000 draws) puts the longer-window annualized difference between **−5.92 and +8.68 percentage points** at the 95% level. The market-wide forest also changed the portfolio's size exposure. Its target stocks ranked 802nd by market cap on average, counting from the smallest up.

[Performance summary](results/comparison.csv) · [Daily NAV from 2020](results/daily_2020.csv) · [Daily NAV from 2025](results/daily_2025.csv) · [Monthly target stocks](results/targets.csv.gz)

## What the forest learned

On January 4, 2010, 500 Shanghai and Shenzhen main-board stocks were sampled without replacement (seed 42) from securities with a valid opening price, active trading, and consistent price records. Each month, training used the 60 smallest eligible members of that fixed cohort. This yielded **7,080 stock-month observations across 118 months and 283 distinct stocks**. Entry dates ran from February 1, 2010 through November 1, 2019. The last training label was realized on December 2, 2019. From 2020 onward the forest stayed fixed, and any eligible main-board stock could enter the portfolios, including members of the original cohort. [Training cohort](examples/training_universe.csv)

The target is whether a stock's adjusted close-to-close return between consecutive monthly rebalances exceeds the median among that month's 60 candidates. Each feature uses information through the previous trading session's close.

| Feature | Definition |
|---|---|
| `mom1`, `mom5`, `mom20` | 1-, 5-, and 20-session adjusted price returns, expressed as decimals. |
| `vol20` | Sample standard deviation of daily adjusted returns over 20 sessions. |
| `turn20` | Mean daily share turnover over 20 sessions, in percentage points. |
| `turn5_over_20` | Five-session mean share turnover divided by the 20-session mean. |
| `illiquidity20` | 20-session mean of absolute daily return divided by daily traded value in units of CNY 100 million. |

Each of the 64 bootstrap trees samples one feature at each node and searches its legal thresholds for the largest reduction in squared error. Maximum depth is three, and leaves contain at least 80 samples. A leaf stores the fraction of training observations that beat their pool median. The portfolio ranks stocks by the average of those leaf values. A higher recent return can raise or lower a score depending on the learned splits. Ties favor smaller stocks, then stock code.

## Reproduce the model and an example selection

The public scripts use Python's standard library, NumPy, and pandas. The frozen model runs immediately on the included January 2, 2020 cross-section.

```bash
python -m pip install -r requirements.txt
python select_stocks.py --model models/forest.json --output targets.csv
```

- [train.py](train.py) selects the 60 smallest eligible members of the published training cohort each month, constructs close-to-close labels, calculates imputation medians on training data, and fits the trees. Retraining on the original local observations reproduced all 64 trees and seven medians in [the frozen model](models/forest.json) in the tested environment (Python 3.12, NumPy 2.5.2, pandas 2.3.3).
- [select_stocks.py](select_stocks.py) loads that JSON and applies all three rules. Running it on the [example candidates](examples/candidates.csv.gz) produces 90 target rows across the three portfolios. The complete historical run matches all 7,290 published target rows.
- [features.py](features.py) builds eligible monthly feature snapshots from normalized daily bars. [backtest.py](backtest.py) replays monthly targets against daily quotes. The published daily NAVs and six sets of performance statistics were checked against the original research run.

To rebuild the forest and rerun both backtests from your own historical data, supply the inputs below. The first command fits the model; the third command loads that fitted file. To replay the published holdings directly, run the final command and omit `--targets`.

```bash
python train.py --bars-dir data/by_symbol --calendar data/calendar.csv --master data/master.csv --output forest_retrained.json
python features.py --bars-dir data/by_symbol --calendar data/calendar.csv --master data/master.csv --output candidates.csv.gz
python select_stocks.py --model forest_retrained.json --candidates candidates.csv.gz --output all_targets.csv.gz
python backtest.py --quotes data/quotes.csv.gz --targets all_targets.csv.gz --output replay
```

## Data and trading assumptions

The research panel uses a Qlib-format Tushare archive for main-board daily prices, adjustment factors, total market capitalization, and historical ST designations. Share turnover comes first from the project's daily history, which incorporates Sina and Sohu market data. Missing turnover is estimated using volume, raw close, and circulating market capitalization after unit conversion. A historical trading calendar and listing/delisting dates define monthly eligibility. The repository includes the frozen model, the training cohort, a single-month feature snapshot, portfolio targets, and backtest results. Rebuilding the training observations requires the historical inputs below. A full execution replay requires daily quotes. [Qlib-format data source](https://huggingface.co/datasets/joshuaxql/qlib_data) · [Tushare daily indicator definitions](https://tushare.pro/document/2?doc_id=32)

| External input | Required fields and conventions |
|---|---|
| `calendar.csv`, `master.csv` | The calendar contains `date` in ascending order, including at least 21 pre-start sessions. The security master contains `symbol,list_date,delist_date` and retains stocks delisted during the period. Example symbol format: `sh600000`. |
| `by_symbol/<symbol>.csv` | One row per trading session with `date,close,adj_factor,trade_status,volume,price_conflict,turnover_pct,amount_yuan,total_market_cap_yuan,is_st,st_conflict`. Close, traded value, and total market cap use CNY units. Status and conflict fields are 0/1. Supply split- and dividend-adjustment factors and the original unadjusted close. |
| `quotes.csv.gz` | `date,symbol,close,adj_factor,up_limit,down_limit,delist_date`. Supply every backtest session and coverage for all target stocks. Use raw closes and raw price limits. Exclude suspended observations and those with zero volume, invalid adjustment factors, or conflicting prices. Positions carry their last valid mark across missing quotes. Remaining delisted positions are valued at zero after delisting. |

Eligibility requires at least 365 calendar days since listing, active trading, a positive prior-close total market cap, and no ST designation or unresolved ST conflict. All 20 preceding sessions must have traded-value data, averaging at least CNY 20 million per day. The simulator trades 100-share lots, respects price limits and cash constraints, and reevaluates blocked orders at scheduled rebalances. Commission is 3 basis points and slippage is 2 basis points per side. Sell-side stamp duty is 10 basis points before August 28, 2023 and 5 thereafter. Sharpe uses net daily returns, 252 sessions per year, and a zero risk-free rate.

## Related research

- Yue, Li & Ruan (2023) sort Chinese stocks by prior-month return and share turnover. Their sample exhibits short-term reversal. This is a close comparison for the features used here; a 20-day return feature can help identify reversal as well as continuation. [Does short-term momentum exist in China?](https://doi.org/10.1016/j.pacfin.2022.101920)
- Yang, Gebka & Hudson (2019) compare competing momentum specifications for Chinese A-shares. They document stronger reversals among smaller stocks and time variation in momentum profits. Both observations motivate reporting the stock universe and entry dates explicitly. [Momentum effects in China](https://doi.org/10.1016/j.ribaf.2018.07.003)
- Lee & Swaminathan (2000) study how past share turnover relates to the magnitude and persistence of price momentum. This repository tests a narrower implementation question: does a frozen ranker improve monthly selection among the 60 smallest eligible Chinese main-board stocks after trading costs? [Price Momentum and Trading Volume](https://doi.org/10.1111/0022-1082.00280)
