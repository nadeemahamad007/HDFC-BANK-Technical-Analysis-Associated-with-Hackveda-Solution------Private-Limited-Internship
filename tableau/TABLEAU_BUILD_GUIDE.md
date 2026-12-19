# 📊 Tableau Dashboard Build Guide — HDFC Bank Intraday Analytics

This guide describes how to build the Tableau side of the project using the prepared data. **It is a build guide, not a finished Tableau workbook.** Create and validate the workbook in Tableau Desktop/Public before publishing it or claiming it is complete.

## 1. Connect the data

Use these files from the project root:

- `data/HDFCBANK_cleaned_analytics.csv` — five-minute observations and derived indicators.
- `data/HDFCBANK_session_summary.csv` — one row per session for daily metrics.
- `data/data_quality_report.json` — initial source-file quality summary.

Set `Date` to Date & Time and numeric fields to the appropriate decimal/whole-number type. `SessionDate` is stored as a string key; create a date version for continuous date axes if needed. Use the session summary for daily open/high/low/close/volume so intraday values are not accidentally aggregated incorrectly.

## 2. Visual identity

Use a clean HDFC-inspired finance palette consistent with the Streamlit app:

| Use | Suggested colour |
|---|---|
| Header / title / hierarchy | Deep navy `#0B1F3A` |
| Price / primary series | Blue `#2563EB` |
| Momentum / secondary emphasis | Teal `#14B8A6` |
| Volatility / range | Amber `#F59E0B` |
| Negative returns | Red `#EF4444` |
| Positive returns | Green `#16A34A` |
| Canvas | White or very light blue-grey |

Use consistent title sizes, minimal gridlines, tooltips with exact values, and a shared date filter. Avoid overloading one dashboard with every indicator: arrange charts in clear analytical sections.

## 3. Recommended worksheets

Create the following worksheets. Use the exact field names from the prepared CSV.

### Market Overview
1. `KPI - Latest Close` — latest Close by timestamp in the selected range; do not use SUM(Close).
2. `KPI - Period High` — `MAX(High)`.
3. `KPI - Period Low` — `MIN(Low)`.
4. `KPI - Total Volume` — `SUM(Volume)` for the selected observation rows.
5. `KPI - Observations` — count of rows.
6. `Close + SMA + EMA` — Date on Columns, Close/SMA20/SMA50/EMA20/EMA50 on Rows.
7. `Volume by Session` — SessionDate vs SUM(Volume), using session summary.
8. `Session Close vs Open` — session-level percentage change.

### Price Action
9. `OHLC / Candlestick` — exact timestamp on Columns; high-low line with open/close tick marks or native candlestick marks, depending on Tableau version.
10. `High-Low Channel` — High and Low lines with Close overlay.
11. `Five-Minute Volume` — volume by timestamp; colour by whether Close is above/equal to Open.
12. `Average Volume by Time` — average Volume by clock time across sessions.
13. `Average Range by Time` — average RangePct by clock time.
14. `Linear Trend` — Close plus fitted trend line. Label residual boundaries as descriptive variation, not forecast confidence.

### Technical Indicators
15. `RSI 14` — Date vs RSI14, reference lines at 30 and 70.
16. `MACD` — MACD and MACDSignal; include MACDHist as bars in a separate pane if needed.
17. `Bollinger Bands` — Close, BBUpper, SMA20 and BBLower.
18. `ATR 14` — Date vs ATR14.
19. `OBV` — Date vs OBV.
20. `Bollinger Width` — Date vs BBWidthPct.
21. `Rolling Return Volatility` — rolling standard deviation of BarReturnPct; if recreating it in Tableau, carefully partition by SessionDate and sort by Date.

### Risk & Volume
22. `Bar Return Distribution` — histogram of BarReturnPct excluding nulls.
23. `Bar Return Timeline` — Date vs BarReturnPct with zero reference line.
24. `Range vs Volume` — RangePct vs Volume scatter, colour by BarReturnPct.
25. `Session Returns` — SessionDate vs SessionReturnPct; green for positive and red for negative.
26. `Cumulative Session Return` — SessionDate vs CumulativeReturnPct.
27. `Session Range %` — SessionDate vs RangePct.

### Data Quality & Methodology
28. `Data Quality Summary` — rows, missing values, duplicate timestamps and invalid OHLC rows, using the JSON report for the original file and/or a clearly labelled audit extract.
29. `Methodology / Limitations` — note the date coverage, historical-only status, indicator conventions and non-advisory purpose.

## 4. Useful calculated fields

**Price Range**
```tableau
[High] - [Low]
```

**Range % of Open**
```tableau
IF [Open] != 0 THEN ([High] - [Low]) / [Open] * 100 END
```

**Close vs Open %** (use at session level, not as a five-minute return)
```tableau
([Close] / [Open] - 1) * 100
```

**Bar Return %**

Prefer the prepared `BarReturnPct` field to maintain consistency. If you recreate it as a table calculation, partition by `SessionDate`, sort by Date ascending and restart at every session:
```tableau
(SUM([Close]) / LOOKUP(SUM([Close]), -1) - 1) * 100
```

**Period return %**

Use the first and last selected closes, not SUM(Close). Verify the date filter and table-calculation addressing carefully. The prepared session-summary return is close-to-close between consecutive sessions.

## 5. Dashboard layouts

### Dashboard 1 — Market Overview
- Header and historical-data label.
- Five KPI cards in one row.
- Main chart: Close with selected moving averages.
- Side panel: session volume and session close-vs-open change.
- Filters: SessionDate range; optional session selector.
- Actions: clicking a session filters or highlights detail charts.

### Dashboard 2 — Price Action
- Wide candlestick chart with timestamp zoom.
- High-low channel and volume by bar below.
- Two small time-of-day profiles for average volume and range.
- Keep the colour logic consistent across all sheets.

### Dashboard 3 — Technical Indicators
- RSI and MACD panels.
- Bollinger Bands, ATR and OBV.
- Use consistent observation windows and note that indicators are descriptive, not validated signals.

### Dashboard 4 — Risk & Volume
- Bar-return distribution and timeline.
- Range-versus-volume scatter.
- Session returns, cumulative return and session range.
- Clearly label the short sample window and return conventions.

### Dashboard 5 — Data Quality & Methodology
- Row counts and validation results.
- Data dictionary, indicator definitions and limitations.
- State clearly that live refresh is not included.

## 6. QA checklist before saving

- Match the same selected dates in Streamlit and Tableau.
- Do not sum intraday Close values to produce a price KPI.
- Sum volume only when the intended metric is total recorded volume.
- For session summaries use first Open, maximum High, minimum Low, last Close and summed Volume.
- Expect nulls at the beginning of rolling-indicator windows.
- Ensure BarReturnPct does not treat an overnight gap as a five-minute return.
- Verify all axes, units, date sorting, tooltip values and filter actions.
- Label all data as historical and not live.
- Save as `HDFCBANK_Stock_Analytics.twbx` only after checking data source portability and workbook behaviour.
