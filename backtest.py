# -*- coding: utf-8 -*-
"""
Created on Sun Dec 28 19:41:49 2025

@author: ritwi
"""

import yfinance as yf
import pandas as pd
from options_signal_engine import generate_signal


def backtest(ticker, days=30):
    data = yf.download(ticker, period=f"{days}d", interval="1d")
    data["Return"] = data["Close"].pct_change()

    wins = 0
    losses = 0

    for i in range(len(data) - 1):
        _, sig = generate_signal(ticker)

        if sig == "STRONG BULLISH" and data["Return"].iloc[i+1] > 0:
            wins += 1
        elif sig == "STRONG BEARISH" and data["Return"].iloc[i+1] < 0:
            wins += 1
        else:
            losses += 1

    return wins, losses
