# Trading Strategy Backtester

A Python tool that backtests a moving-average crossover trading strategy on real
historical stock data and compares it against a simple buy-and-hold approach.

## What it does

The strategy is a simple momentum rule:

- **Hold** the stock when its short-term (20-day) moving average is above its
  long-term (50-day) moving average
- **Move to cash** when the short-term average crosses below the long-term average

The backtester simulates following this rule day by day on historical prices,
tracks a portfolio's value over time, and benchmarks it against buy-and-hold to
see whether the timing strategy actually beat simply holding the stock.

## Example result

Run on AMD (2022–2024):

```
AMD  2022-01-03 to 2024-12-30
Strategy: 20/50-day MA crossover | 16 trades
----------------------------------------
Strategy:   $7,489.69  (-25.1%)
Buy & Hold: $8,149.63  (-18.5%)
Winner: Buy & Hold
```

![Backtest chart](backtest_chart.png)

## Key finding

Testing across different stocks and time periods showed a clear pattern: the
crossover strategy **only outperforms buy-and-hold in sustained downtrends**,
where stepping out to cash avoids losses. In steady uptrends it underperforms
(it sits in cash and misses gains), and in choppy, sideways markets it does
worst of all, getting repeatedly "whipsawed" by buying high and selling low on
false signals.

## How it works

Everything runs on pandas:

- `yfinance` downloads historical daily prices
- `.rolling().mean()` computes the moving averages
- Vectorized pandas operations generate the buy/sell signals and compute daily
  returns and cumulative portfolio value (no manual loops)
- A one-day signal lag is applied so the strategy only trades on confirmed
  signals, avoiding lookahead bias
- `matplotlib` plots the price with moving averages and the strategy-vs-buy-and-hold
  portfolio value

## Setup

Requires Python 3.9+ and three packages:

```
pip install pandas matplotlib yfinance
```

## Usage

```
python backtest.py
```

Edit the configuration at the top of `backtest.py` to test different scenarios:

- `TICKER` — any stock or ETF symbol (e.g. "AAPL", "SPY", "NVDA")
- `START` / `END` — the date range to test
- `SHORT_WINDOW` / `LONG_WINDOW` — the moving-average lengths

It prints a performance comparison and saves a chart as `backtest_chart.png`.

## Notes & limitations

- Results are highly sensitive to the chosen time window — the same stock and
  strategy can look like a winner or a loser depending on the start and end dates.
- The backtest ignores trading costs and taxes, which would reduce the returns of
  an active strategy that trades frequently.
- `yfinance` pulls data from Yahoo Finance, an unofficial source suitable for
  personal and educational projects.

## Possible extensions

- Add a second strategy (e.g. a "buy the dip" mean-reversion rule) and compare
- Add risk metrics such as maximum drawdown and volatility
- Backtest across a basket of stocks and summarize where the strategy wins vs. loses
