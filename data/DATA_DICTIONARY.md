# 📘 HDFC Bank OHLCV Data Dictionary

## Source fields

| Field | Type | Description |
|---|---|---|
| `Date` | Datetime | Timestamp of the five-minute observation, normalized to India time by the Streamlit loader |
| `Open` | Decimal | Opening price for the bar |
| `High` | Decimal | Highest price for the bar |
| `Low` | Decimal | Lowest price for the bar |
| `Close` | Decimal | Closing price for the bar |
| `Volume` | Integer / decimal | Volume value supplied by the source |

## Derived fields in the prepared analytics file

| Field | Description |
|---|---|
| `SessionDate` | Trading-session date key |
| `Time` | Clock time of the observation |
| `BarReturnPct` | Within-session close-to-close percentage return |
| `PriceChange` | Within-session close price difference |
| `SMA20`, `SMA50` | 20- and 50-observation simple moving averages |
| `EMA20`, `EMA50` | 20- and 50-observation exponential moving averages |
| `VWAP` | Session-reset volume-weighted typical price |
| `RSI14` | 14-observation relative strength index |
| `MACD`, `MACDSignal`, `MACDHist` | MACD, signal line and histogram |
| `BBUpper`, `BBLower`, `BBWidthPct` | Bollinger band boundaries and relative width |
| `ATR14` | Average True Range, 14-observation smoothing |
| `OBV` | On-Balance Volume |
| `Range`, `RangePct` | High-low range and range divided by Open |

**Important:** These derived fields are descriptive. Exact values can differ slightly from other platforms due to initialization and calculation conventions. The source contains historical observations only; it is not a current quote feed.
