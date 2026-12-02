"""Defensive portfolio strategy: data, backtest and performance metrics.

This module reproduces the calculations in the group notebook exactly.
The only difference is that the inputs (weights, transaction cost,
rebalancing months) are function arguments instead of global variables,
so the Streamlit app can change them.

Conventions:
- Monthly adjusted close prices from Yahoo Finance, simple returns.
- Annualized return = 12 x mean monthly return.
- Annualized volatility = sqrt(12) x std of monthly returns.
- Risk-free rate = monthly return of BIL.
- Portfolio returns are net of transaction costs (tc x turnover on
  rebalancing months), turnover = sum of |target - drifted| weights
  (buys + sells).
- Default rebalancing at the end of March, June, September and December.
- Beta is not annualized; alpha = 12 x (mean portfolio excess return
  - beta x mean SPY excess return).
- Maximum drawdown is computed with quantstats.
"""

import numpy as np
import pandas as pd
import quantstats as qs
import yfinance as yf

START_DATE = "2008-01-01"
END_DATE = "2026-10-31"

TICKERS = ["XLP", "XLV", "XLU", "GLD", "SHY"]
W_TARGET = np.array([0.25, 0.25, 0.15, 0.20, 0.15])
BENCHMARK_TICKER = "SPY"
RF_TICKER = "BIL"
TC = 0.001  # 0.10% transaction cost on rebalanced trades
REBALANCE_MONTHS = [3, 6, 9, 12]  # quarterly

ASSET_NAMES = {
    "XLP": "Consumer Staples (XLP)",
    "XLV": "Health Care (XLV)",
    "XLU": "Utilities (XLU)",
    "GLD": "Gold (GLD)",
    "SHY": "1-3Y Treasuries (SHY)",
}


def load_prices(tickers=TICKERS, benchmark_ticker=BENCHMARK_TICKER,
                rf_ticker=RF_TICKER, start=START_DATE, end=END_DATE):
    """Download monthly adjusted close prices and drop rows with missing values."""
    all_tickers = list(tickers) + [benchmark_ticker, rf_ticker]
    raw = yf.download(all_tickers,
                      start=start,
                      end=end,
                      interval="1mo",
                      auto_adjust=True,
                      progress=False)
    prices = raw["Close"].copy()
    prices = prices.tz_localize(None)
    prices = prices.dropna()
    return prices


def run_backtest(prices, tickers=TICKERS, w_target=W_TARGET, tc=TC,
                 rebalance_months=REBALANCE_MONTHS,
                 benchmark_ticker=BENCHMARK_TICKER, rf_ticker=RF_TICKER):
    """Backtest the portfolio with drifting weights and periodic rebalancing.

    Returns a dict with monthly return series (gross, net, benchmark, rf),
    cumulative wealth curves (starting at 1.0 on the first price date)
    and turnover figures.
    """
    w_target = np.asarray(w_target, dtype=float)

    returns = prices.pct_change().dropna()
    asset_rets = returns[list(tickers)]
    bench_rets = returns[benchmark_ticker]
    rf_rets = returns[rf_ticker]

    w = w_target.copy()
    port_gross = []
    port_net = []
    cum_gross = [1.0]
    cum_net = [1.0]
    cum_bench = [1.0]
    total_turnover = 0
    turnover_series = []

    for i in range(len(asset_rets)):
        r_assets = asset_rets.iloc[i].values
        r_b = bench_rets.iloc[i]
        date = asset_rets.index[i]

        # 1. Portfolio return using weights from the start of the month
        r_p = np.dot(w, r_assets)

        # 2. Weights drift at month-end based on asset performance
        w_drifted = w * (1 + r_assets) / (1 + r_p)

        # 3. Rebalance at the end of the chosen months
        if date.month in rebalance_months:
            turnover = np.sum(np.abs(w_target - w_drifted))
            cost = turnover * tc
            w = w_target.copy()
        else:
            turnover = 0.0
            cost = 0.0
            w = w_drifted

        total_turnover += turnover
        r_p_net = r_p - cost

        port_gross.append(r_p)
        port_net.append(r_p_net)
        turnover_series.append(turnover)
        cum_gross.append(cum_gross[-1] * (1 + r_p))
        cum_net.append(cum_net[-1] * (1 + r_p_net))
        cum_bench.append(cum_bench[-1] * (1 + r_b))

    p_gross = pd.Series(port_gross, index=asset_rets.index)
    p_net = pd.Series(port_net, index=asset_rets.index)

    cum_df = pd.DataFrame({
        "Portfolio (Gross)": cum_gross,
        "Portfolio (Net)": cum_net,
        "Benchmark (SPY)": cum_bench,
    }, index=prices.index)

    n_years = len(asset_rets) / 12

    return {
        "p_gross": p_gross,
        "p_net": p_net,
        "bench_rets": bench_rets,
        "rf_rets": rf_rets,
        "cum_df": cum_df,
        "turnover": pd.Series(turnover_series, index=asset_rets.index),
        "total_turnover": total_turnover,
        "avg_turnover_per_year": total_turnover / n_years,
        "n_years": n_years,
    }


def compute_metrics(p_net, bench_rets, rf_rets):
    """Performance metrics of the net portfolio and the benchmark."""
    p_ex = p_net - rf_rets
    b_ex = bench_rets - rf_rets

    ann_ret_p = 12 * p_net.mean()
    ann_vol_p = np.sqrt(12) * p_net.std()
    ann_ret_b = 12 * bench_rets.mean()
    ann_vol_b = np.sqrt(12) * bench_rets.std()

    sharpe_p = (12 * p_ex.mean()) / (np.sqrt(12) * p_ex.std())
    sharpe_b = (12 * b_ex.mean()) / (np.sqrt(12) * b_ex.std())

    beta_p = p_ex.cov(b_ex) / b_ex.var()
    alpha_p = 12 * (p_ex.mean() - beta_p * b_ex.mean())

    active_ret = p_net - bench_rets
    info_ratio = (12 * active_ret.mean()) / (np.sqrt(12) * active_ret.std())

    mdd_p = qs.stats.max_drawdown(p_net)
    mdd_b = qs.stats.max_drawdown(bench_rets)

    return {
        "portfolio": {
            "Annualized Return": ann_ret_p,
            "Annualized Volatility": ann_vol_p,
            "Sharpe Ratio": sharpe_p,
            "Beta (unannualized)": beta_p,
            "Annualized Alpha": alpha_p,
            "Information Ratio": info_ratio,
            "Maximum Drawdown": mdd_p,
        },
        "benchmark": {
            "Annualized Return": ann_ret_b,
            "Annualized Volatility": ann_vol_b,
            "Sharpe Ratio": sharpe_b,
            "Beta (unannualized)": 1.0,
            "Annualized Alpha": 0.0,
            "Information Ratio": np.nan,
            "Maximum Drawdown": mdd_b,
        },
    }


def rolling_beta_alpha(p_net, bench_rets, rf_rets, window=60):
    """Rolling beta and monthly alpha, as in the notebook (alpha x 1200 = % p.a.)."""
    p_ex = p_net - rf_rets
    b_ex = bench_rets - rf_rets
    rolling_beta = p_ex.rolling(window).cov(b_ex) / b_ex.rolling(window).var()
    rolling_alpha = p_ex.rolling(window).mean() - rolling_beta * b_ex.rolling(window).mean()
    return rolling_beta, rolling_alpha


def drawdown_series(returns):
    """Drawdown path, computed the same way as quantstats (compounded wealth vs running peak)."""
    return qs.stats.to_drawdown_series(returns)
