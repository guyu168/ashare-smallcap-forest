"""Score eligible stock-months with frozen trees and build three target portfolios."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "models" / "forest.json"
STRATEGIES = ("size30", "forest30", "size60_forest30")


def predict(candidates, model):
    columns = model["features"]
    data = candidates[columns].replace([np.inf, -np.inf], np.nan)
    values = data.fillna(pd.Series(model["training_medians"])).to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("Every feature requires a finite training median.")
    total = np.zeros(len(values))

    def add_leaf(tree, rows):
        if isinstance(tree, list):
            column, threshold, left, right = tree
            mask = values[rows, column] < threshold
            add_leaf(left, rows[mask])
            add_leaf(right, rows[~mask])
        else:
            total[rows] += tree

    rows = np.arange(len(values))
    for tree in model["trees"]:
        add_leaf(tree, rows)
    return total / len(model["trees"])


def select(candidates, model):
    if candidates.duplicated(["day", "symbol"]).any() or candidates[["day", "symbol"]].isna().any().any():
        raise ValueError("Expected one row per date and stock.")
    if not np.isfinite(candidates.cap).all() or candidates.cap.le(0).any():
        raise ValueError("cap must be the positive prior-close total market cap.")
    if candidates.empty or candidates.groupby("day").size().min() < 60:
        raise ValueError("Each rebalance needs at least 60 eligible stocks.")
    ranked = candidates[["day", "symbol", "cap"]].assign(score=predict(candidates, model))
    ranked = ranked.sort_values(["day", "cap", "symbol"])
    ranked["cap_rank"] = ranked.groupby("day").cumcount() + 1
    performance = ranked.sort_values(["day", "score", "cap_rank"], ascending=[True, False, True])
    targets = []
    for strategy, pool in zip(STRATEGIES, (ranked, performance, performance[performance.cap_rank <= 60])):
        chosen = pool.groupby("day").head(30).sort_values(["day", "cap_rank"])
        targets.append(chosen.assign(strategy=strategy))
    return pd.concat(targets, ignore_index=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", type=Path, default=ROOT / "examples/candidates.csv.gz")
    parser.add_argument("--model", type=Path, default=MODEL)
    parser.add_argument("--output", type=Path, default=Path("targets.csv"))
    args = parser.parse_args()
    panel = pd.read_csv(args.candidates, parse_dates=["day"], float_precision="round_trip")
    model = json.loads(args.model.read_text(encoding="utf-8"))
    targets = select(panel, model)
    targets.to_csv(args.output, index=False)
    print(f"Saved {len(targets)} target rows to {args.output}")


if __name__ == "__main__":
    main()
