"""Prepare local study inputs from normalized data. Historical training rows stay local."""
import argparse
from pathlib import Path

import pandas as pd

from features import FEATURES
from train import training_samples

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("bars-dir", "master", "calendar", "market-candidates", "output-dir"):
        parser.add_argument("--"+key, required=True, type=Path)
    args = parser.parse_args()
    args.output_dir.mkdir(exist_ok=True, parents=True)
    data = training_samples(args.bars_dir, args.calendar, args.master)
    data.to_csv(args.output_dir/"samples.csv.gz", index=False)
    market = pd.read_csv(args.market_candidates, parse_dates=["day"], float_precision="round_trip")
    fixed = pd.read_csv(HERE/"test_universe.csv").symbol
    parts = []
    for name, universe in (("full_market", market), ("fixed500", market[market.symbol.isin(fixed)])):
        pool = universe.sort_values(["day","cap","symbol"]).groupby("day").head(60).copy()
        pool["cap_rank"] = pool.groupby("day").cumcount()+1
        parts.append(pool[["day","symbol","cap_rank",*FEATURES]].assign(pool=name))
    pd.concat(parts, ignore_index=True).to_csv(args.output_dir/"candidates.csv.gz", index=False)


if __name__ == "__main__":
    main()
