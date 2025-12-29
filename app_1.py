# -*- coding: utf-8 -*-
"""
Created on Sun Dec 28 20:29:23 2025

@author: ritwi
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from options_signal_engine_1 import generate_signal

st.set_page_config(page_title="Equity Options Scanner", layout="wide")

st.title("📈 Equity Options Weekly Scanner")

tickers = st.text_input("Enter tickers separated by commas", "AAPL,MSFT,TSLA,NVDA")

if st.button("Run Scanner"):
    tickers = [t.strip().upper() for t in tickers.split(",")]

    results = []

    for t in tickers:
        df, trend, iv_rank, gex = generate_signal(t)

        total_call_oi = df[df.type=="CALL"]["openInterest"].sum()
        total_put_oi = df[df.type=="PUT"]["openInterest"].sum()

        results.append([
            t,
            trend,
            iv_rank,
            gex,
            total_call_oi,
            total_put_oi
        ])

        st.subheader(f"Heatmap — {t}")

        pivot = df.pivot_table(index="strike", columns="type", values="openInterest", aggfunc="sum")
        pivot = pivot.fillna(0)

        fig = px.imshow(
            pivot.T,
            color_continuous_scale="RdYlGn",
            title=f"{t} OI Heatmap"
        )

        st.plotly_chart(fig, use_container_width=True)

    table = pd.DataFrame(results, columns=[
        "Ticker",
        "Trend",
        "IV Rank",
        "Gamma Bias",
        "Total Call OI",
        "Total Put OI"
    ])

    st.subheader("Scanner Results")
    st.dataframe(table)
