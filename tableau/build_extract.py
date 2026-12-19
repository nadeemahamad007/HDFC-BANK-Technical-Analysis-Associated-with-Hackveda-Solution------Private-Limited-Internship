"""
Build a Tableau Hyper extract for the HDFC Bank analytics workbook.

Tableau Public requires workbooks to use extracts rather than live CSV
connections. This script creates the extract used by the packaged workbook.

Usage (from the project root):
    python tableau/build_extract.py
"""

from __future__ import annotations

import datetime as dt
import pathlib

import numpy as np
import pandas as pd
from tableauhyperapi import (
    Connection,
    CreateMode,
    HyperProcess,
    Inserter,
    SqlType,
    TableDefinition,
    TableName,
    Telemetry,
)

ROOT = pathlib.Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "HDFCBANK_cleaned_analytics.csv"
HYPER_PATH = ROOT / "data" / "HDFCBANK_cleaned_analytics.hyper"


def load_frame() -> pd.DataFrame:
    df = pd.read_csv(CSV_PATH)
    df["Date"] = pd.to_datetime(df["Date"])
    df["SessionDate"] = pd.to_datetime(df["SessionDate"]).dt.date
    df = df.sort_values("Date").reset_index(drop=True)

    # Match the indicator definitions used by the Streamlit application.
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

    # Time is stored as "HH:MM"; use a neutral date so Hyper can treat it as a timestamp.
    def parse_time(value: str) -> dt.datetime:
        hour, minute = str(value).split(":")[:2]
        return dt.datetime(1900, 1, 1, int(hour), int(minute))

    df["Time"] = df["Time"].map(parse_time)
    return df


def to_python(value):
    if value is None:
        return None
    if isinstance(value, float) and np.isnan(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()
    if isinstance(value, dt.datetime):
        return value
    if isinstance(value, dt.date):
        return value
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    return value


def main() -> None:
    df = load_frame()
    columns = [
        ("Date", SqlType.timestamp()),
        ("Open", SqlType.double()),
        ("High", SqlType.double()),
        ("Low", SqlType.double()),
        ("Close", SqlType.double()),
        ("Volume", SqlType.big_int()),
        ("SessionDate", SqlType.date()),
        ("Time", SqlType.timestamp()),
        ("Year", SqlType.big_int()),
        ("Month", SqlType.text()),
        ("DayOfWeek", SqlType.text()),
        ("BarReturnPct", SqlType.double()),
        ("PriceChange", SqlType.double()),
        ("SMA20", SqlType.double()),
        ("SMA50", SqlType.double()),
        ("EMA20", SqlType.double()),
        ("EMA50", SqlType.double()),
        ("Range", SqlType.double()),
        ("RangePct", SqlType.double()),
        ("TypicalPrice", SqlType.double()),
        ("VWAP", SqlType.double()),
        ("RSI14", SqlType.double()),
        ("MACD", SqlType.double()),
        ("MACDSignal", SqlType.double()),
        ("MACDHist", SqlType.double()),
        ("BBUpper", SqlType.double()),
        ("BBLower", SqlType.double()),
        ("BBWidthPct", SqlType.double()),
        ("ATR14", SqlType.double()),
        ("OBV", SqlType.double()),
    ]
    table_def = TableDefinition(
        table_name=TableName("Extract", "Extract"),
        columns=[TableDefinition.Column(name, sql_type) for name, sql_type in columns],
    )

    HYPER_PATH.unlink(missing_ok=True)
    with HyperProcess(Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU) as hyper:
        with Connection(hyper.endpoint, str(HYPER_PATH), CreateMode.CREATE_AND_REPLACE) as connection:
            connection.catalog.create_schema("Extract")
            connection.catalog.create_table(table_def)
            rows = [tuple(to_python(row[name]) for name, _ in columns) for _, row in df.iterrows()]
            with Inserter(connection, table_def) as inserter:
                inserter.add_rows(rows)
                inserter.execute()
            count = connection.execute_scalar_query('SELECT COUNT(*) FROM "Extract"."Extract"')
            print(f"rows={count}")
    print(f"wrote {HYPER_PATH.relative_to(ROOT)} ({HYPER_PATH.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
