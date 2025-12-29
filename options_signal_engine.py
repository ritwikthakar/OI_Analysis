# -*- coding: utf-8 -*-
"""
Created on Sun Dec 28 19:35:52 2025

@author: ritwi
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime
import os

LOG_FILE = "signal_logs.csv"


def fetch_option_chain(ticker):
    tk = yf.Ticker(ticker)

    # nearest expiry
    expiry = tk.options[0]
    chain = tk.option_chain(expiry)

    calls = chain.calls.copy()
    puts = chain.puts.copy()

    calls["type"] = "CALL"
    puts["type"] = "PUT"

    df = pd.concat([calls, puts])
    df["expiry"] = expiry
    df["timestamp"] = datetime.now()

    return df


def infer_trend_from_oi(df):
    results = []

    grouped = df.groupby("type")

    for opt_type, d in grouped:
        d = d.sort_values("strike")

        # Open Interest Direction
        d["oi_change"] = d["openInterest"].diff()
        d["vol_change"] = d["volume"].diff()

        # RULES
        total_oi = d["openInterest"].iloc[-1] - d["openInterest"].iloc[0]
        total_vol = d["volume"].sum()

        if total_oi > 0 and total_vol > 0:
            signal = "BUY"
            sentiment = "Bullish" if opt_type == "CALL" else "Bearish"
        elif total_oi < 0 and total_vol > 0:
            signal = "UNWIND"
            sentiment = "Weakness"
        else:
            signal = "AVOID"
            sentiment = "Neutral"

        results.append({
            "type": opt_type,
            "signal": signal,
            "sentiment": sentiment,
            "oi_trend": total_oi,
            "volume": total_vol
        })

    return pd.DataFrame(results)


def decide_final_signal(summary):
    call_sig = summary[summary.type == "CALL"].iloc[0]
    put_sig = summary[summary.type == "PUT"].iloc[0]

    if call_sig.signal == "BUY" and put_sig.signal == "UNWIND":
        return "STRONG BULLISH"
    elif put_sig.signal == "BUY" and call_sig.signal == "UNWIND":
        return "STRONG BEARISH"
    elif call_sig.signal == "BUY" and put_sig.signal == "BUY":
        return "SIDEWAYS"
    else:
        return "AVOID"


def log_signal(ticker, signal):
    entry = {
        "timestamp": datetime.now(),
        "ticker": ticker,
        "signal": signal
    }

    if not os.path.exists(LOG_FILE):
        pd.DataFrame([entry]).to_csv(LOG_FILE, index=False)
    else:
        df = pd.read_csv(LOG_FILE)
        df = pd.concat([df, pd.DataFrame([entry])])
        df.to_csv(LOG_FILE, index=False)


def generate_signal(ticker):
    df = fetch_option_chain(ticker)
    summary = infer_trend_from_oi(df)
    final_signal = decide_final_signal(summary)

    log_signal(ticker, final_signal)

    return summary, final_signal
