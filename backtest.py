"""Compatibility entry point; the market backtest lives in part1_market."""
from part1_market.backtest import main, quote_panel, replay, run

if __name__ == "__main__":
    main()
