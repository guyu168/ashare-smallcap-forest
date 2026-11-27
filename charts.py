"""Shared figure styles and performance conventions for the three studies."""
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

STYLES = {
    "size30": ("Small-cap baseline", "#006BA4", "-"),
    "forest30": ("Market-wide forest", "#CA4800", "-."),
    "size60_forest30": ("Small-cap forest", "#8D3081", "-"),
    "csi300": ("CSI 300 price index", "#222222", "--"),
    "excess": ("Cumulative relative return", "#007963", "-"),
    "forest": ("Small-cap forest · fixed cohort", "#8D3081", "-"),
    "low": ("Low-turnover stocks", "#007963", "--"),
    "equal": ("50/50 stock-level blend", "#C84B06", "-"),
}


def line(ax, values, key):
    label, color, style = STYLES[key]
    ax.plot(values.index, values, label=label, color=color, linestyle=style, linewidth=1.65)


def figure(title, extra_panel=False):
    if extra_panel:
        fig, axes = plt.subplots(2, 1, figsize=(10, 5.6), sharex=True, height_ratios=[1.75, 1])
    else:
        fig, ax = plt.subplots(figsize=(10, 4.7))
        axes = [ax]
    fig.suptitle(title, x=.10, y=.98, ha="left", fontweight="bold", fontsize=15)
    for axis in axes:
        axis.spines[["top","right"]].set_visible(False)
        axis.grid(axis="y",alpha=.22)
        axis.margins(x=.005)
    axes[-1].xaxis.set_major_locator(mdates.YearLocator())
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.subplots_adjust(left=.10,right=.98,bottom=.10,top=.82,hspace=.23)
    return fig, axes


def finish(fig, top, path):
    top.legend(loc="lower left", bbox_to_anchor=(0,1.01), ncol=4, fontsize=9, frameon=False)
    fig.savefig(path, dpi=135, facecolor="white")
    plt.close(fig)


def percentage_axis(axis):
    axis.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    axis.axhline(0,color="#727272",lw=.7)


def performance(nav):
    values = np.r_[1.,nav.to_numpy()]
    r = values[1:]/values[:-1]-1
    years = (nav.index[-1]-nav.index[0]).days / 365.2425
    return dict(cagr=values[-1]**(1/years)-1, terminal_return=values[-1]-1,
                annual_vol=r.std(ddof=1)*np.sqrt(252), sharpe=r.mean()/r.std(ddof=1)*np.sqrt(252),
                max_drawdown=(values/np.maximum.accumulate(values)-1).min())
