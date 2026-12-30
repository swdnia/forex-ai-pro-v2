import streamlit as st
import plotly.graph_objects as go


def show_dashboard(data, symbol):

    st.title("🚀 FOREX AI PRO")
    st.subheader(f"Market: {symbol}")

    if data.empty:
        st.warning("No market data available")
        return

    latest = data.iloc[-1]

    st.metric(
        "Latest Price",
        f"{float(latest['Close']):.5f}"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("RSI", f"{latest['RSI']:.2f}")
    col2.metric("MACD", f"{latest['MACD']:.5f}")
    col3.metric("EMA 20", f"{latest['EMA20']:.5f}")

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=data.index,
        y=data["Close"],
        name="Market Price"
    ))

    for column in ["EMA20", "EMA50", "EMA200"]:
        if column in data.columns:
            fig.add_trace(go.Scatter(
                x=data.index,
                y=data[column],
                name=column
            ))

    fig.update_layout(
        template="plotly_dark",
        title=f"{symbol} Market Analysis",
        xaxis_title="Time",
        yaxis_title="Price"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )