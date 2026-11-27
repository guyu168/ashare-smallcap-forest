"""Build monthly feature snapshots from one normalized daily CSV per stock."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd


FEATURES = ["mom1", "mom5", "mom20", "vol20", "turn20", "turn5_over_20", "illiquidity20"]


def monthly_features(bars, calendar, rebalance_days):
    """bars: one stock indexed by trading date; see the input contract in README."""
    bars = bars.reindex(calendar)
    active = bars.trade_status.eq(1) & bars.volume.gt(0)
    good = active & bars.price_conflict.eq(0) & bars.adj_factor.gt(0)
    price = (bars.close * bars.adj_factor).where(good)
    daily_return = price.pct_change(fill_method=None)
    turnover = bars.turnover_pct.where(active & bars.turnover_pct.ge(0))
    amount = bars.amount_yuan.where(bars.amount_yuan.gt(0))
    features = pd.DataFrame(index=calendar)
    for lag in (1, 5, 20):
        features[f"mom{lag}"] = price.pct_change(lag, fill_method=None)
    features["vol20"] = daily_return.rolling(20).std()
    features["turn20"] = turnover.rolling(20).mean()
    features["turn5_over_20"] = turnover.rolling(5).mean() / features.turn20.where(features.turn20.gt(0))
    features["illiquidity20"] = (daily_return.abs() / (amount / 1e8)).rolling(20).mean()
    return features.replace([np.inf, -np.inf], np.nan).shift(1).loc[rebalance_days]


def build_candidates(bars_dir, calendar, master, start, end, with_outcomes=False):
    rebalance = calendar[~calendar.to_period("M").duplicated()]
    rebalance = rebalance[(rebalance >= start) & (rebalance <= end)]
    next_rebalance = pd.Series(rebalance, index=rebalance).shift(-1)
    batches = []
    for stock in master.itertuples():
        if stock.list_date > end or (pd.notna(stock.delist_date) and stock.delist_date < start):
            continue
        data = pd.read_csv(bars_dir / f"{stock.symbol}.csv", parse_dates=["date"],
                           float_precision="round_trip").set_index("date").reindex(calendar)
        prior_cap = data.total_market_cap_yuan.shift(1)
        prior_amount = data.amount_yuan.rolling(20, min_periods=20).mean().shift(1)
        eligible = (data.trade_status.eq(1) & data.is_st.eq(0) & data.st_conflict.eq(0)
                    & prior_cap.gt(0) & prior_amount.ge(20_000_000)
                    & ((calendar - stock.list_date).days >= 365))
        if pd.notna(stock.delist_date):
            eligible &= calendar <= stock.delist_date
        dates = rebalance[eligible.reindex(rebalance).to_numpy()]
        if len(dates):
            features = monthly_features(data, calendar, dates)
            if with_outcomes:
                valid = (data.trade_status.eq(1) & data.volume.gt(0) & data.price_conflict.eq(0)
                         & data.adj_factor.gt(0))
                adjusted = (data.close * data.adj_factor).where(valid)
                marks = adjusted.ffill()
                if pd.notna(stock.delist_date):
                    marks.loc[marks.index > stock.delist_date] = 0.0
                exits = next_rebalance.loc[dates]
                features["exit_day"] = exits
                features["holding_return"] = marks.reindex(exits).to_numpy() / adjusted.loc[dates] - 1
            batches.append(features.assign(day=dates, symbol=stock.symbol, cap=prior_cap.loc[dates]))
    if not batches:
        raise ValueError("No eligible stock-months in the requested dates.")
    columns = ["day", "symbol", "cap", *FEATURES]
    if with_outcomes:
        columns += ["exit_day", "holding_return"]
    return pd.concat(batches, ignore_index=True)[columns].sort_values(["day", "cap", "symbol"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bars-dir", type=Path, required=True)
    parser.add_argument("--calendar", type=Path, required=True)
    parser.add_argument("--master", type=Path, required=True)
    parser.add_argument("--start", type=pd.Timestamp, default=pd.Timestamp("2020-01-01"))
    parser.add_argument("--end", type=pd.Timestamp, default=pd.Timestamp("2026-09-30"))
    parser.add_argument("--output", type=Path, default=Path("candidates.csv.gz"))
    args = parser.parse_args()
    calendar = pd.DatetimeIndex(pd.read_csv(args.calendar, parse_dates=["date"]).date)
    master = pd.read_csv(args.master, parse_dates=["list_date", "delist_date"])
    if not calendar.is_unique or not calendar.is_monotonic_increasing or not master.symbol.is_unique:
        raise ValueError("Expected an ordered trading calendar and unique stock codes.")
    build_candidates(args.bars_dir, calendar, master, args.start, args.end).to_csv(args.output, index=False)
