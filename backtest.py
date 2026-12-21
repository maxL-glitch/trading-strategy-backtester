"""
Moving-Average Crossover Backtester

Tests a simple momentum strategy on historical stock data: hold the stock while
its short-term moving average is above its long-term average, move to cash when
it falls below. Benchmarks the strategy against buy-and-hold and plots both.

Usage:  py backtest.py
"""

import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf

# ---- Configuration ----
TICKER = "AMD"
START = "2022-01-01"
END = "2026-12-19"
STARTING_CASH = 10_000
SHORT_WINDOW = 20
LONG_WINDOW = 50


def load_data(ticker, start, end):
    """Download daily prices and return a Date/Close DataFrame."""
    raw = yf.download(ticker, start=start, end=end, auto_adjust=True)
    # yfinance can return multi-level columns; flatten to a simple Date/Close frame.
    close = raw["Close"]
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]
    return pd.DataFrame({"Date": raw.index, "Close": close.values})


def run_backtest(df):
    """Add moving averages, trade signals, and portfolio values to df."""
    df["MA_short"] = df["Close"].rolling(SHORT_WINDOW).mean()
    df["MA_long"] = df["Close"].rolling(LONG_WINDOW).mean()

    # Hold (1) when short MA is above long MA, else cash (0).
    # Shift by one day so we act on a confirmed signal, not the current bar.
    df["Position"] = (df["MA_short"] > df["MA_long"]).astype(int).shift(1).fillna(0)

    df["Daily_Return"] = df["Close"].pct_change().fillna(0)
    df["Strategy_Return"] = df["Daily_Return"] * df["Position"]

    df["Strategy_Value"] = (1 + df["Strategy_Return"]).cumprod() * STARTING_CASH
    df["BuyHold_Value"] = (1 + df["Daily_Return"]).cumprod() * STARTING_CASH
    return df


def summarize(df):
    """Print a performance comparison and return the two final values."""
    final_strategy = df["Strategy_Value"].iloc[-1]
    final_buyhold = df["BuyHold_Value"].iloc[-1]
    strat_pct = (final_strategy / STARTING_CASH - 1) * 100
    hold_pct = (final_buyhold / STARTING_CASH - 1) * 100
    trades = int((df["Position"].diff().abs() == 1).sum())

    print(f"\n{TICKER}  {df['Date'].iloc[0].date()} to {df['Date'].iloc[-1].date()}")
    print(f"Strategy: {SHORT_WINDOW}/{LONG_WINDOW}-day MA crossover | {trades} trades")
    print("-" * 40)
    print(f"Strategy:   ${final_strategy:,.2f}  ({strat_pct:+.1f}%)")
    print(f"Buy & Hold: ${final_buyhold:,.2f}  ({hold_pct:+.1f}%)")
    winner = "Strategy" if final_strategy > final_buyhold else "Buy & Hold"
    print(f"Winner: {winner}")
    return final_strategy, final_buyhold


def plot(df):
    """Save a two-panel chart: price with MAs, and portfolio value comparison."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 9))

    ax1.plot(df["Date"], df["Close"], label="Price", color="black", linewidth=1)
    ax1.plot(df["Date"], df["MA_short"], label=f"{SHORT_WINDOW}-day MA")
    ax1.plot(df["Date"], df["MA_long"], label=f"{LONG_WINDOW}-day MA")
    ax1.set_title(f"{TICKER} Price and Moving Averages")
    ax1.set_ylabel("Price ($)")
    ax1.legend()
    ax1.grid(alpha=0.3)

    ax2.plot(df["Date"], df["Strategy_Value"], label="Strategy", color="tab:green")
    ax2.plot(df["Date"], df["BuyHold_Value"], label="Buy & Hold", color="tab:gray")
    ax2.set_title("Portfolio Value: Strategy vs. Buy-and-Hold")
    ax2.set_ylabel("Value ($)")
    ax2.legend()
    ax2.grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig("backtest_chart.png", dpi=120)
    print("Chart saved as backtest_chart.png")


def main():
    df = load_data(TICKER, START, END)
    df = run_backtest(df)
    summarize(df)
    plot(df)


if __name__ == "__main__":
    main()
