"""Compare the three net strategy accounts with the CSI 300 price index."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import MaxNLocator, PercentFormatter

from charts import STYLES, figure, finish, line, performance


HERE = Path(__file__).resolve().parent
KEYS = ["size30", "forest30", "size60_forest30"]


def plot_strategy(ax, nav, key):
    """Use a single percentage axis for all three cumulative return series."""
    curves = [
        (nav[key] - 1, "Strategy", "#185A98", "-", 1.65),
        (nav.csi300 - 1, "CSI 300", "#292929", "--", 1.3),
        (nav[key + "_relative_return"], "Excess vs. CSI 300", "#BB4000", "-.", 1.45),
    ]
    for values, label, color, style, width in curves:
        ax.plot(nav.index, values, label=label, color=color, ls=style, lw=width)
    ax.axhline(0, color="#848484", lw=0.65, zorder=0)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DEE2E6", lw=0.7)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(nav.index[0], nav.index[-1])
    years = pd.to_datetime(["2020-01-02", "2022-01-01", "2024-01-01", "2026-01-01"])
    ax.set_xticks(years, [str(date.year) for date in years])
    ax.yaxis.set_major_locator(MaxNLocator(nbins=6))
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.tick_params(labelsize=10, length=3)
    ax.set_title(STYLES[key][0], fontsize=13, fontweight="bold", loc="left", pad=9)


def strategy_figure(nav, keys, path):
    single = len(keys) == 1
    fig, panels = plt.subplots(1, len(keys), sharey=True, squeeze=False,
                               figsize=(7.5 if single else 15, 4.8))
    axes = panels[0]
    for ax, key in zip(axes, keys):
        plot_strategy(ax, nav, key)
    axes[0].set_ylabel("Cumulative return", fontsize=11)
    left = 0.12 if single else 0.06
    fig.subplots_adjust(left=left, right=0.985, top=0.73, bottom=0.10, wspace=0.11)
    fig.text(left, 0.95, "Strategy returns against the CSI 300", fontsize=17,
             weight="bold", va="top")
    fig.text(left, 0.875, "2 Jan 2020 to 30 Sep 2026", fontsize=11, color="#454545")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper left",
               bbox_to_anchor=(left, 0.859), ncol=3, frameon=False,
               borderaxespad=0, handlelength=3)
    fig.savefig(path, dpi=150, facecolor="white", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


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
        nav[key+"_relative_return"] = nav[key]/nav.csi300-1
        strategy_figure(nav, [key], HERE/f"{key}_vs_csi300.png")
    strategy_figure(nav, KEYS, HERE/"strategies_side_by_side.png")
    fig, (ax,) = figure("Three monthly stock portfolios and the CSI 300")
    for key in [*KEYS, "csi300"]:
        line(ax,nav[key],key)
    ax.set_ylabel("Portfolio value (initial capital = 1)")
    finish(fig,ax,HERE/"overview.png")

    wealth = nav[[*KEYS, "csi300"]]
    if not np.isfinite(wealth).all().all() or (wealth <= 0).any().any():
        raise ValueError("Cumulative log returns require finite, positive portfolio values.")
    log_returns = np.log(wealth)  # All four series use one unit of initial capital.
    fig, (ax,) = figure("Cumulative log returns of the three portfolios and the CSI 300")
    ax.axhline(0, color="#727272", linewidth=0.7, zorder=0)
    for key in log_returns:
        line(ax, log_returns[key], key)
    ax.set_ylabel("Cumulative log return")
    finish(fig, ax, HERE / "cumulative_log_returns.png")

    nav.to_csv(HERE/"daily_comparison.csv",index_label="date")
    pd.DataFrame(stats).to_csv(HERE/"benchmark_summary.csv",index=False)


if __name__ == "__main__":
    main()
