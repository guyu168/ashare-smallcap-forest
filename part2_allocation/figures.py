"""Compare the main-board small-cap forest, broad low-turnover stocks and their allocation."""
from pathlib import Path

import pandas as pd

from charts import figure, finish, line, percentage_axis, performance

HERE = Path(__file__).resolve().parent


def main():
    summary = []
    for year in (2020, 2025):
        curves = pd.read_csv(HERE/f"daily_{year}.csv", index_col="date",parse_dates=True)
        for name, nav in curves.items():
            summary.append(dict(start=nav.index[0],end=nav.index[-1],method=name,**performance(nav)))
        if year == 2020:
            fig, (top,bottom) = figure("Do low-turnover stocks cushion small-cap drawdowns?",True)
            for key in ("forest","low","equal"):
                line(top,curves[key],key)
                line(bottom,curves[key]/curves[key].cummax().clip(lower=1)-1,key)
            top.set_ylabel("Portfolio value\n(initial capital = 1)")
            bottom.set_ylabel("Drawdown")
            percentage_axis(bottom)
            finish(fig,top,HERE/"risk_comparison.png")
    pd.DataFrame(summary).to_csv(HERE/"comparison.csv",index=False)


if __name__ == "__main__":
    main()
