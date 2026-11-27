# Part 1 · Three stock-selection rules versus the CSI 300

How much did each portfolio gain relative to a common benchmark? All three accounts start with CNY 1 million on January 2, 2020 and end on September 30, 2026. The forest was trained on 2010–2019 observations and remains frozen. Each month the three rules buy either the 30 smallest eligible main-board stocks, the 30 highest forest scores across the main boards, or the 30 highest scores among the 60 smallest stocks.

## Each portfolio against the benchmark

![Three side-by-side panels comparing each strategy's cumulative return with the CSI 300 and its cumulative excess return, 2020 to 2026](strategies_side_by_side.png)

Every panel covers January 2, 2020 through September 30, 2026, with the same percentage scale. Blue shows the strategy’s cumulative return after costs, dashed black shows the CSI 300 price return, and dash-dot orange shows cumulative excess return. Excess is **strategy NAV / index NAV − 1**. For example, +100% means the strategy grew to twice the benchmark wealth.

[Enlarge the small-cap baseline](size30_vs_csi300.png) · [Enlarge the market-wide forest](forest30_vs_csi300.png) · [Enlarge the small-cap forest](size60_forest30_vs_csi300.png)

The index closes were 4,152.24 at the first rebalance and 4,357.62 on the final day. The first portfolio observation includes initial trading costs.

## The three portfolios together

![Three portfolio NAVs and the CSI 300 price index on the same scale](overview.png)

The colors now distinguish portfolios. The dashed black line is the CSI 300 price index. All four series show the value of one unit of starting capital.

![Cumulative log returns of the three portfolios and the CSI 300 from January 2020 to September 2026](cumulative_log_returns.png)

Cumulative log return is the natural logarithm of wealth relative to initial capital. A rise of 0.693 corresponds to a doubling of wealth. The portfolios include first-day trading costs.

| Portfolio | Annualized return | Sharpe | Max drawdown | Ending value per 1 invested | Cumulative relative return vs. CSI 300 |
|---|---:|---:|---:|---:|---:|
| Small-cap baseline | 25.94% | 0.931 | −47.37% | 4.737 | +351.42% |
| Market-wide forest | 14.53% | 0.733 | −36.44% | 2.496 | +137.84% |
| Small-cap forest | 27.71% | 0.999 | −48.00% | 5.204 | +395.88% |
| CSI 300 price index | 0.72% | 0.134 | −45.60% | 1.049 | 0.00% |

The CSI 300 is the **price** index (000300). Its level excludes reinvested cash dividends. The stock accounts use adjusted holding returns and incur transaction costs. A dividend-reinvested index would generally give a lower relative return. The benchmark has a different size exposure from the small-cap portfolios, so the relative curves alone cannot attribute gains to the forest. The direct test of stock selection is the small-cap forest versus the small-cap baseline. Their full-window annualized difference is +1.77 percentage points. A paired 20-session block bootstrap gives a 95% interval of −5.92 to +8.68 points.

## Second entry date

All three strategies also start from cash on **January 2, 2025** and run to September 30, 2026. Their annualized returns were 34.76%, 27.10%, and 31.10% respectively, with Sharpe ratios of 1.180, 1.339, and 1.111. This window overlaps the 2020-start account. [Both backtest windows](../results/comparison.csv)

## Data and code

The dated benchmark closes come from the archived Tencent Finance series for `sh000300`, cross-checked against Sohu for all 1,636 trading sessions (maximum absolute discrepancy ≤0.01 index point). All benchmark dates match the strategy calendar. The table and charts use only these observed closes. [Published benchmark series](csi300.csv) · [CSI index factsheet](https://oss-ch.csindex.com.cn/static/html/csindex/public/uploads/indices/detail/files/en/000300factsheeten.pdf) · [Calculation methodology](https://csi-web-dev.oss-cn-shanghai-finance-1-pub.aliyuncs.com/static/html/csindex/public/uploads/indices/detail/files/en/000300_Index_Methodology_en.pdf)

Run `python -m part1_market.figures` from the repository root to regenerate the three-panel figure, individual enlargements, portfolio values and cumulative log returns. [Daily values and relative returns](daily_comparison.csv) · [Metrics](benchmark_summary.csv) · [Execution code](backtest.py) · [Training, inputs, and related literature](methods.md)

[Original chart for the two account start dates](../results/net_value.png)
