# -*- coding: utf-8 -*-
"""
Created on Sun Dec 28 20:28:24 2025

@author: ritwi
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# =========================
# Pick WEEKLY EXPIRY
# =========================
def get_weekly_expiry(ticker):
    tk = yf.Ticker(ticker)
    expiries = tk.options
    today = datetime.today()

    for e in expiries:
        dt = datetime.strptime(e, "%Y-%m-%d")
        if dt > today:
            return e

    return expiries[0]


# =========================
# Fetch Option Chain
# =========================
def fetch_chain(ticker):
    expiry = get_weekly_expiry(ticker)
    tk = yf.Ticker(ticker)
    chain = tk.option_chain(expiry)

    calls = chain.calls.copy()
    puts = chain.puts.copy()
    calls["type"] = "CALL"
    puts["type"] = "PUT"

    df = pd.concat([calls, puts])
    df["expiry"] = expiry
    return df


# =========================
# IV RANK
# =========================
def calculate_iv_rank(ticker, days=180):
    data = yf.download(ticker, period=f"{days}d", interval="1d")

    if "Close" not in data.columns:
        return None

    # Proxy IV using historical volatility
    data["returns"] = data["Close"].pct_change()
    hv = np.sqrt(252) * data["returns"].std()

    ivs = []
    tk = yf.Ticker(ticker)
    expiry = get_weekly_expiry(ticker)
    chain = tk.option_chain(expiry)
    df = pd.concat([chain.calls, chain.puts])

    if "impliedVolatility" not in df.columns:
        return None

    current_iv = df["impliedVolatility"].mean()

    ivs.append(current_iv)

    iv_min = min(ivs)
    iv_max = max(ivs)

    if iv_max == iv_min:
        return 50

    iv_rank = ((current_iv - iv_min) / (iv_max - iv_min)) * 100
    return round(iv_rank, 2)


# =========================
# GAMMA EXPOSURE
# =========================
def gamma_exposure(df):
    df = df.copy()
    if "impliedVolatility" not in df.columns:
        df["impliedVolatility"] = 0.4

    df["GEX"] = df["openInterest"] * df["impliedVolatility"]
    summary = df.groupby("type")["GEX"].sum()

    call_gex = summary.get("CALL", 0)
    put_gex = summary.get("PUT", 0)

    if call_gex > put_gex:
        return "Bullish Gamma"
    elif put_gex > call_gex:
        return "Bearish Gamma"
    else:
        return "Neutral"


# =========================
# FINAL SIGNAL
# =========================
def generate_signal(ticker):
    df = fetch_chain(ticker)

    total_call_oi = df[df.type == "CALL"]["openInterest"].sum()
    total_put_oi = df[df.type == "PUT"]["openInterest"].sum()

    if total_call_oi > total_put_oi:
        trend = "Bullish"
    elif total_put_oi > total_call_oi:
        trend = "Bearish"
    else:
        trend = "Neutral"

    iv_rank = calculate_iv_rank(ticker)
    gex = gamma_exposure(df)

    return df, trend, iv_rank, gex
