import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import plotly.graph_objects as go
from datetime import datetime

st.set_page_config(
    page_title="FOREX AI PRO",
    page_icon="📈",
    layout="wide"
)

st.title("🚀 FOREX AI PRO")
st.subheader("AI Trading Assistant")

st.sidebar.header("Trading Settings")

symbol = st.sidebar.selectbox(
    "انتخاب جفت ارز",
    ["EURUSD=X", "GBPUSD=X", "USDJPY=X", "AUDUSD=X", "XAUUSD=X"]
)

period = st.sidebar.selectbox(
    "بازه زمانی",
    ["1d", "5d", "1mo", "3mo"]
)

interval = st.sidebar.selectbox(
    "تایم فریم",
    ["5m", "15m", "30m", "1h", "1d"]
)

st.info("سیستم در حال آماده‌سازی اطلاعات بازار است.")

if st.button("شروع تحلیل بازار"):
    try:
        data = yf.download(
            symbol,
            period=period,
            interval=interval,
            progress=False
        )

        if data.empty:
            st.error("اطلاعات بازار دریافت نشد.")
        else:
            close = data["Close"]

            if isinstance(close, pd.DataFrame):
                close = close.iloc[:, 0]

            data["SMA20"] = close.rolling(20).mean()
            data["SMA50"] = close.rolling(50).mean()

            current_price = float(close.iloc[-1])

            st.metric("قیمت فعلی", round(current_price, 5))

            sma20 = float(data["SMA20"].iloc[-1])
            sma50 = float(data["SMA50"].iloc[-1])

            if sma20 > sma50:
                signal = "BUY"
            elif sma20 < sma50:
                signal = "SELL"
            else:
                signal = "WAIT"

            st.subheader("تحلیل هوشمند بازار")

            if signal == "BUY":
                st.success("سیگنال: BUY")
            elif signal == "SELL":
                st.error("سیگنال: SELL")
            else:
                st.warning("سیگنال: WAIT")

            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=data.index,
                y=close,
                name="Price"
            ))

            fig.add_trace(go.Scatter(
                x=data.index,
                y=data["SMA20"],
                name="SMA 20"
            ))

            fig.add_trace(go.Scatter(
                x=data.index,
                y=data["SMA50"],
                name="SMA 50"
            ))

            fig.update_layout(
                title="Market Analysis",
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

            st.caption(
                "این سیگنال صرفاً آزمایشی است و برای معامله واقعی تأیید نشده."
            )

    except Exception as e:
        st.error(f"خطا در تحلیل: {e}")

st.divider()

st.caption(
    f"FOREX AI PRO | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
)
