"""Fit every nonempty feature subset. Run as python -m part3_factors.search."""
import argparse
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from backtest import quote_panel, replay
from features import FEATURES
from select_stocks import predict
from train import train


def metrics(nav):
    values = np.r_[1.0, nav.to_numpy()]
    daily = values[1:] / values[:-1] - 1
    years = (nav.index[-1] - nav.index[0]).days / 365.2425
    return dict(cagr=values[-1] ** (1 / years) - 1, sharpe=np.sqrt(252)*daily.mean()/daily.std(ddof=1),
                max_drawdown=(values / np.maximum.accumulate(values) - 1).min())


def search(samples, candidates, quotes, output):
    candidates = candidates.sort_values(["pool", "day", "cap_rank"])
    groups = candidates.groupby(["pool", "day"])
    if not groups.symbol.nunique().eq(60).all() or not groups.size().eq(60).all():
        raise ValueError("Each monthly candidate pool must contain 60 unique stocks.")
    names = pd.Index(sorted(candidates.symbol.unique()))
    days, panel, delist = quote_panel(quotes, names)
    windows = {}
    for year in (2020, 2025):
        mask = (days >= f"{year}-01-01") & (days <= "2026-09-30")
        windows[year] = days[mask], {k: v[mask] for k, v in panel.items()}
    rows = []
    for count in range(1, 8):
        for subset in combinations(FEATURES, count):
            model = train(samples, list(subset))
            scored = candidates.assign(score=predict(candidates, model))
            scored = scored.sort_values(["pool","day","score","cap_rank"], ascending=[True,True,False,True])
            picks = scored.groupby(["pool","day"]).head(30).sort_values(["pool","day","cap_rank"])
            for pool, selected in picks.groupby("pool"):
                by_day = {d: names.get_indexer(g.symbol) for d, g in selected.groupby("day")}
                for year, (dates, book) in windows.items():
                    schedule = {d: ids for d,ids in by_day.items() if dates[0] <= d <= dates[-1]}
                    if list(schedule) != list(dates[~dates.to_period("M").duplicated()]):
                        raise ValueError("Missing monthly targets.")
                    nav = replay(dates, book, schedule, delist).nav
                    spec = dict(pool=pool, factors="+".join(subset), count=count)
                    rows.append(dict(**spec, window=str(year), **metrics(nav)))
                    if year == 2020:
                        rows.append(dict(**spec, window="2020-2024", **metrics(nav.loc[:"2024-12-31"])))
        print(f"Completed subsets with {count} features", flush=True)
    table = pd.DataFrame(rows).sort_values(["pool","window","cagr"],ascending=[True,True,False])
    table.to_csv(output, index=False)
    omissions = []
    for (pool, window), group in table.groupby(["pool", "window"]):
        indexed = group.set_index("factors")
        full = indexed.loc["+".join(FEATURES)]
        for feature in FEATURES:
            reduced = indexed.loc["+".join(f for f in FEATURES if f != feature)]
            omissions.append(dict(pool=pool, window=window, omitted=feature, full_cagr=full.cagr,
                                  reduced_cagr=reduced.cagr, change_if_removed=reduced.cagr-full.cagr,
                                  reduced_sharpe=reduced.sharpe))
    pd.DataFrame(omissions).to_csv(output.with_name("leave_one_out.csv"), index=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("samples", "candidates", "quotes"):
        parser.add_argument("--"+key, required=True, type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("subset_results.csv"))
    args = parser.parse_args()
    samples = pd.read_csv(args.samples, parse_dates=["day","exit_day"], float_precision="round_trip")
    candidates = pd.read_csv(args.candidates, parse_dates=["day"], float_precision="round_trip")
    quotes = pd.read_csv(args.quotes, parse_dates=["date","delist_date"], float_precision="round_trip")
    search(samples, candidates, quotes, args.output)
