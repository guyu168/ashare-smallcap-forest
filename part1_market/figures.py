"""Compare the three net strategy accounts with the CSI 300 price index."""
from pathlib import Path
from shutil import copyfile

import pandas as pd

from charts import STYLES, figure, finish, line, percentage_axis, performance


HERE = Path(__file__).resolve().parent
KEYS = ["size30", "forest30", "size60_forest30"]


def main():
    nav = pd.read_csv(HERE.parent/"results/daily_2020.csv",index_col="date",parse_dates=True)
    close = pd.read_csv(HERE/"csi300.csv",index_col="date",parse_dates=True).close
    if not nav.index.equals(close.index) or close.isna().any() or not close.gt(0).all():
        raise ValueError("Benchmark coverage must match every strategy date.")
    nav["csi300"] = close / close.iloc[0]
    stats = []
    for key in [*KEYS, "csi300"]:
        stats.append(dict(strategy=key, **performance(nav[key])))
    for key in KEYS:
        excess = nav[key]/nav.csi300-1
        nav[key+"_relative_return"] = excess
        fig, (top, bottom) = figure(STYLES[key][0]+" versus the CSI 300", True)
        line(top, nav[key], key)
        line(top, nav.csi300, "csi300")
        top.set_ylabel("Portfolio value\n(initial capital = 1)")
        line(bottom, excess, "excess")
        percentage_axis(bottom)
        bottom.set_ylabel("Cumulative\nrelative return")
        finish(fig,top,HERE/f"{key}_vs_csi300.png")
    fig, (ax,) = figure("Three monthly stock portfolios and the CSI 300")
    for key in [*KEYS, "csi300"]:
        line(ax,nav[key],key)
    ax.set_ylabel("Portfolio value (initial capital = 1)")
    finish(fig,ax,HERE/"overview.png")
    copyfile(HERE/"overview.png", HERE.parent/"results/net_value.png")
    nav.to_csv(HERE/"daily_comparison.csv",index_label="date")
    pd.DataFrame(stats).to_csv(HERE/"benchmark_summary.csv",index=False)


if __name__ == "__main__":
    main()
