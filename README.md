# 📈 HDFC Bank — Intraday Stock Analytics

<p align="center">
  <img src="assets/hdfcbank_header.png" alt="HDFC Bank historical stock analytics project banner" width="100%">
</p>

<p align="center">
  <strong>An interactive Streamlit and Tableau project for exploring historical 5-minute HDFCBANK OHLCV data.</strong><br>
  Price action · Technical indicators · Volatility · Volume profile · Risk analysis · Data quality
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Pandas-Data%20Analysis-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas">
  <img src="https://img.shields.io/badge/NumPy-Numerical%20Computing-013243?style=for-the-badge&logo=numpy&logoColor=white" alt="NumPy">
  <img src="https://img.shields.io/badge/Plotly-Interactive%20Charts-3F4F75?style=for-the-badge&logo=plotly&logoColor=white" alt="Plotly">
  <img src="https://img.shields.io/badge/Streamlit-Interactive%20Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Tableau-Dashboard%20Build-E97627?style=for-the-badge&logo=tableau&logoColor=white" alt="Tableau">
</p>

> **Project scope:** This is an educational portfolio project using a limited historical sample. It does not provide live market data, trading recommendations, investment advice, or guaranteed predictions. Live refresh is intentionally deferred to a future phase.

## 📌 Project overview

I built this project to turn timestamped HDFC Bank stock observations into an interactive market-analysis experience. The Streamlit dashboard combines an HDFC-inspired blue, teal and amber visual system with interactive charts, metric cards, filters, technical indicators, risk views, data-quality checks and CSV exports.

The project is designed around two presentation tools: **Streamlit** for the interactive Python dashboard and **Tableau** for a second dashboard built on the same prepared datasets. The Tableau workbook is included in this repository and was verified in Tableau Public 2026.1 — open `tableau/HDFCBANK_Stock_Analytics.twbx` to explore the closing price, session volume and session returns views.

## 🎯 Project objectives

- Explore five-minute Open, High, Low and Close (OHLC) price action.
- Compare the close with observation-based moving averages and session VWAP.
- Study momentum with RSI and MACD.
- Visualize volatility using Bollinger Bands, ATR and high-low range.
- Compare volume, session returns, intrabar returns and cumulative session returns.
- Inspect time-of-day patterns in average volume and price range.
- Validate data quality before analysis and export filtered datasets.
- Keep the dashboard honest about the dataset's historical coverage and limitations.

**Workflow:** `Raw CSV → Cleaning & validation → Feature engineering → Technical analysis → Streamlit exploration → Tableau dashboard build`

## 📊 Dataset

The supplied source contains **1,351 five-minute observations across 18 trading sessions**, from **3 April 2023 to 2 May 2023**.

| Dataset detail | Value |
|---|---:|
| Observations after validation | 1,351 |
| Trading sessions | 18 |
| First timestamp | 3 Apr 2023, 09:15 IST |
| Last timestamp | 2 May 2023, 15:30 IST |
| Source interval | 5 minutes |
| Instrument | HDFC Bank (`HDFCBANK`) |
| Live refresh | Not implemented |

The values above describe only the supplied CSV. They are **not current market quotes**. Dashboard KPIs update with the selected date range and with any compatible CSV uploaded by the user.

### Expected source columns

| Column | Meaning |
|---|---|
| `Date` | Timestamp of each observation; parsed and normalized to Asia/Kolkata for display |
| `Open` | Opening price of the observation |
| `High` | Highest recorded price during the observation |
| `Low` | Lowest recorded price during the observation |
| `Close` | Closing price of the observation |
| `Volume` | Recorded trading volume |

## 🧹 Data cleaning and feature engineering

The app checks for required columns, parses timestamps, converts numeric fields, removes rows with missing required values, removes duplicate timestamps, and rejects invalid OHLC/volume rows. The Data Lab page displays the audit counts for the active file.

Derived fields include:

| Feature | Method / interpretation |
|---|---|
| `SMA20`, `SMA50` | Simple moving averages over 20 and 50 observations |
| `EMA20`, `EMA50` | Exponential moving averages over 20 and 50 observations |
| `VWAP` | Volume-weighted average typical price; resets each session |
| `RSI14` | Exponentially smoothed relative strength index, 14-observation period |
| `MACD`, `MACDSignal`, `MACDHist` | MACD (12, 26, 9) and its signal/histogram |
| `BBUpper`, `BBLower`, `BBWidthPct` | 20-observation Bollinger Bands at ±2 standard deviations and band width |
| `ATR14` | Exponentially smoothed average true range over 14 observations |
| `OBV` | On-Balance Volume calculated from close direction and volume |
| `BarReturnPct` | Close-to-close percentage return within each session; avoids treating the overnight gap as a five-minute return |
| `Range`, `RangePct` | High-low price range and range as a percentage of open |
| Session metrics | Open, high, low, close, volume, session returns, intraday change and cumulative return |

## 🖥️ Dashboard walkthrough

The screenshots below are captured from the dashboard interface and its analytical views. Each caption briefly describes what the view is used for. The app uses the supplied historical CSV; live market refresh is not enabled.

### 1. Dashboard overview

**Market overview and layout** — the main interface combines market KPIs, the HDFC Bank header, date/indicator controls and the primary chart panels.

<p align="center"><img src="assets/screenshots/20-dashboard-market-overview.png" alt="Full HDFC Bank stock analytics dashboard overview" width="100%"></p>

**Chart layout** — the main price view is paired with session volume and intraday-change charts for a compact summary.

<p align="center"><img src="assets/screenshots/19-dashboard-chart-layout.png" alt="Dashboard chart layout with price, volume and intraday change" width="100%"></p>

### 2. Price action and technical overlays

- **Five-minute candlesticks:** open, high, low and close for each recorded bar.
- **Price overlays:** closing price compared with SMA, EMA, VWAP and Bollinger Bands.
- **Trend boundaries:** linear trend with residual-standard-deviation boundaries.
- **Intraday patterns:** high–low channel, volume and average time-of-day range.

<p align="center"><img src="assets/screenshots/14-five-minute-candlesticks.png" alt="Five-minute OHLC candlestick chart" width="100%"></p>
<p align="center"><img src="assets/screenshots/18-price-technical-overlays.png" alt="Closing price with technical overlays" width="100%"></p>
<p align="center"><img src="assets/screenshots/12-linear-trend-residual-boundaries.png" alt="Linear trend and residual boundaries" width="100%"></p>
<p align="center"><img src="assets/screenshots/13-intraday-patterns-high-low-channel.png" alt="Intraday patterns and high-low channel" width="100%"></p>

### 3. Momentum and volatility indicators

- **RSI:** momentum values with 30/70 reference levels.
- **MACD:** MACD line, signal line and histogram.
- **Bollinger Bands:** closing price relative to the moving average and upper/lower bands.
- **Band width:** relative expansion and contraction of the bands.
- **ATR:** average true range across 14 observations.
- **Rolling volatility:** rolling 20-bar standard deviation of returns.
- **OBV:** cumulative volume adjusted by closing-price direction.

<p align="center"><img src="assets/screenshots/11-relative-strength-index.png" alt="Relative Strength Index chart" width="100%"></p>
<p align="center"><img src="assets/screenshots/10-macd-momentum.png" alt="MACD momentum chart" width="100%"></p>
<p align="center"><img src="assets/screenshots/09-bollinger-bands-price.png" alt="Price with Bollinger Bands" width="100%"></p>
<p align="center"><img src="assets/screenshots/06-bollinger-band-width.png" alt="Bollinger Band width chart" width="100%"></p>
<p align="center"><img src="assets/screenshots/08-average-true-range.png" alt="Average True Range chart" width="100%"></p>
<p align="center"><img src="assets/screenshots/05-rolling-return-volatility.png" alt="Rolling return volatility chart" width="100%"></p>
<p align="center"><img src="assets/screenshots/07-on-balance-volume.png" alt="On-Balance Volume chart" width="100%"></p>

### 4. Risk, returns and volume

- **Risk and volume overview:** return distribution, intraday return timeline, volume/range scatter and session returns.
- **Session returns and range:** cumulative returns and high–low range by session.
- **Intraday change:** close-to-open percentage change for each session.
- **Session volume:** recorded volume aggregated by trading session.

<p align="center"><img src="assets/screenshots/04-risk-volume-analysis.png" alt="Risk and volume analysis overview" width="100%"></p>
<p align="center"><img src="assets/screenshots/03-session-returns-and-range.png" alt="Session returns and trading range" width="100%"></p>
<p align="center"><img src="assets/screenshots/15-intraday-session-change.png" alt="Intraday change by session" width="100%"></p>
<p align="center"><img src="assets/screenshots/16-session-volume-detail.png" alt="Recorded volume by session with details" width="100%"></p>
<p align="center"><img src="assets/screenshots/17-session-volume-clean-view.png" alt="Recorded volume by session clean view" width="100%"></p>

### 5. Data quality and exports

- **Data quality audit:** counts rows received, missing required fields, duplicate timestamps, invalid OHLC/volume rows and rows remaining after validation.
- **Session summary:** daily open, high, low, close, volume, observation count and return metrics.
- **Filtered analytics table:** tabular data with technical indicators and CSV download options.

<p align="center"><img src="assets/screenshots/02-data-quality-session-summary.png" alt="Data quality audit and session summary" width="100%"></p>
<p align="center"><img src="assets/screenshots/01-filtered-analytics-data-table.png" alt="Filtered analytics data table and CSV exports" width="100%"></p>

> **Interpretation note:** These are screenshots of the project interface and its charts using the bundled historical sample. Indicator values are descriptive, not trading recommendations. The dataset covers 3 April–2 May 2023 and the dashboard does not provide live prices.

## 🎨 Dashboard design

The Streamlit interface uses a consistent HDFC-inspired corporate palette: deep navy for hierarchy, blue for price, teal for momentum/positive emphasis, amber for volatility, and red/green for negative/positive moves. The sidebar contains data and indicator controls, while charts use a consistent white plotting surface, subtle gridlines, clear legends and hover details.

## 🛠️ Technology stack

| Technology | Purpose |
|---|---|
| Python | Application logic and analytical calculations |
| Pandas | Data cleaning, transformations and session aggregation |
| NumPy | Numerical calculations |
| Plotly | Interactive price, volume, momentum and risk charts |
| Streamlit | Interactive web dashboard and controls |
| Tableau Desktop / Public | Second dashboard, guided by the included build document |
| CSV / JSON | Source, prepared datasets and quality audit |
| Pytest | Data-quality regression tests |

## 🗂️ Project structure

```text
HDFCBANK_Dual_Dashboard_Project_Pro/
├── app.py (inside streamlit/)
├── README.md
├── requirements.txt
├── assets/
│   ├── hdfcbank_header.png
│   ├── 01-market-overview.png
│   ├── 02-price-action.png
│   ├── 03-technical-indicators.png
│   ├── 04-risk-volume.png
│   ├── screenshots/
│   │   ├── 01-filtered-analytics-data-table.png
│   │   ├── 02-data-quality-session-summary.png
│   │   └── ... (20 named dashboard screenshots)
│   └── tableau/
│       ├── 00-tableau-linkedin-hero.png
│       ├── 01-tableau-market-overview.png
│       ├── 02-tableau-price-action.png
│       ├── 03-tableau-technical-indicators.png
│       ├── 04-tableau-risk-volume.png
│       └── 05-tableau-dashboard.png
├── data/
│   ├── DATA_DICTIONARY.md
│   ├── HDFCBANK_raw.csv
│   ├── HDFCBANK_cleaned_analytics.csv
│   ├── HDFCBANK_cleaned_analytics.hyper
│   ├── HDFCBANK_session_summary.csv
│   └── data_quality_report.json
├── streamlit/
│   └── app.py
├── notebooks/
│   ├── TASK.7 Plotting trend lines on HDFCBANK CSV Dataset(1).ipynb
│   └── TASK.8 Introduction to Technical Analysis Fundamentals.ipynb
├── tableau/
│   ├── TABLEAU_BUILD_GUIDE.md
│   ├── HDFCBANK_Stock_Analytics.twb
│   ├── HDFCBANK_Stock_Analytics.twbx
│   ├── build_extract.py
│   └── generate_previews.py
└── tests/
    └── test_data_quality.py
```

## 🚀 Run locally on Windows

### 1. Extract the project and open it in VS Code

Open the extracted `HDFCBANK_Dual_Dashboard_Project_Pro` folder in VS Code. Confirm that the `data`, `streamlit`, `tableau` and `tests` folders are visible.

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

### 3. Install dependencies and launch the app

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run streamlit/app.py
```

Open the local URL shown in the terminal, usually `http://localhost:8501`.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run streamlit/app.py
```

## 📊 Build the Tableau dashboard

The Tableau workbook is built and included in this repository:

| File | Purpose |
|---|---|
| `tableau/HDFCBANK_Stock_Analytics.twbx` | Packaged workbook with the Hyper extract — open this in Tableau Desktop or Tableau Public 2026.1+ |
| `tableau/HDFCBANK_Stock_Analytics.twb` | Workbook XML version used for review and version control (relative `../data` paths) |
| `data/HDFCBANK_cleaned_analytics.hyper` | Hyper extract generated by `tableau/build_extract.py` |
| `tableau/TABLEAU_BUILD_GUIDE.md` | Worksheet, calculation and layout specification used to assemble the dashboard |

1. Open `tableau/HDFCBANK_Stock_Analytics.twbx` in Tableau Desktop or Tableau Public.
2. Select the **Dashboard 1** tab for the closing price, session volume and session returns views.
3. Hover over marks to read exact values, and compare these with the matching Streamlit charts.
4. Rebuild or extend the extract at any time with `python tableau/build_extract.py`.

**Current status:** the packaged Tableau workbook is included and verified in Tableau Public 2026.1.

### Tableau dashboard screenshot

<p align="center"><img src="assets/tableau/05-tableau-dashboard.png" alt="HDFC Bank Tableau dashboard with closing price, session volume and session returns" width="100%"></p>

<p align="center"><em>Captured from <code>tableau/HDFCBANK_Stock_Analytics.twbx</code> open in Tableau Public 2026.1 — one 1200 × 850 canvas with closing price and both moving averages, session volume and session returns.</em></p>

### Dashboard previews for GitHub and LinkedIn

These images present the four analytical views on the same prepared dataset and colour palette; they are ready to reuse in the repository and in a LinkedIn post. They are stylised summary cards generated from the cleaned dataset, while the screenshot above is taken directly from the Tableau workbook.

<p align="center"><img src="assets/tableau/00-tableau-linkedin-hero.png" alt="HDFC Bank intraday stock analytics project card" width="100%"></p>
<p align="center"><img src="assets/tableau/01-tableau-market-overview.png" alt="Market overview dashboard preview" width="100%"></p>
<p align="center"><img src="assets/tableau/02-tableau-price-action.png" alt="Price action dashboard preview" width="100%"></p>
<p align="center"><img src="assets/tableau/03-tableau-technical-indicators.png" alt="Technical indicators dashboard preview" width="100%"></p>
<p align="center"><img src="assets/tableau/04-tableau-risk-volume.png" alt="Risk and volume dashboard preview" width="100%"></p>

## 🧪 Run data-quality tests

```bash
pytest -q
```

## ⚠️ Analytical limitations

- The data spans only 18 sessions; it is too limited to support broad claims about long-term behaviour.
- Moving-average periods are counts of observations, not calendar days.
- Technical indicator implementations can differ slightly between platforms, especially during initialization.
- VWAP resets by session; bar returns are grouped by session to avoid interpreting overnight gaps as five-minute returns.
- Cumulative returns are descriptive and depend on the selected window and return convention.
- This project does not model brokerage, taxes, slippage, liquidity constraints or execution.
- No live market connection, forecast engine, buy/sell signal or investment recommendation is included.

## 🔮 Future improvements

- Publish the packaged Tableau workbook to Tableau Public and link the interactive version here.
- Add unit tests for indicator calculations and date/time edge cases.
- Add an optional live-data adapter only after selecting a compliant data provider and documenting rate limits and licensing.
- Add deployment instructions (for example Streamlit Community Cloud) and an automated screenshot-capture step once the live deployment is verified.

## 👨‍💻 Author

Nadeem Ahamad

Data Analytics / Data Science project developed in association with Hackveda Solutions Private Limited Internship.

This project was developed as a financial data analytics and dashboarding portfolio project, with reference to learning and internship experience associated with Hackveda Solutions Private Limited.

## 🔗 GitHub: [@nadeemahamad007](https://github.com/nadeemahamad007)

Project Focus: Intraday Stock Market Analysis · Time-Series Analytics · Technical Indicators · Financial Data Visualization · Data Quality Validation · Python · Pandas · NumPy · Plotly · Streamlit · Power BI

If you find this project useful for learning financial analytics or dashboard development, please consider giving the repository a ⭐ star.

## ⚠️ Disclaimer

This project is intended for educational, learning, and portfolio purposes only. It analyses historical HDFC Bank stock data and does not provide financial, investment, or trading advice. The dataset is historical and does not represent live market prices. HDFC Bank is referenced solely to identify the instrument represented in the dataset. This project is independent and is not an official HDFC Bank product or service.
