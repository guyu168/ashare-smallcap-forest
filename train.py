"""Fit the monthly relative-return forest and serialize its trees and imputation values."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from features import FEATURES, build_candidates


ROOT = Path(__file__).resolve().parent
CUTOFF = pd.Timestamp("2020-01-01")


def fit_forest(x, y, seed=42, tree_count=64, max_depth=3, min_leaf=80):
    rng = np.random.default_rng(seed)

    def squared_loss(labels):
        return np.sum((labels - labels.mean()) ** 2)

    def grow(values, labels, depth):
        n = len(labels)
        if depth >= max_depth or n < 2 * min_leaf:
            return float(labels.mean())
        column = int(rng.choice(values.shape[1], size=1, replace=False)[0])
        if np.all(labels == labels[0]):
            return float(labels.mean())
        v = values[:, column]
        order = np.argsort(v, kind="stable")
        sorted_v = v[order]
        cuts = np.flatnonzero(sorted_v[1:] > sorted_v[:-1]) + 1
        cuts = cuts[(cuts >= min_leaf) & (n - cuts >= min_leaf)]
        if not len(cuts):
            return float(labels.mean())
        sums = np.cumsum(labels[order])
        deviations = sums[cuts - 1] - (cuts / n) * sums[-1]
        gains = deviations ** 2 * (n / (cuts * (n - cuts)))
        best_loss = squared_loss(labels)
        best_cut = None
        for cut in cuts[gains >= gains.max() * (1 - 1e-12)]:
            midpoint = (sorted_v[cut - 1] + sorted_v[cut]) / 2
            threshold = midpoint if midpoint > sorted_v[cut - 1] else sorted_v[cut]
            left = v < threshold
            loss = squared_loss(labels[left]) + squared_loss(labels[~left])
            if loss < best_loss:
                best_loss, best_cut = loss, threshold
        if best_cut is None:
            return float(labels.mean())
        left = v < best_cut
        return [column, float(best_cut), grow(values[left], labels[left], depth + 1),
                grow(values[~left], labels[~left], depth + 1)]

    forest = []
    for _ in range(tree_count):
        rows = rng.integers(0, len(y), size=len(y))
        forest.append(grow(x[rows], y[rows], 0))
    return forest


def train(samples, features=FEATURES):
    rows = samples.loc[(samples.exit_day < CUTOFF) & (samples.day < samples.exit_day)].copy()
    rows = rows.sort_values(["day", "cap_rank"])
    if rows.empty or rows.duplicated(["day", "symbol"]).any() or not rows.groupby("day").size().eq(60).all():
        raise ValueError("Expected all 60 candidates per training month, with pre-2020 exits.")
    rows = rows.dropna(subset=["holding_return"])
    median_return = rows.groupby("day").holding_return.transform("median")
    above = rows.holding_return.gt(median_return)
    x = rows[features].replace([np.inf, -np.inf], np.nan)
    medians = x.median()
    if medians.isna().any():
        raise ValueError("Each training feature needs at least one observation.")
    trees = fit_forest(x.fillna(medians).to_numpy(), above.to_numpy(dtype=float))
    return {"features": features, "training_medians": medians.to_dict(), "seed": 42,
            "training_label": "next monthly holding return above training pool median",
            "label_cutoff_exclusive": str(CUTOFF.date()), "trees": trees}


def training_samples(bars_dir, calendar_path, master_path):
    calendar = pd.DatetimeIndex(pd.read_csv(calendar_path, parse_dates=["date"]).date)
    master = pd.read_csv(master_path, parse_dates=["list_date", "delist_date"])
    cohort = pd.read_csv(ROOT / "examples/training_universe.csv")
    master = cohort.merge(master, on="symbol", how="left", validate="one_to_one")
    if master.list_date.isna().any():
        raise ValueError("The security master must cover every training stock.")
    candidates = build_candidates(bars_dir, calendar, master, pd.Timestamp("2010-02-01"),
                                  pd.Timestamp("2019-12-31"), with_outcomes=True)
    samples = candidates.groupby("day").head(60).copy()
    samples["cap_rank"] = samples.groupby("day").cumcount() + 1
    return samples


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--samples", type=Path, help="Local training stock-month CSV.")
    source.add_argument("--bars-dir", type=Path, help="Normalized daily bars, one CSV per stock.")
    parser.add_argument("--master", type=Path)
    parser.add_argument("--calendar", type=Path)
    parser.add_argument("--output", type=Path, default=Path("forest_retrained.json"))
    args = parser.parse_args()
    if args.samples:
        samples = pd.read_csv(args.samples, parse_dates=["day", "exit_day"], float_precision="round_trip")
    else:
        if not args.master or not args.calendar:
            parser.error("--bars-dir requires --master and --calendar")
        samples = training_samples(args.bars_dir, args.calendar, args.master)
    args.output.write_text(json.dumps(train(samples), allow_nan=False), encoding="utf-8")
    print(f"Saved fitted forest to {args.output}")
