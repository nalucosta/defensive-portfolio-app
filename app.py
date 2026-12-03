"""Defensive Portfolio Explorer: Streamlit app for the Financial Modeling group assignment.

All calculations come from strategy.py, which reproduces the group notebook.
Run locally with:  streamlit run app.py
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

import strategy

st.set_page_config(page_title="Defensive Portfolio Explorer", page_icon="assets/favicon.png", layout="wide")

# ---------------------------------------------------------------------------
# Design tokens (see .claude/skills/finance-dashboard-design/SKILL.md)
# ---------------------------------------------------------------------------
INK = "#111111"
TEXT = "#1A1A1A"
MUTED = "#8A8F98"
BORDER = "#ECEDF0"
UP = "#16A34A"
DOWN = "#DC2626"
ACCENT = "#2BA98A"
ACCENT_FILL = "rgba(43,169,138,0.10)"
SERIES_2 = "#7C5CFC"
SERIES_2_FILL = "rgba(124,92,252,0.08)"

st.markdown(
    """
<style>
.block-container { padding-top: 4.75rem; padding-bottom: 3rem; max-width: 1280px; }
[data-testid="stSidebar"] { background: #FFFFFF; border-right: 1px solid #ECEDF0; }
/* Cards: st.container(border=True, key="card_...") gets the class st-key-card_... */
[class*="st-key-card"] {
    background: #FFFFFF; border: 1px solid #ECEDF0 !important; border-radius: 16px !important;
    box-shadow: 0 1px 2px rgba(16,24,40,0.04); padding: 20px 22px !important;
}
.brand { display:flex; align-items:center; gap:10px; font-weight:700; font-size:20px; color:#111; margin: 22px 0 18px 0; }
.brand-mark { width:32px; height:32px; border-radius:10px; background:#111; color:#fff;
              display:flex; align-items:center; justify-content:center; font-size:16px; }
.page-title { font-size: 28px; font-weight: 600; color:#111; margin: 0; }
.page-sub { font-size: 14px; color:#8A8F98; margin: 4px 0 20px 0; }
.badge { display:inline-block; font-size:12px; font-weight:500; padding:3px 10px; border-radius:999px;
         background:#FFFFFF; border:1px solid #ECEDF0; color:#1A1A1A; margin-left:8px; vertical-align: middle; }
.badge.custom { background:#111; color:#fff; border-color:#111; }
.kpi { background:#FFFFFF; border:1px solid #ECEDF0; border-radius:16px; padding:18px 20px;
       box-shadow:0 1px 2px rgba(16,24,40,0.04); height: 100%; }
.kpi.dark { background: linear-gradient(135deg, #111111 0%, #2B2B2B 100%); border-color:#111; }
.kpi-head { display:flex; justify-content:space-between; align-items:center; }
.kpi-label { font-size:13px; font-weight:500; color:#1A1A1A; }
.kpi.dark .kpi-label { color:#FFFFFF; }
.kpi-icon { width:34px; height:34px; border-radius:10px; background:#F4F5F7; display:flex;
            align-items:center; justify-content:center; font-size:15px; color:#111; }
.kpi.dark .kpi-icon { background:#FFFFFF; }
.kpi-value { font-size:26px; font-weight:600; color:#111; margin-top:14px; letter-spacing:-0.01em; }
.kpi.dark .kpi-value { color:#FFFFFF; }
.kpi-delta { font-size:12px; color:#8A8F98; margin-top:4px; }
.kpi.dark .kpi-delta { color:#B4B8BF; }
.up { color:#16A34A; font-weight:600; }
.kpi.dark .up { color:#4ADE80; }
.down { color:#DC2626; font-weight:600; }
.kpi.dark .down { color:#F87171; }
.card-title { font-size:15px; font-weight:600; color:#111; line-height:1.5; }
.card-sub { font-size:12px; color:#8A8F98; margin:2px 0 8px 0; }
.card-head { display:flex; justify-content:space-between; align-items:baseline; gap:16px; }
.legend { font-size:12px; color:#1A1A1A; display:flex; gap:14px; white-space:nowrap; }
.legend-item { display:inline-flex; align-items:center; }
.dot { display:inline-block; width:8px; height:8px; border-radius:50%; margin-right:6px; }
.note { background:#111; color:#fff; border-radius:16px; padding:18px; margin-top:18px; font-size:12px; line-height:1.5; }
.note b { font-size:14px; display:block; margin-bottom:6px; }
.note span { color:#B4B8BF; }
.kpi-base { font-size:11px; color:#8A8F98; margin-top:6px; padding-top:6px; border-top:1px solid #ECEDF0; }
.kpi.dark .kpi-base { color:#B4B8BF; border-top-color:#2F2F2F; }
.kpi-icon svg { display:block; }
.total { font-size:13px; padding:8px 12px; border-radius:10px; margin:2px 0 14px 0; }
.total-row { display:flex; justify-content:space-between; align-items:baseline; }
.total-note { font-size:12px; margin-top:2px; opacity:0.85; }
.total.ok { background:#F0FDF4; color:#166534; }
.total.warn { background:#FFFBEB; color:#92400E; }
.muted { color:#8A8F98; }
.footer { font-size:12px; color:#8A8F98; text-align:center; margin:18px 0 0 0; line-height:1.6; text-wrap:balance; }
table.metrics { width:100%; border-collapse:collapse; font-size:14px; border:none !important; }
table.metrics th, table.metrics td { border-left:none !important; border-right:none !important; border-top:none !important; background:transparent !important; }
table.metrics th { font-size:12px; font-weight:500; color:#8A8F98; text-align:right; padding:10px 8px;
                   border-bottom:1px solid #ECEDF0; }
table.metrics th:first-child, table.metrics td:first-child { text-align:left; }
table.metrics td { padding:11px 8px; border-bottom:1px solid #ECEDF0; text-align:right; color:#1A1A1A; }
table.metrics tr:last-child td { border-bottom:none; }
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
REBALANCE_OPTIONS = {
    "Monthly": list(range(1, 13)),
    "Quarterly": [3, 6, 9, 12],
    "Semi-annual": [6, 12],
    "Annual": [12],
    "Never": [],
}


@st.cache_data(ttl=24 * 3600, show_spinner="Downloading monthly prices from Yahoo Finance...")
def get_prices():
    prices = strategy.load_prices()
    expected = strategy.TICKERS + [strategy.BENCHMARK_TICKER, strategy.RF_TICKER]
    missing = [t for t in expected if t not in prices.columns]
    if missing or len(prices) < 200:
        # A partial download would silently shorten the sample, so refuse it
        # (and don't cache it) instead of showing different numbers.
        raise RuntimeError(f"Incomplete price download (missing: {missing}, rows: {len(prices)}).")
    return prices


def pct(x, d=2):
    return f"{x * 100:.{d}f}%".replace("-", "−")


def num(x, d=2):
    return f"{x:.{d}f}".replace("-", "−")


def signed(x, unit="pp", scale=100, d=2):
    v = x * scale
    sign = "+" if v >= 0 else "−"
    return f"{sign}{abs(v):.{d}f}{' ' + unit if unit else ''}"


def delta_html(diff, good, text):
    cls = "up" if good else "down"
    return f'<span class="{cls}">{text}</span> vs SPY'


# Line icons (Lucide, ISC licence), drawn in the current text colour
_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{}</svg>')
ICONS = {
    "return": _SVG.format('<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>'),
    "volatility": _SVG.format('<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>'),
    "sharpe": _SVG.format('<path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/>'),
    "drawdown": _SVG.format('<polyline points="22 17 13.5 8.5 8.5 13.5 2 7"/><polyline points="16 17 22 17 22 11"/>'),
}


def kpi_card(label, value, delta, icon, dark=False, baseline=None):
    base = f'<div class="kpi-base">Notebook: {baseline}</div>' if baseline else ""
    return f"""
<div class="kpi{' dark' if dark else ''}">
  <div class="kpi-head"><div class="kpi-label">{label}</div><div class="kpi-icon">{icon}</div></div>
  <div class="kpi-value">{value}</div>
  <div class="kpi-delta">{delta}</div>{base}
</div>"""


def card_header(title, sub=None, legend=None):
    items = "".join(f'<span class="legend-item"><span class="dot" style="background:{c}"></span>{n}</span>'
                    for n, c in (legend or []))
    st.markdown(
        f'<div class="card-head"><div class="card-title">{title}</div><div class="legend">{items}</div></div>'
        + (f'<div class="card-sub">{sub}</div>' if sub else ""),
        unsafe_allow_html=True,
    )


def style_fig(fig, height=320, yformat=None):
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=12, t=8, b=4),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", size=12, color=MUTED),
        showlegend=False,
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=BORDER, font=dict(color=TEXT, size=12)),
    )
    fig.update_xaxes(showgrid=False, showline=False, zeroline=False, ticks="",
                     showspikes=True, spikemode="across", spikedash="dash",
                     spikecolor="#C4C7CE", spikethickness=1)
    fig.update_yaxes(showgrid=True, gridcolor=BORDER, showline=False, zeroline=False,
                     ticks="", tickformat=yformat, automargin=True)
    return fig


def show_fig(fig):
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


# ---------------------------------------------------------------------------
# Sidebar: assumptions
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="brand"><div class="brand-mark">◐</div>Defensive Portfolio</div>',
                unsafe_allow_html=True)

    # Defaults live in session state (not in value=) so the reset button can restore them
    DEFAULTS = {f"w_{t}": float(w0 * 100) for t, w0 in zip(strategy.TICKERS, strategy.W_TARGET)}
    DEFAULTS.update({"tc_pct": strategy.TC * 100, "freq": "Quarterly"})
    for k, v in DEFAULTS.items():
        st.session_state.setdefault(k, v)

    def reset_inputs():
        for k, v in DEFAULTS.items():
            st.session_state[k] = v

    st.markdown("**Target weights (%)**")
    raw_w = [st.number_input(strategy.ASSET_NAMES[t], min_value=0.0, max_value=100.0,
                             step=5.0, format="%.0f", key=f"w_{t}") for t in strategy.TICKERS]
    total = sum(raw_w)
    if total <= 0:
        st.error("At least one weight must be above 0%.")
        st.stop()
    if abs(total - 100) < 1e-9:
        st.markdown('<div class="total ok"><div class="total-row"><span>Total</span><b>100%</b></div></div>',
                    unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="total warn"><div class="total-row"><span>Total</span><b>{total:.0f}%</b></div>'
                    '<div class="total-note">Rescaled to 100% for the backtest</div></div>',
                    unsafe_allow_html=True)
    w_target = np.array(raw_w) / total

    tc = st.slider("Transaction cost per trade (%)", min_value=0.0, max_value=1.0,
                   step=0.05, format="%.2f%%", key="tc_pct") / 100

    freq = st.selectbox("Rebalancing frequency", options=list(REBALANCE_OPTIONS), key="freq")
    rebalance_months = REBALANCE_OPTIONS[freq]

    is_default = (np.allclose(w_target, strategy.W_TARGET) and np.isclose(tc, strategy.TC)
                  and rebalance_months == strategy.REBALANCE_MONTHS)
    st.button("Reset to notebook inputs", on_click=reset_inputs, disabled=is_default, width="stretch")

    st.markdown(
        """
<div class="note"><b>Method</b>
<span>Monthly Yahoo Finance prices, Feb 2008 – Oct 2026.<br>
Returns net of transaction costs on rebalanced trades; risk-free rate = BIL.<br>
Same calculations as the group notebook (prospectus Sections 2–4).</span></div>
""",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Data + calculations
# ---------------------------------------------------------------------------
try:
    prices = get_prices()
except Exception as e:  # network / Yahoo issues
    st.error(f"Could not download price data from Yahoo Finance. Please reload the page in a minute.\n\n{e}")
    st.stop()

bt = strategy.run_backtest(prices, w_target=w_target, tc=tc, rebalance_months=rebalance_months)
m = strategy.compute_metrics(bt["p_net"], bt["bench_rets"], bt["rf_rets"])
mp, mb = m["portfolio"], m["benchmark"]
cum = bt["cum_df"]

# Notebook baseline (default inputs), used to show what the user's changes do
bt0 = strategy.run_backtest(prices)
m0 = strategy.compute_metrics(bt0["p_net"], bt0["bench_rets"], bt0["rf_rets"])["portfolio"]
show_base = not is_default

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
badge = ('<span class="badge">Notebook defaults</span>' if is_default
         else '<span class="badge custom">Custom assumptions</span>')
st.markdown(f'<div class="page-title">Defensive Portfolio vs SPY {badge}</div>', unsafe_allow_html=True)
st.markdown(
    f'<div class="page-sub">Monthly returns {bt["p_net"].index[0]:%b %Y} – {bt["p_net"].index[-1]:%b %Y} '
    f'· {freq.lower()} rebalancing · {tc * 100:.2f}% cost per trade · returns net of costs</div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# KPI row
# ---------------------------------------------------------------------------
final_p, final_b = cum["Portfolio (Net)"].iloc[-1], cum["Benchmark (SPY)"].iloc[-1]
d_ret = mp["Annualized Return"] - mb["Annualized Return"]
d_vol = mp["Annualized Volatility"] - mb["Annualized Volatility"]
d_sh = mp["Sharpe Ratio"] - mb["Sharpe Ratio"]
d_dd = mp["Maximum Drawdown"] - mb["Maximum Drawdown"]

def base(v):
    return v if show_base else None


k1, k2, k3, k4 = st.columns(4)
k1.markdown(kpi_card("Annualized return (net)", pct(mp["Annualized Return"]),
                     delta_html(d_ret, d_ret >= 0, signed(d_ret)), ICONS["return"], dark=True,
                     baseline=base(pct(m0["Annualized Return"]))), unsafe_allow_html=True)
k2.markdown(kpi_card("Annualized volatility", pct(mp["Annualized Volatility"]),
                     delta_html(d_vol, d_vol <= 0, signed(d_vol)), ICONS["volatility"],
                     baseline=base(pct(m0["Annualized Volatility"]))), unsafe_allow_html=True)
k3.markdown(kpi_card("Sharpe ratio", num(mp["Sharpe Ratio"]),
                     delta_html(d_sh, d_sh >= 0, signed(d_sh, unit="", scale=1)), ICONS["sharpe"],
                     baseline=base(num(m0["Sharpe Ratio"]))), unsafe_allow_html=True)
k4.markdown(kpi_card("Maximum drawdown", pct(mp["Maximum Drawdown"]),
                     delta_html(d_dd, d_dd >= 0, signed(d_dd)), ICONS["drawdown"],
                     baseline=base(pct(m0["Maximum Drawdown"]))), unsafe_allow_html=True)

st.write("")

# ---------------------------------------------------------------------------
# Cumulative performance
# ---------------------------------------------------------------------------
with st.container(border=True, key="card_growth"):
    card_header("Growth of $1",
                f"Portfolio (net) ${final_p:.2f} · SPY ${final_b:.2f} · portfolio before costs ${cum['Portfolio (Gross)'].iloc[-1]:.2f}",
                legend=[("Portfolio (net)", ACCENT), ("SPY", SERIES_2), ("Before costs", "#C4C7CE")])
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=cum.index, y=cum["Portfolio (Gross)"], name="Before costs",
                             line=dict(color="#C4C7CE", width=1.5, dash="dot"),
                             hovertemplate="$%{y:.2f}"))
    fig.add_trace(go.Scatter(x=cum.index, y=cum["Benchmark (SPY)"], name="SPY",
                             line=dict(color=SERIES_2, width=2), hovertemplate="$%{y:.2f}"))
    fig.add_trace(go.Scatter(x=cum.index, y=cum["Portfolio (Net)"], name="Portfolio (net)",
                             line=dict(color=ACCENT, width=2.5), fill="tozeroy", fillcolor=ACCENT_FILL,
                             hovertemplate="$%{y:.2f}"))
    show_fig(style_fig(fig, height=360, yformat="$.2f"))

# ---------------------------------------------------------------------------
# Drawdowns + rolling beta / alpha
# ---------------------------------------------------------------------------
c1, c2 = st.columns(2)
with c1:
    with st.container(border=True, key="card_drawdown"):
        card_header("Drawdowns", "Decline from previous peak (quantstats)",
                    legend=[("Portfolio", ACCENT), ("SPY", SERIES_2)])
        dd_p = strategy.drawdown_series(bt["p_net"])
        dd_b = strategy.drawdown_series(bt["bench_rets"])
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=dd_b.index, y=dd_b, name="SPY", line=dict(color=SERIES_2, width=1.5),
                                 fill="tozeroy", fillcolor=SERIES_2_FILL, hovertemplate="%{y:.1%}"))
        fig.add_trace(go.Scatter(x=dd_p.index, y=dd_p, name="Portfolio", line=dict(color=ACCENT, width=2),
                                 fill="tozeroy", fillcolor=ACCENT_FILL, hovertemplate="%{y:.1%}"))
        show_fig(style_fig(fig, height=280, yformat=".0%"))

with c2:
    with st.container(border=True, key="card_rolling"):
        card_header("Rolling 60-month beta and alpha", "Excess returns over BIL · alpha annualized",
                    legend=[("Beta", INK), ("Alpha", ACCENT)])
        r_beta, r_alpha = strategy.rolling_beta_alpha(bt["p_net"], bt["bench_rets"], bt["rf_rets"])
        # Two stacked panels sharing the x-axis, as in the notebook (plt.subplots(2, 1, sharex=True))
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.14,
                            subplot_titles=("Rolling 60-month beta", "Rolling 60-month alpha (% p.a.)"))
        fig.add_trace(go.Scatter(x=r_beta.index, y=r_beta, name="Beta", line=dict(color=INK, width=1.8),
                                 hovertemplate="%{y:.2f}"), row=1, col=1)
        fig.add_trace(go.Scatter(x=r_alpha.index, y=1200 * r_alpha, name="Alpha", line=dict(color=ACCENT, width=1.8),
                                 hovertemplate="%{y:.2f}%"), row=2, col=1)
        style_fig(fig, height=280)
        fig.update_yaxes(tickformat=".2f", row=1, col=1)
        fig.update_yaxes(tickformat=".0f", ticksuffix="%", row=2, col=1)
        fig.update_layout(margin=dict(l=12, r=12, t=22, b=4))
        fig.update_annotations(font=dict(size=12, color=MUTED), x=0, xanchor="left")
        show_fig(fig)

# ---------------------------------------------------------------------------
# Full metrics table
# ---------------------------------------------------------------------------
with st.container(border=True, key="card_summary"):
    card_header("Performance summary",
                "Your scenario vs the notebook and SPY · excess returns over BIL" if show_base
                else "Net portfolio vs SPY · excess returns over BIL")

    final_p0 = bt0["cum_df"]["Portfolio (Net)"].iloc[-1]
    # (label, scenario, notebook, SPY text, formatter, higher_is_better: True / False / None = neutral)
    rows = [
        ("Annualized arithmetic return", mp["Annualized Return"], m0["Annualized Return"], pct(mb["Annualized Return"]), "pct", True),
        ("Annualized volatility", mp["Annualized Volatility"], m0["Annualized Volatility"], pct(mb["Annualized Volatility"]), "pct", False),
        ("Annualized Sharpe ratio", mp["Sharpe Ratio"], m0["Sharpe Ratio"], num(mb["Sharpe Ratio"]), "num", True),
        ("Beta (not annualized)", mp["Beta (unannualized)"], m0["Beta (unannualized)"], "1.00", "num", None),
        ("Annualized alpha", mp["Annualized Alpha"], m0["Annualized Alpha"], "0.00%", "pct", True),
        ("Annualized information ratio", mp["Information Ratio"], m0["Information Ratio"], "N/A", "num", True),
        ("Maximum drawdown", mp["Maximum Drawdown"], m0["Maximum Drawdown"], pct(mb["Maximum Drawdown"]), "pct", True),
        ("Average annual two-sided turnover", bt["avg_turnover_per_year"], bt0["avg_turnover_per_year"], "N/A", "pct1", False),
        ("Growth of $1 (net)", final_p, final_p0, f"${final_b:.2f}", "usd", True),
    ]
    FMT = {"pct": pct, "num": num, "pct1": lambda x: pct(x, 1), "usd": lambda x: f"${x:.2f}"}

    def change_cell(new, old, kind, better):
        d = new - old
        # Treat changes that round to zero at the displayed precision as "no change"
        shown = {"pct": round(d * 100, 2), "pct1": round(d * 100, 1), "num": round(d, 2), "usd": round(d, 2)}[kind]
        if shown == 0:
            return '<td class="muted">–</td>'
        txt = {"pct": signed(d), "pct1": signed(d, d=1), "num": signed(d, unit="", scale=1),
               "usd": signed(d, unit="", scale=1).replace("+", "+$").replace("−", "−$")}[kind]
        cls = "muted" if better is None else ("up" if (d > 0) == better else "down")
        return f'<td><span class="{cls}">{txt}</span></td>'

    if show_base:
        head = "<tr><th>Metric</th><th>Your scenario</th><th>Notebook</th><th>Change</th><th>SPY</th></tr>"
        body = "".join(
            f"<tr><td>{lab}</td><td><b>{FMT[k](v)}</b></td><td>{FMT[k](v0)}</td>{change_cell(v, v0, k, better)}<td>{spy}</td></tr>"
            for lab, v, v0, spy, k, better in rows)
    else:
        head = "<tr><th>Metric</th><th>Portfolio (net)</th><th>SPY</th></tr>"
        body = "".join(f"<tr><td>{lab}</td><td>{FMT[k](v)}</td><td>{spy}</td></tr>"
                       for lab, v, v0, spy, k, better in rows)
    weights_txt = " · ".join(f"{t} {w * 100:.0f}%" for t, w in zip(strategy.TICKERS, w_target))
    st.markdown(
        f'<table class="metrics">{head}{body}</table>'
        f'<div class="card-sub" style="margin-top:10px">Weights used: {weights_txt}</div>',
        unsafe_allow_html=True,
    )

st.markdown(
    '<div class="footer">Data: Yahoo Finance (yfinance) · Hypothetical backtest; past performance does not '
    'guarantee future results · For educational purposes only, not investment advice.</div>',
    unsafe_allow_html=True,
)
