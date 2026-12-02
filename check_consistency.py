"""Check that strategy.py (used by the app) reproduces the notebook exactly.

Part A runs the notebook's code as written (plots removed).
Part B runs strategy.py with its default inputs.
Both sets of metrics are printed side by side and must match.

Run:  python check_consistency.py
"""

import sys

import numpy as np
import pandas as pd
import quantstats as qs
import yfinance as yf

import strategy

# ---------------------------------------------------------------------------
# Part A: notebook code (copied from the group notebook)
# ---------------------------------------------------------------------------
START_DATE = '2008-01-01'
END_DATE   = '2026-10-31'

tickers = ['XLP', 'XLV', 'XLU', 'GLD', 'SHY']
w_target = np.array([0.25, 0.25, 0.15, 0.20, 0.15])

benchmark_ticker = 'SPY'
rf_ticker = 'BIL'
tc = 0.001

all_tickers = tickers + [benchmark_ticker, rf_ticker]

raw = yf.download(all_tickers,
                  start=START_DATE,
                  end=END_DATE,
                  interval='1mo',
                  auto_adjust=True,
                  progress=False)

prices = raw['Close'].copy()
prices = prices.tz_localize(None)
prices = prices.dropna()

returns = prices.pct_change().dropna()

asset_rets = returns[tickers]
bench_rets = returns[benchmark_ticker]
rf_rets    = returns[rf_ticker]

w = w_target.copy()
port_gross = []
port_net   = []
cum_gross  = [1.0]
cum_net    = [1.0]
cum_bench  = [1.0]
total_turnover = 0

for i in range(len(asset_rets)):
    r_assets = asset_rets.iloc[i].values
    r_b      = bench_rets.iloc[i]
    date     = asset_rets.index[i]

    r_p = np.dot(w, r_assets)
    w_drifted = w * (1 + r_assets) / (1 + r_p)

    if date.month in [3, 6, 9, 12]:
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
    cum_gross.append(cum_gross[-1] * (1 + r_p))
    cum_net.append(cum_net[-1] * (1 + r_p_net))
    cum_bench.append(cum_bench[-1] * (1 + r_b))

p_gross = pd.Series(port_gross, index=asset_rets.index)
p_net   = pd.Series(port_net,   index=asset_rets.index)

n_years = len(asset_rets) / 12

p_ex = p_net - rf_rets
b_ex = bench_rets - rf_rets

ann_ret_p = 12 * p_net.mean()
ann_vol_p = np.sqrt(12) * p_net.std()
ann_ret_b = 12 * bench_rets.mean()
ann_vol_b = np.sqrt(12) * bench_rets.std()

sharpe_p = (12 * p_ex.mean()) / (np.sqrt(12) * p_ex.std())
sharpe_b = (12 * b_ex.mean()) / (np.sqrt(12) * b_ex.std())

beta_p  = p_ex.cov(b_ex) / b_ex.var()
alpha_p = 12 * (p_ex.mean() - beta_p * b_ex.mean())

active_ret = p_net - bench_rets
info_ratio = (12 * active_ret.mean()) / (np.sqrt(12) * active_ret.std())

mdd_p = qs.stats.max_drawdown(p_net)
mdd_b = qs.stats.max_drawdown(bench_rets)

notebook = {
    "Avg turnover / year":        total_turnover / n_years,
    "Final wealth (net)":         cum_net[-1],
    "Final wealth (SPY)":         cum_bench[-1],
    "Ann. return (portfolio)":    ann_ret_p,
    "Ann. return (SPY)":          ann_ret_b,
    "Ann. volatility (portfolio)": ann_vol_p,
    "Ann. volatility (SPY)":      ann_vol_b,
    "Sharpe (portfolio)":         sharpe_p,
    "Sharpe (SPY)":               sharpe_b,
    "Beta (unannualized)":        beta_p,
    "Ann. alpha":                 alpha_p,
    "Information ratio":          info_ratio,
    "Max drawdown (portfolio)":   mdd_p,
    "Max drawdown (SPY)":         mdd_b,
}

# ---------------------------------------------------------------------------
# Part B: strategy.py with default inputs
# ---------------------------------------------------------------------------
s_prices = strategy.load_prices()
bt = strategy.run_backtest(s_prices)
m = strategy.compute_metrics(bt["p_net"], bt["bench_rets"], bt["rf_rets"])
mp, mb = m["portfolio"], m["benchmark"]

app = {
    "Avg turnover / year":        bt["avg_turnover_per_year"],
    "Final wealth (net)":         bt["cum_df"]["Portfolio (Net)"].iloc[-1],
    "Final wealth (SPY)":         bt["cum_df"]["Benchmark (SPY)"].iloc[-1],
    "Ann. return (portfolio)":    mp["Annualized Return"],
    "Ann. return (SPY)":          mb["Annualized Return"],
    "Ann. volatility (portfolio)": mp["Annualized Volatility"],
    "Ann. volatility (SPY)":      mb["Annualized Volatility"],
    "Sharpe (portfolio)":         mp["Sharpe Ratio"],
    "Sharpe (SPY)":               mb["Sharpe Ratio"],
    "Beta (unannualized)":        mp["Beta (unannualized)"],
    "Ann. alpha":                 mp["Annualized Alpha"],
    "Information ratio":          mp["Information Ratio"],
    "Max drawdown (portfolio)":   mp["Maximum Drawdown"],
    "Max drawdown (SPY)":         mb["Maximum Drawdown"],
}

# ---------------------------------------------------------------------------
# Compare
# ---------------------------------------------------------------------------
print(f"Data: {prices.index[0]:%Y-%m} to {prices.index[-1]:%Y-%m}, "
      f"{len(asset_rets)} monthly returns")
print(f"Same price data in both runs: {prices.equals(s_prices)}")
print(f"Same monthly net returns:     {np.allclose(p_net.values, bt['p_net'].values, rtol=0, atol=1e-12)}\n")

print(f"{'Metric':<30}{'Notebook':>14}{'strategy.py':>14}{'Abs diff':>12}  OK")
print("-" * 74)
all_ok = True
for k in notebook:
    a, b = notebook[k], app[k]
    diff = abs(a - b)
    ok = diff < 1e-12
    all_ok &= ok
    print(f"{k:<30}{a:>14.6f}{b:>14.6f}{diff:>12.1e}  {'yes' if ok else 'NO'}")

print("-" * 74)
print("ALL METRICS MATCH" if all_ok else "MISMATCH FOUND")
sys.exit(0 if all_ok else 1)
