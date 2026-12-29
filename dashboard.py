import streamlit as st
import pandas as pd
import plotly.graph_objects as go


def show_dashboard(data, symbol):

    st.title("FOREX AI PRO")

    st.subheader(f"Market: {symbol}")

    if data.empty:
        st.warning("No market data available")
        return

    latest_price = float(data["Close"].iloc[-1])

    st.metric(
        "Current Price",
        round(latest_price, 5)
    )

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data["Close"],
            name="Market Price"
        )
    )

    if "SMA20" in data.columns:
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=data["SMA20"],
                name="SMA 20"
            )
        )

    if "SMA50" in data.columns:
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=data["SMA50"],
                name="SMA 50"
            )
        )

    fig.update_layout(
        template="plotly_dark",
        title="Market Chart",
        xaxis_title="Time",
        yaxis_title="Price"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )
