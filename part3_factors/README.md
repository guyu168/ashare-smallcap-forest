# Part 3 · Which of the seven forest inputs matter?

We refitted every one of the **127 nonempty subsets** of the seven original inputs. Each fit uses the same 7,080 pre-2020 training observations, stock-month labels, seed 42, 64 trees, depth limit, one-feature-per-node sampling and minimum leaf size. For each fit we tested the same monthly top-30 rule separately on two universes: the 60 smallest eligible stocks in the full main-board market (Part 1), and the 60 smallest in the original fixed test cohort (Part 2). Transaction rules and fees match the published baselines.

## Remove one feature at a time

Values below are the **change in net annualized return after removal**, in percentage points, from January 2, 2020 to September 30, 2026. Negative values mean performance deteriorated after removal. The seven-feature portfolios earned 27.71% and 22.77%, respectively.

| Feature removed | Full-market small-cap pool | Fixed-cohort small-cap pool |
|---|---:|---:|
| 1-day return | −1.57 | −0.87 |
| 5-day return | −1.09 | −2.14 |
| 20-day return | **+1.76** | **−3.92** |
| 20-day volatility | −0.55 | −0.02 |
| 20-day average share turnover | −1.18 | −1.10 |
| Relative turnover (5-day mean / 20-day mean) | +0.68 | +0.13 |
| 20-day illiquidity | −0.96 | −0.98 |

**The largest absolute change came from the 20-day return in both universes, with opposite signs.** In the fixed cohort its removal reduced CAGR from 22.77% to 18.85%. In the full-market small-cap pool its removal increased CAGR from 27.71% to 29.47%; the biggest loss there came from dropping the 1-day return (26.14% CAGR). Average turnover helped in both seven-feature specifications; relative turnover had little incremental value in the presence of the other six features. These are changes in a refitted portfolio. Correlated inputs and the random splits can substitute for each other, so the differences do not add up to the full model's return.

## Which subset earned the most?

| Candidate pool | Highest-CAGR subset in the 2020-start account | Net CAGR | Sharpe | Max drawdown |
|---|---|---:|---:|---:|
| Full-market small caps | 1-day return + 20-day volatility + 20-day illiquidity | **30.50%** | 1.078 | −48.45% |
| Fixed-cohort small caps | 20-day volatility + relative turnover | **25.30%** | 1.011 | −43.27% |

Ranking the **2025-start** account on its own produces different winners. In full-market small caps the highest historical CAGR was **40.29%** (1- and 5-day returns, average turnover and illiquidity). In the fixed cohort it was **39.40%** (20-day return and relative turnover). These are retrospective maxima across 127 candidates per universe.

## Select on earlier returns, then evaluate later

We also ranked subsets using **only January 2020 through December 2024** CAGR, froze the winning specification, and evaluated it from cash on January 2, 2025 through September 30, 2026.

| Candidate pool | Subset selected through 2024 | 2020–2024 CAGR | Subsequent CAGR | Subsequent Sharpe | Seven-feature subsequent CAGR |
|---|---|---:|---:|---:|---:|
| Full-market small caps | 1-day return + volatility + illiquidity | 30.04% | 31.29% | 1.118 | 31.10% |
| Fixed-cohort small caps | 1-, 5- and 20-day returns + volatility | 22.73% | 32.82% | 1.305 | 32.39% |

In the full-market pool the earlier-period winner subsequently beat the seven-feature forest by only 0.20 percentage points per year and trailed the pure small-cap baseline (34.76%). The two-feature full-period winner in the fixed cohort was not the earlier-period winner. The pool, evaluation dates, and selection criterion are part of the result. This historical split reduces hindsight in choosing features; the later months had already been examined in the wider research project.

## Reproduce

The exhaustive result table contains 127 subsets × 2 pools × 3 periods = 762 rows. `2020` denotes the full 2020-start account, `2020-2024` its calibration segment, and `2025` the independent cash start on the overlapping recent dates. [All subset rankings](subset_results.csv) · [Leave-one-out results](leave_one_out.csv) · [Fixed test cohort](test_universe.csv)

First produce the full-market candidates from your own daily bars using the [Part 1 data contract](../part1_market/methods.md). The following commands run from the repository root. Daily quotes must cover every stock that can enter either monthly candidate pool.

```bash
python -m part3_factors.prepare --bars-dir data/by_symbol --master data/master.csv --calendar data/calendar.csv --market-candidates candidates.csv.gz --output-dir data/factor_study
python -m part3_factors.search --samples data/factor_study/samples.csv.gz --candidates data/factor_study/candidates.csv.gz --quotes data/quotes.csv.gz
```
