"""
Generate Tableau-style dashboard preview images for the HDFC Bank analytics project.

The images are rendered with matplotlib using the same data and palette as the
Tableau workbook. They are intended as portfolio / GitHub / LinkedIn previews of
the finished Tableau dashboard.

Usage (from the project root):
    python tableau/generate_previews.py
"""

from __future__ import annotations

import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

# ----------------------------------------------------------------------------
# Paths and palette
# ----------------------------------------------------------------------------
ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "assets" / "tableau"
OUT_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#0B1F3A"
BLUE = "#2563EB"
TEAL = "#14B8A6"
AMBER = "#F59E0B"
RED = "#EF4444"
GREEN = "#16A34A"
PURPLE = "#8B5CF6"
CYAN = "#0EA5E9"
SLATE = "#64748B"
GRID = "#E2E8F0"
PANEL = "#FFFFFF"
CANVAS = "#F1F5F9"
TEXT = "#1E293B"
MUTED = "#64748B"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.edgecolor": GRID,
        "axes.labelcolor": SLATE,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "text.color": TEXT,
        "figure.facecolor": CANVAS,
        "savefig.facecolor": CANVAS,
    }
)


# ----------------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------------
def load_data() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    df = pd.read_csv(DATA_DIR / "HDFCBANK_cleaned_analytics.csv", parse_dates=["Date", "SessionDate"])
    df = df.sort_values("Date").reset_index(drop=True)

    # Add the three prepared fields that the Streamlit app derives at runtime.
    if "ATR14" not in df.columns:
        tr = pd.concat(
            [
                df["High"] - df["Low"],
                (df["High"] - df["Close"].shift()).abs(),
                (df["Low"] - df["Close"].shift()).abs(),
            ],
            axis=1,
        ).max(axis=1)
        df["ATR14"] = tr.ewm(alpha=1 / 14, min_periods=14, adjust=False).mean()
    if "OBV" not in df.columns:
        df["OBV"] = (np.sign(df["Close"].diff()).fillna(0) * df["Volume"]).cumsum()
    if "BBWidthPct" not in df.columns:
        mid = df["Close"].rolling(20, min_periods=20).mean()
        df["BBWidthPct"] = (df["BBUpper"] - df["BBLower"]) / mid * 100

    summary = pd.read_csv(DATA_DIR / "HDFCBANK_session_summary.csv", parse_dates=["SessionDate", "Date"])
    quality = json.loads((DATA_DIR / "data_quality_report.json").read_text(encoding="utf-8"))
    return df, summary, quality


# ----------------------------------------------------------------------------
# Drawing helpers
# ----------------------------------------------------------------------------
def add_panel(fig, rect, title, subtitle=None, accent=BLUE):
    """Draw a rounded white panel and a title; return the inset axes rect."""
    x, y, w, h = rect
    pad = 0.012
    panel = mpatches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.006,rounding_size=0.012",
        linewidth=1.0,
        edgecolor="#E2E8F0",
        facecolor=PANEL,
        transform=fig.transFigure,
        zorder=-10,
    )
    fig.patches.append(panel)
    # accent bar
    fig.add_artist(
        mpatches.Rectangle(
            (x + 0.012, y + h - 0.038),
            0.004,
            0.026,
            transform=fig.transFigure,
            facecolor=accent,
            edgecolor="none",
            zorder=2,
        )
    )
    fig.text(
        x + 0.024,
        y + h - 0.026,
        title,
        transform=fig.transFigure,
        ha="left",
        va="center",
        fontsize=12.5,
        fontweight="bold",
        color=NAVY,
        zorder=3,
    )
    if subtitle:
        fig.text(
            x + 0.024,
            y + h - 0.049,
            subtitle,
            transform=fig.transFigure,
            ha="left",
            va="center",
            fontsize=8.2,
            color=MUTED,
            zorder=3,
        )
    top_offset = 0.072 if subtitle else 0.052
    axes_rect = [x + pad + 0.006, y + pad + 0.004, w - 2 * pad - 0.012, h - top_offset - pad]
    return axes_rect


def style_axes(ax, grid_axis="y", show_x=True):
    ax.set_facecolor(PANEL)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    if grid_axis in ("y", "both"):
        ax.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
    if grid_axis in ("x", "both"):
        ax.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)
    ax.tick_params(axis="both", length=0, labelsize=8.2, pad=4)
    if not show_x:
        ax.tick_params(axis="x", labelbottom=False)


def date_axis(ax, df):
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=7))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    ax.set_xlim(df["Date"].min(), df["Date"].max())


def kpi_card(fig, x, y, w, h, label, value, delta=None, delta_color=GREEN, accent=BLUE):
    card = mpatches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.004,rounding_size=0.010",
        linewidth=1.0,
        edgecolor="#E2E8F0",
        facecolor=PANEL,
        transform=fig.transFigure,
        zorder=1,
    )
    fig.patches.append(card)
    fig.add_artist(
        mpatches.Rectangle(
            (x, y + 0.012),
            0.0035,
            h - 0.024,
            transform=fig.transFigure,
            facecolor=accent,
            edgecolor="none",
            zorder=2,
        )
    )
    fig.text(x + 0.016, y + h - 0.026, label, transform=fig.transFigure, fontsize=8.0, color=MUTED, zorder=3)
    fig.text(
        x + 0.016,
        y + h - 0.061,
        value,
        transform=fig.transFigure,
        fontsize=17.5,
        fontweight="bold",
        color=NAVY,
        zorder=3,
    )
    if delta:
        fig.text(x + 0.016, y + 0.014, delta, transform=fig.transFigure, fontsize=8.0, color=delta_color, zorder=3)


def header(fig, title, subtitle, badge="TABLEAU DASHBOARD"):
    band_h = 0.118
    fig.add_artist(
        mpatches.Rectangle(
            (0, 1 - band_h), 1, band_h, transform=fig.transFigure, facecolor=NAVY, edgecolor="none", zorder=0
        )
    )
    fig.text(0.032, 0.972, "HDFC BANK", transform=fig.transFigure, fontsize=10.5, color="#93C5FD", fontweight="bold")
    fig.text(0.032, 0.936, title, transform=fig.transFigure, fontsize=23, color="white", fontweight="bold")
    fig.text(0.032, 0.902, subtitle, transform=fig.transFigure, fontsize=9.2, color="#CBD5E1")
    # badge
    badge_w = 0.185
    badge_patch = mpatches.FancyBboxPatch(
        (0.968 - badge_w, 0.925),
        badge_w,
        0.042,
        boxstyle="round,pad=0.004,rounding_size=0.008",
        transform=fig.transFigure,
        facecolor="#1E3A5F",
        edgecolor="#3B82F6",
        linewidth=1.0,
        zorder=2,
    )
    fig.patches.append(badge_patch)
    fig.text(
        0.968 - badge_w / 2,
        0.946,
        badge,
        transform=fig.transFigure,
        ha="center",
        va="center",
        fontsize=8.0,
        color="#BFDBFE",
        fontweight="bold",
        zorder=3,
    )


def footer(fig, text="Historical sample · 3 Apr – 2 May 2023 · Not live market data · Educational portfolio project"):
    fig.text(0.032, 0.018, text, transform=fig.transFigure, fontsize=7.5, color=MUTED)
    fig.text(
        0.968,
        0.018,
        "Source: HDFCBANK 5-minute OHLCV  ·  Tableau",
        transform=fig.transFigure,
        fontsize=7.5,
        color=MUTED,
        ha="right",
    )


def period_change(df):
    first = df["Close"].iloc[0]
    last = df["Close"].iloc[-1]
    return (last / first - 1) * 100, first, last


def fmt_volume(v):
    if v >= 1e9:
        return f"{v/1e9:.2f}B"
    if v >= 1e6:
        return f"{v/1e6:.1f}M"
    if v >= 1e3:
        return f"{v/1e3:.1f}K"
    return f"{v:,.0f}"


# ----------------------------------------------------------------------------
# Dashboard 1 — Market overview
# ----------------------------------------------------------------------------
def dashboard_market_overview(df, summary, quality):
    fig = plt.figure(figsize=(16, 9), dpi=170)
    header(
        fig,
        "Market Overview",
        "Closing price, moving averages, session volume and intraday change",
    )

    chg, first, last = period_change(df)
    value_color = GREEN if chg >= 0 else RED
    kpis = [
        ("Latest close", f"₹{last:,.2f}", f"{chg:+.2f}% period change", value_color, BLUE),
        ("Period high", f"₹{df['High'].max():,.2f}", "Highest 5-min high", TEXT, AMBER),
        ("Period low", f"₹{df['Low'].min():,.2f}", "Lowest 5-min low", TEXT, TEAL),
        ("Total volume", fmt_volume(df["Volume"].sum()), f"{len(df):,} observations", TEXT, PURPLE),
        ("Trading sessions", f"{quality['sessions']}", "Historical sample", TEXT, CYAN),
    ]
    card_y, card_h, card_w, gap = 0.755, 0.105, 0.176, 0.012
    for i, (label, value, delta, dcolor, accent) in enumerate(kpis):
        kpi_card(fig, 0.032 + i * (card_w + gap), card_y, card_w, card_h, label, value, delta, dcolor, accent)

    # Main price chart
    ax = fig.add_axes(add_panel(fig, (0.032, 0.385, 0.61, 0.335), "Closing price & moving averages", "5-minute observations with 20/50-observation moving averages", BLUE))
    ax.plot(df["Date"], df["Close"], color=BLUE, linewidth=1.6, label="Close", zorder=4)
    ax.plot(df["Date"], df["SMA20"], color=TEAL, linewidth=1.2, label="SMA20", zorder=3)
    ax.plot(df["Date"], df["SMA50"], color=AMBER, linewidth=1.2, label="SMA50", zorder=3)
    ax.plot(df["Date"], df["EMA20"], color=PURPLE, linewidth=1.0, label="EMA20", alpha=0.9, zorder=2)
    style_axes(ax, "y")
    date_axis(ax, df)
    ax.set_ylabel("Price (₹)")
    ax.legend(loc="upper left", frameon=False, ncol=4, fontsize=8, handlelength=2.2)
    ax.margins(x=0.01, y=0.12)

    # Volume by session
    ax2 = fig.add_axes(add_panel(fig, (0.66, 0.385, 0.308, 0.335), "Session volume", "Recorded volume aggregated by trading session", TEAL))
    s = summary.dropna(subset=["Volume"]).copy()
    colors = [TEAL if r >= 0 else BLUE for r in s["DailyReturnPct"].fillna(0)]
    ax2.bar(s["SessionDate"], s["Volume"] / 1e6, color=colors, width=0.72, zorder=3)
    style_axes(ax2, "y")
    ax2.set_ylabel("Volume (millions)")
    ax2.tick_params(axis="x", rotation=45, labelsize=7.4)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    ax2.margins(x=0.02)

    # Session close vs open
    ax3 = fig.add_axes(add_panel(fig, (0.032, 0.075, 0.45, 0.275), "Session close vs open", "Intraday change for each session", GREEN))
    intraday = (s["Close"] / s["Open"] - 1) * 100
    bar_colors = [GREEN if v >= 0 else RED for v in intraday]
    ax3.bar(s["SessionDate"], intraday, color=bar_colors, width=0.72, zorder=3)
    ax3.axhline(0, color=SLATE, linewidth=1.0, zorder=2)
    style_axes(ax3, "y")
    ax3.set_ylabel("Change (%)")
    ax3.tick_params(axis="x", rotation=45, labelsize=7.4)
    ax3.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))

    # Cumulative session return
    ax4 = fig.add_axes(add_panel(fig, (0.505, 0.075, 0.463, 0.275), "Cumulative session return", "Compounded close-to-close session returns", AMBER))
    ax4.plot(s["SessionDate"], s["CumulativeReturnPct"], color=AMBER, linewidth=2.0, marker="o", markersize=3, zorder=3)
    ax4.fill_between(s["SessionDate"], s["CumulativeReturnPct"], 0, color=AMBER, alpha=0.10, zorder=1)
    ax4.axhline(0, color=SLATE, linewidth=1.0, zorder=2)
    style_axes(ax4, "y")
    ax4.set_ylabel("Return (%)")
    ax4.tick_params(axis="x", rotation=45, labelsize=7.4)
    ax4.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))

    footer(fig, f"Latest close ₹{last:,.2f} · Period {first:,.2f} → {last:,.2f} · {len(df):,} observations · {quality['sessions']} sessions")
    out = OUT_DIR / "01-tableau-market-overview.png"
    fig.savefig(out, dpi=170, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    return out


# ----------------------------------------------------------------------------
# Dashboard 2 — Price action
# ----------------------------------------------------------------------------
def dashboard_price_action(df, summary, quality):
    fig = plt.figure(figsize=(16, 9), dpi=170)
    header(fig, "Price Action", "High-low channel, five-minute volume and time-of-day profiles")

    # Close with high-low envelope
    ax = fig.add_axes(add_panel(fig, (0.032, 0.535, 0.64, 0.33), "Close with high–low range", "Five-minute high/low envelope around the closing price", BLUE))
    ax.fill_between(df["Date"], df["Low"], df["High"], color=TEAL, alpha=0.16, linewidth=0, label="High–low range", zorder=1)
    ax.plot(df["Date"], df["Close"], color=BLUE, linewidth=1.3, label="Close", zorder=3)
    style_axes(ax, "y")
    date_axis(ax, df)
    ax.set_ylabel("Price (₹)")
    ax.legend(loc="upper left", frameon=False, fontsize=8, ncol=2)
    ax.margins(x=0.01, y=0.08)

    # Volume by bar, coloured by direction
    ax2 = fig.add_axes(add_panel(fig, (0.69, 0.535, 0.278, 0.33), "Five-minute volume", "Bars coloured by candle direction", TEAL))
    up = df["Close"] >= df["Open"]
    ax2.bar(df["Date"], df["Volume"] / 1e3, width=0.006, color=np.where(up, TEAL, RED), alpha=0.85, zorder=3)
    style_axes(ax2, "y")
    ax2.set_ylabel("Volume (thousands)")
    date_axis(ax2, df)
    ax2.tick_params(axis="x", rotation=45, labelsize=7.2)

    # Average volume by time of day
    ax3 = fig.add_axes(add_panel(fig, (0.032, 0.075, 0.46, 0.395), "Average volume by time of day", "Mean recorded volume for each 5-minute clock slot", PURPLE))
    df["Clock"] = df["Date"].dt.strftime("%H:%M")
    vol_time = df.groupby("Clock")["Volume"].mean()
    x = np.arange(len(vol_time))
    ax3.plot(x, vol_time.values / 1e3, color=PURPLE, linewidth=1.8, zorder=3)
    ax3.fill_between(x, vol_time.values / 1e3, 0, color=PURPLE, alpha=0.10, zorder=1)
    style_axes(ax3, "y")
    ax3.set_ylabel("Volume (thousands)")
    ticks = list(range(0, len(vol_time), max(1, len(vol_time) // 9)))
    ax3.set_xticks(ticks)
    ax3.set_xticklabels([vol_time.index[i] for i in ticks], rotation=45, fontsize=7.4)
    ax3.margins(x=0.01)

    # Average range by time of day
    ax4 = fig.add_axes(add_panel(fig, (0.515, 0.075, 0.453, 0.395), "Average range by time of day", "Mean high–low range as a percentage of open", AMBER))
    rng_time = df.groupby("Clock")["RangePct"].mean()
    ax4.plot(np.arange(len(rng_time)), rng_time.values, color=AMBER, linewidth=1.8, zorder=3)
    ax4.fill_between(np.arange(len(rng_time)), rng_time.values, 0, color=AMBER, alpha=0.10, zorder=1)
    style_axes(ax4, "y")
    ax4.set_ylabel("Range (%)")
    ticks = list(range(0, len(rng_time), max(1, len(rng_time) // 9)))
    ax4.set_xticks(ticks)
    ax4.set_xticklabels([rng_time.index[i] for i in ticks], rotation=45, fontsize=7.4)
    ax4.margins(x=0.01)

    footer(fig)
    out = OUT_DIR / "02-tableau-price-action.png"
    fig.savefig(out, dpi=170, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    return out


# ----------------------------------------------------------------------------
# Dashboard 3 — Technical indicators
# ----------------------------------------------------------------------------
def dashboard_technical(df, summary, quality):
    fig = plt.figure(figsize=(16, 9), dpi=170)
    header(fig, "Technical Indicators", "Momentum, trend and volatility views — descriptive, not trading signals")

    # RSI
    ax = fig.add_axes(add_panel(fig, (0.032, 0.535, 0.46, 0.33), "Relative Strength Index (14)", "30 / 70 reference levels", TEAL))
    ax.axhspan(30, 70, color=TEAL, alpha=0.06, zorder=0)
    ax.plot(df["Date"], df["RSI14"], color=TEAL, linewidth=1.4, zorder=3)
    ax.axhline(70, color=RED, linewidth=1.0, linestyle="--", zorder=2)
    ax.axhline(30, color=GREEN, linewidth=1.0, linestyle="--", zorder=2)
    ax.set_ylim(0, 100)
    style_axes(ax, "y")
    date_axis(ax, df)
    ax.set_ylabel("RSI")
    ax.tick_params(axis="x", rotation=45, labelsize=7.2)

    # MACD
    ax2 = fig.add_axes(add_panel(fig, (0.515, 0.535, 0.453, 0.33), "MACD (12, 26, 9)", "MACD line, signal line and histogram", BLUE))
    ax2.bar(df["Date"], df["MACDHist"], color=np.where(df["MACDHist"] >= 0, TEAL, RED), width=0.006, alpha=0.55, zorder=2)
    ax2.plot(df["Date"], df["MACD"], color=BLUE, linewidth=1.3, label="MACD", zorder=3)
    ax2.plot(df["Date"], df["MACDSignal"], color=AMBER, linewidth=1.2, label="Signal", zorder=3)
    ax2.axhline(0, color=SLATE, linewidth=0.9, zorder=1)
    style_axes(ax2, "y")
    date_axis(ax2, df)
    ax2.set_ylabel("MACD")
    ax2.legend(loc="upper left", frameon=False, fontsize=8, ncol=2)
    ax2.tick_params(axis="x", rotation=45, labelsize=7.2)

    # Bollinger Bands
    ax3 = fig.add_axes(add_panel(fig, (0.032, 0.075, 0.46, 0.395), "Bollinger Bands (20, ±2 SD)", "Close, middle SMA20 and upper/lower bands", AMBER))
    ax3.fill_between(df["Date"], df["BBLower"], df["BBUpper"], color=AMBER, alpha=0.12, linewidth=0, label="±2 SD", zorder=1)
    ax3.plot(df["Date"], df["BBUpper"], color=AMBER, linewidth=0.9, linestyle="--", zorder=2)
    ax3.plot(df["Date"], df["BBLower"], color=AMBER, linewidth=0.9, linestyle="--", zorder=2)
    ax3.plot(df["Date"], df["SMA20"], color=TEAL, linewidth=1.1, label="SMA20", zorder=3)
    ax3.plot(df["Date"], df["Close"], color=BLUE, linewidth=1.3, label="Close", zorder=4)
    style_axes(ax3, "y")
    date_axis(ax3, df)
    ax3.set_ylabel("Price (₹)")
    ax3.legend(loc="upper left", frameon=False, fontsize=8, ncol=3)
    ax3.tick_params(axis="x", rotation=45, labelsize=7.2)

    # ATR
    ax4 = fig.add_axes(add_panel(fig, (0.515, 0.075, 0.453, 0.395), "Average True Range (14)", "Smoothed high–low trading range", PURPLE))
    ax4.plot(df["Date"], df["ATR14"], color=PURPLE, linewidth=1.6, zorder=3)
    ax4.fill_between(df["Date"], df["ATR14"], 0, color=PURPLE, alpha=0.10, zorder=1)
    style_axes(ax4, "y")
    date_axis(ax4, df)
    ax4.set_ylabel("ATR (₹)")
    ax4.tick_params(axis="x", rotation=45, labelsize=7.2)

    footer(fig, "Indicators are descriptive calculations on a historical sample · They are not buy/sell signals or investment advice")
    out = OUT_DIR / "03-tableau-technical-indicators.png"
    fig.savefig(out, dpi=170, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    return out


# ----------------------------------------------------------------------------
# Dashboard 4 — Risk & volume
# ----------------------------------------------------------------------------
def dashboard_risk_volume(df, summary, quality):
    fig = plt.figure(figsize=(16, 9), dpi=170)
    header(fig, "Risk & Volume", "Return distribution, range/volume relationship and session-level comparisons")

    # Return distribution
    ax = fig.add_axes(add_panel(fig, (0.032, 0.525, 0.46, 0.34), "Within-session bar-return distribution", "Close-to-close 5-minute returns, grouped by session", BLUE))
    rets = df["BarReturnPct"].dropna()
    ax.hist(rets, bins=60, color=BLUE, alpha=0.85, edgecolor="white", linewidth=0.4, zorder=3)
    ax.axvline(0, color=SLATE, linewidth=1.0, zorder=2)
    style_axes(ax, "y")
    ax.set_xlabel("Return (%)")
    ax.set_ylabel("Observations")

    # Range vs volume scatter
    ax2 = fig.add_axes(add_panel(fig, (0.515, 0.525, 0.453, 0.34), "Intrabar range vs volume", "Colour shows the bar return (%)", TEAL))
    sc = ax2.scatter(
        df["RangePct"], df["Volume"] / 1e3, c=df["BarReturnPct"], cmap="RdYlGn", s=10, alpha=0.65, linewidths=0, zorder=3
    )
    style_axes(ax2, "both")
    ax2.set_xlabel("Range (% of open)")
    ax2.set_ylabel("Volume (thousands)")
    cbar = fig.colorbar(sc, ax=ax2, fraction=0.035, pad=0.015)
    cbar.set_label("Bar return (%)", fontsize=7.5)
    cbar.ax.tick_params(labelsize=7)

    # Session returns
    ax3 = fig.add_axes(add_panel(fig, (0.032, 0.075, 0.46, 0.375), "Session close-to-close returns", "Daily return between consecutive sessions", GREEN))
    s = summary.dropna(subset=["DailyReturnPct"])
    ax3.bar(s["SessionDate"], s["DailyReturnPct"], color=np.where(s["DailyReturnPct"] >= 0, GREEN, RED), width=0.72, zorder=3)
    ax3.axhline(0, color=SLATE, linewidth=1.0, zorder=2)
    style_axes(ax3, "y")
    ax3.set_ylabel("Return (%)")
    ax3.tick_params(axis="x", rotation=45, labelsize=7.2)
    ax3.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))

    # Session range
    ax4 = fig.add_axes(add_panel(fig, (0.515, 0.075, 0.453, 0.375), "Session high–low range", "Range as a percentage of the session open", AMBER))
    ax4.bar(s["SessionDate"], s["DailyRangePct"], color=AMBER, width=0.72, zorder=3)
    style_axes(ax4, "y")
    ax4.set_ylabel("Range (%)")
    ax4.tick_params(axis="x", rotation=45, labelsize=7.2)
    ax4.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))

    footer(fig, f"{len(df):,} observations · {quality['sessions']} sessions · Return conventions documented in the project README")
    out = OUT_DIR / "04-tableau-risk-volume.png"
    fig.savefig(out, dpi=170, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    return out


# ----------------------------------------------------------------------------
# LinkedIn hero card
# ----------------------------------------------------------------------------
def linkedin_hero(df, summary, quality):
    fig = plt.figure(figsize=(12, 6.27), dpi=170)
    fig.add_artist(mpatches.Rectangle((0, 0), 1, 1, transform=fig.transFigure, facecolor=NAVY, edgecolor="none"))
    # decorative line
    fig.add_artist(mpatches.Rectangle((0, 0.72), 1, 0.004, transform=fig.transFigure, facecolor=BLUE, edgecolor="none"))

    fig.text(0.055, 0.87, "HDFC BANK", transform=fig.transFigure, fontsize=13, color="#93C5FD", fontweight="bold")
    fig.text(0.055, 0.79, "Intraday Stock Analytics", transform=fig.transFigure, fontsize=30, color="white", fontweight="bold")
    fig.text(
        0.055,
        0.71,
        "Dual dashboard project  ·  Streamlit + Tableau",
        transform=fig.transFigure,
        fontsize=12,
        color="#CBD5E1",
    )

    chg, first, last = period_change(df)
    stats = [
        ("Observations", f"{len(df):,}"),
        ("Sessions", f"{quality['sessions']}"),
        ("Period high", f"₹{df['High'].max():,.2f}"),
        ("Period low", f"₹{df['Low'].min():,.2f}"),
    ]
    for i, (label, value) in enumerate(stats):
        x = 0.055 + i * 0.23
        fig.text(x, 0.55, label.upper(), transform=fig.transFigure, fontsize=8, color="#94A3B8")
        fig.text(x, 0.47, value, transform=fig.transFigure, fontsize=17, color="white", fontweight="bold")
    fig.text(
        0.055,
        0.38,
        f"Latest close ₹{last:,.2f}   ·   {chg:+.2f}% over the sample",
        transform=fig.transFigure,
        fontsize=10,
        color="#93C5FD",
    )
    fig.text(
        0.055,
        0.24,
        "Price action · Technical indicators · Volatility · Volume\nRisk analysis · Data quality · CSV exports",
        transform=fig.transFigure,
        fontsize=9.2,
        color="#CBD5E1",
        linespacing=1.5,
    )
    fig.text(
        0.055,
        0.10,
        "Educational portfolio project · Historical 3 Apr – 2 May 2023 · Not live market data",
        transform=fig.transFigure,
        fontsize=7.8,
        color="#64748B",
    )
    # right-side mini sparkline
    ax = fig.add_axes([0.62, 0.14, 0.33, 0.42])
    ax.set_facecolor(NAVY)
    ax.plot(df["Date"], df["Close"], color=TEAL, linewidth=1.6)
    ax.fill_between(df["Date"], df["Close"], df["Close"].min(), color=TEAL, alpha=0.10)
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)

    out = OUT_DIR / "00-tableau-linkedin-hero.png"
    fig.savefig(out, dpi=170, bbox_inches="tight", pad_inches=0.0)
    plt.close(fig)
    return out


def main():
    df, summary, quality = load_data()
    outputs = [
        dashboard_market_overview(df, summary, quality),
        dashboard_price_action(df, summary, quality),
        dashboard_technical(df, summary, quality),
        dashboard_risk_volume(df, summary, quality),
        linkedin_hero(df, summary, quality),
    ]
    for out in outputs:
        print("wrote", out.relative_to(ROOT), f"({out.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    main()
