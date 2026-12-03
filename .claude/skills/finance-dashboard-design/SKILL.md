---
name: finance-dashboard-design
description: Visual design system for clean, light finance dashboards (grey canvas, white rounded cards, one black hero KPI card, black pill selectors, green/red deltas, soft-filled line charts), taken from the reference shots in design/. Use it whenever you build or restyle any UI in this project, such as the Streamlit app, a Plotly or matplotlib chart, a KPI row, a metrics table or a sidebar, even if the request only says "make it look nicer", "style the app" or "add a chart".
---

# Finance dashboard design

The two reference images in `design/` (a sales dashboard and a stock portfolio dashboard) share one quiet, premium look. Copy that look, not the content. The point is that numbers are the hero: the chrome is almost colourless, so the few colours that remain (green/red deltas, one accent line) carry meaning.

## Principles

1. **Calm canvas, white cards.** The page is a very light grey and every content block sits on a white card with a large radius and a hairline border. Nothing floats on the bare canvas except the page title.
2. **One dark hero.** Exactly one card per screen is inverted (near-black, white text). It holds the single most important number. Using two dark cards kills the effect.
3. **Colour means something.** Green = up / good, red = down / bad, accent teal = "our" series. Grey is for everything else. Don't add decorative colour.
4. **Big numbers, small labels.** KPI value ≈ 2× label size and semi-bold; the label is muted grey; the delta sits under the value in green/red with a muted "vs benchmark" suffix.
5. **Black pill = selected.** Active nav items, the selected time range and primary buttons are solid near-black pills with white text. Unselected options are white or outlined with grey text.
6. **Generous space.** Card padding is 20–24 px, gaps between cards are 16–20 px. When unsure, add space rather than a divider.

## Tokens

| Token | Value | Use |
|---|---|---|
| `canvas` | `#F4F5F7` | page background |
| `surface` | `#FFFFFF` | cards, sidebar |
| `ink` | `#111111` | hero card, headings, selected pills |
| `ink-2` | `#2B2B2B` | hero card gradient end |
| `text` | `#1A1A1A` | body numbers |
| `muted` | `#8A8F98` | labels, axis ticks, captions |
| `border` | `#ECEDF0` | card hairline, table rows, gridlines |
| `up` | `#16A34A` | positive delta |
| `down` | `#DC2626` | negative delta |
| `accent` | `#2BA98A` | primary series (our portfolio) |
| `accent-fill` | `rgba(43,169,138,0.10)` | area under primary line |
| `series-2` | `#7C5CFC` | secondary series (benchmark) |
| `series-3` | `#3B82F6` | third series if needed |
| radius | 16 px cards, 999 px pills, 10 px small controls | |
| shadow | `0 1px 2px rgba(16,24,40,0.04)` | cards only, barely visible |
| font | Inter (fallback: system sans-serif) | |

Type scale: page title 26–28 px / 600; card title 15 px / 600; KPI value 26 px / 600; label 13 px / 500 muted; caption 12 px muted.

## Components

**KPI card**: title row (label left, a small square icon box at the right on a light grey `#F4F5F7` tile, or a white tile on the hero card), then the value, then the delta line `+3.16% vs SPY` where only the number is coloured.

**Card header**: title and legend in one flex row (`justify-content: space-between`, baseline-aligned), subtitle on its own full-width line below. Keep every subtitle to one line so side-by-side cards stay the same height. Avoid `st.columns` for headers: the narrow column wraps the subtitle.

**Chart card**: card title on the left and a legend on the right with small coloured dots. Charts use:
- clean lines, 2–2.5 px, primary series with a soft area fill down to the axis, secondary line thinner. The references use spline smoothing, but keep financial series (prices, wealth, drawdowns) as straight `linear` segments: a spline overshoots and would show values that never happened
- horizontal gridlines only, in `border` colour; no vertical gridlines, no axis lines
- muted 11–12 px tick labels; y-axis formatted (`$`, `%`, `x`)
- unified hover with a white tooltip card and a dashed vertical spike line
- transparent plot/paper background so the white card shows through
- keep at least 12 px left/right margin with `automargin=True` on the y-axis: Plotly measures tick labels before the web font loads, and with a zero margin Safari cuts off the first characters ("$8.00" shows as "8.00")

**Table / list card**: header row in muted 12 px, rows separated by hairlines, numbers right-aligned, status-like values coloured green/red.

**Sidebar**: white, with brand mark + name at the top, controls stacked with 12–16 px spacing, and a black "promo" card at the bottom when there is something to call out (e.g. methodology note).

## Applying it in Streamlit

1. Theme in `.streamlit/config.toml` (base light, `primaryColor = "#111111"`, `backgroundColor = "#F4F5F7"`, `secondaryBackgroundColor = "#FFFFFF"`, `textColor = "#1A1A1A"`, `font = "sans serif"`).
   Load Inter through the theme, not CSS: `font = "Inter:https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap, sans-serif"`. A CSS `@import` loses to Streamlit's own font rules.
2. Inject one small CSS block with `st.markdown(..., unsafe_allow_html=True)`. Make cards with `st.container(border=True, key="card_<name>")` and style them with `[class*="st-key-card"]` (white background, radius 16, border `#ECEDF0`, padding 20–22 px). The key-based class is stable across Streamlit versions; `data-testid` wrappers around bordered containers have changed between releases. Give the sidebar a white background with a right hairline.
3. Render KPI cards as small HTML snippets (a helper `kpi_card(label, value, delta, dark=False)`), since `st.metric` can't be made into the hero card.
4. Build charts with Plotly and pass them through one `style_fig(fig)` helper that applies the chart rules above, so every chart matches. Use `st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})` (`use_container_width` is deprecated).
5. Use `st.segmented_control` for pickers with 2–4 short options in the main area (the black `primaryColor` makes the selected one read as the black pill). In the narrow sidebar, five or more options wrap into a messy grid, so use `st.selectbox` there.
6. HTML tables inside `st.markdown` inherit Streamlit's cell borders; reset them with `border-left/right/top: none !important` so only the hairline row separators remain.
7. Format negatives with a real minus sign (`−`, U+2212) so columns of numbers align and read cleanly.

Keep the CSS small and targeted. Streamlit's internal class names change between versions, so prefer `data-testid` selectors and classes you add yourself.

## Checklist before you finish

- Exactly one dark hero card on the page.
- Every chart passed through the shared styling helper; no default Plotly template visible (no blue-grey `plotly` background, no modebar).
- Positive numbers green, negative red, and the sign is shown (`+2.4%`, `−1.1%`).
- Labels muted, numbers dark and larger.
- Works at a narrow width: cards stack instead of overflowing.
