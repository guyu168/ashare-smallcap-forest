# Can a random forest improve small-cap stock selection in China?

A monthly forest selecting 30 of the 60 smallest eligible Chinese main-board stocks earned **27.71% annualized after costs** from January 2020 through September 2026. The pure small-cap baseline earned **25.94%**, but led the forest when both accounts started again in January 2025. This project examines how much of the result depends on the benchmark, the stock universe, and the seven factors used to rank stocks.

| Study | Research question | Code and evidence |
|---|---|---|
| [1 · Market portfolios and the CSI 300](part1_market/README.md) | How did each of three selection rules perform against the index? | Individual benchmark and excess-return charts, four-line comparison, daily values, and execution code. |
| [2 · Low-turnover allocation](part2_allocation/README.md) | How much drawdown did a low-turnover sleeve absorb? | Stock-level portfolio construction, standalone sleeves, fixed and rolling allocations. |
| [3 · Forest factors](part3_factors/README.md) | Which omissions mattered most, and which subsets earned the highest CAGR? | Seven leave-one-out tests and all 127 nonempty subsets in each of two small-cap universes. |

## Part 1 · Market performance

![Three strategies and the CSI 300 price index, 2020–2026](part1_market/overview.png)

See each strategy with the benchmark and its own cumulative relative return: [Small-cap baseline](part1_market/size30_vs_csi300.png) · [Market-wide forest](part1_market/forest30_vs_csi300.png) · [Small-cap forest](part1_market/size60_forest30_vs_csi300.png). The CSI 300 is the price index. The lower panel of each individual figure shows strategy NAV divided by benchmark NAV, minus one.

| Monthly rule | 2020-start CAGR | Sharpe | Max drawdown | 2025-start CAGR | Sharpe |
|---|---:|---:|---:|---:|---:|
| Buy the smallest 30 stocks | 25.94% | 0.931 | −47.37% | 34.76% | 1.180 |
| Buy the highest 30 forest scores across the main boards | 14.53% | 0.733 | −36.44% | 27.10% | 1.339 |
| Pick 30 by forest score from the smallest 60 | 27.71% | 0.999 | −48.00% | 31.10% | 1.111 |

All three start with CNY 1 million on **January 2, 2020** or **January 2, 2025** and end on **September 30, 2026**. The shorter window restarts from cash. The forest was trained using 7,080 stock-months from 2010–2019. The benchmark plots cover the longer window. [Full results and methodology](part1_market/README.md)

## Part 2 · Risk and portfolio allocation

![Forest, low-turnover, and 50/50 portfolios with drawdowns](part2_allocation/risk_comparison.png)

In the original allocation experiment, the small-cap forest selected from a fixed 500-stock test cohort. Its maximum drawdown was **42.73%**, versus **15.82%** for a broad low-turnover portfolio and **20.53%** for their monthly 50/50 blend. The blend earned 16.97% annualized, between the two standalone portfolios. Low-turnover holdings were also much larger; both turnover and size exposures differed. [Allocation rules, alternative weights and results](part2_allocation/README.md)

## Part 3 · What changed when the inputs changed?

Dropping the 20-day return reduced full-period CAGR by **3.92 percentage points** in the fixed test cohort, yet raised it by **1.76 points** among the full market's smallest 60. The best full-period subset in the latter universe used **1-day return, 20-day volatility and illiquidity** (30.50% CAGR, −48.45% maximum drawdown). Selecting this subset through 2024 and evaluating it from 2025 yielded 31.29%, narrowly above the full forest's 31.10% and below the pure small-cap baseline's 34.76%. [All seven omissions, subset rankings and later-period comparisons](part3_factors/README.md)

## Run the frozen forest

The training, scoring and execution scripts use the Python standard library, NumPy and pandas. Figures use Matplotlib. From the repository root:

```bash
python -m pip install -r requirements.txt
python select_stocks.py --model models/forest.json --output targets.csv
python -m part1_market.figures
python -m part2_allocation.figures
```

The included one-month feature snapshot lets you run all three selection rules immediately. To train on your own price history or replay transactions, use the input specifications in the first study. [Training script](train.py) · [Frozen forest](models/forest.json) · [Selection code](select_stocks.py) · [Data, execution assumptions and related literature](part1_market/methods.md)
