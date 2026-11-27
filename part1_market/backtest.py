"""Replay three monthly 30-stock portfolios using raw closes and adjusted units."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from select_stocks import ROOT, STRATEGIES


def replay(days, quotes, schedule, delist, weights=None):
    capital = 1_000_000.0
    cash = capital
    units = np.zeros(len(delist))
    previous = np.zeros_like(units)
    records = []
    for i, day in enumerate(days):
        close = quotes["close"][i]
        adjusted = close * quotes["adj_factor"][i]
        marks = np.where(np.isfinite(adjusted), adjusted, previous)
        expired = delist < day.to_datetime64()
        units[expired] = 0.0
        positions = units * marks
        before = cash + positions.sum()
        buy_fee = 0.0003 + 0.0002
        sell_fee = buy_fee + (0.001 if day < pd.Timestamp("2023-08-28") else 0.0005)
        bought = sold = 0.0
        if day in schedule:
            order = schedule[day]
            selected = np.zeros(len(units), dtype=bool)
            selected[order] = True
            sellable = (close > quotes["down_limit"][i]) & ~expired
            buyable = (close < quotes["up_limit"][i]) & ~expired
            exits = ~selected & sellable & (units > 0)
            sold = positions[exits].sum()
            units[exits] = 0.0
            cash += sold * (1 - sell_fee)
            allocation = np.full(len(order), 1 / 30) if weights is None else weights[day]
            if len(order) != len(allocation) or not np.isclose(sum(allocation), 1) or np.min(allocation) < 0:
                raise ValueError("Invalid portfolio weights")
            targets = (cash + np.dot(units, marks)) * allocation
            for j, target in zip(order, targets):
                if sellable[j] and units[j] * marks[j] > target:
                    lots = np.floor((units[j] * marks[j] - target) / (100 * close[j]))
                    value = lots * 100 * close[j]
                    units[j] -= value / marks[j]
                    cash += value * (1 - sell_fee)
                    sold += value
            for j, target in zip(order, targets):
                if buyable[j]:
                    budget = min(max(target - units[j] * marks[j], 0), max(cash, 0) / 1.01)
                    value = 100 * close[j] * np.floor(budget / (100 * close[j]))
                    units[j] += value / marks[j]
                    cash -= value * (1 + buy_fee)
                    bought += value
        equity = cash + np.dot(units, marks)
        if not np.isclose(equity, before - bought * buy_fee - sold * sell_fee, rtol=1e-10):
            raise ArithmeticError(f"Cash reconciliation failed on {day}")
        records.append((equity / capital, (bought + sold) / before))
        previous = marks
    return pd.DataFrame(records, index=days, columns=["nav", "traded"])


def quote_panel(quote_rows, names):
    days = pd.DatetimeIndex(sorted(quote_rows.date.unique()))
    if not names.isin(quote_rows.symbol.unique()).all():
        raise ValueError("Every target stock needs quote coverage.")
    close_fields = ("close", "adj_factor", "up_limit", "down_limit")
    quotes = {field: quote_rows.pivot(index="date", columns="symbol", values=field)
              .reindex(index=days, columns=names).to_numpy() for field in close_fields}
    delist = quote_rows.groupby("symbol").delist_date.min().reindex(names).to_numpy(dtype="datetime64[ns]")
    return days, quotes, delist


def run(quote_rows, targets, out):
    if targets.duplicated(["strategy", "day", "symbol"]).any() or set(targets.strategy) != set(STRATEGIES):
        raise ValueError("Expected unique target stocks for each of the three strategies.")
    names = pd.Index(sorted(targets.symbol.unique()))
    days, quotes, delist = quote_panel(quote_rows, names)
    summaries = []
    out.mkdir(parents=True, exist_ok=True)
    for year in (2020, 2025):
        mask = (days >= f"{year}-01-01") & (days <= "2026-09-30")
        dates = days[mask]
        expected = dates[~dates.to_period("M").duplicated()]
        if len(dates) == 0 or dates[0] != pd.Timestamp(f"{year}-01-02") or dates[-1] != pd.Timestamp("2026-09-30"):
            raise ValueError(f"Quote coverage is incomplete for the {year} backtest.")
        panel = {k: v[mask] for k, v in quotes.items()}
        nav = pd.DataFrame(index=dates)
        for strategy in STRATEGIES:
            chosen = targets[(targets.strategy == strategy) & targets.day.between(dates[0], dates[-1])]
            schedule = {day: names.get_indexer(g.sort_values("cap_rank").symbol)
                        for day, g in chosen.groupby("day")}
            if list(schedule) != list(expected) or any(len(ids) != 30 for ids in schedule.values()):
                raise ValueError(f"Expected 30 positions per rebalance for {strategy}.")
            frame = replay(dates, panel, schedule, delist)
            nav[strategy] = frame.nav
            returns = frame.nav / frame.nav.shift(1, fill_value=1) - 1
            path = np.r_[1.0, frame.nav]
            years = (dates[-1] - dates[0]).days / 365.2425
            summaries.append(dict(start=dates[0], end=dates[-1], months=len(schedule), strategy=strategy,
                                  cagr=path[-1]**(1/years)-1, sharpe=np.sqrt(252)*returns.mean()/returns.std(),
                                  max_drawdown=(path / np.maximum.accumulate(path) - 1).min(),
                                  annual_turnover=frame.traded.sum() / (2*years), net_return=path[-1]-1))
        nav.to_csv(out / f"daily_{year}.csv", index_label="date")
    pd.DataFrame(summaries).to_csv(out / "comparison.csv", index=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quotes", type=Path, required=True)
    parser.add_argument("--targets", type=Path, default=ROOT / "results/targets.csv.gz")
    parser.add_argument("--output", type=Path, default=Path("replay"))
    args = parser.parse_args()
    quotes = pd.read_csv(args.quotes, parse_dates=["date", "delist_date"], float_precision="round_trip")
    targets = pd.read_csv(args.targets, parse_dates=["day"])
    run(quotes, targets, args.output)


if __name__ == "__main__":
    main()
