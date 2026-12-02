# Defensive Portfolio Explorer

Streamlit app for the Financial Modeling group assignment. It backtests our defensive
portfolio against SPY and lets you change the main assumptions to see how performance and the
benchmark comparison respond.

## The strategy

| Asset | Ticker | Target weight |
|---|---|---|
| Consumer Staples | XLP | 25% |
| Health Care | XLV | 25% |
| Utilities | XLU | 15% |
| Gold | GLD | 20% |
| 1–3Y US Treasuries | SHY | 15% |

- Benchmark: SPY. Risk-free rate: BIL.
- Data: monthly adjusted close prices from Yahoo Finance (`yfinance`), January 2008 – October 2026.
- Weights drift with returns each month and are reset to target at the end of March, June,
  September and December.
- Transaction cost of 0.10% on turnover (buys + sells) at each rebalancing. Reported portfolio
  returns are net of these costs.

## What you can change in the app

- **Target weights** of the five assets (rescaled to 100% if they don't add up).
- **Transaction cost** per trade (0% to 1%).
- **Rebalancing frequency**: monthly, quarterly (default), semi-annual, annual or never.

For each choice the app shows the annualized return, volatility, Sharpe ratio, beta, alpha,
information ratio, maximum drawdown and turnover of the portfolio next to SPY, plus the growth of
$1, the drawdowns and the rolling 60-month beta and alpha. With the default inputs, the page
displays a "Notebook defaults" badge and the numbers are the same as in the notebook.

## Methodology

- Simple monthly returns, `P_t / P_{t-1} - 1`.
- Annualized return = 12 × mean monthly return; annualized volatility = √12 × std.
- Sharpe ratio = annualized mean excess return over BIL / annualized std of excess returns.
- Beta (not annualized) = cov(portfolio excess, SPY excess) / var(SPY excess).
- Alpha (annualized) = 12 × (mean portfolio excess − beta × mean SPY excess).
- Information ratio = annualized mean active return / annualized tracking error.
- Maximum drawdown with `quantstats.stats.max_drawdown`.

## Files

| File | Purpose |
|---|---|
| `app.py` | Streamlit interface |
| `strategy.py` | Data download, backtest and metrics (the notebook's code as functions) |
| `check_consistency.py` | Runs the notebook's code and `strategy.py` side by side and checks every metric matches |
| `requirements.txt` | Pinned dependencies |
| `.streamlit/config.toml` | App theme |

## Run locally

Requires Python 3.11 or newer (tested on 3.13).

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501. The first load downloads the prices from Yahoo Finance
(a few seconds). The data is then cached for 24 hours.

To check that the app reproduces the notebook:

```bash
python check_consistency.py
```

It prints both sets of metrics side by side and ends with `ALL METRICS MATCH`.

## Deploy on Streamlit Community Cloud

1. Sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub.
2. Click **Create app** → **Deploy a public app from GitHub**.
3. Choose this repository, branch `main`, main file `app.py`.
4. Under **Advanced settings**, choose Python 3.13, then click **Deploy**.
