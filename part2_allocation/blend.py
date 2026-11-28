"""Replay monthly sleeve weights at the stock level; python -m part2_allocation.blend."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from part1_market.backtest import quote_panel, replay


HERE = Path(__file__).resolve().parent
GRID = np.arange(21) / 20


def market_members(candidates, targets):
    """Use the Part 1 small-cap forest and independently rank turnover across the main boards."""
    forest = targets.loc[targets.strategy.eq("size60_forest30")].sort_values(["day", "cap_rank"])
    low = candidates.loc[candidates.turn20.gt(0)].sort_values(["day", "turn20", "symbol"])
    low = low.groupby("day").head(30)
    if set(forest.day) != set(low.day):
        raise ValueError("The two sleeves must cover the same rebalance dates.")
    members = pd.concat([forest.assign(sleeve="forest"), low.assign(sleeve="low")], ignore_index=True)
    members["order"] = members.groupby(["day", "sleeve"]).cumcount() + 1
    return members[["day", "sleeve", "order", "symbol"]].sort_values(["day", "sleeve", "order"])


def portfolio(dates, panel, delist, sleeves, fractions):
    schedule, allocations = {}, {}
    for day, fraction in fractions.items():
        forest, low = sleeves[day]
        weights = {}
        # The archived simulator interleaves the two sleeves for its buy queue.
        for a, b in zip(forest, low):
            if fraction > 0:
                weights[a] = weights.get(a, 0) + fraction / 30
            if fraction < 1:
                weights[b] = weights.get(b, 0) + (1 - fraction) / 30
        schedule[day] = np.array(list(weights), dtype=int)
        allocations[day] = np.array(list(weights.values()))
    return replay(dates, panel, schedule, delist, allocations).nav


def rolling_weights(history, months):
    result = pd.Series(0.5, index=months)
    for day in months:
        past = history.loc[history.index < day].tail(504)
        if len(past) == 504:
            returns = past.forest.to_numpy()[:, None] * GRID + past.low.to_numpy()[:, None] * (1-GRID)
            result.loc[day] = GRID[np.argmax(returns.mean(axis=0) / returns.std(axis=0, ddof=1))]
    return result


def run(quotes, members, out):
    names = pd.Index(sorted(members.symbol.unique()))
    days, book, delist = quote_panel(quotes, names)
    sleeves = {}
    for day, group in members.groupby("day"):
        def ordered(label):
            rows = group.loc[group.sleeve == label].sort_values("order")
            if len(rows) != 30 or rows.symbol.nunique() != 30:
                raise ValueError(f"Incomplete {label} sleeve on {day}")
            return names.get_indexer(rows.symbol)
        sleeves[day] = (ordered("forest"), ordered("low"))
    out.mkdir(parents=True, exist_ok=True)
    for year in (2020, 2025):
        mask = (days >= f"{year}-01-01") & (days <= "2026-09-30")
        dates = days[mask]
        months = dates[~dates.to_period("M").duplicated()]
        panel = {k:v[mask] for k,v in book.items()}
        def fixed(w):
            return portfolio(dates, panel, delist, sleeves, pd.Series(w, index=months))
        nav = pd.DataFrame({"forest":fixed(1.), "low":fixed(0.), "equal":fixed(.5)})
        if year == 2020:
            daily = nav[["forest","low"]].div(nav[["forest","low"]].shift(1, fill_value=1)) - 1
            rolling = rolling_weights(daily, months)
            calibration = {}
            for w in GRID:
                series = fixed(w).loc[:"2024-12-31"]
                ret = series.div(series.shift(1,fill_value=1)) - 1
                calibration[w] = np.sqrt(252)*ret.mean()/ret.std()
            frozen = max(calibration, key=calibration.get)
            pd.Series(calibration,name="sharpe").rename_axis("forest_weight").to_csv(out/"calibration.csv")
        else:
            nav["frozen"] = fixed(frozen)
        nav["rolling"] = portfolio(dates, panel, delist, sleeves, rolling.loc[months])
        nav.to_csv(out/f"daily_{year}.csv", index_label="date")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quotes",type=Path,required=True)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--members", type=Path, default=HERE/"monthly_sleeves.csv.gz")
    source.add_argument("--market-candidates", type=Path, help="Rebuild holdings from the full Part 1 monthly candidate snapshots.")
    parser.add_argument("--targets", type=Path, default=HERE.parent/"results/targets.csv.gz")
    parser.add_argument("--output",type=Path,default=HERE)
    args = parser.parse_args()
    quotes = pd.read_csv(args.quotes,parse_dates=["date","delist_date"],float_precision="round_trip")
    if args.market_candidates:
        candidates = pd.read_csv(args.market_candidates, usecols=["day", "symbol", "turn20"],
                                 parse_dates=["day"], float_precision="round_trip")
        targets = pd.read_csv(args.targets, parse_dates=["day"])
        members = market_members(candidates, targets)
        args.output.mkdir(parents=True, exist_ok=True)
        members.to_csv(args.output/"monthly_sleeves.csv.gz", index=False)
    else:
        members = pd.read_csv(args.members,parse_dates=["day"])
    run(quotes,members,args.output)
