# -*- coding: utf-8 -*-
"""
Created on Sun Dec 28 19:42:51 2025

@author: ritwi
"""

import streamlit as st
from options_signal_engine import generate_signal
import pandas as pd

st.set_page_config(page_title="Equity Options OI Dashboard", layout="wide")

st.title("📈 Equity Options OI Trend Dashboard")

ticker = st.text_input("Enter Ticker", "AAPL")

if st.button("Generate Signal"):
    summary, signal = generate_signal(ticker)

    st.subheader("Signal Summary")
    st.metric("Market Sentiment", signal)

    st.subheader("OI Trend Result")
    st.dataframe(summary)

    st.success("Logged Successfully!")
